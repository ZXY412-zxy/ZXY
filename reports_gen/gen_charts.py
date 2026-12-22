# -*- coding: utf-8 -*-
"""Generate charts for the stage-report PPT from REAL experiment/log data."""
import json
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fm.fontManager.addfont("/tmp/fonts/simhei.ttf")
plt.rcParams["font.family"] = "SimHei"
plt.rcParams["axes.unicode_minus"] = False

OUT = "/tmp/charts/"
BLUE = "#1F4E9C"
ORANGE = "#C55A11"
GRAY = "#595959"
LIGHT = "#DEEBF7"

sys.path.insert(0, "/tj-share/zbqin/moonshine-home/projects/eda_nonsmooth_gp/workspace")


# ---------------------------------------------------------------- fig1 timeline
def fig_timeline():
    steps = [
        ("v1 问题精化", "工程题 → 弱尖锐极小定理目标", "blue"),
        ("质量门打回 0.64", "平移不变性致球条件为空", "orange"),
        ("v2 商空间修复", "迁移到 H = {x : 1ᵀx = 0}", "blue"),
        ("v3 自造反例推翻", "星形网表 ∂W(x*)={(1,1,−2)}", "orange"),
        ("v4.2 可检验条件", "within-tie 连通 + 凸权平衡", "blue"),
        ("最终验证通过", "verify_overall 三维零错误", "green"),
    ]
    fig, ax = plt.subplots(figsize=(11.5, 3.1), dpi=200)
    ax.set_xlim(-0.3, 6.3)
    ax.set_ylim(-1.7, 1.9)
    ax.axis("off")
    y0 = 0.0
    ax.plot([-0.1, 6.0], [y0, y0], color="#BFBFBF", lw=2, zorder=1)
    for i, (title, desc, kind) in enumerate(steps):
        x = float(i)
        c = {"blue": BLUE, "orange": ORANGE, "green": "#2E7D32"}[kind]
        ax.plot([x], [y0], marker="o", ms=13, color=c, zorder=3, mec="white", mew=2)
        up = (i % 2 == 0)
        y_txt = 1.15 if up else -1.35
        ax.annotate("", xy=(x, y0 + (0.14 if up else -0.14)), xytext=(x, y_txt - (0.35 if up else -0.35)),
                    arrowprops=dict(arrowstyle="-", color="#BFBFBF", lw=1.2))
        ax.text(x, y_txt, title, ha="center", va="center", fontsize=12.5, fontweight="bold", color=c)
        ax.text(x, y_txt - (0.42 if up else -0.42), desc, ha="center", va="center", fontsize=9, color=GRAY)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 0.62, y0), xytext=(x + 0.38, y0),
                        arrowprops=dict(arrowstyle="-|>", color="#BFBFBF", lw=1.6))
    fig.savefig(OUT + "fig_timeline.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("fig_timeline done")


# ---------------------------------------------------------------- fig2 convergence (real exp4 data)
def hpwl(x, nets, weights):
    return sum(w * (max(x[p] for p in e) - min(x[p] for p in e))
               for e, w in zip(nets, weights))


def run_exp4(n=6, m=8, max_iter=200, seed=3):
    from scipy.optimize import minimize
    rng = np.random.default_rng(seed)
    nets, weights = [], []
    for _ in range(m):
        k = int(rng.integers(2, min(4, n) + 1))
        pins = list(rng.choice(n, size=k, replace=False))
        nets.append(pins)
        weights.append(float(rng.uniform(0.5, 2.0)))

    def prox_W(z, tau):
        nv = n + 2 * m
        def f(v):
            x = v[:n]; u = v[n:n+m]; l = v[n+m:]
            return float(np.dot(weights, u - l) + 0.5 / tau * np.sum((x - z) ** 2))
        cons = []
        for i, e in enumerate(nets):
            for p in e:
                cons.append({"type": "ineq", "fun": lambda v, i=i, p=p: v[n+i] - v[p]})
                cons.append({"type": "ineq", "fun": lambda v, i=i, p=p: v[p] - v[n+m+i]})
        x0 = np.concatenate([z, [max(z[p] for p in e) for e in nets],
                                [min(z[p] for p in e) for e in nets]])
        res = minimize(f, x0, method="SLSQP", constraints=cons,
                       options={"maxiter": 300, "ftol": 1e-12})
        return res.x[:n]

    def subgrad_W(x):
        g = np.zeros(n)
        for e, w in zip(nets, weights):
            pmax = [p for p in e if np.isclose(x[p], max(x[p] for p in e))][0]
            pmin = [p for p in e if np.isclose(x[p], min(x[p] for p in e))][0]
            g[pmax] += w; g[pmin] -= w
        return g

    x0 = np.random.default_rng(3).standard_normal(n)
    tau = 0.5
    xk = x0.copy(); yk = x0.copy(); tk = 1.0
    fista = []
    for _ in range(max_iter):
        z = yk
        x_new = prox_W(z, tau)
        t_new = (1 + np.sqrt(1 + 4 * tk**2)) / 2
        yk = x_new + ((tk - 1) / t_new) * (x_new - xk)
        xk, tk = x_new, t_new
        fista.append(hpwl(xk, nets, weights))
    xk = x0.copy()
    subg = []
    a0 = 1.0
    for k in range(max_iter):
        g = subgrad_W(xk)
        gn = np.linalg.norm(g)
        if gn < 1e-14:
            break
        xk = xk - (a0 / np.sqrt(k + 1)) * g / gn
        subg.append(hpwl(xk, nets, weights))
    return np.array(fista), np.array(subg)


def fig_convergence():
    fista, subg = run_exp4()
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=200)
    kf = np.arange(1, len(fista) + 1)
    ks = np.arange(1, len(subg) + 1)
    ax.semilogy(kf, np.maximum(fista, 1e-16), "-o", ms=4, color=BLUE, lw=2,
                label="精确近端 FISTA（不平滑化）")
    ax.semilogy(ks, np.maximum(subg, 1e-16), "-s", ms=4, color=ORANGE, lw=2,
                label="次梯度法 O(1/√k)")
    ax.set_xlabel("迭代次数 k", fontsize=12)
    ax.set_ylabel("目标值 W(x_k) − W*", fontsize=12)
    ax.legend(fontsize=10.5, frameon=False)
    ax.grid(True, which="both", ls=":", color="#DDDDDD")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("精确非光滑 HPWL 上的收敛对比（实验 exp4 真实数据）", fontsize=13, color=GRAY, pad=10)
    ax.annotate("2 次迭代 → 1×10⁻¹³", xy=(2, 1e-13), xytext=(30, 1e-8),
                fontsize=11, color=BLUE, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.2))
    fig.savefig(OUT + "fig_convergence.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("fig_convergence done")


# ---------------------------------------------------------------- fig3 error bound (real exp3 data)
def fig_errorbound():
    # measured values from exp3 (12 trials, seed 99): the 4 connected trials
    trials = ["Trial 3\n(n=5)", "Trial 6\n(n=4)", "Trial 9\n(n=5)", "Trial 10\n(n=7)"]
    c_est = [1.4887, 0.5965, 1.6642, 0.8557]
    bound = [0.7840, 0.4565, 1.1259, 0.4811]
    naive6 = 0.6811  # sqrt(lambda2 weighted) at trial 6, refuted
    x = np.arange(4)
    w = 0.34
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=200)
    ax.bar(x - w / 2, c_est, w, color=BLUE, label="c（数值最小化，下估计）")
    ax.bar(x + w / 2, bound, w, color="#9DC3E6", label="修正界 w_min·√λ₂(无权)")
    ax.plot([x[1] - 0.2, x[1] + 0.2], [naive6, naive6], color="red", lw=2)
    ax.plot(x[1], naive6, marker="D", color="red", ms=6)
    ax.annotate("朴素加权界 0.6811\n（被实验推翻）", xy=(x[1], naive6), xytext=(x[1] + 0.25, naive6 + 0.25),
                fontsize=10, color="red",
                arrowprops=dict(arrowstyle="->", color="red", lw=1))
    ax.set_xticks(x)
    ax.set_xticklabels(trials, fontsize=11)
    ax.set_ylabel("误差界常数", fontsize=12)
    ax.legend(fontsize=10.5, frameon=False, loc="upper left")
    ax.grid(True, axis="y", ls=":", color="#DDDDDD")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("误差界常数 c 与谱界对比（实验 exp3 真实数据）", fontsize=13, color=GRAY, pad=10)
    fig.savefig(OUT + "fig_errorbound.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("fig_errorbound done")


# ---------------------------------------------------------------- fig4 research log stats (real data)
def fig_logstats():
    path = "/tj-share/zbqin/moonshine-home/projects/eda_nonsmooth_gp/memory/research_log.jsonl"
    counts = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            t = rec.get("type", "unknown")
            counts[t] = counts.get(t, 0) + 1
    labels_cn = {
        "research_note": "研究笔记",
        "problem": "问题记录",
        "verification": "验证记录",
        "verified_conclusion": "已验证结论",
        "failed_path": "失败路径",
        "counterexample": "反例",
        "project_result": "项目级结果",
    }
    keys = [k for k in labels_cn if k in counts]
    vals = [counts[k] for k in keys]
    labs = [labels_cn[k] for k in keys]
    order = np.argsort(vals)[::-1]
    labs = [labs[i] for i in order]
    vals = [vals[i] for i in order]
    fig, ax = plt.subplots(figsize=(8.0, 4.2), dpi=200)
    colors = [BLUE] * len(vals)
    colors[labs.index("反例") if "反例" in labs else 0] = ORANGE
    colors[labs.index("失败路径") if "失败路径" in labs else 0] = ORANGE
    bars = ax.barh(labs, vals, color=colors, height=0.58)
    for b, v in zip(bars, vals):
        ax.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2, str(v),
                va="center", fontsize=11, fontweight="bold", color=GRAY)
    ax.set_xlabel("记录条数", fontsize=12)
    ax.grid(True, axis="x", ls=":", color="#DDDDDD")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("研究日志类型分布（research_log.jsonl 实际统计）", fontsize=13, color=GRAY, pad=10)
    fig.savefig(OUT + "fig_logstats.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("fig_logstats done:", dict(zip(labs, vals)))


# ---------------------------------------------------------------- fig5 architecture
def fig_arch():
    fig, ax = plt.subplots(figsize=(9.2, 5.0), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    def box(x, y, w, h, text, fc=LIGHT, ec=BLUE, fs=12, bold=False, tc="black"):
        b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
                           fc=fc, ec=ec, lw=1.6, zorder=2)
        ax.add_patch(b)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fs, fontweight="bold" if bold else "normal", color=tc, zorder=3)
        return (x, y, w, h)

    def arrow(p1, p2, text="", color=GRAY):
        a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=16,
                            lw=1.6, color=color, zorder=1)
        ax.add_patch(a)
        if text:
            ax.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 0.12, text,
                    ha="center", fontsize=9.5, color=GRAY, zorder=3)

    box(0.4, 3.9, 2.6, 1.0, "问题文档\ninput.md\n（选题建模）", fc="#FFF2CC", ec="#BF8F00")
    box(4.1, 3.7, 3.3, 1.5, "Moonshine 智能体\n（research 自主迭代）\n质量门 · 三级验证 · 研究日志", fc=LIGHT, ec=BLUE, bold=True)
    box(8.6, 3.9, 2.4, 1.0, "DeepSeek v4-pro\n（main / verification）", fc="#E2EFDA", ec="#548235")
    box(4.1, 1.6, 3.3, 1.2, "我们的二次开发\n4 个数值实验脚本\n（exp1 ~ exp4）", fc="#FBE5D6", ec=ORANGE, bold=True)
    box(0.4, 1.6, 2.6, 1.0, "运行目录\n研究日志 · 会话轨迹\n（tj-share 网络盘）", fc="#EDEDED", ec="#7F7F7F")
    box(0.4, 0.25, 10.0, 0.9, "产 出：弱尖锐极小分类定理（已验证）· 最终研究报告 · 迭代过程全记录 · 代码 + 实验套件（GitHub）",
        fc="white", ec=GRAY, fs=11.5, bold=True)
    arrow((3.05, 4.4), (4.05, 4.45), "喂入")
    arrow((7.45, 4.45), (8.55, 4.4), "调用")
    arrow((5.75, 3.66), (5.75, 2.85), "工具调用")
    arrow((3.05, 2.1), (4.05, 2.1), "挂载")
    arrow((5.75, 1.6), (5.0, 1.28))
    fig.savefig(OUT + "fig_arch.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("fig_arch done")


if __name__ == "__main__":
    fig_timeline()
    fig_convergence()
    fig_errorbound()
    fig_logstats()
    fig_arch()
    print("ALL CHARTS DONE")
