# So với team-gold và quyết định

Team-gold: `T001_c07_team-gold.xml`

| Annotator | F1 (micro) | Điểm F1 /15 | ID switch | IDsw/100 track-frame |
|---|---|---|---|---|
| T001_c07_an | 1,00 | 15,0 | 0 | 0,00 |

F1 theo lớp:

| Annotator | Lớp | TP | FP | FN | F1 |
|---|---|---|---|---|---|
| T001_c07_an | crosswalk | 8 | 0 | 0 | 1,00 |
| T001_c07_an | drivable | 20 | 0 | 0 | 1,00 |
| T001_c07_an | lane | 5 | 0 | 0 | 1,00 |
| T001_c07_an | traffic_light | 19 | 0 | 0 | 1,00 |
| T001_c07_an | traffic_sign | 18 | 0 | 0 | 1,00 |

Kappa thuộc tính trên cặp khớp với gold (n = số cặp):

| Annotator | Thuộc tính | n | kappa |
|---|---|---|---|
| T001_c07_an | traffic_light.color | 19 | 1,00 |
| T001_c07_an | lane.style | 5 | — |
| T001_c07_an | lane.color | 5 | — |
| T001_c07_an | traffic_sign.group | 18 | — |

## Phiếu QC 2

Mẫu kiểm: 66 nhãn (≥ 60) · lỗi nặng: 0 · lỗi chính: 3 (4,5%) · lỗi nhẹ: 24 · ca mơ hồ chờ duyệt: 0

**Quyết định: ✓ Release** — lý do: 0 lỗi nặng, lỗi chính 4,5% ≤ 5%, không còn ca mơ hồ chờ.

| Clip | Nhãn đã kiểm | Nhãn trong XML | Trạng thái mẫu |
|---|---:|---:|---|
| c01 | 14 | 28 | Đã lấy mẫu |
| c02 | 12 | 20 | Đã lấy mẫu |
| c05 | 12 | 20 | Đã lấy mẫu |
| c07 | 16 | 70 | Đã lấy mẫu |
| c09 | 12 | 60 | Đã lấy mẫu |

Chép số liệu vào memo 5 dòng (templates/decision.md). Rủi ro còn lại lấy từ thẻ metadata clip.

## Tệp đầu vào (SHA-256)

- `T001_c01_an.xml` · `709bb2aed97014853647fed07fde805a814b56807e9f873be290af056fd93852`
- `T001_c02_an.xml` · `c03970da6f6bf461d8fd05fa24f7f22146bda49ee9de0385ecfebd7d1f53eba8`
- `T001_c05_an.xml` · `5792b4969e138fcfd455eef742dda65d6fca1b7afab2b5ea4e0b92454723b45f`
- `T001_c07_an.xml` · `65f18153e9aa7ccda1c16339e577ff838b72b0563ca0abb445cae0cd30158eb5`
- `T001_c07_team-gold.xml` · `9fa05d2e48b51721d974a9f8dad33277dc8e3a227632dd3916217b1e725014a5`
- `T001_c09_an.xml` · `1a48ce675cac82ee67a390e16920b395e3b1860dc6c6d5d0fe99094d1c3ebc4e`
- `qc2_sheet.csv` · `dc4df3c9e830f2c96066d0387bc03e56c6fb355d91cf855a3507902d31d2bbbb`
