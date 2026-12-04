"""Kiểm tra chéo: số liệu trong submission/ có khớp số đo thật không.

Chạy: python verify_submission_numbers.py
"""
from __future__ import annotations

import csv
import os
import re

SUB = "submission"


def read_csv(path: str) -> list[dict]:
    with open(path, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def main() -> None:
    print("=== qc2_sheet.csv ===")
    qc = read_csv(os.path.join(SUB, "qc2_sheet.csv"))
    sev: dict[str, int] = {}
    for r in qc:
        sev[r["severity"] or "không mã"] = sev.get(r["severity"] or "không mã", 0) + 1
    print("  số dòng:", len(qc), "| phân bố mức:", sev)
    maj = sev.get("chính", 0)
    print(f"  lỗi chính: {maj}/{len(qc)} = {100*maj/len(qc):.1f}%")
    print("  mã lỗi dùng:", sorted({r["qc_code"] for r in qc if r["qc_code"]}))

    print("\n=== cr_form.csv ===")
    cr = read_csv(os.path.join(SUB, "cr_form.csv"))
    print("  số CR:", len(cr))
    for r in cr:
        print(f"   {r['cr_id']}: status={r['status']} | evidence={r['evidence'][:80]}")

    print("\n=== edge_cases.csv ===")
    ec = read_csv(os.path.join(SUB, "edge_cases.csv"))
    print("  số ca:", len(ec))
    for r in ec:
        print(f"   {r['ec_id']} {r['clip']} f{r['frame']} -> {r['triage']} | {r['status']}")

    print("\n=== decision.md ===")
    dec = open(os.path.join(SUB, "decision.md"), encoding="utf-8").read()
    for line in dec.splitlines():
        if line.strip():
            print("  " + line)

    print("\n=== iaa_report.md: số trích trong bảng ===")
    iaa = open(os.path.join(SUB, "iaa_report.md"), encoding="utf-8").read()
    f1 = re.findall(r"F1[^|\n]*?([01]\.\d{3})", iaa)
    print("  các F1 nêu trong báo cáo:", sorted(set(f1)))
    for kw in ("0,955", "0,812", "192", "198", "148", "116", "0,42", "1,36", "2,08"):
        print(f"   '{kw}' x{iaa.count(kw)}")

    print("\n=== changelog.md ===")
    ch = open(os.path.join(SUB, "changelog.md"), encoding="utf-8").read()
    for kw in ("0,94", "12,2", "0,42", "1,36", "2,08", "148", "QCV-21", "flicker"):
        print(f"   '{kw}' x{ch.count(kw)}")


if __name__ == "__main__":
    main()
