"""Tính chỉ số IAA thật giữa v0 và v1 cho từng clip.

v0 và v1 là hai lần export của cùng một task CVAT nên có cùng job id và cùng tên task;
script này tạo bản sao tạm với id/tên khác nhau để svmlab đo được (chỉ để đo, không sửa file nộp).

Chạy: python measure_iaa.py
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from svmlab import iaa_video  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "submission", "cvat_export")
CLIPS = [
    ("c01", "T001_c01_thai.xml"),
    ("c02", "T001_c02_thai.xml"),
    ("c05", "T001_c05_thai.xml"),
    ("c07", "T001_c07.xml"),
    ("c09", "T001_c09.xml"),
]


def retask(src: str, dst: str, task_id: str, name: str) -> None:
    tree = ET.parse(src)
    root = tree.getroot()
    for holder in (root.find("meta/task"), root.find("meta/job")):
        if holder is None:
            continue
        el_id = holder.find("id")
        if el_id is not None:
            el_id.text = task_id
        el_name = holder.find("name")
        if el_name is not None:
            el_name.text = name
    tree.write(dst, encoding="utf-8", xml_declaration=True)


def main() -> None:
    for cid, fname in CLIPS:
        print("=" * 74)
        print("CLIP", cid, fname)
        with tempfile.TemporaryDirectory() as tmp:
            stem = fname[:-4]
            clip = stem.split("_", 1)[1].rsplit("_", 1)[0]
            a = os.path.join(tmp, f"T001_{clip}_an.xml")
            b = os.path.join(tmp, f"T001_{clip}_binh.xml")
            retask(os.path.join(BASE, "v0", fname), a, "9001", f"T001_{clip}_an")
            retask(os.path.join(BASE, "v1", fname), b, "9002", f"T001_{clip}_binh")
            try:
                r = iaa_video.analyse([a, b])
            except Exception as exc:
                print("  ERR", exc)
                continue
        for pair in r["pairs"]:
            print(f"  pair {pair['a']} vs {pair['b']}")
            for label, e in sorted(pair["per_class"].items()):
                if e["tp"] or e["fp"] or e["fn"]:
                    extra = ""
                    if e.get("mean_deviation_px") is not None:
                        extra = (f" | dev {e['mean_deviation_px']:.1f}px"
                                 f" | <=5px {100 * (e['share_within_5px'] or 0):.0f}%")
                    print(f"    {label:15s} tp={e['tp']:4d} fp={e['fp']:4d} fn={e['fn']:4d}"
                          f" F1={e['f1']:.3f}{extra}")
            print(f"    micro F1={pair['micro_f1']:.3f}  kappa={pair['kappa']}")
            print(f"    ID switch={pair['id_switches']} per100={pair['id_switches_per_100']}"
                  f"  matched track-frames={pair['matched_track_frames']}")
        print("  alpha:", json.dumps(r["alpha"], ensure_ascii=False))
        print("  flicker:", json.dumps(r["flicker"], ensure_ascii=False))
        print("  unknown labels:", r["unknown_labels"])


if __name__ == "__main__":
    main()
