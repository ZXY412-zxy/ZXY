# 基于 Moonshine 智能体的非光滑全局布局优化研究

课程作业项目：基于开源智能体 **Moonshine**（[DeepMathLLM/Moonshine](https://github.com/DeepMathLLM/Moonshine)）进行二次开发，应用其自主研究能力开展数学研究，并体现智能体的运行与迭代结果。

## 作业要求（对照完成情况）

| 要求 | 完成情况 |
| --- | --- |
| 开发智能体，研究基础/应用数学的未解决问题，或提出新问题/新方法/新概念 | ✅ 智能体自主提出并证明了**新的**弱尖锐极小分类定理 |
| 允许基于开源智能体二次开发 | ✅ 问题文档 + 4 个数值实验工具 + 环境部署 |
| 允许没有完全解决原始问题 | ✅ 本工作聚焦理论核心，工程原型列为后续工作 |
| 必须体现智能体的运行与迭代结果 | ✅ 55 次全自主迭代全记录（质量门打回 → 自我反例 → 修复 → 最终验证零错误） |
| 运行迭代结果总结为 PDF，连同代码上传 GitHub | ✅ 见 `results/运行迭代结果总结.pdf` 与本仓库 |

## 选题

华为"难题揭榜"《EDA 专题第四期 · 难题 5：面向大规模 Global Placement 的非光滑优化建模与求解》。

精确（不平滑化）模型：

```
min  F(x, y) = W(x, y) + λ·D(x, y)

W(x, y) = Σ_{e∈E} w_e · ( max_{p∈e} x_p − min_{p∈e} x_p + max_{p∈e} y_p − min_{p∈e} y_p )
D(x, y) = Σ_b max( ρ_b(x, y) − ρ_t , 0 )²
```

## 主要成果（经 verify_overall 最终验证，三维度零错误）

**弱尖锐极小分类定理**：设商空间 `H = {x : 1ᵀx = 0}`，`F_H(x) = W(x) + λD(x)`，唯一极小点 `x*`。则 `F_H` 在 `x*` 处具有弱尖锐极小，当且仅当

```
−λ∇D(x*) ∈ int_H K₀ ，其中 K₀ = Σ_e w_e (Δ_{P_e} − Δ_{Q_e}) 为活跃面多胞形
```

等价于两个网表级可检验条件：
1. within-tie 图 Γ 连通；
2. 严格正凸权平衡系统有解。

**推论**：精确近端点法有限步收敛，迭代上界 `⌈ ‖x₀ − x*‖ / (γ·α(x*)) ⌉`，为"不平滑化直接求解"提供理论依据。

## 智能体运行与迭代（核心过程）

| 阶段 | 事件 |
| --- | --- |
| v1 | 工程题精化为弱尖锐极小定理目标（4 条结构引理） |
| 质量门 | `assess_problem_quality` 评分 0.64 **打回**：平移不变性致球条件为空 |
| v2 | 迁移至商空间 H = 1⊥ 修复 |
| v3 | 证明路线被智能体**自造反例**推翻（星形网表，∂W(x*) = {(1,1,−2)} 单点无内点） |
| v4.2 | 改为网表级可检验条件版 |
| 最终验证 | `verify_overall(scope="final")` 假设/计算/逻辑三维度零错误通过 |

## 目录结构

```
├── input_eda_nonsmooth_gp.md     # 选题问题文档（喂给智能体）
├── experiments/                  # 二次开发：4 个数值实验脚本（智能体实际调用）
│   ├── exp1_lp_reformulation.py  # LP 重构验证（PASS）
│   ├── exp2_subgradient.py       # 次微分公式验证（PASS）
│   ├── exp3_error_bound.py       # 误差界常数（推翻朴素谱界，修正界被采纳）
│   └── exp4_fista_vs_subgrad.py  # 精确近端 FISTA vs 次梯度（2 步收敛至 1e-13）
├── results/
│   ├── final_report.md           # 智能体生成的最终研究报告（英文）
│   └── 运行迭代结果总结.pdf       # 运行迭代结果总结（中文）
├── reports_gen/                  # 汇报材料生成脚本（Word / PPT / 图表 / 讲稿）
└── ...                           # Moonshine 智能体框架源码（老师开发，MIT 协议）
```

## 计算实验汇总

| 实验 | 验证内容 | 结果 | 状态 |
| --- | --- | --- | --- |
| exp1 | LP 重构：LP 值 = 直接 max-min 计算 | 200 组随机网表，最大相对误差 1.3×10⁻¹⁵ | PASS |
| exp2 | 次微分公式（次梯度不等式） | 最大违反量 −1.4×10⁻¹⁴（数值零） | PASS |
| exp3 | 误差界常数 c 与谱界对比 | c > 0 ⟺ 引脚图连通；修正界 c ≥ w_min·√λ₂(无权) 全部成立 | PASS |
| exp4 | 精确近端 FISTA vs 次梯度法 | 近端 2 次迭代 → 1×10⁻¹³；次梯度缓慢下降 | PASS |

## 迭代数据可追溯性

- 研究日志：`research_log.md` 1185 行；`research_log.jsonl` 99 条机器可读记录；7 类类型化视图（problem / verified_conclusion / verification / project_result / counterexample / failed_path / research_note）
- 原始轨迹：session 消息流 / 工具事件流 / provider 轮次全部落盘，可按 session 检索复盘任意一轮
- 运行环境：两轮全自主研究，30 + 25 次迭代；DeepSeek v4-pro 作为模型后端

## 复现方法

```bash
# 1. 安装（Python 3.9+，推荐 3.11）
pip install -e ".[all]" --no-build-isolation

# 2. 初始化运行目录并配置模型（任意 OpenAI 兼容接口）
python -m moonshine --home moonshine-home init
python -m moonshine --home moonshine-home provider --target main --openai-compatible
python -m moonshine --home moonshine-home provider --target main --base-url "https://api.deepseek.com/v1"
python -m moonshine --home moonshine-home provider --target main --model "your-model"
python -m moonshine --home moonshine-home provider --target main --set-api-key

# 3. 以本选题启动研究
python -m moonshine --home moonshine-home ask --mode research \
  --project eda_nonsmooth_gp --input-file input_eda_nonsmooth_gp.md \
  --max-iterations 30 "Read the staged input file as this project problem..."
```

## 后续工作

- 理论：非单点极小集情形的弱尖锐刻画；二维 HPWL 联合模型
- 工程：ISPD2005 上实现基于精确近端的布局原型，与 DREAMPlace / ePlace 对比
- 算法：自适应步长与不精确 prox 的收敛保证
