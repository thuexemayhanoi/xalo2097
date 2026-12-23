# QA V2 lô 9

Ngày 2026-12-23. Người kiểm độc lập chấm từng mã; ngưỡng Đạt là 85/100.

Lũy kế: Đạt ≥85: 45 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 635 · Tổng: 698

![Ảnh tổng hợp](lo-9.jpg)

| Mã | Tên | Nhận ra /20 | Tỷ lệ, dáng, chuyển động /20 | Vật liệu, chi tiết /20 | Phong cách /15 | Kỹ thuật /15 | Hồ sơ /10 | Tổng | Kết quả |
|---|---|---|---|---|---|---|---|---|---|
| DAOCU-031 | Bình dầu phụ | 18 | 17 | 15 | 13 | 11 | 9 | **83** | Lỗi |
| DAOCU-034 | Hộp số | 18 | 16 | 15 | 13 | 9 | 9 | **80** | Lỗi |
| DAOCU-035 | Trục bánh xe | 19 | 16 | 17 | 14 | 11 | 9 | **86** | Đạt |
| DAOCU-036 | Cản trước dạng cày | 19 | 17 | 17 | 14 | 12 | 9 | **88** | Đạt |
| DAOCU-037 | Lưới thép cửa kính | 19 | 18 | 16 | 13 | 10 | 9 | **85** | Đạt |
| DAOCU-038 | Đèn pha tròn | 19 | 14 | 16 | 11 | 11 | 9 | **80** | Lỗi |
| DAOCU-041 | Ống xả đứng | 19 | 18 | 16 | 14 | 12 | 9 | **88** | Đạt |
| DAOCU-043 | Móc kéo | 19 | 14 | 17 | 14 | 9 | 9 | **82** | Lỗi |
| DAOCU-044 | Cụm đồng hồ cũ | 19 | 16 | 17 | 14 | 10 | 9 | **85** | Đạt |
| DAOCU-045 | Vô lăng | 20 | 17 | 17 | 14 | 12 | 9 | **89** | Đạt |

## DAOCU-031 · Bình dầu phụ: 83/100, Lỗi

Vệt dầu, xích, đường hàn đã khá hơn nhiều. Chưa đạt vì chữ trên mặt chính vẫn bị gân che mất nét, nhìn thấy ngay ở ảnh mẫu.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 12.546 tam giác, 0,650×0,289×0,472 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đối chiếu 5 lỗi cũ: vệt dầu chảy liền từ cổ rót (đã sửa); đường hàn nóc dừng ở vành (đã sửa); xích có tai móc (đã sửa); đai góc mịn hơn, cận cảnh còn thấy đoạn gãy (sửa một phần); gân cắt qua chữ (CHƯA sửa).; Đo chữ và gân: gân x từ -0,001 đến 0,011 đè nửa trái chữ U (x 0,002 đến 0,023); gân x từ 0,079 đến 0,091 đè nửa phải chữ E (x 0,074 đến 0,088). Gân nhô ra trước mặt chữ 2 mm.; Thu còn 160 px: nhận ra bình dầu, tách khỏi nền, nhưng vẫn thấy dòng chữ thiếu nét.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Hai gân dập che mất nửa chữ U và nửa chữ E: ảnh mẫu đọc ra "DẦ J DIE SEL". Lỗi này đã nêu ở lần trước. Phải dời hoặc cắt ngắn hai gân giữa, hoặc đặt chữ nằm gọn giữa hai gân.; Đoạn vệt dầu trên nóc phản chiếu thành mảng trắng cạnh thẳng, trông như dải băng dính dán lên. Nên cho mép loang mềm và giảm bóng.; Mép phải vệt dầu bên trái có hàng chấm đứt quãng, thấy ở can-canh.; Đai thép còn gấp khúc từng đoạn ở góc khi quay gần.

## DAOCU-034 · Hộp số: 80/100, Lỗi

Dáng đã đúng hộp số xe tải, chân chạm đất, vật liệu gang tốt. Chưa đạt vì gân và bu lông đâm xuyên vào lòng chuông, nằm ngay mặt chính.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 13.789 tam giác, 0,438×0,695×0,536 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đối chiếu lỗi cũ: dáng mô tơ (đã sửa, nay có chuông ly hợp loe, thân vuông, nắp cạnh); chân lơ lửng 47 mm (đã sửa, chân ở z = 0); mặt bích có hàng lỗ bu lông (đã sửa); thanh nối đơn (thay bằng càng cắt côn); bu lông xả dầu (dời chỗ, nay đè lên mép nắp cạnh ở can-canh).; Đo trong lòng chuông: 12 mảnh của vỏ hộp số lọt qua vỏ, sâu nhất 23,5 mm, và 12 mảnh của cổ máy lọt vào, sâu nhất 12 mm.; Thu còn 160 px: nhận ra hộp số, nhưng vẫn thấy các chấm sáng trong lòng chuông.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Gân tăng cứng và bu lông bên ngoài đâm xuyên vỏ vào lòng chuông: hơn 10 mẩu kim loại lơ lửng trên nền đen. Thấy ngay giữa ảnh mẫu và cận cảnh. Phải cắt gân tại mặt ngoài vỏ, rút ngắn bu lông sau mặt bích.; Lòng chuông đen phẳng, không ra chất gang, làm các mẩu lọt vào càng nổi.; Càng cắt côn là thanh thẳng trơn chạy ngang, chưa rõ chỗ tựa.

## DAOCU-035 · Trục bánh xe: 86/100, Đạt

Nhìn ra ngay cầu sau xe tải. Tang trống gỉ, moay ơ cam, ống phanh đồng rõ chất. Dùng được ở trung cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 19.848 tam giác, 2,092×0,583×0,438 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo mười gân vỏ cầu: hộp thẳng dài 110 mm chạy song song trục trên mặt cầu cong, nên đầu ngoài chìa khỏi vỏ.; Đo điểm tựa: chỉ vỏ cầu chạm đất, hai tang trống cách đất 34 mm.; Thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Mười gân trên vỏ cầu chìa ra như mẩu thép dán lên quả bóng. Nên uốn gân theo mặt cầu.; Quang nhíp gấp thành chữ V và hở khỏi đáy ống trục 18 mm, thấy ở can-canh. Nên bo tròn ôm sát ống.; Đầu trục chủ động là đĩa tối trơn, chưa có mặt bích nối các-đăng.; Đặt rời trên sàn thì cả trục đứng thăng bằng trên vỏ cầu. Khi vào cảnh phải kê giá đỡ hoặc gắn dưới xe.; Sát trần tam giác: 19.848 trên 20.000.

## DAOCU-036 · Cản trước dạng cày: 88/100, Đạt

Dáng cày chữ V đọc ngay, lòng cong bắt sáng tốt, vạch cảnh báo và gỉ hợp lý. Mặt sau có khung đỡ rõ chức năng.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 18.740 tam giác, 2,254×0,575×0,378 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Chữ "SỐ 9" lệch hàng: số 9 nhỏ hơn và nhảy cao so với chữ SỐ, thấy ở can-canh.; Mẩu trắng nhọn ở chân sống giữa, chỗ hai cánh gặp nhau.; Thanh giằng dọc sau cánh có đầu trong chìa tự do qua gân, thấy ở goc-2.; Răng gạt giống hệt nhau và cách đều, chưa có chiếc nào mòn hay cong.

## DAOCU-037 · Lưới thép cửa kính: 85/100, Đạt

Song đan qua lại, móp và gỉ theo chiều nước chảy, khung có bản lề và chốt. Vừa đủ dùng ở trung cảnh, cần sửa góc khung trước cận cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 16.888 tam giác, 0,954×0,062×0,621 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo góc khung: thanh ngang (x tới ±0,428) và thanh đứng (x từ ±0,412) nằm trùng mặt phẳng y -0,003 và 0,005, sinh ô đen ở bốn góc.; Thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Bốn góc khung có ô đen vuông do hai thanh thép chồng trùng mặt. Thấy ở preview và goc-2 nếu nhìn kỹ. Phải gộp khối hoặc cắt thanh ngang ở mép thanh đứng trước khi quay gần.; Song lưới lộ cạnh đa giác ở cận cảnh.; Mối hàn là viên bi bạc sạch bóng, chưa giống mối hàn.; Miếng cam trên khung sạch và cạnh sắc, không rõ công dụng.

## DAOCU-038 · Đèn pha tròn: 80/100, Lỗi

Mặt trước đẹp: chóa vàng, kính lồi, lưới chắn, vành crôm. Chưa đạt vì gân vỏ sau thành gai, sai dáng cặp đèn nhận diện của Trâu Sắt.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 14.660 tam giác, 0,417×0,315×0,351 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo 12 gân vỏ sau: thanh thẳng y từ 0,012 đến 0,067, bán kính không đổi, trong khi vỏ thu nhỏ dần. Nửa trước chìm trong vỏ, nửa sau chìa ra ngoài.; So với MAY-001: viền đèn trên xe 0,367 m, món này 0,351 m, khớp tỷ lệ.; Thu còn 160 px: nhận ra đèn pha, nhưng vẫn thấy gai chìa ra bên trái.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vỏ đèn mọc 12 mẩu nhọn như gai. Thấy ngay ở bên trái ảnh mẫu, ở goc-2 trông như quả có gai. Phải uốn gân tản nhiệt theo mặt vỏ, nhô đều vài mm, hoặc bỏ hẳn.; Giắc điện màu cam trơn như khối đồ chơi, chưa có chân cắm.; Ánh đèn trong chóa còn trắng gắt ở tâm, chưa ra vàng ấm rõ như đèn Trâu Sắt.

## DAOCU-041 · Ống xả đứng: 88/100, Đạt

Đúng ống xả đứng xe tải: bầu giảm thanh, tấm che, co cong cắt vát, thép ám nhiệt và gỉ theo đường hàn. Dùng tốt ở trung cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 18.024 tam giác, 0,202×0,313×1,683 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Lỗ trên tấm che là ô đen phẳng, không thủng thật. Cận cảnh sẽ lộ.; Tai bắt màu cam phẳng, cạnh sắc, chưa có bu lông nhìn thấy từ phía trước.; Nắp lật nhỏ và mảnh, nhìn từ trước như sợi dây cong.; Miệng ống quay về -Y, tai bắt ở phía +Y. Khi gắn sau cabin phải xoay 180 độ để khói thổi ra sau.; goc-2 lộ mép phông nền, chỉ là lỗi ảnh mẫu.

## DAOCU-043 · Móc kéo: 82/100, Lỗi

Móc rèn, sơn đỏ xước và bản mã gỉ rất ra chất. Chưa đạt vì ma ní không nối được với bản mã, móc không kéo được gì.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 7.880 tam giác, 0,360×0,610×0,054 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo ma ní và bản mã: bản mã z từ 0,019 đến 0,035; vòng ma ní z từ 0,015 đến 0,039, cùng cao độ, chồng nhau ở y từ -0,152 đến -0,038. Bản mã là tấm đặc, không có lỗ xỏ.; Thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vòng ma ní đỏ chìm xuyên vào bản mã, không có lỗ xỏ. Ảnh mẫu trông như vòng đặt hờ lên tấm thép, cận cảnh thấy vòng cắm vào mép thép. Đây là khớp chịu lực chính của món. Phải khoét lỗ ở đầu bản mã và dựng ma ní xỏ qua, hoặc cho chốt ma ní xuyên bản mã.; Hai gân trên bản mã ngắn, đặt rời, không nối vào chỗ chịu lực.; Lẫy an toàn ở miệng móc gấp khúc, mảnh như sợi dây.

## DAOCU-044 · Cụm đồng hồ cũ: 85/100, Đạt

Chất cũ rõ: da nứt, mặt ngà, viền crôm, bệ da nâu, đèn báo sáng. Vừa đủ dùng ở trung cảnh; cấm quay cận mặt đồng hồ khi chưa sửa vạch.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 10.078 tam giác, 0,756×0,139×0,570 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Đo mặt đồng hồ tốc độ: số cách nhau 43,3 độ nhưng vạch dài cách nhau 34,7 độ (-130; -95; -61; -26; 9; 43; 78; 113). Đồng hồ vòng tua: số cách 86,7 độ, vạch dài cách 69,3 độ. Ở đồng hồ tốc độ chỉ số 0 và 80 trùng vạch dài, ở đồng hồ vòng tua chỉ số 0 trùng.; Đo công tắc: cần gạt xuống của CỐT và CÒI tới z = 0,041, che đầu chữ; núm khóa điện phủ x từ 0,191 đến 0,239, che dấu chữ KHÓA ĐIỆN.; Thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Vạch dài và số không khớp trên cả hai đồng hồ: số 20, 40, 60, 100, 120 nằm lệch vạch dài. Cận cảnh sẽ lộ. Phải đặt vạch dài đúng góc của số trước khi quay cảnh kim đồng hồ.; Chữ CỐT, CÒI bị cần gạt che, chữ KHÓA ĐIỆN bị núm che.; Ô số ở đồng hồ vòng tua trống đen.; Vết nứt kính mảnh, trắng đều, ở trung cảnh gần như không thấy.

## DAOCU-045 · Vô lăng: 89/100, Đạt

Bọc da nứt, đường khâu, dây quấn và núm cam đều rõ chất, bóng sạch. Dùng tốt ở trung cảnh.

Bằng chứng: Xem ảnh ghép V1, preview, goc-2, can-canh và phóng to chỗ nghi ngờ từ ảnh gốc 800×450. Không dựng thêm ảnh.; Mở .blend: 13.956 tam giác, 0,387×0,387×0,049 m; hệ mét, tỉ lệ 1, đáy chạm z = 0, tên và ma trận object V1 còn đủ, không vật liệu trống, không nút lỗi, không ảnh hay thư viện ngoài.; Thu còn 160 px và chuyển đen trắng: vẫn nhận ra món, tách khỏi nền.; Chưa kiểm: chưa chạy lại script với cùng seed, chưa dựng chung khung với Trâu Sắt, chưa xem trong ánh sáng cảnh phim.

Lỗi còn lại: Lỗ trên ba chấu là đĩa đen phẳng, không thủng thật. Cận cảnh trông như nút cao su.; Đường kính 0,387 m, hơi nhỏ so với vô lăng xe tải; giữ theo V1. Cần thử khi đặt vào cabin.; Ba chấu khoét lỗ hơi giống xe thể thao.; Hình đầu trâu trên núm còi nhỏ và mảnh, ở trung cảnh dễ đọc nhầm thành chữ V.
