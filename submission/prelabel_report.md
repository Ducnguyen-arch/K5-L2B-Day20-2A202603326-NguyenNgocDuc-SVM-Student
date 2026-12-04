# Báo cáo pre-label

- Model: OpenCV baseline v1 (Canny+HoughLinesP lane, HSV blob traffic_light/traffic_sign, IoU tracker) — scripts/prelabel_opencv.py
- Pre-label: T001_clip_nhatrang01_model.xml (17 track)
- Đã sửa: T001_clip_nhatrang01_review.xml (10 track)
- Đã review: 10/17 track pre-label

| Accept | Edit | Delete | Missed |
|---|---|---|---|
| 0 (0%) | 1 (10%) | 9 (90%) | 2 |

Tỉ lệ accept / edit / delete tính trên số track pre-label đã review.
Missed là số track chỉ có trong bản đã sửa. Số này phản ánh các track bỏ sót mà nhóm đã bổ sung.

## Model bỏ sót (dài nhất trước, chọn tối đa 3 điểm cho báo cáo)

| Track | Lớp | Frame | Số frame |
|---|---|---|---|
| #17 | traffic_light | f0–f49 | 50 |
| #18 | traffic_light | f0–f49 | 50 |

## Chi tiết theo track

| Trạng thái | Track model | Track đã sửa | Lớp | Lý do sửa |
|---|---|---|---|---|
| edit | 0 | 0 | lane | hình, thuộc tính |
| delete | 1 | — | lane | — |
| delete | 2 | — | traffic_light | — |
| delete | 3 | — | traffic_light | — |
| delete | 4 | — | traffic_light | — |
| delete | 5 | — | traffic_light | — |
| delete | 6 | — | traffic_light | — |
| delete | 7 | — | traffic_light | — |
| delete | 8 | — | traffic_light | — |
| delete | 9 | — | traffic_light | — |

## Nguồn dữ liệu và pre-label

| Mục | Giá trị |
|---|---|
| Video gốc | YouTube `mLbwXWPyGmc`, kênh Cao Duy Phong: "Lái xe vào trung tâm Nha Trang từ cao tốc Cam Lâm" (dashcam, Nha Trang). Chưa thấy ghi giấy phép CC trên trang video. |
| Đoạn cắt | Tải đoạn 21:10–21:40 (`data/raw/nhatrang.mp4`, 1920×1080, 30 fps, AV1, không âm thanh), cắt clip từ giây 17 của đoạn tải, tức khoảng **21:27–21:37** trên YouTube |
| Clip | `clip_nhatrang01.mp4`: 10 s, 5 fps, 1280×720, **50 frame** (cắt bằng `svmlab.make_clips cut --start 17`), không commit video |
| Cảnh | Đường đô thị 2 chiều, ban ngày nắng. Xe đi sau một taxi màu xanh ngọc, có vạch tim vàng nét đứt bên trái. Phía trước là nút giao có đèn đỏ và biển cấm rẽ phải |
| Nguồn pre-label | Chưa có XML hay model Road v2.0 do Coach cấp, nên dùng baseline OpenCV tự viết (`scripts/prelabel_opencv.py`) chạy offline: lane = Canny + mặt nạ trắng/vàng + HoughLinesP (L1/R1), traffic_light = đốm đỏ/vàng/xanh sáng trên nền tối, traffic_sign = đốm màu có hình tròn/tam giác/chữ nhật, nối track bằng IoU, bỏ track < 3 frame |
| Lớp trong pre-label | lane, traffic_light, traffic_sign (3/9 lớp Road v2.0) |

## Phạm vi review

- Review **10/17 track đầu theo ID**: `0,1,2,3,4,5,6,7,8,9` (ID lấy từ `T001_clip_nhatrang01_model.xml`), gồm 2 lane (#0, #1) và 8 traffic_light (#2–#9).
- Các track chưa review là #10 (traffic_light) và #11–#16 (traffic_sign). Chúng được giữ nguyên trong `T001_clip_nhatrang01_review.xml`.
- Cách xem: dựng ảnh overlay có lưới tọa độ 100 px cho cả 50 frame, phóng to 3–4× vùng nghi vấn. Tọa độ sửa đo trên frame 1280×720. Cần mở lại trong CVAT để xác nhận trước khi dùng làm số liệu chính thức.

## Kết quả theo track đã review

| Track model | Lớp | Frame | Quyết định | Lý do (có số) |
|---|---|---|---|---|
| #0 | lane L1 | f0–f49 (50) | **edit**: color white → yellow, sửa hình | Đây là vạch tim **màu vàng** nét đứt, model ghi `white`. Model kéo polyline lên tới y = 432, đè lên đuôi taxi (đoạn bị che) và không xuống tới y = 690. Độ lệch ngang so với bản sửa tại y = 540/580/620: trung vị 4,9 px, trung bình 18,3 px, lớn nhất 145,7 px (f14). Có 23/50 frame lệch > 10 px (f14, f19, f15, f16 lệch 84–146 px). Bản sửa chỉ giữ đoạn nhìn thấy từ y = 690 lên y = 525, nơi vạch khuất sau taxi |
| #1 | lane R1 | f0–f46 (43) | **delete** | Bên phải làn xe không có vạch sơn. Polyline chạy chéo qua mặt đường trong bóng râm tới chân cột biển (~x 670, y 432), ở f36 còn đè lên xe máy. Đây là cạnh bóng râm hoặc mép đường, không phải lane |
| #2–#9 | traffic_light | f10–f49 (49 track-frame) | **delete** ×8 | Cả 8 track nằm cùng một chỗ (~x 104–128, y 88–120), là **chụp đèn đường màu xanh lá** trên cổng trang trí "Nha Trang" bên trái, không phải đèn tín hiệu. Model còn cắt vật này thành 8 track ngắn (3–11 frame), nếu giữ lại sẽ thành 7 lần đổi ID |

## Model bỏ sót: giải thích (2 track)

1. **#17 traffic_light, f0–f49 (50 frame), clip_nhatrang01**: đèn tín hiệu xe **đỏ** treo xa ở giữa nút giao, box ~10×18 px tại (582, 308)–(592, 326) ở f0. Ở f0, mặt nạ đỏ của model bắt được 6 px (vừa đủ ngưỡng diện tích tối thiểu 6 px²). Nhưng vùng quanh đèn có độ sáng V trung bình 116, cao hơn ngưỡng "xung quanh tối" là 110, vì vỏ đèn nằm sát nền trời. Do đó đèn bị loại.
2. **#18 traffic_light, f0–f49 (50 frame), clip_nhatrang01**: đèn tín hiệu xe **đỏ** trên cột bên phải, ngay trái biển cấm rẽ phải, box ~14×28 px tại (652, 389)–(666, 417) ở f0. Ở f0, đèn đỏ có V lớn nhất là 207, sát ngưỡng V ≥ 200 của model. Mặt nạ chỉ bắt được hai mảnh 1 px và 3 px, đều dưới ngưỡng diện tích 6 px², nên đèn bị loại.

Không thấy thêm lane hay vạch sơn nào bị bỏ sót trong phạm vi đã xem. Bên phải làn không có vạch, còn vạch mép trái bị xe trắng/đỏ che ở hầu hết các frame.

## Nhận xét và việc tiếp theo

- Trên 10 track đã review, model đạt **0% accept**: 9/10 track bị xóa và 1/10 track phải sửa. Nguồn này chưa đủ tốt để tiết kiệm công gán. Lỗi chủ yếu là false positive do màu sắc (đèn trang trí xanh lá, bóng râm). Nếu Coach cấp model Road v2.0 thật, nên chạy lại Task 2 với model đó.
- Các track chưa review (#10–#16) vẫn còn lỗi `check_tracks` báo: QCV-21 tại #14 traffic_sign f22 (#13 dừng ở f19, #14 bắt đầu ở f22, cùng một biển cấm rẽ phải tại ~(680, 400)) và QCV-24 tại #12 f5. Biển này đúng là biển cấm (`prohibitory`), nhưng model cắt nó thành 5 track (#12–#16). #11 (traffic_sign `warning`, f0–f3) là mảng tường cam, không phải biển. Theo quy định Task 2 (review tối đa 10 track) nên các track này để nguyên, sẽ sửa khi gán clip ở Round 1.
- Dữ liệu cá nhân: clip còn **biển số xe đọc được** (taxi phía trước, xe trắng bên trái). Không commit video hay ảnh chụp màn hình. Nếu tải lên CVAT của lớp, cần làm mờ trước hoặc hỏi Coach.
