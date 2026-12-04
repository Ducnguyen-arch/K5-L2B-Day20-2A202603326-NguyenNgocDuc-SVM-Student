"""Tóm tắt nội dung nhãn của từng clip (lớp, số track, số frame) để viết cột `scene` / `main_elements`.

Chạy: python clip_content.py
"""
from __future__ import annotations

import glob
import os
import xml.etree.ElementTree as ET
from collections import Counter

BASE = os.path.join("submission", "cvat_export")


def summarize(path: str) -> None:
    root = ET.parse(path).getroot()
    per_class = Counter()
    frames = Counter()
    attrs = {}
    for t in root.findall("track"):
        per_class[t.get("label")] += 1
        for el in t:
            if el.tag in ("box", "polyline", "polygon"):
                frames[t.get("label")] += 1
                for a in el.findall("attribute"):
                    attrs.setdefault(f"{t.get('label')}.{a.get('name')}", set()).add((a.text or "").strip())
    for im in root.findall("image"):
        for el in im:
            if el.tag in ("box", "polyline", "polygon"):
                per_class[el.get("label")] += 1
                frames[el.get("label")] += 1
                for a in el.findall("attribute"):
                    attrs.setdefault(f"{el.get('label')}.{a.get('name')}", set()).add((a.text or "").strip())
    name = os.path.basename(path)
    print(f"{name}: {dict(per_class)} | frame: {dict(frames)}")
    for k, v in sorted(attrs.items()):
        print(f"    {k}: {sorted(v)}")


def main() -> None:
    for path in sorted(glob.glob(os.path.join(BASE, "v1", "*.xml"))):
        summarize(path)
        print()


if __name__ == "__main__":
    main()
