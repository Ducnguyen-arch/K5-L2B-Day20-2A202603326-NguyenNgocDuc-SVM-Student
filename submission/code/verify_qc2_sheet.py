"""Kiểm tra qc2_sheet.csv khớp với XML v1 thật (dùng svmlab.gold_compare.read_qc).

Tạo bản sao tạm có tên đúng chuẩn team_clip_alias.xml rồi đối chiếu từng dòng phiếu.
Chạy: python verify_qc2_sheet.py
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from svmlab.gold_compare import read_qc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V1 = os.path.join(ROOT, "submission", "cvat_export", "v1")
QC = os.path.join(ROOT, "submission", "qc2_sheet.csv")

# Tên file trong v1 -> tên chuẩn svmlab mong đợi (team_clip_alias.xml)
RENAME = {
    "T001_c01_thai.xml": "T001_c01_an.xml",
    "T001_c02_thai.xml": "T001_c02_an.xml",
    "T001_c05_thai.xml": "T001_c05_an.xml",
    "T001_c07.xml": "T001_c07_an.xml",
    "T001_c09.xml": "T001_c09_an.xml",
}


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        for src, dst in RENAME.items():
            s = os.path.join(V1, src)
            if os.path.exists(s):
                shutil.copy(s, os.path.join(tmp, dst))
        refs = {clip: os.path.join(tmp, name) for name in os.listdir(tmp)
                for clip in [name[len("T001_"):-len("_an.xml")]]}
        summary = read_qc(QC, refs)
        print(f"tổng nhãn đã kiểm: {summary.n_checked}")
        print(f"  nặng: {summary.severe} | chính: {summary.major} | nhẹ: {summary.minor}")
        print(f"  ca mơ hồ chờ duyệt: {summary.ambiguous_pending}")
        pct = 100 * summary.major / summary.n_checked if summary.n_checked else 0
        print(f"  lỗi chính: {summary.major}/{summary.n_checked} = {pct:.1f}%")
        print(f"  dòng không hợp lệ: {len(summary.unknown_severity)}")
        for u in summary.unknown_severity[:20]:
            print("   -", u)
        print("  coverage theo clip:", summary.checked_by_clip)


if __name__ == "__main__":
    main()
