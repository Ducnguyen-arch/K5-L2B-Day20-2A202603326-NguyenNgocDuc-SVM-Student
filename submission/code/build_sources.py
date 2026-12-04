"""Sinh sources.csv đầy đủ cho 10 clip nhóm T001 (thông tin nguồn từ YouTube + số đo tại chỗ).

Chạy: python build_sources.py
"""
from __future__ import annotations

import csv

OUT = "sources.csv"

FIELDS = ["clip_id", "video_file", "source_type", "url_or_owner", "licence_or_consent",
          "recorded_date", "location", "start_time", "end_time", "scene", "conditions",
          "overlap", "note"]

URL = "https://www.youtube.com/watch?v=mLbwXWPyGmc"
OWNER = "Cao Duy Phong"
LICENCE = "CC BY 4.0 (Creative Commons Attribution - reuse allowed)"
DATE = "2026-06-18"
LOC = "Khánh Hòa → Nha Trang (đường nội thành, khu dân cư)"
STYPE = "dashcam_nguoi_than"

ROWS = [
    dict(
        clip_id="c01", start_time="00:09:35", end_time="00:09:39", overlap="yes",
        scene="Đường nội thành 2 làn, vỉa hè và cây xanh hai bên; vạch phân làn màu trắng liền; "
              "vùng lưu thông trực tiếp (direct) và một vùng lưu thông thay thế (alternative) "
              "do dải phân cách bên đường",
        conditions="Ban ngày; trời quang; không mưa",
        note="Clip 1/10 của nhóm T001. Độ sáng TB 120/255, không frame chói nắng (>245) trong 20 frame; "
             "nét TB 3,46 (mờ nhất f2). Vùng alternative (track 1) chỉ có 8 frame (f0-f7) nên kết thúc "
             "giữa clip - đây là ranh giới giao thông thật, không phải lỗi cắt. "
             "Đánh dấu overlap vì nhóm dùng clip này để đối chiếu chéo giữa 2 người gán.",
    ),
    dict(
        clip_id="c02", start_time="00:11:06", end_time="00:11:10", overlap="",
        scene="Đường nội thành, mặt đường rộng, vạch phân làn màu trắng liền; không có biển báo "
              "hay đèn giao thông trong khung hình",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 123/255 (sáng nhất trong 10 clip), chênh sáng giữa các frame chỉ 11,4 "
             "→ ổn định, không chói nắng. Nét TB 5,62. Chỉ gán `drivable` (1 track, 20 frame) "
             "vì không có phần tử đường khác trong tầm nhìn.",
    ),
    dict(
        clip_id="c03", start_time="00:11:22", end_time="00:11:26", overlap="",
        scene="Đường nội thành, mặt đường phẳng, vạch mờ; vùng lưu thông trực tiếp",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 122/255 nhưng chênh lớn nhất trong 10 clip (32,1 điểm, thấp nhất f11 = 104,6). "
             "4/20 hình đổi giữa v0 và v1 (lệch TB 0,42 px, lớn nhất 4,6 px ở f11) - do vùng sáng/tối "
             "thay đổi trên mặt đường chứ không phải vẽ sai.",
    ),
    dict(
        clip_id="c04", start_time="00:12:00", end_time="00:12:04", overlap="",
        scene="Đường nội thành, vạch làn màu trắng liền (single, L1) chạy dọc; vùng lưu thông trực tiếp "
              "phủ gần hết mặt đường",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 109/255, ổn định (chênh 10,6). Nét TB 4,12. 19/40 hình đổi v0→v1 "
             "(lệch TB 1,36 px, lớn nhất 9,9 px) - sửa tay ranh giới vùng lưu thông; 38/40 hình vẫn "
             "trong ngưỡng 5 px.",
    ),
    dict(
        clip_id="c05", start_time="00:12:52", end_time="00:12:56", overlap="",
        scene="Đường nội thành, vạch phân làn trắng, mặt đường thoáng; chỉ thấy vùng lưu thông trực tiếp",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 122/255, chênh 23,0 (thấp nhất f6 = 111,4). Nét TB 5,41. V0 và v1 giống hệt "
             "(0/20 hình đổi, lệch 0,00 px) nên đây là clip ổn định nhất, dùng làm clip riêng.",
    ),
    dict(
        clip_id="c06", start_time="00:14:33", end_time="00:14:37", overlap="",
        scene="Đường nội thành, có biển báo cấm (group=prohibitory) ở rìa đường; vùng lưu thông trực tiếp; "
              "vạch mờ",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 107/255 (tối nhất cùng c10), nét TB 6,37 (rõ nhất trong 10 clip) nhưng chênh "
             "sáng 15,0. 19/33 hình đổi v0→v1 (lệch TB 2,08 px, lớn nhất 8,4 px); 28/33 hình trong "
             "ngưỡng 5 px. Biển báo chỉ xuất hiện 13/20 frame nên không gán ở 7 frame đầu.",
    ),
    dict(
        clip_id="c07", start_time="00:15:46", end_time="00:15:50", overlap="yes",
        scene="Ngã tư có đèn giao thông: 4 đèn (2 đèn xe, 2 đèn người đi bộ), 2 đèn sáng xanh; có biển "
              "chỉ dẫn (information); vạch qua đường (crosswalk); vạch vàng liền L1",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 112/255, ổn định nhất (chênh 9,1), không chói nắng. Nét TB 5,35. "
             "Clip phức tạp nhất: v1 thêm track 9 (traffic_light, 7 frame, color=unknown) → 6 FP, "
             "F1 lớp traffic_light = 0,812; 2 track chỉ 1-2 frame (QCV-24, mức chính) đã xoá; "
             "14 QCV-21/QCV-24 do hộp nhảy tới 148 px (camera và đèn di chuyển nhanh, đã đối chiếu "
             "trong CVAT). Đánh dấu overlap vì nhóm dùng clip này để đối chiếu chéo giữa 2 người gán.",
    ),
    dict(
        clip_id="c08", start_time="00:16:04", end_time="00:16:08", overlap="",
        scene="Đường nội thành, mặt đường rộng, vạch phân làn trắng; không có biển báo hay đèn trong "
              "khung hình",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 110/255, chênh 20,1 (thấp nhất f1 = 103,5; cao nhất f19 = 123,6). Nét TB 5,69. "
             "Chỉ có bản v0, chưa có bản v1 → không có số so sánh v0→v1. Lưu ý: bản xuất hiện ở định "
             "dạng CVAT for images nên svmlab.iaa_video không đọc được (đã ghi CR-T001-06 chờ duyệt).",
    ),
    dict(
        clip_id="c09", start_time="00:19:20", end_time="00:19:24", overlap="",
        scene="Đường nội thành, có biển báo cấm (prohibitory) và vạch vàng nét đứt (dashed) L1; "
              "vùng lưu thông trực tiếp",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 110/255, nét TB 5,51, chênh 14,8. 13/60 hình đổi v0→v1 (lệch TB 0,39 px, "
             "lớn nhất 6,0 px) - chủ yếu thêm điểm vào polyline `lane` ở f2 (lệch 0,9 px) để polyline "
             "bám vạch. Cả 3 lớp (lane, drivable, traffic_sign) đều có mặt ở đủ 20 frame nên đây là "
             "clip đầy đủ nhất.",
    ),
    dict(
        clip_id="c10", start_time="00:24:06", end_time="00:24:10", overlap="",
        scene="Đường nội thành, vạch kẻ rõ (nhiều vạch phân làn), vùng lưu thông lớn; có nhiều vạch sơn màu",
        conditions="Ban ngày; trời quang; không mưa",
        note="Độ sáng TB 102,5/255 (tối nhất trong 10 clip), chênh 8,2 (ổn định). Nét TB 4,94. "
             "Chỉ có bản v0, chưa có bản v1 → không có số so sánh v0→v1. Bản v0 dài nhất (197 track) "
             "nhưng phần lớn là hình `drivable`; bản xuất hiện ở định dạng CVAT for images (CR-T001-06).",
    ),
]


def main() -> None:
    with open(OUT, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for row in ROWS:
            writer.writerow({
                "clip_id": row["clip_id"],
                "video_file": f"{row['clip_id']}.mp4",
                "source_type": STYPE,
                "url_or_owner": f"{OWNER} - {URL}",
                "licence_or_consent": LICENCE,
                "recorded_date": DATE,
                "location": LOC,
                "start_time": row["start_time"],
                "end_time": row["end_time"],
                "scene": row["scene"],
                "conditions": row["conditions"],
                "overlap": row["overlap"],
                "note": row["note"],
            })
    print(f"Đã ghi {OUT}: {len(ROWS)} dòng")


if __name__ == "__main__":
    main()
