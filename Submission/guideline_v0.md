# Hướng dẫn gán nhãn v0 · Nhóm T001 · Road v2.0

**Ngày:** 04/12/2026 
**Annotator:** 
**Phạm vi:** 5 lớp phần tử đường trong bảng dưới đây; áp dụng thống nhất ở cả hai vòng. Chỉ gán trên clip được phân công. Bỏ qua xe, người và mọi lớp ngoài phạm vi.

## Lớp được chọn

| Lớp | Dạng CVAT | Thuộc tính |
|---|---|---|
| `lane` | polyline | `position`: L1/R1/L2/R2/other; `style`: solid/dashed; `color`: white/yellow/other; `kind`: single/double |
| `drivable` | polygon | `area_type`: direct/alternative |
| `traffic_light` | rectangle | `color`: red/yellow/green/off/unknown; `type`: vehicle/pedestrian/beacon |
| `crosswalk` | polygon | Không có |
| `traffic_sign` | rectangle | `group`: prohibitory/mandatory/warning/information/supplementary/other |

**Lý do chọn theo clip của nhóm:** `lane` được chọn vì vạch kẻ đường xuất hiện xuyên suốt clip, hỗ trợ gán nhãn qua nhiều frame. `traffic_sign` được chọn vì clip có nhiều biển báo. `crosswalk` được chọn dù chỉ xuất hiện thỉnh thoảng để ghi nhận các vị trí qua đường khi chúng xuất hiện. `traffic_light` được giữ trong phạm vi theo lựa chọn của nhóm; chỉ gán khi đèn giao thông thực sự xuất hiện trong clip. `drivable` được chọn để biểu diễn vùng mặt đường có thể lưu thông; chỉ gán phần quan sát được trong clip.

## Quy tắc chung

1. **[R-T001-1] Vẽ làn đường:** đặt polyline dọc tâm vạch nhìn thấy và thêm điểm ở chỗ đổi hướng để đường bám theo vạch. Không tự nối qua phần bị che. Chọn `position`, `style`, `color`, `kind` theo hình ảnh; không đoán thuộc tính không thể quan sát.
2. **[R-T001-2] Vùng lưu thông:** tạo polygon sát ranh giới phần mặt đường có thể lưu thông. Chọn `direct` cho vùng lưu thông trực tiếp, `alternative` cho vùng thay thế được phân định rõ. Không gồm vỉa hè, công trình hay vùng không thể lưu thông.
3. **[R-T001-3] Vạch qua đường:** gán `crosswalk` cho vùng vạch dành cho người qua đường. Chỉ gán khi phân biệt được với dấu sơn khác; không tự vẽ phần bị che hoặc quá mờ.
4. **[R-T001-4] Gán biển báo:** vẽ rectangle bao phần biển báo nhìn thấy, không gồm cột đỡ. Chọn `group` theo nội dung/chức năng nhận diện được; nếu không đủ rõ, chọn `other` thay vì đoán nhóm cụ thể.
5. **[R-T001-5] Theo dõi đèn giao thông:** giữ cùng track ID khi đó vẫn là cùng một đèn qua các frame; cập nhật `color` tại frame màu hiển thị thay đổi thật. Dùng `off` khi đèn nhìn thấy nhưng tắt, `unknown` khi không xác định được màu; chọn `type` theo đèn xe, đèn người đi bộ hoặc beacon.

## Ca chưa rõ và ví dụ thực tế

**Thông tin đã quan sát:** vạch kẻ đường xuất hiện xuyên suốt clip; có nhiều biển báo; vạch qua đường xuất hiện thỉnh thoảng.  
**Ca khó và ví dụ gán nhãn:** sẽ ghi từ các frame đã xem trong lúc gán thử/gán nhãn; hiện chưa có clip ID, số frame hoặc ví dụ đối chiếu được cung cấp nên không tạo dữ liệu minh họa giả. Ghi tối thiểu 3 ca thật vào `edge_cases.csv` với clip, frame, mô tả, lựa chọn, phân loại A/B/C và Rule ID. Với quy tắc, ghi ví dụ dương/âm bằng clip và frame thực tế.

Mọi thay đổi từ v0 phải có CR, được duyệt theo quy trình lớp, giữ nguyên Rule ID liên quan và được ghi trong changelog. Chỉ áp dụng thay đổi đã duyệt; nếu chưa duyệt, tiếp tục dùng v0 và ghi trạng thái CR thực tế.
