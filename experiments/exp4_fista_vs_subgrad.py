"""Exp 4: FISTA (exact proximal oracle, no smoothing) vs subgradient method
on the exact nonsmooth HPWL objective W(x) = sum_e w_e (max x_e - min x_e).

Theory under test (weak-sharpness route): on a connected netlist the
quotient function W|_H has the error bound W(x) >= c * dist(x, span{1}),
which predicts *linear* (geometric) convergence of proximal-type methods on
the unsmoothed objective, versus the O(1/sqrt(k)) subgradient rate.

We implement the exact proximal oracle of W as a small convex QP
(auxiliary variables s_e with s_e >= x_i - x_j, s_e >= x_j - x_i for 2-pin
nets; general range nets via u_e >= x_p, l_e <= x_p), solved with SLSQP,
then run FISTA and the subgradient method from the same random start and
compare gap sequences.

Usage: python exp4_fista_vs_subgrad.py [n] [m] [max_iter]
"""
import sys
import numpy as np
from scipy.optimize import minimize


def build_problem(n, m, seed=0):
    rng = np.random.default_rng(seed)
    nets, weights = [], []
    for _ in range(m):
        k = int(rng.integers(2, min(4, n) + 1))
        pins = list(rng.choice(n, size=k, replace=False))
        nets.append(pins)
        weights.append(float(rng.uniform(0.5, 2.0)))
    return nets, weights


def W(x, nets, weights):
    return sum(w * (max(x[p] for p in e) - min(x[p] for p in e))
               for e, w in zip(nets, weights))


def prox_W(z, nets, weights, tau):
    """prox_{tau W}(z) = argmin_x W(x) + (1/2tau)||x-z||^2, solved as QP."""
    n = len(z); m = len(nets)
    nv = n + 2 * m  # x (n), u (m), l (m)
    def f(v):
        x = v[:n]; u = v[n:n+m]; l = v[n+m:]
        return float(np.dot(weights, u - l) + 0.5/tau * np.sum((x - z)**2))
    cons = []
    for i, e in enumerate(nets):
        for p in e:
            cons.append({"type": "ineq", "fun": lambda v, i=i, p=p: v[n+i] - v[p]})        # u_e - x_p >= 0
            cons.append({"type": "ineq", "fun": lambda v, i=i, p=p: v[p] - v[n+m+i]})      # x_p - l_e >= 0
    x0 = np.concatenate([z, [max(z[p] for p in e) for e in nets],
                            [min(z[p] for p in e) for e in nets]])
    res = minimize(f, x0, method="SLSQP", constraints=cons,
                   options={"maxiter": 300, "ftol": 1e-12})
    return res.x[:n]


def subgrad_W(x, nets, weights):
    g = np.zeros(len(x))
    for e, w in zip(nets, weights):
        pmax = [p for p in e if np.isclose(x[p], max(x[p] for p in e))][0]
        pmin = [p for p in e if np.isclose(x[p], min(x[p] for p in e))][0]
        g[pmax] += w; g[pmin] -= w
    return g


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    m = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    max_iter = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    nets, weights = build_problem(n, m)
    rng = np.random.default_rng(3)
    x0 = rng.standard_normal(n)

    # FISTA with exact prox (no smoothing anywhere; no smooth part, D=0)
    tau = 0.5
    xk = x0.copy(); yk = x0.copy(); tk = 1.0
    fista_gaps = []
    for _ in range(max_iter):
        z = yk
        x_new = prox_W(z, nets, weights, tau)
        t_new = (1 + np.sqrt(1 + 4 * tk**2)) / 2
        yk = x_new + ((tk - 1) / t_new) * (x_new - xk)
        xk, tk = x_new, t_new
        fista_gaps.append(W(xk, nets, weights))

    # Subgradient method, step a_k = a0 / sqrt(k+1)
    xk = x0.copy()
    subg_gaps = []
    a0 = 1.0
    for k in range(max_iter):
        g = subgrad_W(xk, nets, weights)
        gn = np.linalg.norm(g)
        if gn < 1e-14:
            break
        xk = xk - (a0 / np.sqrt(k + 1)) * g / gn
        subg_gaps.append(W(xk, nets, weights))

    fmin = min(min(fista_gaps), min(subg_gaps), 0.0)
    fista = np.array(fista_gaps) - fmin
    subg = np.array(subg_gaps) - fmin
    print(f"n={n} m={m} max_iter={max_iter} (F* estimated as {fmin:.4e})")
    print("k  fista_gap  subgrad_gap")
    for k in [0, 1, 2, 4, 8, 16, 32, 64, 128, 199]:
        if k < len(fista):
            print(f"{k+1:3d}  {fista[k]:.3e}  {subg[k]:.3e}")
    # empirical rates: fit linear model log(gap) ~ a + b*k (fista), log(gap) ~ a + b*log(k) (subgrad)
    ks = np.arange(1, len(fista) + 1)
    fpos = fista > 1e-15
    if fpos.sum() > 5:
        b_f = np.polyfit(ks[fpos], np.log(fista[fpos]), 1)[0]
        print(f"FISTA: slope of log(gap) vs k = {b_f:.4f} (<0 => geometric/linear)")
    spos = subg > 1e-15
    if spos.sum() > 5:
        b_s = np.polyfit(np.log(ks[spos]), np.log(subg[spos]), 1)[0]
        print(f"Subgrad: slope of log(gap) vs log(k) = {b_s:.4f} (expect ~ -0.5)")


if __name__ == "__main__":
    main()
