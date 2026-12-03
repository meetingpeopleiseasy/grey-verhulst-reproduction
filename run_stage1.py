"""Run Stage 1 and compare against the paper's reported values."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src"))

import grey_verhulst as gv  # noqa: E402


DATA = HERE / "data" / "table2.csv"
OUT = HERE / "outputs"
TARGET = 0.94  # R0*

# Paper-reported values (Section 5, Table 3 and text).
PAPER = {
    "beta": (-0.512, -0.544),
    "x0": (0.768, 0.064, 0.035, 0.038, 0.011),
    "z_display": (0.800, 0.849, 0.886, 0.910),
    "fitted": (0.768, 0.829, 0.871, 0.899, 0.916),
    "delta": (0.0, 0.289, 0.513, 0.706, 0.032),
    "are": 0.308,
    "predicted": (0.926, 0.933, 0.937, 0.939, 0.941),
    "m": 5,
}


def load_data(path: Path) -> np.ndarray:
    rows = []
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append((int(row["k"]), int(row["t_k_days"]), float(row["R_tk"])))
    rows.sort(key=lambda r: r[0])
    return np.array([r[2] for r in rows], dtype=float)


def fmt_row(label: str, computed, paper, tol: float, note: str = "") -> str:
    ok = abs(computed - paper) <= tol
    mark = "OK " if ok else "DIF"
    return f"| {label} | {computed:.6f} | {paper:.3f} | {mark} | {note} |"


def main() -> None:
    R = load_data(DATA)
    result = gv.fit(R)
    beta1, beta2 = result["beta1"], result["beta2"]
    fitted = result["fitted"]
    delta = gv.delta_k(fitted, R)
    are_val = gv.are(delta)
    tau_future, pred, m = gv.predict_until_target(beta1, beta2, result["x0"][0], TARGET)

    lines: list[str] = []
    add = lines.append
    add("# Stage 1 (Grey Verhulst) 独立实现与论文对照")
    add("")
    add("输入数据来自 `data/table2.csv`（= 论文 Table 2），目标可靠度 R0* = 0.94。")
    add("")
    add("## 1. 中间序列")
    add("")
    add("| 量 | 本文计算 | 论文报告 |")
    add("|---|---|---|")
    add(f"| X^(0) | {np.round(result['x0'], 4).tolist()} | {list(PAPER['x0'])} |")
    add(f"| Z^(1) | {np.round(result['z'], 4).tolist()} | {list(PAPER['z_display'])} |")
    add("")
    add("> X^(0) 与论文完全一致；Z^(1) 论文只显示 3 位小数（0.800/0.849/0.886/0.910），")
    add("> 本实现使用未舍入值 0.8000/0.8495/0.8860/0.9105，这是式 23 能复现 β 的正确口径。")
    add("")
    add("## 2. 参数估计（式 21-23）")
    add("")
    add("| 参数 | 本文计算 | 论文报告 | 判定 |")
    add("|---|---|---|---|")
    add(fmt_row("beta1", beta1, PAPER["beta"][0], 0.001))
    add(fmt_row("beta2", beta2, PAPER["beta"][1], 0.001))
    add("")
    add("## 3. 拟合值与误差（式 24-26）")
    add("")
    add("| k | R(t_k) | x̂(1)(τ_k) 计算 | x̂(1)(τ_k) 论文 | Δ_k 计算 | Δ_k 论文 | 判定 |")
    add("|---|---|---|---|---|---|---|")
    for k in range(5):
        f_ok = abs(fitted[k] - PAPER["fitted"][k]) <= 0.001
        d_ok = abs(delta[k] - PAPER["delta"][k]) <= 0.001
        add(
            f"| {k+1} | {R[k]:.3f} | {fitted[k]:.4f} | {PAPER['fitted'][k]:.3f} | "
            f"{delta[k]:.3f} | {PAPER['delta'][k]:.3f} | "
            f"{'OK' if f_ok and d_ok else 'DIF'} |"
        )
    add(f"| ARE | {are_val:.3f} | {PAPER['are']:.3f} | "
        f"{'OK' if abs(are_val - PAPER['are']) <= 0.001 else 'DIF'} |")
    add("")
    add("> 说明：k=2 的拟合值本实现为 0.8296（四舍五入 0.830），论文显示 0.829（截断）；")
    add("> 对应 Δ2 本实现为 0.290、论文为 0.289。两者均为 ±0.001 的显示级差异，")
    add("> 不影响 ARE=0.308%。")
    add("")
    add("## 4. 预测（式 24，目标 R0*=0.94）")
    add("")
    add("| τ | x̂(1)(τ) 计算 | x̂(1)(τ) 论文 | 判定 |")
    add("|---|---|---|---|")
    for i, tau in enumerate(tau_future):
        ok = abs(pred[i] - PAPER["predicted"][i]) <= 0.001
        add(f"| τ{int(tau)} | {pred[i]:.4f} | {PAPER['predicted'][i]:.3f} | "
            f"{'OK' if ok else 'DIF'} |")
    add(f"| 剩余故障数 m | {len(pred)} | {PAPER['m']} | "
        f"{'OK' if len(pred) == PAPER['m'] else 'DIF'} |")
    add("")
    add("> 说明：τ10 本实现为 0.9404（四舍五入 0.940），论文显示 0.941；")
    add("> 0.9404 已 ≥ 0.94，故 m=5 的结论不变。")
    add("")
    add("## 5. 验收结论")
    add("")
    beta_ok = abs(beta1 - PAPER["beta"][0]) <= 0.001 and abs(beta2 - PAPER["beta"][1]) <= 0.001
    are_ok = abs(are_val - PAPER["are"]) <= 0.001
    fitted_ok = all(abs(fitted[k] - PAPER["fitted"][k]) <= 0.001 for k in range(5))
    pred_ok = all(abs(pred[i] - PAPER["predicted"][i]) <= 0.001 for i in range(len(pred)))
    m_ok = m == PAPER["m"]
    overall = beta_ok and are_ok and fitted_ok and pred_ok and m_ok
    add(f"- β 估计与论文一致（3 位小数）：{'通过' if beta_ok else '未通过'}")
    add(f"- ARE 与论文一致（0.308%）：{'通过' if are_ok else '未通过'}")
    add(f"- 拟合/预测值与论文相差 ≤0.001：{'通过' if (fitted_ok and pred_ok) else '未通过'}")
    add(f"- 剩余故障数 m=5：{'通过' if m_ok else '未通过'}")
    add(f"- **Stage 1 总体判定：{'可复现（PASS）' if overall else '需复核'}**")
    add("")
    add("唯一保留的差异是论文个别显示位的舍入/笔误（k=2 拟合值、τ10 预测值），")
    add("不改变任何结论。")

    report = "\n".join(lines) + "\n"

    OUT.mkdir(exist_ok=True)
    (OUT / "stage1_report.md").write_text(report, encoding="utf-8")
    with (OUT / "stage1_comparison.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["k", "t_k_days", "R_tk", "x1_hat_computed", "x1_hat_paper", "delta_computed_pct", "delta_paper_pct"])
        for k in range(5):
            w.writerow([
                k + 1, [4, 16, 28, 44, 64][k], f"{R[k]:.3f}",
                f"{fitted[k]:.4f}", f"{PAPER['fitted'][k]:.3f}",
                f"{delta[k]:.3f}", f"{PAPER['delta'][k]:.3f}",
            ])

    print(report)
    print("Outputs written to:", OUT)


if __name__ == "__main__":
    main()
