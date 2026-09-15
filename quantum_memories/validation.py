"""Independent physical-basis generator checks, not circular quotient tests."""

import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eigh
from scipy.sparse import csr_matrix, eye, kron
from scipy.sparse.linalg import expm_multiply
from scipy.special import expit

from .model import CoherentModel, fidelity, haar_fidelity, logical_coordinates


I = np.eye(2)
PAULI = {"X": np.array([[0, 1], [1, 0]], complex),
         "Y": np.array([[0, -1j], [1j, 0]], complex),
         "Z": np.diag([1., -1.]).astype(complex)}


def local(n, site, axis):
    result = np.ones((1, 1), complex)
    for i in range(n):
        result = np.kron(result, PAULI[axis] if i == site else I)
    return result


def physical_components(model):
    """Build H in the computational basis and diagonalize it numerically."""
    n, d = model.n, model.dim
    z = [local(n, i, "Z") for i in range(n)]
    patterns = np.ones((2, n))
    patterns[1, n//2:] = -1
    jij = model.settings.ising_scale/n * patterns.T @ patterns
    h = np.zeros((d, d), complex)
    for i in range(n):
        for j in range(i+1, n):
            h -= jij[i, j] * z[i] @ z[j]
    parity = np.ones((1, 1))
    for _ in range(n):
        parity = np.kron(parity, PAULI["X"])
    h -= model.settings.parity_strength*parity
    ev, u = eigh(h)
    energies = np.unique(np.round(ev, 9))
    projectors = [(e, u[:, abs(ev-e)<2e-8] @ u[:, abs(ev-e)<2e-8].conj().T) for e in energies]
    ident = eye(d, format="csr", dtype=complex)
    hs = csr_matrix(h)
    commutator = -1j*(kron(ident, hs)-kron(hs.T, ident))
    groups = {}
    for site in range(n):
        for axis in model.bath:
            coupling = local(n, site, axis)
            jumps = {}
            for ed, pd in projectors:
                for es, ps in projectors:
                    de = round(float(ed-es), 8)
                    jumps[de] = jumps.get(de, np.zeros_like(h)) + pd @ coupling @ ps
            for de, jump in jumps.items():
                jump[abs(jump)<1e-11] = 0
                if np.linalg.norm(jump) < 1e-10:
                    continue
                a = csr_matrix(jump)
                loss = a.getH() @ a
                diss = kron(a.conjugate(), a) - 0.5*kron(ident, loss) - 0.5*kron(loss.T, ident)
                groups[de] = groups.get(de, csr_matrix(diss.shape)) + diss
    return commutator.tocsr(), {e: g.tocsr() for e, g in groups.items()}


def cat_transform(model):
    u = np.zeros((model.dim, model.dim), complex)
    for i in range(model.dim):
        s, pi = i % model.half, i // model.half
        u[s, i] = 1/np.sqrt(2)
        u[s ^ (model.dim-1), i] = (1-2*pi)/np.sqrt(2)
    return u


def run_validation(output=None):
    results = {}
    for bath in ("X", "XYZ"):
        model = CoherentModel(4, bath)
        u = cat_transform(model)
        comm, groups = physical_components(model)
        def physical_generator(t):
            return sum((expit(-de/t)*g for de, g in groups.items()), start=comm.copy())
        # Validate every monomial Pauli amplitude independently of rates.
        map_error = 0.
        for site in range(4):
            for axis in bath:
                dest, amp = model.pauli_map(site, axis)
                actual = u.conj().T @ local(4, site, axis) @ u
                expected = np.zeros_like(actual)
                expected[dest, model.indices] = amp
                map_error = max(map_error, float(abs(actual-expected).max()))
        initial = model.cue("iid", .2)
        r, phi = .7, .83
        rho_cat = model.density_in_cat_basis(initial, r, phi)
        rho = u @ rho_cat @ u.conj().T
        generator = physical_generator(.5)
        actual_derivative = (generator @ rho.reshape(-1, order="F")).reshape(rho.shape, order="F")
        sector_derivative = model.generator(.5) @ initial
        expected_derivative = u @ model.density_in_cat_basis(sector_derivative, r, phi) @ u.conj().T
        derivative_error = float(abs(actual_derivative-expected_derivative).max())
        # All six logical axes, iid and zero-overlap shell cues, constant T.
        state_error = 0.
        fidelity_error = 0.
        for family, value in (("iid", .2), ("shell", 1)):
            initial = model.cue(family, value)
            out, _, _ = model.propagate(initial, np.full(7, .5), rtol=1e-11, atol=1e-13)
            for r, phi in ((0, 0), (np.inf, 0), (1, 0), (1, np.pi/2), (1, np.pi), (1, 3*np.pi/2), (.7, .83)):
                rho = u @ model.density_in_cat_basis(initial, r, phi) @ u.conj().T
                physical = expm_multiply(generator*16, rho.reshape(-1, order="F"),
                                         traceA=16*generator.diagonal().sum()).reshape(rho.shape, order="F")
                reduced = u @ model.density_in_cat_basis(out[-1, :, 0], r, phi) @ u.conj().T
                state_error = max(state_error, float(abs(physical-reduced).max()))
                w, z = logical_coordinates(r, phi)
                target = np.zeros(model.dim, complex)
                target[0] = np.sqrt(w)
                target[model.bmask] = np.sqrt(1-w)*np.exp(1j*phi)
                target = u @ target
                measured = float(np.vdot(target, physical @ target).real)
                predicted = float(fidelity(model.coefficients(out[-1])[0], r, phi))
                fidelity_error = max(fidelity_error, abs(measured-predicted))
        # Independently propagate a nonconstant temperature in full Liouville space.
        knots = np.array([.8, .6, .9, .3, .2, .12, .08])
        initial = model.cue("iid", .1)
        rho = u @ model.density_in_cat_basis(initial, .6, 1.12) @ u.conj().T
        vec = rho.reshape(-1, order="F")
        for left, right in zip(model.knot_times[:-1], model.knot_times[1:]):
            def rhs(t, v):
                return physical_generator(np.interp(t, model.knot_times, knots)) @ v
            sol = solve_ivp(rhs, (left, right), vec, method="DOP853", rtol=1e-10, atol=1e-12, max_step=.25)
            assert sol.success
            vec = sol.y[:, -1]
        out, _, _ = model.propagate(initial, knots, rtol=1e-11, atol=1e-13)
        reduced = u @ model.density_in_cat_basis(out[-1, :, 0], .6, 1.12) @ u.conj().T
        controlled_error = float(abs(vec.reshape(rho.shape, order="F")-reduced).max())
        # Seven analytic temperature derivatives vs centered finite differences.
        training = np.column_stack([model.cue("iid", q) for q in (.1, .2)])
        _, sensitivity, _ = model.propagate(training, knots, sensitivities=True, rtol=2e-10, atol=2e-12)
        gradient = [float(haar_fidelity(model.coefficients(sensitivity[:, j*2:(j+1)*2])).mean()) for j in range(7)]
        fd = []
        for j in range(7):
            scores = []
            for sign in (1, -1):
                changed = knots.copy()
                changed[j] += sign*2e-5
                trial, _, _ = model.propagate(training, changed, rtol=1e-11, atol=1e-13)
                scores.append(float(haar_fidelity(model.coefficients(trial[-1])).mean()))
            fd.append((scores[0]-scores[1])/4e-5)
        gradient_error = float(np.max(abs(np.array(gradient)-fd)))
        results[bath] = {"pauli_map_error": map_error, "full_generator_derivative_error": derivative_error,
                         "full_constant_density_error": state_error, "full_constant_fidelity_error": fidelity_error,
                         "full_controlled_density_error": controlled_error, "sensitivity_gradient_error": gradient_error}
        assert max(map_error, derivative_error, state_error, fidelity_error, controlled_error) < 2e-8, results[bath]
        assert gradient_error < 2e-6, results[bath]
        print(f"Validation {bath}: {results[bath]}", flush=True)
    # Independent larger-space check: 64-dimensional Hilbert space, 4096
    # density-matrix elements. This also probes the fractional N=6 energy gaps.
    for bath in ("X", "XYZ"):
        model = CoherentModel(6, bath)
        u = cat_transform(model)
        comm, groups = physical_components(model)
        generator = sum((expit(-de/.5)*g for de, g in groups.items()), start=comm.copy())
        initial = model.cue("iid", .2)
        out, _, _ = model.propagate(initial, np.full(7, .5), rtol=1e-11, atol=1e-13)
        error = 0.
        for r, phi in ((0, 0), (1, 0), (1, np.pi/2), (.6, 1.12)):
            rho = u @ model.density_in_cat_basis(initial, r, phi) @ u.conj().T
            exact = expm_multiply(generator*16, rho.reshape(-1, order="F"),
                                  traceA=16*generator.diagonal().sum()).reshape(rho.shape, order="F")
            reduced = u @ model.density_in_cat_basis(out[-1, :, 0], r, phi) @ u.conj().T
            error = max(error, float(abs(exact-reduced).max()))
        results[f"{bath}_N6"] = {"full_constant_density_error": error,
                                 "note": "Independent physical generator rounds Bohr gaps to 8 decimals"}
        assert error < 2e-8, results[f"{bath}_N6"]
        print(f"Validation {bath} N=6: {error:.3g}", flush=True)
    if output:
        Path(output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


if __name__ == "__main__":
    run_validation(Path(__file__).with_name("validation_results.json"))
