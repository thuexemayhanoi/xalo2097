# Xá Lộ 2097 | V2 phim 01 (tài sản riêng lẻ)

- Phạm vi: 134 mã trong cột **Phim dùng**, gồm các mã dùng chung. Không dựng phim, không render clip phim, không đăng xuất bản.
- Dữ liệu gốc: xlsx V1 640 mã đã giao. Nhánh đầu vào GitHub `7f05e90` chưa có toàn bộ V1; không thay V1. 15 bộ tiếng động chưa có WAV trên nhánh này đã được kết xuất từ khuôn tổng hợp gốc trước khi phối gần/xa. Các bản nhạc V2 được soạn lại từ nhạc cụ tổng hợp, có stem riêng.
- Mỗi bản nháp có `<thư mục mã>/v2/status.json`. Các thành phần có file đưa kiểm đều chờ QA độc lập. Điểm V1 không được sao sang cột V2.
- Có ba mã bị khóa theo tiêu chuẩn: MAY-002 và CANH-009 chờ MAY-001 đạt V2; NHAC-035 chờ NHAC-001 đạt V2.
- Không đưa vào Git file trên 50 MB. Với NHAC-014, mỗi đường tín hiệu gồm sáu tệp WAV 30 giây nối theo offset, không chèn fade vào giữa đoạn. Bản nhạc vẫn đủ ba stem + mix.

## Dựng lại bằng CPU
Tại gốc repo, chạy `python cong-cu/v2/kiem_pham_vi.py <Excel-V1-da-giao>`. Dùng Blender có Cycles CPU và OpenImageDenoise (các ảnh mới dùng Blender chính thức 4.3.2). Tùy nhóm:

- `XALO_DENOISE=1 blender -b --python-exit-code 1 --python cong-cu/v2/vat_lieu.py -- VL-004`
- `blender -b --python-exit-code 1 --python cong-cu/v2/bang_vat_lieu.py -- VL-004` để xuất ảnh cầu và mặt phẳng.
- `XALO_DENOISE=1 blender -b --python-exit-code 1 --python cong-cu/v2/xe_va_canh.py -- MAY-001 CANH-001 CANH-004`
- `XALO_DENOISE=1 blender -b --python-exit-code 1 --python cong-cu/v2/dao_cu.py -- DAOCU-001`
- `XALO_DENOISE=1 blender -b --python-exit-code 1 --python cong-cu/v2/nhan_vat.py -- NGUOI-001`
- `XALO_DENOISE=1 blender -b --python-exit-code 1 --python cong-cu/v2/ky_xao.py -- KX-001`; chỉ render ảnh tĩnh, có lớp alpha và cache chuyển động.
- `python cong-cu/v2/tieng_dong.py SFX-001` và `python cong-cu/v2/nhac_phim01.py NHAC-001`. Dùng NumPy, SciPy và FFmpeg.
- Giọng Khải dùng VieNeu-TTS v3 Turbo, công cụ dự án đã ghi giấy phép ở `nguon-co-san/nguoi-va-giong/voice_director/LICENSES.md`. `python cong-cu/v2/giong_khai.py` chạy trong môi trường riêng có `vieneu==3.8.7` và `tokenizers==0.22.2`.

`cong-cu/v2/doi_chieu.py` kiểm chéo tên, cấp V2, ảnh, WAV và xuất bản sao Excel cập nhật riêng cột V2 thành “Đang làm”. Việc này không thay cho đánh giá mỹ thuật, diễn xuất hoặc phát âm độc lập.
