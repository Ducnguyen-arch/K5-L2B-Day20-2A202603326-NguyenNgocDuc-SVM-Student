# Hướng dẫn gán nhãn v1 · Nhóm T001 · Road v2.0

**Ngày:** 05/12/2026 · **Thay thế:** guideline v0 (04/12/2026) · **Thay đổi:** theo `changelog.md` (CR-T001-01 → CR-T001-05, cả 5 CR đã duyệt)

**Phạm vi:** 5 lớp phần tử đường dưới đây; dùng nhất quán ở cả hai vòng. Chỉ gán trên clip được phân công trong `session.md`. Bỏ qua xe, người và mọi lớp ngoài phạm vi.

## Lớp được chọn

| Lớp | Dạng CVAT | Thuộc tính |
|---|---|---|
| `lane` | polyline | `position`: L1/R1/L2/R2/other; `style`: solid/dashed; `color`: white/yellow/other; `kind`: single/double |
| `drivable` | polygon | `area_type`: direct/alternative |
| `traffic_light` | rectangle | `color`: red/yellow/green/off/unknown; `type`: vehicle/pedestrian/beacon |
| `crosswalk` | polygon | Không có |
| `traffic_sign` | rectangle | `group`: prohibitory/mandatory/warning/information/supplementary/other |

**Lý do chọn (giữ nguyên từ v0):** `lane` xuất hiện xuyên suốt clip nên có dữ liệu gán qua nhiều frame; `traffic_sign` có nhiều biển báo trong clip; `crosswalk` xuất hiện thỉnh thoảng nhưng vẫn ghi nhận được; `traffic_light` chỉ gán khi đèn thực sự xuất hiện; `drivable` biểu diễn vùng mặt đường có thể lưu thông.

## Quy tắc chung

1. **[R-T001-1] Vẽ làn đường:** đặt polyline dọc tâm vạch nhìn thấy, thêm điểm ở chỗ đổi hướng để đường bám theo vạch. Không tự nối qua phần bị che. Chọn `position`, `style`, `color`, `kind` theo hình ảnh; không đoán thuộc tính không thể quan sát.
   *(v1 · CR-T001-03)* Vạch nằm ngang phải có đủ điểm để polyline bám theo vạch ở **mọi** frame; không dùng chung một ID cho hai vạch liền kề.
2. **[R-T001-2] Vùng lưu thông:** tạo polygon sát ranh giới phần mặt đường có thể lưu thông. Chọn `direct` cho vùng lưu thông trực tiếp, `alternative` cho vùng thay thế được phân định rõ. Không gồm vỉa hè, công trình hay vùng không thể lưu thông.
   *(v1 · CR-T001-01)* **Ngưỡng số:** mỗi điểm của polygon lệch không quá **20 px** so với ranh giới quan sát được, tâm polygon lệch không quá **25 px**. Sửa tay trong ngưỡng này được chấp nhận.
3. **[R-T001-3] Vạch qua đường:** gán `crosswalk` cho vùng vạch dành cho người qua đường. Chỉ gán khi phân biệt được với dấu sơn khác; không tự vẽ phần bị che hoặc quá mờ.
4. **[R-T001-4] Gán biển báo:** vẽ rectangle bao phần biển báo nhìn thấy, không gồm cột đỡ. Chọn `group` theo nội dung/chức năng nhận diện được; nếu không đủ rõ, chọn `other` thay vì đoán nhóm cụ thể.
5. **[R-T001-5] Theo dõi đèn giao thông:** giữ cùng track ID khi đó vẫn là cùng một đèn qua các frame; cập nhật `color` tại frame màu hiển thị thay đổi thật. Chọn `type` theo đèn xe, đèn người đi bộ hoặc beacon.
   *(v1 · CR-T001-02)* **Màu đèn:** đèn nhìn thấy rõ màu thì ghi đúng màu (`red`/`yellow`/`green`); đèn nhìn thấy nhưng tắt ghi `off`; chỉ ghi `unknown` khi đèn quá nhỏ hoặc quá mờ để xác định màu.
6. **[R-T001-6] Dọn nhãn rác:** track chỉ có 1–2 frame mà không phải vật thể đang xuất hiện ở rìa ảnh thì xoá, không giữ lại trong bản xuất.
7. **[R-T001-7] Mỗi vật thể một track ID:** không gộp hai vật thể vào một ID; khi vật thể bị che hoặc ra khỏi ảnh thì **giữ track và bật `occluded`**, không để track vắng rồi quay lại. Với `traffic_sign` và `traffic_light` (hình chữ nhật), nếu hộp dịch chuyển rõ rệt giữa hai frame liền kề thì kiểm tra lại xem có gộp nhầm hai vật thể không.
   *(v1 · CR-T001-04)*
8. **[R-T001-8] Thuộc tính đổi được:** chỉ `traffic_light.color` là thuộc tính mutable trong một track; `lane.*`, `traffic_sign.group`, `drivable.area_type` cố định trong cả track.
   *(v1 · CR-T001-05)*

## Ca chưa rõ và ví dụ thực tế

**Thông tin đã quan sát:** vạch kẻ đường xuất hiện xuyên suốt clip; có nhiều biển báo; vạch qua đường xuất hiện thỉnh thoảng; ở c07 có 4 đèn giao thông (2 xe, 2 người đi bộ) với 2 đèn sáng xanh.

**Ca khó và ví dụ gán nhãn:** 5 ca đã rà soát và ghi kèm clip/frame thật trong `edge_cases.csv`; 5 đề xuất sửa quy tắc nằm trong `cr_form.csv` (`CR-T001-01` → `CR-T001-05`).

| Rule | Ví dụ dương | Ví dụ âm |
|---|---|---|
| R-T001-2 | c09 f9: polygon `drivable` sửa tay lệch 0,8 px — trong ngưỡng 20 px → đạt | c06 f12: ranh giới lệch 8,4 px vẫn trong ngưỡng nhưng tâm lệch 27 px → cần sửa tiếp |
| R-T001-5 | c07 track 1 (đèn người đi bộ, `color=green` ở f0–f5) | c07 track 9 (v1): `color=unknown` ở cả 7 frame dù đèn sáng → sai |
| R-T001-1 | c09 track 0 (lane): thêm điểm tại f2, lệch 0,9 px | c09 f2: polyline chỉ bám một nửa vạch, thiếu điểm ở chỗ đổi hướng |
| R-T001-7 | c07 track 0 (đèn xe, f0–f5): giữ một ID xuyên suốt | c07 track 3: chỉ 1 frame, không phải vật thể rìa ảnh → nhãn rác, xoá |
| R-T001-8 | c07 track 1: `color` đổi `green` → `off` tại frame đèn tắt | c07 track 0: đổi `type` giữa `vehicle` và `pedestrian` trong một track → sai |

Mọi thay đổi từ v0 phải có CR, được duyệt theo quy trình lớp, giữ nguyên Rule ID liên quan và được ghi trong `changelog.md`. Chỉ áp dụng thay đổi đã duyệt; nếu chưa duyệt thì tiếp tục dùng v0 và ghi trạng thái CR thực tế.
