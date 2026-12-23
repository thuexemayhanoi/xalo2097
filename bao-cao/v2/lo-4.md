# QA V2 lô 4

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 21 · Lỗi: 10 · Chờ QA: 0 · Còn lại: 667 · Tổng: 698

![Ảnh tổng hợp](lo-4.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| DAOCU-001 | Bộ cờ lê | 18 | 17 | 17 | 13 | 12 | 9 | **86** | Đạt |
| DAOCU-002 | Mỏ lết lớn | 17 | 15 | 16 | 13 | 11 | 9 | **81** | Lỗi |
| DAOCU-003 | Kích thủy lực | 18 | 18 | 17 | 14 | 13 | 9 | **89** | Đạt |
| DAOCU-004 | Máy hàn hồ quang | 18 | 17 | 17 | 14 | 12 | 9 | **87** | Đạt |
| DAOCU-005 | Mặt nạ hàn | 18 | 14 | 17 | 14 | 11 | 9 | **83** | Lỗi |
| DAOCU-006 | Máy cắt plasma | 18 | 15 | 15 | 12 | 10 | 9 | **79** | Lỗi |
| DAOCU-007 | Máy mài góc | 19 | 15 | 17 | 14 | 11 | 9 | **85** | Đạt |
| DAOCU-008 | Búa tạ | 18 | 14 | 14 | 12 | 12 | 9 | **79** | Lỗi |
| DAOCU-009 | Bộ tua vít | 18 | 15 | 14 | 13 | 12 | 9 | **81** | Lỗi |
| DAOCU-010 | Bàn nguội | 18 | 14 | 15 | 13 | 11 | 9 | **80** | Lỗi |

## DAOCU-001 · Bộ cờ lê: 86/100, Đạt

Đọc ra bộ cờ lê vòng miệng ngay, dáng đúng, có xước và gỉ. Dùng được ở trung cảnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Thêm 2 ảnh thử 480×270, 12 mẫu, dựng xong trước khi có lệnh ngừng dựng.; Mở .blend bằng kiem_ky_thuat.py: 9.960 tam giác (giới hạn 20.000), 0,364×0,340×0,014 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Từ trên xuống thấy lòng hàm gãy góc theo đai ốc, vòng kín có răng khía, vết xước chéo, vài mảng gỉ ở mép hàm.; Đo giao nhau: hàm cờ lê số 4 và số 5 có 52 cặp tam giác cắt nhau; V1 cũng chồng khung bao ở chỗ này.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Hai cờ lê lớn nhất đâm hàm vào nhau, nhìn từ trên thấy mép chồng. Cần dịch cách nhau ít nhất 5 mm.; Số cỡ trên thân gần như không đọc được vì chữ đen nằm trên thép tối phản sáng.; Mạ bóng nhiều, dấu dính dầu còn ít so với yêu cầu.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-002 · Mỏ lết lớn: 81/100, Lỗi

Nhận ra mỏ lết, cán làm tốt. Phần đầu là chỗ người xem nhìn nhiều nhất lại còn lỗi hình và đang lơ lửng 3 mm.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Thêm 2 ảnh thử 480×270, 12 mẫu, dựng xong trước khi có lệnh ngừng dựng.; Mở .blend bằng kiem_ky_thuat.py: 5.493 tam giác (giới hạn 20.000), 0,115×0,312×0,044 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đáy thấp nhất ở z = 3,0 mm, V1 ở z = 0. Phông xem thử cũng đặt ở 3 mm nên ảnh giao không lộ.; Đo khe: răng ngoài cùng của hàm tĩnh cách thân hàm 0,92 mm, không chạm. 59 cạnh hở ở cán.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Cả món lơ lửng 3 mm so với gốc tọa độ. Phải hạ cho đáy chạm z = 0.; Răng đầu hàm tĩnh treo rời khỏi hàm; can-canh cũng thấy một vệt đen như tách mép ở đầu hàm trượt, dù đo thì răng này có chạm. Phải nối răng liền hàm.; Núm khía là lưới lỗ vuông như bàn nạo, không phải ren xoắn, lại nằm nổi trên lưng đầu mỏ lết. Phải làm rãnh ren và đặt lọt vào hốc.; Mặt trên hàm trượt bóng đen, gãy bóng; đầu hàm loang mờ như khói, thiếu mép mòn rõ. Phải sửa pháp tuyến và thêm mòn cạnh.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-003 · Kích thủy lực: 89/100, Đạt

Món tốt nhất lô: đúng cấu tạo kích, sơn cam tróc có lý do, tay bơm và mâm đỡ rõ.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Thêm 2 ảnh thử 480×270, 12 mẫu, dựng xong trước khi có lệnh ngừng dựng.; Mở .blend bằng kiem_ky_thuat.py: 11.864 tam giác (giới hạn 20.000), 0,298×0,441×0,290 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Các phần rời đều chạm nhau, không có mảnh lơ lửng. Đáy z = 0.; Tem ghi "5 TẤN, KHÔNG CHUI GẦM", đúng dấu, không nhãn hiệu.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Tem và chữ sạch tinh trong khi thân đã tróc sơn.; Chữ trên tem dày nổi có bóng đổ, dòng nhỏ bị dính nét.; Đế thép loang mờ, ít dấu dầu chảy từ trục.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-004 · Máy hàn hồ quang: 87/100, Đạt

Đọc ra máy hàn ngay, tróc sơn và gỉ đúng chỗ, kìm hàn rõ. Lỗi bố trí nhỏ, không phá trung cảnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Thêm 2 ảnh thử 480×270, 12 mẫu, dựng xong trước khi có lệnh ngừng dựng.; Mở .blend bằng kiem_ky_thuat.py: 17.263 tam giác (giới hạn 20.000), 0,763×0,753×0,400 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo khe: 6 vòng chống gập ở kìm hàn không chạm tay cầm trong khoảng 0,8 mm; ở cỡ ảnh giao không nhận ra.; DAOCU-004_quai và DAOCU-004_day còn tên nhưng 0 tam giác, hình thật nằm ở _quai_luoi_v2 và _day_luoi_v2.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Giắc cắm giữa đè lên khe gió thứ tư; giắc phải đè cả viền và ốc góc.; Khe gió là thanh cao su nổi, không phải khe lõm.; Dấu của chữ "HÀN HỒ QUANG" lấn lên viền cam phía trên bảng.; Núm vặn dùng vân cao su quá thô.; Hai object V1 bị làm rỗng: cảnh cũ gọi theo tên này sẽ mất quai và dây.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-005 · Mặt nạ hàn: 83/100, Lỗi

Mặt trước đẹp và nhận ra ngay. Chưa đạt vì quai không gắn vào mặt nạ.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Thêm 2 ảnh thử 480×270, 12 mẫu, dựng xong trước khi có lệnh ngừng dựng.; Mở .blend bằng kiem_ky_thuat.py: 11.340 tam giác (giới hạn 20.000), 0,260×0,266×0,282 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo khe: hai núm chỉnh và quai đội đầu cách vỏ mặt nạ gần nhất 30 mm, không có chốt nối. Ảnh thử nhìn ngang thấy rõ khoảng hở.; Ở V1 quai đi tới y = -7 mm, nằm trong thân mặt nạ, nên đây là lỗi mới của V2.; Phần khung kính, kính và vỏ thì nối liền.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Quai đội đầu treo rời sau mặt nạ 30 mm. Nhìn ngang hoặc khi nhân vật đội là thấy ngay. Phải kéo núm về sát mép vỏ và thêm chốt xuyên.; Kính gần như đen phẳng, không có phản chiếu, vết bắn hàn.; Vỏ ít dấu cháy, dấu tay cầm và dầu.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-006 · Máy cắt plasma: 79/100, Lỗi

Gỉ và sơn tróc đẹp, khác máy hàn. Chưa đạt vì hai lỗi chồng hình thấy ngay ở góc chính.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Thêm 2 ảnh thử 480×270, 12 mẫu, dựng xong trước khi có lệnh ngừng dựng.; Mở .blend bằng kiem_ky_thuat.py: 16.851 tam giác (giới hạn 20.000), 0,805×0,813×0,400 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Ảnh mẫu và ảnh thử hông phải: 7 thanh tản nhiệt V1 nằm đè lên hai hàng khe gió mới.; Đo giao nhau giữa từng thanh và vỏ: 23, 49, 206, 205, 205, 62, 23 cặp tam giác; năm thanh giữa tăng vọt vì cắt vào khe gió.; Vạch sáng ở z 285–290 mm, chữ ở z 291–309 mm: chỉ cách khoảng 1 mm, can-canh và preview thấy chân chữ dính vào vạch.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Hông phải lộn xộn: thanh tản nhiệt cắm xuyên khe gió, thấy ngay ở ảnh mẫu. Phải bỏ khe gió hông này hoặc dời hẳn sang chỗ khác.; Vạch sáng xanh nằm sát chân chữ "CẮT PLASMA", nhìn thẳng thì dính, nhìn chéo thì bị che. Phải tách ít nhất 10 mm.; Khung đen trơn quanh mặt trước trông như khe hở trống.; Giắc cắm đè lên khe gió cuối.; Quai và dây V1 còn tên nhưng 0 tam giác.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-007 · Máy mài góc: 85/100, Đạt

Nhận ra máy mài góc ngay, nhôm xước và tay cầm phụ tốt. Đạt sát ngưỡng.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Không dựng ảnh thử: chấm góc nhìn theo 3 ảnh đã giao, mặt dưới và góc sát đất chưa nhìn thấy.; Mở .blend bằng kiem_ky_thuat.py: 13.072 tam giác (giới hạn 20.000), 0,243×0,429×0,087 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo khe: chữ "MÀI 125" chỉ chạm vỏ ở một đầu, đầu kia nổi tới 4,9 mm vì chữ phẳng còn thân cong.; Đầu truyền động cách thân máy 1,0 mm, goc-2 thấy một vành đen.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Chữ "MÀI 125" nổi khỏi thân, ở ảnh mẫu nhìn méo và khó đọc. Nên ép chữ theo mặt cong.; Trục đĩa lệch hẳn ra trước đầu bánh răng, phải nối bằng một khối tròn nhỏ; máy thật có đầu bánh răng nằm ngay trên đĩa.; Lỗ gió là khối cao su nổi, không phải lỗ.; Đá mài còn sạch và trơn, thiếu mòn mép.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-008 · Búa tạ: 79/100, Lỗi

Đầu búa có khối và tróc sơn ổn. Chưa đạt vì cán gỗ sai chất liệu rõ ràng và mặt đập lộ cạnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Không dựng ảnh thử: chấm góc nhìn theo 3 ảnh đã giao, mặt dưới và góc sát đất chưa nhìn thấy.; Mở .blend bằng kiem_ky_thuat.py: 7.697 tam giác (giới hạn 20.000), 0,191×0,412×0,082 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Preview và goc-2: cán có khe đen chạy dọc và một khe cắt ngang giữa cán, kèm chấm đinh. Đó là vân sàn ván dùng cho cán búa.; Khung bao: cán ở z 14–63 mm suốt chiều dài, không chạm đất, dù búa nằm trên sàn.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Cán trông như ghép từ nhiều mảnh ván có đinh, thấy ngay ở ảnh mẫu. Phải dùng thớ gỗ liền dọc cán, bỏ khe và đinh.; Mặt đập lộ cạnh đa giác, viền gãy khúc. Tăng số cạnh lên 48 trở lên và bo mép.; Cán treo ngang trên không; búa thật nằm sàn thì đuôi cán phải chạm đất.; Dài 41 cm là cỡ búa tay, ngắn so với búa tạ. Nếu giữ cỡ V1 thì ghi rõ lý do.; Đuôi cán nhọn như chóp, cán thiếu dấu mồ hôi và dầu.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-009 · Bộ tua vít: 81/100, Lỗi

Nhận ra ngay bộ tua vít dẹt và bake, thân thép tốt. Chưa đạt vì vòng cổ hở và tay cầm còn như mới.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Không dựng ảnh thử: chấm góc nhìn theo 3 ảnh đã giao, mặt dưới và góc sát đất chưa nhìn thấy.; Mở .blend bằng kiem_ky_thuat.py: 14.224 tam giác (giới hạn 20.000), 0,205×0,257×0,041 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo khe: vòng cổ cách tay cầm 1,42 mm và không chạm chỗ nào. Đo trên cây thứ nhất; phép dò mảnh rời thấy vòng lơ lửng ở ba cây đầu.; can-canh: hai tay cầm cam gần như mới, chỉ vài vết xước mờ.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vòng cổ lơ lửng quanh tay cầm, thấy khe đen ở cả ảnh mẫu và cận cảnh. Phải thu nhỏ vòng cho ôm sát.; Thiếu dấu dùng lâu năm mà yêu cầu nêu: dính dầu, mòn cạnh, sứt. Phải thêm dầu ở rãnh, mòn sáng ở gờ và đuôi.; Vân cao su quá thô, tay cầm đen nhìn như đá.; Tay cầm mập và ngắn, cây nhỏ nhất dài 51 mm mà dày 41 mm. Nên thu đường kính còn khoảng 30 mm.; status.json để loi_con_lai trống dù còn lỗi.

## DAOCU-010 · Bàn nguội: 80/100, Lỗi

Dáng bàn, chân bắt bu lông và khung giằng tốt. Chưa đạt vì ngăn kéo đâm xuyên chân.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh. Không dựng ảnh thử: chấm góc nhìn theo 3 ảnh đã giao, mặt dưới và góc sát đất chưa nhìn thấy.; Mở .blend bằng kiem_ky_thuat.py: 13.580 tam giác (giới hạn 20.000), 1,701×0,761×0,980 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo giao nhau: ba ngăn kéo cắt chân trước bên phải 71, 80, 75 cặp tam giác; vỏ ngăn cắt cả hai chân phải.; Preview và can-canh: ngăn giữa đang mở, mặt ngăn xuyên qua và thò ra trước chân bàn.; V1 cũng chồng ngăn với chân nhưng mặt ngăn thụt trong nên không lộ.; Ảnh mẫu thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Ngăn kéo xuyên chân bàn, thấy ngay ở ảnh mẫu và cận cảnh. Phải thu mép phải của ngăn và vỏ về x khoảng 0,69 m, hoặc dời cụm ngăn vào trong.; Mặt bàn có khe theo cả hai chiều nên giống lát gạch. Phải bỏ khe dọc, giữ ván chạy một chiều.; Hoa kẽm ở kệ dưới to cỡ bàn tay, làm bàn trông nhỏ. Thu hoa văn còn 1–2 cm.; Mặt bàn chưa có vết dầu loang và vết búa, dù là bàn nguội cũ.; status.json để loi_con_lai trống dù còn lỗi.
