HỆ THỐNG BÃI ĐỖ XE THÔNG MINH 3 NODE (ESP32 + MQTT + THINGSPEAK)

Giảng viên hướng dẫn: ThS. Huỳnh Lý Thanh Nhàn

## 1. Kiến trúc hệ thống
Hệ thống mô phỏng bãi đỗ xe thông minh bao gồm 3 Node hoạt động độc lập, giao tiếp thời gian thực qua giao thức **MQTT** (`broker.emqx.io`):

**Node 1 (Gate - Cổng ra vào):** Sử dụng ESP32 điều khiển Servo đóng/mở barrier dựa trên số lượng chỗ trống hiện tại. Trạng thái bãi đỗ (`CHO TRONG: X/6` hoặc `BAI DA DAY`) hiển thị trực tiếp trên màn hình LCD 16x2 I2C, kết hợp nút nhấn mở cổng, đèn LED báo hiệu và còi Buzzer.
**Node 2 (Sensors - Cảm biến):** Sử dụng ESP32 đọc trạng thái từ **6 cảm biến** (đại diện cho **6 ô đỗ xe** `s1` - `s6`). Khi có sự thay đổi, Node 2 phát dữ liệu JSON đồng bộ qua MQTT và tự động đẩy lịch sử trạng thái từng ô lên 6 Field của ThingSpeak (Channel ID: `3563891`).
**Node 3 (Display - Bảng điện tử):** Sử dụng ESP32 nhận dữ liệu từ MQTT để hiển thị sơ đồ 6 ô đỗ trực quan (`TRONG` / `CO XE`) trên màn hình OLED SSD1306.

## 2. Link Mô phỏng & Video Demo

* **Mô phỏng Node 1 (Gate):** [Nhấn vào đây để xem trên Wokwi](https://wokwi.com/projects/479829069849204737 )
* **Mô phỏng Node 2 (Sensors):** [Nhấn vào đây để xem trên Wokwi](https://wokwi.com/projects/479829087316388865)
* **Mô phỏng Node 3 (Display):** [Nhấn vào đây để xem trên Wokwi](https://wokwi.com/projects/479829111901312001)
* **Video Demo hoạt động (YouTube):** [Xem video tại đây](https://youtu.be/5PdFwH6uRf8)

## 3. Hướng dẫn chạy mô phỏng trên Wokwi
Để hệ thống hoạt động đồng bộ và không bị lỗi kết nối mạng, vui lòng thực hiện theo đúng thứ tự sau:
1. Mở song song 3 đường link mô phỏng ở 3 tab trình duyệt khác nhau.
2. Nhấn nút **Play** ở **Node 2** trước, đợi khoảng 2–3 giây để màn hình Console báo `Wi-Fi OK!` và `MQTT Connected!`.
3. Nhấn nút **Play** ở **Node 1** và **Node 3**. Hai Node này sẽ tự động gửi lệnh `sync` để đồng bộ dữ liệu thực tế từ Node 2.
4. Gạt các công tắc cảm biến ở Node 2 để quan sát sự thay đổi đồng thời trên màn hình OLED (Node 3), LCD (Node 1) và biểu đồ ThingSpeak. Nhấn nút ở Node 1 để kiểm tra tính năng đóng/mở barrier.

## 4. Thành viên thực hiện

| STT | Họ và Tên | Mã số sinh viên (MSSV) |

| 1 | Lê Thị Ngọc Thảo | DPM235482 |
| 2 | Nguyễn Thị Kim Ngọc | DPM235456 |
| 3 | Nguyễn Kim Ngân | DPM235452 |
| 4 | Bùi Võ Thảo Quyên | DPM235472 |
| 5 | Đỗ Thị Mỹ An | DPM235401 |
