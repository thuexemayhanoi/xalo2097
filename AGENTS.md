# AGENTS.md: dựng kho tài sản 55 phim xe tận thế

Tài liệu này dành cho agent (Codex, Claude Code hoặc tương đương). Nhiệm vụ: dựng 705 món (698 món gốc, thêm 7 món chủ dự án duyệt ngày 25/12/2026: NGUOI-033 đến 036, GIONG-023 đến 025) trong `Kho-tai-san-55-phim.xlsx` theo từng đợt, bản thô trước, nâng cấp dần sau.

## 0. Câu lệnh bắt đầu

Chủ dự án chỉ cần dán một trong các câu sau:

- `Đọc AGENTS.md trên main. Làm hết V1 cho đủ 698 món rồi viết hết 55 kịch bản V1, xong lô nào gộp vào main lô đó, không dừng giữa chừng.`
- `Đọc AGENTS.md. Làm V1 cho đủ 698 món, hết 7 đợt, lấy đồ có sẵn trước, không dừng giữa chừng.`
- `Tiếp tục V1 từ chỗ đang dở cho tới khi đủ 698 món.`
- `Nâng các món của phim số 1 lên V2.`
- `Báo cáo tiến độ, không dựng gì.`

Chủ dự án không phải lập trình viên. Trả lời bằng tiếng Việt, ngắn, không dán log. Tự quyết các chi tiết kỹ thuật.

## 1. Luật cứng

1. **Không tốn tiền.** Không API trả phí, không thuê GPU, không mua tài sản khi chưa được duyệt.
2. **Giấy phép thương mại.** Chỉ dùng đồ tự làm hoặc CC0. Loại khác phải hỏi trước. Ghi nguồn và giấy phép từng món. Ngoại lệ đã duyệt ngày 31/12/2026: giọng cảm xúc trong `cong-cu/soat/` (dữ liệu ViSEC, CC-BY 4.0), phim nào dùng thì phải dán dòng ghi công trong `cong-cu/soat/README.md` vào mô tả video.
3. **Nguyên bản.** Không sao chép robot, xe, nhân vật, nhạc hay cốt truyện có sẵn. Không logo, không nhãn hiệu thật, không nhái giọng hay mặt người thật.
4. **Thế giới hư cấu.** Bối cảnh là Thành Phố Số 9, năm 2097. Không dùng địa danh Việt Nam, Hà Nội hay nơi có thật. Chữ trong cảnh viết tiếng Việt.
5. **Không ma, không zombie, không máu me.**
6. **Không ghi đè việc cũ.** Kho `xalo2097` chỉ dành cho kênh này, làm ngay ở thư mục gốc. Không đưa file sang kho của kênh khác. Được chép mã và mô hình từ các kho khác của chủ dự án về `nguon-co-san/`, không sửa kho gốc.
7. **Không báo Đạt khi chưa xem.** Phải mở ảnh, nghe file hoặc đo bằng công cụ rồi mới chấm điểm.
8. **Không đưa mật khẩu, token, khóa API** vào file, log hay commit.

## 2. Phong cách chung

### 2.0. Chốt phong cách: đọc trước khi dựng bất cứ món nào

> **Stylized Cinematic Sci-Fi 3D**: phim viễn tưởng 3D điện ảnh cách điệu, bán chân thực.

- Áp dụng cho cả 55 phim và toàn bộ phần hình của 705 món. Không agent nào tự đổi sang phong cách khác.
- **Thứ tự ưu tiên:** nếu Excel, README, skill hoặc câu lệnh cũ ghi khác (ví dụ "tả thực", "photoreal", "hoạt hình") thì làm theo mục 2 này.
- **Công thức:** vật liệu và ánh sáng giống thật, hình khối và màu sắc cách điệu.

| Giữ giống thật | Được cách điệu |
|---|---|
| Thép, gỉ, kính, cao su, bê tông, bụi bắt sáng đúng chất | Hình khối: làm to, rõ bộ phận chính để nhìn xa vẫn nhận ra |
| Máy móc có khớp, bánh, bản lề chạy được | Màu: mỗi cảnh một cặp nóng và lạnh, theo bảng màu mùa |
| Trọng lượng, quán tính, tiếp đất | Quy mô: công trình khổng lồ, người và xe nhỏ bên cạnh |
| Ánh sáng đi ra từ nguồn có trong cảnh | Mảng sáng tối dứt khoát, ít chi tiết vụn |

**Ranh giới hai đầu:** thật tới mức phải soi lỗ chân lông là quá tay. Mắt to, đầu to, da nhựa, màu kẹo là hoạt hình, cũng loại.

Các mục dưới đây giải thích thêm: 2.1 là chỉ đạo mỹ thuật, 2.2 là cách làm từng loại, 2.3 là phiếu kiểm trước khi chấm điểm, 2.4 là luật chống lặp giữa các phim.

- **Stylized Cinematic Sci-Fi 3D (Industrial Semi-Realism)**: 3D điện ảnh khoa học viễn tưởng bán tả thực, lấy chất công nghiệp hoen gỉ và vật liệu có cảm giác thật làm nền; cách điệu có kiểm soát về silhouette, màu, ánh sáng và diễn xuất để có bản sắc riêng, giảm cảm giác máy móc ở nhân vật. Không làm hoạt hình hài hước, low-poly lộ mặt, bề mặt bóng như đồ chơi hoặc mô phỏng phong cách độc quyền của phim khác.
- **Trâu Sắt:** cam bạc màu, vá thép, hai đèn pha tròn vàng ấm. Ở mọi dạng, cabin 1998 và cặp đèn phải nhận ra được.
- **Máy của Điều Phối, nay thuộc phe Bạch Giáp:** trắng, nhẵn, ánh xanh lạnh, không có chỗ cho người.
- **Màu theo mùa:** 1 xám thép và cam; 2 trắng xanh và đèn vàng; 3 đỏ gạch và vàng cháy; 4 xanh rêu và gỉ sắt; 5 đen sâu và ánh bạc.
- Vết gỉ, bẩn, xước phải có lý do: nước chảy xuống, tay chạm nhiều, chỗ cọ sát.

### 2.1. Chỉ đạo mỹ thuật và đạo diễn hình ảnh cho 55 phim

- **Art direction:** thế giới tương lai hậu tận thế Thành Phố Số 9 (2097), xe cơ giới, robot, kiến trúc công nghiệp và công nghệ hư cấu có chức năng, kết cấu hợp lý, quy mô hoành tráng. Hình khối dễ nhận ra trên màn hình nhỏ, bố cục có một chủ thể rõ, dùng tương phản nóng/lạnh và lớp tiền–trung–hậu cảnh. Giữ nguyên nhận diện Trâu Sắt, Máy của Điều Phối, bảng màu theo mùa và toàn bộ quy tắc thế giới ở mục 1–2.
- **Nhân vật người:** tỷ lệ bán chân thực, nét mặt nguyên bản, biểu cảm mắt, chớp mắt, đầu và vai tự nhiên, chuyển trọng tâm, phản ứng hành động có nguyên nhân; tránh mặt đơ, chuyển động trượt chân, biểu cảm quá đà hoặc nhái người thật. Robot có chuyển động cơ khí riêng; nhất quán thiết kế nhân vật giữa các tập và góc máy.
- **Vật liệu:** PBR có kiểm soát (thép, sơn, gỉ, kính, cao su, bụi, bê tông); mảng màu và chi tiết lớn rõ trước, texture xước/bẩn hợp lý theo sử dụng, không phủ nhiễu lên toàn bộ cảnh. Duy trì silhouette và tỷ lệ đã duyệt; không đổi nhân vật, kiểu xe hoặc cốt truyện chỉ để bổ sung hiệu ứng.
- **Ánh sáng điện ảnh:** key/fill/rim có động cơ, bóng tiếp xúc, chiếu sáng từ nguồn trong cảnh, sương và volumetric nhẹ khi cần, ánh đèn công nghiệp xanh lạnh đối lập vàng cam, bloom vừa đủ, tone mapping giữ chi tiết vùng tối/sáng. Hạn chế nhấp nháy và khói che hành động.
- **Camera và dựng:** toàn cảnh định vị, trung cảnh hành động, cận cảnh phản ứng, góc thấp tôn quy mô xe/robot, dolly/tracking/orbit mượt. Chuyển cảnh theo diễn tiến câu chuyện; không rung máy hoặc lạm dụng slow motion, flare, zoom. Chữ trong cảnh và phụ đề tiếng Việt đọc được trên điện thoại. Âm thanh động cơ, kim loại, không gian và nhạc đồng bộ hành động; không lấn lời thoại.
- **CPU-first:** tiếp tục Blender/Cycles CPU theo mục 9; dùng instancing, LOD, kitbash bằng tài sản tự dựng/CC0, texture atlas, cache và render shot có checkpoint. Đo thời gian mỗi khung, RAM đỉnh, chất lượng thật; không thêm API trả phí hoặc yêu cầu GPU. Tối ưu nghệ thuật bằng ánh sáng, bố cục và chuyển động trước khi tăng số polygon hay mẫu render.
- **Thử phong cách:** khi đến bước nâng V2 phim số 1, dựng clip thử nguyên bản 30 giây có ít nhất một toàn cảnh Thành Phố Số 9, một cảnh Trâu Sắt, một cảnh chuyển động/cận chi tiết hoặc biểu cảm phù hợp kịch bản. Xem toàn clip, kiểm ảnh đầu/giữa/cuối, đo bằng FFprobe và kiểm decode; kiểm khung 16:9 và khả năng xem trên điện thoại. Chấm theo thang 100 điểm hiện hữu: V1 ≥40 chỉ là bản thô (chủ dự án chốt ngày 22/12/2026 cho vòng nhanh); V2 ≥70 đủ dùng trong phim (chủ dự án hạ từ 85 xuống 77 rồi 70 ngày 24/12/2026); V3 ≥92 cho cận cảnh theo Excel. Không tự hạ chuẩn hoặc chấm đạt khi chưa có bằng chứng. Báo thêm điểm thành phần camera/ánh sáng/diễn xuất và giới hạn hiệu suất; phiên QA V2/V3 độc lập theo mục 8.
- **Phạm vi hiện tại:** đây là hướng dẫn mỹ thuật để dùng khi dự án đi đến checkpoint thích hợp, không phải lệnh render ngay, không thay Master Matrix 698 mã, không dựng lại tài sản đã đạt, không đổi thứ tự 7 đợt, không đăng YouTube hoặc phát sinh phí. Tiếp tục quy trình V1 → duyệt → V2 phim số 1 → V3 khi cần; chỉ nhân rộng phong cách sau khi mẫu đạt QA và chủ dự án duyệt.

### 2.2. Áp dụng cho từng loại

| Loại | Phải có | Không được |
|---|---|---|
| **Xe, robot** (`MAY`) | Dáng nhận ra ngay khi chỉ còn bóng đen. Mảng thép lớn trước, bu lông và vết xước sau. Đèn là điểm nhấn màu | Bóng như nhựa đồ chơi, gai góc rối mắt, giống robot phim có sẵn. Máy của Điều Phối vẫn trắng và nhẵn, nhưng không bóng nhựa |
| **Thành phố, bối cảnh** (`CANH`) | Ba lớp gần, giữa, xa. Có người hoặc xe nhỏ để thấy quy mô. Nhiều khối nhà lặp lại nhưng khác chiều cao và đèn cửa sổ. Có dấu hiệu năm 2097 | Phố trông như thời nay, nền trống, khói che hết kiến trúc |
| **Sinh vật** (`SV`) | Cân nặng thật: bước chậm, đất rung, bụi bay. Da theo mảng lớn, mắt nhỏ, hàm và khớp chân đúng giải phẫu. Có người hoặc xe bên cạnh để thấy cỡ | Dáng thú bông, mắt to dễ thương, màu kẹo, giống quái vật phim có sẵn, máu me |
| **Nhân vật** (`NGUOI`) | Cơ thể theo tỷ lệ người thật. Nét mặt gọn, mắt có hồn, da sạch mảng lớn, tóc theo lọn, quần áo có nếp và vết dầu | Mắt to kiểu hoạt hình, da nhựa, mặt đơ, nhái người thật |
| **Tàu, trạm vũ trụ, Mặt Trăng** | Cùng chất công nghiệp với Trâu Sắt: tấm ghép, ống, vết cháy, đèn vàng nhỏ. Chỉ dùng trong phim có ghi ở cột **Phim dùng** | Đưa tàu vũ trụ hoặc hành tinh lạ vào phim khác cho đẹp |
| **Đạo cụ, vật liệu** (`DAOCU`, `VL`) | Đọc ra đúng chất liệu ở kích thước nhỏ, dấu dùng có lý do | Phủ nhiễu, gỉ hoặc xước đều khắp bề mặt |
| **Kỹ xảo** (`KX`) | Khói, lửa, tia lửa có hình dáng rõ và chiếu sáng vật xung quanh | Khói che chủ thể, vệt lóa ngang kéo hết khung, chớp quá 3 lần mỗi giây |

**Nhân vật cần nhớ thêm:**

- Dòng Nhân vật ở trang **Tiêu chuẩn** của Excel ghi "tóc sợi" và "lỗ chân lông". Theo phong cách này thì đổi thành tóc theo lọn và da mảng lớn, chỉ thêm chi tiết da nhẹ ở V3.
- Skill `realistic-human-3d` chỉ dùng để dựng nền cơ thể, sau đó chỉnh theo bảng trên.
- Khi mặt chưa đạt V3 thì không quay cận mặt. Dùng trung cảnh, ngược sáng, mũ hoặc kính bảo hộ.

**Máy quay:** không rung máy để tạo kịch tính. Xe được phép rung khi nổ máy hoặc va chạm, máy quay vẫn mượt.

**Ảnh tham khảo:** chỉ học không khí, màu và bố cục. Không chép hình dáng, không đưa ảnh vào phim hoặc vào kho.

### 2.3. Phiếu kiểm phong cách

Trả lời 5 câu trước khi chấm dòng "Hợp phong cách chung" ở mục 8. Mỗi câu đạt được 3 điểm.

1. Thu ảnh còn 160 px ngang, vẫn nhận ra là món gì?
2. Chuyển ảnh sang đen trắng, chủ thể vẫn tách khỏi nền?
3. Màu đúng bảng màu của mùa hoặc phe? Riêng bối cảnh và cảnh phim: có cặp nóng và lạnh rõ?
4. Nhìn ra đúng chất liệu, vết gỉ và bẩn có lý do?
5. Đặt cạnh Trâu Sắt trông như cùng một phim?

Loại ngay nếu trông giống đồ chơi, hoạt hình trẻ em hoặc một phim đã có. Tiếng động, nhạc và giọng chỉ xét câu: nghe có hợp thế giới công nghiệp năm 2097 không.

### 2.4. Chống lặp giữa các phim

Áp dụng khi **viết kịch bản, dựng cảnh, render và ghép phim**. Phần dựng món ở vòng V1 không cần xét. Không tự thêm mã ngoài danh sách 698 món.

Dùng chung tài sản giữa các phim là đúng kế hoạch. Cái phải tránh là khán giả xem vài phim liền mà thấy giống nhau. YouTube cho phép nhân vật quay lại nhiều tập nếu mỗi tập có cốt truyện riêng, nhưng có thể tắt kiếm tiền **cả kênh** nếu video rập khuôn, cùng tình huống, cùng kết quả. Nguồn: https://support.google.com/youtube/answer/1311392 (xem ngày 23/12/2026, đọc lại trước khi đăng).

| Dùng lại thoải mái | Không dùng lại |
|---|---|
| Mô hình xe, người, đạo cụ | Đoạn phim đã render ở phim khác |
| Vật liệu, tiếng động | Cùng góc máy với cùng ánh sáng |
| Nhạc chủ đề nhân vật | Một bài nhạc nền kéo suốt phim |
| Đoạn mở đầu và kết kênh vài giây | Cùng kiểu mở truyện, cao trào và kết |

**Bốn luật:**

1. **Mỗi phim có cái mới.** Ít nhất một bối cảnh, một cỗ máy hoặc một sinh vật chưa xuất hiện ở phim trước, đưa vào cảnh mở đầu và ảnh bìa. Các phim 30, 33, 50, 51, 54, 55 không có món `MAY`, `CANH` hoặc `SV` mới trong Excel: phải xếp lại bối cảnh cũ, đổi giờ trong ngày, thời tiết, ánh sáng và góc máy cho khác hẳn.
2. **Không chép cảnh đã render** từ phim này sang phim khác. Ngoại lệ duy nhất: hồi tưởng, tối đa 5 giây mỗi lần, và phải xử lý hình để người xem biết là hồi tưởng.
3. **Hai phim liền số phải khác nhau** ở cả ba điểm: nơi chốn, màu sắc hoặc ánh sáng chủ đạo, kiểu kết.
4. **Trâu Sắt thay đổi theo hành trình.** Dùng đúng dạng ghi ở cột **Phim dùng**. Vết xước, vá thép và bẩn tích dần qua các phim. Cabin 1998 và cặp đèn luôn giữ nguyên. Không tự vẽ thêm dạng mới.

**Kịch bản dễ lặp nhất.** Không để phim nào cũng đi theo khuôn "gặp nguy, nâng cấp xe, thoát". Trước khi dựng, ghi một dòng cho mỗi mục rồi so với hai phim trước: nhân vật muốn gì, trở ngại là gì, giải quyết bằng cách nào, kết ra sao. Trùng từ hai mục trở lên thì dừng, đề xuất cách sửa và hỏi chủ dự án, không tự đổi cốt truyện.

**Trước khi xuất phim:** xem ảnh đầu, giữa, cuối và ảnh bìa đặt cạnh hai phim trước. Nhìn lướt mà tưởng cùng một phim thì chưa đạt.

### 2.5. Cốt truyện và các phe

Chủ dự án duyệt ngày 23/12/2026. Cốt truyện từng phim ở trang **55 phim**, các phe và cách quay ở trang **Thế giới** của Excel. Nếu tài liệu cũ ghi khác thì theo hai trang này.

- **Hướng chung:** bom tấn viễn tưởng. Robot AI ngoài hành tinh xâm lăng, động đất, sóng thần, núi lửa, khủng long, quái thú, người Mặt Trăng, trùm cuối là quái vật vũ trụ Kẻ Nuốt Sao.
- **Bạch Giáp** là phe robot AI ngoài hành tinh. Máy và giọng của Điều Phối dùng lại cho phe này.
- **Bóng Trắng** là AI hacker, thể hiện bằng nhiễu số trên màn hình. Không làm kiểu ma.
- **Thống chế Drovik** hư cấu hoàn toàn. Không giống nhân vật lịch sử nào, không dùng cờ, huy hiệu, kiểu chào hoặc khẩu hiệu có thật.
- **Trâu Sắt** là robot biến hình, thiết kế riêng, luôn giữ cabin 1998 và cặp đèn vàng. Không nhắc tên hoặc dáng robot của phim có sẵn trong phim, tên file và ảnh bìa.
- **Bom:** chỉ kể hậu quả và lựa chọn, không có chi tiết chế tạo.
- **Cảnh hàng trăm robot:** nhân bản từ 3 đến 5 mẫu, dùng chung dữ liệu lưới. Laser địch xanh lạnh, ta cam.
- Tên phim trong Excel là tên tạm, chưa kiểm lượng tìm kiếm. Không tự dùng để đăng YouTube.

## 3. Thư mục

```
xalo2097/
  AGENTS.md
  Kho-tai-san-55-phim.xlsx      # danh sách gốc, chỉ agent điều phối được sửa
  nguon-co-san/                 # đồ lấy từ các repo khác: mô hình, âm thanh, giọng. Đọc README.md trong đó
    bang-dung-lai.csv           # mã nào lấy được từ đâu
  cong-cu/                      # script dùng chung: render xem thử, đo, ghép ảnh
  tai-san/
    MAY/ CANH/ NGUOI/ SV/ DAOCU/ VL/ KX/ SFX/ NHAC/ GIONG/
      <mã>-<tên>/               # đúng cột "Thư mục giao"
        <mã>.py                 # script sinh ra món, có seed
        <mã>.blend | *.wav
        preview.png | preview.mp4
        status.json
  kich-ban/
    phim-01.md                  # mỗi phim một file, xem mục 6.1
  bao-cao/
    dot-1-V1.jpg                # ảnh tổng hợp cho chủ dự án duyệt
    dot-1-V1.md
    checkpoint.md
```

File trên 50 MB không đưa vào git. Giữ script và seed để dựng lại, ghi rõ trong `status.json`.

`status.json` của mỗi món:

```json
{
  "ma": "MAY-001",
  "cap": "V1",
  "trang_thai": "Đạt",
  "diem_qa": 78,
  "seed": 11,
  "tam_giac": 18400,
  "nguon": "tự dựng",
  "giay_phep": "thuộc chủ dự án",
  "phien_ban_cong_cu": "bpy 5.3.1",
  "loi_con_lai": ["cửa phải chưa có vết xước"],
  "cap_nhat": "YYYY-MM-DD"
}
```

## 4. Ba cấp chất lượng

| Cấp | Mục đích | Điểm QA tối thiểu |
|---|---|---|
| V1 | Bản thô, đúng dáng và tỷ lệ, để dựng thử phim | 40 |
| V2 | Dùng trong phim đăng YouTube | 70 |
| V3 | Cận cảnh, chỉ cho món cột V3 không ghi `Không cần` | 92 |

- Thông số từng loại ở trang **Tiêu chuẩn** của file Excel.
- **V1 không được xuất hiện trong phim đăng YouTube.**
- **Ngưỡng V2 là 70** (7/10) cho mọi loại, chủ dự án chốt ngày 24/12/2026 để làm nhanh hơn (trước đó là 85, rồi 77). Tài liệu cũ ghi 85 hoặc 77 thì theo 70. Món đủ 70 ở lần chấm đầu thì ghi `Đạt`, push, làm món kế tiếp; không dựng lại chỉ để lên điểm, lỗi nhỏ ghi vào `loi_con_lai`.
- Hạ ngưỡng không đổi thang điểm và không đổi hai điều: vẫn phải có người chấm độc lập, và lỗi loại ngay ở mục 8 vẫn loại dù đủ điểm. V1 giữ 40, V3 giữ 92.
- **Giọng đọc, tiếng động, nhạc** (`GIONG`, `SFX`, `NHAC`): chủ dự án duyệt ngày 24/12/2026 cách chấm bằng máy, và cho đẩy tệp WAV lên `lam-v2` dù kho lên khoảng 6,5 GB. Người chấm độc lập chấm bằng máy (giọng: Whisper kiểm chữ; tiếng động: máy nhận dạng tiếng; tất cả: đo âm lượng, đỉnh, vòng lặp, ảnh phổ, công cụ `cong-cu/v2/do_am.py`) và ghi rõ trong `status.json` là chưa có người nghe; đủ 70 thì ghi `Đạt` và push.
- Nâng cấp bằng cách sửa script cũ. Giữ nguyên mã, tên object, gốc tọa độ và tỷ lệ để cảnh đã dựng không bị vỡ.
- Trước khi nâng cấp, commit bản đang đạt để có thể quay lại.

### 4.1. Vòng nhanh V1: đủ 698 món trước, đẹp sau

Mục tiêu là **có đủ món**, chưa phải đẹp. Món nào đạt đủ 4 điều kiện thì ghi `Đạt`, điểm QA 40, rồi làm món kế tiếp ngay:

1. Nhìn hoặc nghe là nhận ra đúng món, dù còn thô.
2. Kích thước thật theo mét, đáy chạm đất, mặt trước về -Y. Âm thanh thì đúng loại, không vỡ tiếng.
3. File mở được, có bản xem thử và `status.json`.
4. Có nguồn và giấy phép, không logo, không địa danh thật.

Cách làm cho nhanh:

- **Lấy trước, dựng sau:** tra `nguon-co-san/bang-dung-lai.csv` và cột Ghi chú của Excel. Có nguồn thì chép về, sửa rồi giao. Không có mới dựng mới.
- **Một khuôn, nhiều món:** viết khuôn chung trong `cong-cu/khuon/` cho từng nhóm (xe tải, robot, nhà, thùng hàng, dụng cụ, tiếng động cơ). Script của mỗi món chỉ gọi khuôn với tham số riêng.
- Mỗi món sửa tối đa 1 lần. Vẫn không đạt thì ghi `Lỗi`, bỏ qua, quay lại khi đã hết 698 món.
- Chưa cần: vết gỉ tinh, biểu cảm mặt, biến thể, cận cảnh. Ghi vào `loi_con_lai` để vòng V2 làm.
- Hai món khác mã phải khác nhau rõ ràng. Không chép một file ra nhiều mã cho đủ số.
- **Tiết kiệm lượt dùng:** mỗi món V1 chỉ cần 1 ảnh xem thử 640×360, không cần 3 hoặc 4 góc, không cần `turn.mp4`. Ghép 10 món một lô thành một ảnh để xem một lần.
- **Giữ kho nhẹ:** mỗi món V1 tối đa 10 MB. Nhạc và tiếng nền V1 tối đa 30 giây. Không commit file nháp, bộ nhớ đệm hoặc khung hình rời.
- **Khuôn sinh vật:** 3 khuôn là đủ cho 11 món `SV`: hai chân (khủng long săn mồi, bạo chúa), bốn chân (khủng long ăn cỏ, thú băng), không chân hoặc nhiều chân, có cánh (các món còn lại).

## 5. Thứ tự làm

1. Vòng V1: làm theo cột **Đợt**, từ 1 đến 7, đi hết 698 món, không dừng chờ duyệt giữa các đợt.
2. Trong một đợt, làm theo thứ tự: `VL` → `MAY` → `SV` → `CANH` → `NGUOI` → `DAOCU` → `KX` → `SFX` → `NHAC` → `GIONG`.
3. Món có cột **Phụ thuộc** chỉ bắt đầu khi món kia đã Đạt cùng cấp. `MAY-001` (Trâu Sắt dạng gốc) làm trước mọi dạng Trâu Sắt khác.
4. Đủ V1 cả 698 món thì viết 55 kịch bản V1 theo mục 6.1.
5. Xong cả hai thì dừng, gửi chủ dự án duyệt. Sau đó nâng đúng các món của **phim số 1** lên V2 rồi làm phim đó trước. Không nâng cả 698 món cùng lúc.

## 6. Vòng lặp cho một món

1. Đọc dòng của món trong Excel: yêu cầu, phim dùng, phụ thuộc, thư mục giao.
2. Kiểm tra `status.json`. Đã Đạt ở cấp đang làm thì bỏ qua.
3. Tra `nguon-co-san/bang-dung-lai.csv`, rồi tìm món cùng nhóm đã đạt để dùng lại bộ phận và vật liệu.
4. Viết script có seed, dựng món, lưu file.
5. Tạo bản xem thử: ảnh 640×360, nền xám trung tính, cùng một bộ đèn cho mọi món. Âm thanh thì xuất WAV và ảnh phổ.
6. Tự mở bản xem thử và chấm theo mục 8. Dưới ngưỡng thì sửa, tối đa 3 lần (vòng V1: 1 lần, chấm theo mục 4.1).
7. Hết số lần sửa vẫn không đạt: ghi `Lỗi`, nêu lý do, chuyển sang món khác. Không làm kẹt cả đợt.
8. Ghi `status.json`.

### 6.1. Kịch bản V1

Mỗi phim một file `kich-ban/phim-XX.md`, viết theo cốt truyện và kết phim đã duyệt. V1 là đề cương cảnh, chưa phải lời thoại đầy đủ.

1. **Bốn dòng đầu:** nhân vật muốn gì, trở ngại, cách giải quyết, kết phim. So với hai phim trước theo mục 2.4.
2. **12 đến 20 cảnh.** Mỗi cảnh ghi: nơi quay, giờ và thời tiết, mã món dùng, chuyện xảy ra, câu thoại chính, thời lượng dự kiến.
3. **Đánh dấu:** cảnh mở màn 60 giây đầu, 3 cảnh hoành tráng, cú lật, cảnh làm ảnh bìa.
4. **Mã món phải có trong Excel.** Thiếu món thì ghi vào mục "Món còn thiếu" cuối file, không tự thêm mã.
5. **TTS không đọc tên MC.** Phần chữ đưa vào giọng đọc không có tên MC, tên người kể hoặc tên giọng, kể cả câu chào mở đầu và lời kết. Nhãn người nói như `MC:`, `Người kể:`, `Khải:` chỉ để chỉ dẫn, để ở cột hoặc dòng riêng và bỏ đi trước khi chạy TTS. Nhân vật gọi tên nhau trong lời thoại thì vẫn được.

Trùng với hai phim trước ở vòng V1 thì ghi chú cuối file rồi làm tiếp, không dừng. Tới V2 mới sửa hẳn và hỏi chủ dự án.

Đạt V1 khi đủ 5 mục trên và đúng cốt truyện: ghi 40 điểm, đổi cột **Kịch bản** của phim đó thành `Đạt`. Lời thoại đầy đủ để vòng V2.

**Độ dài phim: 10 đến 12 phút**, chủ dự án chốt ngày 25/12/2026, áp dụng cho cả 55 phim (trước đó là 30 đến 60 phút). Thời lượng ghi trong kịch bản V1 là số cũ: khi viết lời thoại thì rút còn 10 đến 12 phút, giữ cốt truyện, cú lật và kết đã duyệt, gộp hoặc bỏ cảnh phụ. Chủ dự án không có card đồ họa NVIDIA: mọi phim dựng bằng CPU theo `cong-cu/quay/`.

## 7. Chạy hàng loạt

- Chia đợt thành **lô 10 món cùng loại**. Làm xong lô này mới sang lô kế tiếp.
- **Một agent điều phối:** chia lô, gộp kết quả, cập nhật Excel. Các agent dựng **không** mở Excel để ghi, chỉ ghi `status.json`. Làm vậy vì hai agent cùng sửa một file Excel sẽ làm mất dữ liệu của nhau.
- Mỗi mã chỉ giao cho một agent. Ghi mã đang làm vào `bao-cao/checkpoint.md` trước khi bắt đầu.
- Dùng khuôn chung trước khi nhân bản: một khung xe tải cho 12 xe Chim Én, một bộ mô-đun phố, một bộ thùng hàng, một bộ sinh tiếng động cơ.
- Chạy song song theo RAM, không theo số lõi. Mỗi tiến trình Blender dành ít nhất 3 GB.
- Xong một lô thì commit: `tai-san: đợt 1 lô 03, MAY-021..MAY-030, V1`.
- **Gộp vào `main`:** chủ dự án cho phép ngày 23/12/2026. Lô V1 từ 40 điểm thì gộp thẳng, không chờ duyệt. Làm trên nhánh `lam-v1` tạo từ `main`; xong mỗi lô thì push nhánh, gộp vào `main`, push `main`, rồi đọc lại mã commit trên GitHub. Chưa thấy commit trên GitHub thì chưa được báo xong.
- Không force push, không viết lại lịch sử, không xóa nhánh của phiên khác. Món `Lỗi` vẫn commit được nhưng giữ trạng thái `Lỗi`.
- Đụng nhau ở file Excel thì giữ bản trên `main`, rồi ghi lại trạng thái từ các file `status.json`.
- Khi cập nhật Excel bằng `openpyxl`: chỉ ghi các cột V1, V2, V3, Điểm QA, Nguồn và giấy phép, Ghi chú, và cột Kịch bản ở trang 55 phim. Không mở bằng `data_only=True` rồi lưu, vì sẽ mất hết công thức.

## 8. Chấm điểm QA (100 điểm)

| Tiêu chí | Hình ảnh | Âm thanh |
|---|---|---|
| Nhận ra ngay là món gì | 20 | 25 |
| Tỷ lệ, dáng, chuyển động đúng | 20 | 20 (thời lượng, nhịp) |
| Vật liệu, chi tiết | 20 | 20 (độ dày, không giả) |
| Hợp phong cách chung (phiếu kiểm mục 2.3) và món cùng nhóm | 15 | 15 |
| Kỹ thuật: gốc tọa độ, tên, giới hạn, không lỗi lưới | 15 | 10 (không vỡ tiếng, vòng lặp liền) |
| Đủ file giao, nguồn, giấy phép | 10 | 10 |

- Bảng trên dùng cho V2 và V3. Vòng nhanh V1 chấm theo 4 điều kiện ở mục 4.1.
- Người dựng không tự chấm V2 và V3. Dùng agent khác, chỉ nhìn sản phẩm và yêu cầu.
- Bị loại ngay, bất kể điểm: thiếu giấy phép, giống tác phẩm có sẵn, có logo thật, có địa danh thật, file không mở được.

## 9. Kỹ thuật

- **Máy:** CPU, không GPU. Blender `bpy` 5.3.1, render bằng Cycles CPU có khử nhiễu. Không dựa vào EEVEE.
- **Đơn vị:** mét. Trục Z hướng lên, mặt trước nhìn về -Y. Gốc tọa độ ở giữa đáy, chạm đất.
- **Tên:** object và vật liệu dùng tiền tố mã, không dấu. Ví dụ `MAY-001_cabin`, `VL-004_son_cam`.
- **Nhân bản:** dùng chung dữ liệu lưới. Áp modifier vào lưới mẫu trước khi sao chép, nếu không RAM tăng rất nhanh.
- **Xe thành robot:** lập bảng khớp gồm trục, góc đầu, góc cuối, thứ tự. Kiểm tra 24 khung giữa hai dạng, không tấm thép nào xuyên qua nhau.
- **Mô phỏng khói, nước, sập:** chạy độ phân giải thấp trước, lưu bộ nhớ đệm, ghi thời gian và dung lượng.
- **Chớp sáng:** tối đa 3 lần mỗi giây để an toàn cho người xem.
- **Âm thanh:** WAV 48 kHz 24 bit, đỉnh không quá -3 dBFS.
- **Đo thật:** ghi thời gian render mỗi khung, RAM đỉnh, dung lượng. Không ước lượng rồi ghi như số đo.

Nếu có sẵn các skill sau thì dùng, không viết lại từ đầu:

| Loại | Skill |
|---|---|
| Xe, bối cảnh, đạo cụ | `world3d-blender-builder` |
| Sinh vật | Tự viết khuôn bằng Blender `bpy`, tham khảo phần bộ xương của `natural-character-motion` |
| Nhân vật (chỉnh theo mục 2.2) | `realistic-human-3d`, `character-consistency`, `facial-expression-director`, `natural-character-motion` |
| Máy quay, render | `camera-path-3d`, `cinematic-render-pipeline` |
| Tiếng động, nhạc | `horror-sound-design`, `horror-music-composer` (chỉ lấy phần tổng hợp âm thanh, đổi sang chất hành động) |
| Giọng nói | `vieneu-tts`, `emotional-voice-acting` |
| Thoại giận, gấp gáp | `cong-cu/soat/vieneu_rust.py` |
| Soát góc quay trước và sau khi quay | `cong-cu/soat/`: diễn xuất, liên tục, nhận diện nhân vật |

Không có skill thì dùng thẳng Blender, FFmpeg, OpenCV, NumPy theo cùng tiêu chuẩn.

GitHub Actions: mỗi tác vụ tối đa 6 giờ. Trước khi render nhiều trên đó, đọc điều khoản sử dụng hiện hành và số phút miễn phí còn lại, báo cho chủ dự án.

## 10. Báo cáo và điểm dừng

Sau mỗi đợt, gửi chủ dự án đúng 3 thứ:

1. Một ảnh tổng hợp, mỗi ô có mã và tên món, chữ đủ to để xem trên điện thoại. Âm thanh thì gửi một file nghe thử nối các món.
2. Ba dòng: số món đạt, số món lỗi, món cần quyết định.
3. Một câu hỏi: duyệt để làm tiếp hay sửa món nào.

Trong vòng V1, gửi báo cáo từng đợt rồi làm tiếp ngay, không chờ trả lời. Phiên sắp hết thì ghi `checkpoint.md`, commit, và nhắc chủ dự án dán câu `Tiếp tục V1 từ chỗ đang dở cho tới khi đủ 698 món.`

**Phải dừng và hỏi khi:** tốn tiền, dùng giấy phép khác CC0, đổi thiết kế Trâu Sắt hoặc vai chính sau khi đã duyệt, xóa món đã đạt, đăng bất cứ thứ gì lên YouTube.

**Không cần hỏi:** chọn seed, số mặt lưới, cách viết script, thứ tự trong lô, sửa lỗi kỹ thuật.

`bao-cao/checkpoint.md` luôn có: đợt và cấp đang làm, lô đang làm, mã vừa xong, mã đang lỗi, việc kế tiếp. Phiên mới đọc file này trước tiên.

## 11. Xong một món là khi

- [ ] Đúng yêu cầu trong Excel, đủ file ở đúng thư mục
- [ ] Đã xem hoặc nghe bản thử, điểm QA đạt ngưỡng
- [ ] Script chạy lại với cùng seed cho cùng kết quả
- [ ] Có nguồn và giấy phép
- [ ] `status.json` đã ghi, đã commit
- [ ] Agent điều phối đã cập nhật Excel
