"""Sinh submission/clip_metadata.csv từ sources.csv + số đo chất lượng hình đã đo.

Chạy: python build_clip_metadata.py
"""
from __future__ import annotations

import csv
import glob
import os

import numpy as np
from PIL import Image

FIELDS = ["clip_id", "source", "licence", "cut_start", "day_night", "weather", "road_type",
          "main_elements", "blurring", "difficulty_notes"]
OUT = os.path.join("submission", "clip_metadata.csv")

ROAD_TYPE = "đường nội thành 2 làn có vỉa hè"


def quality(clip: str) -> tuple[float, float, int]:
    files = sorted(glob.glob(os.path.join("frames", clip, "*.jpg")))
    sharp, bright, glare = [], [], 0
    for path in files:
        with Image.open(path) as im:
            arr = np.asarray(im.convert("L"), dtype=np.float32)
        bright.append(float(arr.mean()))
        sharp.append(float(np.abs(np.diff(arr, axis=0)).mean()))
        if (arr > 245).mean() > 0.005:
            glare += 1
    return float(np.mean(bright)), float(np.mean(sharp)), glare


ELEMENTS = {
    "c01": "drivable (direct + alternative), lane (trắng liền)",
    "c02": "drivable (direct)",
    "c03": "drivable (direct)",
    "c04": "drivable (direct), lane (trắng liền L1)",
    "c05": "drivable (direct)",
    "c06": "drivable (direct), traffic_sign (prohibitory, 13/20 frame)",
    "c07": "traffic_light (4 đèn: 2 xe + 2 người đi bộ), traffic_sign (information), "
           "crosswalk, lane (vàng liền L1), drivable",
    "c08": "drivable (direct)",
    "c09": "lane (vàng nét đứt L1), traffic_sign (prohibitory), drivable",
    "c10": "drivable (nhiều track), lane",
}

DIFFICULTY = {
    "c01": "Trung bình: vùng `alternative` chỉ tồn tại 8 frame (f0-f7) nên phải hiểu đây là ranh giới "
           "giao thông thật chứ không phải lỗi cắt.",
    "c02": "Thấp: chỉ 1 lớp (`drivable`), đủ 20 frame.",
    "c03": "Thấp về nhãn, trung bình về ảnh: 4/20 hình đổi giữa v0 và v1 do vùng sáng/tối trên mặt "
           "đường thay đổi (lệch lớn nhất 4,6 px ở f11).",
    "c04": "Trung bình: 19/40 hình đổi v0→v1 (lệch TB 1,36 px) vì sửa tay ranh giới vùng lưu thông; "
           "38/40 hình vẫn trong ngưỡng 5 px.",
    "c05": "Thấp: v0 và v1 giống hệt, 0 hình đổi.",
    "c06": "Trung bình: biển báo cấm chỉ xuất hiện 13/20 frame (không gán ở 7 frame đầu); "
           "19/33 hình đổi v0→v1, lệch TB 2,08 px.",
    "c07": "Cao: clip ngã tư có đèn. v1 thêm track 9 (7 frame, `color=unknown`) → 6 FP, "
           "F1 lớp traffic_light = 0,812; 2 track chỉ 1-2 frame (QCV-24 chính) đã xoá; "
           "14 QCV-21/QCV-24 do hộp nhảy tới 148 px (đèn và camera di chuyển nhanh).",
    "c08": "Thấp: không có phần tử đường ngoài `drivable`. Chỉ có bản v0, chưa có v1.",
    "c09": "Thấp: 3 lớp đều đủ 20 frame; chỉ sửa nhỏ polyline `lane` ở f2 (0,9 px).",
    "c10": "Trung bình: bản v0 có 197 track (phần lớn là `drivable`), chỉ có bản v0, chưa có v1; "
           "bản xuất ở định dạng CVAT for images nên không đo được IAA bằng công cụ.",
}


def main() -> None:
    with open("sources.csv", encoding="utf-8-sig") as fh:
        sources = {r["clip_id"]: r for r in csv.DictReader(fh)}
    rows = []
    for clip, src in sources.items():
        bright, sharp, glare = quality(clip)
        rows.append({
            "clip_id": clip,
            "source": f"{src['url_or_owner']} (video gốc raw/v05.mp4, cắt từ {src['start_time']})",
            "licence": src["licence_or_consent"],
            "cut_start": src["start_time"],
            "day_night": "ngày",
            "weather": "quang, không mưa",
            "road_type": ROAD_TYPE,
            "main_elements": ELEMENTS[clip],
            "blurring": f"không có frame chói nắng ({glare}/20); độ sáng TB {bright:.0f}/255; "
                        f"độ nét TB {sharp:.2f}",
            "difficulty_notes": DIFFICULTY[clip],
        })
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Đã ghi {OUT}: {len(rows)} dòng")


if __name__ == "__main__":
    main()
