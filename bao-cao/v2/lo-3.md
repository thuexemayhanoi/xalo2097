# QA V2 lô 3

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 17 · Lỗi: 4 · Chờ QA: 0 · Còn lại: 677 · Tổng: 698

![Ảnh tổng hợp](lo-3.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| VL-004 | Sơn cam bạc màu Trâu Sắt | 17 | 18 | 16 | 13 | 13 | 9 | **86** | Đạt |
| VL-010 | Crom cũ | 18 | 17 | 16 | 13 | 14 | 9 | **87** | Đạt |
| VL-012 | Lưới thép | 18 | 18 | 16 | 13 | 13 | 9 | **87** | Đạt |
| VL-016 | Thép phủ cát | 16 | 17 | 14 | 13 | 11 | 8 | **79** | Lỗi |

## VL-004 · Sơn cam bạc màu Trâu Sắt: 86/100, Đạt

Tông cam bạc giờ đồng đều và gần với cabin Trâu Sắt, tấm có bu lông trông thuyết phục ở trung cảnh. Nên cho xước rõ hơn và mòn ở cạnh khi lên V3.

Bằng chứng: Xem ảnh gốc V1, preview, can-canh, kiem-lap; xem MAY-001/v2/preview.png để so tông.; Đo bằng kiem_ky_thuat.py: mở được file, hệ mét, tỉ lệ 1, 376 tam giác mẫu V1, object V1 đủ và không lệch, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Nhóm nút trong .blend (237 nút) có cùng loại nút, thông số và số dây nối với nhóm nút script hiện tại tạo ra (chưa so từng dây).; Đo màu trên preview: mặt đứng bão hòa 0,62 đến 0,64 (lần trước 0,85 đến 0,89), mặt ngửa 0,37 đến 0,39. Mặt đứng đã bạc, hết cảnh cam đậm như mới.; Ảnh thử 480x270, 12 mẫu, góc cận cảnh, dựng trước khi có lệnh ngừng dựng. Do_gi 0 lên 1 đổi 91% điểm ảnh; Do_xuoc 0 lên 1 chỉ đổi 2,6%; Do_ban, Ti_le, Hat_giong đều có tác dụng.; Mặt rộng 6 m: tự tương quan cao nhất 0,15, không thấy lặp.; Chưa kiểm được: góc nhìn khác của mẫu ứng dụng (đã dừng dựng để nhường máy); chưa gắn lên xe hay cảnh thật.

Lỗi còn lại: Xước rất mờ. Do_xuoc kéo hết mức vẫn chỉ ra vài vệt xám mảnh, ở trung cảnh gần như không thấy.; Mảng bong vẫn chủ yếu nằm giữa tấm. Cạnh và góc hộp, đầu bu lông gần như nguyên sơn, chưa đúng chỗ hay cọ; mới có vài vết nhỏ ở mép tấm và gờ.; Bản sạch lì và mịn, quả cầu và tấm phẳng hơi giống đất nung hoặc nhựa mờ.; Viền sơn lót xám quanh mỗi mảng gỉ gần đều nhau, nhìn cận hơi giống bản đồ.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png (06:12, trước lần dựng lại) vẫn nằm trong v2/, không khớp bản hiện tại.

## VL-010 · Crom cũ: 87/100, Đạt

Đọc ra crom cũ ngay, xước và rỗ đã đúng chỗ. Dùng được ở trung cảnh, tránh quay sát chỗ rỗ bắt đèn.

Bằng chứng: Xem ảnh gốc V1, preview, can-canh, kiem-lap, phóng to tấm bu lông và cặp cầu, tấm phẳng.; Đo bằng kiem_ky_thuat.py: mở được file, hệ mét, tỉ lệ 1, 376 tam giác mẫu V1, object V1 đủ và không lệch, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Nhóm nút trong .blend (286 nút) có cùng loại nút, thông số và số dây nối với nhóm nút script hiện tại tạo ra (chưa so từng dây).; Ảnh thử 480x270, 12 mẫu, góc cận cảnh, dựng trước khi có lệnh ngừng dựng. Do_xuoc 0 lên 1 đổi 13,0% điểm ảnh, xước nằm trên crom (lần trước 0,6%). Do_gi đổi 76%, Do_ban đổi 29%.; Lỗi cũ: xước không ăn vào crom, đã hết. Viền trắng quanh gỉ, đã hết, thay bằng quầng nâu. Rỗ tròn đều như giọt nước, phần lớn đã hết, rỗ nay sẫm và không đều. Độ lồi không theo Ti_le, đã sửa.; Mặt rộng 6 m: tự tương quan cao nhất 0,11, không thấy lặp.; Chưa kiểm được: góc nhìn khác của mẫu ứng dụng (đã dừng dựng để nhường máy); chưa gắn lên xe hay cảnh thật.

Lỗi còn lại: Chỗ rỗ bắt đèn vẫn lóe trắng thành đám, nhìn cận giống vụn kính hoặc sơn trắng bắn. Thấy ở nửa phải can-canh.png và giữa tấm bu lông.; Mảng gỉ cam tươi, vân mềm, nhìn cận hơi giống lửa; nên sẫm và nhiều hạt hơn.; Mặt phẳng lớn nhìn thẳng (kiem-lap) ra đá xám đốm cam, mất cảm giác crom. Chỉ nên dùng cho chi tiết nhỏ và cong.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png (06:12, trước lần dựng lại) vẫn nằm trong v2/, không khớp bản hiện tại.

## VL-012 · Lưới thép: 87/100, Đạt

Đã ra chất thép mạ kẽm, lưới nhận ra ngay. Dùng được ở trung cảnh, cần đẩy Do_gi lên nếu muốn thấy lưới cũ.

Bằng chứng: Xem ảnh gốc V1, preview, can-canh, kiem-lap, phóng to hai tấm lưới và cặp cầu, tấm phẳng.; Đo bằng kiem_ky_thuat.py: mở được file, hệ mét, tỉ lệ 1, 6768 tam giác mẫu V1, object V1 đủ và không lệch, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Nhóm nút trong .blend (274 nút) có cùng loại nút, thông số và số dây nối với nhóm nút script hiện tại tạo ra (chưa so từng dây).; Ảnh thử 480x270, 12 mẫu, góc cận cảnh, dựng trước khi có lệnh ngừng dựng. Do_xuoc 0 lên 1 đổi 11,2% điểm ảnh, xước nằm trên kẽm (lần trước 1,4%). Do_gi đổi 99%, Do_ban đổi 7%.; Lỗi cũ: bản bẩn trắng đục như thạch cao, đã hết, cầu và tấm có ánh kim. Xước không ăn vào kẽm, đã hết. Gỉ chưa dồn vào nút giao, đã sửa, thấy ám nâu ở nút giao của lưới sau. Độ lồi không theo Ti_le, đã sửa.; Mặt rộng 6 m: tự tương quan cao nhất 0,05, không thấy lặp.; Chưa kiểm được: góc nhìn khác của mẫu ứng dụng (đã dừng dựng để nhường máy); chưa gắn lên xe hay cảnh thật.

Lỗi còn lại: Gỉ trên lưới bản bẩn nhạt. Từ xa khó phân biệt với lưới sạch; bản bẩn nên tăng Do_gi.; Do_gi từ 0 đến 0,5 gần như không đổi, rồi tăng gắt từ 0,75 (hàng cầu nhỏ trong preview). Khó chỉnh mịn.; Hoa kẽm to, cạnh sắc, trên tấm phẳng hơi giống vải rằn ri hoặc đá ghép. Trên sợi lưới thì không lộ.; Mặt rộng 6 m nhìn thẳng giống đá granit. Vật liệu này nên giữ cho sợi lưới và khung.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png (06:12, trước lần dựng lại) vẫn nằm trong v2/, không khớp bản hiện tại.

## VL-016 · Thép phủ cát: 79/100, Lỗi

Tấm đứng và hộp đọc được là thép bám cát, nhưng mặt ngửa bản bẩn chỉ còn cát. Cần nối Do_xuoc, giảm độ phủ để hở thép và gỉ, làm lại vân thép hở.

Bằng chứng: Xem ảnh gốc V1, preview, can-canh, kiem-lap, phóng to tấm bu lông và cặp cầu, tấm phẳng.; Đo bằng kiem_ky_thuat.py: mở được file, hệ mét, tỉ lệ 1, 4804 tam giác mẫu V1, object V1 đủ và không lệch, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Nhóm nút trong .blend (158 nút) có cùng loại nút, thông số và số dây nối với nhóm nút script hiện tại tạo ra (chưa so từng dây).; Đọc nhóm nút trong .blend: đầu vào Do_xuoc có 0 dây nối. Ảnh thử 480x270, 12 mẫu, góc cận cảnh, dựng trước khi có lệnh ngừng dựng. Do_xuoc 0 lên 1 đổi 0,0% điểm ảnh.; Do_gi có nối, nhưng 0 lên 1 trên tấm phẳng bản bẩn đổi 0,0% điểm ảnh vì cát che kín. Do_ban, Ti_le, Hat_giong có tác dụng rõ.; Có thêm một ảnh thử hộp bản sạch: cát dày, mép vón, viền cát trên cạnh hộp trông thật.; Mặt rộng 6 m: tự tương quan cao nhất 0,07, không thấy lặp.; Chưa kiểm được: Do_gi trên phần thép hở (đã dừng dựng để nhường máy). Chưa kiểm được: gắn lên xe hay cảnh thật.

Lỗi còn lại: Không có xước. Do_xuoc hiện trong bảng thông số và status.json (bản bẩn đặt 0,5) nhưng không nối vào đâu. Chuẩn V2 yêu cầu có xước. Nhận ra: đổi Do_xuoc từ 0 sang 1, ảnh y nguyên.; Bản bẩn trên tấm phẳng phủ cát 100%, không còn chút thép nào. Preview trông như ván ép hoặc bìa, can-canh như bảng bần ghim đinh, kiem-lap như vải nỉ nâu có sợi ngang.; Vì cát che kín nên Do_gi vô hiệu trên mặt ngửa bản bẩn, chưa đạt ý "chỉnh được độ gỉ". Không ảnh giao nào cho thấy rõ gỉ.; Phần thép hở là vệt dọc nhòe, giống ảnh bị rung, thiếu vết cát mài và xước.; Vùng chuyển từ cát sang thép trên tấm đứng nhăn như sơn rộp.; status.json để loi_con_lai trống, không ghi Do_xuoc vô hiệu. Thư mục v2/ chưa có VL-016.py để dựng lại.
