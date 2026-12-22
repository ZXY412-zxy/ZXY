# -*- coding: utf-8 -*-
"""Generate the stage-report draft (Word) for the Moonshine course project."""
import docx
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

OUT = "/tmp/汇报初稿.docx"

doc = Document()

# ---------- base styles ----------
def set_font(style, ascii_font, ea_font, size=None, bold=None, color=None):
    style.font.name = ascii_font
    style.element.rPr.rFonts.set(qn("w:eastAsia"), ea_font)
    if size: style.font.size = Pt(size)
    if bold is not None: style.font.bold = bold
    if color: style.font.color.rgb = RGBColor(*color)

set_font(doc.styles["Normal"], "Times New Roman", "宋体", 12)
for h, sz in [("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12.5)]:
    set_font(doc.styles[h], "Times New Roman", "黑体", sz, True, (0, 0, 0))

# ---------- helpers ----------
def p(text="", style=None, align=None, space_after=6, indent=None):
    par = doc.add_paragraph(style=style)
    if align is not None: par.alignment = align
    par.paragraph_format.space_after = Pt(space_after)
    if indent is not None: par.paragraph_format.left_indent = Cm(indent)
    if text: par.add_run(text)
    return par

def h1(t): return p(t, "Heading 1", space_after=10)
def h2(t): return p(t, "Heading 2", space_after=8)

def bullet(text, level=0):
    par = doc.add_paragraph(style="List Bullet")
    par.paragraph_format.left_indent = Cm(0.75 + 0.75 * level)
    par.add_run(text)
    return par

# parts: list of (text, fmt) where fmt is a string of flags: b, i, sub, sup
def rich(par, parts, size=None):
    for t, fmt in parts:
        r = par.add_run(t)
        r.bold = "b" in fmt
        r.italic = "i" in fmt
        if "sub" in fmt: r.font.subscript = True
        if "sup" in fmt: r.font.superscript = True
        if size: r.font.size = Pt(size)
    return par

def formula(parts, center=True):
    par = doc.add_paragraph()
    if center: par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(6)
    par.paragraph_format.space_before = Pt(2)
    rich(par, parts, size=12)
    return par

def code_line(text):
    par = doc.add_paragraph()
    r = par.add_run(text)
    r.font.name = "Consolas"
    r.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    r.font.size = Pt(10)
    par.paragraph_format.space_after = Pt(2)
    return par

# ================= TITLE =================
tp = p("基于 Moonshine 智能体的非光滑全局布局优化研究", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
for r in tp.runs:
    r.bold = True
    r.font.size = Pt(20)
sp = p("—— 课程阶段性汇报初稿 ——", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
for r in sp.runs: r.font.size = Pt(13)
meta = p("汇报人：赵星宇　　学号：__________　　日期：2026 年 11 月", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)

# ================= 1 =================
h1("一、任务概述")
p("本课程作业要求：开发一个智能体，应用它研究基础数学/应用数学的某个未解决问题，或提出新问题/新方法/新概念；允许基于开源的智能体进行二次开发；不要求完全解决原始问题，但必须体现智能体的运行与迭代结果；运行迭代结果总结为 PDF，连同代码一并上传至个人 GitHub 账号。")
p("本工作以老师开发的 Moonshine（github.com/DeepMathLLM/Moonshine，自主数学研究智能体）为基础进行二次开发，围绕一个应用数学难题开展两轮全自主研究运行，产出了一个经过最终验证的分类定理，并完成了配套的数值实验与代码整理。")

# ================= 2 =================
h1("二、选题：EDA 专题第四期 · 难题 5")
h2("2.1 问题来源")
p("从华为“难题揭榜”系列文档（EDA 专题第四期、太平洋会战第七期、终端硬工黄大年难题第八期、HarmonyOS 难题第七期、硬件工程领域第十九期，共 25 道题）中，选定《EDA 专题第四期 · 难题 5：面向大规模 Global Placement 的非光滑优化建模与求解》。")
h2("2.2 选题理由")
bullet("数学纯度高：核心是精确非光滑凸优化——HPWL 线长的 L1 型 max-min 结构与分段密度惩罚，与本人的优化方向完全对口；")
bullet("数据与基准公开：验证基准 ISPD2005 与开源求解器 ePlace/DREAMPlace 均为公开资源，课程作业范围内即可开展完整的计算实验闭环（多数其他难题依赖华为内部数据集，无法触达）；")
bullet("与 Moonshine 的“桥接”研究范式契合：经典非光滑分析（次微分、Moreau 包络、弱尖锐极小理论）桥接到 VLSI 布局问题，与仓库内置示范（Jacobian 猜想 → 神经网络映射）同一套路。")
h2("2.3 问题的数学建模")
p("全局布局问题：为网表（实例集合 V，超边线网集合 E，权重 w_e > 0）中每个实例分配坐标 (x, y)，在满足密度（不重叠）约束的同时最小化线长。精确（不平滑化）模型为：")
formula([("min  F(x, y) = W(x, y) + λ·D(x, y)", "")])
p("其中 HPWL 半周长线长（每根线网在两个坐标轴上的跨度之和）：")
formula([("W(x, y) = Σ", ""), ("e∈E", "sub"), (" w", ""), ("e", "sub"), (" · [ max", ""), ("p∈e", "sub"), (" x", ""), ("p", "sub"), (" − min", ""), ("p∈e", "sub"), (" x", ""), ("p", "sub"), (" + max", ""), ("p∈e", "sub"), (" y", ""), ("p", "sub"), (" − min", ""), ("p∈e", "sub"), (" y", ""), ("p", "sub"), (" ]", "")])
p("W 是凸的分段线性函数（非光滑）；密度惩罚（网格 bin b、目标密度 ρ_t）：")
formula([("D(x, y) = Σ", ""), ("b", "sub"), (" max( ρ", ""), ("b", "sub"), ("(x, y) − ρ", ""), ("t", "sub"), (", 0 )²", "")])
p("技术指标（原难题）：ISPD2005 共 8 个 case 上不使用平滑近似、平均 HPWL 劣化 < 1.0%、overflow 与 baseline 同量级、运行时间 ≤ 2×、迭代次数 ≤ 5×。本工作不追求工程级求解器，而是把问题的理论核心提炼为可验证的数学定理（见第五节）。")

# ================= 3 =================
h1("三、技术路线与二次开发")
h2("3.1 运行环境")
bullet("服务器部署：conda 独立环境（Python 3.11），Moonshine 源码 + 运行目录（projects/sessions/knowledge 等全部运行时数据）；")
bullet("模型接入：DeepSeek v4-pro 作为 main 与 verification provider（OpenAI 兼容接口），离线模式可用于结构检查；")
bullet("运行方式：research 模式自主迭代（ask 单发式，max-iterations 30 / 25），全程记录研究日志与原始会话轨迹。")
h2("3.2 二次开发内容")
bullet("问题文档：将华为难题改写为 agent 可读的 input 文档——精确模型、5 条 baseline（ePlace / DREAMPlace / 次梯度法 / Moreau 包络 / 随机优化）、非光滑工具箱（临近算子、FISTA、束方法、Nesterov 平滑）、5 个研究任务（Q1 结构刻画 ~ Q5 新颖性记录）；")
bullet("数值实验套件（4 个 Python 脚本，作为项目工具供 agent 调用）：exp1 LP 重构验证、exp2 次微分公式验证、exp3 误差界常数数值计算、exp4 精确近端 FISTA 与次梯度法收敛对比；")
bullet("验证链配置：质量门 assess_problem_quality → 中间验证 verify_* → 最终验证 verify_overall(scope=\"final\")。")

# ================= 4 =================
h1("四、智能体的运行与迭代过程（核心章节）")
p("两轮研究运行（第一轮 30 次自主迭代，第二轮 25 次），完整走过了“提出问题 → 被自己的质量门打回 → 修复 → 证伪自己的路线 → 再修复 → 通过最终验证”的闭环。")
h2("4.1 第一轮：问题精化与三次自我修正")
bullet("v1（精化）：把工程题提炼为一个凸分析定理目标——精确 HPWL + 密度惩罚的弱尖锐极小（weak sharp minimum）⟹ 非光滑方法线性收敛，并规划了 4 条结构引理（支撑函数表示、LP 对偶、次微分公式、误差界）。")
bullet("质量门打回：assess_problem_quality 评分 0.64 未通过。审查意见指出致命缺陷：HPWL 平移不变（W(x + c·1) = W(x)）导致所提“球条件”在 Rⁿ 中是空条件；同时 FISTA 收敛声明过宽、缺少可检验判据。")
bullet("v2（修复）：将整个问题迁移到商空间 H = {x : 1ᵀx = 0} 上重新表述，消除平移退化。")
bullet("v3 路线被自我反例推翻：agent 曾试图证明“连通网表 ⟹ 尖锐条件自动成立”，随后自己构造了反例——星形网表 V={0,1,2}，线网 (0,2)、(1,2)，在 x*=(1,0,−1) 处 ∂W(x*)={(1,1,−2)} 是单点集、无 H-内点。该路线被记入 failed_path，反例单独存档。")
bullet("v4.2（可检验条件版）：把“内部条件”从自动结论改为网表级可检验条件（within-tie 图连通性 + 严格正凸权平衡系统），成为最终定理的雏形。")
h2("4.2 第二轮：实验整合与最终验证")
bullet("执行 4 个数值实验脚本并整合结果；其中 exp3 推翻了研究笔记中朴素谱界 c ≥ √λ₂(加权 Laplacian)，确认修正界 c ≥ w_min·√λ₂(无权 Laplacian)——该修正被 agent 采纳并写入引理 4 与最终报告；")
bullet("提交修正后的候选问题并通过质量门；")
bullet("组装主定理与 8 步证明，运行 verify_overall(scope=\"final\")：假设使用、计算、逻辑三个维度全部通过、零错误；")
bullet("自动生成最终研究报告（projects/eda_nonsmooth_gp/reports/）。")

# ================= 5 =================
h1("五、主要成果：弱尖锐极小分类定理")
h2("5.1 定理陈述")
p("设 n ≥ 2，H = {x ∈ Rⁿ : 1ᵀx = 0}，G=(V,E,w) 为加权引脚超图。精确单轴 HPWL 为 W(x) = Σ_e w_e (max_{p∈e} x_p − min_{p∈e} x_p)；D: H → R 为凸且 C¹、∇D(x) ∈ H；λ > 0；F_H(x) = W(x) + λD(x)。假设（A1）S = argmin F_H 为单点集 {x*}；（A2）F_H 在 S 上具有全局弱尖锐极小。对每个线网 e 定义活跃引脚集 P_e = argmax_{p∈e} x*_p、Q_e = argmin_{p∈e} x*_p，及活跃面多胞形：")
formula([("K", ""), ("0", "sub"), (" = Σ", ""), ("e∈E", "sub"), (" w", ""), ("e", "sub"), (" ( Δ", ""), ("P_e", "sub"), (" − Δ", ""), ("Q_e", "sub"), (" ) ,　Δ", ""), ("P", "sub"), (" = { v : v", ""), ("p", "sub"), (" ≥ 0, Σ", ""), ("p∈P", "sub"), (" v", ""), ("p", "sub"), (" = 1 }", "")])
p("令 Γ 为 within-tie 图：顶点集 V，若 v、w 同属某个 P_e 或某个 Q_e 则连边。")
p("主定理（等价刻画）：F_H 在 x* 处具有弱尖锐极小，当且仅当")
formula([("−λ·∇D(x*) ∈ int", ""), ("H", "sub"), (" K", ""), ("0", "sub"), ("　（K", ""), ("0", "sub"), (" 在 H 中的内部）", "")])
p("该内部条件又等价于两个可检验条件：(i) within-tie 图 Γ 连通；(ii) 存在严格正权重 a_p^(e) > 0（p ∈ P_e）、b_q^(e) > 0（q ∈ Q_e），Σ_p a_p^(e) = Σ_q b_q^(e) = 1，使得")
formula([("−λ·∇D(x*) = Σ", ""), ("e", "sub"), (" w", ""), ("e", "sub"), (" [ Σ", ""), ("p∈P_e", "sub"), (" a", ""), ("p", "sup"), ("(e)", "sup"), (" e", ""), ("p", "sub"), (" − Σ", ""), ("q∈Q_e", "sub"), (" b", ""), ("q", "sup"), ("(e)", "sup"), (" e", ""), ("q", "sub"), (" ]", "")])
p("此时一个有效的尖锐常数是（活跃面支撑函数的内半径）：")
formula([("α(x*) = min", ""), ("h∈H, ‖h‖=1", "sub"), (" [ Σ", ""), ("e", "sub"), (" w", ""), ("e", "sub"), (" ( max", ""), ("p∈P_e", "sub"), (" h", ""), ("p", "sub"), (" − min", ""), ("q∈Q_e", "sub"), (" h", ""), ("q", "sub"), (" ) + λ⟨∇D(x*), h⟩ ] > 0", "")])
h2("5.2 推论：精确近端点法的有限步收敛")
p("在定理的弱尖锐条件下，精确近端点迭代 x_{k+1} = argmin_{z∈H} { F_H(z) + ‖z − x_k‖²/(2γ) }（γ > 0）满足：")
formula([("‖x", ""), ("k+1", "sub"), (" − x*‖ ≤ ‖x", ""), ("k", "sub"), (" − x*‖ − γ·α(x*)　（只要 x", ""), ("k+1", "sub"), (" ≠ x*）", "")])
p("因此方法至多经过 ⌈ ‖x₀ − x*‖ / (γ·α(x*)) ⌉ 次精确迭代即可到达 x*。算法意义上，定理给出了一个网表级的可检验证书（连通性 + 一个线性可行性系统），为“不平滑化、直接求解精确模型”提供了理论依据——这正是华为难题的技术诉求方向。")
h2("5.3 证明思路（8 步）")
bullet("Step 1（商空间次微分）：由平移不变性，∂W(x*) ⊂ H，且 ∂_H(W|_H)(x*) = ∂W(x*) = K₀；")
bullet("Step 2（Moreau–Rockafellar 分裂）：∂_H F_H(x*) = K₀ + λ∇D(x*)；")
bullet("Step 3（尖锐证书）：唯一极小点下，弱尖锐 ⟺ ∃α > 0，α·B_H(0,1) ⊆ ∂_H F_H(x*)；")
bullet("Step 4（内部平移）：球包含 ⟺ 0 ∈ int_H(K₀ + λ∇D(x*)) ⟺ −λ∇D(x*) ∈ int_H K₀；")
bullet("Step 5（全维与连通性）：K₀ 的方向空间由 P_e 内、Q_e 内的差向量生成，恰为 Γ 的边方向，故 K₀ 在 H 中全维 ⟺ Γ 连通；")
bullet("Step 6（相对内部）：Γ 连通时 aff K₀ = H，int_H K₀ = ri K₀，由 Rockafellar 相对内部和规则，−λ∇D(x*) ∈ ri K₀ ⟺ 严格正凸权平衡表示（条件 ii）；")
bullet("Step 7（尖锐常数）：K₀ 的支撑函数给出 α(x*) 的显示公式；")
bullet("Step 8（有限收敛）：次梯度不等式 + 近端映射的 firm 非扩张性 ⇒ 每次迭代距离至少下降 γ·α(x*)。")
p("定理的局限（已在报告中声明）：假设唯一极小点、单轴 HPWL、光滑凸密度且梯度在 H 内；非单点极小集情形不在本次已验证结论范围内。")

# ================= 6 =================
h1("六、计算实验")
p("二次开发的计算实验套件由智能体在第二轮运行中实际调用（run_python_script），结果全部整合进最终报告：")
bullet("exp1（LP 重构验证）：精确 LP 重构 W(x) = min_{u,l} Σ w_e(u_e − l_e) s.t. u_e ≥ x_p ≥ l_e 与直接 max-min 计算一致，200 组随机网表最大相对误差 1.3×10⁻¹⁵ —— PASS；")
bullet("exp2（次微分公式验证）：活跃引脚公式给出的极端次梯度满足次微分不等式，最大违反量 −1.4×10⁻¹⁴（数值零）—— PASS；")
bullet("exp3（误差界常数）：c = min_{h∈H,‖h‖=1} W(h) > 0 当且仅当引脚图连通；朴素界 c ≥ √λ₂(加权) 被数值反例推翻，修正界 c ≥ w_min·√λ₂(无权 Laplacian) 在全部连通试验中成立（比值 1.3~1.9）—— 修正引理 4；")
bullet("exp4（算法对比）：精确近端 FISTA 在非平滑目标上 2 次迭代收敛至 1×10⁻¹³，次梯度法同期仍在 10⁻¹ 量级缓慢下降 —— 支持有限步/线性收敛推论。")

# ================= 7 =================
h1("七、迭代数据的可追溯性")
bullet("研究日志：research_log.md 1185 行；research_log.jsonl 99 条机器可读记录；按类型分组视图 7 类（problem / verified_conclusion / verification / project_result / counterexample / failed_path / research_note）齐全；")
bullet("原始轨迹：session 消息流、工具事件流、provider 轮次、上下文摘要全部落盘，可按 session 检索复盘任意一轮；")
bullet("验证证据：质量门审查意见、最终 verify_overall 三维零错误结论均可查；")
bullet("资源消耗：两轮运行 + 修复开销共约 ¥17（DeepSeek API）。")

# ================= 8 =================
h1("八、后续工作")
bullet("非单点极小集情形：当前定理假设 S = {x*}，多极小点情形的弱尖锐刻画（退化面族 + 一致性条件）是自然的下一步；")
bullet("二维 HPWL：x/y 两轴耦合后的联合模型（当前为单轴版本）；")
bullet("工程原型：在 ISPD2005 公开 benchmark 上实现基于精确近端的非光滑布局原型，与 DREAMPlace/ePlace 对比 HPWL 与运行时间；")
bullet("自适应步长与不精确 prox：消除“精确近端 oracle”假设，分析误差容限下的收敛保证。")

# ================= 附 =================
h1("附录：交付物清单")
bullet("代码仓库：Moonshine 基础框架 + 问题文档 input_eda_nonsmooth_gp.md + 实验套件 experiments/（4 脚本）+ 文档生成脚本 reports_gen/；")
bullet("研究产出：最终研究报告（Markdown，可转 PDF）、研究日志全量导出；")
bullet("本汇报：Word 初稿 + PPT 演示稿。")

doc.save(OUT)
print("saved", OUT)
