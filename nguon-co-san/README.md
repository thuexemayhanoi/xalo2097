# Nguồn có sẵn: lấy từ các repo khác của chủ dự án

Mục đích: làm nhanh bản V1 cho 640 món. Tra mã trong `bang-dung-lai.csv`, lấy file, sửa theo cột "Cần sửa", rồi giao vào `tai-san/`. Không giao thẳng file trong thư mục này.

| Thư mục | Có gì | Lấy từ | Quyền dùng |
|---|---|---|---|
| `glb/`, `anh/`, `bang-xem-thu.jpg` | 40 mô hình đã đổi sang GLB, đơn vị mét, đáy chạm đất, có ảnh xem thử | `xaythenao3d`, `bian-daiduong` | Mô hình dựng bằng code của chủ dự án; three.js là MIT |
| `trau-sat-gara/` | Cảnh Trâu Sắt trong gara: `canh1.blend`, script dựng, khói, tia lửa, âm thanh | Clip thử ngày 22/12/2026 | Tự dựng |
| `am-thanh/` | `hsfx.py` tạo tiếng động, `hmusic.py` tạo nhạc, `ocean_audio.py` tiếng dưới nước | Skill âm thanh của chủ dự án, `bian-daiduong` | Âm thanh sinh bằng thuật toán, không dùng bản ghi |
| `nhac/` | 7 bài tạm để dựng thử | `video-youtube` | Tạo bằng ACE-Step (MIT). Kênh khác đang dùng, nên phim thật phải có bài riêng |
| `nguoi-va-giong/` | Dựng nền người MPFB, đạo diễn giọng VieNeu | `video-youtube`, `ai-film-production-studio` | Xem `voice_director/LICENSES.md` |
| `xaythenao3d/`, `bian-daiduong/` | Mã three.js gốc để tạo thêm biến thể | hai repo cùng tên | Như dòng đầu |

Mặt trước: xe, tàu và người quay về -Y sau khi nhập vào Blender. Kiểm lại từng món trước khi giao.

## Lệnh

```sh
npm install                 # một lần, chỉ cần khi tạo GLB mới
node chuyen.mjs             # tạo lại cả 40 GLB; thêm tên để làm một món: node chuyen.mjs xe_ben
python xem.py glb anh       # chụp xem thử bằng bpy
python bang.py              # ghép ảnh tổng hợp

python am-thanh/hsfx.py render --type wind --dur 6 --space outdoor -o gio.wav
python am-thanh/hmusic.py render --type drone --dur 30 --key D -o nen.wav
cd trau-sat-gara && python scene.py --save      # dựng lại canh1.blend
```

Thêm biến thể: sửa tham số trong `danh-sach.mjs` (chiều dài tàu, số nhịp cầu, mật độ phố, seed).

## Phải sửa trước khi dùng

- Mô hình cũ có màu tươi và khối trơn, chưa hợp phong cách mục 2 của `AGENTS.md`. Thay vật liệu bằng bộ `VL`.
- `tram_vu_tru` phỏng theo trạm có thật, phải xếp lại mô-đun.
- `hsfx.py` xuất đỉnh -1 dBFS, phải hạ xuống -3 dBFS.
- Tuyệt đối không lấy nhân vật chính, logo, nhạc hiệu của kênh khác.
