# Weak-Sharpness Classification for Exact Nonsmooth HPWL with Density Penalty on the Translation Quotient

## 1. Problem Setting

Let \(n\ge 2\), \(V=\{1,\dots,n\}\), and

\[
H=\{x\in\mathbb R^n:\mathbf 1^T x=0\}.
\]

Let \(G=(V,E,w)\) be a weighted pin hypergraph with net weights \(w_e>0\). The exact one-axis half-perimeter wirelength is

\[
W(x)=\sum_{e\in E}w_e\Big(\max_{p\in e}x_p-\min_{p\in e}x_p\Big).
\]

Let \(D:H\to\mathbb R\) be convex and \(C^1\) with \(\nabla D(x)\in H\) for all \(x\in H\), and for \(\lambda>0\) define

\[
F_H(x)=W(x)+\lambda D(x),\qquad x\in H.
\]

Let \(S=\arg\min_{H}F_H\), and assume:

- **(A1)** \(S\) is the singleton \(\{x^*\}\) (unique minimizer);
- **(A2)** \(F_H\) has a global weak sharp minimum over \(S\): there exists \(\alpha>0\) such that
  \[
  F_H(x)\ge F_H(x^*)+\alpha\,\operatorname{dist}(x,S)\quad\forall x\in H.
  \]

For each net \(e\in E\), define the active pin sets

\[
P_e=\arg\max_{p\in e}x^*_p,\qquad Q_e=\arg\min_{p\in e}x^*_p.
\]

## 2. Structural Lemmas

Let \(\Delta_e=\{v: v_p\ge0,\ \sum_{p\in e}v_p=1\}\) and

\[
M=\sum_{e\in E}w_e(\Delta_e-\Delta_e).
\]

### Lemma 1 (Support-function identity)
\[
W=\sigma_M,\qquad
W(x)=\max_{m\in M}\langle m,x\rangle.
\]

### Lemma 2 (Exact LP reformulation)
\[
W(x)=\min_{u,l}\sum_e w_e(u_e-l_e)
\quad\text{s.t.}\quad
u_e\ge x_p\ge l_e\quad\forall p\in e.
\]
The dual representation gives
\[
g=\sum_e(\lambda_e-\mu_e)\in\partial W(x),
\]
where \(\lambda_e,\mu_e\ge0\) and \(\sum_p\lambda_{e,p}=\sum_q\mu_{e,q}=w_e\).

### Lemma 3 (Exact subdifferential formula)
\[
\partial W(x)=\sum_{e\in E}w_e\operatorname{conv}\{
e_p-e_q:p\in\arg\max_e x,\ q\in\arg\min_e x
\}.
\]
In particular,
\[
\partial W(x^*)=\sum_{e\in E}w_e(\Delta_{P_e}-\Delta_{Q_e}).
\]

### Lemma 4 (Quotient error bound with corrected spectral constant)
If the pin hypergraph corresponds to a 2-pin netlist with edge weights \(w_{ij}\), then

\[
W(x)=\sum_{ij\in E}w_{ij}|x_i-x_j|,
\]
and the quotient norm constant

\[
c=\min_{\substack{x\in H\\\|x\|=1}}W(x)
\]

is positive if and only if the pin graph is connected. The quantitative lower bound is

\[
c\ge w_{\min}\sqrt{\lambda_2(L_u)},
\]

where \(w_{\min}=\min_e w_e\), \(L_u\) is the **unweighted** graph Laplacian, and \(\lambda_2(L_u)>0\) is its Fiedler value. The naive weighted-Laplacian bound \(c\ge\sqrt{\lambda_2(L_{\text{weighted}})}\) is false and was refuted computationally.

## 3. Main Theorem

For each net \(e\in E\), define the active-face polytope

\[
K_0=\sum_{e\in E}w_e(\Delta_{P_e}-\Delta_{Q_e})
=\sum_{e\in E}w_e\big(\operatorname{conv}\{e_p:p\in P_e\}-\operatorname{conv}\{e_q:q\in Q_e\}\big).
\]

Let \(\Gamma\) be the **within-tie graph** on \(V\) whose edges join every pair \(\{v,w\}\), \(v\neq w\), that lies in a common \(P_e\) or a common \(Q_e\) for some \(e\).

### Theorem (Weak-sharpness classification at a unique minimizer)

Under assumptions A1–A2, the following are equivalent:

1. \(F_H\) has a weak sharp minimum at \(x^*\).
2. \(-\lambda\nabla D(x^*)\in\operatorname{int}_H K_0\), the interior of \(K_0\) in \(H\).

Equivalently, the interior condition holds if and only if:

- **(i)** \(\Gamma\) is connected; and
- **(ii)** there exist strictly positive weights
  \[
  a^{(e)}_p>0\ (p\in P_e),\qquad b^{(e)}_q>0\ (q\in Q_e),
  \qquad
  \sum_{p\in P_e}a^{(e)}_p=\sum_{q\in Q_e}b^{(e)}_q=1,
  \]
  such that
  \[
  -\lambda\nabla D(x^*)
  =
  \sum_{e\in E}w_e\Big(
  \sum_{p\in P_e}a^{(e)}_p e_p-
  \sum_{q\in Q_e}b^{(e)}_q e_q
  \Big).
  \]

When these conditions hold, a valid sharpness constant is

\[
\alpha(x^*)
=
\min_{\substack{h\in H\\\|h\|=1}}
\Big[
\sum_{e\in E}w_e\big(\max_{p\in P_e}h_p-\min_{q\in Q_e}h_q\big)
+\lambda\langle\nabla D(x^*),h\rangle
\Big]
>0.
\]

## 4. Proof Outline

The proof proceeds in eight steps.

**Step 1: Subdifferential on the quotient.** Since \(W(x+c\mathbf 1)=W(x)\), every subgradient of \(W\) is orthogonal to \(\mathbf 1\), so \(\partial W(x^*)\subset H\). The restricted subdifferential equals the unrestricted one, and the support-function/exposed-face formula gives \(\partial_H(W|_H)(x^*)=\partial W(x^*)=K_0\).

**Step 2: Moreau–Rockafellar splitting.** Since \(D\) is differentiable,

\[
\partial_H F_H(x^*)
=
K_0+\lambda\nabla D(x^*).
\]

**Step 3: Weak-sharpness certificate.** Under A1, \(\operatorname{dist}(x,S)=\|x-x^*\|\). Therefore weak sharpness is equivalent to the existence of \(\alpha>0\) with

\[
\alpha B_H(0,1)\subseteq \partial_H F_H(x^*).
\]

This is a standard subgradient-inequality argument, and it is the step where A1 is used.

**Step 4: Interior translation.** The ball containment is equivalent to

\[
0\in\operatorname{int}_H\big(K_0+\lambda\nabla D(x^*)\big),
\]

i.e.

\[
-\lambda\nabla D(x^*)\in\operatorname{int}_H K_0.
\]

**Step 5: Full-dimensionality and connectivity.** The direction space of \(K_0\) is spanned by the within-\(P_e\) and within-\(Q_e\) differences, which are exactly the edge directions of \(\Gamma\). Hence \(K_0\) is full-dimensional in \(H\) if and only if \(\Gamma\) is connected.

**Step 6: Relative-interior membership.** When \(\Gamma\) is connected, \(\operatorname{aff}K_0=H\), so \(\operatorname{int}_H K_0=\operatorname{ri}K_0\). By Rockafellar's relative-interior sum rule,

\[
\operatorname{ri}K_0=\sum_{e\in E}w_e\big(\operatorname{ri}\Delta_{P_e}-\operatorname{ri}\Delta_{Q_e}\big).
\]

Membership of \(-\lambda\nabla D(x^*)\) in this relative interior is exactly the strict-positive balancing-weight representation in condition (ii).

**Step 7: Sharpness constant.** The support function of \(K_0\) is

\[
\sigma_{K_0}(h)=\sum_{e\in E}w_e\big(\max_{p\in P_e}h_p-\min_{q\in Q_e}h_q\big).
\]

The inradius about \(0\) of \(K_0+\lambda\nabla D(x^*)\) gives the displayed sharpness constant.

**Step 8: Finite convergence of exact proximal point.** Under the theorem's weak-sharpness condition, the exact proximal-point iteration

\[
x_{k+1}=\arg\min_{z\in H}\Big\{F_H(z)+\frac{\|z-x_k\|^2}{2\gamma}\Big\},\qquad\gamma>0,
\]

satisfies

\[
\|x_{k+1}-x^*\|\le\|x_k-x^*\|-\gamma\alpha(x^*)
\]

whenever \(x_{k+1}\neq x^*\). Hence the method terminates at \(x^*\) in at most

\[
\left\lceil\frac{\|x_0-x^*\|}{\gamma\alpha(x^*)}\right\rceil
\]

exact iterations.

## 5. Algorithmic Consequence

The theorem gives a checkable netlist-level certificate for linear convergence of exact proximal/active-set methods on the unsmoothed HPWL objective. The certificate is:

1. connectedness of the within-tie graph \(\Gamma\); and
2. feasibility of the strict-positive convex-weight balancing system for \(-\lambda\nabla D(x^*)\).

The finite-convergence corollary then provides the explicit iteration bound.

## 6. Computational Validation

The following numerical experiments were integrated as supporting evidence:

- **LP reformulation.** The exact LP value of \(W(x)\) matches the direct max–min evaluation to machine precision.
- **Subdifferential formula.** Sampled extreme subgradients from the active-pin formula satisfy the defining subgradient inequality with zero violations.
- **Error-bound constant.** The quotient constant \(c\) is positive for connected pin graphs and zero for disconnected ones. The corrected bound \(c\ge w_{\min}\sqrt{\lambda_2(L_u)}\) held in all trials; the naive weighted-Fiedler bound was refuted.
- **Proximal vs subgradient.** The exact-proximal method showed near-finite convergence, while the subgradient method decayed slowly.

## 7. Verification Status

The final theorem and its proximal-point corollary passed `verify_overall` with `scope="final"`. All three verification dimensions passed with zero errors:

- **Assumption usage:** passed.
- **Calculation correctness:** passed.
- **Logical correctness:** passed.

Overall verdict: **correct**.

## 8. Limitations

The result assumes:

- a unique minimizer \(S=\{x^*\}\);
- exact one-axis HPWL;
- a smooth convex density penalty whose gradient lies in \(H\).

The non-singleton minimizer case is outside the scope of this verified classification.
