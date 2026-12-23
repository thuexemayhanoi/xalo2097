# QA V2 lô 6

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 35 · Lỗi: 10 · Chờ QA: 0 · Còn lại: 653 · Tổng: 698

![Ảnh tổng hợp](lo-6.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| DAOCU-015 | Súng siết ốc | 17 | 14 | 16 | 13 | 10 | 10 | **80** | Lỗi |
| DAOCU-016 | Đèn soi xưởng | 19 | 17 | 16 | 13 | 13 | 10 | **88** | Đạt |
| DAOCU-017 | Cuộn dây điện | 20 | 17 | 17 | 14 | 13 | 10 | **91** | Đạt |
| DAOCU-018 | Xích kéo | 20 | 15 | 18 | 14 | 9 | 10 | **86** | Đạt |
| DAOCU-019 | Pa lăng | 17 | 13 | 15 | 13 | 10 | 8 | **76** | Lỗi |
| DAOCU-020 | Thùng dầu nhớt | 20 | 18 | 18 | 14 | 12 | 10 | **92** | Đạt |
| DAOCU-021 | Phễu rót dầu | 19 | 17 | 16 | 13 | 13 | 10 | **88** | Đạt |
| DAOCU-022 | Găng tay da | 18 | 15 | 14 | 12 | 11 | 10 | **80** | Lỗi |
| DAOCU-023 | Thước cuộn | 19 | 15 | 15 | 13 | 10 | 10 | **82** | Lỗi |
| DAOCU-024 | Bàn vẽ bản thiết kế | 19 | 17 | 17 | 14 | 12 | 10 | **89** | Đạt |

## DAOCU-015 · Súng siết ốc: 80/100, Lỗi

Dáng súng siết ốc rõ, đầu kim loại và khẩu tốt. Nhưng thiếu cò nhìn thấy được và gờ tay cầm bị lơ lửng, người xem nhận ra ngay.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 9.606 tam giác (giới hạn 20.000), phủ bì 0,123×0,389×0,279 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo lát cắt: cò bấm (co_bam) nằm ở y 0,108 đến 0,129, trong khi tay cầm cùng độ cao chiếm y 0,077 đến 0,145. Cò chìm hẳn trong tay cầm, không ảnh nào thấy cò.; Phóng to preview và goc-2: 7 thanh gờ mỗi bên tay cầm chìa ra ngoài như răng lược, lệch khỏi mặt cong.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Không thấy cò bấm: cò nằm chìm trong tay cầm. Cần đưa ra mặt trước, y khoảng 0,065 đến 0,085, ló ra ít nhất 10 mm.; Hai hàng gờ chống trượt chìa ra khỏi tay cầm như răng lược, thấy ngay ở ảnh mẫu. Cần ôm sát mặt cong hoặc bỏ.; Bốn gờ trên đầu nhôm nửa chìm nửa nổi, nhìn như tôn bị rách.; Vỏ cam gần như sạch, chưa có sứt sơn và dầu theo yêu cầu.

## DAOCU-016 · Đèn soi xưởng: 88/100, Đạt

Nhận ra ngay đèn công trường có chân gập, lưới chắn và cánh tản nhiệt. Dùng được ở trung cảnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 6.798 tam giác (giới hạn 20.000), phủ bì 0,585×0,412×1,285 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Kiểm giao nhau: chân, cột, ngàm và dây chỉ chạm ở mối nối, không đâm sai chỗ.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Cột cam sạch và phẳng màu, gần như không có sứt sơn hay vết dầu theo yêu cầu.; Dây điện kết thúc bằng đầu cụt trên sàn, không có phích cắm.; Ngàm chữ U gãy khúc và có chấm đen nhỏ ở góc vỏ đèn, chỉ thấy ở cận cảnh.; Mặt đèn sáng nhưng ảnh mẫu chưa cho thấy đèn hắt sáng ra xung quanh; vào cảnh cần thêm nguồn sáng thật.

## DAOCU-017 · Cuộn dây điện: 91/100, Đạt

Cuộn dây có khung, tay quay, mâm dập gân, đọc ra ngay. Sơn mòn mép có lý do. Dùng tốt ở trung cảnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 18.472 tam giác (giới hạn 20.000), phủ bì 0,633×0,450×0,515 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Kiểm giao nhau: tay quay chỉ chạm ổ trục, không đâm vào chân khung; mâm gắn khít vào lõi, không thấy lỗi trên ảnh.; Phủ bì lớn hơn V1 vì thêm khung ống và tay quay, có ghi trong status.json.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Tám lỗ trên mâm là đĩa đen phẳng, không phải lỗ thủng thật; cận cảnh sẽ lộ.; Phích cắm đọc ra như quả bầu cam, khó hiểu là phích.; Vòng dây ngoài gãy khúc nhẹ ở viền, thấy ở cận cảnh.; Tay quay nằm trùng hướng với chân khung trong ảnh mẫu nên khó tách.

## DAOCU-018 · Xích kéo: 86/100, Đạt

Thép rèn, mối hàn và gỉ đẹp, đọc ra xích kéo có móc ngay. Đạt sát ngưỡng, chỉ dùng trung cảnh vì mắt xích đâm nhau.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 16.252 tam giác (giới hạn 20.000), phủ bì 0,453×1,786×0,109 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo giao nhau bằng BVH: cả 18 cặp mắt xích hoặc móc kề nhau đều đâm vào nhau, 58 đến 140 cặp tam giác mỗi chỗ.; Phóng to can-canh: thanh dưới của mắt đứng xuyên qua đầu mắt nằm, thấy được khi nhìn kỹ; ở preview 800 px không lộ.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Mọi mắt xích kề nhau đâm xuyên nhau ở phần chạm sàn. Cần nâng hoặc nghiêng mắt đứng để thanh thép tựa lên nhau.; Mắt đứng dựng thẳng trên cạnh, không đổ nghiêng như xích thả thật.; Khoen móc nhỏ và mảnh so với mắt xích.; Không dùng cận cảnh khi chưa sửa chỗ đâm nhau.

## DAOCU-019 · Pa lăng: 76/100, Lỗi

Vỏ đúc và xích có chất, nhưng móc trên lộn ngược, ảnh giao mất móc dưới và có mảnh nhọn lạ quanh bu lông. Phải sửa.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 15.972 tam giác (giới hạn 20.000), phủ bì 0,250×0,139×0,687 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Phông nền ảnh mẫu nằm ở z = 0,073 m, còn móc dưới ở z 0,002 đến 0,086 m: móc bị sàn che trong preview và goc-2.; Dựng 1 ảnh thử 480×270, 8 mẫu, hạ phông về z = 0: móc dưới có thật trong file và nối đúng vào xích.; Đo và xem: móc trên có bụng móc chạm vỏ ở z 0,605, thân móc chĩa lên trời tới z 0,689, tức là lộn ngược.; Phóng to can-canh: 6 mảnh son_bong hình đầu mũi tên cạnh bu lông, một mảnh đâm qua số 1 của chữ 1 TẤN.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Móc treo trên lộn ngược: bụng móc nằm trên vỏ, thân chĩa lên trời nên không treo vào đâu được. Cần xoay 180 độ, thân móc cắm vào vỏ.; Preview và goc-2 mất móc dưới vì sàn che, xích trông như bị cụt. Cần hạ phông và dựng lại hai ảnh.; Sáu mảnh thép nhọn như mũi tên lơ lửng cạnh bu lông, một mảnh cắt ngang chữ 1 TẤN. Cần bỏ.; Gân nổi trên nắp đâm qua chữ TẤN làm chữ khó đọc.; status.json ghi phủ bì cao 0,544 m, đo lại là 0,687 m.

## DAOCU-020 · Thùng dầu nhớt: 92/100, Đạt

Thùng dầu xanh đen, đai cam, nhãn Xưởng Số 9 và gỉ bong sơn có lý do. Món tốt nhất lô, dùng được ngay.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 19.496 tam giác (giới hạn 20.000), phủ bì 0,481×0,482×0,648 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Kiểm giao nhau: nhãn, chữ, đai chỉ chạm bề mặt thân; vệt dầu chui dưới hai đai.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Dòng chữ nhỏ trên nhãn nhòe ở trung cảnh, chữ nổi dày nên có bóng đổ như chữ dán.; Vệt dầu chui xuống dưới đai thay vì chảy đè lên đai.; Vết móp mờ, gần như không thấy.; Còn 504 tam giác tới giới hạn, không còn chỗ thêm chi tiết.

## DAOCU-021 · Phễu rót dầu: 88/100, Đạt

Phễu có lưới lọc, giá đỡ và khay dầu, đọc ra ngay, sơn sứt có lý do. Dùng được ở trung cảnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 10.124 tam giác (giới hạn 20.000), phủ bì 0,381×0,293×0,352 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Kiểm giao nhau: giá đỡ, lưới lọc, ống và khay chỉ chạm ở mối nối.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vệt dầu ngoài phễu đều, dày và đen như sợi dây dán, chưa có đuôi giọt và độ loang.; Mối hàn dọc trong lòng phễu nhìn như thanh gỗ dựng vào, đầu trên hở khỏi miệng.; Chưa có dầu bám ở lòng phễu, trong khi khay đọng nhiều dầu.

## DAOCU-022 · Găng tay da: 80/100, Lỗi

Đọc ra đôi găng lao động, cổ vải tốt. Nhưng các lớp da đâm nhau và mảng chữ nhật trên mu tay lộ ngay, chưa đủ cho phim.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 17.872 tam giác (giới hạn 20.000), phủ bì 0,358×0,223×0,037 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Phóng to can-canh: miếng vá đầu ngón và dải da trên ngón chìm nổi so với thân găng, mép rách lởm chởm; nhiều mũi chỉ mất hút trong da.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Miếng vá đầu ngón và dải da trên mu ngón đâm xuyên thân găng, mép lởm chởm, thấy từ ảnh mẫu.; Mu bàn tay là một mảng chữ nhật phẳng, mép cứng, bóng khác hẳn phần còn lại; rõ nhất ở chiếc bên phải.; Vân da quá to và sâu, giống bùn khô nứt hơn là da bò.; Đường chỉ đứt đoạn vì chìm vào da; hai ngón giữa dính nhau gần tới đầu ngón.; Mép da nối với cổ vải lởm chởm.

## DAOCU-023 · Thước cuộn: 82/100, Lỗi

Băng thước vàng có vạch và số đúng thứ tự, rất dễ nhận. Nhưng kẹp thắt lưng méo và vệt đen lạ nằm ngay mặt chính nên chưa đạt.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 10.485 tam giác (giới hạn 20.000), phủ bì 0,057×0,277×0,092 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Phóng to preview và can-canh: kẹp thắt lưng là một dây kim loại vặn xoắn cộng một tấm thép rời, che gần hết chữ 9M.; Viền cao su đâm qua vỏ (364 cặp tam giác), lòi ra một vệt đen hình lưỡi dao ở mặt trước và mép lượn sóng dưới nút khóa.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Kẹp thắt lưng đọc ra như mẩu dây nhôm méo dán lên hông, nằm ngay mặt chính của ảnh mẫu. Cần một lá thép cong liền, có vít giữ.; Vệt đen hình lưỡi dao ở mặt trước vỏ do viền cao su đâm xuyên. Cần hạ viền hoặc cắt gọn.; Mép viền cao su dưới nút khóa lượn sóng, không gọn.; Chữ 9M bên trái bị kẹp che.

## DAOCU-024 · Bàn vẽ bản thiết kế: 89/100, Đạt

Bàn vẽ nghiêng có thước song song, đèn kẹp và bản vẽ Trâu Sắt, kể được câu chuyện. Dùng được ở trung cảnh.

Bằng chứng: Xem ảnh V1, preview, goc-2, can-canh; mở lại ảnh gốc hoặc phóng to vùng nghi ngờ.; Mở .blend bằng kiem_ky_thuat.py: 13.461 tam giác (giới hạn 20.000), phủ bì 1,293×0,826×1,609 m, hệ mét, tỉ lệ 1, tên và ma trận object V1 còn đủ, không vật liệu trống, không ảnh ngoài hay thư viện ngoài.; Đo giao nhau: thanh giằng ngang đâm qua thùng ống giấy 136 cặp và ống giấy 58 cặp tam giác, sâu khoảng 3 cm.; Đọc được chữ TRÂU SẮT trong khung tên; hai dòng nhỏ không đọc được ở 800 px.; Bản vẽ là xe tải hư cấu, không logo, không địa danh.; Thu ảnh mẫu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script cùng seed, chưa đặt cạnh Trâu Sắt trong một khung hình, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Thùng ống giấy lồng vào thanh giằng ngang. Cần lùi thùng ra sau khoảng 4 cm.; Nét xe và vết cốc ở góc giấy cong bị đứt vì không cong theo giấy.; Nét bản vẽ mảnh, ở toàn cảnh gần như mất; chữ nhỏ không đọc được.; Cần đèn quá mảnh, mất khi thu nhỏ; đèn không sáng.; Bút chì nằm chìm một phần sau viền nhôm.
