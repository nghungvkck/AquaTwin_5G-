# Pi 1 · Trạm ngoài ao

Pi 1 gửi bốn luồng HTTP song song về bộ nhận trên WSL. Xem [hướng dẫn toàn hệ thống](../README.md)
để mở đường hầm SSH từ máy tính.

## Chạy trên Raspberry Pi

```bash
cd ~/AquaTwin_5G
source .venv/bin/activate
```

Chạy cả bốn luồng bằng một lệnh:

```bash
bash pi1/run.sh
```

Script gửi đến `http://127.0.0.1:18000` mặc định. Giữ phiên SSH có đường hầm
mở trong lúc chạy. Nhấn Ctrl+C để dừng cả bốn luồng.

- `send.py` tạo số đo môi trường mô phỏng, ghi vào `pi1/measurements.jsonl`
  trước khi gửi và in payload JSON sau khi bộ nhận phản hồi thành công.
  Bỏ `--interval 1` để gửi một mẫu.
- `camera.py` dùng `rpicam-vid` hoặc `libcamera-vid` để tạo ảnh JPEG
  640 × 480 ở 10 FPS. Khâu chụp và khâu gửi chạy song song.
- `gps.py` gửi tọa độ mô phỏng mỗi giây. Quỹ đạo thay đổi theo thời gian
  và nằm bên trong đường bờ nhận từ `/api/gps/pond`. Pi 2 tính tốc độ và hướng.
- `power.py` gửi trạng thái nguồn mỗi 10 giây. Cờ sụt áp đến từ
  `vcgencmd get_throttled`. Mức pin và trạng thái sạc cần thiết bị báo số đo
  qua `/sys/class/power_supply`.

Trên dashboard, dùng **Xem chi tiết** để xem biểu đồ và 8 mẫu cảm biến gần nhất.
Camera và GPS nằm trên trang tổng quan. Pin và sạc nằm trên thanh đầu trang.
Pi 2 giữ cờ sụt áp trong API và log nguồn.

Khi dùng Pi 2 trên cùng mạng, chạy `bash pi1/run.sh http://IP_PI2:8000`.
