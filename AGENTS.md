# AGENTS.md: dựng kho tài sản 55 phim xe tận thế

Tài liệu này dành cho agent (Codex, Claude Code hoặc tương đương). Nhiệm vụ: dựng 640 món trong `Kho-tai-san-55-phim.xlsx` theo từng đợt, bản thô trước, nâng cấp dần sau.

## 0. Câu lệnh bắt đầu

Chủ dự án chỉ cần dán một trong các câu sau:

- `Đọc AGENTS.md, làm đợt 1, cấp V1.`
- `Tiếp tục từ chỗ đang dở.`
- `Nâng các món của phim số 1 lên V2.`
- `Báo cáo tiến độ, không dựng gì.`

Chủ dự án không phải lập trình viên. Trả lời bằng tiếng Việt, ngắn, không dán log. Tự quyết các chi tiết kỹ thuật.

## 1. Luật cứng

1. **Không tốn tiền.** Không API trả phí, không thuê GPU, không mua tài sản khi chưa được duyệt.
2. **Giấy phép thương mại.** Chỉ dùng đồ tự làm hoặc CC0. Loại khác phải hỏi trước. Ghi nguồn và giấy phép từng món.
3. **Nguyên bản.** Không sao chép robot, xe, nhân vật, nhạc hay cốt truyện có sẵn. Không logo, không nhãn hiệu thật, không nhái giọng hay mặt người thật.
4. **Thế giới hư cấu.** Bối cảnh là Thành Phố Số 9, năm 2097. Không dùng địa danh Việt Nam, Hà Nội hay nơi có thật. Chữ trong cảnh viết tiếng Việt.
5. **Không ma, không zombie, không máu me.**
6. **Không ghi đè việc cũ.** Kho `xalo2097` chỉ dành cho kênh này, làm ngay ở thư mục gốc. Không đưa file sang kho của kênh khác.
7. **Không báo Đạt khi chưa xem.** Phải mở ảnh, nghe file hoặc đo bằng công cụ rồi mới chấm điểm.
8. **Không đưa mật khẩu, token, khóa API** vào file, log hay commit.

## 2. Phong cách chung

- **Stylized Cinematic Sci-Fi 3D (Industrial Semi-Realism)**: 3D điện ảnh khoa học viễn tưởng bán tả thực, lấy chất công nghiệp hoen gỉ và vật liệu có cảm giác thật làm nền; cách điệu có kiểm soát về silhouette, màu, ánh sáng và diễn xuất để có bản sắc riêng, giảm cảm giác máy móc ở nhân vật. Không làm hoạt hình hài hước, low-poly lộ mặt, bề mặt bóng như đồ chơi hoặc mô phỏng phong cách độc quyền của phim khác.
- **Trâu Sắt:** cam bạc màu, vá thép, hai đèn pha tròn vàng ấm. Ở mọi dạng, cabin 1998 và cặp đèn phải nhận ra được.
- **Máy của Điều Phối:** trắng, nhẵn, ánh xanh lạnh, không có chỗ cho người.
- **Màu theo mùa:** 1 xám thép và cam; 2 trắng xanh và đèn vàng; 3 đỏ gạch và vàng cháy; 4 xanh rêu và gỉ sắt; 5 đen sâu và ánh bạc.
- Vết gỉ, bẩn, xước phải có lý do: nước chảy xuống, tay chạm nhiều, chỗ cọ sát.

### 2.1. Chỉ đạo mỹ thuật và đạo diễn hình ảnh cho 55 phim

- **Art direction:** thế giới tương lai hậu tận thế Thành Phố Số 9 (2097), xe cơ giới, robot, kiến trúc công nghiệp và công nghệ hư cấu có chức năng, kết cấu hợp lý, quy mô hoành tráng. Hình khối dễ nhận ra trên màn hình nhỏ, bố cục có một chủ thể rõ, dùng tương phản nóng/lạnh và lớp tiền–trung–hậu cảnh. Giữ nguyên nhận diện Trâu Sắt, Máy của Điều Phối, bảng màu theo mùa và toàn bộ quy tắc thế giới ở mục 1–2.
- **Nhân vật người:** tỷ lệ bán chân thực, nét mặt nguyên bản, biểu cảm mắt, chớp mắt, đầu và vai tự nhiên, chuyển trọng tâm, phản ứng hành động có nguyên nhân; tránh mặt đơ, chuyển động trượt chân, biểu cảm quá đà hoặc nhái người thật. Robot có chuyển động cơ khí riêng; nhất quán thiết kế nhân vật giữa các tập và góc máy.
- **Vật liệu:** PBR có kiểm soát (thép, sơn, gỉ, kính, cao su, bụi, bê tông); mảng màu và chi tiết lớn rõ trước, texture xước/bẩn hợp lý theo sử dụng, không phủ nhiễu lên toàn bộ cảnh. Duy trì silhouette và tỷ lệ đã duyệt; không đổi nhân vật, kiểu xe hoặc cốt truyện chỉ để bổ sung hiệu ứng.
- **Ánh sáng điện ảnh:** key/fill/rim có động cơ, bóng tiếp xúc, chiếu sáng từ nguồn trong cảnh, sương và volumetric nhẹ khi cần, ánh đèn công nghiệp xanh lạnh đối lập vàng cam, bloom vừa đủ, tone mapping giữ chi tiết vùng tối/sáng. Hạn chế nhấp nháy và khói che hành động.
- **Camera và dựng:** toàn cảnh định vị, trung cảnh hành động, cận cảnh phản ứng, góc thấp tôn quy mô xe/robot, dolly/tracking/orbit mượt. Chuyển cảnh theo diễn tiến câu chuyện; không rung máy hoặc lạm dụng slow motion, flare, zoom. Chữ trong cảnh và phụ đề tiếng Việt đọc được trên điện thoại. Âm thanh động cơ, kim loại, không gian và nhạc đồng bộ hành động; không lấn lời thoại.
- **CPU-first:** tiếp tục Blender/Cycles CPU theo mục 9; dùng instancing, LOD, kitbash bằng tài sản tự dựng/CC0, texture atlas, cache và render shot có checkpoint. Đo thời gian mỗi khung, RAM đỉnh, chất lượng thật; không thêm API trả phí hoặc yêu cầu GPU. Tối ưu nghệ thuật bằng ánh sáng, bố cục và chuyển động trước khi tăng số polygon hay mẫu render.
- **Thử phong cách:** khi đến bước nâng V2 phim số 1, dựng clip thử nguyên bản 30 giây có ít nhất một toàn cảnh Thành Phố Số 9, một cảnh Trâu Sắt, một cảnh chuyển động/cận chi tiết hoặc biểu cảm phù hợp kịch bản. Xem toàn clip, kiểm ảnh đầu/giữa/cuối, đo bằng FFprobe và kiểm decode; kiểm khung 16:9 và khả năng xem trên điện thoại. Chấm theo thang 100 điểm hiện hữu: V1 ≥70 chỉ là bản thô; V2 ≥85 đủ chất lượng phim; V3 ≥92 cho cận cảnh theo Excel. Không tự hạ chuẩn hoặc chấm đạt khi chưa có bằng chứng. Báo thêm điểm thành phần camera/ánh sáng/diễn xuất và giới hạn hiệu suất; phiên QA V2/V3 độc lập theo mục 8.
- **Phạm vi hiện tại:** đây là hướng dẫn mỹ thuật để dùng khi dự án đi đến checkpoint thích hợp, không phải lệnh render ngay, không thay Master Matrix 640 mã, không dựng lại tài sản đã đạt, không đổi thứ tự 7 đợt, không đăng YouTube hoặc phát sinh phí. Tiếp tục quy trình V1 → duyệt → V2 phim số 1 → V3 khi cần; chỉ nhân rộng phong cách sau khi mẫu đạt QA và chủ dự án duyệt.

## 3. Thư mục

```
xalo2097/
  AGENTS.md
  Kho-tai-san-55-phim.xlsx      # danh sách gốc, chỉ agent điều phối được sửa
  cong-cu/                      # script dùng chung: render xem thử, đo, ghép ảnh
  tai-san/
    MAY/ CANH/ NGUOI/ DAOCU/ VL/ KX/ SFX/ NHAC/ GIONG/
      <mã>-<tên>/               # đúng cột "Thư mục giao"
        <mã>.py                 # script sinh ra món, có seed
        <mã>.blend | *.wav
        preview.png | preview.mp4
        status.json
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
| V1 | Bản thô, đúng dáng và tỷ lệ, để dựng thử phim | 70 |
| V2 | Dùng trong phim đăng YouTube | 85 |
| V3 | Cận cảnh, chỉ cho món cột V3 không ghi `Không cần` | 92 |

- Thông số từng loại ở trang **Tiêu chuẩn** của file Excel.
- **V1 không được xuất hiện trong phim đăng YouTube.**
- Nâng cấp bằng cách sửa script cũ. Giữ nguyên mã, tên object, gốc tọa độ và tỷ lệ để cảnh đã dựng không bị vỡ.
- Trước khi nâng cấp, commit bản đang đạt để có thể quay lại.

## 5. Thứ tự làm

1. Làm theo cột **Đợt**, từ 1 đến 7. Xong V1 của đợt 1 thì dừng để duyệt.
2. Trong một đợt, làm theo thứ tự: `VL` → `MAY` → `CANH` → `NGUOI` → `DAOCU` → `KX` → `SFX` → `NHAC` → `GIONG`.
3. Món có cột **Phụ thuộc** chỉ bắt đầu khi món kia đã Đạt cùng cấp. `MAY-001` (Trâu Sắt dạng gốc) làm trước mọi dạng Trâu Sắt khác.
4. Sau khi duyệt V1 đợt 1, nâng đúng các món của **phim số 1** lên V2 rồi làm phim đó trước. Không nâng cả 640 món cùng lúc.

## 6. Vòng lặp cho một món

1. Đọc dòng của món trong Excel: yêu cầu, phim dùng, phụ thuộc, thư mục giao.
2. Kiểm tra `status.json`. Đã Đạt ở cấp đang làm thì bỏ qua.
3. Tìm món cùng nhóm đã đạt để dùng lại bộ phận và vật liệu.
4. Viết script có seed, dựng món, lưu file.
5. Tạo bản xem thử: ảnh 640×360, nền xám trung tính, cùng một bộ đèn cho mọi món. Âm thanh thì xuất WAV và ảnh phổ.
6. Tự mở bản xem thử và chấm theo mục 8. Dưới ngưỡng thì sửa, tối đa 3 lần.
7. Sau 3 lần vẫn không đạt: ghi `Lỗi`, nêu lý do, chuyển sang món khác. Không làm kẹt cả đợt.
8. Ghi `status.json`.

## 7. Chạy hàng loạt

- Chia đợt thành **lô 10 món cùng loại**. Mỗi lô một nhánh hoặc một phiên.
- **Một agent điều phối:** chia lô, gộp kết quả, cập nhật Excel. Các agent dựng **không** mở Excel để ghi, chỉ ghi `status.json`. Làm vậy vì hai agent cùng sửa một file Excel sẽ làm mất dữ liệu của nhau.
- Mỗi mã chỉ giao cho một agent. Ghi mã đang làm vào `bao-cao/checkpoint.md` trước khi bắt đầu.
- Dùng khuôn chung trước khi nhân bản: một khung xe tải cho 12 xe Chim Én, một bộ mô-đun phố, một bộ thùng hàng, một bộ sinh tiếng động cơ.
- Chạy song song theo RAM, không theo số lõi. Mỗi tiến trình Blender dành ít nhất 3 GB.
- Xong một lô thì commit: `tai-san: đợt 1 lô 03, MAY-021..MAY-030, V1`.
- Khi cập nhật Excel bằng `openpyxl`: chỉ ghi các cột V1, V2, V3, Điểm QA, Nguồn và giấy phép, Ghi chú. Không mở bằng `data_only=True` rồi lưu, vì sẽ mất hết công thức.

## 8. Chấm điểm QA (100 điểm)

| Tiêu chí | Hình ảnh | Âm thanh |
|---|---|---|
| Nhận ra ngay là món gì | 20 | 25 |
| Tỷ lệ, dáng, chuyển động đúng | 20 | 20 (thời lượng, nhịp) |
| Vật liệu, chi tiết | 20 | 20 (độ dày, không giả) |
| Hợp phong cách chung và món cùng nhóm | 15 | 15 |
| Kỹ thuật: gốc tọa độ, tên, giới hạn, không lỗi lưới | 15 | 10 (không vỡ tiếng, vòng lặp liền) |
| Đủ file giao, nguồn, giấy phép | 10 | 10 |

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
| Nhân vật | `realistic-human-3d`, `character-consistency`, `facial-expression-director`, `natural-character-motion` |
| Máy quay, render | `camera-path-3d`, `cinematic-render-pipeline` |
| Tiếng động, nhạc | `horror-sound-design`, `horror-music-composer` (chỉ lấy phần tổng hợp âm thanh, đổi sang chất hành động) |
| Giọng nói | `vieneu-tts`, `emotional-voice-acting` |

Không có skill thì dùng thẳng Blender, FFmpeg, OpenCV, NumPy theo cùng tiêu chuẩn.

GitHub Actions: mỗi tác vụ tối đa 6 giờ. Trước khi render nhiều trên đó, đọc điều khoản sử dụng hiện hành và số phút miễn phí còn lại, báo cho chủ dự án.

## 10. Báo cáo và điểm dừng

Sau mỗi đợt, gửi chủ dự án đúng 3 thứ:

1. Một ảnh tổng hợp, mỗi ô có mã và tên món, chữ đủ to để xem trên điện thoại. Âm thanh thì gửi một file nghe thử nối các món.
2. Ba dòng: số món đạt, số món lỗi, món cần quyết định.
3. Một câu hỏi: duyệt để làm tiếp hay sửa món nào.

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
