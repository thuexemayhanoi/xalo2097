# QA V2 lô 5

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 29 · Lỗi: 6 · Chờ QA: 0 · Còn lại: 663 · Tổng: 698

![Ảnh tổng hợp](lo-5.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| DAOCU-002 | Mỏ lết lớn | 18 | 17 | 16 | 13 | 13 | 9 | **86** | Đạt |
| DAOCU-005 | Mặt nạ hàn | 19 | 18 | 16 | 14 | 13 | 9 | **89** | Đạt |
| DAOCU-006 | Máy cắt plasma | 18 | 17 | 16 | 13 | 13 | 9 | **86** | Đạt |
| DAOCU-008 | Búa tạ | 18 | 17 | 17 | 13 | 13 | 9 | **87** | Đạt |
| DAOCU-009 | Bộ tua vít | 19 | 17 | 15 | 13 | 13 | 9 | **86** | Đạt |
| DAOCU-010 | Bàn nguội | 19 | 17 | 16 | 13 | 13 | 9 | **87** | Đạt |
| DAOCU-011 | Ê-tô | 18 | 16 | 14 | 13 | 10 | 9 | **80** | Lỗi |
| DAOCU-012 | Xe đẩy đồ nghề | 19 | 17 | 16 | 14 | 11 | 9 | **86** | Đạt |
| DAOCU-013 | Cẩu động cơ | 19 | 18 | 15 | 14 | 12 | 9 | **87** | Đạt |
| DAOCU-014 | Máy nén khí | 18 | 13 | 16 | 13 | 9 | 9 | **78** | Lỗi |

## DAOCU-002 · Mỏ lết lớn: 86/100, Đạt

Ba lỗi nặng lần trước đã hết thật. Đọc ra mỏ lết ngay, răng và núm ổn ở trung cảnh. Đạt sát ngưỡng.

Bằng chứng: Kiểm lại lần 2. Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 5.561 tam giác (giới hạn 20.000), 0,115×0,312×0,038 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Lỗi lần trước: đáy lơ lửng 3 mm đã hết, đo đáy z = 0,0 mm.; Răng đầu hàm tĩnh trước hở 0,92 mm, nay hở 0,21 mm; các răng khác đo thấy chạm hàm. Dựng 1 ảnh thử 480×270, 8 mẫu, góc thấp: hàng răng liền hàm, không thấy khe.; Núm khía nay là các gờ ren trong hốc có khung, không còn lưới lỗ vuông.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Mặt trên hai hàm vẫn loang mờ như khói, thấy ở can-canh.; Khung hốc núm là hộp nổi trên lưng, bốn góc khung hở khe đen nhỏ.; Lỗ treo ở đuôi cán là đĩa có đáy, không phải lỗ thủng.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-005 · Mặt nạ hàn: 89/100, Đạt

Lỗi quai treo rời đã sửa đúng. Dáng rõ, da vỏ và khung kính tốt.

Bằng chứng: Kiểm lại lần 2. Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 13.948 tam giác (giới hạn 20.000), 0,268×0,266×0,282 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Lỗi lần trước: quai hở vỏ 30 mm đã hết. Đo núm chỉnh và quai đều cắt vào vỏ (202 và 102 cặp tam giác), cả món là một cụm liền.; goc-2 nhìn phía sau: quai bắt vào hông mặt nạ, có đầu chốt bên trong.; Kính đã có vết bắn hàn, 26 chấm.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Kính vẫn là mảng xanh đen phẳng, không phản chiếu; chấm bắn hàn nhỏ và đều, cận cảnh nhìn như sao trên màn hình.; Vỏ còn ít dấu cháy và dầu.; DAOCU-005_dai_sau còn tên nhưng 0 tam giác, hình thật ở _dai_sau_luoi_v2: cảnh cũ gọi tên này sẽ mất quai.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-006 · Máy cắt plasma: 86/100, Đạt

Hai lỗi chồng hình lần trước đã hết. Gỉ, sơn tróc và đèn xanh lạnh tốt, còn lỗi bố trí nhỏ.

Bằng chứng: Kiểm lại lần 2. Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 15.123 tam giác (giới hạn 20.000), 0,805×0,813×0,400 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Lỗi lần trước: hông phải hết chồng hình, chỉ còn 7 thanh tản nhiệt sạch; xem preview và can-canh cắt phóng to.; Vạch sáng nay ở z 153–158 mm, chữ ở z 291–309 mm, cách hơn 130 mm.; Giắc cắm vẫn cắt khe gió cuối 29 cặp tam giác.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Giắc cắm còn đè lên chân khe gió cuối.; Dấu của chữ "CẮT" chạm viền đen phía trên; chữ nhỏ, khó đọc trên điện thoại.; Viền đen trơn quanh mặt trước vẫn giống khe hở trống.; Khe gió là thanh nổi, không phải khe lõm; số 45 lệch phải màn hình.; _quai và _day còn tên nhưng 0 tam giác.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-008 · Búa tạ: 87/100, Đạt

Ba lỗi nhìn thấy ngay lần trước đều đã sửa. Gỗ và thép đọc đúng chất.

Bằng chứng: Kiểm lại lần 2. Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 8.657 tam giác (giới hạn 20.000), 0,191×0,412×0,082 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Lỗi lần trước: cán hết khe ván và chấm đinh, thớ gỗ chạy liền dọc cán, đuôi bo tròn.; Cán nghiêng xuống, điểm thấp nhất nằm ở đuôi, z = 0,5 mm, nên đuôi đã tựa sàn. Trước đây cán treo ngang.; Mặt đập tròn mịn, không còn cạnh đa giác nhìn thấy (392 mặt mỗi bên).; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Dài 41 cm, ngắn so với búa tạ thật; giữ theo V1 nhưng status.json chưa nêu lý do.; Cán sạch và đều, chưa có dấu mồ hôi, dầu, mòn chỗ tay cầm.; Mặt trên đầu búa trơn, tróc sơn chỉ tập trung ở một mặt.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-009 · Bộ tua vít: 86/100, Đạt

Vòng cổ hở đã hết, tay cầm cân hơn. Dấu dùng mới ở mức vừa đủ.

Bằng chứng: Kiểm lại lần 2. Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 14.224 tam giác (giới hạn 20.000), 0,197×0,256×0,033 m, đáy z = 0,2 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Lỗi lần trước: vòng cổ nay ôm sát tay cầm, đo ở ngưỡng 0,1 mm không còn vòng nào rời; cận cảnh hết khe đen.; Tay cầm dày 33 mm, trước 41 mm. Vân cao su đã mịn.; Nắp đuôi cách tay cầm 0,2–0,5 mm, không nhìn thấy.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Tay cầm có bám bẩn ở rãnh và vài vết xước, nhưng chưa có dấu dầu rõ, mòn cạnh hay sứt như yêu cầu.; Vòng thép ở gốc thân gồ ghề, viền răng cưa ở hai cây cán đen.; Phản chiếu trên thân thép đen trắng gắt, gợn sóng.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-010 · Bàn nguội: 87/100, Đạt

Lỗi ngăn kéo xuyên chân đã hết thật. Bàn đọc ra ngay, có câu chuyện sử dụng.

Bằng chứng: Kiểm lại lần 2. Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 14.004 tam giác (giới hạn 20.000), 1,701×0,761×0,980 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Lỗi lần trước: ngăn kéo không còn cắt chân bàn, đo 0 cặp tam giác giao với cả bốn chân; mép phải ngăn ở x tối đa 0,713 m, thân chân từ 0,729 m.; Mặt bàn chỉ còn khe chạy một chiều, thớ gỗ theo chiều ván.; Hoa kẽm ở kệ đã nhỏ lại; đã thêm vết dầu, lỗ khoan, vết búa.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Vết dầu là mảng phẳng một màu, mép cứng; ở preview hắt sáng thành mảng xám bạc như vũng nước hoặc miếng dán.; Vết búa hình vòng nhỏ trông như long đen để quên.; Khung giằng sau cắt nhẹ vào lưng vỏ ngăn khoảng 7 mm, không lộ ở ảnh giao.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-011 · Ê-tô: 80/100, Lỗi

Dáng ê-tô và mâm xoay tốt. Chưa đạt vì hai dải đen trùng mặt nằm đúng chỗ dễ thấy nhất và hàm trước thiếu mặt kẹp.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 12.488 tam giác (giới hạn 20.000), 0,274×0,435×0,228 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Preview, goc-2, can-canh đều thấy một dải đen tuyền chạy dọc đỉnh cả hai hàm.; Đo: mặt trên tấm kẹp và mặt trên hàm cùng ở z = 0,228 m và chồng diện tích, tức trùng mặt. V1 cũng có dải đen này, V2 chưa sửa.; Bắn 559 tia từ giữa hai hàm vào hàm trước: 559 tia gặp thân sơn cam, 0 tia gặp tấm kẹp. Tấm kẹp trước lún 0,2 mm trong thân hàm. Hàm sau thì 559/559 tia gặp tấm kẹp.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Dải đen trên đỉnh hai hàm nhìn như khe rỗng hoặc lỗi hình. Nâng tấm kẹp cao hơn thân hàm khoảng 1 mm hoặc khoét hốc cho tấm kẹp.; Hàm trước không lộ tấm kẹp có khía. Đẩy tấm ra phía sau khoảng 5 mm như hàm sau.; Chữ "Ê-TÔ" ở hông vỡ nét, không đọc được.; Khía trên tấm kẹp hắt sáng trắng cháy, nhìn như tấm đục lỗ.; Ít dấu dầu ở vít và mặt kẹp.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-012 · Xe đẩy đồ nghề: 86/100, Đạt

Xe đồ nghề rõ ràng, có đồ bỏ quên trên khay. Dùng tốt ở trung cảnh, cần nâng giẻ nếu quay gần.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 16.156 tam giác (giới hạn 20.000), 0,700×0,494×0,905 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Xem đủ ảnh và cắt phóng to. Bánh, càng, thân, tay ngăn đều nối liền, đáy z = 0.; Đo: giẻ lau cắt gân thảm ở 3 gân; can-canh thấy 4 vệt xám đâm qua mặt giẻ. Ở preview cỡ thường không nhận ra.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Gân thảm đâm xuyên giẻ lau, chỉ thấy ở cận cảnh. Nâng giẻ lên khoảng 2 mm trước khi quay gần.; Góc khay trước trái hở hai khe đen do các thanh viền không khép.; Thảm cao su nhìn như thanh kim loại.; Mặt trước gần như chưa sứt sơn, dấu dầu ít.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-013 · Cẩu động cơ: 87/100, Đạt

Đúng cấu tạo cẩu động cơ: cần ống lồng, xi lanh, chân chữ U, móc có khóa. Dùng được ở trung cảnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 12.896 tam giác (giới hạn 20.000), 0,699×1,345×1,815 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; Xem đủ ảnh và cắt phóng to khớp cần, móc, chân đế, bánh.; Đo: xi lanh có chốt xuyên ở cả hai đầu, cần nối cột, bốn bánh chạm đất z = 0, cả món là một cụm liền.; Mắt xích đầu cách đầu cần 0,93 mm, không có tai treo. Hai gân tam giác trên dầm đế cách chân cột 21 mm.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Xích treo sát mặt đầu cần, không có tai hoặc chốt treo.; Hai gân tam giác trên dầm đế đứng rời chân cột, không đỡ gì.; Sơn còn khá mới, chưa thấy dầu ở xi lanh và khớp.; Chữ "1 TẤN" nhỏ, xoay dọc, khó đọc.; DAOCU-013_moc còn tên nhưng 0 tam giác, móc thật ở _moc_luoi_v2.; can-canh lộ mép phông nền ở góc phải, chỉ là lỗi ảnh xem thử.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-014 · Máy nén khí: 78/100, Lỗi

Vật liệu và ý tưởng tốt, nhận ra máy nén khí ngay. Chưa đạt vì nắp máy và chân bình rời ra, thấy rõ ở ảnh giao.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh.; Mở .blend bằng kiem_ky_thuat.py: 19.594 tam giác (giới hạn 20.000), 0,460×1,044×0,800 m, đáy z = 0,0 mm, hệ mét, tên và ma trận object V1 còn đủ, không vật liệu trống, không thiếu ảnh ngoài.; can-canh: nắp xi lanh bên phải lơ lửng, nhìn xuyên thấy nền giữa nắp và thân. Đo khe nhỏ nhất 9,1 mm; nắp bên trái chỉ 0,5 mm.; preview và goc-2: hai chân trước đứng rời dưới bụng bình. Đo khe 7,8 mm mỗi chân.; kiem_bo_phan_roi trong status.json ghi không còn chỗ hở là chưa đúng: công cụ bỏ qua mảnh đứng trên đất nên sót hai chân, và coi nắp là đã nối vì nắp chạm ống đồng. Chạy lại công cụ thấy 3 cụm rời.; Lá tản nhiệt xếp lệch dốc hơn trục xi lanh (31° so với 16°), nên càng lên cao càng thò về một bên.; 19.594 tam giác, sát giới hạn 20.000.; Thu preview còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình.

Lỗi còn lại: Nắp xi lanh phải bay khỏi thân 9 mm. Hạ nắp và bu lông sát đỉnh xi lanh.; Hai chân trước không chạm bình. Kéo chân lên khoảng 10 mm cho ăn vào vỏ bình hoặc thêm má hàn.; Lá tản nhiệt lệch hẳn một bên, lộ thân xi lanh trơn ở bên kia. Xếp lá theo đúng trục nghiêng của xi lanh.; Hai máng đỡ bệ máy cách bình 11 mm, bệ chỉ tựa vào đường hàn giữa.; Ống đồng cắm xuống bệ thép, không vào bình.; Tay đẩy cắt cụt ở mặt bình, không có tai bắt.; Đồng hồ đường kính 177 mm, quá to; giữ theo V1.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).
