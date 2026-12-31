# Đọc thoại có cảm xúc và công cụ soát lỗi

Chép ngày 31/12/2026 từ repo `youtube-phimtruong` của chủ dự án (commit `1803cf13`), chủ dự án duyệt. Chạy CPU, không tốn phí. Mã thoát: 0 đạt, 1 có lỗi phải sửa, 2 gọi sai.

| Tệp | Làm gì |
|---|---|
| `vieneu_rust.py` | Đọc thoại **giận** (`gian`) và **gấp gáp** (`gap_gap`) |
| `acting_check.py` | Bắt cảnh diễn chỉ ghi "buồn, giận" mà không ghi mắt, hơi thở, tay |
| `continuity_check.py` | Bắt nhảy trục, đổi áo, đổi bên đèn, đạo cụ tự lành giữa hai góc liền nhau |
| `identity_lock.py` | Khóa mô tả nhân vật, so màu da và tóc giữa ảnh chuẩn và khung quay. Chỉ đo màu, mặt vẫn phải tự xem |
| `thu.py` | Tự thử ba công cụ soát bằng dữ liệu đúng và dữ liệu cố ý sai |

```sh
python3 cong-cu/soat/vieneu_rust.py setup                    # một lần mỗi máy, khoảng 425 MB vào ~/.cache/xalo2097, không vào git
python3 cong-cu/soat/vieneu_rust.py lines cau.json --out ra  # cau.json: [{"id","text","voice","emotion","strength"}]
python3 cong-cu/soat/acting_check.py goc.json                # goc.json: {"shots":[{"id","action","cast","dur_s","size"}]}
python3 cong-cu/soat/continuity_check.py goc.json --scenes canh.json   # thêm scene, axis, screen_dir, key_light, costumes, props
python3 cong-cu/soat/identity_lock.py lock so.json           # rồi: verify so.json | compare chuan.jpg khung.jpg --ref-box x,y,w,h --box x,y,w,h
python3 cong-cu/soat/thu.py
```

Mẫu dữ liệu đầy đủ nằm trong `thu.py`.

## Luật dùng giọng cảm xúc

- Chỉ dùng `gian` và `gap_gap`, `strength` 0,7 trở xuống. Các cảm xúc khác chưa đạt bên repo gốc, chưa dùng cho phim.
- Hai bộ đọc nghe hơi khác nhau dù cùng tên giọng. Chỉ thay từng câu cần cảm xúc, nghe cạnh câu trước và câu sau rồi mới dùng.
- Mỗi câu chạy `cong-cu/quay/nghe_lai.py` để kiểm chữ. Sai chữ thì đổi `seed`. Thoại không có tên MC, theo mục 6.1 của `AGENTS.md`.
- Không dùng 8 giọng mà script chặn, vì không rõ nguồn. Không nhân bản giọng người thật.

- **Chủ dự án duyệt** dùng `gian` và `gap_gap` cho các câu căng thẳng của Khải (GIONG-001) trong phim 1, sau khi được gửi file nghe thử. Chưa thay câu nào trong `phim/phim-01/thoai/`: thay khi có lệnh "Quay phim 1", nhớ dán dòng ghi công.

## Đã thử 31/12/2026

Sáu câu của Khải (giọng Thiện Minh) trong phim 1, mỗi câu ba kiểu, 18 bản đọc hết 10 giây. Máy đo và máy nghe, **chưa có người nghe**. File nghe: `bao-cao/v2/giong-cam-xuc-thu.mp3`, bốn câu 06-02, 07-03, 09-02, 09-03, mỗi câu theo thứ tự bản đang dùng, giận, gấp gáp.

| Kiểu | Cao hơn bản thường cùng bộ đọc | Máy nghe đúng chữ |
|---|---|---|
| `gian` | 3,2 đến 6,8 nửa cung, cả 6 câu | 5/6, câu "Hai ngày." quá ngắn nên máy nghe lầm ở cả bốn bản |
| `gap_gap` | 2,1 đến 5,3 nửa cung ở 5 câu, 1 câu gần như không đổi | Nghe lầm từ ở 02-07, 09-02, 09-03: phải đổi `seed` hoặc nghe lại trước khi dùng |

Câu 09-03 kiểu `gian` lên tới 6,8 nửa cung: thử `strength` thấp hơn nếu nghe không còn giống Khải.

## Nguồn, giấy phép, ghi công

- Công cụ soát: mã tự viết của chủ dự án; ý tưởng tham khảo từ director-agent (MIT, SHIFT-R) và design-production-assets (MIT).
- Bộ đọc: [VieNeu-TTS-Rust](https://github.com/vuisme/VieNeu-TTS-Rust) 0.2.8, Apache-2.0. Script ghim phiên bản và kiểm SHA-256.
- Hướng cảm xúc dựa trên dữ liệu [ViSEC](https://huggingface.co/datasets/hustep-lab/ViSEC), CC-BY 4.0; tác giả bộ đọc lấy qua bản chép `Dennis290/ViSEC`. Chủ dự án cho phép ngày 31/12/2026, với điều kiện ghi công.

**Bắt buộc dán vào mô tả video có dùng giọng này:**

> Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo) và VieNeu-TTS-Rust (vuisme), Apache-2.0. Hướng cảm xúc giọng nói tính từ bộ dữ liệu ViSEC (Pham Viet Thanh và cộng sự, HuSTeP Lab, ICASSP 2024), CC BY 4.0, đã biến đổi: https://huggingface.co/datasets/hustep-lab/ViSEC (giấy phép: https://creativecommons.org/licenses/by/4.0/).

Bật thêm nhãn nội dung tổng hợp của YouTube.
