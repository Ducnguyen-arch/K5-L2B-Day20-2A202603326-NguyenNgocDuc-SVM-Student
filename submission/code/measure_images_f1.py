"""Đo F1/IoU cho các clip xuất ở định dạng CVAT for images (không dùng được svmlab.iaa_video).

Chạy: python measure_images_f1.py
"""
from __future__ import annotations

import glob
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "submission", "cvat_export")
IOU = 0.5


def load(path):
    root = ET.parse(path).getroot()
    out = {}
    for im in root.findall("image"):
        for el in im:
            if el.tag in ("box", "polyline", "polygon"):
                pts = [tuple(map(float, p.split(","))) for p in (el.get("points") or "").split(";") if p]
                out[(im.get("name"), el.get("label"))] = (el.tag, pts)
    return out


def poly_iou(a, b) -> float:
    from svmlab.geometry import polygon_iou
    return polygon_iou(a, b)


def main():
    for path in sorted(glob.glob(os.path.join(BASE, "v0", "*.xml"))):
        name = os.path.basename(path)
        p1 = os.path.join(BASE, "v1", name)
        if not os.path.exists(p1):
            continue
        a, b = load(path), load(p1)
        if not a or not b:
            continue
        tp = fp = fn = 0
        used = set()
        for key in sorted(a):
            if key not in b:
                fn += 1
                continue
            tag_a, pa = a[key]
            tag_b, pb = b[key]
            iou = poly_iou(pa, pb) if tag_a == tag_b == "polygon" else (
                1.0 if pa == pb else 0.0)
            if iou >= IOU:
                tp += 1
                used.add(key)
            else:
                fn += 1
        fp = len(b) - tp
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        print(f"{name}: shapes v0={len(a)} v1={len(b)} | TP={tp} FP={fp} FN={fn} "
              f"P={prec:.3f} R={rec:.3f} F1={f1:.3f}")


if __name__ == "__main__":
    main()
