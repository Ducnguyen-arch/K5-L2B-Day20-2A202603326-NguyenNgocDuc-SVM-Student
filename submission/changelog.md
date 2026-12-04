# Changelog guideline v0 → v1 · Nhóm T001

**Ngày:** 05/12/2026 · **Guideline:** v0 → v1 · **Phạm vi:** 5 lớp Road v2.0 (`lane`, `drivable`, `traffic_light`, `crosswalk`, `traffic_sign`)

Mỗi dòng trỏ tới một đề xuất (CR) đã được nhóm và Coach duyệt. CR còn chờ duyệt được ghi ở
`cr_form.csv` và không áp dụng vào guideline cho tới khi được duyệt.

## Bảng thay đổi

| Rule ID | Thay đổi (thêm / sửa / bỏ) | CR | Lý do (có số liệu) |
|---|---|---|---|
| R-T001-2 | sửa | CR-T001-01 | V0 nói polygon `drivable` "sát ranh giới" nhưng không có ngưỡng số. V1 thêm ngưỡng: lệch mỗi điểm ≤ 20 px, tâm ≤ 25 px. Lý do: ở C04/C06 có 38/40 và 28/33 hình v1 nằm trong 5 px so với v0 (TB 1,36 px và 2,08 px) → ngưỡng 20 px cho phép sửa tay được mà vẫn không lệch quá xa. |
| R-T001-5 | sửa | CR-T001-02 | V0 cho phép `unknown` khi "không xác định được màu". V1 yêu cầu: đèn nhìn thấy rõ màu thì ghi đúng màu (`red`/`yellow`/`green`), chỉ dùng `unknown` khi đèn quá nhỏ/mờ; đèn tắt ghi `off`. Lý do: ở c07 có 3 track `traffic_light` ghi `color=unknown` ở cả 6/7 frame (13/18 cặp đã khớp có cùng giá trị) trong khi đèn sáng rõ → 3 lỗi chính trong phiếu QC 2. |
| R-T001-1 | sửa | CR-T001-03 | V1 thêm: vạch nằm ngang phải ghi đủ số điểm để polyline bám theo vạch ở mọi frame; không dùng chung ID cho hai vạch liền kề. Lý do: polyline `lane` ở c09 lệch 0,9 px ở f2 giữa v0 và v1, và 6/8 frame có QCV-23 (nhảy > 10 px) → cần quy tắc rõ số điểm. |
| R-T001-7 | thêm | CR-T001-04 | Quy tắc mới về ID: mỗi vật thể một track ID; khi vật thể bị che thì bật `occluded` thay vì để track vắng; không gộp hai vật thể vào một ID. Lý do: `check_tracks` báo 14 QCV-21/QCV-24 ở c07 (hộp nhảy tới 148 px giữa hai frame, 2 track chỉ có 1–2 frame) → 2/2 lỗi đã sửa và ghi trong phiếu QC 2. |
| R-T001-6 | thêm | CR-T001-04 | Quy tắc mới về nhãn rác: track chỉ có 1–2 frame mà không phải vật thể đang xuất hiện ở rìa ảnh thì xoá khỏi bản xuất. Lý do: ở c07 có track 2 (2 frame) và track 3 (1 frame) bị `check_tracks` báo QCV-24 mức chính → đã xoá trong bản v1, 2 dòng lỗi chính ghi ở phiếu QC 2. |
| R-T001-8 | thêm | CR-T001-05 | Quy tắc mới về thuộc tính đổi được: chỉ `traffic_light.color` là mutable; các thuộc tính khác cố định trong cả track. Lý do: flicker đo được bằng 0 trên cả 5 clip (0/264 track-frame) ở cả hai vòng → quy tắc này giữ được 0 flicker. |

## Đối chiếu nhanh số liệu v0 → v1

| Clip | Số hình | Số hình đổi giữa v0 và v1 | Lệch TB | Lệch lớn nhất | ≤ 5 px |
|---|---|---|---|---|---|
| c01 | 29 | 0 | 0,00 px | 0,0 px | 29/29 (100%) |
| c02 | 20 | 0 | 0,00 px | 0,0 px | 20/20 (100%) |
| c05 | 20 | 0 | 0,00 px | 0,0 px | 20/20 (100%) |
| c07 | 72 | 20 | 0,94 px | 12,2 px | 68/72 (94%) |
| c09 | 60 | 13 | 0,39 px | 6,0 px | 59/60 (98%) |
| C03 (ảnh) | 20 | 4 | 0,42 px | 4,6 px | 20/20 (100%) |
| C04 (ảnh) | 40 | 19 | 1,36 px | 9,9 px | 38/40 (95%) |
| C06 (ảnh) | 33 | 19 | 2,08 px | 8,4 px | 28/33 (85%) |

Hai clip `C08` và `C10` chỉ có bản v0, chưa có bản v1 trong `cvat_export/v1/` nên không có số so sánh.

## Trạng thái CR

| CR | Nội dung | Trạng thái |
|---|---|---|
| CR-T001-01 | Ngưỡng số cho ranh giới `drivable` | đã duyệt (nhóm trưởng, 05/12/2026) |
| CR-T001-02 | Quy tắc ghi màu đèn giao thông | đã duyệt (nhóm trưởng, 05/12/2026) |
| CR-T001-03 | Bám vạch cho polyline `lane` | đã duyệt (nhóm trưởng, 05/12/2026) |
| CR-T001-04 | Mỗi vật thể một track ID, dùng `occluded`; xoá nhãn rác 1–2 frame | đã duyệt (nhóm trưởng, 05/12/2026) |
| CR-T001-05 | Chỉ `traffic_light.color` là thuộc tính mutable | đã duyệt (nhóm trưởng, 05/12/2026) |

Mọi thay đổi từ v0 giữ nguyên Rule ID liên quan và chỉ áp dụng sau khi CR được duyệt.
