# Bằng chứng kỹ thuật — hai gói nhạc và giọng Khải
Đây là bảng giao của người dựng, không thay cho chấm độc lập.

| Mã | Giao | Đỉnh thực | Độ to tích hợp |
|---|---|---:|---:|
| NHAC-001 | 40 giây, bản nhận diện 5 giây, 4 stem | −3,8 dBTP | −16,4 LUFS |
| NHAC-034 | Bản mở 6 giây, 4 stem | −3,8 dBTP | −15,0 LUFS |
| GIONG-001 | 10 câu riêng, 5 cung diễn, một bản nghe liền, không nhạc nền | −5,382 dBTP cao nhất trong 10 câu | Mỗi câu có chủ đích động lực riêng; không ép LUFS ngắn |

- NHAC: xác minh phép cộng đúng từng mẫu nguyên PCM24 của 4 stem; không dùng audio mẫu ngoài. Có phổ ảnh, metadata vị trí cắt và script seed cố định. Đỉnh và LUFS của hai master được đối chiếu bằng FFmpeg EBU R128; từng stem còn có đỉnh nội suy 4× trong status.
- GIONG: kiểm định dạng WAV mono 48 kHz/24 bit và đỉnh nội suy 4× của từng câu; 'voice.json' lưu nguyên văn, chỉ đạo diễn, tham số tông và tốc độ. Nghe và đối chiếu từng câu, đặc biệt số 4, 5, 8, 10 có tên riêng. Không báo ASR đạt khi chưa đối chiếu được; giọng preset hợp lệ, không có clone.
- Không dựng phim, không xuất clip video. Không điền điểm tiêu chuẩn từ thông số kỹ thuật.
