# NGUOI-001 Khải — 3 ảnh chờ duyệt

**Trạng thái: Chờ Tổng Thống duyệt.** Không ghi “Đạt”, không chấm V3, không render phim.

| Ảnh | Kích thước | Render Cycles CPU | Điểm đã xem |
|---|---|---:|---|
| [Cận mặt](can-mat.jpg) | 1920×1080 | 135,57 s | Mắt giữ tỷ lệ thật, da mờ, tóc có lọn. Biểu cảm tĩnh và tóc còn nét cách điệu, chưa dùng như chứng nhận cận V3. |
| [Toàn thân](toan-than.jpg) | 1920×1080 | 106,47 s | Thấy hai mảng vá, khăn, chân và tay. Rig kiểm đủ năm chuỗi ngón mỗi tay; ngón chồng theo góc ở một bên và vết dầu khá nhẹ. |
| [Khải cạnh Trâu Sắt](gara.jpg) | 1920×1080 | 213,08 s | Có đủ người lẫn xe, cabin cam và cặp đèn tròn; gara có ánh sáng nóng/lạnh. Mặt người không phải tiêu điểm trong góc rộng. |

Đã giải mã và mở xem chính ba JPG giao, kèm crop tay trên ảnh toàn thân. Đã loại bản thử mặt quá mịn, hai tay dang cứng và tóc bị lóa; làm lại dáng tay, viền tóc, da và ánh sáng. Không có QA độc lập hay phê duyệt của chủ dự án.

## Dựng lại

Chạy `sh dung-va-render.sh /thu-muc-tam` từ thư mục này, với Blender 4.3.2. Tuỳ chọn `OIDN_DENOISE=/duong/dan/oidnDenoise` (Intel Open Image Denoise 2.5.1, chế độ CPU; Python có NumPy và Pillow) để tạo JPG đã khử nhiễu như bộ giao. Nguồn OIDN: https://github.com/RenderKit/oidn/releases/tag/v2.5.1, SHA-256 gói Linux x86-64 `743c3e2aff8c220d5d70fe6cb970fb3d36f2702d2693c61d1d148e404cf37cd6`. File `Khai.blend` đầy đủ texture được tạo trong thư mục kết quả; Git lưu script tái lập và ba ảnh.

- Nền, rig và phụ kiện MakeHuman CC0: `middleage_asian_male`, mắt `high-poly`, mày `eyebrow001`, mi `eyelashes01`, răng `teeth_base`, tóc gốc `short04`, yếm `male_worksuit01`, giày `shoes04`. Tạo riêng lọn tóc bổ sung, khăn, miếng vá, chỉ và lớp dấu dầu. Không dùng mô hình Khải trước đó.
- Dùng lại `MAY-001/v3` và `CANH-001/v3` của dự án ở chế độ chỉ đọc; giữ nhận diện Trâu Sắt và giấy phép đi kèm. Chỉ bố trí và thắp sáng lại cho ảnh mới; không dùng khung render cũ, không làm lại xe hay gara.
- `AGENTS.md` đã đồng bộ riêng từ `main` (blob `b5b07a70cdc8e013b83df3db4f0f68ddafc1b106`); mục 2.4: tái dùng mô hình, không tái dùng cảnh đã render. Chỉ có ba ảnh tĩnh, không áp dụng kiểm liên tập.
