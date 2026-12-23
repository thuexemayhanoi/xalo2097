# QA V2 lô 1

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 9 · Lỗi: 2 · Chờ QA: 0 · Còn lại: 687 · Tổng: 698

![Ảnh tổng hợp](lo-1.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| VL-001 | Thép mới cán | 18 | 18 | 17 | 14 | 13 | 9 | **89** | Đạt |
| VL-002 | Thép gỉ nhẹ | 17 | 18 | 17 | 14 | 13 | 9 | **88** | Đạt |
| VL-004 | Sơn cam bạc màu Trâu Sắt | 17 | 18 | 17 | 12 | 13 | 9 | **86** | Đạt |
| VL-010 | Crom cũ | 17 | 17 | 14 | 13 | 12 | 9 | **82** | Lỗi |
| VL-011 | Mối hàn | 19 | 17 | 17 | 14 | 11 | 9 | **87** | Đạt |
| VL-012 | Lưới thép | 17 | 18 | 14 | 13 | 12 | 9 | **83** | Lỗi |
| VL-013 | Tôn sóng | 19 | 17 | 17 | 14 | 13 | 9 | **89** | Đạt |
| VL-017 | Cao su lốp mới | 19 | 18 | 17 | 14 | 12 | 9 | **89** | Đạt |
| VL-019 | Nhựa đen nhám | 17 | 18 | 17 | 13 | 12 | 9 | **86** | Đạt |
| VL-021 | Kính xe sạch | 19 | 17 | 16 | 13 | 12 | 9 | **86** | Đạt |

## VL-001 · Thép mới cán: 89/100, Đạt

Chất thép mới cán rõ, xước và gỉ chỉnh được. Dùng được ở trung cảnh.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Bản sạch ra thép vảy cán xanh đen, có vệt trục cán.; Mặt rộng 6 m: tự tương quan cao nhất 0,08 ngoài bán kính 60 px, không thấy lặp.; Dải Do_gi 0 đến 1 đổi rõ từ sạch tới gỉ kín. Xước thấy rõ trên thép ở ảnh cận.

Lỗi còn lại: Gỉ cam tươi, hơi gắt so với nền thép xanh lạnh.; Vệt xước sáng chạy đè lên cả mảng gỉ.; Rìa mảng gỉ ở ảnh cận có viền xám lấm tấm.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-002 · Thép gỉ nhẹ: 88/100, Đạt

Gỉ có lớp và có chiều sâu. Khi dùng nên giữ Do_gi quanh 0,2 đến 0,4 cho đúng tên món.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Có rỗ, xước, vệt nước và rìa gỉ.; Mặt rộng 6 m: tự tương quan cao nhất 0,08, không thấy lặp.; Ảnh cận bản bẩn: gỉ phủ khoảng 42% khung. Dải Do_gi đổi rõ qua 5 bước.

Lỗi còn lại: Bản bẩn đặt Do_gi 0,65 nên thành gỉ nặng, không còn là gỉ nhẹ như tên món. Bản sạch (0,25) mới đúng tên.; Đốm vàng cam trong gỉ sáng, dày, nhìn xa hơi giống lửa.; Vài vệt xước rộng và mờ, giống vệt quệt hơn vết xước.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-004 · Sơn cam bạc màu Trâu Sắt: 86/100, Đạt

Lớp sơn bong và gỉ thuyết phục, đủ dùng ở trung cảnh. Độ bạc màu chưa đều, phải so lại với Trâu Sắt.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap, ảnh V1 và MAY-001/v2/preview.png. Thấy đủ sơn, sơn lót, gỉ, xước, ố.; Đo màu: mặt ngửa bão hòa 0,50; mặt đứng 0,85 đến 0,89. V1 là 0,48. Hông cabin MAY-001 V2 là 0,41.; Mặt rộng 6 m: tự tương quan cao nhất 0,11, không thấy lặp.

Lỗi còn lại: Mặt đứng cam đậm như sơn mới, chỉ mặt ngửa mới bạc màu. Đậm hơn hẳn V1 và cabin MAY-001 V2, cần khớp tông trước khi gắn lên xe.; Mảng bong nằm giữa tấm, cạnh và góc hộp gần như còn nguyên sơn, chưa đúng chỗ hay cọ.; Mặt sơn hộp và ống hơi mịn, nghiêng về nhựa.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-010 · Crom cũ: 82/100, Lỗi

Bản sạch đẹp, bản cũ thì chưa. Cần cho xước vào độ nhám và độ lồi của crom, làm rỗ sẫm, nhỏ, không đều.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Quả cầu sạch soi gương đúng chất crom.; Render thử 320×180, 8 mẫu: Do_xuoc từ 0 lên 1 chỉ làm đổi 0,6% điểm ảnh trên crom, nhưng đổi 10,7% trên mảng gỉ (ngưỡng 8/255).; Do_ban và Do_gi có tác dụng rõ. Mặt rộng 6 m: tự tương quan cao nhất 0,09, không thấy lặp.

Lỗi còn lại: Crom gần như không có xước dù bản bẩn đặt Do_xuoc 0,5. Xước chỉ hiện trên gỉ, ngược thực tế. Nhận ra: so ảnh cận ở Do_xuoc 0 và 1.; Rỗ gỉ là các chấm tròn đều, viền sáng, trông như giọt nước hoặc sơn trắng bắn. Thấy ngay trên tấm đứng và tấm phẳng bẩn trong preview.; Mảng gỉ có viền trắng gắt, như miếng dán lên mặt crom.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-011 · Mối hàn: 87/100, Đạt

Nhận ra mối hàn ngay, chi tiết tốt. Người dùng phải gắn VL_uv cho lưới trước khi áp.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Vảy hàn chồng, dải màu nhiệt xanh, tím, vàng đúng thứ tự, có giọt bắn.; Đếm lưới: mỗi mẫu ứng dụng 218.400 tam giác, cả bảng thử 466.968. File 5,95 MB.; Mặt rộng 6 m: nền không thấy lặp. Đỉnh tự tương quan 0,15 nằm dọc theo chính đường hàn.

Lỗi còn lại: Lưới không có thuộc tính VL_uv thì đường hàn tự nằm ở trục giữa vật thể. Trên quả cầu hiện thêm đường hàn thứ hai bị cắt ngang ở rìa phải. status.json không ghi điều này.; Cạnh trước tấm mẫu nằm có một mảng màu nhiệt lạc chỗ.; Lưới mẫu quá dày, không nên chép thẳng vào cảnh.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-012 · Lưới thép: 83/100, Lỗi

Lưới sạch và lưới gỉ dùng ở xa được, nhưng vật liệu bản bẩn chưa ra thép mạ kẽm. Cần giảm lớp trắng, giữ ánh kim và cho xước ăn vào kẽm.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Mẫu lưới đan sợi trên sợi dưới, có khung, nhận ra ngay.; Render thử 320×180, 8 mẫu: Do_xuoc từ 0 lên 1 chỉ đổi 1,4% điểm ảnh trên lớp kẽm, nhưng đổi 9,5% trên gỉ. Ti_le và Hat_giong có tác dụng rõ.; Mặt rộng 6 m: tự tương quan cao nhất 0,09, không thấy lặp.

Lỗi còn lại: Bản bẩn trên quả cầu và tấm phẳng trắng đục, vân xám, trông như đá hoa hoặc thạch cao, mất chất kim loại. Mặt rộng 6 m trông như đá mài.; Do_xuoc gần như không tác dụng trên kẽm, chỉ hiện vệt trắng mờ trên gỉ.; Gỉ thành mảng ngẫu nhiên, chưa tập trung ở nút giao sợi.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-013 · Tôn sóng: 89/100, Đạt

Tấm tôn nhận ra ngay, gỉ đi theo hướng nước chảy. Dùng được ở trung cảnh.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Hoa kẽm, gỉ chảy dọc, vệt nước và vít đều đọc được.; Mặt rộng 6 m: tự tương quan cao nhất 0,08, không thấy lặp.; Dải Do_gi đổi rõ, tới mức 1 thì có chỗ thủng.

Lỗi còn lại: Hoa kẽm to so với bước sóng tôn, nhìn gần hơi giống mảnh ghép.; Lỗ thủng ở Do_gi = 1 là màu đen, không xuyên qua thật.; Sóng nằm ở lưới mẫu, không nằm trong vật liệu. Tấm phẳng không tự thành tôn sóng.; Xước trên kẽm mờ, chỉ thấy ở ảnh cận.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-017 · Cao su lốp mới: 89/100, Đạt

Chất cao su mới rất rõ, nhất là trên lốp mẫu. Dùng được ở trung cảnh.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Lốp sạch đen than, ánh nhẹ; lốp bẩn bám bụi nâu ở hông và gai.; Mặt rộng 6 m: tự tương quan cao nhất 0,13, không thấy lặp.; Nhóm nút: Do_ban, Do_xuoc, Ti_le, Hat_giong đều được nối. Do_gi không nối.

Lỗi còn lại: Do_gi hiện trong bảng thông số và status.json nhưng không có tác dụng. Yêu cầu mã này không cần gỉ, nên bỏ hoặc ghi rõ.; Tấm phẳng bản bẩn phủ bụi gần kín, trông như đất hoặc da lộn. Vân khuôn thành sọc ngang đều.; Lốp mẫu nằm chìm 1,5 mm dưới sàn.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-019 · Nhựa đen nhám: 86/100, Đạt

Bản sạch đúng chất nhựa nhám, xước đọc được. Bản bẩn cần tách rõ hơn khỏi cao su và da.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Bản sạch là nhựa đen nhám, có vân sần; bản bẩn có bụi và xước trắng rõ.; Mặt rộng 6 m: tự tương quan cao nhất 0,08, không thấy lặp.; Nhóm nút: Do_ban, Do_xuoc, Ti_le, Hat_giong đều được nối. Do_gi không nối.

Lỗi còn lại: Vân sần ở ảnh cận giống vân da, bản bẩn dễ nhầm là da cũ.; Bản bẩn ngả nâu, cầu nhỏ ở Do_ban 0,5 đến 1 gần giống hệt cao su VL-017.; Do_ban từ 0,5 lên 1 đổi rất ít. Do_gi hiện trong bảng thông số nhưng không có tác dụng.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.

## VL-021 · Kính xe sạch: 86/100, Đạt

Kính trong, phản chiếu tốt, đúng tên kính xe sạch. Cần làm tham số bẩn mạnh hơn nếu muốn dùng cho xe bụi.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _vat_lieu và _ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. Object V1 còn đủ, không xê dịch.; Xem gốc preview, can-canh, kiem-lap và ảnh V1. Nhìn xuyên thấy thanh màu và hộp phía sau, phản chiếu rõ, hết nhiễu hạt so với V1.; Render thử 320×180, 8 mẫu: Do_ban thêm cung gạt, vệt mờ và bụi; Do_xuoc thêm vệt xước. Cả hai có tác dụng.; Mặt rộng 6 m: tự tương quan cao nhất 0,13, không thấy lặp.

Lỗi còn lại: Dải Do_ban trên 5 quả cầu nhỏ gần như không khác nhau. Ở mức 1 kính vẫn khá sạch.; Vệt mờ cuộn như sợi giun trên mặt rộng. Hạt bụi là mảnh trắng, hơi to.; Tâm cung gạt nước cố định theo gốc vật thể, lên kính lái thật phải gắn VL_uv.; Khung kính mẫu phía trước chìm khoảng 2 cm dưới sàn. Do_gi không có tác dụng.; File .blend lưu trước khi sửa cong-cu/v2/vl/nut.py: Ti_le chỉ co giãn họa tiết, không co giãn độ lồi (Bump Distance là số cố định). Script hiện tại dựng ra nhóm nút khác file đã lưu. Ở Ti_le = 1 hình không đổi. Cần dựng lại.; status.json để loi_con_lai trống dù còn lỗi. Ảnh nháp cũ kiem-cau-mat-phang.png vẫn nằm trong v2/.
