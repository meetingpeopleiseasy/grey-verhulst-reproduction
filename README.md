# grey-verhulst-reproduction

> 独立复现：Dong et al. (2026) 两阶段可靠性增长方法中的 **Stage 1（Grey Verhulst）**。
>
> 本项目**不是**通用可靠性预测软件，只实现并验收论文 Stage 1 的数值计算；Stage 2
> （Gompertz）经核对与论文自述公式不一致，未实现。

## 论文引用

Dong, W., Deng, S., Chen, C., Li, K., & Yang, Y. (2026).
Predicting residual fault times in reliability growth management under limited failure data set.
*Quality Technology & Quantitative Management*, 23(3), 458–474.

DOI: <https://doi.org/10.1080/16843703.2025.2515339>

> 本文档引用的页码为作者手稿 PDF（预印本）的印刷页码；出版版本的页码区间为 458–474。

## 复现状态

| 部分 | 状态 |
|---|---|
| Stage 1 — Grey Verhulst | ✅ 可复现（本仓库实现并验收） |
| Stage 2 — Gompertz | ❌ 论文报告参数/指标与自述公式不一致，未实现 |
| 完整数值实验 | ❌ 不可复现 |

Stage 2 的核心证据：按论文式 3–4 从 Table 2 数据应得 θ3≈0.949，而论文报告 0.965；
其 Table 3、Table 4 及最终预测故障时刻也无法由公开公式与数据重建。因此本仓库只覆盖 Stage 1。

## 数据来源与版权

- `data/table2.csv` 是从论文 **Table 2**（Section 5，预印本第 11 页）转录的 5 个观测点：
  故障编号 k、设计周期时长 t_k（天）、观测可靠度 R(t_k)。目标可靠度 R0\*=0.94 来自论文正文。
- 论文说明该数据转引自 Krasich, M., Quigley, J., & Walls, L. (2004)（本仓库未包含该文）。
- 本仓库**不**再分发论文 PDF、出版社 TeX 或图片原件，只保留必要的引用信息和上述 5 个数值
  的事实性转录。数值事实本身一般不受版权保护，但建议引用原始论文，并在自行进一步分发前
  核对数据的再分发条件。
- 代码是本仓库作者的独立实现，按 MIT 许可发布。

## 运行环境

- Python 3.9+
- NumPy（唯一第三方依赖）

安装依赖：

```bash
pip install -r requirements.txt
```

## 运行

```bash
python run_stage1.py
```

脚本会读取 `data/table2.csv`，估计 Grey Verhulst 参数，进行拟合与预测，并与论文报告值
逐项对照，生成：

- `outputs/stage1_report.md`：验收对照报告
- `outputs/stage1_comparison.csv`：逐点对照表

## 预期输出与验收结果

| 项目 | 本实现 | 论文报告 | 判定 |
|---|---|---|---|
| β1 | −0.5125 | −0.512 | ✅ |
| β2 | −0.5437 | −0.544 | ✅ |
| X^(0) | (0.768, 0.064, 0.035, 0.038, 0.011) | 同左 | ✅ |
| 拟合 x̂(1)(τ_k) | 0.768, 0.830, 0.871, 0.899, 0.916 | 0.768, 0.829, 0.871, 0.899, 0.916 | ✅（k=2 差 0.001） |
| ARE | 0.308% | 0.308% | ✅ |
| 预测 x̂(1)(τ6…τ10) | 0.926, 0.933, 0.937, 0.939, 0.940 | 0.926, 0.933, 0.937, 0.939, 0.941 | ✅（τ10 差 0.001） |
| 剩余故障数 m | 5 | 5 | ✅ |

两处 ±0.001 差异（k=2 拟合值、τ10 预测值）是论文的显示位舍入/笔误，不改变任何结论。
完整对照见 `outputs/stage1_report.md`。

## 公式到代码的对应

| 论文公式 | 预印本页码 | 代码 |
|---|---|---|
| 式 13 白化微分方程 | p.7 | 见 `src/grey_verhulst.py` docstring |
| 式 15 一次累加生成（1-AGO） | p.8 | `inverse_ago` |
| 式 16 背景值 Z^(1) | p.8 | `background_values` |
| 式 21–23 LSE 估计 β | p.8–9 | `estimate_beta` |
| 式 24 时间响应函数 | p.9 | `time_response` |
| 式 25–26 Δ_k 与 ARE | p.10 | `delta_k`、`are` |
| Table 1 Step 1.2 预测至目标 | p.11 | `predict_until_target` |

## 仓库结构

```text
grey-verhulst-reproduction/
├── README.md
├── requirements.txt
├── data/
│   └── table2.csv
├── src/
│   └── grey_verhulst.py
├── run_stage1.py
├── outputs/
│   ├── stage1_report.md
│   └── stage1_comparison.csv
└── LICENSE
```

## License

代码按 [MIT License](LICENSE) 发布。数据转录的归属说明见上文“数据来源与版权”。
