# Hoàn thành V2: 698/698 món

Ngày 25/12/2026, nhánh `lam-v2`. Chưa gộp vào `main`, chờ chủ dự án duyệt.

## Kết quả

| Nhóm | Số món | Điểm thấp nhất | Trung bình |
|---|---|---|---|
| Xe, robot (MAY) | 83 | 75 | 84,8 |
| Bối cảnh (CANH) | 44 | 80 | 84,1 |
| Nhân vật (NGUOI) | 32 | 71 | 75,3 |
| Sinh vật (SV) | 11 | 78 | 80,4 |
| Đạo cụ (DAOCU) | 153 | 83 | 86,8 |
| Vật liệu (VL) | 60 | 82 | 86,4 |
| Kỹ xảo (KX) | 34 | 73 | 83,1 |
| Tiếng động (SFX) | 216 | 70 | 79,0 |
| Nhạc (NHAC) | 43 | 73 | 81,5 |
| Giọng (GIONG) | 22 | 73 | 80,2 |

Điểm trung bình 698 món: 82,6; thấp nhất 70, cao nhất 92. Số tính tại lô 192, sau khi 27 bối cảnh và 3 kỹ xảo được dựng lại, chấm lại; món nào cũng bằng hoặc cao hơn bản cũ.

- Ngưỡng 70/100 do chủ dự án chốt ngày 24/12/2026. Mỗi món được người kiểm độc lập chấm riêng, người dựng không tự chấm.
- Đã kiểm trên bản GitHub: đủ 698 mã, sổ Excel khớp `status.json`, món nào cũng có nguồn và giấy phép, không tệp nào rỗng hoặc trên 50 MB, không món nào bị đổi sau khi chấm.
- Ảnh tổng hợp: `tong-hop-nguoi.jpg` (32 nhân vật), `tong-hop-mau.jpg` (40 món tiêu biểu).

## Giới hạn cần biết

- **Âm thanh chấm bằng máy**, chưa có người nghe: 281 món. Nên nghe trước các món dùng cho phim số 1.
- **Nhân vật đạt cho trung cảnh**, chưa đạt cận mặt (V3 cần 92). Vải và tóc chưa mô phỏng theo gió.
- Chưa món nào được chạy lại toàn bộ từ script để so từng điểm ảnh; mới kiểm mã, seed và mở tệp thật.

## Tránh khi quay

- **NGUOI-031 Drovik:** cảnh ngồi quay gần vai; đứng yên nhìn từ sau lưng.
- **NGUOI-032 người Mặt Trăng:** lúc đang ngồi xuống quay gần tay; góc nhìn từ trên đỉnh mũ.
- **NGUOI-007:** không cắt thẳng từ bộ sạch sang bộ rách.
- **KX-020:** dùng trung cảnh. **KX-030:** lớp sóng chưa ghép thẳng vào cảnh khác được. **KX-034:** đổi màu tia theo phe.
- **Đường máy của nhiều bối cảnh quá nhanh cho 5 giây**, nặng nhất CANH-041, 019, 011: khi quay phải kéo dài hoặc chỉ dùng một đoạn.
- **CANH-042:** goc-04 có bộ đồ phi hành không mũ, trông như mất đầu. **CANH-040:** đầu robot hở cổ 5 cm. **CANH-019:** hai núi ở góc chính giống nhau. **CANH-035:** ba cặp máy còn chạm nhau.
- **CANH-016:** không quay từ sau lò. **CANH-037:** chỉ để trang trí.

## Chờ chủ dự án quyết

1. Duyệt bản V2 và cho gộp `lam-v2` vào `main` hay chưa.
2. Nghe GIONG-020 (Drovik) trong `nghe-thu/giong.mp4`: giọng dựng sẵn không ghi rõ người đọc gốc.
3. GIONG-008 giọng miền Trung, máy nghe sai dấu nhiều: giữ và thêm phụ đề, hay đổi giọng.
