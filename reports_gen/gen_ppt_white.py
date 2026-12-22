# -*- coding: utf-8 -*-
"""White/black enhanced PPT v3: ALL visuals are native editable PowerPoint
objects — native charts (double-click to edit data), native shapes for the
timeline/architecture diagrams, native table."""
import json
import sys
import numpy as np
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION

sys.path.insert(0, "/tmp")
import gen_charts as gc  # reuse run_exp4 and log parsing helpers

TPL = "/tmp/template.pptx"
OUT = "/tmp/汇报PPT.pptx"

BLUE = RGBColor(0x1F, 0x4E, 0x9C)
ORANGE = RGBColor(0xC5, 0x5A, 0x11)
GREEN = RGBColor(0x2E, 0x7D, 0x32)
INK = RGBColor(0x33, 0x33, 0x33)
GRAY = RGBColor(0x59, 0x59, 0x59)
LIGHT_BLUE = RGBColor(0xDE, 0xEB, 0xF7)
LIGHT_ORANGE = RGBColor(0xFB, 0xE5, 0xD6)
LIGHT_GRAY = RGBColor(0xF2, 0xF2, 0xF2)
LIGHT_YELLOW = RGBColor(0xFF, 0xF2, 0xCC)
LIGHT_GREEN = RGBColor(0xE2, 0xEF, 0xDA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
EA_FONT = "微软雅黑"

prs = Presentation(TPL)
xml_slides = prs.slides._sldIdLst
for sld in list(xml_slides):
    rId = sld.get(qn("r:id"))
    prs.part.drop_rel(rId)
    xml_slides.remove(sld)

L_BLANK = prs.slide_layouts[6]

def slide():
    return prs.slides.add_slide(L_BLANK)

def style_run(r, size=16, bold=False, color=INK, italic=False, sub=False, sup=False):
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = EA_FONT
    rPr = r._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", EA_FONT)
    if sub:
        rPr.set("baseline", "-25000")
    if sup:
        rPr.set("baseline", "30000")
    return r

def tb(s, x, y, w, h, parts_list, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
       space_after=4, line_spacing=1.0):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    first = True
    for para_runs in parts_list:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        for t, fmt in para_runs:
            r = p.add_run()
            r.text = t
            style_run(r, size=fmt.get("s", 16), bold=fmt.get("b", False),
                      color=fmt.get("c", INK), sub=fmt.get("sub", False),
                      sup=fmt.get("sup", False))
    return box

def rect(s, x, y, w, h, fill, line=None, rounded=False, line_w=1.0):
    shp = s.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    return shp

def arrow(s, x, y, w, h, direction, color=GRAY):
    shape_map = {"right": MSO_SHAPE.RIGHT_ARROW, "down": MSO_SHAPE.DOWN_ARROW}
    shp = s.shapes.add_shape(shape_map[direction], Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp

def header(s, title, subtitle=None):
    rect(s, 0, 0, 13.333, 0.14, BLUE)
    rect(s, 0.5, 0.5, 0.16, 0.62, ORANGE)
    tb(s, 0.8, 0.42, 11.5, 0.7, [[(title, {"s": 25, "b": True, "c": BLUE})]])
    if subtitle:
        tb(s, 0.82, 1.06, 11.5, 0.4, [[(subtitle, {"s": 13, "c": GRAY})]])
    rect(s, 0.5, 1.52, 12.33, 0.016, RGBColor(0xD9, 0xD9, 0xD9))

def card(s, x, y, w, h, title, body, fill=LIGHT_BLUE, edge=BLUE,
         tsize=15, bsize=12, tcolor=BLUE):
    rect(s, x, y, w, h, fill, edge, rounded=True, line_w=1.2)
    paras = [[(title, {"s": tsize, "b": True, "c": tcolor})]]
    if isinstance(body, str):
        for line in body.split("\n"):
            paras.append([(line, {"s": bsize})])
    else:
        paras.append(body)
    tb(s, x + 0.18, y + 0.14, w - 0.36, h - 0.28, paras, space_after=2)

def style_chart(chart):
    chart.font.size = Pt(10)
    if chart.has_legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(10)
    va = chart.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE0, 0xE0, 0xE0)
    va.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    va.tick_labels.font.size = Pt(9)
    ca = chart.category_axis
    ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    ca.tick_labels.font.size = Pt(9)

# ================================================================ 1 封面
s = slide()
rect(s, 0, 0, 13.333, 0.22, BLUE)
rect(s, 0, 7.16, 13.333, 0.34, BLUE)
rect(s, 11.9, 6.55, 1.0, 1.0, ORANGE)
rect(s, 11.45, 6.1, 1.0, 1.0, LIGHT_ORANGE)
tb(s, 1.4, 2.15, 10.5, 1.6, [
    [("基于 Moonshine 智能体的", {"s": 34, "b": True, "c": INK})],
    [("非光滑全局布局优化研究", {"s": 34, "b": True, "c": BLUE})],
], align=PP_ALIGN.CENTER, space_after=2)
tb(s, 1.4, 3.85, 10.5, 0.6, [
    [("—— 课程阶段性汇报 · 智能体自主数学研究 ——", {"s": 16, "c": GRAY})],
], align=PP_ALIGN.CENTER)
rect(s, 5.67, 4.75, 2.0, 0.03, RGBColor(0xBF, 0xBF, 0xBF))
tb(s, 1.4, 5.15, 10.5, 0.6, [
    [("汇报人：赵星宇　　学号：__________　　日期：2026 年 11 月", {"s": 15, "c": GRAY})],
], align=PP_ALIGN.CENTER)

# ================================================================ 2 目录
s = slide()
header(s, "汇报提纲")
items = [
    ("01", "选题", "EDA 难题 5 · 非光滑全局布局优化"),
    ("02", "技术路线", "Moonshine 智能体 + 二次开发"),
    ("03", "运行与迭代", "质量门打回 → 自我反例 → 修复 → 验证"),
    ("04", "主要成果", "弱尖锐极小分类定理（已验证）"),
    ("05", "计算实验", "4 个数值实验 · 数据图 · 引理修正"),
    ("06", "总结与后续", "已完成工作与下一步方向"),
]
for i, (num, t, d) in enumerate(items):
    col, row = i % 2, i // 2
    x = 0.9 + col * 6.0
    y = 2.0 + row * 1.55
    rect(s, x, y, 0.72, 0.72, BLUE if i % 2 == 0 else ORANGE, rounded=True)
    tb(s, x, y + 0.06, 0.72, 0.6, [[(num, {"s": 17, "b": True, "c": WHITE})]],
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x + 0.95, y - 0.02, 4.9, 0.5, [[(t, {"s": 17, "b": True, "c": INK})]])
    tb(s, x + 0.95, y + 0.36, 4.9, 0.5, [[(d, {"s": 11.5, "c": GRAY})]])

# ================================================================ 3 选题
s = slide()
header(s, "选题：EDA 专题第四期 · 难题 5", "华为“难题揭榜”系列文档（6 份 / 25 道题）中的选择")
card(s, 0.7, 1.95, 11.9, 0.95, "问题",
     "面向大规模 Global Placement 的非光滑优化建模与求解 —— 不平滑化、直接求解精确非光滑模型",
     fill=LIGHT_ORANGE, edge=ORANGE, tsize=15, bsize=13, tcolor=ORANGE)
for i, (t, d) in enumerate([
    ("理由 1 · 数学纯度高", "核心是精确非光滑凸优化（HPWL 的 max-min 结构 + 分段密度惩罚），与优化方向完全对口"),
    ("理由 2 · 数据公开", "验证基准 ISPD2005 与 ePlace / DREAMPlace 均公开，课程范围内即可完成实验闭环"),
    ("理由 3 · 范式契合", "经典非光滑分析桥接 VLSI 布局问题，与 Moonshine 内置示范（Jacobian 猜想 → 神经网络）同套路"),
]):
    y = 3.15 + i * 1.12
    rect(s, 0.7, y, 0.14, 0.9, BLUE)
    tb(s, 1.05, y + 0.03, 11.4, 0.5, [[(t, {"s": 15, "b": True, "c": INK})]])
    tb(s, 1.05, y + 0.42, 11.4, 0.5, [[(d, {"s": 12, "c": GRAY})]])

# ================================================================ 4 建模
s = slide()
header(s, "问题的数学建模", "精确（不平滑化）的全局布局优化模型")
cards = [
    ("目标函数", [("min  F(x, y) = W(x, y) + λ·D(x, y)", {})]),
    ("HPWL 精确非光滑线长", [("W = Σ", {}), ("e∈E", {"sub": True}), (" w", {}), ("e", {"sub": True}),
                          ("·(max x", {}), ("p", {"sub": True}), (" − min x", {}), ("p", {"sub": True}),
                          (" + max y", {}), ("p", {"sub": True}), (" − min y", {}), ("p", {"sub": True}), (")", {})]),
    ("密度惩罚", [("D = Σ", {}), ("b", {"sub": True}), (" max(ρ", {}), ("b", {"sub": True}),
               (" − ρ", {}), ("t", {"sub": True}), (", 0)²", {})]),
    ("核心挑战", [("不平滑化 · 数值稳定 · 大规模可扩展；目标：HPWL 劣化 <1%、运行 ≤2×", {})]),
]
for i, (t, body) in enumerate(cards):
    col, row = i % 2, i // 2
    card(s, 0.7 + col * 6.15, 1.95 + row * 2.35, 5.85, 2.05, t, body,
         fill=LIGHT_BLUE if i != 3 else LIGHT_ORANGE, edge=BLUE if i != 3 else ORANGE,
         tsize=15, bsize=14, tcolor=BLUE if i != 3 else ORANGE)

# ================================================================ 5 技术路线（原生形状架构图）
s = slide()
header(s, "技术路线：Moonshine + 二次开发", "架构示意（每个框、箭头、文字均可单独编辑）")
def nbox(x, y, w, h, lines, fill, edge, bold=False, fs=11.5):
    rect(s, x, y, w, h, fill, edge, rounded=True, line_w=1.4)
    paras = [[(ln, {"s": fs, "b": bold, "c": INK})] for ln in lines]
    tb(s, x + 0.12, y + 0.08, w - 0.24, h - 0.16, paras, align=PP_ALIGN.CENTER,
       anchor=MSO_ANCHOR.MIDDLE, space_after=2)
nbox(0.7, 2.15, 2.5, 1.0, ["问题文档 input.md", "（选题建模）"], LIGHT_YELLOW, RGBColor(0xBF, 0x8F, 0x00))
nbox(3.95, 1.95, 3.5, 1.6, ["Moonshine 智能体", "research 自主迭代", "质量门 · 三级验证 · 研究日志"], LIGHT_BLUE, BLUE, bold=True, fs=12)
nbox(8.3, 2.15, 2.4, 1.0, ["DeepSeek v4-pro", "main / verification"], LIGHT_GREEN, GREEN)
nbox(3.95, 4.5, 3.5, 1.3, ["我们的二次开发", "4 个数值实验脚本（exp1~exp4）"], LIGHT_ORANGE, ORANGE, bold=True, fs=12)
nbox(0.7, 4.6, 2.5, 1.05, ["运行目录", "研究日志 · 会话轨迹"], LIGHT_GRAY, RGBColor(0x7F, 0x7F, 0x7F))
nbox(0.7, 6.15, 9.9, 0.85, ["产出：弱尖锐极小分类定理（已验证）· 最终研究报告 · 迭代过程全记录 · 代码 + 实验套件（GitHub）"], WHITE, GRAY, bold=True, fs=11)
arrow(s, 3.28, 2.48, 0.58, 0.24, "right", ORANGE)
arrow(s, 7.52, 2.48, 0.62, 0.24, "right", GRAY)
arrow(s, 5.55, 3.62, 0.26, 0.74, "down", ORANGE)
arrow(s, 3.28, 4.98, 0.58, 0.24, "right", GRAY)
arrow(s, 5.55, 5.85, 0.26, 0.26, "down", BLUE)

# ================================================================ 6 迭代时间线（原生形状）
s = slide()
header(s, "运行与迭代：完整闭环", "两轮全自主研究 · 30 + 25 次迭代 · 约 ¥17")
steps = [
    ("v1 问题精化", "工程题 → 弱尖锐极小定理目标", BLUE),
    ("质量门打回 0.64", "平移不变性致球条件为空", ORANGE),
    ("v2 商空间修复", "迁移到 H = {x : 1ᵀx = 0}", BLUE),
    ("v3 自造反例推翻", "星形网表 ∂W(x*)={(1,1,−2)}", ORANGE),
    ("v4.2 可检验条件", "within-tie 连通 + 凸权平衡", BLUE),
    ("最终验证通过", "verify_overall 三维零错误", GREEN),
]
rect(s, 0.7, 2.62, 11.9, 0.05, RGBColor(0xBF, 0xBF, 0xBF))
for i, (t, d, c) in enumerate(steps):
    x = 0.82 + i * 2.02
    shp = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(2.42), Inches(0.45), Inches(0.45))
    shp.fill.solid(); shp.fill.fore_color.rgb = c
    shp.line.color.rgb = WHITE; shp.line.width = Pt(2.0)
    shp.shadow.inherit = False
    if i < len(steps) - 1:
        arrow(s, x + 0.5, 2.53, 1.42, 0.22, "right", RGBColor(0xBF, 0xBF, 0xBF))
    up = (i % 2 == 0)
    ty = 1.42 if up else 3.1
    tb(s, x - 0.78, ty, 2.0, 0.4, [[(t, {"s": 12.5, "b": True, "c": c})]], align=PP_ALIGN.CENTER)
    tb(s, x - 0.78, ty + 0.36, 2.0, 0.95, [[(d, {"s": 9.5, "c": GRAY})]], align=PP_ALIGN.CENTER)
tb(s, 0.9, 5.65, 11.5, 1.0, [
    [("迭代亮点：", {"s": 13, "b": True, "c": BLUE}),
     ("质量门以 0.64 分打回 v1（平移不变性缺陷）→ 商空间修复 v2 → agent 自造反例推翻 v3 → v4.2 可检验条件版 → 最终验证三维零错误", {"s": 13, "c": INK})],
])

# ================================================================ 7 自我纠错
s = slide()
header(s, "智能体的自我纠错（汇报亮点）")
for i, (t, d) in enumerate([
    ("自己打回自己", "质量门发现平移不变性缺陷\n并给出修复要求"),
    ("自己推翻自己", "构造星形网表反例\n∂W(x*) = {(1,1,−2)} 单点无内点"),
    ("实验推翻引理", "朴素谱界被证伪\n修正界被采纳进最终报告"),
]):
    x = 0.7 + i * 4.1
    card(s, x, 1.95, 3.85, 1.7, t, d, tsize=15, bsize=12.5)
tb(s, 0.9, 4.1, 11.6, 2.6, [
    [("星形网表反例（agent 自造）：", {"s": 13, "b": True, "c": ORANGE})],
    [("V = {0,1,2}，线网 (0,2)、(1,2)，x* = (1,0,−1) ⟹ ∂W(x*) = {(1,1,−2)} 为单点集、无 H-内点", {"s": 15, "b": True, "c": INK})],
    [("", {"s": 6})],
    [("含义：连通的引脚网表并不能自动保证尖锐条件 —— “内部条件”必须是可检验条件而非自动结论；failed_path 与 counterexample 均类型化落盘", {"s": 12.5, "c": GRAY})],
])

# ================================================================ 8 主定理
s = slide()
header(s, "主要成果：弱尖锐极小分类定理", "唯一极小点情形 · 已通过最终验证")
tb(s, 0.9, 1.9, 11.5, 0.5, [
    [("设定：", {"s": 14, "b": True, "c": BLUE}),
     ("商空间 H = {x : 1", {"s": 14}), ("T", {"s": 14, "sup": True}),
     ("x = 0}，F", {"s": 14}), ("H", {"s": 14, "sub": True}),
     ("(x) = W(x) + λD(x)，唯一极小点 x*", {"s": 14})],
])
rect(s, 0.9, 2.55, 11.5, 1.15, LIGHT_BLUE, BLUE, rounded=True)
tb(s, 1.2, 2.72, 10.9, 0.85, [
    [("F", {"s": 20, "b": True}), ("H", {"s": 20, "b": True, "sub": True}),
     (" 在 x* 处弱尖锐极小", {"s": 20, "b": True}),
     ("　⟺　", {"s": 20, "b": True, "c": ORANGE}),
     ("−λ∇D(x*) ∈ int", {"s": 20, "b": True, "c": ORANGE}),
     ("H", {"s": 20, "b": True, "c": ORANGE, "sub": True}),
     (" K", {"s": 20, "b": True, "c": ORANGE}),
     ("0", {"s": 20, "b": True, "c": ORANGE, "sub": True})],
], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
for i, (t, d) in enumerate([
    ("可检验条件 (i)", "within-tie 图 Γ 连通"),
    ("可检验条件 (ii)", "严格正凸权平衡系统有解"),
    ("尖锐常数", "活跃面支撑函数的内半径显式给出"),
]):
    x = 0.9 + i * 3.92
    card(s, x, 4.05, 3.7, 1.3, t, d, tsize=14, bsize=12)
tb(s, 0.9, 5.75, 11.5, 1.0, [
    [("证明思路：", {"s": 13, "b": True, "c": BLUE}),
     ("商空间次微分 K₀ → Moreau–Rockafellar 分裂 → 弱尖锐证书（α·B_H ⊆ ∂F）→ 内部平移 → Γ 连通性 ⟺ 全维 → Rockafellar 相对内部和规则 → 支撑函数内半径 → 近端映射 firm 非扩张性（8 步）", {"s": 13, "c": INK})],
])

# ================================================================ 9 推论
s = slide()
header(s, "推论：不平滑化也可以很快", "精确近端点法的有限步收敛")
rect(s, 0.9, 1.95, 11.5, 1.3, LIGHT_GRAY, RGBColor(0xBF, 0xBF, 0xBF), rounded=True)
tb(s, 1.2, 2.1, 10.9, 1.05, [
    [("x", {"s": 17}), ("k+1", {"s": 17, "sub": True}), (" = argmin", {"s": 17}),
     ("z∈H", {"s": 17, "sub": True}), (" { F", {"s": 17}), ("H", {"s": 17, "sub": True}),
     ("(z) + ‖z − x", {"s": 17}), ("k", {"s": 17, "sub": True}), ("‖²/(2γ) }", {"s": 17})],
], space_after=6)
rect(s, 0.9, 3.55, 11.5, 1.15, LIGHT_BLUE, BLUE, rounded=True)
tb(s, 1.2, 3.72, 10.9, 0.85, [
    [("‖x", {"s": 18, "b": True}), ("k+1", {"s": 18, "b": True, "sub": True}),
     (" − x*‖ ≤ ‖x", {"s": 18, "b": True}), ("k", {"s": 18, "b": True, "sub": True}),
     (" − x*‖ − γ·α(x*)", {"s": 18, "b": True}),
     ("　⟹　至多 ⌈ ‖x", {"s": 18, "b": True, "c": ORANGE}),
     ("0", {"s": 18, "b": True, "c": ORANGE, "sub": True}),
     (" − x*‖ / (γα) ⌉ 次迭代终止", {"s": 18, "b": True, "c": ORANGE})],
], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.9, 5.1, 11.5, 1.6, [
    [("算法意义：", {"s": 14, "b": True, "c": BLUE}),
     ("定理给出网表级的可检验收敛证书（连通性检查 + 一个线性可行性系统）—— 为“不平滑化、直接求解精确模型”提供理论依据，正是华为难题的技术诉求方向。", {"s": 14, "c": INK})],
    [("验证状态：", {"s": 13, "b": True, "c": BLUE}),
     ("verify_overall(scope=\"final\") 假设使用 / 计算正确 / 逻辑正确 三个维度全部通过、零错误", {"s": 13, "c": GRAY})],
])

# ================================================================ 10 实验表格（原生表格）
s = slide()
header(s, "计算实验汇总", "agent 在第二轮运行中实际调用（run_python_script）")
rows = [
    ("exp1", "LP 重构验证：LP 值 = 直接 max-min 计算", "200 组随机网表，最大相对误差 1.3×10⁻¹⁵", "PASS"),
    ("exp2", "次微分公式验证（次梯度不等式）", "最大违反量 −1.4×10⁻¹⁴（数值零）", "PASS"),
    ("exp3", "误差界常数 c 与谱界对比", "c>0 ⟺ 引脚图连通；修正界全部成立；推翻朴素加权界", "PASS"),
    ("exp4", "精确近端 FISTA vs 次梯度法（非平滑目标）", "近端 2 次迭代 → 1×10⁻¹³；次梯度法缓慢下降", "PASS"),
]
tbl_shape = s.shapes.add_table(5, 4, Inches(0.7), Inches(1.95), Inches(11.9), Inches(3.6))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(1.1)
tbl.columns[1].width = Inches(4.4)
tbl.columns[2].width = Inches(5.0)
tbl.columns[3].width = Inches(1.4)
hdr = ["实验", "验证内容", "结果", "状态"]
for j, htxt in enumerate(hdr):
    c = tbl.cell(0, j)
    c.fill.solid(); c.fill.fore_color.rgb = BLUE
    c.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = htxt
    style_run(r, 14, True, WHITE)
for i, row in enumerate(rows, start=1):
    for j, val in enumerate(row):
        c = tbl.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = WHITE if i % 2 == 1 else LIGHT_GRAY
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if j in (0, 3) else PP_ALIGN.LEFT
        r = p.add_run(); r.text = val
        style_run(r, 12.5, j == 0, BLUE if j == 3 else INK, False)
tb(s, 0.9, 5.95, 11.5, 0.8, [
    [("关键发现：", {"s": 13, "b": True, "c": ORANGE}),
     ("exp3 推翻了研究笔记中的朴素加权 Fiedler 界，修正界 c ≥ w_min·√λ₂(无权 Laplacian) 被 agent 采纳进引理 4 与最终报告 —— 完整的“实验反哺理论”闭环。", {"s": 13, "c": INK})],
])

# ================================================================ 11 收敛数据（原生折线图）
s = slide()
header(s, "数据图 ①：收敛对比（实验 exp4 真实数据）", "原生图表：双击可编辑数据")
fista, subg = gc.run_exp4()
ks = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 40, 60, 100, 150, 200]
fvals = [max(float(fista[k - 1]), 1e-16) for k in ks]
svals = [max(float(subg[k - 1]), 1e-16) for k in ks]
cd = CategoryChartData()
cd.categories = [str(k) for k in ks]
cd.add_series("精确近端 FISTA（不平滑化）", fvals)
cd.add_series("次梯度法 O(1/√k)", svals)
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.6), Inches(1.9), Inches(7.9), Inches(4.5), cd)
chart = gf.chart
style_chart(chart)
chart.has_title = False
s1, s2 = chart.series[0], chart.series[1]
s1.format.line.color.rgb = BLUE; s1.format.line.width = Pt(2.5)
s2.format.line.color.rgb = ORANGE; s2.format.line.width = Pt(2.5)
# log scale on value axis
scaling = chart.value_axis._element.find(qn("c:scaling"))
lb = scaling.makeelement(qn("c:logBase"), {"val": "10"})
orient = scaling.find(qn("c:orientation"))
if orient is not None:
    orient.addprevious(lb)
else:
    scaling.append(lb)
chart.value_axis.tick_labels.number_format = "0.0E+0"
chart.value_axis.tick_labels.number_format_is_linked = False
chart.value_axis.has_minor_gridlines = False
card(s, 8.75, 2.0, 3.9, 4.4, "读图要点",
     "· 精确近端方法在“不平滑化”目标上 2 次迭代收敛到 1×10⁻¹³\n· 次梯度法同期仍在 10⁻¹ 量级缓慢下降\n· 支持定理推论：有限步 / 线性收敛\n· 纵轴为对数坐标",
     fill=LIGHT_BLUE, edge=BLUE, tsize=14, bsize=11.5)

# ================================================================ 12 误差界数据（原生柱状图）
s = slide()
header(s, "数据图 ②：误差界常数（实验 exp3 真实数据）", "原生图表：双击可编辑数据")
trials = ["Trial 3 (n=5)", "Trial 6 (n=4)", "Trial 9 (n=5)", "Trial 10 (n=7)"]
c_est = [1.4887, 0.5965, 1.6642, 0.8557]
bound = [0.7840, 0.4565, 1.1259, 0.4811]
naive = [None, 0.6811, None, None]
cd = CategoryChartData()
cd.categories = trials
cd.add_series("c（数值最小化，下估计）", c_est)
cd.add_series("修正界 w_min·√λ₂(无权)", bound)
cd.add_series("朴素加权界（被推翻）", naive)
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.9), Inches(7.9), Inches(4.5), cd)
chart = gf.chart
style_chart(chart)
chart.has_title = False
cs = chart.series
cs[0].format.fill.solid(); cs[0].format.fill.fore_color.rgb = BLUE
cs[1].format.fill.solid(); cs[1].format.fill.fore_color.rgb = RGBColor(0x9D, 0xC3, 0xE6)
cs[2].format.fill.solid(); cs[2].format.fill.fore_color.rgb = RGBColor(0xC0, 0x00, 0x00)
cs[2].format.line.color.rgb = RGBColor(0xC0, 0x00, 0x00)
card(s, 8.75, 2.0, 3.9, 4.4, "读图要点",
     "· 连通图上 c > 0，非连通图 c = 0（定理方向）\n· 修正界（浅蓝柱）在所有试验中 ≤ c（深蓝柱）\n· 红柱：朴素加权界 0.6811 被实验推翻（0.5965 < 0.6811）\n· 修正界被采纳进引理 4 与最终报告",
     fill=LIGHT_ORANGE, edge=ORANGE, tsize=14, bsize=11.5)

# ================================================================ 13 数据可追溯（原生条形图 + 统计块）
s = slide()
header(s, "迭代数据的可追溯性", "研究日志实际统计 + 关键数字")
path = "/tj-share/zbqin/moonshine-home/projects/eda_nonsmooth_gp/memory/research_log.jsonl"
counts = {}
with open(path, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            t = json.loads(line).get("type", "unknown")
            counts[t] = counts.get(t, 0) + 1
labels_cn = {
    "research_note": "研究笔记", "problem": "问题记录", "verification": "验证记录",
    "verified_conclusion": "已验证结论", "failed_path": "失败路径",
    "counterexample": "反例", "project_result": "项目级结果",
}
keys = [k for k in labels_cn if counts.get(k)]
labs = [labels_cn[k] for k in keys]
vals = [counts[k] for k in keys]
order = np.argsort(vals)[::-1]
labs = [labs[i] for i in order]
vals = [vals[i] for i in order]
cd = CategoryChartData()
cd.categories = labs
cd.add_series("记录条数", vals)
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(1.9), Inches(6.9), Inches(4.4), cd)
chart = gf.chart
style_chart(chart)
chart.has_title = False
chart.has_legend = False
bar = chart.series[0]
for i, lab in enumerate(labs):
    c = ORANGE if lab in ("反例", "失败路径") else BLUE
    bar.points[i].format.fill.solid()
    bar.points[i].format.fill.fore_color.rgb = c
stats = [
    ("1185 行", "research_log.md"),
    ("99 条", "jsonl 机器可读记录"),
    ("7 类", "类型化视图"),
    ("¥17", "两轮运行成本"),
]
for i, (num, lab) in enumerate(stats):
    col, row = i % 2, i // 2
    x = 8.15 + col * 2.55
    y = 2.0 + row * 2.3
    rect(s, x, y, 2.3, 2.0, LIGHT_BLUE, BLUE, rounded=True)
    tb(s, x + 0.1, y + 0.25, 2.1, 1.6, [
        [(num, {"s": 26, "b": True, "c": BLUE})],
        [(lab, {"s": 12, "c": GRAY})],
    ], align=PP_ALIGN.CENTER, space_after=2)
tb(s, 0.9, 6.35, 11.5, 0.7, [
    [("原始轨迹：session 消息流 / 工具事件流 / provider 轮次全部落盘，可按 session 检索复盘任意一轮；验证证据（质量门审查意见、最终验证结论）均可查。", {"s": 12, "c": GRAY})],
])

# ================================================================ 14 总结与后续
s = slide()
header(s, "总结与后续工作")
card(s, 0.7, 1.95, 5.8, 4.6, "已完成",
     "· 选题与建模：华为 EDA 难题 5 → 可攻的凸分析定理目标\n· 两轮全自主运行：完整迭代闭环\n· 主要成果：弱尖锐极小分类定理 + 有限步收敛推论（已验证）\n· 二次开发：问题文档 + 4 个数值实验\n· 交付物：Word 初稿 · PPT · 代码与 PDF（GitHub）",
     fill=LIGHT_BLUE, edge=BLUE, tsize=16, bsize=13)
card(s, 6.85, 1.95, 5.8, 4.6, "后续工作",
     "· 理论：非单点极小集情形的弱尖锐刻画（当前假设唯一极小点）\n· 理论：二维 HPWL 联合模型\n· 工程：ISPD2005 上实现基于精确近端的布局原型，与 DREAMPlace / ePlace 对比\n· 算法：自适应步长与不精确 prox 的收敛保证",
     fill=LIGHT_ORANGE, edge=ORANGE, tsize=16, bsize=13)

# ================================================================ 15 谢谢
s = slide()
rect(s, 0, 0, 13.333, 0.22, BLUE)
rect(s, 0, 7.16, 13.333, 0.34, BLUE)
rect(s, 11.9, 6.55, 1.0, 1.0, ORANGE)
tb(s, 1.4, 2.7, 10.5, 1.4, [
    [("谢 谢！", {"s": 44, "b": True, "c": BLUE})],
], align=PP_ALIGN.CENTER)
tb(s, 1.4, 4.15, 10.5, 0.7, [
    [("请各位老师、同学批评指正", {"s": 18, "c": GRAY})],
], align=PP_ALIGN.CENTER)

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides._sldIdLst))
