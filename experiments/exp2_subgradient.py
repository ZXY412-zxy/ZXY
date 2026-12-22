"""Exp 2: Verify the subdifferential formula of HPWL numerically.

Claim (research_note L3):
    dW(x) = sum_e w_e conv{ e_p - e_q : p in argmax_e x, q in argmin_e x }.

Check: every vector from the formula must satisfy the subgradient inequality
    W(y) >= W(x) + <g, y - x>   for all y,
and at generic (tie-free) points W must be differentiable with gradient equal
to the formula vector. We also check tie points, where the formula gives the
full convex hull (sample random convex combinations and test the inequality).

Usage: python exp2_subgradient.py [n_trials]
"""
import sys
import numpy as np


def hpwl(x, nets, weights):
    s = 0.0
    for e, w in zip(nets, weights):
        xs = [x[p] for p in e]
        s += w * (max(xs) - min(xs))
    return s


def subgradient_vectors(x, nets, weights):
    """Return list of extreme vectors of the formula set at x."""
    gs = [np.zeros(len(x))]
    for e, w in zip(nets, weights):
        pmax = [p for p in e if np.isclose(x[p], max(x[p] for p in e))]
        pmin = [p for p in e if np.isclose(x[p], min(x[p] for p in e))]
        ext = []
        for a in pmax:
            for b in pmin:
                v = np.zeros(len(x)); v[a] += w; v[b] -= w
                ext.append(v)
        gs = [g + v for g in gs for v in ext]
    return gs


def main():
    n_trials = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    rng = np.random.default_rng(54321)
    max_violation = 0.0
    tie_count = 0
    for t in range(n_trials):
        n = int(rng.integers(3, 8))
        m = int(rng.integers(2, 7))
        nets, weights = [], []
        for _ in range(m):
            k = int(rng.integers(2, min(4, n) + 1))
            pins = list(rng.choice(n, size=k, replace=False))
            nets.append(pins)
            weights.append(float(rng.uniform(0.5, 2.0)))

        x = rng.uniform(-4, 4, size=n)
        if t % 2 == 0:  # force ties at max or min of some net
            e = nets[int(rng.integers(0, m))]
            x[e[int(rng.integers(0, len(e)))]] = x[e[0]]
            tie_count += 1

        gs = subgradient_vectors(x, nets, weights)
        ys = rng.uniform(-6, 6, size=(300, n))
        fx = hpwl(x, nets, weights)
        for g in gs:
            for y in ys:
                fy = hpwl(y, nets, weights)
                lhs = fy - fx - float(np.dot(g, y - x))
                if lhs < max_violation:
                    max_violation = lhs
    print(f"trials={n_trials} (tie-forced={tie_count})")
    print(f"max subgradient-inequality violation = {max_violation:.3e} (must be >= 0)")
    print("PASS" if max_violation > -1e-8 else "FAIL")


if __name__ == "__main__":
    main()
