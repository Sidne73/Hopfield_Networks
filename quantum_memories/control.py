"""One temperature schedule per N/bath, shared by every logical input."""

import numpy as np
from scipy.optimize import minimize, minimize_scalar

from .model import haar_fidelity


def optimize_temperature(model, max_iterations=55):
    cfg = model.settings
    initial = np.column_stack([model.cue("iid", q) for q in (0.1, 0.2)])
    evaluations = []
    def value(knots, gradient=False):
        out, sens, _ = model.propagate(initial, knots, sensitivities=gradient,
                                       rtol=8e-8, atol=5e-10)
        score = float(haar_fidelity(model.coefficients(out[-1])).mean())
        if not gradient:
            return score
        grad = np.empty(cfg.n_knots)
        for j in range(cfg.n_knots):
            coeff = model.coefficients(sens[:, j*2:(j+1)*2])
            grad[j] = haar_fidelity(coeff).mean()
        return score, grad

    temperatures = np.geomspace(cfg.min_temperature, cfg.max_temperature, 23)
    temperatures = np.unique(np.r_[temperatures, cfg.reference_temperature])
    scores = [value(np.full(cfg.n_knots, t)) for t in temperatures]
    best_index = int(np.argmax(scores))
    candidates = [(float(t), float(s)) for t, s in zip(temperatures, scores)]
    if 0 < best_index < len(temperatures)-1:
        result = minimize_scalar(lambda x: -value(np.full(cfg.n_knots, np.exp(x))),
                                 bounds=np.log(temperatures[[best_index-1, best_index+1]]),
                                 method="bounded", options={"xatol": 2e-5})
        candidates.append((float(np.exp(result.x)), float(-result.fun)))
    best_t, best_score = max(candidates, key=lambda pair: pair[1])
    best_knots = np.full(cfg.n_knots, best_t)
    print(f"N={model.n} {model.bath}: best sampled/refined constant T={best_t:.6g}, score={best_score:.8f}", flush=True)
    starts = [best_knots.copy(), np.full(cfg.n_knots, cfg.reference_temperature),
              np.geomspace(1.5, cfg.min_temperature, cfg.n_knots),
              np.array([0.1, 0.6, 1.0, 0.4, 0.15, 0.07, 0.05])]
    for k, start in enumerate(starts):
        best_seen = [best_score, best_knots.copy()]
        count = [0]
        def fun(log_knots):
            knots = np.exp(log_knots)
            score, grad = value(knots, True)
            count[0] += 1
            if score > best_seen[0]:
                best_seen[:] = [score, knots.copy()]
            return -score, -grad*knots
        result = minimize(fun, np.log(start), method="L-BFGS-B", jac=True,
                          bounds=[(np.log(cfg.min_temperature), np.log(cfg.max_temperature))]*cfg.n_knots,
                          options={"maxiter": max_iterations, "ftol": 2e-10, "gtol": 2e-7, "maxls": 20})
        if best_seen[0] > best_score:
            best_score, best_knots = best_seen
        evaluations.append({"start": k, "success": bool(result.success), "message": str(result.message),
                            "iterations": int(result.nit), "evaluations": count[0],
                            "last_score": float(-result.fun), "best_score_so_far": best_score})
        print(f"N={model.n} {model.bath}: start {k+1}/4, iter={result.nit}, best={best_score:.8f}", flush=True)
    # Tight independent replay decides whether a dynamic candidate really wins.
    static_knots = np.full(cfg.n_knots, best_t)
    def validated(knots):
        out, _, _ = model.propagate(initial, knots, rtol=2e-11, atol=2e-13)
        return float(haar_fidelity(model.coefficients(out[-1])).mean())
    static_score = validated(static_knots)
    dynamic_score = validated(best_knots)
    if dynamic_score <= static_score + 1e-9:
        best_knots, dynamic_score = static_knots.copy(), static_score
    return {"training_q": [0.1, 0.2], "objective": "terminal Haar-average unconditional fidelity",
            "constant_scan": [{"temperature": t, "score": s} for t, s in candidates],
            "best_constant_temperature": best_t, "best_constant_score": static_score,
            "selected_knots": best_knots.tolist(), "selected_score": dynamic_score,
            "gain_over_best_constant": dynamic_score-static_score,
            "starts": evaluations, "global_optimality_certified": False}
