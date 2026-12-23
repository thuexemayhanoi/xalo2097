# QA V2 lô 7

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 39 · Lỗi: 16 · Chờ QA: 0 · Còn lại: 643 · Tổng: 698

![Ảnh tổng hợp](lo-7.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| DAOCU-025 | Đồng hồ đếm ngược treo tường | 19 | 17 | 14 | 13 | 12 | 9 | **84** | Lỗi |
| DAOCU-026 | Tấm thép giáp | 17 | 17 | 13 | 12 | 12 | 9 | **80** | Lỗi |
| DAOCU-027 | Lốp xe tải | 19 | 17 | 16 | 13 | 11 | 9 | **85** | Đạt |
| DAOCU-028 | Lốp mòn nứt | 17 | 14 | 14 | 12 | 11 | 9 | **77** | Lỗi |
| DAOCU-029 | Xích quấn bánh | 14 | 12 | 15 | 13 | 11 | 8 | **73** | Lỗi |
| DAOCU-030 | Ắc quy | 19 | 17 | 17 | 14 | 10 | 9 | **86** | Đạt |
| DAOCU-031 | Bình dầu phụ | 18 | 16 | 13 | 13 | 11 | 9 | **80** | Lỗi |
| DAOCU-032 | Két nước tháo rời | 18 | 17 | 16 | 14 | 12 | 9 | **86** | Đạt |
| DAOCU-033 | Động cơ diesel tháo rời | 19 | 16 | 17 | 14 | 12 | 9 | **87** | Đạt |
| DAOCU-034 | Hộp số | 15 | 14 | 16 | 13 | 11 | 8 | **77** | Lỗi |

## DAOCU-025 · Đồng hồ đếm ngược treo tường: 84/100, Lỗi

Dáng và chức năng rất rõ, vỏ thép xước gỉ tốt. Chưa đạt vì vết nứt giống cỏ trắng nằm ngay mặt số và chữ biển hỏng; sửa hai chỗ này là đạt.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 12.229 tam giác (giới hạn 20.000), 0,678×0,131×0,528 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền. Đọc được 07:00.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vết vỡ kính là 5 nét trắng nhọn mọc từ mép dưới màn, trông như bụi cỏ hoặc gai băng. Thấy ngay ở ảnh mẫu, giữa màn hình. Phải làm vết nứt mảnh, rẽ nhánh từ một điểm va, hoặc bỏ.; Chữ "XƯỞNG SỐ 9" có chữ Ở bị đặc ruột thành chấm trắng, thấy ở ảnh mẫu. Phải sửa lưới chữ có móc (Ơ).; Chữ số cháy sáng thành hồng nhạt, mất màu cam của đèn. Nên giảm độ phát sáng.; Hai số 0 sau dấu hai chấm gần dính nhau, trong khi hai số đầu cách xa. Nên chia lại khoảng cách.; Màn có mảng mờ trắng loang, giống mốc hơn là bám dầu.

## DAOCU-026 · Tấm thép giáp: 80/100, Lỗi

Tấm thép, bu lông, sơn tróc và gân sau tốt. Chưa đạt vì vệt cháy răng cưa lộ ngay ở góc chính.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 19.692 tam giác, sát giới hạn 20.000; 0,834×0,077×0,736 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Vệt cháy quanh mối hàn (DAOCU-026_quang_nhiet) là lưới phẳng 344 mặt, dày 0,05 mm, mép gãy khúc, không mờ dần.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vệt cháy quanh tấm vá và đường hàn là hình răng cưa đen, mép sắc, trông như giấy cắt hoặc gai nhọn. Thấy ngay ở ảnh mẫu, rất rõ ở cận cảnh. Phải thay bằng vệt loang mềm trong vật liệu, tối ở mép hàn rồi nhạt dần.; Đường hàn dưới là 9 khúc rời hai đầu xanh tím, giống mắt xích hơn là mối hàn. Nên nối liền và giảm màu xanh.; Viền hàn ở góc vát trên trái đổi sang trắng như răng, các cạnh khác xanh xám.; Có mảng tròn nhạt cạnh chữ "GIÁP 09" và cung tròn bên phải, không rõ nguyên nhân.

## DAOCU-027 · Lốp xe tải: 85/100, Đạt

Nhận ra lốp xe tải gai sâu ngay, khối gai và cao su thuyết phục, cỡ hợp Trâu Sắt. Đạt sát ngưỡng cho trung cảnh; chữ ngược cần sửa sớm vì món dùng ở 12 phim.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 17.352 tam giác, 0,956×0,253×0,956 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; So với lốp MAY-001 V2 (đường kính 0,942 m, rộng 0,296 m): đường kính khớp, hẹp hơn khoảng 15%.; Lật gương ảnh cận mới đọc được "SAO SỐ 9". Đo lưới: chữ S nằm bên phải khi nhìn từ mặt trước, nên chữ mặt trước bị ngược; mặt sau đúng.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Chữ nổi trên hông mặt trước bị ngược như soi gương. Ở trung cảnh chìm trong màu đen nên khó thấy, ở cận cảnh thấy rõ. Phải sửa trước khi quay gần hoặc làm ảnh bìa.; Chữ nổi gãy cạnh: chữ O thành hình thoi.; Hông lốp có vân sọc mảnh song song như lớp in 3D, thấy ở cận cảnh gần vai lốp.; Yếm trong bịt lòng lốp nên nhìn như vòng cao su đặc.; Lỗi chữ ngược chưa ghi trong status.json.

## DAOCU-028 · Lốp mòn nứt: 77/100, Lỗi

Nhận ra lốp cũ, bụi và gai cụt ổn. Chưa đạt vì phần nứt không đọc ra, chỗ rách giống rêu và sai cỡ so với xe.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 19.800 tam giác, sát giới hạn 20.000; 1,066×0,456×1,064 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; So với lốp MAY-001 V2 (đường kính 0,942 m, rộng 0,296 m): to hơn 13%, rộng hơn 54%. V1 đã sai cỡ sẵn (1,081×0,435 m).; 23 vết nứt chính trên hông dài khoảng 1 đến 3 cm, cùng màu đen với cao su; ở ảnh mẫu không thấy.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vết nứt gần như không thấy ở ảnh mẫu, trong khi đây là đặc điểm chính của món. Phải làm nứt dài hơn, hở hơn, có mép sáng, tập trung ở hông và chân gai.; Chỗ rách vai lòi lớp bố màu xanh rêu kèm sợi cam, trông như rêu bám. Lớp bố nên màu be xám, sợi thép xỉn.; Không khớp tỷ lệ Trâu Sắt như Excel yêu cầu: rộng gấp rưỡi lốp xe. Đặt cạnh xe sẽ thấy là lốp loại khác.; Chữ hông mặt trước bị ngược như soi gương, cùng lỗi với DAOCU-027.; Gai cụt đều và cạnh còn vuông, chưa ra kiểu mòn lệch một bên.

## DAOCU-029 · Xích quấn bánh: 73/100, Lỗi

Gỉ và vật liệu thép tốt, bánh xem thử đẹp, nhưng bản thân món là lồng thanh thép, không phải xích. Cần dựng lại phần xích.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: xích có 12.600 tam giác, 1,144×0,475×1,122 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Bánh xe trong ảnh chỉ là vật xem thử (DAOCU-029_xemthu_lop, xemthu_mam), không thuộc món.; Dựng 1 ảnh nhỏ 480×270, 8 mẫu, ẩn bánh xem thử: món chỉ còn một lồng thép cứng hình trống.; Đo khe từ mắt xích tới lốp xem thử: 14 đến 23 mm. Lốp MAY-001 có bán kính 0,471 m, rộng 0,296 m; vòng xích bán kính khoảng 0,54 m, hai vòng cách nhau 0,43 m, nên hở khoảng 7 cm mỗi phía.; Thu còn 160 px: đọc ra bánh xe bọc khung, chưa đọc ra xích.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Không phải xích: hai vòng bên là thanh thép thẳng nối thành đa giác, có khoen rời kẹp quanh. Phải thay bằng mắt xích thật móc vào nhau.; Dây ngang là một vòng thuôn dài hết bề rộng lốp, cứng như thang. Phải là chuỗi mắt xích nhỏ, võng và ôm theo gai.; Vòng xích lơ lửng quanh lốp, thấy rõ khe nền ở mép phải ảnh mẫu.; Không khớp bánh Trâu Sắt: hở khoảng 7 cm mỗi phía. Phải lấy cỡ theo lốp MAY-001.; status.json ghi "xích ôm sát bánh", không đúng số đo. Cũng cần ghi rõ bánh chỉ để xem thử.

## DAOCU-030 · Ắc quy: 86/100, Đạt

Nhận ra ắc quy ngay, cọc, kẹp cáp, nút châm và nhãn rõ. Dùng được ở trung cảnh; nên sửa dấu cộng và chữ Ơ.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 12.056 tam giác, 0,400×0,376×0,383 m gồm cả cáp và quai, thân khoảng 0,36×0,22×0,33 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo giao nhau: cáp dương cắt mép nắp ở 10 cặp mặt; quai không cắt vỏ.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Dấu cộng đỏ có ô đen ở giữa do hai thanh chồng trùng mặt. Thấy được ở ảnh mẫu. Phải gộp thành một khối.; Chữ "NƯỚC" trên nhãn có chữ Ơ đặc ruột thành chấm đen, cùng lỗi chữ với DAOCU-025.; Cáp đỏ lẹm nhẹ vào mép nắp phía phải.; Vỏ nhựa sần như da ở cận cảnh; muối ăn mòn là vài hạt sỏi rời, chưa thành mảng bám.

## DAOCU-031 · Bình dầu phụ: 80/100, Lỗi

Bình dầu, đai siết, van xả và gỉ đều ra chất. Chưa đạt vì mấy sợi đen lơ lửng ngay mặt chính.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 10.908 tam giác, 0,650×0,289×0,473 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo vệt dầu mặt trước (DAOCU-031_vet_dau): lưới dải rời, có chỗ cách vỏ bình tới 11 mm, đầu trên ở z = 0,36 m, không nối lên cổ rót.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vệt dầu là 6 sợi đen mép sắc, bắt đầu lơ lửng giữa mặt trước, trông như sợi tóc hoặc vết rạch. Thấy ngay ở ảnh mẫu. Phải làm vệt loang trong vật liệu, chảy liền từ cổ rót xuống.; Vệt dầu và gân dập đi xuyên qua chữ "DẦU DIESEL 60 LÍT", chữ L-Í-T dính nhau, khó đọc.; Đường hàn dọc nóc đè lên vành cổ rót thay vì dừng ở mép vành.; Xích nắp cắm mất vào nóc bình, không có tai móc.; Đai thép gấp khúc thô ở góc, cận cảnh thấy từng đoạn.

## DAOCU-032 · Két nước tháo rời: 86/100, Đạt

Nhận ra két nước ngay, bình đồng loang xanh và lá tản nhiệt mặt trước đẹp. Dùng được ở trung cảnh nhìn từ phía trước.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 18.076 tam giác, 1,167×0,198×0,506 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Kích thước giữ theo V1, V1 lấy theo mặt trước MAY-001; cabin MAY-001 rộng 2,2 m nên két lọt được.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Mặt sau là tấm phẳng, gỉ loang mờ như vải rằn, không có lá tản nhiệt. Thấy ở goc-2; tránh quay mặt sau cho tới khi thêm lá.; Hai ống nước đều ở phía trên, không có ống ra ở bình dưới.; Có 2 khe đen cắt ngang ở đầu khung trái, giống lỗi lưới ở cận cảnh.; Dòng "CHỜ NGUỘI MỚI MỞ" nhỏ, khó đọc trên điện thoại.

## DAOCU-033 · Động cơ diesel tháo rời: 87/100, Đạt

Đọc ra động cơ ngay, cổ xả gỉ, dây đai và nắp cam rất hợp Trâu Sắt. Món tốt nhất lô, dùng được ở trung cảnh.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 18.881 tam giác, 0,784×0,879×0,626 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền. Đọc ra động cơ nhờ cổ xả, puli và nắp cam.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Chữ nổi "TRÂU SẮT" dày, dấu mũ dính vào chữ và đè qua gân nắp, ở ảnh mẫu đọc hơi khó.; Quạt sau puli là đĩa đặc gắn que mảnh, chưa ra cánh quạt.; Thân máy còn vuông như hộp, mặt sau trống, chưa có bánh đà hay chỗ nối hộp số.; Bốn đầu kim phun có sứ trắng, dễ nhầm với bu-gi máy xăng.

## DAOCU-034 · Hộp số: 77/100, Lỗi

Vật liệu gang sơn, then hoa trục ra và cần số tốt. Chưa đạt vì người xem dễ tưởng là mô tơ điện nếu không đọc chữ, và chân đế treo khỏi đất.

Bằng chứng: Xem ảnh gốc V1, preview, goc-2, can-canh và ảnh ghép; phóng to các chỗ nghi ngờ.; Mở .blend: 14.074 tam giác, 0,479×0,715×0,550 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo chỗ tựa: chỉ mép mặt bích chạm đất. Chân đế cách đất 47 mm, đuôi hộp không có gì đỡ.; Trong ổ trục vào có một thanh nối đơn (DAOCU-034_chan_noi_1) chạy từ trục ra vành.; Thu còn 160 px, chuyển đen trắng: tách khỏi nền nhưng đọc ra mô tơ điện hoặc quạt công nghiệp.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Dáng giống mô tơ điện: thân trụ tròn có gân dọc, hộp vuông bên hông như hộp đấu dây, mặt bích tròn. Phải có chuông ly hợp loe rộng, thân bậc hoặc vuông, nắp cạnh bắt bu lông.; Chân đế lơ lửng 47 mm, cả hộp đứng ngang trên mép mặt bích. Thấy ở can-canh qua bóng đổ. Phải hạ chân chạm đất hoặc kê gỗ.; Mặt bích phía trước là vành phẳng trơn, không lỗ bu lông, vân xước giống vân gỗ.; Một thanh nối trơ trọi trong ổ trục vào, thấy ở ảnh mẫu, không có chức năng.; Bu lông xả dầu đè lên gân dưới bên hông.; status.json để loi_con_lai trống dù còn lỗi.
