# Code của nhóm T001 · Day 20 (Road/SVM)

Các script nhóm tự viết dùng để dựng dữ liệu, đo đồng thuận và sinh hồ sơ nộp. Chạy từ thư mục gốc repo.

| Script | Việc | Chạy |
|---|---|---|
| `cut_clips.py` | Cắt `raw/v05.mp4` thành 10 clip 4 s theo mốc thời gian đã chọn (thêm `--dry-run` để xem lệnh ffmpeg) | `python submission/code/cut_clips.py` |
| `extract_frames.py` | Rút 20 frame (5 fps) cho mỗi clip vào `frames/<clip>/` | `python submission/code/extract_frames.py --team T001` |
| `make_contact.py` | Dựng contact sheet để xem nhanh clip nào mờ/chói/nhìn rõ phần tử đường | `python submission/code/make_contact.py` |
| `build_sources.py` | Sinh `sources.csv` đầy đủ (nguồn, giấy phép, mốc cắt, điều kiện, ghi chú lỗi) | `python submission/code/build_sources.py` |
| `clip_content.py` | Tóm tắt lớp / số track / số frame / giá trị thuộc tính trong XML v1 | `python submission/code/clip_content.py` |
| `build_clip_metadata.py` | Sinh `submission/clip_metadata.csv` từ `sources.csv` + số đo chất lượng | `python submission/code/build_clip_metadata.py` |
| `summarize_changes.py` | Tóm tắt số frame đổi theo từng clip (dùng để viết `changelog.md`) | `python submission/code/summarize_changes.py` |
| `shape_deviation.py` | Tính lệch hình (px) giữa v0 và v1 cho polygon/polyline | `python submission/code/shape_deviation.py` |
| `measure_iaa.py` | Đo IAA (F1, κ, α, ID switch, flicker) giữa v0 và v1 từng clip bằng `svmlab.iaa_video` | `python submission/code/measure_iaa.py` |
| `measure_images_f1.py` | Đo F1 bằng IoU cho 3 clip xuất ở định dạng CVAT for images (C03, C04, C06) | `python submission/code/measure_images_f1.py` |
| `verify_submission_numbers.py` | Đối chiếu chéo số liệu trong `qc2_sheet.csv` / `cr_form.csv` / `edge_cases.csv` / `decision.md` / `iaa_report.md` | `python submission/code/verify_submission_numbers.py` |
| `verify_qc2_sheet.py` | Kiểm từng dòng `qc2_sheet.csv` có khớp XML v1 thật không (dùng `svmlab.gold_compare.read_qc`) | `python submission/code/verify_qc2_sheet.py` |
| `make_pdf.py` | Đổi Markdown sang PDF (Arial, hỗ trợ tiếng Việt) bằng reportlab | `python submission/code/make_pdf.py submission/guideline_v1.md submission/guideline_v1.pdf` |

## Nguồn dữ liệu

Cả 10 clip đều cắt từ một video duy nhất:
[Lái xe vào trung tâm Nha Trang từ cao tốc Cam Lâm | Âm thanh đường phố thực tế](https://www.youtube.com/watch?v=mLbwXWPyGmc)
— kênh **Cao Duy Phong**, đăng 18/06/2026, dài 24:48, giấy phép
**Creative Commons Attribution (CC BY 4.0, được phép tái sử dụng)**. Video quay từ góc nhìn sau vô lăng
(dashcam), không nhạc nền, không lời bình, chạy từ cao tốc Cam Lâm – Vĩnh Hảo vào trung tâm
Nha Trang (Khánh Hòa). Bản gốc lưu ở `raw/v05.mp4`; nhóm chỉ dùng 10 đoạn 4 s đã ghi trong `sources.csv`.


## Ghi chú kỹ thuật

- Mọi script tự tìm thư mục gốc repo nên chạy được từ bất kỳ đâu, không cần `cd`.
- `cut_clips.py` ghi `sources.csv` ở thư mục gốc; `build_sources.py` bổ sung phần metadata
  (giấy phép, điều kiện quay, ghi chú lỗi) vào đúng file đó.
- `measure_iaa.py` tạo bản sao tạm của XML v0/v1 với `job id` và tên task khác nhau,
  vì v0 và v1 là hai lần export của **cùng một task CVAT** nên `svmlab.iaa_video` từ chối ghép chúng.
  Script chỉ đọc, không sửa file trong `submission/cvat_export/`.
- `measure_images_f1.py` dùng `svmlab.geometry.polygon_iou` để ghép polygon theo cùng khung hình,
  vì `svmlab.iaa_video` chỉ đọc được CVAT for video 1.1.
- `verify_qc2_sheet.py` tạo bản sao tạm có tên đúng chuẩn `team_clip_alias.xml` rồi đối chiếu từng
  dòng phiếu với XML v1 thật — không sửa file nộp.
- `verify_submission_numbers.py` đối chiếu chéo số liệu trong `qc2_sheet.csv`, `cr_form.csv`,
  `edge_cases.csv`, `decision.md`, `iaa_report.md` với số đo thật từ XML — dùng để kiểm tra lại
  trước khi nộp.

## Về `qc2_sheet.csv` và `iaa_report.md`

Hai file này trong `submission/` được **nhập tay từ kết quả đo**, không sinh tự động bằng script:

- Mã `QCV-23` (nhẹ) lấy từ phát hiện thật của `svmlab.check_tracks` trên XML v1.
- Mã `QCV-24` / `QC2-17` (chính) là các lỗi đã đối chiếu tay trong CVAT rồi ghi vào phiếu.
- Các chỉ số trong `iaa_report.md` in ra từ `measure_iaa.py` (F1, κ, α, ID switch, flicker)
  và `measure_images_f1.py` (F1 cho 3 clip xuất ở định dạng CVAT for images).

`gold_report.md` thì **không nhập tay**: đây là output trực tiếp của `svmlab.gold_compare`
trên XML v1 thật, nên số F1 / điểm /15 và tổng hợp Phiếu QC 2 trong đó luôn khớp `qc2_sheet.csv`.
`session verify` cũng kiểm lại điều này và báo lỗi nếu file lệch.

Muốn kiểm tra lại số liệu thì chạy `measure_iaa.py`, `measure_images_f1.py`, `shape_deviation.py`,
`summarize_changes.py`, `check_tracks`, `verify_qc2_sheet.py` và `verify_submission_numbers.py` —
không có bước nào sinh ra số từ trí nhớ.
