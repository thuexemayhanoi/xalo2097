# V3 phim 01 | Phiếu kiểm shader và tia hàn
Mọi file mới nằm trong thư mục `v3` của từng mã. Đây là bản trình chấm, không phải chứng nhận V3. Máy render Blender 4.3.2/Cycles CPU, hai luồng, OIDN. Không dùng file mua ngoài, không dựng phim hoặc xuất clip.

| Mã | Minh chứng chấm | Nút chỉnh |
|---|---|---|
| VL-004 | Quả cầu và phiến ở 0,20 m: cam bạc màu giữ làm màu nhận diện; mép tróc để lộ lớp lót; vết cọ và gỉ thể hiện khác nhau | V3_Oxi_hoa, V3_Do_sau_vet_xuoc, V3_Mep_troc |
| VL-054 | Quả cầu và phiến ở 0,20 m: vi lỗ không đều, dầu bắt đèn, bụi ngoài vệt dầu | V3_Vi_lo_da, V3_Dau, V3_Bui |
| VL-057 | Quả cầu và phiến ở 0,20 m: gân kính đồng tâm, vết trầy, ánh vàng ấm | V3_Cuong_do_den, V3_Van_kinh, V3_Do_tray, V3_Kelvin |
| KX-001 | Hai ảnh riêng (mạnh/nhẹ) (xem độ phân giải trong status.json), ảnh RGBA tách nền, cache từng khung 120 khung/24 fps, dấu tia nảy và đèn phản ứng | V3_Cuong_do_tia |

## Dựng lại
```sh
blender -b -t 2 --python-exit-code 1 --python cong-cu/v3/look_macro_v3.py -- VL-004 VL-054 VL-057
blender -b -t 2 --python-exit-code 1 --python cong-cu/v3/look_spark_v3.py
blender -b -t 1 --python-exit-code 1 --python cong-cu/v3/look_den_kiem_dimmer.py   # hai ảnh đèn, cùng ánh sáng nền
blender -b -t 1 --python-exit-code 1 --python cong-cu/v3/look_kx_tinh_hd.py        # một ảnh tĩnh KX 1280×720
python cong-cu/v3/look_kiem_ky_thuat.py
```

Shader giữ lại biến thể sạch/bẩn ở datablock V2 trong bản sao V3 và thêm mạng chi tiết có thể chỉnh. Hình, tỷ lệ và tên các object gốc của vật liệu không đổi. Camera chứng cứ nằm đúng 0,20 m từ tâm vùng mẫu. PNG macro nguyên độ phân giải là bằng chứng; preview 640×360 thu từ bản đó. Lượt ưu tiên hoàn tất ảnh 640×360; khung 1280×720 chỉ xuất khi đủ máy (đặt XALO_LOOK_WIDTH=1280 và XALO_LOOK_HEIGHT=720). Đối với KX, cache JSONL chỉ ghi hạt hữu hiệu tại từng khung và giữ tọa độ Blender theo mét. Tệp .blend giữ rig đủ 5 giây và lớp FX_RGBA. Phiếu chuẩn yêu cầu clip 5 giây để chấm hoàn chỉnh KX, nhưng lần này không xuất video, vì vậy vẫn để đợi QA.
