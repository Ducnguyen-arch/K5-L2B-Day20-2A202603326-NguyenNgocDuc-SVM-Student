"""Tính lệch hình thật (px) giữa v0 và v1 cho polygon/polyline, theo cặp điểm gần nhất.

Chạy: python shape_deviation.py
"""
from __future__ import annotations

import glob
import math
import os
import xml.etree.ElementTree as ET

BASE = os.path.join("submission", "cvat_export")


def points(text):
    return [tuple(map(float, p.split(","))) for p in (text or "").split(";") if p.strip()]


def shapes_from_images(path):
    root = ET.parse(path).getroot()
    out = {}
    for im in root.findall("image"):
        for el in im:
            if el.tag in ("box", "polyline", "polygon"):
                attrs = {a.get("name"): (a.text or "").strip() for a in el.findall("attribute")}
                out[(im.get("name"), el.get("label"))] = (el.tag, points(el.get("points")), attrs)
    return out


def shapes_from_tracks(path):
    root = ET.parse(path).getroot()
    out = {}
    for t in root.findall("track"):
        for el in t:
            if el.tag in ("box", "polyline", "polygon"):
                attrs = {a.get("name"): (a.text or "").strip() for a in el.findall("attribute")}
                out[(int(el.get("frame")), t.get("label"), t.get("id"))] = (el.tag, points(el.get("points")), attrs)
    return out


def centroid_dist(a, b):
    ax = sum(p[0] for p in a) / len(a)
    ay = sum(p[1] for p in a) / len(a)
    bx = sum(p[0] for p in b) / len(b)
    by = sum(p[1] for p in b) / len(b)
    return math.hypot(ax - bx, ay - by)


def nearest_mean(a, b):
    """Trung bình khoảng cách từ mỗi điểm a tới điểm gần nhất trong b."""
    total = 0.0
    for p in a:
        total += min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in b)
    return total / len(a)


def report_images(clip):
    p0 = os.path.join(BASE, "v0", clip)
    p1 = os.path.join(BASE, "v1", clip)
    a, b = shapes_from_images(p0), shapes_from_images(p1)
    same, changed, attrs = 0, [], []
    for key in sorted(set(a) & set(b), key=lambda k: k[0]):
        (ta, pa, aa), (tb, pb, ab) = a[key], b[key]
        if ta != tb:
            changed.append((key, "loại hình khác"))
            continue
        if aa != ab:
            attrs.append((key, aa, ab))
        if pa != pb:
            changed.append((key, round(nearest_mean(pa, pb), 1), round(centroid_dist(pa, pb), 1)))
        else:
            same += 1
    print(f"== {clip}: giống hệt {same}, khác {len(changed)}, khác thuộc tính {len(attrs)}")
    for c in changed[:4]:
        print("   ", c)
    for c in attrs[:4]:
        print("   ATTR", c)


def report_tracks(clip):
    p0 = os.path.join(BASE, "v0", clip)
    p1 = os.path.join(BASE, "v1", clip)
    a, b = shapes_from_tracks(p0), shapes_from_tracks(p1)
    print(f"== {clip}: v0 shapes {len(a)}, v1 shapes {len(b)}")
    for key in sorted(set(a) & set(b), key=lambda k: (k[0], k[2])):
        (ta, pa, aa), (tb, pb, ab) = a[key], b[key]
        if aa != ab:
            print("   ATTR", key, aa, "->", ab)
        if pa != pb:
            print("   SHAPE", key, ta, "nearest-mean %.1f px" % nearest_mean(pa, pb),
                  "centroid %.1f px" % centroid_dist(pa, pb))
    only1 = sorted(set(b) - set(a), key=lambda k: (k[0], k[2]))
    only0 = sorted(set(a) - set(b), key=lambda k: (k[0], k[2]))
    for k in only1:
        print("   + v1 only", k, b[k][0], b[k][2])
    for k in only0:
        print("   - v0 only", k, a[k][0], a[k][2])


def main():
    for clip in ("T001_C03_thanh.xml", "T001_C04_thanh.xml", "T001_C06_thanh.xml"):
        report_images(clip)
    for clip in ("T001_c07.xml", "T001_c09.xml", "T001_c01_thai.xml"):
        report_tracks(clip)


if __name__ == "__main__":
    main()
