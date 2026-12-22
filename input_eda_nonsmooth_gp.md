## Section: Nonsmooth Optimization for Large-Scale VLSI Global Placement

### 1. Background and Motivation

Global placement (GP) is the core stage of the physical design flow of digital chips: given a netlist of instances (standard cells, macros) and hyperedge nets connecting their pins, assign positions $(x_i, y_i)$ to instances so that total wirelength is small while instances are spread out without overlap. GP quality drives downstream routing congestion, timing, and the final PPA (performance, power, area).

Mainstream GP solvers (ePlace, DREAMPlace, and industrial tools) rely on **smoothed approximations** of the exact placement objective to obtain differentiability, which enables Nesterov acceleration and GPU autodiff. Smoothing, however, distorts the true nonsmooth objective and can erase structural information. The open challenge (EDA special issue 4, Problem 5) asks for a **nonsmooth optimization framework** for GP that preserves structural fidelity while remaining numerically stable and scalable, validated on ISPD2005 benchmarks.

### 2. Exact Mathematical Model

Minimize over $(x, y) \in \mathbb{R}^{2n}$ (coordinates of $n$ instances):

$$F(x,y) = W(x,y) + \lambda D(x,y)$$

Wirelength — exact half-perimeter wirelength (HPWL), a nonsmooth convex piecewise-linear function:

$$W(x,y) = \sum_{e \in E} w_e \left( \max_{p \in e} x_p - \min_{p \in e} x_p + \max_{p \in e} y_p - \min_{p \in e} y_p \right)$$

Density penalty — exact overlap-aware penalty (bins $b$, target density $\rho_t$):

$$D(x,y) = \sum_{b \in B} \max\!\big(\rho_b(x,y) - \rho_t,\ 0\big)^2, \qquad \rho_b = \frac{\text{instance area in bin } b}{\text{bin area}}$$

Structural facts:
- $W$ is convex and piecewise-linear; each net term is a sum of two "range" functions $\max_p x_p - \min_p x_p$, i.e. an $\ell_1$-like max-min composition.
- $D$ is convex and differentiable; its gradient is Lipschitz.
- $F$ is convex but **nonsmooth**: the challenge is exactly to solve this model without smoothing it away.

### 3. Known Results and the Baseline Landscape

1. **ePlace** (Lu et al.): electrostatics-based smooth density model solved with Nesterov's method; does not use exact HPWL.
2. **DREAMPlace** (Lin et al.): differentiable (smoothed) wirelength and density with GPU acceleration; current state of the art in efficiency at scale.
3. **Zhu, Chen, Peng, Fan (2015)**: subgradient method applied to the exact HPWL model with exact overlap modeling; convergence speed and scalability suffer at million-variable scale.
4. **Liao et al. (2023)**: Moreau-envelope wirelength model — a stable, differentiable surrogate of HPWL; reports average >1% HPWL improvement (up to 5.4%) over smooth models, but is itself a smoothing.
5. **Yue, Dai, Yu (2024)**: stochastic subgradient with operator splitting and PyTorch on the exact absolute-value wirelength plus piecewise-linear overlap penalty; authors acknowledge the implementation lags baseline speed on large cases.

### 4. Nonsmooth Optimization Toolbox (bridge material)

- Subdifferential calculus for convex piecewise-linear functions; exact active-set characterizations.
- Moreau envelope and proximal operator: $e_\mu(f)(x) = \min_z \{ f(z) + \tfrac{1}{2\mu}\|z-x\|^2 \}$; $e_\mu(f)$ is differentiable with $(1/\mu)$-Lipschitz gradient; $\operatorname{prox}_{\mu f}$ has closed form for separable range/$\ell_1$-type terms.
- Proximal splitting: forward-backward, FISTA ($O(1/k^2)$), Douglas-Rachford / ADMM for $f + g$ decompositions.
- Bundle methods: strong convergence guarantees for nonsmooth convex problems; memory cost considerations.
- Nesterov smoothing: uniform approximation of nonsmooth objectives with $O(1/\varepsilon)$-type complexity tradeoffs.
- Duality: HPWL as a linear program; dual and $\varepsilon$-subgradient structure.

Rate facts: subgradient $O(1/\sqrt{k})$; proximal gradient $O(1/k)$; FISTA $O(1/k^2)$; bundle methods achieve linear convergence under sharpness/error-bound conditions.

### 5. Target and Research Tasks

Target metrics on ISPD2005 (8 cases): (1) no smoothing approximation of the objective; (2) no case crash; (3) average HPWL degradation within 1.0% of the chosen baseline; (4) overflow of the same order as baseline; (5) runtime within 2x of baseline at equal parallelism; (6) iteration count within 5x of baseline.

#### Task: research directions for the agent

- **Q1 (structure)**: Characterize the active-set / cone structure of HPWL. When do many nets share pin coordinates? Does the exact GP model admit a favorable dual formulation or decomposition (per-net, per-bin)?
- **Q2 (conjectures)**: Formulate and test conjectures, e.g.
  (a) a proximal scheme with exact separable prox for wirelength plus an FFT-based density operator converges at an accelerated rate on realistic GP instances;
  (b) Moreau-envelope smoothing with adaptively scheduled $\mu$ outperforms fixed-$\mu$ smoothing both in HPWL and runtime;
  (c) typical GP instances satisfy a sharpness / error-bound condition, implying linear convergence for a suitable nonsmooth method.
- **Q3 (method proposal)**: Design a new framework that combines exact nonsmooth modeling, scalable separable proximal operators, and acceleration; prove supporting lemmas (convergence, stability, per-iteration cost).
- **Q4 (computation)**: Run small-scale computational experiments (synthetic netlists, small ISPD2005 cases) with project Python scripts (numpy/scipy/sympy); use them to test conjectures and search for counterexamples.
- **Q5 (novelty)**: Explicitly record which components of the proposed method are genuinely new versus known (use the novelty-recording skill).
