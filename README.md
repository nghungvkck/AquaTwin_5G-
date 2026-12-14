# AquaTwin 5G

Nguyên mẫu giám sát ao nuôi. Raspberry Pi (Pi 1) gửi dữ liệu qua HTTP.
Máy tính chạy WSL đóng vai trò Pi 2, nhận dữ liệu, ghi log và phục vụ dashboard.
Kết nối hiện dùng SSH reverse tunnel.

| Luồng | Nguồn trên Pi 1 | Nhịp gửi | Pi 2 |
| --- | --- | --- | --- |
| Cảm biến | `pi1/send.py`, dữ liệu mô phỏng | Khoảng 1 mẫu/giây | Ghi JSONL |
| Camera | `pi1/camera.py`, camera thật | JPEG 640 × 480, mặc định 10 FPS | Giữ ảnh mới nhất và phát MJPEG |
| GPS | `pi1/gps.py`, tọa độ mô phỏng | Khoảng 1 mẫu/giây | Giữ 180 mẫu gần nhất trong bộ nhớ |
| Nguồn | `pi1/power.py`, trạng thái nguồn và pin nếu có | Khoảng 10 giây/mẫu | Ghi JSONL riêng |

## Logic hoạt động hiện tại

```text
Raspberry Pi ngoài ao (Pi 1)
  ├─ Cảm biến môi trường mô phỏng ── JSON ─┐
  ├─ Camera thật ────────────────── JPEG ─┤
  ├─ GPS mô phỏng ───────────────── JSON ─┤
  └─ Trạng thái nguồn ───────────── JSON ─┘
                 ↓ HTTP qua đường hầm SSH
Máy tính WSL (Pi 2) → kiểm tra, lưu dữ liệu và phục vụ dashboard
                 ↓ HTTP
Trình duyệt → Tổng quan hoặc Xem chi tiết
```

1. **Pi 1 lấy dữ liệu và gửi.** Bốn chương trình chạy song song và gửi HTTP
   đến `127.0.0.1:18000` trên Pi 1. Đường hầm SSH chuyển các yêu cầu về
   `127.0.0.1:8000` trên WSL. Cảm biến và GPS gửi khoảng một mẫu mỗi giây,
   camera gửi khoảng 10 ảnh mỗi giây, nguồn gửi khoảng 10 giây một mẫu.
2. **Pi 2 xử lý từng luồng.** Bộ nhận kiểm tra dữ liệu đầu vào rồi ghi cảm
   biến và nguồn vào hai file JSONL riêng. Với GPS, bộ nhận giữ 180 mẫu gần
   nhất và lấy khoảng cách giữa hai tọa độ chia cho thời gian giữa hai mẫu
   để tính tốc độ. Hướng di chuyển cũng được tính từ hai tọa độ. Với camera,
   bộ nhận giữ khung hình mới nhất và đẩy ảnh qua luồng MJPEG.
3. **Trình duyệt hiển thị dữ liệu.** Camera nhận ảnh liên tục qua MJPEG.
   Dashboard đọc GPS khoảng mỗi giây, đọc cảm biến và nguồn khoảng mỗi
   5 giây. Trang tổng quan dùng tọa độ để vẽ vị trí, hướng và vệt di chuyển
   trong ao. Trang **Xem chi tiết** dùng tối đa 60 mẫu cảm biến gần nhất
   cho biểu đồ và hiển thị tối đa 8 mẫu trong bảng.
4. **Dashboard tính phần mô phỏng.** DO hiện tại, chuỗi DO 60 phút và DO
   sau 30 phút đều lấy từ cùng một hàm giả lập theo thời gian. Mức nguy cơ
   dựa trên DO dự báo trong kịch bản. Các nút sục khí và bơm chỉ đổi trạng
   thái trong giao diện. Camera và cờ sụt áp đọc từ Pi 1 là dữ liệu thực.
   Phần trăm pin và trạng thái sạc phụ thuộc vào số đo mà thiết bị cấp nguồn
   cung cấp cho Raspberry Pi.

## 1. Chạy Pi 2 trên máy tính

Mở terminal WSL tại thư mục dự án:

```bash
conda activate myenv
python p2/receive.py --output /tmp/aquatwin-live.jsonl
```

Mở [dashboard](http://localhost:8000). Trên WSL, nếu một bản bộ nhận từ cùng
thư mục dự án đang giữ cổng 8000, lệnh khởi động có thể dùng `ss` để thay
thế tiến trình đó. Nếu ứng dụng khác giữ cổng, bộ nhận báo cổng đang được sử dụng.

## 2. Mở đường hầm đến Pi 1

Chạy lệnh sau từ một terminal khác **trên máy tính**. Thay địa chỉ IP nếu Pi
đổi địa chỉ, và giữ phiên SSH mở trong khi gửi dữ liệu.

```bash
ssh -o ExitOnForwardFailure=yes -R 18000:127.0.0.1:8000 nghung@192.168.137.139
```

Cổng `127.0.0.1:18000` trên Pi 1 chuyển tiếp về cổng `8000` trên WSL.

## 3. Chạy bốn luồng trên Pi 1

Trên Raspberry Pi, vào thư mục dự án và kích hoạt môi trường đã cài:

```bash
cd ~/AquaTwin_5G
source .venv/bin/activate
```

Chạy cả bốn luồng bằng một lệnh trên Pi. Nhấn Ctrl+C để dừng cùng lúc.

```bash
bash pi1/run.sh
```

Script dùng `http://127.0.0.1:18000` mặc định. Giữ phiên SSH có tùy chọn
`-R` mở trong lúc chạy. Nếu Pi báo `Connection refused` ở cổng 18000,
kiểm tra đường hầm trên WSL và bộ nhận trên cổng 8000.

- **Cảm biến.** Terminal in JSON của mẫu sau khi gửi thành công. Các giá trị
  mô phỏng gồm nhiệt độ nước PT1000, pH, độ đục, EC/TDS, độ mặn, nhiệt độ và
  độ ẩm không khí SHT31. Bản trên Raspberry Pi cũng ghi mẫu vào
  `pi1/measurements.jsonl` trước khi gửi. Độ mặn hiện chưa được tính theo PSS-78.
- **Camera.** Cần camera Raspberry Pi và `rpicam-vid` hoặc `libcamera-vid`.
  Camera chạy liên tục, đồng thời bộ gửi lấy khung hình mới nhất để truyền.
- **GPS.** Pi 1 gửi kinh độ, vĩ độ và thời điểm đo. Pi 2 tính tốc độ và hướng
  từ hai mẫu liên tiếp. Quỹ đạo thay đổi theo thời gian và nằm bên trong ao
  mô phỏng, với đường bờ 14 điểm khai báo trong `p2/receive.py`.
- **Nguồn.** Pi 1 đọc cờ sụt áp qua `vcgencmd get_throttled`. Mức pin và trạng
  thái sạc cần thiết bị cung cấp số đo qua `/sys/class/power_supply`.

## Dashboard và dữ liệu

- **Tổng quan** dùng nền xanh đen với điểm nhấn xanh lá. Thanh đầu trang
  hiển thị kết nối SSH, GPS, Solar, sạc, pin, trạng thái Pi 1 và giờ Việt Nam.
  Bản đồ ao nhìn từ trên xuống nằm bên trái, có nền minh họa, thước tỷ lệ,
  diện tích mô phỏng, tọa độ và chú giải đặt ngoài mặt ao. Camera trực tiếp
  và khung dự báo DO nằm bên phải. Hàng dưới hiển thị thông số môi trường
  và ba nút điều khiển.
  Ảnh camera lấp đầy khung ngang, giữ tỷ lệ gốc và có thể cắt bớt phần
  trên, dưới. Trạng thái Pi 1 nằm trên thanh đầu trang để dành chỗ cho bản đồ
  và camera.
- **Dự báo chất lượng nước** hiển thị DO hiện tại, DO sau 30 phút, đồng hồ nguy
  cơ thiếu oxy, đồ thị DO mô phỏng trong 60 phút gần nhất và cảnh báo DO.
- Nút **Xem chi tiết** trong khu vực điều khiển mở trang dữ liệu, có biểu đồ
  theo từng chỉ số và bảng **Mẫu gần nhất** gồm tối đa 8 mẫu.
  Bấm **Quay lại tổng quan** để trở về.
- Trên cửa sổ rộng từ 1050 × 650 px, hai trang dùng bố cục gọn theo chiều cao
  màn hình. Trang tổng quan thu gọn khung dự báo, hàng thông số và cụm
  điều khiển để tăng chiều cao camera. Ba nút chia đều chiều rộng trong
  khung điều khiển. Trang dữ liệu dành phần chiều cao còn lại cho biểu đồ sau
  khi bố trí bảng mẫu.
- **DO, dự báo 30 phút, cảnh báo DO và điều khiển** chạy theo kịch bản mô
  phỏng trên dashboard. Các nút sục khí và bơm tuần hoàn chỉ đổi trạng thái
  hiển thị. Cảm biến, GPS và nguồn tiếp tục gửi qua API riêng.
- Mục Solar hiển thị chưa có dữ liệu. Khi Pi 1 chưa thấy thiết bị báo dung
  lượng pin, thanh đầu trang để trống phần trăm pin. Cờ sụt áp vẫn có trong
  API và log nguồn.

| API đọc | Nội dung |
| --- | --- |
| `/api/measurements` | Tối đa 60 mẫu cảm biến gần nhất |
| `/api/camera` | JPEG gần nhất |
| `/api/camera/stream` | Luồng MJPEG cho dashboard |
| `/api/gps` | Tọa độ, tốc độ và hướng tính được |
| `/api/gps/pond` | 14 điểm đường bờ ao mô phỏng |
| `/api/power` | Mẫu nguồn mới nhất |

Theo dõi log cảm biến và nguồn trên WSL:

```bash
tail -f /tmp/aquatwin-live.jsonl /tmp/aquatwin-live-power.jsonl
```

Hai file nằm trong thư mục tạm. Để giữ log trong dự án, chạy bộ nhận với
`--output p2/measurements.jsonl`. Bộ nhận sẽ ghi log nguồn vào
`p2/measurements-power.jsonl`.

## Chạy bộ nhận trên Raspberry Pi 2

Chép `p2/receive.py` và `p2/dashboard.html` từ bản dự án trên WSL sang
Raspberry Pi 2, giữ tên thư mục `p2/`. Thư mục `pi2/` trong bản dự án trên
Pi 1 chứa bộ nhận thử ban đầu. Khi hai Pi
cùng mạng, chạy trên Pi 2:

```bash
python3 p2/receive.py --host 0.0.0.0 --output p2/measurements.jsonl
```

Trên Pi 1, chạy `bash pi1/run.sh http://IP_PI2:8000`. Mở URL đó trong trình
duyệt trên cùng mạng để xem dashboard.
