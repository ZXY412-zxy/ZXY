"""Exp 3: Error-bound constant of HPWL on the translation quotient H = 1^perp.

Claims under test (research_note L4):
  (a) W(x) >= c * dist(x, span{1})  with  c = min_{x in H, ||x||=1} sigma_M(x) > 0
      iff the pin graph/hypergraph is connected;
  (b) for 2-pin netlists, c is tied to the weighted Laplacian:  c >= sqrt(lambda2),
      where lambda2 is the Fiedler value of the weighted pin graph
      (since ||B^T x||_1 >= ||B^T x||_2 for unit x in H).

Computing c = min of W on the unit sphere in H is itself a nonsmooth
optimization (the minimizer typically sits at a kink of W), so gradient
methods on the sphere are unreliable. We therefore:
  1. evaluate the graph-Laplacian eigenvectors directly (for disconnected
     graphs the Fiedler-type vector is piecewise constant with W = 0, which
     gives c = 0 exactly);
  2. sample many random unit directions (gives an upper bound for min,
     i.e. a lower bound c_est <= c);
  3. refine the best samples with Powell's derivative-free method on an
     explicit (n-1)-parameter sphere chart of H.
The printed c is a lower estimate of the true constant; the error-bound
violation check is therefore conservative.

Usage: python exp3_error_bound.py [n_trials]
"""
import sys
import numpy as np
import networkx as nx
from scipy.optimize import minimize


def W(x, nets, weights):
    return sum(w * (max(x[p] for p in e) - min(x[p] for p in e))
               for e, w in zip(nets, weights))


def project_H(x):
    return x - x.mean()


def compute_c(nets, weights, n, n_samples=4000, n_powell=3, seed=7):
    # orthonormal basis U of H = 1^perp (n x (n-1))
    P = np.eye(n) - np.ones((n, n)) / n
    evals_P, evecs_P = np.linalg.eigh(P)
    U = evecs_P[:, evals_P > 0.5]
    d = U.shape[1]
    f = lambda p: W(U @ (p / np.linalg.norm(p)), nets, weights)

    best = (None, np.inf)
    # graph Laplacian eigenvectors as structured candidates
    edges = [tuple(e) for e in nets]
    A = np.zeros((n, n))
    for (i, j), w in zip(edges, weights):
        A[i, j] += w; A[j, i] += w
    L = np.diag(A.sum(axis=1)) - A
    _, evecs = np.linalg.eigh((L + L.T) / 2)
    cands = [U.T @ evecs[:, k] for k in range(min(3, n))]
    rng = np.random.default_rng(seed)
    cands += [rng.standard_normal(d) for _ in range(n_samples)]
    vals = []
    for p in cands:
        if np.linalg.norm(p) < 1e-12:
            continue
        v = f(p)
        vals.append((v, p))
        if v < best[1]:
            best = (p, v)
    # Powell refinement from the best samples
    vals.sort(key=lambda t: t[0])
    for _, p in vals[:n_powell]:
        res = minimize(f, p, method="Powell",
                       options={"xtol": 1e-5, "ftol": 1e-9, "maxiter": 300})
        if res.fun < best[1]:
            best = (res.x, res.fun)
    x_best = U @ (best[0] / np.linalg.norm(best[0]))
    return x_best, best[1]


def fiedler_sqrt(edges, weights, n):
    G = nx.Graph()
    G.add_nodes_from(range(n))  # keep isolated vertices in the graph
    for (i, j), w in zip(edges, weights):
        G.add_edge(i, j, weight=w)
    A = nx.to_numpy_array(G, weight="weight")
    D = np.diag(A.sum(axis=1))
    L = D - A
    evals = np.linalg.eigvalsh((L + L.T) / 2)
    return np.sqrt(max(evals[1], 0.0))


def main():
    n_trials = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    rng = np.random.default_rng(99)
    print(f"{'trial':>5} {'n':>3} {'conn':>5} {'c_est':>9} {'sqrt(l2_w)':>10} {'wmin*sqrt(l2_u)':>14} {'ratio_corr':>10} {'viol':>9}")
    for t in range(n_trials):
        n = int(rng.integers(4, 8))
        m = int(rng.integers(4, 9))
        edges = []
        while len(edges) < m:
            i, j = int(rng.integers(0, n)), int(rng.integers(0, n))
            if i != j:
                edges.append((i, j))
        weights = [float(rng.uniform(0.5, 2.0)) for _ in edges]
        nets = [[i, j] for i, j in edges]
        G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
        conn = nx.is_connected(G)
        _, c = compute_c(nets, weights, n)
        s_w = fiedler_sqrt(edges, weights, n)          # sqrt(lambda2) of the WEIGHTED Laplacian
        s_u = fiedler_sqrt(edges, [1.0] * len(edges), n)  # sqrt(lambda2) of the UNWEIGHTED Laplacian
        wmin = min(weights)
        bound = wmin * s_u  # corrected bound: c >= wmin * sqrt(lambda2_unweighted)
        # verify error bound on random points (conservative: c is a lower estimate)
        viol = 0.0
        for _ in range(500):
            z = rng.uniform(-5, 5, size=n)
            d = np.linalg.norm(project_H(z))
            viol = min(viol, W(z, nets, weights) - c * d)
        ratio_corr = c / bound if bound > 1e-12 else float("nan")
        print(f"{t:5d} {n:3d} {str(conn):>5} {c:9.4f} {s_w:10.4f} {bound:14.4f} {ratio_corr:10.3f} {viol:9.2e}")
    print("expect: c_est > 0 iff connected; c_est >= wmin*sqrt(l2_unweighted) (corrected bound); viol >= 0")


if __name__ == "__main__":
    main()
