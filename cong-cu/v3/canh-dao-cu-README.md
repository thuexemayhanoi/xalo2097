# Gara, phố và hộp đen — V3 phim 01
Tại gốc repo, Blender 4.3.2 chính thức có Cycles CPU/OIDN:
```sh
blender -b --python-exit-code 1 --python cong-cu/v3/canh_dao_cu.py -- CANH-001 CANH-004 DAOCU-048
blender -b --python-exit-code 1 --python cong-cu/v3/daocu_048_thu_khop.py
```
Chỉ lưu ảnh tĩnh. Hai cảnh giữ ba mức ánh sáng và đường guide cũ; camera `*_v3_cam_route_kiem_tra` chạy theo guide, hướng vào mục tiêu. `status.json` ghi tọa độ ở 5 frame được evaluate, không có tệp chuyển động.
CANH-001 cải thiện hai đầu hầm, riser/stringer/neo tay vịn, bàn thợ và dấu dầu tập trung; CANH-004 thêm rãnh thoát nước, vỉa, biển quận và vùng cận chi tiết 10 mm. DAOCU-048 giữ các object và transform V2 nhưng thêm viền ghép, bảng dữ liệu, vết dùng chọn lọc, nắp tháo, giá đế. Hộp đen được kiểm mẫu tỷ lệ ở góc trái của sàn thùng xe MAY-001; không gọi đó là vị trí chính thức trong cabin chưa mở khóa.
Các gói Blender nhúng DejaVu Sans Bold; xem giấy phép cạnh script và trong thư mục V3. Các hình ảnh, thiết kế hình học và bề mặt bổ sung tự dựng. Đây là ứng viên trình QA độc lập, không tự đánh dấu Đạt.
