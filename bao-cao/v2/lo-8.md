# QA V2 lô 8

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 52 · Lỗi: 11 · Chờ QA: 0 · Còn lại: 635 · Tổng: 698

![Ảnh tổng hợp](lo-8.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| DAOCU-011 | Ê-tô | 19 | 17 | 14 | 13 | 13 | 10 | **86** | Đạt |
| DAOCU-014 | Máy nén khí | 19 | 17 | 17 | 13 | 12 | 10 | **88** | Đạt |
| DAOCU-015 | Súng siết ốc | 19 | 17 | 15 | 13 | 12 | 10 | **86** | Đạt |
| DAOCU-019 | Pa lăng | 18 | 16 | 14 | 13 | 12 | 10 | **83** | Lỗi |
| DAOCU-022 | Găng tay da | 19 | 17 | 16 | 13 | 12 | 10 | **87** | Đạt |
| DAOCU-023 | Thước cuộn | 19 | 18 | 16 | 14 | 13 | 10 | **90** | Đạt |
| DAOCU-025 | Đồng hồ đếm ngược treo tường | 19 | 17 | 15 | 12 | 13 | 10 | **86** | Đạt |
| DAOCU-026 | Tấm thép giáp | 18 | 17 | 15 | 13 | 11 | 9 | **83** | Lỗi |
| DAOCU-028 | Lốp mòn nứt | 18 | 16 | 14 | 12 | 11 | 9 | **80** | Lỗi |
| DAOCU-029 | Xích quấn bánh | 19 | 16 | 17 | 14 | 11 | 9 | **86** | Đạt |

## DAOCU-011 · Ê-tô: 86/100, Đạt

Hai lỗi nặng lần trước đã hết, dáng ê-tô rõ và chắc. Lỗi còn lại nhỏ, dùng được ở trung cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 12.488 tam giác (giới hạn 20.000), 0,274×0,435×0,229 m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ dải đen trên đỉnh hàm: đã hết. Mặt kẹp nay cao hơn thân hàm 1 mm, bắn tia từ trên xuống 853 điểm có cả hai lớp, 0 điểm trùng mặt.; Lỗi cũ hàm trước thiếu mặt kẹp: đã hết. Bắn 559 tia vào mỗi hàm, cả hai hàm đều 559/559 tia gặp tấm kẹp.; Lỗi cũ chữ Ê-TÔ vỡ nét và khía cháy trắng: còn.; Dò mảng rời, không coi mặt đất là chỗ nối: 1 cụm liền.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Chữ "Ê-TÔ" ở hông vẫn vỡ nét, không đọc được, trông như vết bẩn (goc-2). Làm lại bằng chữ sơn hoặc bỏ.; Khía trên tấm kẹp vẫn hắt trắng cháy thành hàng gạch trắng, nhìn hơi giống tấm đục lỗ. Tăng độ nhám.; Ít dấu dầu ở vít và mặt kẹp.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-014 · Máy nén khí: 88/100, Đạt

Các bộ phận rời đã liền, nhìn ra ngay máy nén khí cũ. Đạt cho trung cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 17.025 tam giác (giới hạn 20.000), 0,460×1,044×0,812 m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ nắp xi lanh bay 9 mm và chân trước hở 7,8 mm: đã hết. Dò mảng rời, không coi mặt đất là chỗ nối, nắp, chân, bệ máy và bình đều cùng một cụm (khe từ 1 mm trở xuống).; Lỗi cũ lá tản nhiệt lệch: đã hết, lá xếp theo trục nghiêng của xi lanh ở can-canh.; Lỗi cũ ống đồng cắm vào bệ và tay đẩy cụt: đã hết, ống vào đầu nối trên bình, tay đẩy có tấm đế.; Tam giác giảm từ 19.594 xuống 17.025.; Puli còn cách phần gần nhất 11 mm, không có trục, nằm khuất trong lồng chắn.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Puli chưa có trục nối vào máy, hở 11 mm; chỉ lộ khi quay rất gần.; Đồng hồ đường kính 177 mm vẫn quá to so với máy; giữ theo V1.; Dầu bám quanh đầu nén còn ít.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-015 · Súng siết ốc: 86/100, Đạt

Cò và tay cầm đã đúng, súng siết ốc đọc ra ngay. Đầu nhôm chưa đẹp nhưng dùng được ở trung cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 10.166 tam giác (giới hạn 20.000), 0,123×0,389×0,279 m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ không thấy cò: đã hết. Bắn tia từ phía trước ở z 0,18 m: gặp cò ở y 0,068, tay cầm ở y 0,080, cò ló ra 12 mm và thấy rõ ở cả ba ảnh.; Lỗi cũ gờ tay cầm như răng lược: đã hết, gờ ôm mặt cong, chỉ nhô mỏng.; Lỗi cũ gờ trên đầu nhôm: còn. Đo gờ nhô khoảng 3 mm và uốn theo bậc của thân côn (bán kính thân lệch đều, không móp).; Dựng 1 ảnh thử 480×270, 8 mẫu, góc trước trái: dáng súng đúng, gờ trông như sợi dây mỏng, không gây hiểu sai món.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Bốn gờ trên đầu nhôm vẫn uốn lượn như mép tôn, thấy khi nhìn kỹ ảnh mẫu. Nên làm gờ thẳng, dày hơn hoặc bỏ.; Tấm đệm cao su trên lưng phẳng, hai mép chìa khỏi thân tròn.; Vỏ cam còn khá sạch, ít sứt sơn và dầu.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-019 · Pa lăng: 83/100, Lỗi

Móc và ảnh giao đã đúng. Chưa đạt vì sáu mảnh mũi tên từng bị yêu cầu bỏ vẫn nằm ngay mặt chính, thêm ba vệt dầu cứng như khe đục.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 16.036 tam giác (giới hạn 20.000), 0,250×0,139×0,688 m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ móc trên lộn ngược: đã hết, thân móc cắm vào khối trên vỏ, bụng móc ở trên.; Lỗi cũ ảnh mất móc dưới: đã hết, preview và goc-2 thấy đủ móc.; Lỗi cũ 6 mảnh nhọn cạnh bu lông: CÒN. Object DAOCU-019_son_bong (6 cái, vật liệu thép) rộng 14 mm, nhô khỏi nắp tới 1,8 đến 2,8 mm, đo bằng tia.; Lỗi cũ gân đâm qua chữ và phủ bì ghi sai: đã hết. Chữ 1 TẤN đọc rõ, status.json ghi 0,688 m, khớp số đo.; Dò mảng rời: 1 cụm liền.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Sáu mảnh thép hình đầu mũi tên vẫn còn cạnh sáu bu lông, một mảnh nằm sát số 1 của chữ 1 TẤN; rất rõ ở can-canh. Phải ẩn hoặc xóa lưới DAOCU-019_son_bong và .001 đến .005.; Ba vệt dầu là ba thanh đen, đầu trên cắt ngang sắc cạnh; hai thanh hai bên bắt đầu giữa mảng sơn, không có nguồn chảy, nhìn như khe đục. Thấy từ ảnh mẫu. Cho vệt bắt đầu từ bu lông hoặc trục và mờ dần hai đầu.; Vài khe tối nhọn trên hông vỏ trông như vết rách.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-022 · Găng tay da: 87/100, Đạt

Sửa được các lỗi lưới lộ liễu, đọc ra găng da thợ ngay. Đạt cho trung cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 19.808, sát giới hạn tam giác (giới hạn 20.000), 0,358×0,224×0,036 m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ miếng vá đâm xuyên thân găng và mu tay chữ nhật phẳng: đã hết, da là một khối liền, đường may lượn theo mu.; Lỗi cũ vân da quá to, mép cổ lởm chởm: đã giảm rõ, cổ vải bo gọn.; Lỗi cũ chỉ đứt đoạn, ngón dính: đỡ nhiều; ngón giữa tách tới khoảng nửa ngón.; Dò mảng rời: 2 cụm, đúng hai chiếc găng.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vài mũi chỉ lệch: có mũi chìa khỏi mép ngón trỏ, một mũi dài gấp ba và một chỗ đứt trên mu (can-canh).; Khe giữa các ngón còn nông, đầu ngón hơi tròn trơn.; Vết dầu nhạt, chưa rõ là găng thợ máy lâu năm.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-023 · Thước cuộn: 90/100, Đạt

Hết các lỗi mặt chính, thước cuộn rất dễ nhận và gọn. Đạt.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 9.671 tam giác (giới hạn 20.000), 0,058×0,279×0,092 m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ kẹp thắt lưng méo và che chữ: đã hết. Kẹp nay là một lá thép liền ở mặt sau, có vít; mặt trước hiện đủ chữ 9M.; Lỗi cũ vệt đen hình lưỡi dao và viền cao su lượn sóng: đã hết ở cả ba ảnh.; Số trên băng thước đi đúng thứ tự, số 10 màu đỏ.; Dò mảng rời: 1 cụm liền.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Kẹp thắt lưng phẳng, xám đều, hơi giống dải băng keo; đầu vít bị cháy sáng (goc-2). Nên uốn cong nhẹ và thêm mép dày.; Vỏ còn khá sạch so với đồ nghề lâu năm.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-025 · Đồng hồ đếm ngược treo tường: 86/100, Đạt

Đọc ngay 07:00 đếm ngược, vỏ thép xước tốt, hai lỗi chặn lần trước đã hết. Đạt sát ngưỡng, nên chỉnh màu số.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 13.554 tam giác (giới hạn 20.000), 0,678×0,112×0,528 (số của công cụ là 0,131 vì còn đỉnh rời V1 không có mặt) m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ vết vỡ giống cỏ trắng: đã thay bằng chùm nứt mảnh tỏa từ một điểm ở góc trên phải; đọc ra kính nứt, không che số.; Lỗi cũ chữ Ở bị đặc: đã hết, đọc rõ XƯỞNG SỐ 9.; Lỗi cũ hai số 0 sát nhau: đo lại các ô số cách đều 0,130 m, khe trông lệch vì số 7 không có nét trái; không tính là lỗi.; Lỗi cũ chữ số cháy thành hồng nhạt: còn. Vật liệu so_sang màu cam nhưng cường độ phát sáng 3,0 nên ảnh ra hồng cá hồi.; Dò mảng rời: 1 cụm liền.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Chữ số vẫn ra màu hồng nhạt, phẳng, không giống đèn cam. Giảm cường độ phát sáng xuống khoảng 1 đến 1,5.; Vết nứt hơi cong, nhìn gần giống sợi tóc trắng. Nên làm đoạn thẳng gãy khúc.; Màn còn mảng mờ nhẹ.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-026 · Tấm thép giáp: 83/100, Lỗi

Vệt cháy và đường hàn đã tốt. Chưa đạt vì đĩa tròn mép sắc do hai tấm thép xuyên nhau lộ ngay cạnh chữ ở ảnh mẫu; sửa một chỗ này là gần chắc đạt.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 19.308, sát giới hạn tam giác (giới hạn 20.000), 0,834×0,079×0,736 m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ vệt cháy răng cưa: đã hết, nay là bóng tối loang mềm.; Lỗi cũ đường hàn dưới rời khúc: đã hết, nối liền một dải.; Lỗi cũ viền hàn góc trên trái trắng như răng: CÒN, thấy ở preview và can-canh.; Lỗi cũ mảng tròn cạnh chữ: CÒN và đã rõ nguyên nhân. Quét 80×33 tia từ phía trước: tấm nền DAOCU-026_tam_giap chọc ra trước lớp mặt DAOCU-026_mat_giap ở 3 vùng tròn, đường kính khoảng 0,12, 0,16 và 0,20 m.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Đĩa tròn nhạt mép sắc nằm ngay sau chữ G của "GIÁP 09", thấy ngay ở ảnh mẫu. Do vết lõm của lớp mặt chìm sau tấm nền. Lõm cả tấm nền theo, hoặc giảm độ sâu lõm, hoặc cắt bỏ mặt trước của tấm nền.; Vùng tròn thứ hai bên phải cắt cụt mảng gỉ thành cung tròn, cùng nguyên nhân.; Mối hàn ở góc vát trên trái của tấm vá trắng như hàng răng, khác hẳn các cạnh khác.; status.json chưa ghi lỗi hai tấm xuyên nhau.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-028 · Lốp mòn nứt: 80/100, Lỗi

Cỡ lốp và chữ đã đúng, cao su nứt chân chim tốt. Chưa đạt vì các vết nứt lớn, đặc điểm chính của món, trông như que dán nổi chứ không phải nứt.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 19.174, sát giới hạn tam giác (giới hạn 20.000), 0,949×0,311×0,948 (số của công cụ là 0,976×0,369×1,015 vì 23 object V1 còn đỉnh rời không có mặt) m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ sai cỡ: đã hết. Thân lốp rộng 0,298 m, đường kính 0,948 m, khớp lốp MAY-001 (0,296 và 0,942 m).; Lỗi cũ chữ hông ngược: đã hết. Chiếu phẳng lưới chữ, cả hai mặt đọc xuôi SAO SỐ 9, TẢI NẶNG 1100-20.; Lỗi cũ vết nứt không thấy: nay đã thấy từ ảnh mẫu, nhưng là dải phẳng đặt nổi. Đo khoảng cách tới mặt lốp: giữa 3,8 mm, 10% xa nhất từ 7,6 đến 12,6 mm; các vết nứt lớn xa tới 16 mm.; Lỗi cũ lớp bố xanh rêu: đã đổi sang be kèm sợi thép.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vết nứt trông như lá khô hoặc que dán lên hông lốp, không phải khe hở: dải phẳng nổi khỏi mặt cong tới 12 đến 16 mm, nhiều dải bắt chéo đè nhau. Phải ép sát mặt lốp rồi cho lòng khe thấp hơn mặt cao su.; Mép nứt màu cam gỉ như sắt, cao su không gỉ. Chỉ nên để gỉ ở chỗ lộ sợi thép, còn lại mép xám nhạt.; Mảng rách vai là miếng be phẳng, viền lượn đều, sợi thép kẻ đều như răng lược; giống bìa các-tông dán lên.; Đinh găm trên gai thành đốm trắng cháy.; Chữ O trên hông thành hình thoi vì quá ít đoạn; 4 sợi thép ở vai và 2 mẩu chữ hở hơn 1 mm.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).

## DAOCU-029 · Xích quấn bánh: 86/100, Đạt

Đã thành xích quấn bánh thật, gỉ và thép tốt, ôm đúng lốp Trâu Sắt. Đạt cho trung cảnh; nên nối dây căng trước khi quay gần.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh; phóng to các vùng có lỗi cũ.; Mở .blend bằng kiem_ky_thuat.py: 17.910 tam giác (giới hạn 20.000), 0,981×0,373×0,976 (số của công cụ là 1,082×0,433×1,091 vì object V1 còn đỉnh rời không có mặt) m; hệ mét, tỉ lệ 1, đáy sát z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh hay thư viện ngoài bị thiếu.; Lỗi cũ không phải xích: đã hết. Hai vòng bên và 16 dây ngang đều là mắt xích móc vào nhau, thấy rõ ở can-canh.; Lỗi cũ lơ lửng và sai cỡ: đã hết. Xích cách mặt lốp giữa khoảng 15 mm gồm cả bề dày mắt, ôm theo gai, cỡ theo lốp MAY-001.; Lỗi cũ hồ sơ: đã hết, status.json ghi rõ bánh chỉ để xem thử.; Dò mảng rời: các đoạn xích cách nhau 1,2 đến 1,6 mm, đúng kiểu mắt móc lỏng.; Dây cao su căng xích (trong vong_xich_luoi_v2) cách mắt xích và móc gần nhất 20 mm, cách mặt lốp 15 đến 37 mm: treo lơ lửng, không móc vào đâu.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Dây cao su đen lượn sóng ở mặt trước không chạm móc: dây ở bán kính 0,28 đến 0,36 m, móc ở 0,39 đến 0,42 m. Kéo sáu đỉnh dây ra tới móc hoặc bỏ dây. Màu tối nên ở trung cảnh khó thấy, nhưng quay gần hoặc tháo bánh là lộ.; Dây căng chỉ có ở một mặt.; Object V1 còn đỉnh rời làm phủ bì đo ra to hơn thật khoảng 10 cm.; Vật liệu thủ tục chưa nướng ra ảnh, xuất GLB sẽ mất gỉ và xước (người dựng đã ghi).
