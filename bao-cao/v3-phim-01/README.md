# Xá Lộ 2097 – Báo cáo V3 phim số 1
**Chỉ là tài sản/ảnh thử/âm thanh riêng, không có phim. Không hợp nhất khi chưa đủ QA.**

- Phạm vi: 134 mã dùng ở phim số 1, 22 cần V3 theo từng dòng, 112 không cần. Có 20 bản thử; không mã nào được chứng nhận Đạt V3. V1/V2 không bị ghi đè.
- Trâu Sắt MAY-001 V2: ban đầu 82/100; bản sửa chấm 87/100 (ngưỡng 85), vẫn thiếu video kiểm chuyển động bắt buộc. MAY-002/CANH-009 chưa mở khóa. Bản thử Trâu Sắt V3: 89/100 (ngưỡng 92).
- Nhân vật Khải có ảnh cận 2048×1152, 8 góc và 3 biểu cảm; QA 77/100. Để đúng phạm vi không dựng phim, các video minh chứng chuyển động không được xuất trong vòng này. Không coi ảnh tĩnh/cache là bằng chứng thay thế.
- Gara CANH-001: 89/100; Thành Phố Số 9 CANH-004: 83/100; hộp đen DAOCU-048: 87/100. Đã chấm lại sau sửa máy quay, bậc hầm và thử lắp hộp đen trên thùng sau Trâu Sắt.
- QA vòng cuối: sơn cam 89, da dính dầu 74, kính đèn 91, tia hàn 87. Bản tia hàn có ảnh tĩnh HD và alpha riêng; thiếu clip kỹ thuật 5 giây. Không tệp nào tự tăng điểm khi có hình mới.
- Hai bản nhạc và giọng Khải có file đo đúng chuẩn kỹ thuật. Chưa có nghe thẩm định nhạc/diễn xuất. ASR cục bộ nhận sai tên Trâu Sắt, cần đối chiếu bằng tai trước khi duyệt.
- Tám bộ tiếng động có 44 WAV. Vòng lặp đã sửa và đo lại độc lập; trang Tiêu chuẩn ghi V3 không áp dụng cho tiếng động, trái với 8 dòng tài sản. Giữ dạng bản thử, không chấm Đạt V3.

**Tệp:** qa-doc-lap.json ghi từng mức điểm/phiên bản và điều còn thiếu; doi-chieu.json kiểm đủ 22 dòng, tên file và định dạng. Excel giao riêng chỉ cập nhật cột V3 đang làm của bản thử. Điểm V1/V2 giữ nguyên.

**Ưu tiên tiếp:** đạt MAY-001 V2 trước để mở khóa hai mã phụ thuộc; xác nhận cách xử lý 8 tiếng động và bằng chứng chuyển động cho các loại cần. Không nâng ngoài 22 mã trong vòng này.
