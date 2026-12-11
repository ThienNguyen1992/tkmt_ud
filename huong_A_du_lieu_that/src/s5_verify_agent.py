"""Giai đoạn 5A (hướng A): tự tính lại các con số mà tác tử AI báo cáo (không dùng mã của tác tử).

Chạy:  python -m src.s5_verify_agent
Con số của tác tử lấy từ `docs/agent_5a/run_out.txt` (kết quả đã chạy lại và khớp từng dòng).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.common import ORDINAL_CATEGORIES as OC
from src.common import TABLES_DIR, ensure_output_dirs, load_raw
from src.s2_clean_eda import clean

TRAIN_COL = "Training_programs_ During_last_three_years"


def main() -> None:
    ensure_output_dirs()
    c = clean(load_raw())
    feat = [k for k in c.columns if k not in ("ID", "Attrition")]
    dup = c.duplicated(subset=feat, keep="first")
    d = c[~dup].copy()
    y = (d["Attrition"] == "Yes").astype(int)
    e = {v: i for i, v in enumerate(OC["Years_Experience"])}
    l = {v: i for i, v in enumerate(OC["Years_experience_lastorganization"])}
    gap = d["Years_Experience"].map(e) - d["Years_experience_lastorganization"].map(l)
    rate = lambda mask: float(y[mask].mean())  # noqa: E731
    quint = d.groupby(pd.qcut(d["ID"], 5), observed=True)["Attrition"].apply(lambda s: (s == "Yes").mean()).to_numpy()
    rows = [
        ("Số dòng sau bỏ dòng trùng (trừ ID)", 1190, len(d)),
        ("Tỷ lệ Attrition = Yes (n=1190)", 0.4319, y.mean()),
        ("Số dòng có tổng kinh nghiệm > kinh nghiệm ở tổ chức gần nhất", 250, int((gap > 0).sum())),
        ("Tỷ lệ Yes ở các dòng đó", 1.0, rate(gap > 0)),
        ("Số dòng gap = 0", 940, int((gap == 0).sum())),
        ("Tỷ lệ Yes ở gap = 0", 0.281, rate(gap == 0)),
        ("Tỷ lệ Yes khi Job_Opportunities = Yes", 0.609, rate(d["Job_Opportunities"] == "Yes")),
        ("Tỷ lệ Yes khi Job_Opportunities = No", 0.262, rate(d["Job_Opportunities"] == "No")),
        ("Tỷ lệ Yes khi đào tạo từ 7 khóa trở lên", 0.132, rate(d[TRAIN_COL] == "From 7 training programs to more")),
        ("Tỷ lệ Yes khi đào tạo 1-3 khóa", 0.520, rate(d[TRAIN_COL] == "From 1 to 3 training programs")),
        ("Tỷ lệ Yes ở nhóm ID thứ 4 (trong 5 nhóm)", 0.290, float(quint[3])),
    ]
    # số học từ ma trận nhầm lẫn mà tác tử báo (TN 90, FP 45, FN 27, TP 76)
    tn, fp, fn, tp = 90, 45, 27, 76
    rows += [
        ("Accuracy tính từ ma trận nhầm lẫn", 0.697, (tn + tp) / (tn + fp + fn + tp)),
        ("Precision tính từ ma trận nhầm lẫn", 0.628, tp / (tp + fp)),
        ("Recall tính từ ma trận nhầm lẫn", 0.738, tp / (tp + fn)),
        ("F1 tính từ ma trận nhầm lẫn", 0.679, 2 * tp / (2 * tp + fp + fn)),
        ("Balanced accuracy tính từ ma trận nhầm lẫn", 0.702, (tn / (tn + fp) + tp / (tp + fn)) / 2),
    ]
    out = pd.DataFrame(rows, columns=["con số", "tác tử báo", "tự tính lại"])
    out["lệch"] = (out["tự tính lại"] - out["tác tử báo"]).round(4)
    out["khớp (sai lệch ≤ 0,0015)"] = out["lệch"].abs() <= 0.0015
    out.to_csv(TABLES_DIR / "p5_recompute_agent_numbers.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 200, "display.max_colwidth", 70)
    print(out.round(4).to_string(index=False))
    print(f"\nKhớp {int(out['khớp (sai lệch ≤ 0,0015)'].sum())}/{len(out)}")
    # phần tác tử không báo nhưng cần cho nhận xét: Health_Issues có nằm trong đặc trưng của tác tử không
    agent_features = [k for k in feat if k not in ("Years_Experience", "Years_experience_lastorganization")]
    print("Health_Issues nằm trong 31 đặc trưng của tác tử:", "Health_Issues" in agent_features, "| số đặc trưng:", len(agent_features))
    te_ids = set(pd.read_csv("data/split_test_ids.csv").iloc[:, 0])
    in_test = d["ID"].isin(te_ids)
    print(f"Dòng gap>0 theo tập của mình: train {int(((gap > 0) & ~in_test).sum())}, test {int(((gap > 0) & in_test).sum())}")


if __name__ == "__main__":
    main()
