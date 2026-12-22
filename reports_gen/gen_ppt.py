# -*- coding: utf-8 -*-
"""Generate the stage-report PPT by EDITING the Tongji template's designed
slides in place (the design lives on each slide, so we keep the slides and
replace their text), then deleting unused slides and reordering."""
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.oxml.ns import qn

TPL = "/tmp/template.pptx"
OUT = "/tmp/汇报PPT.pptx"

prs = Presentation(TPL)

# ---------------------------------------------------------------- helpers
def walk(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # GROUP
            yield from walk(sh.shapes)
        else:
            yield sh

def texts(slide):
    return [sh for sh in walk(slide.shapes)
            if sh.has_text_frame and sh.text_frame.text.strip()]

def top(sh):
    return Emu(sh.top).inches if sh.top is not None else 99.0

def left(sh):
    return Emu(sh.left).inches if sh.left is not None else 99.0

def sort_tl(shapes):
    return sorted(shapes, key=lambda sh: (top(sh), left(sh)))

def set_text(sh, text, size=None, bold=None):
    tf = sh.text_frame
    tf.text = text
    for p in tf.paragraphs:
        for r in p.runs:
            if size is not None:
                r.font.size = Pt(size)
            if bold is not None:
                r.font.bold = bold

def find(slide, needle, top_lo=None, top_hi=None):
    out = []
    for sh in texts(slide):
        if needle in sh.text_frame.text:
            t = top(sh)
            if (top_lo is None or t >= top_lo) and (top_hi is None or t <= top_hi):
                out.append(sh)
    return sort_tl(out)

def set_title(slide, num, title, subtitle=None):
    """Edit the template's title group: number / 请输入本页标题 / 请在此输入副标题"""
    sub_done = False
    for sh in texts(slide):
        t = sh.text_frame.text.strip()
        if t == "01" and top(sh) < 0.6:
            set_text(sh, num, size=16, bold=True)
        elif "请输入本页标题" in t and top(sh) < 1.2:
            set_text(sh, title, size=26, bold=True)
        elif "请在此输入副标题" in t:
            if not sub_done:
                set_text(sh, subtitle if subtitle else "", size=14)
                sub_done = True
            else:
                set_text(sh, "", size=14)
    for sh in texts(slide):
        if "JUNE 12th" in sh.text_frame.text:
            set_text(sh, "2026.11", size=9)

def find_groups_containing(slide, needle):
    """Groups whose subtree contains a text with `needle`, sorted by (top,left)."""
    out = []
    for sh in slide.shapes:
        if sh.shape_type == 6:
            for inner in walk(sh.shapes):
                if inner.has_text_frame and needle in inner.text_frame.text:
                    out.append(sh)
                    break
    return sort_tl(out)

def fill_group(sh, title_text, desc_text, tsize=16, dsize=12):
    inners = [x for x in walk(sh.shapes) if x.has_text_frame and x.text_frame.text.strip()]
    titles = [x for x in inners if "主题点" in x.text_frame.text or "小标题" in x.text_frame.text
              or "请输入标题" in x.text_frame.text or "输入标题" in x.text_frame.text
              or "标题" in x.text_frame.text]
    descs = [x for x in inners if x not in titles]
    if titles:
        set_text(titles[0], title_text, size=tsize, bold=True)
    if descs:
        set_text(descs[0], desc_text, size=dsize)

def fill_rows(slide, rows, tsize=16, dsize=12):
    """rows: list of (title, desc); targets the N title/desc text pairs."""
    titles, seen = [], set()
    for needle in ("页面标题", "输入标题", "小标题"):
        for sh in find(slide, needle, top_lo=1.1):
            if id(sh) not in seen:
                seen.add(id(sh))
                titles.append(sh)
    titles = sort_tl(titles)
    descs = find(slide, "这里输入相关内容", top_lo=1.1)
    if not descs:
        descs = find(slide, "此处添加详细文本描述", top_lo=1.1)
    descs = sort_tl(descs)
    for i, (t, d) in enumerate(rows):
        if i < len(titles):
            set_text(titles[i], t, size=tsize, bold=True)
        if i < len(descs):
            set_text(descs[i], d, size=dsize)

# ---------------------------------------------------------------- slide bank (1-based)
SLIDES = list(prs.slides)
KEEP_ORDER = [1, 5, 9, 16, 17, 20, 7, 24, 25, 15, 19, 22, 27]
KEEP = set(KEEP_ORDER)

sldIdLst = prs.slides._sldIdLst
entries = {}
for i, sld in enumerate(list(sldIdLst), start=1):
    rId = sld.get(qn("r:id"))
    entries[i] = (rId, sld)
    sldIdLst.remove(sld)
for i in KEEP_ORDER:
    rId, sld = entries[i]
    sldIdLst.append(sld)
for i, (rId, sld) in entries.items():
    if i not in KEEP:
        prs.part.drop_rel(rId)

# ---------------------------------------------------------------- 1 封面
s = SLIDES[0]
for sh in texts(s):
    t = sh.text_frame.text.strip()
    if "同济大学论文开题答辩模板" in t:
        set_text(sh, "基于 Moonshine 智能体的非光滑全局布局优化研究", size=24, bold=True)
    elif t.startswith("答辩人"):
        set_text(sh, "答辩人：赵星宇", size=14)
    elif t.startswith("日期"):
        set_text(sh, "日期：2026-11", size=14)

# ---------------------------------------------------------------- 2 目录 (slide5, 2x2)
s = SLIDES[4]
set_title(s, "目录", "汇报提纲")
blocks = [
    ("01 选题与建模", "EDA 难题 5：非光滑全局布局优化"),
    ("02 技术路线", "Moonshine 智能体 + 二次开发"),
    ("03 运行与迭代", "质量门打回 → 自我反例 → 修复 → 验证通过"),
    ("04 成果与实验", "弱尖锐极小分类定理 + 4 个数值实验"),
]
for g, (t, d) in zip(find_groups_containing(s, "主题点"), blocks):
    fill_group(g, t, d)

# ---------------------------------------------------------------- 3 选题 (slide9, 4 rows)
s = SLIDES[8]
set_title(s, "01", "选题：EDA 专题第四期 · 难题 5", "华为“难题揭榜”25 道题中的选择")
blocks = [
    ("来源", "面向大规模 Global Placement 的非光滑优化建模与求解"),
    ("理由 1 · 数学纯度高", "精确非光滑凸优化，与优化方向对口"),
    ("理由 2 · 数据公开", "ISPD2005 + 开源求解器，可闭环实验"),
    ("理由 3 · 范式契合", "经典非光滑分析桥接 VLSI 布局问题"),
]
for g, (t, d) in zip(find_groups_containing(s, "主题点"), blocks):
    fill_group(g, t, d)

# ---------------------------------------------------------------- 4 问题建模 (slide16, 4 rows)
s = SLIDES[15]
set_title(s, "01", "问题的数学建模", None)
rows = [
    ("目标函数", "min F(x, y) = W(x, y) + λ·D(x, y)"),
    ("HPWL 精确非光滑", "W = Σ wₑ·(max xₚ − min xₚ + max yₚ − min yₚ)"),
    ("密度惩罚", "D = Σ max(ρ_b − ρ_t, 0)²"),
    ("核心挑战", "不平滑化 · 数值稳定 · 大规模可扩展"),
]
fill_rows(s, rows)

# ---------------------------------------------------------------- 5 技术路线 (slide17, 4 rows)
s = SLIDES[16]
set_title(s, "02", "技术路线：Moonshine + 二次开发", None)
rows = [
    ("智能体底座", "老师开发的 Moonshine（自主数学研究 agent）"),
    ("运行模式", "research 自主迭代 · 质量门 · 三级验证链"),
    ("二次开发", "问题文档 input + 4 个数值实验工具"),
    ("模型与环境", "DeepSeek v4-pro · conda 环境 · 独立运行目录"),
]
fill_rows(s, rows)

# ---------------------------------------------------------------- 6 迭代时间线 (slide20, 2x2)
s = SLIDES[19]
set_title(s, "03", "运行与迭代：完整闭环", "两轮全自主运行 · 30 + 25 次迭代")
rows = [
    ("v1 问题精化", "工程题 → 弱尖锐极小定理目标（4 条结构引理）"),
    ("质量门打回（0.64）", "平移不变性致球条件为空 → v2 商空间 H"),
    ("v3 被自我反例推翻", "星形网表：∂W(x*)={(1,1,−2)} 单点无内点"),
    ("v4.2 → 最终验证通过", "可检验条件版 · verify_overall 三维零错误"),
]
fill_rows(s, rows)

# ---------------------------------------------------------------- 7 自我纠错 (slide7, 3 cols)
s = SLIDES[6]
set_title(s, "03", "智能体的自我纠错", "汇报亮点")
blocks = [
    ("自己打回自己", "质量门发现平移不变性缺陷并给出修复要求"),
    ("自己推翻自己", "构造星形网表反例，failed_path 类型化落盘"),
    ("实验推翻引理", "朴素谱界被证伪，修正界被采纳进最终报告"),
]
# slide7 packs all three 主题点 into one group: edit texts directly
for sh, (t, d) in zip(find(s, "主题点"), blocks):
    set_text(sh, t, size=16, bold=True)
for sh, (t, d) in zip(find(s, "这里是正文"), blocks):
    set_text(sh, d, size=12)

# ---------------------------------------------------------------- 8 主定理 (slide24, 4 quadrants)
s = SLIDES[23]
set_title(s, "04", "主要成果：弱尖锐极小分类定理", "唯一极小点情形 · 已验证")
rows = [
    ("设定", "F_H = W + λD 于商空间 H，唯一极小点 x*"),
    ("定理", "弱尖锐 ⟺ −λ∇D(x*) ∈ int_H K₀"),
    ("可检验条件", "① within-tie 图连通　② 严格正凸权平衡系统"),
    ("尖锐常数", "活跃面支撑函数的内半径显式给出"),
]
fill_rows(s, rows)

# ---------------------------------------------------------------- 9 推论 (slide25, 4 quadrants)
s = SLIDES[24]
set_title(s, "04", "推论：不平滑化也可以很快", "精确近端点法的有限步收敛")
rows = [
    ("精确近端迭代", "xₖ₊₁ = argmin { F_H(z) + ‖z − xₖ‖²/2γ }"),
    ("收敛不等式", "‖xₖ₊₁ − x*‖ ≤ ‖xₖ − x*‖ − γ·α(x*)"),
    ("有限步上界", "至多 ⌈ ‖x₀ − x*‖ / (γα) ⌉ 次迭代终止"),
    ("意义", "网表级收敛证书：不平滑化求解的理论依据"),
]
fill_rows(s, rows)

# ---------------------------------------------------------------- 10 实验 (slide15, 4 diamonds)
s = SLIDES[14]
set_title(s, "05", "计算实验汇总", "agent 实际调用 · 全部通过")
diamonds = [sh for sh in texts(s) if sh.text_frame.text.strip().startswith("标题")]
diamonds = sort_tl(diamonds)
labels = ["exp1 重构", "exp2 次微分", "exp3 误差界", "exp4 算法"]
descs = [
    "LP 值 = 直接计算\n误差 ≤ 1.3e-15",
    "次梯度不等式\n零违反 PASS",
    "c>0 ⟺ 连通\n修正谱界确认",
    "近端 2 步→1e-13\n次梯度缓慢",
]
for sh, lab in zip(diamonds, labels):
    set_text(sh, lab, size=13, bold=True)
for g, d in zip(find_groups_containing(s, "这里输入相关内容")[:4] or [], descs):
    pass  # slide15 desc groups have no matching placeholder text; skip
# fallback: set text inside the four desc groups below the diamonds
grps = sort_tl([sh for sh in s.shapes if sh.shape_type == 6 and 4.2 < top(sh) < 6.4])
for g, d in zip(grps, descs):
    inners = [x for x in walk(g.shapes) if x.has_text_frame]
    if inners:
        set_text(inners[0], d, size=11)
    for x in inners[1:]:
        set_text(x, "", size=11)

# ---------------------------------------------------------------- 11 总结与后续 (slide19, SWOT)
s = SLIDES[18]
set_title(s, "06", "总结与后续工作", None)
for sh in texts(s):
    if sh.text_frame.text.strip() in ("S", "W", "O", "T"):
        set_text(sh, {"S": "①", "W": "②", "O": "③", "T": "④"}[sh.text_frame.text.strip()],
                 size=16, bold=True)
rows = [
    ("已完成", "选题建模 · 两轮迭代 · 分类定理 · 4 实验"),
    ("理论后续", "非单点极小集情形 · 二维 HPWL 联合模型"),
    ("工程后续", "ISPD2005 原型，与 DREAMPlace 对比"),
    ("交付物", "Word 初稿 · PPT · 代码与 PDF 上传 GitHub"),
]
fill_rows(s, rows)

# ---------------------------------------------------------------- 12 数据可追溯 (slide22, quadrants)
s = SLIDES[21]
set_title(s, "06", "迭代数据的可追溯性", None)
rows = [
    ("研究日志", "md 1185 行 · jsonl 99 条 · 7 类类型化视图"),
    ("原始轨迹", "session 消息流 / 工具事件流可检索复盘"),
    ("验证证据", "质量门审查意见 + 最终验证三维零错误"),
    ("资源消耗", "两轮运行约 ¥17（DeepSeek API）"),
]
fill_rows(s, rows)

# ---------------------------------------------------------------- 13 谢谢 (slide27)
s = SLIDES[26]
set_title(s, "", "谢谢！", "请各位老师、同学批评指正")
for sh in texts(s):
    if "空白也是一种美" in sh.text_frame.text:
        set_text(sh, "", size=28)
    elif "你的模板你做主" in sh.text_frame.text:
        set_text(sh, "", size=20)

prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides._sldIdLst))
