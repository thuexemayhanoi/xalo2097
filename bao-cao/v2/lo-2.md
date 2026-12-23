# QA V2 lô 2

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 15 · Lỗi: 5 · Chờ QA: 0 · Còn lại: 678 · Tổng: 698

![Ảnh tổng hợp](lo-2.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| VL-003 | Thép gỉ nặng | 18 | 17 | 17 | 14 | 13 | 9 | **88** | Đạt |
| VL-005 | Sơn vàng công nghiệp bong | 18 | 17 | 17 | 13 | 12 | 9 | **86** | Đạt |
| VL-006 | Sơn trắng bóng Điều Phối | 18 | 17 | 16 | 13 | 13 | 9 | **86** | Đạt |
| VL-007 | Nhôm xước | 18 | 16 | 17 | 13 | 13 | 9 | **86** | Đạt |
| VL-008 | Thép không gỉ | 17 | 17 | 16 | 14 | 13 | 9 | **86** | Đạt |
| VL-009 | Đồng oxy hóa | 19 | 18 | 17 | 14 | 13 | 9 | **90** | Đạt |
| VL-014 | Thép cháy xém | 16 | 16 | 15 | 13 | 13 | 9 | **82** | Lỗi |
| VL-015 | Thép phủ băng | 15 | 16 | 15 | 13 | 12 | 9 | **80** | Lỗi |
| VL-018 | Cao su lốp mòn nứt | 16 | 15 | 15 | 12 | 12 | 9 | **79** | Lỗi |

## VL-003 · Thép gỉ nặng: 88/100, Đạt

Đọc ra thép gỉ nặng ngay, có chiều sâu và có lớp. Dùng được ở trung cảnh.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,994 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 35,1; Do_ban 2,3; Do_xuoc 1,2. Ti_le co giãn cả hoa văn lẫn độ lồi, Hat_giong đổi mảng.; Bản bẩn: gỉ nâu cam nhiều lớp, có vảy bong, mép vểnh, rỗ sẫm. Bản sạch: thép xám còn mảng gỉ dày.; Nhóm nút trong file trùng script hiện tại (264 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,02 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Dải Do_gi bão hòa sớm: ba cầu nhỏ 0,5 đến 1 gần như giống nhau.; Do_ban gần như không thấy trên gỉ.; Đốm vàng cam dày và đều trên tấm đứng, nhìn xa hơi giống vân gỗ nu.; Mặt phẳng đi qua gốc vật thể có nếp gãy thẳng ở đúng tâm, do các lớp nhiễu cùng trùng tại gốc. Nhận ra: phóng to giữa tấm phẳng khi Do_gi = 0. Hat_giong khác 0 thì tránh được.; status.json để loi_con_lai trống dù còn lỗi.

## VL-005 · Sơn vàng công nghiệp bong: 86/100, Đạt

Sơn vàng bong nhận ra ngay, lớp lót và gỉ thuyết phục ở trung cảnh. Cần dựng lại file cho khớp script.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,996 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 62,7; Do_ban 4,0; Do_xuoc 0,6. Ti_le và Hat_giong có tác dụng.; Thấy đủ sơn vàng, sơn lót đỏ nâu, thép trần, gỉ và vệt ố chảy trên tấm đứng.; So với script hiện tại: 242 nút trong file, 245 nút khi dựng lại. Render hai bản chênh 0,10 trên thang 255, mắt không phân biệt được.; Mặt rộng 6 m: tự tương quan cao nhất 0,04 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: File .blend dựng trước khi sửa hàm paint() trong cong-cu/v2/vl/kim_loai.py, nên script hiện tại không ra đúng file đã giao. Hình gần như không đổi, cần dựng lại cho khớp.; Mảng thép trần xám phẳng, lì, trông như một lớp sơn xám khác hơn là kim loại.; Mép sơn bong phẳng, chưa thấy độ dày hay mép cong.; Xước chỉ là vệt nâu mờ, trung cảnh không thấy.; Bản sạch rất mịn, nghiêng về nhựa. Mặt rộng 6 m có mảng bong đều cỡ, hơi giống rằn ri.; status.json để loi_con_lai trống dù còn lỗi.

## VL-006 · Sơn trắng bóng Điều Phối: 86/100, Đạt

Trắng nhẵn, sạch và vệt bẩn có lý do, dùng được ở trung cảnh. Nên tăng lực của Do_xuoc.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,997 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 30,6; Do_ban 5,0; Do_xuoc 0,1. Render riêng Do_xuoc 0 và 1 ở 640×360: chỉ thấy vài vệt xám rất mờ, chênh lớn nhất 11.; Bản sạch trắng bóng như men, bản bẩn có vệt nước chảy từ bu lông và gờ, đúng hướng trọng lực.; Màu cầu sạch đo được RGB 201, 201, 200: trắng trung tính.; Nhóm nút trong file trùng script hiện tại (156 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,05 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Do_xuoc quá yếu: ở mức 1 chỉ thấy khi soi rất gần, trung cảnh coi như không có xước.; Do_gi chỉ làm bong ra lớp nền xám xanh, không có gỉ. Ở mức 1 mảng bong phẳng như sơn hai màu.; Bản sạch hơi giống sứ hoặc nhựa bóng, chưa ngả xanh lạnh như mô tả phe Điều Phối.; Ba cầu Do_ban từ 0 đến 0,5 gần như giống nhau.; status.json để loi_con_lai trống dù còn lỗi.

## VL-007 · Nhôm xước: 86/100, Đạt

Nhôm chải bị cào nhận ra ngay, tham số chỉnh có lực. Dùng được ở trung cảnh, cần chú ý cỡ vết cào.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,974 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 66,0; Do_ban 21,3; Do_xuoc 10,3. Ba tham số đều thấy rõ bằng mắt.; Có vân chải ngang, vết cào nhiều hướng, oxit trắng xám, vết quệt mờ. Khác rõ bản V1.; Đo trên ảnh cận: vết cào rộng 1,3 đến 3,7 mm, có vết dài hơn 10 cm.; Nhóm nút trong file trùng script hiện tại (272 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,04 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Vết cào ở bản bẩn quá to và lồi như khắc, xước tay thật mảnh hơn nhiều. Vật nhỏ nên giảm Ti_le hoặc Do_xuoc.; Ở ảnh cận, vân chải thành sọc đen cách đều như rãnh.; Vài vết cào chạy đè lên mảng oxit.; Do_gi = 1 thành cầu trắng đục như thạch cao, mất chất nhôm.; Mặt phẳng đi qua gốc vật thể có nếp gãy thẳng ở đúng tâm, do các lớp nhiễu cùng trùng tại gốc. Nhận ra: phóng to giữa kiem-lap.png. Hat_giong khác 0 thì tránh được.; status.json để loi_con_lai trống dù còn lỗi.

## VL-008 · Thép không gỉ: 86/100, Đạt

Bản sạch tốt, bản bẩn đẹp ở trung cảnh. Khi dùng nên giữ Do_gi dưới 0,5 cho đúng tên món.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,968 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 41,9; Do_ban 32,3; Do_xuoc 12,5. Ba tham số đều thấy rõ bằng mắt.; Bản sạch bóng, phản chiếu dải đèn và vân chải mảnh, tách được với nhôm VL-007. Bản bẩn có vệt ố chảy, xước, gỉ mảng.; Nhóm nút trong file trùng script hiện tại (324 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,05 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Gỉ bản bẩn thành mảng cam rộng 3 đến 8 cm, giống thép thường. Thép không gỉ nên là ố trà và chấm li ti.; Mảng gỉ có viền xám trắng, nhìn gần như sơn tróc hoặc địa y.; Ở ảnh cận, rìa vùng bẩn bị răng lược theo vân chải.; Tấm phẳng bẩn rất tối, gần màu thép súng. Do_gi = 1 gỉ kín, mất chất thép không gỉ.; Mặt phẳng đi qua gốc vật thể có nếp gãy thẳng ở đúng tâm, do các lớp nhiễu cùng trùng tại gốc. Nhận ra: phóng to giữa kiem-lap.png. Hat_giong khác 0 thì tránh được.; status.json để loi_con_lai trống dù còn lỗi.

## VL-009 · Đồng oxy hóa: 90/100, Đạt

Mã tốt nhất trong nhóm này: nhận ra ngay, vệt chảy có lý do, dải chỉnh rộng.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,992 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 99,9; Do_ban 5,9; Do_xuoc 3,4. Dải Do_gi đi đều từ đồng nâu tới xanh kín.; Lõi đồng nâu sẫm, cạnh sáng, patin xanh chảy thành vệt dọc trên tấm đứng và hộp.; Nhóm nút trong file trùng script hiện tại (164 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,06 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Ở ảnh cận, patin phẳng, ít hạt phấn, chuyển màu như mây.; Xước trên đồng là dải trắng mờ khá rộng, chưa giống vết cào lộ đồng sáng.; Do_ban tác dụng nhẹ.; Mặt phẳng đi qua gốc vật thể có nếp gãy thẳng ở đúng tâm, do các lớp nhiễu cùng trùng tại gốc. Nhận ra: phóng to giữa kiem-lap.png. Hat_giong khác 0 thì tránh được.; status.json để loi_con_lai trống dù còn lỗi.

## VL-014 · Thép cháy xém: 82/100, Lỗi

Ý màu nhiệt đúng nhưng quá rực và vết rộp giống giọt nước. Cần giảm bão hòa, thu hẹp dải tím xanh, làm muội đen hơn, sửa vết rộp thành mảng bong.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,995 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 25,3; Do_ban 8,8; Do_xuoc 3,1. Dải Do_gi đi từ vàng rơm, tím, xanh tới muội kín.; Thứ tự màu nhiệt đúng: vàng rơm, nâu, tím, xanh, xám, muội.; Đo màu preview: tấm đứng bão hòa trung bình 0,55, hộp sạch 0,63, 10% điểm trên 0,77 đến 0,82. Muội trên cầu bẩn RGB 47, 45, 43.; Nhóm nút trong file trùng script hiện tại (179 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,06 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Vết rộp là các chấm tròn bóng rời nhau, trông như giọt nước đọng. Thấy ngay trên cầu và tấm bẩn trong preview, rõ hơn ở ảnh cận.; Màu tím và xanh lam quá đậm, phủ cả tấm. Bản sạch và tấm đứng giống sơn đổi màu hoặc titan mạ hơn thép cháy xém.; Muội xám nâu, mờ, ranh giới mềm, trên cầu bẩn giống bùn khô phủ lên sơn xanh. Chưa có cảm giác than đen.; Mặt rộng 6 m thành mảng loang nhiều màu như bản đồ nhiệt.; Mặt phẳng đi qua gốc vật thể có nếp gãy thẳng ở đúng tâm, do các lớp nhiễu cùng trùng tại gốc. Nhận ra: phóng to giữa tấm phẳng. Hat_giong khác 0 thì tránh được.; status.json để loi_con_lai trống dù còn lỗi.

## VL-015 · Thép phủ băng: 80/100, Lỗi

Phân bố băng đúng nhưng chất băng chưa đọc ra, dễ nhầm đá cẩm thạch. Cần để lộ thép dưới lớp băng trong, thêm hạt sương và cho Do_ban có lực. Mã này dùng ở nhiều phim nên đáng sửa trước.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 9 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 36.736 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,994 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_gi 48,1; Do_ban 0,9; Do_xuoc 0,0. Ở Do_gi = 0, Do_xuoc chênh 0,8, chỉ hiện ở chỗ thép còn trần.; Băng dày ở mặt ngửa, mỏng ở mặt đứng và mặt dưới, đúng lý. Bản sạch trên cầu ra sương giá khá ổn.; Tấm phẳng bẩn RGB 175, 185, 189, bão hòa 0,08.; Nhóm nút trong file trùng script hiện tại (204 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,06 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Bản bẩn trên cầu và tấm phẳng trắng xanh đục, vân trắng mảnh, trông như đá cẩm thạch. Thấy ngay trong preview.; Ảnh cận giống bầu trời mây có tia sét: không thấy độ dày, độ trong hay thép ở dưới băng.; Tấm đứng nhăn nhúm như vữa tróc hoặc giấy bạc vò, sương giá không có hạt tinh thể lấp lánh.; Do_ban và Do_xuoc gần như không tác dụng, nên không có bản băng bẩn thật.; Cạnh dưới và bu lông không có băng đọng hay băng nhỏ giọt.; status.json để loi_con_lai trống dù còn lỗi.

## VL-018 · Cao su lốp mòn nứt: 79/100, Lỗi

Gắn lên lốp thì đoán được là lốp cũ, nhưng bề mặt đọc ra bùn khô. Cần thu nhỏ và làm mảnh vết nứt, hạ nền về đen xám, thêm xước thật.

Bằng chứng: Mở .blend bằng Blender 4.3.2: hệ mét, tỉ lệ 1, đủ vật liệu _mau_sach và _mau_ban, không nút lỗi, không dây lỗi, không ảnh ngoài hay thư viện ngoài. 19 object V1 còn đủ, trùng ma trận, số đỉnh và tên vật liệu với file V1. 71.308 tam giác cả bảng mẫu.; Xem cỡ gốc preview 1120×630, can-canh, kiem-lap 960×540 và ảnh V1. Mở file, tự render lại 320×180: tương quan 0,996 với preview đã giao.; Render cận 320×180, đổi từng tham số 0 và 1, chênh trung bình trên thang 255: Do_ban 21,0; Do_xuoc 19,3; Do_gi 0,0. Do_gi không nối vào nút nào, 26 nút trong nhóm không tới đầu ra.; Mạng nứt khoảng 5 cm một ô (Voronoi tỉ lệ 19), khe rộng vài mm. Lốp mẫu to nhất đường kính 0,8 m.; Đo màu preview: tấm sạch RGB 94, 88, 81, tấm bẩn 91, 83, 74. Cao su VL-017 bản sạch là 62, 59, 57.; Nhóm nút trong file trùng script hiện tại (98 nút).; Mặt rộng 6 m: tự tương quan cao nhất 0,04 ngoài bán kính 60 px, không thấy lặp.

Lỗi còn lại: Vết nứt là ô đa giác lớn, khe rộng, cộng màu nâu xám nên cầu, tấm phẳng và ảnh cận giống bùn khô nứt nẻ. Lốp cũ thật nứt mảnh, dày, chạy theo vòng hoặc theo hướng tâm.; Trên hông lốp mẫu, vết nứt vẫn là ô bùn nứt, thấy được ở trung cảnh.; Nền quá sáng và ngả nâu, kể cả bản sạch. Thiếu sắc đen xám của cao su.; Do_xuoc chỉ chỉnh vết nứt, không có vết xước nào. Chất mòn chưa thể hiện: gai lốp mẫu còn sắc cạnh.; Do_gi hiện trong bảng thông số và status.json nhưng không có tác dụng. Yêu cầu mã này không cần gỉ, nên bỏ hoặc ghi rõ.; status.json để loi_con_lai trống dù còn lỗi.
