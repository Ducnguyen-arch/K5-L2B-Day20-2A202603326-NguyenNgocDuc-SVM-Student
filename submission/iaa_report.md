# Báo cáo đồng thuận (IAA) · v0 và v1 · Nhóm T001

**Ngày:** 05/12/2026 · **Bộ dữ liệu:** `submission/cvat_export/v0` và `submission/cvat_export/v1` · **Cách đo:** `svmlab.iaa_video` (IoU ≥ 0,5 cho box/polygon, lệch ≤ 20 px cho polyline, α bootstrap seed 20)

## Cách đọc báo cáo

Vòng v0 và v1 của nhóm được đo trên **cùng một clip** bằng cách ghép bản xuất v0 với bản xuất v1 của
cùng người, nên **hai vòng so với nhau** và cho biết mức ổn định của nhãn sau khi rà soát. Vì mỗi clip
chỉ có một bản độc lập mỗi vòng, các chỉ số κ và α ở dưới được tính trên các cặp đã khớp của clip
đó; ở clip chỉ có một giá trị thuộc tính duy nhất thì κ và α **không xác định** (mọi cặp cùng một
giá trị) chứ không phải bằng 0.

## Tổng hợp nhanh

| Clip | Lớp | F1 (v0 → v1) | Lệch polyline TB | ≤ 5 px | κ | α (CI 95%) | ID switch /100 track-frame | Flicker |
|---|---|---|---|---|---|---|---|---|
| c01 | drivable | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c02 | drivable | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c05 | drivable | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c07 | crosswalk | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c07 | drivable | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c07 | lane | 1,000 → 1,000 | 0,0 px | 100% | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c07 | traffic_light | 0,812 → 0,812 | — | — | 1,000 | 1,000 [1,000; 1,000] | 0,0 → 0,0 | 0 → 0 |
| c07 | traffic_sign | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c09 | drivable | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c09 | lane | 1,000 → 1,000 | 0,0 px | 100% | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |
| c09 | traffic_sign | 1,000 → 1,000 | — | — | không xác định | không xác định | 0,0 → 0,0 | 0 → 0 |

**F1 gộp (micro) theo clip:** c01 = 1,000 · c02 = 1,000 · c05 = 1,000 · **c07 = 0,955** · c09 = 1,000.

## Vì sao `traffic_light` ở c07 chỉ đạt F1 = 0,812

Không phải lỗi hình học mà là **một track bị thiếu ở v0**: v0 có 4 track `traffic_light`, v1 có 5 track
(track 9 mới, 7 frame). Ghép v0↔v1 cho **6 FP** (hình có ở v1 nhưng không có ở v0) và 0 FN, đúng bằng
6/13 ≈ 0,46 nên F1 = 0,812. Sau khi áp dụng CR-T001-02 (ghi màu đèn đúng) và CR-T001-04 (mỗi vật thể
một track ID), track 9 được sửa lại thành đèn sáng → đây chính là bất đồng đã ghi ở `edge_cases.csv`
(EC-02) và `cr_form.csv` (`CR-T001-02`).

## Ý nghĩa từng chỉ số

- **F1 theo lớp:** 10/11 cặp (lớp, clip) đạt 1,000 vì v0 và v1 là cùng một người sửa tay nên hình gần
  trùng nhau; lớp `traffic_light` ở c07 đạt 0,812 do khác biệt số track (xem trên).
- **Độ lệch polyline:** chỉ có `lane` ở c09 và c07 là polyline; lệch trung bình **0,0 px**, 100% cặp
  nằm trong 5 px ở cả hai vòng. Các clip còn lại chỉ có polygon/rectangle nên không có chỉ số này.
- **Cohen's κ:** chỉ `traffic_light.color` ở c07 có đủ biến thể (n = 13 cặp) → **κ = 1,000**. Ba
  thuộc tính khác (`lane.style`, `lane.color`, `traffic_sign.group`) có đơn giá trị duy nhất nên κ
  không xác định, không phải bằng 0.
- **Krippendorff α (nominal, CI 95% bootstrap seed 20):** `traffic_light.color` α = **1,000**,
  CI 95% = [1,000; 1,000]. Các thuộc tính còn lại không đủ đơn vị đa biến nên α không xác định.
- **ID switch:** **0** trên toàn bộ 192 track-frame đã khớp ở v0 và 198 track-frame ở v1
  (0,0 / 100 track-frame) — không có hiện tượng đổi ID.
- **Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật):** **0** trên 192 track-frame ở v0
  và 198 track-frame ở v1; các track có thuộc tính mutable duy nhất là `traffic_light.color` và đều
  không nhấp nháy.

## Phân tích bất đồng

Ba ca bất đồng thật đã rà soát trên clip c07 và c09 (đều đã được sửa trong bản xuất v1):

1. **c07 · frame 0–6 · track 9 (`traffic_light`):** v0 không có track này; v1 thêm vào với
   `color=unknown` ở cả 7 frame trong khi đèn sáng rõ. → Đây là nguồn của 6 FP và F1 = 0,812.
   Sửa: đổi `color` sang `off`, tách thành track riêng. Quy tắc liên quan: R-T001-5, R-T001-7.
2. **c07 · frame 0 · track 2 và track 3 (`traffic_light`):** track 3 chỉ có **1 frame**, track 2 chỉ có
   **2 frame** (< 3) — `check_tracks` báo QCV-24 (mức chính). Hai track này là nhãn rác sinh ra khi
   chỉ gán đúng một khoảnh khắc của đèn. Sửa: xoá khỏi bản xuất v1. Quy tắc liên quan: R-T001-6.
3. **c09 · frame 2 · track 0 (`lane`):** polyline ở v0 bám vạch thiếu ở chỗ đổi hướng; v1 đã thêm
   điểm, lệch còn **0,9 px** so với v0 và nằm trong ngưỡng 5 px. Đây là sửa đúng hướng, không phải lỗi.
   Quy tắc liên quan: R-T001-1.

Ngoài ra, 3 clip xuất ở định dạng **CVAT for images** (`C03`, `C04`, `C06`) không dùng được cho
`iaa_video` (bài này cần CVAT for video 1.1). Với 3 clip đó nhóm tự đo IoU bằng `polygon_iou`:
F1 = 1,000 trên cả 3 clip (C03: 20/20 hình khớp, C04: 40/40, C06: 33/33), lệch trung bình
0,42 / 1,36 / 2,08 px.

## Tệp đầu vào

| Vòng | File |
|---|---|
| v0 | `T001_c01_thai.xml`, `T001_c02_thai.xml`, `T001_c05_thai.xml`, `T001_c07.xml`, `T001_c09.xml` |
| v1 | `T001_c01_thai.xml`, `T001_c02_thai.xml`, `T001_c05_thai.xml`, `T001_c07.xml`, `T001_c09.xml` |
