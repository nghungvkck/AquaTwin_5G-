# Pi 2 · Trạm bờ

Thư mục `pi2/` trong bản dự án trên Pi 1 chứa bộ nhận thử ban đầu.
Bộ nhận đang dùng cho dashboard đầy đủ nằm ở `p2/` trong bản dự án trên WSL.
Xem [README chính](../README.md) để chạy hệ thống hiện tại.

## Bộ nhận hiện tại

Trên WSL, tại thư mục dự án, chạy:

```bash
conda activate myenv
python p2/receive.py --output /tmp/aquatwin-live.jsonl
```

Mở [dashboard](http://localhost:8000). Bộ nhận ghi mẫu cảm biến vào
`/tmp/aquatwin-live.jsonl` và trạng thái nguồn vào `/tmp/aquatwin-live-power.jsonl`.
Ảnh gần nhất và 180 mẫu GPS gần nhất được giữ trong bộ nhớ.

Trang tổng quan có bản đồ GPS nhìn từ trên xuống, camera MJPEG và chỉ số
môi trường. Khung dự báo có DO hiện tại, DO sau 30 phút, đồng hồ nguy cơ,
đồ thị DO 60 phút và cảnh báo mô phỏng. Pin và sạc nằm trên thanh đầu trang.
Cờ sụt áp được giữ trong API và log nguồn.

Bấm **Xem chi tiết** trong khu vực điều khiển để mở biểu đồ và bảng 8 mẫu
gần nhất. Bấm **Quay lại tổng quan** để trở về. Trên cửa sổ rộng, bố cục
gọn giúp xem camera hoặc biểu đồ cùng các số liệu liên quan. Camera lấp
đầy khung theo đúng tỷ lệ ảnh và có thể cắt bớt viền trên, dưới. Khung dự báo
và hàng điều khiển được thu gọn để nhường chỗ cho camera.

## Chuyển bộ nhận sang Pi 2

Chép `p2/receive.py` và `p2/dashboard.html` từ WSL sang Pi 2, giữ thư mục
`p2/`, rồi chạy tại thư mục dự án:

```bash
python3 p2/receive.py --host 0.0.0.0 --port 8000 --output p2/measurements.jsonl
```

Trên Pi 1, chạy `bash pi1/run.sh http://IP_PI2:8000` để bật cả bốn luồng.
Mở URL đó trên một thiết bị cùng mạng để xem dashboard.
