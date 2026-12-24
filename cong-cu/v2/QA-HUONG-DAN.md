# Hướng dẫn người kiểm độc lập V2

Bạn không tham gia dựng. Chỉ nhìn sản phẩm, yêu cầu và số đo. Đừng tin lời ghi trong `status.json` hay ghi chú của người dựng khi chưa tự kiểm. Không sửa file nào trong `tai-san/`, không commit, không mở Excel để ghi.

## Đọc trước
- `AGENTS.md` mục 1, 2 (2.2, 2.3), 4, 8.
- Dòng của từng mã ở trang **Tài sản** và dòng của loại đó ở trang **Tiêu chuẩn** trong `Kho-tai-san-55-phim.xlsx` (mở bằng openpyxl, chỉ đọc).

## Kiểm từng mã
1. Mở ảnh thật trong `v2/` và ảnh V1 để so. Xem ở cỡ gốc, không chỉ nhìn ảnh ghép.
2. Mở file `v2/<mã>.blend` bằng Blender nền (đường dẫn được giao kèm), đếm tam giác, kiểm hệ mét, gốc tọa độ, tên object và vị trí so với bản V1, vật liệu lỗi, ảnh ngoài bị thiếu.
3. Khi nghi ngờ thì tự render một góc nhỏ khác (tối đa 480×270, 12 mẫu, 1 luồng) vào thư mục nháp.
4. Trả lời 5 câu của mục 2.3.
5. Âm thanh: đo tần số lấy mẫu, bit, đỉnh, độ dài, mép vòng lặp, phổ. Ghi rõ là đo bằng máy, không nghe được bằng tai.

## Làm gọn
Chạy `cong-cu/v2/kiem_ky_thuat.py` một lần cho cả lô: nó in số đo từng mã và ghép một ảnh `<mã>.jpg` (ô đầu là V1, các ô sau là ảnh V2 theo thứ tự `anh_ghep`), kèm `<mã>-clip.jpg` nếu có clip. Mở từng ảnh ghép đó để xem. Chỉ mở ảnh gốc hoặc render thêm khi thấy điểm đáng ngờ hoặc khi điểm nằm quanh 82 đến 88. Mỗi mã thường chỉ cần một đến ba lượt mở.

## Chấm
Sáu tiêu chí, chấm riêng từng mã theo thực tế, không làm tròn lên cho đủ ngưỡng, không trừ cho có.
- Hình: `nhan_ra` 20, `ty_le_dang_chuyen_dong` 20, `vat_lieu_chi_tiet` 20, `phong_cach` 15, `ky_thuat` 15, `ho_so` 10.
- Tiếng: `nhan_ra` 25, `thoi_luong_nhip` 20, `do_day` 20, `hop_the_gioi` 15, `ky_thuat` 10, `ho_so` 10.

Thang điểm giữ nguyên: 85 là dùng tốt trong phim đăng YouTube ở trung cảnh; có lỗi người xem phổ thông nhận ra ngay thì dưới 85. Ngưỡng Đạt là 77, chủ dự án chốt ngày 24/12/2026. Chấm đúng như thấy, không nâng hay hạ điểm cho vừa ngưỡng.
Loại ngay: thiếu giấy phép, giống tác phẩm có sẵn, logo thật, địa danh thật, file không mở được.

## Trả kết quả
Ghi một file JSON tại đường dẫn được giao: danh sách
`{"ma","diem":{6 tiêu chí},"loai_ngay":false,"bang_chung":["đã mở gì, đo được gì"],"loi_con_lai":["..."],"nhan_xet":"1-2 câu","cho_qa":false,"nguoi_kiem":"Người kiểm độc lập, không tham gia dựng"}`.
Tiếng Việt, câu ngắn. Mã dưới 77 phải nêu lỗi cụ thể và cách nhận ra. Nếu được giao kiểm lại nền V1 của một mã, thêm `"v1":{"dat":true,"qa":"..."}` theo 4 điều kiện ở mục 4.1.

- **Không tự dựng ảnh thử hàng loạt.** Chấm theo ảnh trong `v2/` và số đo. Chỉ dựng tối đa 1 ảnh nhỏ (≤480×270, ≤8 mẫu) cho mã mà ảnh đã giao không đủ để kết luận; điều chưa kiểm được thì ghi rõ trong bằng chứng.
