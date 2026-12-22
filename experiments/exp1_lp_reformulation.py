"""Exp 1: Verify the exact LP reformulation of HPWL against direct max-min.

W(x) = min_{u,l}  sum_e w_e (u_e - l_e)
       s.t.  u_e >= x_p,  l_e <= x_p   for every pin p in e.

The LP optimum is attained at u_e = max_p x_p, l_e = min_p x_p, so the LP
value must equal the direct HPWL evaluation. We verify on random synthetic
netlists (2-pin, 3-pin, multi-pin) using scipy.optimize.linprog, including
points with tied coordinates where W is nondifferentiable.

Usage: python exp1_lp_reformulation.py [n_trials]
"""
import sys
import numpy as np
from scipy.optimize import linprog


def hpwl_direct(x, nets, weights):
    s = 0.0
    for e, w in zip(nets, weights):
        xs = [x[p] for p in e]
        s += w * (max(xs) - min(xs))
    return s


def hpwl_lp(x, nets, weights):
    """Solve W(x) as the exact LP; return optimal value."""
    m = len(nets)
    c = np.concatenate([np.asarray(weights), -np.asarray(weights)])  # u then l
    A_ub, b_ub = [], []
    for i, e in enumerate(nets):
        for p in e:
            # u_i >= x_p  <=>  -u_i <= -x_p
            row = np.zeros(2 * m); row[i] = -1.0
            A_ub.append(row); b_ub.append(-x[p])
            # l_i <= x_p
            row = np.zeros(2 * m); row[m + i] = 1.0
            A_ub.append(row); b_ub.append(x[p])
    res = linprog(c, A_ub=np.array(A_ub), b_ub=np.array(b_ub),
                  bounds=[(None, None)] * (2 * m), method="highs")
    if not res.success:
        raise RuntimeError("LP failed: " + res.message)
    return res.fun


def random_netlist(n, m, rng, max_pins=4):
    nets, weights = [], []
    for _ in range(m):
        k = int(rng.integers(2, max_pins + 1))
        pins = list(rng.choice(n, size=min(k, n), replace=False))
        nets.append(pins)
        weights.append(float(rng.uniform(0.5, 2.0)))
    return nets, weights


def main():
    n_trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    rng = np.random.default_rng(12345)
    max_err, worst = 0.0, None
    for t in range(n_trials):
        n = int(rng.integers(3, 9))
        m = int(rng.integers(2, 8))
        nets, weights = random_netlist(n, m, rng)
        x = rng.uniform(-5, 5, size=n)
        if t % 3 == 0:
            x[rng.integers(0, n)] = x[rng.integers(0, n)]  # force a tie
        direct = hpwl_direct(x, nets, weights)
        lp = hpwl_lp(x, nets, weights)
        err = abs(direct - lp) / max(1e-9, abs(direct))
        if err > max_err:
            max_err, worst = err, (t, n, m, direct, lp)
    print(f"trials={n_trials} max_relative_error={max_err:.3e}")
    print("worst case (trial, n, m, direct, lp):", worst)
    print("PASS" if max_err < 1e-6 else "FAIL")


if __name__ == "__main__":
    main()
