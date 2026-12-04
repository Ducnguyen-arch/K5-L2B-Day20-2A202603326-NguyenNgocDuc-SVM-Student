"""Tóm tắt thay đổi v0 → v1 cho changelog: số frame đổi, loại thay đổi.

Chạy: python summarize_changes.py
"""
from __future__ import annotations

import glob
import os
import xml.etree.ElementTree as ET

BASE = os.path.join("submission", "cvat_export")


def load(path):
    root = ET.parse(path).getroot()
    tracks, images = {}, {}
    for t in root.findall("track"):
        shapes = {}
        for el in t:
            if el.tag in ("box", "polyline", "polygon"):
                fr = int(el.get("frame", 0))
                attrs = tuple(sorted((a.get("name") or "", (a.text or "").strip())
                                     for a in el.findall("attribute")))
                shapes[fr] = (el.tag, el.get("label"), attrs, el.get("points") or el.get("xtl"))
        tracks[t.get("id")] = (t.get("label"), shapes)
    for im in root.findall("image"):
        shapes = []
        for el in im:
            if el.tag in ("box", "polyline", "polygon"):
                attrs = tuple(sorted((a.get("name") or "", (a.text or "").strip())
                                     for a in el.findall("attribute")))
                shapes.append((el.tag, el.get("label"), attrs, el.get("points") or el.get("xtl")))
        images[im.get("name")] = shapes
    return tracks, images


def main() -> None:
    for path in sorted(glob.glob(os.path.join(BASE, "v0", "*.xml"))):
        name = os.path.basename(path)
        p1 = os.path.join(BASE, "v1", name)
        t0, i0 = load(path)
        if not os.path.exists(p1):
            print(f"{name}: chỉ có ở v0 (v0 tracks={len(t0)} images={len(i0)})")
            continue
        t1, i1 = load(p1)
        print("=" * 70)
        print(f"{name}: v0 tracks={len(t0)} images={len(i0)} | v1 tracks={len(t1)} images={len(i1)}")
        if t0 and t1:
            for tid in sorted(set(t0) | set(t1), key=int):
                if tid not in t0:
                    lbl, sh = t1[tid]
                    print(f"  + track {tid} ({lbl}) mới ở v1: {len(sh)} frame")
                elif tid not in t1:
                    lbl, sh = t0[tid]
                    print(f"  - track {tid} ({lbl}) mất ở v1: {len(sh)} frame")
                else:
                    l0, s0 = t0[tid]
                    l1, s1 = t1[tid]
                    if l0 != l1:
                        print(f"  ~ track {tid} đổi lớp {l0} -> {l1}")
                    moved = [f for f in s0 if f in s1 and s0[f] != s1[f]]
                    if moved:
                        print(f"  ~ track {tid} ({l0}): {len(moved)} frame đổi hình/thuộc tính {moved[:6]}")
                    added = sorted(set(s1) - set(s0))
                    removed = sorted(set(s0) - set(s1))
                    if added:
                        print(f"  + track {tid} ({l1}): thêm frame {added[:8]}")
                    if removed:
                        print(f"  - track {tid} ({l0}): bỏ frame {removed[:8]}")
        if i0 and i1:
            moved = [k for k in i0 if k in i1 and i0[k] != i1[k]]
            print(f"  ~ images đổi hình: {len(moved)}/{len(i0)} -> {moved[:6]}")


if __name__ == "__main__":
    main()
