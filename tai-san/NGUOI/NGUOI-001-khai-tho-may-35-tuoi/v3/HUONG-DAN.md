# NGUOI-001 — Khải, bản cận V3 thử
Giữ bốn biến thể trang phục, 1,78 m và toàn bộ xương gốc V2. Đầu mới là lưới kín với hõm mắt, sống mũi, gò má và cằm tạc trong cùng bề mặt. Mắt có lớp mống/nước mắt, tóc là từng lọn hình học, vết dầu chỉ đặt ở má, da có chi tiết nhẹ, vải có đường chỉ vá. Không sao chép chân dung người thật.

- `NGUOI-001.blend`: tệp chỉnh sửa độc lập. Đầu cũ vẫn có tên gốc nhưng được ẩn trên bản V3. Xương đầu `dau` vẫn điều khiển phần mới; `Mo_mieng`, `Keo_khoe`, `Nang_may`, `Chop` còn chỉnh được.
- `can-2k.png`: ảnh cận 2048×1152. Thêm 8 góc xoay tĩnh và 3 biểu cảm tĩnh. Các hình dùng một biến thể trang phục để dễ đối chiếu gương mặt; tệp Blender vẫn có đủ 4 biến thể.
- `kiem-ky-thuat.json`: kiểm mở lại tệp, so sánh xương/tên cũ, kiểm lưới kín và phản hồi điều khiển. Không phải điểm QA độc lập.
- Hạn chế: không xuất clip biểu cảm 10 giây, chưa chứng minh chuyển động tự nhiên hoặc khớp thoại liên tục; chỉ giao tài sản và ảnh tĩnh ở vòng này. Chưa chứng nhận Đạt V3.

Dựng lại: Blender 4.3.2 Cycles CPU chạy `cong-cu/v3/nhan_vat_khai.py`. Kiểm lại: `cong-cu/v3/nhan_vat_kiem_khai.py`. Ghép bảng tĩnh: Python + Pillow chạy `cong-cu/v3/nhan_vat_bang_khai.py`.
