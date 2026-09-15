"""Exact population AND coherence evolution for two balanced cat memories.

Equations (1)--(8) of output/pdf/arxiv_poster_draft/manuscript.pdf are
implemented here independently of the old population quotient.  The bath's
degenerate Bohr-frequency components stay grouped; splitting their individual
transitions would introduce spurious logical dephasing.

The invariant density-operator support is diagonal plus |s><s xor B|, where B
flips the disagreement block.  Both sectors are propagated.  This is an exact
linear quantum-channel reduction for the specified cues, not a populations-only
approximation.  validation.py checks against a separately constructed physical
Hilbert-space Lindblad generator.
"""

from dataclasses import dataclass
from math import comb

import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import block_diag, coo_matrix, csr_matrix
from scipy.special import expit


@dataclass(frozen=True)
class Settings:
    total_time: float = 16.0
    ising_scale: float = 2.0
    parity_strength: float = 1.0
    reference_temperature: float = 0.5
    min_temperature: float = 0.05
    max_temperature: float = 3.0
    n_knots: int = 7


class CoherentModel:
    def __init__(self, n: int, bath: str, settings: Settings = Settings()):
        if n < 4 or n % 2 or bath not in ("X", "XYZ"):
            raise ValueError("Use even N >= 4 and bath X or XYZ")
        self.n, self.bath, self.settings = n, bath, settings
        self.dim = 2**n
        self.half = self.dim // 2
        self.bmask = 2**(n // 2) - 1
        self.indices = np.arange(self.dim)
        self.partner = self.indices ^ self.bmask
        strings = self.indices % self.half
        self.parity = self.indices // self.half
        bits = (strings[:, None] >> np.arange(n - 1, -1, -1)) & 1
        spins = 1 - 2 * bits
        ma, mb = spins[:, :n//2].sum(1), spins[:, n//2:].sum(1)
        self.energies = (-settings.ising_scale / n * (ma**2 + mb**2 - n)
                         - settings.parity_strength * (1 - 2*self.parity))
        self.knot_times = np.linspace(0, settings.total_time, settings.n_knots)
        groups = {}
        self.maps = {}
        for site in range(n):
            for axis in bath:
                dest, amp = self.pauli_map(site, axis)
                self.maps[site, axis] = (dest, amp)
                delta = np.round(self.energies[dest] - self.energies, 10)
                if not np.array_equal(dest[self.partner], self.partner[dest]):
                    raise AssertionError("Logical-pair support is not invariant")
                if not np.allclose(delta, delta[self.partner], atol=1e-9):
                    raise AssertionError("Paired transitions have unequal frequency")
                phase = amp * amp[self.partner].conj()
                if np.max(abs(phase.imag)) > 1e-12:
                    raise AssertionError("Expected real paired jump phases")
                for de in np.unique(delta):
                    src = self.indices[delta == de]
                    rows = np.r_[dest[src], src]
                    cols = np.r_[src, src]
                    pop = coo_matrix((np.r_[np.ones(len(src)), -np.ones(len(src))],
                                      (rows, cols)), shape=(self.dim, self.dim)).tocsr()
                    coh = coo_matrix((np.r_[phase[src].real, -np.ones(len(src))],
                                      (rows, cols)), shape=(self.dim, self.dim)).tocsr()
                    mat = block_diag((pop, coh), format="csr")
                    groups[float(de)] = groups.get(float(de), csr_matrix(mat.shape)) + mat
        self.deltas = np.array(sorted(groups))
        matrices = [groups[de].tocsr() for de in self.deltas]
        support = sum((abs(mat) for mat in matrices), start=csr_matrix(matrices[0].shape))
        support.sort_indices()
        self._indptr, self._indices = support.indptr, support.indices
        support_keys = np.repeat(np.arange(2*self.dim), np.diff(support.indptr)) * (2*self.dim) + support.indices
        self._group_data = np.zeros((len(matrices), support.nnz))
        for k, mat in enumerate(matrices):
            coo = mat.tocoo()
            pos = np.searchsorted(support_keys, coo.row*(2*self.dim) + coo.col)
            self._group_data[k, pos] = coo.data

    def pauli_map(self, site, axis):
        """Monomial Pauli action, including cat-representative phase signs."""
        s, pi = self.indices % self.half, self.indices // self.half
        mask = 1 << (self.n - 1 - site)
        zsign = 1 - 2*((s & mask) != 0).astype(int)
        if axis == "Z":
            return s + (1-pi)*self.half, zsign.astype(complex)
        t = s ^ mask
        inverted = t >= self.half
        t = np.where(inverted, t ^ (self.dim - 1), t)
        new_pi = pi if axis == "X" else 1-pi
        amp = (1 - 2*(new_pi*inverted)).astype(complex)
        if axis == "Y":
            amp *= 1j*zsign
        return t + new_pi*self.half, amp

    def generator(self, temperature, derivative=False):
        if temperature <= 0:
            raise ValueError("Temperature must be positive")
        rate = expit(-self.deltas/temperature)
        if derivative:
            rate = rate*(1-rate)*self.deltas/temperature**2
        return csr_matrix((rate @ self._group_data, self._indices, self._indptr),
                          shape=(2*self.dim, 2*self.dim))

    def cue(self, family="iid", value=0.2):
        """Return E(|0><0|) diagonal and E(|0><1|) paired coherences."""
        masks = np.arange(self.dim)
        counts = np.array([int(mask).bit_count() for mask in masks])
        if family == "iid":
            if not 0 <= value <= 1:
                raise ValueError("q must be in [0,1]")
            weights = value**counts * (1-value)**(self.n-counts)
        elif family == "shell":
            radius = int(value)
            if radius != value or not 0 <= radius <= self.n:
                raise ValueError("Invalid shell radius")
            weights = (counts == radius).astype(float)/comb(self.n, radius)
        else:
            raise ValueError(f"Unknown cue {family}")
        reps = np.where(masks < self.half, masks, masks ^ (self.dim-1))
        p = np.bincount(reps, weights=weights, minlength=self.dim)
        return np.r_[p, p]

    def interpolation(self, t):
        j = min(max(np.searchsorted(self.knot_times, t, side="right")-1, 0),
                self.settings.n_knots-2)
        f = np.clip((t-self.knot_times[j])/(self.knot_times[j+1]-self.knot_times[j]), 0, 1)
        basis = np.zeros(self.settings.n_knots)
        basis[j:j+2] = [1-f, f]
        return basis

    def propagate(self, initial, knots, times=None, *, sensitivities=False,
                  rtol=2e-9, atol=2e-11, max_step=0.4):
        """DOP853, restarted at every linear-control knot for accuracy."""
        initial = np.asarray(initial, dtype=float)
        if initial.ndim == 1:
            initial = initial[:, None]
        knots = np.asarray(knots, dtype=float)
        if knots.shape != (self.settings.n_knots,):
            raise ValueError("Wrong temperature-knot count")
        cols = initial.shape[1]
        blocks = 1+self.settings.n_knots if sensitivities else 1
        y = np.zeros((2*self.dim, cols*blocks))
        y[:, :cols] = initial
        requested = np.array([0, self.settings.total_time]) if times is None else np.asarray(times)
        if requested[0] < 0 or requested[-1] > self.settings.total_time:
            raise ValueError("Output times outside time horizon")
        outputs = np.empty((len(requested), 2*self.dim, cols))
        nfev = 0
        def rhs(t, flat):
            state = flat.reshape(y.shape)
            basis = self.interpolation(t)
            temperature = basis @ knots
            result = self.generator(temperature) @ state
            if sensitivities:
                forcing = self.generator(temperature, True) @ state[:, :cols]
                for j in range(self.settings.n_knots):
                    result[:, (j+1)*cols:(j+2)*cols] += basis[j]*forcing
            return result.ravel()
        for left, right in zip(self.knot_times[:-1], self.knot_times[1:]):
            sol = solve_ivp(rhs, (left, right), y.ravel(), method="DOP853",
                            rtol=rtol, atol=atol, dense_output=True, max_step=max_step)
            if not sol.success:
                raise RuntimeError(sol.message)
            take = np.flatnonzero((requested >= left) & (requested <= right))
            for i in take:
                outputs[i] = sol.sol(requested[i]).reshape(y.shape)[:, :cols]
            y = sol.y[:, -1].reshape(y.shape)
            nfev += sol.nfev
        return outputs, y[:, cols:], nfev

    def coefficients(self, states):
        """a,b,u,v for the trace-decreasing logical output channel."""
        return np.stack((states[..., 0, :], states[..., self.bmask, :],
                         states[..., self.dim, :], states[..., self.dim+self.bmask, :]), axis=-1)

    def density_in_cat_basis(self, sector, r, phi):
        w, z = logical_coordinates(r, phi)
        p, c = sector[:self.dim], sector[self.dim:]
        rho = np.diag(w*p + (1-w)*p[self.partner]).astype(complex)
        rho[self.indices, self.partner] = z*c + z.conjugate()*c[self.partner]
        return rho


def logical_coordinates(r, phi):
    if np.isinf(r):
        return 0.0, 0.0j
    return 1/(1+r*r), r*np.exp(-1j*phi)/(1+r*r)


def fidelity(coefficients, r, phi):
    """Unconditional pure-state overlap <psi|rho|psi>, NOT its square root."""
    a, b, u, v = np.moveaxis(np.asarray(coefficients), -1, 0)
    w, z = logical_coordinates(r, phi)
    return a*(w*w+(1-w)**2) + 2*b*w*(1-w) + 2*u*abs(z)**2 + 2*v*np.real(z*z)


def haar_fidelity(coefficients):
    a, b, u, _ = np.moveaxis(np.asarray(coefficients), -1, 0)
    return (2*a+b+u)/3


def fidelity_extrema(coefficients):
    """Exact extrema over the complete Bloch sphere, also for channel differences."""
    a, b, u, v = np.moveaxis(np.asarray(coefficients), -1, 0)
    return np.minimum(a, (a+b+u-abs(v))/2), np.maximum(a, (a+b+u+abs(v))/2)


def channel_physicality(states, dim):
    """Global Choi eigenvalues are p_s +/- |c_s| for each source s."""
    p, c = states[..., :dim, :], states[..., dim:, :]
    return {"max_trace_error": float(np.max(abs(p.sum(axis=-2)-1))),
            "minimum_population": float(p.min()),
            "minimum_choi_eigenvalue": float(np.min(p-abs(c)))}
