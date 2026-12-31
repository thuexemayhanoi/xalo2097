# Checkpoint phim 1 (31/12/2026): TẠM DỪNG

- Chủ dự án bảo ngừng ngày 31/12/2026. Hàng đợi đã tắt. Chỉ quay tiếp khi chủ dự án bảo.
- Đã có 20 trên 103 góc trong `phim/phim-01/goc/`: 01a đến 01f, 02a đến 02g, 03a đến 03d, 03f, 03g, 04a. Trong đó 01c và 02a phải quay lại.
- Chưa xem hình: 02e, 03a, 03b, 03c, 03d, 03f, 03g, 04a.
- Dở dang khi dừng: 03e, 03h, 04b. Trước khi chạy lại phải xóa tệp `dung` trong thư mục tạm của hàng đợi.

- Lệnh của chủ dự án: "Quay phim 1". 103 tờ khai ở `phim/phim-01/to-khai/`, sinh từ `khai.py` và `rieng.py`, đã xem phác đủ.
- Hàng đợi: `python3 cong-cu/quay/quay_phim.py <blender 4.3.2> phim/phim-01 <thư mục tạm> --song 3 --luong 2 --day`. Ngắt lúc nào chạy lại lệnh đó là quay tiếp; góc nào đổi tờ khai thì tự quay lại. Góc xong ở `phim/phim-01/goc/`, số đo thời gian ở `goc/so.json`.
- Đã đo: 13 góc đầu mất 3 giờ 40 phút khi chạy 3 góc song song trên 4 nhân.
- Phải quay lại: 01c (thêm ghế thấp, tự quay lại vì tờ khai đổi); 02a (mép hình nhòe vì máy quay sát động cơ, nay `chon_moc.py` thêm khung mốc: xóa `goc/02a.mp4` rồi chạy lại hàng đợi).
- Sau khi đủ 103 góc: ghép bằng `cong-cu/quay/ghep_phim.py` với `to-khai/ghep.json` và `to-khai/phu-de.json`, đo tiếng và hình, chấm độc lập từ 70, gửi chủ dự án. Mô tả video phải có dòng ghi công trong `phim/phim-01/NGUON.md`.

# Checkpoint làm phim (25/12/2026)

- Kịch bản V1: 55/55, 0 lỗi theo `cong-cu/kich_ban/kiem.py`, kết phim khớp cốt truyện đã duyệt; tổng 2122 phút dự kiến. Chưa có người đọc độc lập trọn bộ.
- `Ma-tran-lam-phim.xlsx`: tiến độ, 55 phim, từng cảnh, chống lặp. Cập nhật bằng `cong-cu/kich_ban/ma_tran.py`, trạng thái đã ghi được giữ.
- Cách quay nhanh ở `cong-cu/quay/`: `xep.py` xếp cảnh theo tờ khai, `moc.py` render khung mốc và vị trí bề mặt, `lop.py` lớp vật động và bóng, `chieu.py` chiếu màu, `ghep.py` ghép tiếng, `quay.sh` chạy trọn một cảnh. Đo ở gara 1280x720: quay thường 113 giây một khung, vị trí bề mặt 2,1 giây một khung.
- Clip thử phong cách phim 1, bản 2: chấm độc lập 73/100, đạt V2 (bản 1: 65). Tệp `phim/phim-01/clip-thu/clip-thu-ban-2.mp4`, nguồn ở `NGUON.md` cùng thư mục. Chủ dự án duyệt phong cách và giọng Khải ngày 25/12/2026.
- Phải sửa khi quay thật: Khải cứng (diễn xuất 4,5/10), vệt đèn trên đường tắt đột ngột ở 12,5 giây, kính lái trắng bệch 15,8 đến 17,0 giây, cảnh 5 thiếu Trâu Sắt, đường trong cabin đứng yên.
- Chủ dự án chốt 25/12/2026: mỗi phim 10 đến 12 phút, không có card NVIDIA, dựng bằng CPU.
- Lời thoại phim 1: `phim/phim-01/loi-thoai.md`, 108 câu, dùng đủ. Góc quay: `phim/phim-01/goc-quay.md`, 103 góc, 10 phút 50 giây, 61 góc động; kiểm bằng `cong-cu/quay/kiem_goc.py`.
- Đĩa: bản đồ vị trí tạm khoảng 3 đến 4 GB một cảnh 4 giây; `quay.sh` tự xóa khi đủ khung và dừng khi còn dưới 6 GB.
- Không dùng GitHub Actions để render phim: điều khoản chỉ cho việc phần mềm.
- Chờ quyết hoặc sửa: giọng GIONG-009 và GIONG-013 ghi nữ trong khi nhân vật dựng nam; GIONG-020; GIONG-008; chưa có âm thanh điệu huýt sáo bốn câu của cha; các mục "Món còn thiếu" cuối mỗi kịch bản.

# Checkpoint V1

- Đợt 1/7. Lô 01 đang làm: VL-001, 002, 004, 010, 011, 012, 013, 017, 019, 021.
- Xác minh mốc 381f90c: chưa có checkpoint hoặc tài sản đã đạt; Excel 640 dòng Chưa làm.
- Đã tra bảng dùng lại; ưu tiên tái sử dụng các hàm vật liệu của gara.

- Đợt 1 / V1, lô vật liệu 1: kiểm xong VL-001, VL-002, VL-004, VL-010, VL-011, VL-012, VL-013, VL-017, VL-019, VL-021. Đạt lũy kế 10/640. Lỗi lô: không.
- Kế tiếp: VL-023,VL-030,VL-031,VL-034,VL-046,VL-049,VL-050,VL-051,VL-053,VL-054.

- Đợt 1 / V1, lô vật liệu 2: kiểm xong VL-023, VL-030, VL-031, VL-034, VL-046, VL-049, VL-050, VL-051, VL-053, VL-054. Đạt lũy kế 19/640. Lỗi lô: VL-054.
- Kế tiếp: VL-055,VL-057,VL-060.

- Đợt 1 / V1, lô vật liệu 3: kiểm xong VL-055, VL-057, VL-060. Đạt lũy kế 22/640. Lỗi lô: không.
- Kế tiếp: MAY-001, MAY-002 (MAY-001 trước).

- Đợt 1 / V1, lô 04 xe: MAY-001 và MAY-002 đã Đạt. Lũy kế 24/640 Đạt, VL-054 Lỗi.
- Kế tiếp: CANH-001, CANH-004, CANH-009.

- Đợt 1 / V1, lô 05: CANH-001, CANH-004, CANH-009. Lũy kế 27/640 đạt, 1 lỗi; lỗi trong lô: không.
- Kế tiếp: NGUOI-001, NGUOI-021, NGUOI-022.

- Đợt 1 / V1, lô 06: NGUOI-001, NGUOI-021, NGUOI-022. Lũy kế 27/640 đạt, 4 lỗi; lỗi trong lô: NGUOI-001, NGUOI-021, NGUOI-022.
- Kế tiếp: DAOCU-001..DAOCU-010.

- Đợt 1 / V1, lô 07: DAOCU-001, DAOCU-002, DAOCU-003, DAOCU-004, DAOCU-005, DAOCU-006, DAOCU-007, DAOCU-008, DAOCU-009, DAOCU-010. Lũy kế 37/640 đạt, 4 lỗi; lỗi trong lô: không.
- Kế tiếp: DAOCU-011..DAOCU-020.

- Đợt 1 / V1, lô 08: DAOCU-011, DAOCU-012, DAOCU-013, DAOCU-014, DAOCU-015, DAOCU-016, DAOCU-017, DAOCU-018, DAOCU-019, DAOCU-020. Lũy kế 46/640 đạt, 5 lỗi; lỗi trong lô: DAOCU-019.
- Kế tiếp: DAOCU-021, 022, 023, 024, 025, 026, 027, 030, 031, 033.

- Đợt 1 / V1, lô 09: DAOCU-021, DAOCU-022, DAOCU-023, DAOCU-024, DAOCU-025, DAOCU-026, DAOCU-027, DAOCU-030, DAOCU-031, DAOCU-033. Lũy kế 56/640 đạt, 5 lỗi; lỗi trong lô: không.
- Kế tiếp: DAOCU-034, 035, 036, 037, 038, 041, 043, 044, 045, 046.

- Đợt 1 / V1, lô 10: DAOCU-034, DAOCU-035, DAOCU-036, DAOCU-037, DAOCU-038, DAOCU-041, DAOCU-043, DAOCU-044, DAOCU-045, DAOCU-046. Lũy kế 66/640 đạt, 5 lỗi; lỗi trong lô: không.
- Kế tiếp: DAOCU-047, 048, 052, 122.

- Đợt 1 / V1, lô 11: DAOCU-047, DAOCU-048, DAOCU-052, DAOCU-122. Lũy kế 70/640 đạt, 5 lỗi; lỗi trong lô: không.
- Kế tiếp: KX-001, KX-002, KX-003, KX-005.

- Đợt 1 / V1, lô 12: KX-001, KX-002, KX-003, KX-005. Lũy kế 74/640 đạt, 5 lỗi; lỗi trong lô: không.
- Kế tiếp: SFX-001, 002, 003, 004, 006, 007, 008, 009, 028, 029.

- Đợt 1 / V1, lô 13: 10 SFX, 28 biến thể WAV. Lũy kế 84/640 đạt, 5 lỗi.
- Kế tiếp: SFX-056..SFX-065, trước khi sang các nhóm khác.

- Đợt 1 / V1, lô 14: 10 SFX, 27 biến thể WAV. Lũy kế 94/640 đạt, 5 lỗi.
- Kế tiếp: SFX-066, 067, 068, 069, 070, 071, 072, 077, 078, 079, trước khi sang các nhóm khác.

- Đợt 1 / V1, lô 15: 10 SFX, 27 biến thể WAV. Lũy kế 104/640 đạt, 5 lỗi.
- Kế tiếp: SFX-082..SFX-116, trước khi sang các nhóm khác.

## V2 phim 01 — chỉ nâng tài sản (22/12/2026)
- Tổng Thống duyệt V2 và xác nhận **chưa làm phim**. Không dựng phim, không dựng clip, không đăng YouTube. Bản xem thử theo tài sản là ảnh tĩnh hoặc âm thanh rời.
- Lấy danh mục từ Excel V1 đã giao. Có 134 mã dùng cho phim 01, gồm mã dùng chung. `bao-cao/v2-phim-01/ma-tran.json` phân biệt nguồn có thể mở từ nhánh GitHub và nguồn còn thiếu; không thay dữ liệu V1.
- Dùng nhánh riêng `v2-phim-01`, đầu vào V1 từ GitHub `7f05e90`; V1 đầy đủ `69ec483` chưa có trên GitHub và bản làm việc trước không còn xuất hiện trên máy. Không đồng nhất hai mốc. Kết quả mới nằm trong `v2/` của từng tài sản.
- Thứ tự: vật liệu trước, sau đó xe chủ chốt, cảnh và nhân vật. Chỉ ghi Đạt khi có QA độc lập đạt ít nhất 85; các món đang dựng không làm thay đổi trạng thái V1.

- Đợt 1/7 · V1 · lô 16: VL-054 đã QA 40. Lô theo loại, chỉ còn ít mục ở loại này. Lũy kế 105/698 Đạt; 4 lỗi; 593 chưa Đạt (gồm lỗi).
- Kế tiếp: MAY-076, rồi NGUOI-001 (từ bản khai-v2). Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 1/7 · V1 · lô 17: MAY-076 đã QA 40. Lô theo loại, chỉ còn ít mục ở loại này. Lũy kế 106/698 Đạt; 4 lỗi; 592 chưa Đạt (gồm lỗi).
- Kế tiếp: NGUOI-001 từ bản khai-v2, sau đó NGUOI-021 và NGUOI-022. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 1/7 · V1 · lô 18: NGUOI-001 đã QA 40. Lô theo loại, chỉ còn ít mục ở loại này. Lũy kế 107/698 Đạt; 3 lỗi; 591 chưa Đạt (gồm lỗi).
- Kế tiếp: NGUOI-021 và NGUOI-022 (lỗi cũ, xem bảng dùng lại và dựng bản nhẹ); rồi DAOCU-019. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 1/7 · V1 · lô 19: NGUOI-021 đã QA 40. Lô theo loại, chỉ còn ít mục ở loại này. Lũy kế 108/698 Đạt; 2 lỗi; 590 chưa Đạt (gồm lỗi).
- Kế tiếp: Xác minh 2 mã dân nền. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 1/7 · V1 · lô 19: NGUOI-022 đã QA 40. Lô theo loại, chỉ còn ít mục ở loại này. Lũy kế 109/698 Đạt; 1 lỗi; 589 chưa Đạt (gồm lỗi).
- Kế tiếp: DAOCU-019, KX-026, vào nhóm SFX. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 1/7 · V1 · lô 20: DAOCU-019 đã QA 40. Lô theo loại, chỉ còn ít mục ở loại này. Lũy kế 110/698 Đạt; 0 lỗi; 588 chưa Đạt (gồm lỗi).
- Kế tiếp: KX-026, rồi lô SFX-082..116. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 1/7 · V1 · lô 21: KX-026 đã QA 40. Lô theo loại, chỉ còn ít mục ở loại này. Lũy kế 111/698 Đạt; 0 lỗi; 587 chưa Đạt (gồm lỗi).
- Kế tiếp: SFX-082, 090, 094, 106, 107, 110, 113, 114, 115, 116; tái dùng khuôn am_gara, kiểm WAV và ảnh phổ. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 1/7 · V1 · lô 22: SFX-082, SFX-090, SFX-094, SFX-106, SFX-107, SFX-110, SFX-113, SFX-114, SFX-115, SFX-116; kiểm WAV và ảnh phổ. 121/698 Đạt; 0 lỗi; 577 chưa đạt.
- Kế tiếp: SFX-117, 118, 122, 154, 155, 208, 212; dùng am_gara cho 117–155; hai mã mới cần âm động đất và tàu mẹ hư cấu. Sau đó nhạc, giọng. Chưa viết kịch bản tới khi đủ 698 món.

### Cách nối phiên
- Lấy HEAD mới nhất của cả `main` và `lam-v1`; không dựa vào kho tạm. Ưu tiên clone nông và sparse checkout vì repo có nhiều file âm thanh. Nếu nhánh đã push nhưng chưa gộp, xác minh QA và merge bản đó trước khi dựng lại.
- Với mỗi lô đã QA: giữ nguyên dòng đã Đạt; chỉ ghi cột trạng thái, điểm QA, nguồn/giấy phép trong Excel, không dùng data_only. Mốc 698 mã của workbook mới thay các mốc 640 trong phần lịch sử. Kiểm lại commit và các tệp giao trên GitHub.
- Chạy Blender CPU, máy hiện dùng 4.3.2; bản Blender này không có OIDN tích hợp. Giá trị thời gian và RAM là số đo ở bản build dùng thật. Không đánh đồng Đạt V1 với Đạt V2/V3, không lấy ảnh V1 để đăng phim.

- Đợt 1/7 · V1 · lô 23: SFX-117, SFX-118, SFX-122, SFX-154, SFX-155, SFX-208, SFX-212 đã QA. Lũy kế 128/698 Đạt; 0 lỗi; 570 chưa Đạt.
- Kế tiếp: NHAC-001, 002, 009, 014, 015, 034, 035, 038, 039; 035 phụ thuộc 001. Chưa viết kịch bản tới khi kho đạt đủ 698.

- Đợt 1/7 · V1 · lô 24: NHAC-001, NHAC-002, NHAC-009, NHAC-014, NHAC-015, NHAC-034, NHAC-038, NHAC-039 đã QA. Lũy kế 136/698 Đạt; 0 lỗi; 562 chưa Đạt.
- Kế tiếp: NHAC-035, sau đó GIONG-001. Chưa viết kịch bản tới khi kho đạt đủ 698.

- Đợt 1/7 · V1 · lô 25: NHAC-035 đã QA. Lũy kế 137/698 Đạt; 0 lỗi; 561 chưa Đạt.
- Kế tiếp: GIONG-001; sau đó đợt 2 khi đợt 1 hoàn tất. Chưa viết kịch bản tới khi kho đạt đủ 698.

- Đợt 1/7 · V1 · lô 26: GIONG-001 đã kiểm đủ 10 WAV. V1 tham chiếu; tên riêng cần nghe/chỉnh ở V2. **Chốt đợt 1: 138/138 Đạt V1.** Tổng 138/698, 0 lỗi, 560 còn lại.
- Kế tiếp đợt 2, lô VL: VL-005, 006, 007, 015, 018, 020, 022, 024, 025, 026. Chưa viết kịch bản đến khi đủ 698.

- Đợt 2/7 · V1 · lô 27: VL-005, VL-006, VL-007, VL-015, VL-018, VL-020, VL-022, VL-024, VL-025, VL-026, QA 40. Tổng 148/698 Đạt; 0 lỗi; còn 550.
- Kế tiếp: VL-028, 029, 032, 033, 043, 052, 058. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 28: VL-028, VL-029, VL-032, VL-033, VL-043, VL-052, VL-058, QA 40. Tổng 155/698 Đạt; 0 lỗi; còn 543.
- Kế tiếp: MAY-004, 018, 021, 022, 024, 048, 054, 078. MAY-004 dùng đúng cabin và đèn MAY-001 đã Đạt; tra bang-dung-lai.csv cho 018, 021, 022. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 29: MAY-004, MAY-018, MAY-021, MAY-022, MAY-024, MAY-048, MAY-054, MAY-078, đã QA 40. Lũy kế 163/698 Đạt, 0 lỗi, 535 chưa Đạt.
- Kế tiếp: SV-002 (cặp khủng long ăn cỏ), sau đó CANH-002, 006, 013. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 30: SV-002, đã QA 40. Lũy kế 164/698 Đạt, 0 lỗi, 534 chưa Đạt.
- Kế tiếp: CANH-002, CANH-006, CANH-013. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 31: CANH-002, CANH-006, CANH-013, đã QA 40. Lũy kế 167/698 Đạt, 0 lỗi, 531 chưa Đạt.
- Kế tiếp: nhóm NGUOI đợt 2; dùng nguồn được phép và thống nhất V1 trước đạo cụ. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 32: NGUOI-002, NGUOI-003, NGUOI-007, NGUOI-011, NGUOI-025, đã QA 40. Lũy kế 172/698 Đạt, 0 lỗi, 526 chưa Đạt.
- Kế tiếp: nhóm DAOCU đợt 2, chia lô 10. Tra nguồn có sẵn và cột Phụ thuộc. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 33: DAOCU-028, DAOCU-039, DAOCU-049, DAOCU-051, DAOCU-053, DAOCU-055, DAOCU-056, DAOCU-057, DAOCU-059, DAOCU-060, đã QA 40. Lũy kế 182/698 Đạt, 0 lỗi, 516 chưa Đạt.
- Kế tiếp: DAOCU-061, 062, 063, 073, 075, 076, 077, 078, 079, 080. Tiếp tục đối chiếu bảng Phụ thuộc trước khi dựng. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 34: DAOCU-061, DAOCU-062, DAOCU-063, DAOCU-073, DAOCU-075, DAOCU-076, DAOCU-077, DAOCU-078, DAOCU-079, DAOCU-080, đã QA 40. Lũy kế 192/698 Đạt, 0 lỗi, 506 chưa Đạt.
- Kế tiếp: DAOCU-081, 082, 083, 084, 085, 086, 087, 088, 091, 093 (093 dùng lại dong_xe_con.glb). Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 35: DAOCU-081, DAOCU-082, DAOCU-083, DAOCU-084, DAOCU-085, DAOCU-086, DAOCU-087, DAOCU-088, DAOCU-091, DAOCU-093, đã QA 40. Lũy kế 202/698 Đạt, 0 lỗi, 496 chưa Đạt.
- Kế tiếp: DAOCU-094, 095, 096, 097, 098, 099, 100, 101, 107, 108. Tra nguồn sẵn và Phụ thuộc; tham khảo thùng trong CANH-002 cho hai container. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 36: DAOCU-094, DAOCU-095, DAOCU-096, DAOCU-097, DAOCU-098, DAOCU-099, DAOCU-100, DAOCU-101, DAOCU-107, DAOCU-108, đã QA 40. Lũy kế 212/698 Đạt, 0 lỗi, 486 chưa Đạt.
- Kế tiếp: DAOCU-109, 110, 111, 112, 113, 114, 116, 117, 118, 119. Sáu món vùng tuyết phải có lớp băng bật/tắt. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 37: DAOCU-109, DAOCU-110, DAOCU-111, DAOCU-112, DAOCU-113, DAOCU-114, DAOCU-116, DAOCU-117, DAOCU-118, DAOCU-119, đã QA 40. Lũy kế 222/698 Đạt, 0 lỗi, 476 chưa Đạt.
- Kế tiếp: DAOCU-120, 121, 123, 124, 125, 142, sáu đạo cụ cuối của đợt 2. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 38: DAOCU-120, DAOCU-121, DAOCU-123, DAOCU-124, DAOCU-125, DAOCU-142, đã QA 40. Lũy kế 228/698 Đạt, 0 lỗi, 470 chưa Đạt.
- Kế tiếp: KX-004, 006, 007, 011, 015, 016, 027. Thử được chuyển động, hiệu ứng chỉ là hình ảnh hư cấu. Chưa viết kịch bản đến khi đủ 698 món.

- Đợt 2/7 · V1 · lô 39: KX-004, KX-006, KX-007, KX-011, KX-015, KX-016, KX-027 đã QA 40; 235/698 Đạt, 0 lỗi, 463 chưa Đạt.
- Kế tiếp: SFX-005, 013, 014, 015, 018, 024, 030, 080, 101, 105. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 2/7 · V1 · lô 40: SFX-005, SFX-013, SFX-014, SFX-015, SFX-018, SFX-024, SFX-030, SFX-080, SFX-101, SFX-105 đã QA 40; 245/698 Đạt, 0 lỗi, 453 chưa Đạt.
- Kế tiếp: SFX-120, 123, 125, 126, 127, 128, 129, 130, 135, 136. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 2/7 · V1 · lô 41: SFX-120, SFX-123, SFX-125, SFX-126, SFX-127, SFX-128, SFX-129, SFX-130, SFX-135, SFX-136 đã QA 40; 255/698 Đạt, 0 lỗi, 443 chưa Đạt.
- Kế tiếp: SFX-137, 138, 139, 156, 157, 158, 160, 164, 191. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 2/7 · V1 · lô 42: SFX-137, SFX-138, SFX-139, SFX-156, SFX-157, SFX-158, SFX-160, SFX-164, SFX-191 đã QA 40; 264/698 Đạt, 0 lỗi, 434 chưa Đạt.
- Kế tiếp: NHAC-003, 007, 010, 017, 020, 028, 029, tiếp theo là nhóm GIONG đợt 2. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 2/7 · V1 · lô 43: NHAC-003, NHAC-007, NHAC-010, NHAC-017, NHAC-020, NHAC-028, NHAC-029 đã QA 40, bảy bản nhạc tự tổng hợp không dùng bản thu; 271/698 Đạt, 0 lỗi, 427 chưa Đạt.
- Kế tiếp: GIONG-002, 003, 005, 006, 011. Dùng preset Việt và không nhái giọng thật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 2/7 · V1 · lô 44: GIONG-002, GIONG-003, GIONG-006 đã QA 40; chờ sửa GIONG-005, GIONG-011, 274/698 Đạt, 2 lỗi, 424 chưa Đạt. Đợt 2: 136/138 Đạt.
- Giọng: VieNeu-TTS 3.8.7, tokenizers 0.22.2, ONNX CPU offline. ASR chỉ hỗ trợ QA V1, không thay người nghe trước V2.
- Tiếp tục đợt 3: VL-003, 009, 014, 027, 059. Theo mục 6, các lỗi đã sửa một lần vẫn chưa đạt được ghi riêng, quay lại sau vòng làm đủ mã. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 45: VL-003, VL-009, VL-014, VL-027, VL-059, QA 40. Tổng 279/698 Đạt; 2 lỗi; còn 419.
- Kế tiếp: lô MAY-003, 009, 010, 011, 012, 013, 014, 015, 016, 017; kiểm phụ thuộc MAY-003 dùng MAY-001. GIONG-005/011 đợi xử lý sau vòng đầu. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 46: MAY-003, MAY-009, MAY-010, MAY-011, MAY-012, MAY-013, MAY-014, MAY-015, MAY-016, MAY-017 QA 40; 289/698 Đạt, 2 lỗi, 409 chưa Đạt.
- Kế tiếp các mã MAY đợt 3 trong Excel; ưu tiên lô cùng loại. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 47: MAY-019, MAY-020, MAY-023, MAY-025, MAY-027, MAY-049, MAY-050, MAY-051, MAY-077, MAY-079 QA 40; 299/698 Đạt, 2 lỗi, 399 chưa Đạt.
- Kế tiếp MAY-080, 081 đợt 3 theo Excel, chỉ tạo hình hư cấu không chức năng thực. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 48: MAY-080, MAY-081 QA 40; 301/698 Đạt, 2 lỗi, 397 chưa Đạt.
- Kế tiếp CANH-003, 005, 007, 008 theo Excel và phụ thuộc CANH-001. Đạo cụ và cảnh chỉ phục vụ phim hư cấu. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 49: CANH-003, CANH-005 QA 40; CANH-007 và CANH-008 chưa đạt do mảnh lưới xuyên sàn. 303/698 Đạt, 4 lỗi, 395 chưa Đạt.
- Kế tiếp NGUOI-008, 014, 015, 016, 023, 024, 029 đợt 3. Không dùng mặt người thật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 50: NGUOI-008, NGUOI-014, NGUOI-015, NGUOI-016, NGUOI-023, NGUOI-024, NGUOI-029 QA 40; 310/698 Đạt, 4 lỗi, 388 chưa Đạt.
- Kế tiếp nhóm DAOCU đợt 3: 032, 040, 050, 065, 066, 069, 070, 072, 089, 090. Các đạo cụ tín hiệu chỉ là hình tĩnh hư cấu và phi chức năng. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 51: DAOCU-032, DAOCU-040, DAOCU-050, DAOCU-065, DAOCU-066, DAOCU-069, DAOCU-070, DAOCU-072, DAOCU-089, DAOCU-090 QA 40; 320/698 Đạt, 4 lỗi, 378 chưa Đạt.
- Kế tiếp DAOCU-092, 136, 137, 138, 140, 141, 143. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 52: DAOCU-092, DAOCU-136, DAOCU-137, DAOCU-138, DAOCU-140, DAOCU-141, DAOCU-143 QA 40; 327/698 Đạt, 4 lỗi, 371 chưa Đạt.
- Kế tiếp Đến nhóm KX đợt 3; dựng hiệu ứng điện ảnh hư cấu, không mô phỏng cách gây hại. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 53: KX-008, KX-009, KX-010, KX-012, KX-013, KX-014, KX-019, KX-022, KX-023, KX-025 QA 40; 337/698 Đạt, 4 lỗi, 361 chưa Đạt.
- Kế tiếp KX-032, KX-034. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 54: KX-032 QA 40; KX-034 chưa đạt do dấu cháy bị tấm minh họa che; 338/698 Đạt, 5 lỗi, 360 chưa Đạt.
- Kế tiếp Nhóm SFX đợt 3 theo Excel; hiệu ứng âm thanh chỉ là tổng hợp nghệ thuật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 55: SFX-010, SFX-011, SFX-012, SFX-016, SFX-017, SFX-031, SFX-032, SFX-033, SFX-036, SFX-037 đã QA 40; 348/698 Đạt, 5 lỗi, 350 chưa Đạt.
- Kế tiếp: SFX-038, 039, 042, 043, 045, 052, 053, 055, 073, 074. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 56: SFX-038, SFX-039, SFX-042, SFX-043, SFX-045, SFX-052, SFX-053, SFX-055, SFX-073, SFX-074 đã QA 40; 358/698 Đạt, 5 lỗi, 340 chưa Đạt.
- Kế tiếp: SFX-075, 091, 092, 095, 096, 108, 109, 111, 119, 124. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 57: SFX-075, SFX-091, SFX-092, SFX-095, SFX-096, SFX-108, SFX-109, SFX-111, SFX-119, SFX-124 đã QA 40; 368/698 Đạt, 5 lỗi, 330 chưa Đạt.
- Kế tiếp: SFX-131, 132, 133, 134, 143, 144, 145, 146, 147, 148; chỉ tổng hợp âm thanh hư cấu. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 58: SFX-131, SFX-132, SFX-133, SFX-134, SFX-143, SFX-144, SFX-145, SFX-146, SFX-147, SFX-148 đã QA 40; 378/698 Đạt, 5 lỗi, 320 chưa Đạt.
- Kế tiếp: SFX-149, 150, 151, 152, 163, 165, 166, 167, 168, 169. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 59: SFX-149, SFX-150, SFX-151, SFX-152, SFX-163, SFX-165, SFX-166, SFX-167, SFX-168, SFX-169 đã QA 40; 388/698 Đạt, 5 lỗi, 310 chưa Đạt.
- Kế tiếp: SFX-170, 171, 172, 175, 201, 202, 213. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 60: SFX-170, SFX-171, SFX-172, SFX-175, SFX-201, SFX-202, SFX-213 đã QA 40; 395/698 Đạt, 5 lỗi, 303 chưa Đạt.
- Kế tiếp: Nhóm NHAC đợt 3 theo Excel, chỉ tự tổng hợp và không dùng bản thu ngoài. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 61: NHAC-004, NHAC-006, NHAC-008, NHAC-016, NHAC-026, NHAC-027, NHAC-032, NHAC-036 đã QA 40, tám bản nhạc tự tổng hợp không dùng bản thu; 403/698 Đạt, 5 lỗi, 295 chưa Đạt.
- Kế tiếp: GIONG-014, 015, 016, 022. Dùng preset Việt và không nhái giọng thật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 3/7 · V1 · lô 62: GIONG-014, GIONG-015, GIONG-016, GIONG-022 đã QA 40; chờ sửa không có, 407/698 Đạt, 5 lỗi, 291 chưa Đạt. Đợt 3: 133/136 Đạt.
- Giọng: VieNeu-TTS 3.8.7, tokenizers 0.22.2, ONNX CPU offline. ASR chỉ hỗ trợ QA V1, không thay người nghe trước V2.
- Tiếp tục đợt 4: VL-008, 035, 036, 037, 038. Theo mục 6, các lỗi đã sửa một lần vẫn chưa đạt được ghi riêng, quay lại sau vòng làm đủ mã. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 63: VL-008, VL-035, VL-036, VL-037, VL-038, QA 40. Tổng 412/698 Đạt; 5 lỗi; còn 286.
- Kế tiếp: lô MAY-005, 052, 053, 055, 056, 057; kiểm phụ thuộc MAY-005 dùng MAY-001. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 64: MAY-005, MAY-055, MAY-056 QA 40; 415/698 Đạt, 5 lỗi, 283 chưa Đạt.
- Kế tiếp SV-001, 003, 004, 005: động vật hư cấu và bối cảnh thường, sau đó CANH đợt 4. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 4/7 · V1 · lô 64: MAY-052, MAY-053, MAY-057 giữ Lỗi sau lần sửa; tổng 415/698 Đạt, 8 lỗi, 283 chưa Đạt.
  - MAY-052: Sau lần căn lại khung, lưới mẫu vẫn cắt mặt sàn khoảng 0,115 m; không giao bản dựng thử.
  - MAY-053: Sau lần căn lại đáy, lưới xe ủi vẫn xuống dưới mặt sàn khoảng 0,470 m; không giao bản dựng thử.
  - MAY-057: Đã đưa đầu khoan về đường kính 4 m nhưng sau khi mở lại, đáy vẫn xuyên sàn khoảng 0,577 m; không giao bản dựng thử.
- Kế tiếp xử lý SV-001, 003, 004, 005 đợt 4 theo Excel. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 65: SV-004, SV-005 QA 40; 417/698 Đạt, 8 lỗi, 281 chưa Đạt.
- Kế tiếp CANH-010, 011, 012, 014, 015, 016, 017, 018, 043 đợt 4; tận dụng khối bối cảnh nội bộ. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 4/7 · V1 · lô 65: SV-001, SV-003 giữ Lỗi sau lần sửa; tổng 417/698 Đạt, 10 lỗi, 281 chưa Đạt.
  - SV-001: Đủ hình bầy và kích thước, nhưng sau lần chỉnh phần đầu và thân vẫn mềm tròn như thú bông, chưa hợp phong cách mục 2.2.
  - SV-003: Đúng chiều dài và có khớp, nhưng đầu và thân vẫn giống búp bê ghép khối tròn sau lần sửa; chưa đạt ngôn ngữ sinh vật bán chân thực.
- Kế tiếp xử lý CANH-010, 011, 012, 014, 015, 016, 017, 018, 043 đợt 4. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 66: CANH-010, CANH-012, CANH-014, CANH-015, CANH-016, CANH-017, CANH-018, CANH-043 QA 40; 425/698 Đạt, 10 lỗi, 273 chưa Đạt.
- Kế tiếp NGUOI-005, 006, 018, 031 đợt 4. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 4/7 · V1 · lô 66: CANH-011 giữ Lỗi sau lần sửa; tổng 425/698 Đạt, 11 lỗi, 273 chưa Đạt.
  - CANH-011: Mặt đường đèo ghép từng tấm bị giao lớp và hiện sọc đen như bậc thang sau lần sửa bố cục. Chưa đạt hình đọc được liên tục ở 640×360.
- Kế tiếp xử lý NGUOI-005, 006, 018, 031 đợt 4. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 67: NGUOI-005, NGUOI-006, NGUOI-018, NGUOI-031 QA 40; 429/698 Đạt, 11 lỗi, 269 chưa Đạt.
- Kế tiếp nhóm DAOCU đợt 4: 029, 042, 064, 071, 074, 115, 132, 134, 139, 151. Các đạo cụ tín hiệu chỉ là hình tĩnh hư cấu và phi chức năng. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 68: DAOCU-029, DAOCU-042, DAOCU-064, DAOCU-071, DAOCU-074, DAOCU-115, DAOCU-132, DAOCU-134, DAOCU-139, DAOCU-151 QA 40; 439/698 Đạt, 11 lỗi, 259 chưa Đạt.
- Kế tiếp KX-028 và KX-029, diễn họa thiên nhiên hư cấu. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 69: KX-028, KX-029 QA 40; 441/698 Đạt, 11 lỗi, 257 chưa Đạt.
- Kế tiếp SFX-021, 025, 027, 040, 041, 054, 076, 083, 084, 085 đợt 4. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 70: SFX-021, SFX-025, SFX-027, SFX-040, SFX-041, SFX-054, SFX-076, SFX-083, SFX-084, SFX-085 đã QA 40; 451/698 Đạt, 11 lỗi, 247 chưa Đạt.
- Kế tiếp: SFX-086, 087, 102, 153, 159, 203, 204, 209, 210 đợt 4. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 71: SFX-086, SFX-087, SFX-102, SFX-153, SFX-159, SFX-203, SFX-204, SFX-209, SFX-210 đã QA 40; 460/698 Đạt, 11 lỗi, 238 chưa Đạt.
- Kế tiếp: NHAC-018, 019, 021, 022, 023, 024, 025, 030, 031, 041 đợt 4, sáng tác gốc. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 72: NHAC-018, NHAC-019, NHAC-021, NHAC-022, NHAC-023, NHAC-024, NHAC-025, NHAC-030, NHAC-031, NHAC-041 đã QA 40, bản nhạc tự tổng hợp không dùng bản thu; 470/698 Đạt, 11 lỗi, 228 chưa Đạt.
- Kế tiếp: NHAC-042: bản lớn và bản dịu cho con non. Dùng preset Việt và không nhái giọng thật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 73: NHAC-042 đã QA 40, bản nhạc tự tổng hợp không dùng bản thu; 471/698 Đạt, 11 lỗi, 227 chưa Đạt.
- Kế tiếp: GIONG-007, 008, 018, 020; giọng tổng hợp, không mẫu người thật. Dùng preset Việt và không nhái giọng thật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 4/7 · V1 · lô 74: GIONG-007, GIONG-008, GIONG-018, GIONG-020 đã QA 40; chờ sửa không có, 475/698 Đạt, 11 lỗi, 223 chưa Đạt. Đợt 4: 68/74 Đạt.
- Giọng: VieNeu-TTS 3.8.7, tokenizers 0.22.2, ONNX CPU offline. ASR chỉ hỗ trợ QA V1, không thay người nghe trước V2.
- Tiếp tục đợt 5: VL-016, 039, 040, 041, 042. Theo mục 6, các lỗi đã sửa một lần vẫn chưa đạt được ghi riêng, quay lại sau vòng làm đủ mã. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 75: VL-016, VL-039, VL-040, VL-041, VL-042, QA 40. Tổng 480/698 Đạt; 11 lỗi; còn 218.
- Kế tiếp: lô MAY-006, 026, 028, 029, 030, 031, 032, 058, 059, 060. Kiểm phụ thuộc MAY-006 dùng MAY-001. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 76: MAY-006, MAY-026, MAY-028, MAY-029, MAY-030, MAY-058, MAY-059, MAY-060 QA 40; 488/698 Đạt, 11 lỗi, 210 chưa Đạt.
- Kế tiếp MAY-061, 062, 082, rồi sinh vật đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 5/7 · V1 · lô 76: MAY-031, MAY-032 giữ Lỗi sau lần sửa; tổng 488/698 Đạt, 13 lỗi, 210 chưa Đạt.
  - MAY-031: Đủ ba bánh nhưng sau lần chỉnh mảnh tay nắm phía đuôi vẫn nổi tách thân trong hình 640×360. Không giao bản thử.
  - MAY-032: Thân xe trắng đúng hướng, nhưng mui khí động vẫn thấy khe hở tách khỏi thân sau lần chỉnh. Không giao bản thử.
- Kế tiếp xử lý MAY-061, 062, 082 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 77: MAY-061, MAY-062, MAY-082 QA 40; 491/698 Đạt, 13 lỗi, 207 chưa Đạt.
- Kế tiếp SV-006, 007, 008 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 78: SV-006, SV-007, SV-008 QA 40; 494/698 Đạt, 13 lỗi, 204 chưa Đạt.
- Kế tiếp CANH-019, 020, 021, 022, 023, 024, 025 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 79: CANH-020, CANH-021, CANH-022, CANH-023, CANH-024, CANH-025 QA 40; 500/698 Đạt, 13 lỗi, 198 chưa Đạt.
- Kế tiếp NGUOI-012, 013, 017, 026, 028 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 5/7 · V1 · lô 79: CANH-019 giữ Lỗi sau lần sửa; tổng 500/698 Đạt, 14 lỗi, 198 chưa Đạt.
  - CANH-019: Xa lộ và địa hình đều đọc được, nhưng xác tàu vẫn giống khối hộp, không đọc rõ mũi và xương tàu sau một lần sửa. Chưa giao bản dựng thử.
- Kế tiếp xử lý NGUOI-012, 013, 017, 026, 028 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 80: NGUOI-012, NGUOI-013, NGUOI-017, NGUOI-026, NGUOI-028 QA 40; 505/698 Đạt, 14 lỗi, 193 chưa Đạt.
- Kế tiếp nhóm DAOCU đợt 5: 054, 058, 067, 068. Các đạo cụ tín hiệu chỉ là hình tĩnh hư cấu và phi chức năng. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 81: DAOCU-054, DAOCU-058, DAOCU-067, DAOCU-068 QA 40; 509/698 Đạt, 14 lỗi, 189 chưa Đạt.
- Kế tiếp KX-017, KX-018, KX-020 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 82: KX-017, KX-018, KX-020 QA 40; 512/698 Đạt, 14 lỗi, 186 chưa Đạt.
- Kế tiếp SFX-019, 022, 023, 026, 035, 044, 048, 050, 081, 088 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 83: SFX-019, SFX-022, SFX-023, SFX-026, SFX-035, SFX-044, SFX-048, SFX-050, SFX-081, SFX-088 đã QA 40; 522/698 Đạt, 14 lỗi, 176 chưa Đạt.
- Kế tiếp: SFX-089, 097, 098, 103, 112, 140, 141, 161, 162, 173 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 84: SFX-089, SFX-097, SFX-098, SFX-103, SFX-112, SFX-140, SFX-141, SFX-161, SFX-162, SFX-173 đã QA 40; 532/698 Đạt, 14 lỗi, 166 chưa Đạt.
- Kế tiếp: SFX-174, 205, 207, 214 đợt 5. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 85: SFX-174, SFX-205, SFX-207, SFX-214 đã QA 40; 536/698 Đạt, 14 lỗi, 162 chưa Đạt.
- Kế tiếp: NHAC-011 và NHAC-040, chỉ sáng tác gốc. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 86: NHAC-011, NHAC-040 đã QA 40, bản nhạc tự tổng hợp không dùng bản thu; 538/698 Đạt, 14 lỗi, 160 chưa Đạt.
- Kế tiếp: GIONG-012, 013, 017, 019 đợt 5. Dùng preset Việt và không nhái giọng thật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 5/7 · V1 · lô 87: GIONG-012, GIONG-013, GIONG-017, GIONG-019 đã QA 40; chờ sửa không có, 542/698 Đạt, 14 lỗi, 156 chưa Đạt. Đợt 5: 67/70 Đạt.
- Giọng: VieNeu-TTS 3.8.7, tokenizers 0.22.2, ONNX CPU offline. ASR chỉ hỗ trợ QA V1, không thay người nghe trước V2.
- Tiếp tục đợt 6: VL-044, 045, 047. Theo mục 6, các lỗi đã sửa một lần vẫn chưa đạt được ghi riêng, quay lại sau vòng làm đủ mã. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 88: VL-044, VL-045, VL-047, QA 40. Tổng 545/698 Đạt; 14 lỗi; còn 153.
- Kế tiếp: lô MAY-033, 034, 035, 036, 037, 038, 039, 040, 046, 047 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 89: MAY-033, MAY-034, MAY-035, MAY-036, MAY-037, MAY-038, MAY-039, MAY-040, MAY-046, MAY-047 QA 40; 555/698 Đạt, 14 lỗi, 143 chưa Đạt.
- Kế tiếp MAY-063, 064, 065, 066, 067, 068, 069, 070, 071 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 90: MAY-063, MAY-064, MAY-066, MAY-067, MAY-068, MAY-070, MAY-071 QA 40; 562/698 Đạt, 14 lỗi, 136 chưa Đạt.
- Kế tiếp SV-009 và SV-010 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 6/7 · V1 · lô 90: MAY-065, MAY-069 giữ Lỗi sau lần sửa; tổng 562/698 Đạt, 16 lỗi, 136 chưa Đạt.
  - MAY-065: Đã mở bản chỉnh tỷ lệ và làm lại lớp màu; bánh cuối vẫn nằm ngoài phần thân, còn khe nối nhìn rõ ở ảnh 640×360. Không đưa bản nháp vào kho, sẽ sửa sau vòng đầu.
  - MAY-069: Kích thước 120 m và khớp đã qua kiểm kỹ thuật. Sau lần sửa, xem cả mặt trước và sau: các mảng lưng vẫn đọc như ba lô ghép khối, chưa nhận ra rõ đất và cây phủ kiểu Robot Núi. Không giao bản nháp.
- Kế tiếp: SV-009 và SV-010 đợt 6. Sau lượt đầu mới quay lại các lỗi. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 91: SV-009, SV-010 QA 40; 564/698 Đạt, 16 lỗi, 134 chưa Đạt.
- Kế tiếp CANH-026, 027, 028, 029, 030, 031, 032, 033, 034, 035 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 92: CANH-026, CANH-027, CANH-029, CANH-030, CANH-031, CANH-032, CANH-033, CANH-034, CANH-035 QA 40; 573/698 Đạt, 16 lỗi, 125 chưa Đạt.
- Kế tiếp CANH-044 rừng cây ngoài hành tinh. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 6/7 · V1 · lô 92: CANH-028 giữ Lỗi sau lần sửa; tổng 573/698 Đạt, 17 lỗi, 125 chưa Đạt.
  - CANH-028: Mặt êm và mặt động có khóa chuyển được, nhưng sau lần sửa lớp sóng động vẫn xuyên mặt đế khoảng 0,193 m; ở ảnh 640×360 thấy các khoảng xám cắt mặt nước. Không giao bản nháp, xét lại sau vòng đầu.
- Kế tiếp: CANH-044 rừng ngoài hành tinh đợt 6. Sau lượt đầu mới quay lại các lỗi. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 93: CANH-044 QA 40; 574/698 Đạt, 17 lỗi, 124 chưa Đạt.
- Kế tiếp NGUOI-009,010,019,020,027,030 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 94: NGUOI-009, NGUOI-010, NGUOI-019, NGUOI-020, NGUOI-027, NGUOI-030 QA 40; 580/698 Đạt, 17 lỗi, 118 chưa Đạt.
- Kế tiếp nhóm DAOCU đợt 6: 102, 103, 104, 105, 106, 128, 129, 130, 131, 133. Các đạo cụ tín hiệu chỉ là hình tĩnh hư cấu và phi chức năng. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 95: DAOCU-102, DAOCU-103, DAOCU-104, DAOCU-105, DAOCU-106, DAOCU-128, DAOCU-129, DAOCU-130, DAOCU-133 QA 40; 589/698 Đạt, 17 lỗi, 109 chưa Đạt.
- Kế tiếp DAOCU-135 và DAOCU-152 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 6/7 · V1 · lô 95: DAOCU-131 giữ Lỗi sau lần sửa; tổng 589/698 Đạt, 18 lỗi, 109 chưa Đạt.
  - DAOCU-131: Bản sửa đã đúng dáng giấy mỏng và chữ Việt, nhưng góc 640×360 thấy vé còn lơ lửng khỏi mép đỡ. Không bàn giao bản nháp, kiểm lại bằng ảnh và Blender sau lượt đầu.
- Kế tiếp: DAOCU-135 và DAOCU-152 đợt 6. Tạo hình tượng trưng, không tái tạo vũ khí. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 96: DAOCU-135, DAOCU-152 QA 40; 591/698 Đạt, 18 lỗi, 107 chưa Đạt.
- Kế tiếp KX-021 và KX-030, hiệu ứng nước hư cấu. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 97: KX-021, KX-030 QA 40; 593/698 Đạt, 18 lỗi, 105 chưa Đạt.
- Kế tiếp Nhóm SFX đợt 6 theo thứ tự workbook. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 98: SFX-020, SFX-046, SFX-047, SFX-049, SFX-093, SFX-099, SFX-100, SFX-104, SFX-142, SFX-176 đã QA 40; 603/698 Đạt, 18 lỗi, 95 chưa Đạt.
- Kế tiếp: SFX-177, 178, 179, 180, 181, 182, 183, 184, 185, 186 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 99: SFX-177, SFX-178, SFX-179, SFX-180, SFX-181, SFX-182, SFX-183, SFX-184, SFX-185, SFX-186 đã QA 40; 613/698 Đạt, 18 lỗi, 85 chưa Đạt.
- Kế tiếp: SFX-187, 188, 189, 190, 192, 193, 194, 195, 206, 211 đợt 6. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 100: SFX-187, SFX-188, SFX-189, SFX-190, SFX-192, SFX-193, SFX-194, SFX-195, SFX-206, SFX-211 đã QA 40; 623/698 Đạt, 18 lỗi, 75 chưa Đạt.
- Kế tiếp: NHAC-012 và NHAC-033, chỉ sáng tác gốc. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 101: NHAC-012, NHAC-033 đã QA 40, bản nhạc tự tổng hợp không dùng bản thu; 625/698 Đạt, 18 lỗi, 73 chưa Đạt.
- Kế tiếp: GIONG-009 và GIONG-010 đợt 6. Dùng preset Việt và không nhái giọng thật. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 6/7 · V1 · lô 102: GIONG-009, GIONG-010 đã QA 40; chờ sửa không có, 627/698 Đạt, 18 lỗi, 71 chưa Đạt. Đợt 6: 85/89 Đạt.
- Giọng: VieNeu-TTS 3.8.7, tokenizers 0.22.2, ONNX CPU offline. ASR chỉ hỗ trợ QA V1, không thay người nghe trước V2.
- Tiếp tục đợt 7: VL-048 và VL-056. Theo mục 6, các lỗi đã sửa một lần vẫn chưa đạt được ghi riêng, quay lại sau vòng làm đủ mã. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 103: VL-056, QA 40. Tổng 628/698 Đạt; 18 lỗi; còn 70.
- Kế tiếp: lô MAY-007, 008, 041, 042, 043, 044, 045, 072, 073, 074 đợt 7. Chưa viết kịch bản khi chưa đủ 698.

- Bổ sung đợt 7/7 · V1 · lô 103: VL-048 giữ Lỗi sau lần sửa; tổng 628/698 Đạt, 19 lỗi, 70 chưa Đạt.
  - VL-048: Đã xem hai phiên bản, shader thủ tục mở được và có tấm thử 50 m. Sau lần chỉnh ảnh vẫn giống lớp nền nứt vảy hơn đất xám hạt mịn của Mặt Trăng. Chưa giao bản nháp; sẽ sửa ở vòng xử lý lỗi.
- Kế tiếp: nhóm MAY đợt 7 theo Excel. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 104: MAY-007, MAY-008, MAY-041, MAY-042, MAY-043, MAY-044, MAY-045, MAY-072, MAY-073, MAY-074 QA 40; 638/698 Đạt, 19 lỗi, 60 chưa Đạt.
- Kế tiếp MAY-075 và 083 đợt 7, chỉ tạo hình hư cấu. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 105: MAY-075, MAY-083 QA 40; 640/698 Đạt, 19 lỗi, 58 chưa Đạt.
- Kế tiếp SV-011 đợt 7. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 106: SV-011 40 điểm; 641/698 Đạt, 19 lỗi, 57 chưa Đạt.
- Kế tiếp bối cảnh CANH-036–042. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 107: CANH-036, CANH-037, CANH-038, CANH-039, CANH-040, CANH-041, CANH-042 QA 40; 648/698 Đạt, 19 lỗi, 50 chưa Đạt.
- Kế tiếp NGUOI-004 và NGUOI-032 đợt 7. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 108: NGUOI-004, NGUOI-032 QA 40; 650/698 Đạt, 19 lỗi, 48 chưa Đạt.
- Kế tiếp nhóm DAOCU đợt 7 theo thứ tự Excel. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 109: DAOCU-126, DAOCU-127, DAOCU-144, DAOCU-145, DAOCU-146, DAOCU-147, DAOCU-148, DAOCU-149, DAOCU-150, DAOCU-153 QA 40; 660/698 Đạt, 19 lỗi, 38 chưa Đạt.
- Kế tiếp KX-024, KX-031, KX-033, chỉ hiệu ứng hoạt hình. Chưa viết kịch bản khi chưa đủ 698.

- Đợt 7/7 · V1 · lô 110: KX-024, KX-031, KX-033 QA 40; 663/698 Đạt, 19 lỗi, 35 chưa Đạt.
- Tạm dừng theo yêu cầu chủ dự án lúc 13:06 (VN), 23/12/2026. Đã tắt lịch sản xuất và lịch báo cáo 21:00; chỉ bàn giao lô 110 đã qua QA. Chưa mở lô 111, chưa viết kịch bản. Nếu được yêu cầu tiếp tục, bắt đầu từ nhóm SFX đợt 7.

## V2 toàn kho · nhánh lam-v2
- Quy trình: dựng trong `v2/` của từng tài sản, người kiểm độc lập chấm 6 tiêu chí, `cong-cu/v2/ghi_lo.py` là đầu mối duy nhất ghi Excel. Không gộp main, không bật lịch.

- V2 lô 0 (2026-12-23): Đạt MAY-001; Lỗi không; Chờ QA không. Đạt ≥85: 1 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 697 · Tổng: 698. Kế tiếp: VL-001.
- V2 lô 1 (2026-12-23): Đạt VL-001, VL-002, VL-004, VL-011, VL-013, VL-017, VL-019, VL-021; Lỗi VL-010, VL-012; Chờ QA không. Đạt ≥85: 9 · Lỗi: 2 · Chờ QA: 0 · Còn lại: 687 · Tổng: 698. Kế tiếp: VL-010, VL-012 sửa lần 1; rồi VL-003.
- V2 lô 2 (2026-12-23): Đạt VL-003, VL-005, VL-006, VL-007, VL-008, VL-009; Lỗi VL-014, VL-015, VL-018; Chờ QA không. Đạt ≥85: 15 · Lỗi: 5 · Chờ QA: 0 · Còn lại: 678 · Tổng: 698. Kế tiếp: Lô 3: kiểm lại VL-004, 010, 012 và kiểm VL-016; sửa VL-014, 015, 018.
- V2 lô 3 (2026-12-23): Đạt VL-004, VL-010, VL-012; Lỗi VL-016; Chờ QA không. Đạt ≥85: 17 · Lỗi: 4 · Chờ QA: 0 · Còn lại: 677 · Tổng: 698. Kế tiếp: DAOCU-001.
- V2 lô 4 (2026-12-23): Đạt DAOCU-001, DAOCU-003, DAOCU-004, DAOCU-007; Lỗi DAOCU-002, DAOCU-005, DAOCU-006, DAOCU-008, DAOCU-009, DAOCU-010; Chờ QA không. Đạt ≥85: 21 · Lỗi: 10 · Chờ QA: 0 · Còn lại: 667 · Tổng: 698. Kế tiếp: DAOCU-011.
- V2 lô 5 (2026-12-23): Đạt DAOCU-002, DAOCU-005, DAOCU-006, DAOCU-008, DAOCU-009, DAOCU-010, DAOCU-012, DAOCU-013; Lỗi DAOCU-011, DAOCU-014; Chờ QA không. Đạt ≥85: 29 · Lỗi: 6 · Chờ QA: 0 · Còn lại: 663 · Tổng: 698. Kế tiếp: DAOCU-035.
- V2 lô 6 (2026-12-23): Đạt DAOCU-016, DAOCU-017, DAOCU-018, DAOCU-020, DAOCU-021, DAOCU-024; Lỗi DAOCU-015, DAOCU-019, DAOCU-022, DAOCU-023; Chờ QA không. Đạt ≥85: 35 · Lỗi: 10 · Chờ QA: 0 · Còn lại: 653 · Tổng: 698. Kế tiếp: DAOCU-035.
- V2 lô 7 (2026-12-23): Đạt DAOCU-027, DAOCU-030, DAOCU-032, DAOCU-033; Lỗi DAOCU-025, DAOCU-026, DAOCU-028, DAOCU-029, DAOCU-031, DAOCU-034; Chờ QA không. Đạt ≥85: 39 · Lỗi: 16 · Chờ QA: 0 · Còn lại: 643 · Tổng: 698. Kế tiếp: DAOCU-035.
- V2 lô 9 (2026-12-23): Đạt DAOCU-035, DAOCU-036, DAOCU-037, DAOCU-041, DAOCU-044, DAOCU-045; Lỗi DAOCU-031, DAOCU-034, DAOCU-038, DAOCU-043; Chờ QA không. Đạt ≥85: 45 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 635 · Tổng: 698. Kế tiếp: DAOCU-046…056; KX-001, 002, 003, 005, 026.
- V2 lô 8 (2026-12-23): Đạt DAOCU-011, DAOCU-014, DAOCU-015, DAOCU-022, DAOCU-023, DAOCU-025, DAOCU-029; Lỗi DAOCU-019, DAOCU-026, DAOCU-028; Chờ QA không. Đạt ≥85: 52 · Lỗi: 11 · Chờ QA: 0 · Còn lại: 635 · Tổng: 698. Kế tiếp: DAOCU-019, 026, 028, 031, 034, 038, 043 sửa lại; DAOCU-046…056; KX-001, 002, 003, 005, 026.
- V2 lô 10 (2026-12-23): Đạt VL-016, VL-018, VL-025, VL-030; Lỗi VL-014, VL-015, VL-020, VL-022, VL-023, VL-024; Chờ QA không. Đạt ≥85: 56 · Lỗi: 13 · Chờ QA: 0 · Còn lại: 629 · Tổng: 698. Kế tiếp: sửa VL-014, 015, 020, 022, 023, 024.
- V2 lô 11 (2026-12-23): Đạt DAOCU-039, DAOCU-040, DAOCU-042, DAOCU-047, DAOCU-048, DAOCU-049, DAOCU-052; Lỗi DAOCU-046, DAOCU-050, DAOCU-051; Chờ QA không. Đạt ≥85: 63 · Lỗi: 16 · Chờ QA: 0 · Còn lại: 619 · Tổng: 698. Kế tiếp: sửa VL-014, 015, 020, 022, 023, 024 và DAOCU-019, 026, 028, 031, 034, 038, 043, 046, 050, 051; kỹ xảo KX-001, 002, 003, 005, 026.
- V2 lô 12 (2026-12-23): Đạt DAOCU-028, DAOCU-031, DAOCU-038, DAOCU-043, DAOCU-046, DAOCU-050, DAOCU-051, DAOCU-053; Lỗi DAOCU-054, DAOCU-055; Chờ QA không. Đạt ≥85: 71 · Lỗi: 11 · Chờ QA: 0 · Còn lại: 616 · Tổng: 698. Kế tiếp: Lô 13: DAOCU-019, 026, 034, 037, 044, 056–060.
- V2 lô 13 (2026-12-23): Đạt DAOCU-026, DAOCU-034, DAOCU-037, DAOCU-044, DAOCU-054, DAOCU-057, DAOCU-058, DAOCU-059; Lỗi DAOCU-019, DAOCU-056; Chờ QA không. Đạt ≥85: 77 · Lỗi: 9 · Chờ QA: 0 · Còn lại: 612 · Tổng: 698. Kế tiếp: VL lô 14.
- V2 lô 14 (2026-12-23): Đạt VL-014, VL-020, VL-023, VL-025, VL-034; Lỗi VL-015, VL-022, VL-024, VL-031, VL-046; Chờ QA không. Đạt ≥85: 81 · Lỗi: 8 · Chờ QA: 0 · Còn lại: 609 · Tổng: 698. Kế tiếp: DAOCU-055, 060, 061; MAY-002; CANH-009; KX-001.
- V2 lô 15 (2026-12-23): Đạt VL-015, VL-046, VL-053; Lỗi VL-022, VL-024, VL-031, VL-049, VL-050, VL-051, VL-054; Chờ QA không. Đạt ≥85: 84 · Lỗi: 10 · Chờ QA: 0 · Còn lại: 604 · Tổng: 698. Kế tiếp: VL-055 (lô 16).
- V2 lô 16 (2026-12-23): Đạt KX-001, KX-002, KX-003; Lỗi KX-004, KX-005, KX-026; Chờ QA không. Đạt ≥85: 87 · Lỗi: 13 · Chờ QA: 0 · Còn lại: 598 · Tổng: 698. Kế tiếp: Vật liệu VL-022, 024, 031, 049, 050, 051, 054, 055, 057, 060; nhân vật NGUOI-001, 021, 022.
- V2 lô 17 (2026-12-23): Đạt không; Lỗi NGUOI-001, NGUOI-021, NGUOI-022; Chờ QA không. Đạt ≥85: 87 · Lỗi: 16 · Chờ QA: 0 · Còn lại: 595 · Tổng: 698. Kế tiếp: VL-022.
- V2 lô 18 (2026-12-23): Đạt DAOCU-019, DAOCU-055, DAOCU-056, DAOCU-060, DAOCU-076; Lỗi DAOCU-077, DAOCU-078; Chờ QA không. Đạt ≥85: 92 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 591 · Tổng: 698. Kế tiếp: VL-022.
- V2 lô 19 (2026-12-23): Đạt VL-022, VL-050, VL-051, VL-054, VL-057; Lỗi VL-024, VL-031, VL-049, VL-055, VL-060; Chờ QA không. Đạt ≥85: 97 · Lỗi: 13 · Chờ QA: 0 · Còn lại: 588 · Tổng: 698. Kế tiếp: MAY-002, 076 (lô 20); CANH-001, 009 (lô 21); sửa VL-031, 049, 055, 060; nhân vật NGUOI-001, 021, 022.
- V2 lô 20 (2026-12-23): Đạt MAY-002; Lỗi MAY-076; Chờ QA không. Đạt ≥85: 98 · Lỗi: 14 · Chờ QA: 0 · Còn lại: 586 · Tổng: 698. Kế tiếp: CANH-001, 009 (lô 21).
- V2 lô 21 (2026-12-23): Đạt CANH-001; Lỗi CANH-009; Chờ QA không. Đạt ≥85: 99 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 584 · Tổng: 698. Kế tiếp: KX-004, 005, 026 chấm lại; DAOCU-061..070; sửa MAY-076, CANH-009, VL-031, 049, 055, 060; nhân vật NGUOI-001, 021, 022.
- V2 lô 22 (2026-12-23): Đạt không; Lỗi NGUOI-001, NGUOI-021; Chờ QA không. Đạt ≥85: 99 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 584 · Tổng: 698. Kế tiếp: sửa tay khi ngồi của NGUOI-001, 021.
- V2 lô 23 (2026-12-23): Đạt DAOCU-067, DAOCU-068; Lỗi DAOCU-061, DAOCU-062, DAOCU-063, DAOCU-064, DAOCU-065, DAOCU-066, DAOCU-069, DAOCU-122; Chờ QA không. Đạt ≥85: 101 · Lỗi: 23 · Chờ QA: 0 · Còn lại: 574 · Tổng: 698. Kế tiếp: KX-004..011, DAOCU-079..088.
- V2 lô 25 (2026-12-23): Đạt DAOCU-079, DAOCU-082, DAOCU-083, DAOCU-084, DAOCU-088; Lỗi DAOCU-080, DAOCU-081, DAOCU-085, DAOCU-086, DAOCU-087; Chờ QA không. Đạt ≥85: 106 · Lỗi: 28 · Chờ QA: 0 · Còn lại: 564 · Tổng: 698. Kế tiếp: DAOCU-089..094, VL-026..031.
- V2 lô 24 (2026-12-23): Đạt KX-004, KX-007; Lỗi KX-005, KX-006, KX-009, KX-010, KX-011, KX-026; Chờ QA không. Đạt ≥85: 108 · Lỗi: 31 · Chờ QA: 0 · Còn lại: 559 · Tổng: 698. Kế tiếp: DAOCU-077..094, VL-026..060.
- V2 lô 26 (2026-12-23): Đạt DAOCU-078; Lỗi DAOCU-077, DAOCU-089, DAOCU-090, DAOCU-091, DAOCU-092, DAOCU-093, DAOCU-094; Chờ QA không. Đạt ≥85: 109 · Lỗi: 36 · Chờ QA: 0 · Còn lại: 553 · Tổng: 698. Kế tiếp: VL-026..060, MAY-021..024.
- V2 lô 27 (2026-12-23): Đạt VL-027, VL-028, VL-029, VL-031, VL-049, VL-060; Lỗi VL-026, VL-055; Chờ QA không. Đạt ≥85: 115 · Lỗi: 34 · Chờ QA: 0 · Còn lại: 549 · Tổng: 698. Kế tiếp: MAY-021..024, KX-008, 012, 016.
- V2 lô 28 (2026-12-23): Đạt MAY-022, MAY-076; Lỗi MAY-021, MAY-023; Chờ QA không. Đạt ≥85: 117 · Lỗi: 35 · Chờ QA: 0 · Còn lại: 546 · Tổng: 698. Kế tiếp: KX-005..026 dựng lại, DAOCU-061..094 dựng lại.
- V2 lô 30 (2026-12-23): Đạt KX-026; Lỗi KX-011; Chờ QA không. Đạt ≥85: 118 · Lỗi: 34 · Chờ QA: 0 · Còn lại: 546 · Tổng: 698. Kế tiếp: ?.
- V2 lô 31 (2026-12-23): Đạt VL-026; Lỗi VL-055; Chờ QA không. Đạt ≥85: 119 · Lỗi: 33 · Chờ QA: 0 · Còn lại: 546 · Tổng: 698. Kế tiếp: ?.
- V2 lô 29 (2026-12-23): Đạt không; Lỗi NGUOI-001, NGUOI-021; Chờ QA không. Đạt ≥85: 119 · Lỗi: 33 · Chờ QA: 0 · Còn lại: 546 · Tổng: 698. Kế tiếp: ?.
- V2 lô 32 (2026-12-23): Đạt DAOCU-077, DAOCU-089, DAOCU-090, DAOCU-091, DAOCU-092, DAOCU-094, DAOCU-122; Lỗi DAOCU-093; Chờ QA không. Đạt ≥85: 126 · Lỗi: 26 · Chờ QA: 0 · Còn lại: 546 · Tổng: 698. Kế tiếp: ?.
- V2 lô 34 (2026-12-23): Đạt DAOCU-072, DAOCU-073, DAOCU-080, DAOCU-081, DAOCU-085, DAOCU-087; Lỗi DAOCU-074, DAOCU-075, DAOCU-086; Chờ QA không. Đạt ≥85: 132 · Lỗi: 24 · Chờ QA: 0 · Còn lại: 542 · Tổng: 698. Kế tiếp: ?.
- V2 lô 33 (2026-12-23): Đạt DAOCU-061, DAOCU-064, DAOCU-065, DAOCU-066, DAOCU-071; Lỗi DAOCU-062, DAOCU-063, DAOCU-069, DAOCU-070; Chờ QA không. Đạt ≥85: 137 · Lỗi: 21 · Chờ QA: 0 · Còn lại: 540 · Tổng: 698. Kế tiếp: ?.
- V2 lô 35 (2026-12-23): Đạt MAY-023; Lỗi MAY-004, MAY-005, MAY-006, MAY-021; Chờ QA không. Đạt ≥85: 138 · Lỗi: 23 · Chờ QA: 0 · Còn lại: 537 · Tổng: 698. Kế tiếp: ?.
- V2 lô 36 (2026-12-23): Đạt DAOCU-062, DAOCU-070, DAOCU-075, DAOCU-086, DAOCU-093; Lỗi DAOCU-063, DAOCU-069, DAOCU-074; Chờ QA không. Đạt ≥85: 143 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 537 · Tổng: 698. Kế tiếp: ?.
- V2 lô 37 (2026-12-23): Đạt MAY-007, MAY-021; Lỗi MAY-003, MAY-004, MAY-005, MAY-006; Chờ QA không. Đạt ≥85: 145 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 535 · Tổng: 698. Kế tiếp: ?.
- V2 lô 38 (2026-12-23): Đạt NGUOI-001; Lỗi NGUOI-021, NGUOI-022; Chờ QA không. Đạt ≥85: 146 · Lỗi: 17 · Chờ QA: 0 · Còn lại: 535 · Tổng: 698. Kế tiếp: ?.
- V2 lô 39 (2026-12-23): Đạt MAY-004, MAY-005, MAY-006; Lỗi MAY-003; Chờ QA không. Đạt ≥85: 149 · Lỗi: 14 · Chờ QA: 0 · Còn lại: 535 · Tổng: 698. Kế tiếp: ?.
- V2 lô 41 (2026-12-23): Đạt không; Lỗi DAOCU-063, DAOCU-069, DAOCU-074; Chờ QA không. Đạt ≥85: 149 · Lỗi: 14 · Chờ QA: 0 · Còn lại: 535 · Tổng: 698. Kế tiếp: ?.
- V2 lô 40 (2026-12-23): Đạt MAY-031, MAY-032; Lỗi MAY-008, MAY-028, MAY-029, MAY-030; Chờ QA không. Đạt ≥85: 151 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 529 · Tổng: 698. Kế tiếp: ?.
- V2 lô 42 (2026-12-23): Đạt MAY-003, MAY-028, MAY-035, MAY-049, MAY-051; Lỗi MAY-033, MAY-034, MAY-048, MAY-050; Chờ QA không. Đạt ≥85: 156 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 522 · Tổng: 698. Kế tiếp: ?.
- V2 lô 43 (2026-12-23): Đạt MAY-008, MAY-029, MAY-030, MAY-047; Lỗi MAY-046; Chờ QA không. Đạt ≥85: 160 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 520 · Tổng: 698. Kế tiếp: ?.
- V2 lô 44 (2026-12-23): Đạt KX-006; Lỗi KX-009, KX-011; Chờ QA không. Đạt ≥85: 161 · Lỗi: 17 · Chờ QA: 0 · Còn lại: 520 · Tổng: 698. Kế tiếp: ?.
- V2 lô 45 (2026-12-23): Đạt không; Lỗi VL-055; Chờ QA không. Đạt ≥85: 161 · Lỗi: 17 · Chờ QA: 0 · Còn lại: 520 · Tổng: 698. Kế tiếp: ?.
- V2 lô 47 (2026-12-24): Đạt DAOCU-100; Lỗi DAOCU-095, DAOCU-096, DAOCU-097, DAOCU-098, DAOCU-099; Chờ QA không. Đạt ≥85: 162 · Lỗi: 22 · Chờ QA: 0 · Còn lại: 514 · Tổng: 698. Kế tiếp: ?.
- V2 lô 48 (2026-12-24): Đạt KX-005; Lỗi KX-010; Chờ QA không. Đạt ≥85: 163 · Lỗi: 21 · Chờ QA: 0 · Còn lại: 514 · Tổng: 698. Kế tiếp: ?.
- V2 lô 46 (2026-12-24): Đạt MAY-046, MAY-048, MAY-050; Lỗi MAY-024, MAY-033, MAY-034; Chờ QA không. Đạt ≥85: 166 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 513 · Tổng: 698. Kế tiếp: ?.
- V2 lô 49 (2026-12-24): Đạt không; Lỗi KX-009, KX-012; Chờ QA không. Đạt ≥85: 166 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 512 · Tổng: 698. Kế tiếp: ?.
- V2 lô 50 (2026-12-24): Đạt MAY-024; Lỗi không; Chờ QA không. Đạt ≥85: 167 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 512 · Tổng: 698. Kế tiếp: ?.
- V2 lô 51 (2026-12-24): Đạt KX-011; Lỗi KX-010; Chờ QA không. Đạt ≥85: 168 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 512 · Tổng: 698. Kế tiếp: ?.
- V2 lô 52 (2026-12-24): Đạt không; Lỗi NGUOI-022; Chờ QA không. Đạt ≥85: 168 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 512 · Tổng: 698. Kế tiếp: ?.
- V2 lô 53 (2026-12-24): Đạt không; Lỗi KX-012; Chờ QA không. Đạt ≥85: 168 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 512 · Tổng: 698. Kế tiếp: ?.
- V2 lô 54 (2026-12-24): Đạt MAY-064; Lỗi MAY-059, MAY-063, MAY-068; Chờ QA không. Đạt ≥85: 169 · Lỗi: 21 · Chờ QA: 0 · Còn lại: 508 · Tổng: 698. Kế tiếp: ?.
- V2 lô 55 (2026-12-24): Đạt không; Lỗi KX-010; Chờ QA không. Đạt ≥85: 169 · Lỗi: 21 · Chờ QA: 0 · Còn lại: 508 · Tổng: 698. Kế tiếp: ?.
- V2 lô 57 (2026-12-24): Đạt KX-009; Lỗi không; Chờ QA không. Đạt ≥85: 170 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 508 · Tổng: 698. Kế tiếp: ?.
- V2 lô 56 (2026-12-24): Đạt MAY-059; Lỗi MAY-063; Chờ QA không. Đạt ≥85: 171 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 508 · Tổng: 698. Kế tiếp: ?.
- V2 lô 58 (2026-12-24): Đạt MAY-068; Lỗi MAY-073; Chờ QA không. Đạt ≥85: 172 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 507 · Tổng: 698. Kế tiếp: ?.
- V2 lô 59 (2026-12-24): Đạt không; Lỗi MAY-081; Chờ QA không. Đạt ≥85: 172 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 506 · Tổng: 698. Kế tiếp: ?.
- V2 lô 60 (2026-12-24): Đạt không; Lỗi MAY-075; Chờ QA không. Đạt ≥85: 172 · Lỗi: 21 · Chờ QA: 0 · Còn lại: 505 · Tổng: 698. Kế tiếp: ?.
- V2 lô 61 (2026-12-24): Đạt MAY-074, MAY-083, MAY-081; Lỗi không; Chờ QA không. Đạt ≥85: 175 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 503 · Tổng: 698. Kế tiếp: ?.
- V2 lô 63 (2026-12-24): Đạt không; Lỗi NGUOI-022; Chờ QA không. Đạt ≥85: 175 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 503 · Tổng: 698. Kế tiếp: ?.
- V2 lô 62 (2026-12-24): Đạt MAY-073, MAY-075; Lỗi không; Chờ QA không. Đạt ≥85: 177 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 503 · Tổng: 698. Kế tiếp: ?.
- V2 lô 64 (2026-12-24): Đạt MAY-063; Lỗi MAY-072; Chờ QA không. Đạt ≥85: 178 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 502 · Tổng: 698. Kế tiếp: ?.
- V2 lô 65 (2026-12-24): Đạt không; Lỗi MAY-069; Chờ QA không. Đạt ≥85: 178 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 501 · Tổng: 698. Kế tiếp: ?.
- V2 lô 66 (2026-12-24): Đạt MAY-072; Lỗi MAY-066; Chờ QA không. Đạt ≥85: 179 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 500 · Tổng: 698. Kế tiếp: ?.
- V2 lô 67 (2026-12-24): Đạt MAY-069; Lỗi MAY-061; Chờ QA không. Đạt ≥85: 180 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 499 · Tổng: 698. Kế tiếp: ?.
- V2 lô 68 (2026-12-24): Đạt không; Lỗi KX-013; Chờ QA không. Đạt ≥85: 180 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 498 · Tổng: 698. Kế tiếp: ?.
- V2 lô 69 (2026-12-24): Đạt MAY-055, MAY-066; Lỗi MAY-056; Chờ QA không. Đạt ≥85: 182 · Lỗi: 20 · Chờ QA: 0 · Còn lại: 496 · Tổng: 698. Kế tiếp: ?.
- V2 lô 70 (2026-12-24): Đạt MAY-061, CANH-009, KX-012; Lỗi không; Chờ QA không. Đạt ≥85: 185 · Lỗi: 17 · Chờ QA: 0 · Còn lại: 496 · Tổng: 698. Kế tiếp: ?.
- V2 lô 71 (2026-12-24): Đạt MAY-056; Lỗi CANH-004; Chờ QA không. Đạt ≥85: 186 · Lỗi: 17 · Chờ QA: 0 · Còn lại: 495 · Tổng: 698. Kế tiếp: ?.
- V2 lô 73 (2026-12-24): Đạt MAY-033, MAY-034; Lỗi KX-013; Chờ QA không. Đạt ≥85: 188 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 495 · Tổng: 698. Kế tiếp: ?.
- V2 lô 72 (2026-12-24): Đạt DAOCU-095, DAOCU-096, DAOCU-097, DAOCU-098, DAOCU-099, DAOCU-101; Lỗi DAOCU-102, DAOCU-103, DAOCU-104, DAOCU-105; Chờ QA không. Đạt ≥85: 194 · Lỗi: 14 · Chờ QA: 0 · Còn lại: 490 · Tổng: 698. Kế tiếp: ?.
- V2 lô 74 (2026-12-24): Đạt DAOCU-102, DAOCU-103, DAOCU-105; Lỗi DAOCU-104, DAOCU-106, DAOCU-107, DAOCU-108, DAOCU-109; Chờ QA không. Đạt ≥85: 197 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 486 · Tổng: 698. Kế tiếp: ?.
- V2 lô 75 (2026-12-24): Đạt CANH-004; Lỗi không; Chờ QA không. Đạt ≥85: 198 · Lỗi: 14 · Chờ QA: 0 · Còn lại: 486 · Tổng: 698. Kế tiếp: ?.
- V2 lô 76 (2026-12-24): Đạt không; Lỗi KX-014; Chờ QA không. Đạt ≥85: 198 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 485 · Tổng: 698. Kế tiếp: ?.
- V2 lô 77 (2026-12-24): Đạt DAOCU-104, DAOCU-106, DAOCU-107; Lỗi DAOCU-108, DAOCU-109, DAOCU-112, DAOCU-113, DAOCU-114; Chờ QA không. Đạt ≥85: 201 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 482 · Tổng: 698. Kế tiếp: ?.
- V2 lô 78 (2026-12-24): Đạt KX-013; Lỗi KX-015, KX-016; Chờ QA không. Đạt ≥85: 202 · Lỗi: 16 · Chờ QA: 0 · Còn lại: 480 · Tổng: 698. Kế tiếp: ?.
- V2 lô 80 (2026-12-24): Đạt DAOCU-118, DAOCU-121, DAOCU-123, DAOCU-124; Lỗi DAOCU-119, DAOCU-120, DAOCU-125; Chờ QA không. Đạt ≥85: 206 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 473 · Tổng: 698. Kế tiếp: ?.
- V2 lô 79 (2026-12-24): Đạt DAOCU-108, DAOCU-109, DAOCU-111, DAOCU-112, DAOCU-114; Lỗi DAOCU-110, DAOCU-113, DAOCU-115, DAOCU-116, DAOCU-117; Chờ QA không. Đạt ≥85: 211 · Lỗi: 19 · Chờ QA: 0 · Còn lại: 468 · Tổng: 698. Kế tiếp: ?.
- V2 lô 81 (2026-12-24): Đạt DAOCU-113, DAOCU-115, DAOCU-116, DAOCU-117, DAOCU-119, DAOCU-120; Lỗi DAOCU-110, DAOCU-125; Chờ QA không. Đạt ≥85: 217 · Lỗi: 13 · Chờ QA: 0 · Còn lại: 468 · Tổng: 698. Kế tiếp: ?.
- V2 lô 82 (2026-12-24): Đạt KX-014, KX-015, KX-016; Lỗi KX-017, KX-018; Chờ QA không. Đạt ≥85: 220 · Lỗi: 12 · Chờ QA: 0 · Còn lại: 466 · Tổng: 698. Kế tiếp: ?.
- V2 lô 83 (2026-12-24): Đạt DAOCU-127, DAOCU-128, DAOCU-130, DAOCU-131, DAOCU-134, DAOCU-138; Lỗi DAOCU-129, DAOCU-132, DAOCU-133, DAOCU-135; Chờ QA không. Đạt ≥85: 226 · Lỗi: 16 · Chờ QA: 0 · Còn lại: 456 · Tổng: 698. Kế tiếp: ?.
- V2 lô 84 (2026-12-24): Đạt DAOCU-125, DAOCU-137, DAOCU-139, DAOCU-140, DAOCU-142; Lỗi DAOCU-110, DAOCU-136, DAOCU-143; Chờ QA không. Đạt ≥85: 231 · Lỗi: 17 · Chờ QA: 0 · Còn lại: 450 · Tổng: 698. Kế tiếp: ?.
- V2 lô 85 (2026-12-24): Đạt DAOCU-110, DAOCU-135, DAOCU-136, DAOCU-143; Lỗi DAOCU-126, DAOCU-129, DAOCU-132, DAOCU-133, DAOCU-141; Chờ QA không. Đạt ≥85: 235 · Lỗi: 15 · Chờ QA: 0 · Còn lại: 448 · Tổng: 698. Kế tiếp: ?.
- V2 lô 86 (2026-12-24): Đạt KX-008, KX-017, KX-019; Lỗi KX-018; Chờ QA không. Đạt ≥85: 238 · Lỗi: 14 · Chờ QA: 0 · Còn lại: 446 · Tổng: 698. Kế tiếp: ?.
- V2 lô 87 (2026-12-24): Đạt VL-033, VL-040, VL-041, VL-042, VL-043; Lỗi VL-032, VL-037, VL-038, VL-039; Chờ QA không. Đạt ≥85: 243 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 437 · Tổng: 698. Kế tiếp: ?.
- V2 lô 89 (2026-12-24): Đạt không; Lỗi DAOCU-149, DAOCU-150, DAOCU-151, DAOCU-152, DAOCU-153; Chờ QA không. Đạt ≥85: 243 · Lỗi: 23 · Chờ QA: 0 · Còn lại: 432 · Tổng: 698. Kế tiếp: ?.
- V2 lô 88 (2026-12-24): Đạt DAOCU-126, DAOCU-129, DAOCU-141, DAOCU-147; Lỗi DAOCU-132, DAOCU-133, DAOCU-144, DAOCU-145, DAOCU-146, DAOCU-148; Chờ QA không. Đạt ≥85: 247 · Lỗi: 24 · Chờ QA: 0 · Còn lại: 427 · Tổng: 698. Kế tiếp: ?.
- V2 lô 90 (2026-12-24): Đạt VL-032, VL-037, VL-038, VL-039, VL-044, VL-045; Lỗi VL-035, VL-036, VL-047, VL-048; Chờ QA không. Đạt ≥85: 253 · Lỗi: 24 · Chờ QA: 0 · Còn lại: 421 · Tổng: 698. Kế tiếp: ?.
- V2 lô 91 (2026-12-24): Đạt DAOCU-133, DAOCU-145, DAOCU-146, DAOCU-149, DAOCU-151, DAOCU-153; Lỗi DAOCU-144, DAOCU-148, DAOCU-150, DAOCU-152; Chờ QA không. Đạt ≥85: 259 · Lỗi: 18 · Chờ QA: 0 · Còn lại: 421 · Tổng: 698. Kế tiếp: ?.
- V2 lô 92 (2026-12-24): Đạt DAOCU-144, DAOCU-150; Lỗi DAOCU-148, DAOCU-152; Chờ QA không. Đạt ≥85: 261 · Lỗi: 16 · Chờ QA: 0 · Còn lại: 421 · Tổng: 698. Kế tiếp: ?.
- V2 lô 93 (2026-12-24): Đạt VL-036, VL-047, VL-052, VL-056, VL-058, VL-059; Lỗi VL-035, VL-048; Chờ QA không. Đạt ≥85: 267 · Lỗi: 14 · Chờ QA: 0 · Còn lại: 417 · Tổng: 698. Kế tiếp: ?.
- V2 lô 94 (2026-12-24): Đạt DAOCU-132, DAOCU-148, DAOCU-152; Lỗi không; Chờ QA không. Đạt ≥85: 270 · Lỗi: 11 · Chờ QA: 0 · Còn lại: 417 · Tổng: 698. Kế tiếp: ?.
- V2 lô 95 (2026-12-24): Đạt VL-048; Lỗi VL-035; Chờ QA không. Đạt ≥85: 271 · Lỗi: 10 · Chờ QA: 0 · Còn lại: 417 · Tổng: 698. Kế tiếp: ?.
- V2 lô 97 (2026-12-24): Đạt VL-024, NGUOI-021, NGUOI-022, VL-055, DAOCU-063, DAOCU-069, KX-010, DAOCU-074; Lỗi không; Chờ QA không. Đạt ≥77: 279 · Lỗi: 2 · Chờ QA: 0 · Còn lại: 417 · Tổng: 698. Kế tiếp: ?.
- V2 lô 96 (2026-12-24): Đạt MAY-009, MAY-010, MAY-011, MAY-013, MAY-014, MAY-015, MAY-016, MAY-017, MAY-018; Lỗi MAY-012; Chờ QA không. Đạt ≥77: 288 · Lỗi: 3 · Chờ QA: 0 · Còn lại: 407 · Tổng: 698. Kế tiếp: ?.
- V2 lô 98 (2026-12-24): Đạt MAY-019, MAY-020, KX-018, KX-021, KX-022, KX-023, KX-024; Lỗi không; Chờ QA không. Đạt ≥77: 295 · Lỗi: 2 · Chờ QA: 0 · Còn lại: 401 · Tổng: 698. Kế tiếp: ?.
- V2 lô 99 (2026-12-24): Đạt MAY-012, VL-035; Lỗi không; Chờ QA không. Đạt ≥77: 297 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 401 · Tổng: 698. Kế tiếp: ?.
- V2 lô 100 (2026-12-24): Đạt không; Lỗi SV-001; Chờ QA không. Đạt ≥77: 297 · Lỗi: 1 · Chờ QA: 0 · Còn lại: 400 · Tổng: 698. Kế tiếp: ?.
- V2 lô 101 (2026-12-24): Đạt SV-008; Lỗi KX-025; Chờ QA không. Đạt ≥77: 298 · Lỗi: 2 · Chờ QA: 0 · Còn lại: 398 · Tổng: 698. Kế tiếp: ?.
- V2 lô 102 (2026-12-24): Đạt SV-001, SV-003; Lỗi không; Chờ QA không. Đạt ≥77: 300 · Lỗi: 1 · Chờ QA: 0 · Còn lại: 397 · Tổng: 698. Kế tiếp: ?.
- V2 lô 103 (2026-12-24): Đạt SV-005, KX-025; Lỗi không; Chờ QA không. Đạt ≥77: 302 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 396 · Tổng: 698. Kế tiếp: ?.
- V2 lô 104 (2026-12-24): Đạt SV-004, SV-006; Lỗi không; Chờ QA không. Đạt ≥77: 304 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 394 · Tổng: 698. Kế tiếp: ?.
- V2 lô 105 (2026-12-24): Đạt SV-007; Lỗi không; Chờ QA không. Đạt ≥77: 305 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 393 · Tổng: 698. Kế tiếp: ?.
- V2 lô 106 (2026-12-24): Đạt SV-010; Lỗi không; Chờ QA không. Đạt ≥77: 306 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 392 · Tổng: 698. Kế tiếp: ?.
- V2 lô 107 (2026-12-24): Đạt SV-002, SV-011; Lỗi không; Chờ QA không. Đạt ≥77: 308 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 390 · Tổng: 698. Kế tiếp: ?.
- V2 lô 109 (2026-12-24): Đạt SV-009; Lỗi không; Chờ QA không. Đạt ≥77: 309 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 389 · Tổng: 698. Kế tiếp: ?.
- V2 lô 108 (2026-12-24): Đạt MAY-078, MAY-080, MAY-026, MAY-027; Lỗi không; Chờ QA không. Đạt ≥77: 313 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 385 · Tổng: 698. Kế tiếp: ?.
- V2 lô 110 (2026-12-24): Đạt MAY-040, MAY-041, MAY-042; Lỗi không; Chờ QA không. Đạt ≥77: 316 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 382 · Tổng: 698. Kế tiếp: ?.
- V2 lô 111 (2026-12-24): Đạt MAY-060, MAY-077, MAY-079, MAY-025, MAY-043, MAY-044, MAY-045; Lỗi không; Chờ QA không. Đạt ≥77: 323 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 375 · Tổng: 698. Kế tiếp: ?.
- V2 lô 112 (2026-12-24): Đạt GIONG-012, GIONG-013, GIONG-014, GIONG-015, GIONG-016, GIONG-017, GIONG-018, GIONG-019, GIONG-020, GIONG-022; Lỗi không; Chờ QA không. Đạt ≥70: 333 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 365 · Tổng: 698. Kế tiếp: ?.
- V2 lô 113 (2026-12-24): Đạt SFX-055, SFX-056, SFX-058, SFX-059, SFX-061, SFX-062, SFX-063, SFX-064, SFX-068, SFX-070; Lỗi không; Chờ QA không. Đạt ≥70: 343 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 355 · Tổng: 698. Kế tiếp: ?.
- V2 lô 114 (2026-12-24): Đạt SFX-071, SFX-072, SFX-073, SFX-074, SFX-075, SFX-076, SFX-077, SFX-078, SFX-079, SFX-080; Lỗi không; Chờ QA không. Đạt ≥70: 353 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 345 · Tổng: 698. Kế tiếp: ?.
- V2 lô 115 (2026-12-24): Đạt SFX-082, SFX-083, SFX-084, SFX-085, SFX-087, SFX-088, SFX-089, SFX-090, SFX-091, SFX-092; Lỗi không; Chờ QA không. Đạt ≥70: 363 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 335 · Tổng: 698. Kế tiếp: ?.
- V2 lô 116 (2026-12-24): Đạt SFX-093, SFX-094, SFX-096, SFX-097, SFX-098, SFX-100, SFX-101, SFX-102, SFX-104, SFX-105; Lỗi không; Chờ QA không. Đạt ≥70: 373 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 325 · Tổng: 698. Kế tiếp: ?.
- V2 lô 117 (2026-12-24): Đạt SFX-106, SFX-107, SFX-108; Lỗi không; Chờ QA không. Đạt ≥70: 376 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 322 · Tổng: 698. Kế tiếp: ?.
- V2 lô 118 (2026-12-24): Đạt SFX-001, SFX-002, SFX-003, SFX-005, SFX-006, SFX-007, SFX-008, SFX-009, SFX-010, SFX-011; Lỗi không; Chờ QA không. Đạt ≥70: 386 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 312 · Tổng: 698. Kế tiếp: ?.
- V2 lô 119 (2026-12-24): Đạt SFX-012, SFX-014, SFX-016, SFX-017, SFX-018, SFX-019, SFX-021, SFX-023, SFX-025, SFX-028; Lỗi không; Chờ QA không. Đạt ≥70: 396 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 302 · Tổng: 698. Kế tiếp: ?.
- V2 lô 120 (2026-12-24): Đạt SFX-029, SFX-031, SFX-032, SFX-033, SFX-034, SFX-036, SFX-037, SFX-039, SFX-040, SFX-041; Lỗi không; Chờ QA không. Đạt ≥70: 406 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 292 · Tổng: 698. Kế tiếp: ?.
- V2 lô 121 (2026-12-24): Đạt SFX-043, SFX-044, SFX-045, SFX-046, SFX-047, SFX-048, SFX-049, SFX-050, SFX-051, SFX-052; Lỗi không; Chờ QA không. Đạt ≥70: 416 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 282 · Tổng: 698. Kế tiếp: ?.
- V2 lô 122 (2026-12-24): Đạt SFX-053, SFX-054; Lỗi không; Chờ QA không. Đạt ≥70: 418 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 280 · Tổng: 698. Kế tiếp: ?.
- V2 lô 123 (2026-12-24): Đạt GIONG-001, GIONG-002, GIONG-003, GIONG-004, GIONG-005, GIONG-006, GIONG-007, GIONG-008, GIONG-009, GIONG-010; Lỗi không; Chờ QA không. Đạt ≥70: 428 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 270 · Tổng: 698. Kế tiếp: ?.
- V2 lô 124 (2026-12-24): Đạt GIONG-011, GIONG-021; Lỗi không; Chờ QA không. Đạt ≥70: 430 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 268 · Tổng: 698. Kế tiếp: ?.
- V2 lô 125 (2026-12-24): Đạt SFX-109, SFX-110, SFX-111, SFX-115, SFX-117, SFX-118, SFX-119, SFX-120, SFX-121, SFX-122; Lỗi không; Chờ QA không. Đạt ≥70: 440 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 258 · Tổng: 698. Kế tiếp: ?.
- V2 lô 126 (2026-12-24): Đạt SFX-123, SFX-124, SFX-125, SFX-126, SFX-127, SFX-128, SFX-129, SFX-130, SFX-131, SFX-132; Lỗi không; Chờ QA không. Đạt ≥70: 450 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 248 · Tổng: 698. Kế tiếp: ?.
- V2 lô 127 (2026-12-24): Đạt SFX-133, SFX-134, SFX-136, SFX-137, SFX-138, SFX-139, SFX-140, SFX-141, SFX-142, SFX-143; Lỗi không; Chờ QA không. Đạt ≥70: 460 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 238 · Tổng: 698. Kế tiếp: ?.
- V2 lô 128 (2026-12-24): Đạt SFX-144, SFX-145, SFX-146, SFX-147, SFX-148, SFX-150, SFX-151, SFX-152, SFX-153, SFX-154; Lỗi không; Chờ QA không. Đạt ≥70: 470 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 228 · Tổng: 698. Kế tiếp: ?.
- V2 lô 129 (2026-12-24): Đạt SFX-155, SFX-156, SFX-157, SFX-158, SFX-159, SFX-160, SFX-162; Lỗi không; Chờ QA không. Đạt ≥70: 477 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 221 · Tổng: 698. Kế tiếp: ?.
- V2 lô 130 (2026-12-24): Đạt SFX-163, SFX-164, SFX-165, SFX-166, SFX-167, SFX-168, SFX-169, SFX-170, SFX-171, SFX-172; Lỗi không; Chờ QA không. Đạt ≥70: 487 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 211 · Tổng: 698. Kế tiếp: ?.
- V2 lô 131 (2026-12-24): Đạt SFX-173, SFX-174, SFX-175, SFX-176, SFX-178, SFX-180, SFX-181, SFX-182, SFX-183, SFX-184; Lỗi không; Chờ QA không. Đạt ≥70: 497 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 201 · Tổng: 698. Kế tiếp: ?.
- V2 lô 132 (2026-12-24): Đạt SFX-185, SFX-186, SFX-187, SFX-188, SFX-189, SFX-190, SFX-191, SFX-193, SFX-194, SFX-195; Lỗi không; Chờ QA không. Đạt ≥70: 507 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 191 · Tổng: 698. Kế tiếp: ?.
- V2 lô 133 (2026-12-24): Đạt SFX-196, SFX-197, SFX-198, SFX-199, SFX-201, SFX-202, SFX-203, SFX-204, SFX-206, SFX-207; Lỗi không; Chờ QA không. Đạt ≥70: 517 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 181 · Tổng: 698. Kế tiếp: ?.
- V2 lô 134 (2026-12-24): Đạt SFX-208, SFX-209, SFX-210, SFX-211, SFX-212, SFX-213, SFX-214, SFX-216; Lỗi không; Chờ QA không. Đạt ≥70: 525 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 173 · Tổng: 698. Kế tiếp: ?.
- V2 lô 135 (2026-12-24): Đạt NHAC-001, NHAC-002, NHAC-003, NHAC-005, NHAC-006, NHAC-007, NHAC-008, NHAC-009, NHAC-010, NHAC-011; Lỗi không; Chờ QA không. Đạt ≥70: 535 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 163 · Tổng: 698. Kế tiếp: ?.
- V2 lô 136 (2026-12-24): Đạt NHAC-012, NHAC-013, NHAC-014, NHAC-015, NHAC-016, NHAC-017, NHAC-018, NHAC-019, NHAC-020, NHAC-024; Lỗi không; Chờ QA không. Đạt ≥70: 545 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 153 · Tổng: 698. Kế tiếp: ?.
- V2 lô 137 (2026-12-24): Đạt NHAC-025, NHAC-026, NHAC-028, NHAC-029, NHAC-031, NHAC-032, NHAC-033, NHAC-034, NHAC-035, NHAC-036; Lỗi không; Chờ QA không. Đạt ≥70: 555 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 143 · Tổng: 698. Kế tiếp: ?.
- V2 lô 138 (2026-12-24): Đạt NHAC-038, NHAC-039, NHAC-040, NHAC-041, NHAC-042, NHAC-043; Lỗi không; Chờ QA không. Đạt ≥70: 561 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 137 · Tổng: 698. Kế tiếp: ?.
- V2 lô 139 (2026-12-24): Đạt MAY-036, MAY-037, MAY-038, MAY-039, MAY-052, MAY-053, MAY-067, MAY-070, MAY-071, MAY-082; Lỗi không; Chờ QA không. Đạt ≥70: 571 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 127 · Tổng: 698. Kế tiếp: ?.

### Ghi chú âm thanh, 24/12/2026
- Chủ dự án duyệt chấm bằng máy cho giọng, tiếng động, nhạc; mọi hồ sơ ghi "chưa có người nghe".
- Bản thu ghi CC0 trong FSD50K vẫn phải đối chiếu trang gốc và mô tả của tác giả. Không dùng các bản sau (nay cấm thương mại, đổi giấy phép, hoặc ghép từ nguồn không rõ quyền): 45659, 107640, 114049, 131385, 132929, 144321, 146205, 146206, 146209, 146234, 146249, 155790, 177556, 186925, 186945, 228610, 245581, 341199 (có giọng loa), 341264, 366086, 366090.
- Mọi món đã thay xong nguồn và chấm lại (lô 143–151); tệp trên GitHub là bản mới. Bản thu 159197 cũng bị loại (ghép nhiều tiếng, không ghi nguồn).
- Khi ghép phim: SFX-042 bản 02 hạ âm lượng (đỉnh thật +1,0 dB); SFX-081 quá trầm cho loa điện thoại; SFX-086 đừng dùng ba bản liền nhau; nên nghe thử trước SFX-013 và SFX-038 vì sát ngưỡng.
- Công thức các món sửa: `cong-cu/v2/am/rieng.py`. Đo hàng loạt: `cong-cu/v2/do_am.py`.
- V2 lô 140 (2026-12-24): Đạt MAY-054, MAY-057, MAY-058, MAY-062, MAY-065; Lỗi không; Chờ QA không. Đạt ≥70: 576 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 122 · Tổng: 698. Kế tiếp: ?.
- V2 lô 141 (2026-12-24): Đạt SFX-004, SFX-015, SFX-020, SFX-024, SFX-026, SFX-027, SFX-030, SFX-035, SFX-057, SFX-060; Lỗi không; Chờ QA không. Đạt ≥70: 586 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 112 · Tổng: 698. Kế tiếp: ?.
- V2 lô 142 (2026-12-24): Đạt SFX-066, SFX-069, SFX-095, SFX-099; Lỗi không; Chờ QA không. Đạt ≥70: 590 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 108 · Tổng: 698. Kế tiếp: ?.
- V2 lô 143 (2026-12-24): Đạt SFX-034, SFX-044, SFX-047, SFX-055, SFX-106, SFX-107, SFX-108, SFX-113, SFX-114, SFX-116; Lỗi không; Chờ QA không. Đạt ≥70: 593 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 105 · Tổng: 698. Kế tiếp: ?.
- V2 lô 144 (2026-12-24): Đạt SFX-135, SFX-138, SFX-149, SFX-161, SFX-177, SFX-179, SFX-192, SFX-200, SFX-202, SFX-205; Lỗi không; Chờ QA không. Đạt ≥70: 601 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 97 · Tổng: 698. Kế tiếp: ?.
- V2 lô 145 (2026-12-24): Đạt SFX-209, SFX-215; Lỗi không; Chờ QA không. Đạt ≥70: 602 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 96 · Tổng: 698. Kế tiếp: ?.
- V2 lô 146 (2026-12-24): Đạt NHAC-004, NHAC-021, NHAC-023, NHAC-030, NHAC-037; Lỗi không; Chờ QA không. Đạt ≥70: 607 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 91 · Tổng: 698. Kế tiếp: ?.
- V2 lô 147 (2026-12-24): Đạt SFX-007, SFX-022, SFX-037, SFX-039, SFX-042, SFX-065, SFX-075, SFX-081, SFX-103, SFX-127; Lỗi không; Chờ QA không. Đạt ≥70: 609 · Lỗi: 0 · Chờ QA: 3 · Còn lại: 86 · Tổng: 698. Kế tiếp: ?.
- V2 lô 148 (2026-12-24): Đạt SFX-128, SFX-132; Lỗi không; Chờ QA không. Đạt ≥70: 611 · Lỗi: 0 · Chờ QA: 1 · Còn lại: 86 · Tổng: 698. Kế tiếp: ?.
- V2 lô 149 (2026-12-24): Đạt NHAC-022, NHAC-027; Lỗi không; Chờ QA không. Đạt ≥70: 613 · Lỗi: 0 · Chờ QA: 1 · Còn lại: 84 · Tổng: 698. Kế tiếp: ?.
- V2 lô 150 (2026-12-24): Đạt CANH-002, CANH-003, CANH-005, CANH-006, CANH-010, CANH-012, CANH-013, CANH-014; Lỗi không; Chờ QA không. Đạt ≥70: 621 · Lỗi: 0 · Chờ QA: 1 · Còn lại: 76 · Tổng: 698. Kế tiếp: ?.
- V2 lô 151 (2026-12-24): Đạt SFX-013, SFX-038, SFX-067, SFX-086, SFX-112, SFX-130; Lỗi không; Chờ QA không. Đạt ≥70: 627 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 71 · Tổng: 698. Kế tiếp: ?.
- V2 lô 152 (2026-12-24): Đạt CANH-015, CANH-016, CANH-017, CANH-018, CANH-020, CANH-021, CANH-022, CANH-023; Lỗi không; Chờ QA không. Đạt ≥70: 635 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 63 · Tổng: 698. Kế tiếp: ?.
- V2 lô 153 (2026-12-24): Đạt CANH-024, CANH-025, CANH-026, CANH-027, CANH-029, CANH-034, CANH-036, CANH-044; Lỗi không; Chờ QA không. Đạt ≥70: 643 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 55 · Tổng: 698. Kế tiếp: ?.

### Lưu ý khi quay phim (24/12/2026)

- **Bối cảnh:** `Scene["muc_sang"]` chỉ đổi đèn và trời, không tự đổi phơi sáng. Đặt tay theo `bu_sang_theo_muc` trong `status.json` của từng cảnh.
- **CANH-029:** `Scene["quan_1"]` = 0 mở lối tây (đường máy quay đi lối này), = 1 mở lối đông.
- **Khói, lửa (KX):** tệp VDB không nằm trong git. Tải kho về phải chạy lệnh ở `dung_lai_bo_nho_dem` trong `status.json` một lần trước khi mở `.blend`.
- **KX-033 (Trâu Sắt tan thành bụi):** dùng dáng MAY-001, khớp phim 55. Phim 53 và 54 cần thêm bản MAY-008: gọi `xe_roi(D, ma='MAY-008')` trong `cong-cu/v2/kx/kx_032.py` rồi dựng lại.
- **KX-031 (vụ nổ lớn):** ưu tiên bản a. Bản b nhìn từ trên cao trông hơi giống mô hình thu nhỏ; thành phố chưa có hậu quả sau vụ nổ.
- **KX-034 (laser):** ở hai lớp tách, tia gần như trắng. Khi ghép phải nhuộm lại màu: địch xanh lạnh, ta cam.
- **Xe phải sửa trước cảnh chuyển động:** MAY-057 (tay đào chạm mũi khoan), 058 (cửa trái mở vào trong), 062 (cửa rơi, két nước), 065 (trục trước lệch 5 cm), 070 (bàn tay hở 13 cm).
- **MAY-077** bay cao ít nhất 1,5 m. **MAY-043, 044, 045, 060** bước tại chỗ, phải dời theo quãng đường khi quay.
- **Âm thanh nên nghe trước khi dùng:** SFX-013, SFX-038 (71 điểm), SFX-081 (loa điện thoại gần như không nghe được), SFX-042 biến thể 02 (giảm âm lượng), SFX-086 (không phát liền ba biến thể).
- **Bối cảnh đang dựng lại dù đã Đạt:** CANH-005, 006, 007, 008, 011, 013, 016, 018, 019, 020, 021, 022, 025, 027, 029, 030, 031, 032, 035, 036, 037, 038, 040, 041, 042, 043, 044. Mã đã sửa, dựng xong phải kiểm lại nhẹ đường máy và chữ rồi mới thay bản cũ.
- V2 lô 154 (2026-12-24): Đạt CANH-030, CANH-031, CANH-032, CANH-033, CANH-035, CANH-037, CANH-040, CANH-042; Lỗi không; Chờ QA không. Đạt ≥70: 651 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 47 · Tổng: 698. Kế tiếp: ?.
- **CANH-033 (đê, nước dâng):** dừng mức nước ở +6,0 m (khung 19), cao hơn thì nước đứng thành vách. Kéo đường máy quay ra khoảng 400 khung để không quá nhanh.
- **Xe đỗ trong bối cảnh dựng trước 22 giờ ngày 24/12:** bánh vẫn quay tại chỗ. Gỡ hoạt cảnh của xe trước khi quay cận.
- V2 lô 155 (2026-12-24): Đạt CANH-007, CANH-008, CANH-011, CANH-028, CANH-038, CANH-039, CANH-041, CANH-043, CANH-019; Lỗi không; Chờ QA không. Đạt ≥70: 660 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 38 · Tổng: 698. Kế tiếp: ?.
- V2 lô 156 (2026-12-24): Đạt KX-027, KX-029, KX-030; Lỗi không; Chờ QA không. Đạt ≥70: 663 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 35 · Tổng: 698. Kế tiếp: ?.
- V2 lô 157 (2026-12-24): Đạt KX-033, KX-034, KX-028, KX-031; Lỗi không; Chờ QA không. Đạt ≥70: 667 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 31 · Tổng: 698. Kế tiếp: ?.
- V2 lô 158 (2026-12-25): Đạt NGUOI-002; Lỗi không; Chờ QA không. Đạt ≥70: 668 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 30 · Tổng: 698. Kế tiếp: ?.
- V2 lô 159 (2026-12-25): Đạt NGUOI-003, NGUOI-004; Lỗi không; Chờ QA không. Đạt ≥70: 670 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 28 · Tổng: 698. Kế tiếp: ?.
- V2 lô 160 (2026-12-25): Đạt KX-020, KX-032; Lỗi không; Chờ QA không. Đạt ≥70: 672 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 26 · Tổng: 698. Kế tiếp: ?.
- V2 lô 161 (2026-12-25): Đạt NGUOI-008; Lỗi không; Chờ QA không. Đạt ≥70: 673 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 25 · Tổng: 698. Kế tiếp: ?.
- V2 lô 162 (2026-12-25): Đạt NGUOI-006, NGUOI-007; Lỗi không; Chờ QA không. Đạt ≥70: 675 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 23 · Tổng: 698. Kế tiếp: ?.
- V2 lô 163 (2026-12-25): Đạt NGUOI-005, NGUOI-009; Lỗi không; Chờ QA không. Đạt ≥70: 677 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 21 · Tổng: 698. Kế tiếp: ?.
- V2 lô 164 (2026-12-25): Đạt NGUOI-010, NGUOI-011; Lỗi không; Chờ QA không. Đạt ≥70: 679 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 19 · Tổng: 698. Kế tiếp: ?.
- V2 lô 165 (2026-12-25): Đạt NGUOI-012; Lỗi không; Chờ QA không. Đạt ≥70: 680 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 18 · Tổng: 698. Kế tiếp: ?.
- V2 lô 166 (2026-12-25): Đạt NGUOI-015; Lỗi không; Chờ QA không. Đạt ≥70: 681 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 17 · Tổng: 698. Kế tiếp: ?.
- V2 lô 167 (2026-12-25): Đạt NGUOI-013, NGUOI-014; Lỗi không; Chờ QA không. Đạt ≥70: 683 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 15 · Tổng: 698. Kế tiếp: ?.
- V2 lô 168 (2026-12-25): Đạt NGUOI-016; Lỗi không; Chờ QA không. Đạt ≥70: 684 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 14 · Tổng: 698. Kế tiếp: ?.
- V2 lô 169 (2026-12-25): Đạt NGUOI-018; Lỗi không; Chờ QA không. Đạt ≥70: 685 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 13 · Tổng: 698. Kế tiếp: ?.
- V2 lô 170 (2026-12-25): Đạt NGUOI-017, NGUOI-020; Lỗi không; Chờ QA không. Đạt ≥70: 687 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 11 · Tổng: 698. Kế tiếp: ?.
- V2 lô 171 (2026-12-25): Đạt NGUOI-019, NGUOI-023; Lỗi không; Chờ QA không. Đạt ≥70: 689 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 9 · Tổng: 698. Kế tiếp: ?.
- V2 lô 172 (2026-12-25): Đạt NGUOI-024, NGUOI-025; Lỗi không; Chờ QA không. Đạt ≥70: 691 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 7 · Tổng: 698. Kế tiếp: ?.
- V2 lô 173 (2026-12-25): Đạt NGUOI-026, NGUOI-027; Lỗi không; Chờ QA không. Đạt ≥70: 693 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 5 · Tổng: 698. Kế tiếp: ?.
- V2 lô 174 (2026-12-25): Đạt NGUOI-028, NGUOI-029; Lỗi không; Chờ QA không. Đạt ≥70: 695 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 3 · Tổng: 698. Kế tiếp: ?.
- V2 lô 175 (2026-12-25): Đạt DAOCU-064; Lỗi không; Chờ QA không. Đạt ≥70: 695 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 3 · Tổng: 698. Kế tiếp: ?.
- V2 lô 176 (2026-12-25): Đạt VL-025, VL-034, VL-046; Lỗi không; Chờ QA không. Đạt ≥70: 695 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 3 · Tổng: 698. Kế tiếp: ?.
- V2 lô 177 (2026-12-25): Đạt NGUOI-030; Lỗi không; Chờ QA không. Đạt ≥70: 696 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 2 · Tổng: 698. Kế tiếp: ?.
- V2 lô 180 (2026-12-25): Đạt KX-027, KX-029, KX-030; Lỗi không; Chờ QA không. Đạt ≥70: 696 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 2 · Tổng: 698. Kế tiếp: ?.
- V2 lô 181 (2026-12-25): Đạt NGUOI-031; Lỗi không; Chờ QA không. Đạt ≥70: 697 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 1 · Tổng: 698. Kế tiếp: ?.
- **Tình trạng 25/12/2026 09:05 UTC:** 697/698 Đạt V2. Còn NGUOI-032 (lần 1 được 66: mũ hở cổ, tóc chui mũ, đáy quần; mã đã sửa, đang dựng lại để chấm lần 2). KX-027, 029, 030 bản dựng lại đã chấm và thay bản cũ. Bối cảnh dựng lại theo danh sách ở trên: dựng xong từng món thì chấm nhẹ rồi mới thay; bản cũ trong git vẫn là bản Đạt, dừng giữa chừng không mất gì.
- V2 lô 182 (2026-12-25): Đạt CANH-005, CANH-006; Lỗi không; Chờ QA không. Đạt ≥70: 697 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 1 · Tổng: 698. Kế tiếp: ?.
- V2 lô 183 (2026-12-25): Đạt CANH-013, CANH-016, CANH-018, CANH-020; Lỗi không; Chờ QA không. Đạt ≥70: 697 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 1 · Tổng: 698. Kế tiếp: ?.
- V2 lô 184 (2026-12-25): Đạt CANH-021; Lỗi không; Chờ QA không. Đạt ≥70: 697 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 1 · Tổng: 698. Kế tiếp: ?.
- V2 lô 185 (2026-12-25): Đạt CANH-022; Lỗi không; Chờ QA không. Đạt ≥70: 697 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 1 · Tổng: 698. Kế tiếp: ?.
- V2 lô 186 (2026-12-25): Đạt CANH-025, CANH-027; Lỗi không; Chờ QA không. Đạt ≥70: 697 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 1 · Tổng: 698. Kế tiếp: ?.
- V2 lô 187 (2026-12-25): Đạt CANH-029, CANH-036, CANH-044; Lỗi không; Chờ QA không. Đạt ≥70: 697 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 1 · Tổng: 698. Kế tiếp: ?.
- V2 lô 188 (2026-12-25): Đạt NGUOI-032; Lỗi không; Chờ QA không. Đạt ≥70: 698 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 0 · Tổng: 698. Kế tiếp: ?.
- **HOÀN THÀNH V2 25/12/2026:** 698/698 Đạt, xem `bao-cao/v2/HOAN-THANH-V2.md`. 27 bối cảnh và 3 kỹ xảo trong danh sách dựng lại đã chấm lại và thay xong ở lô 180–192; không còn việc nào đang chạy. Chủ dự án duyệt gộp `lam-v2` vào `main` ngày 25/12/2026. Kế tiếp: chờ lệnh làm phim số 1.
- V2 lô 189 (2026-12-25): Đạt CANH-030, CANH-031, CANH-032; Lỗi không; Chờ QA không. Đạt ≥70: 698 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 0 · Tổng: 698. Kế tiếp: ?.
- V2 lô 190 (2026-12-25): Đạt CANH-035, CANH-037, CANH-040, CANH-042; Lỗi không; Chờ QA không. Đạt ≥70: 698 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 0 · Tổng: 698. Kế tiếp: ?.
- V2 lô 191 (2026-12-25): Đạt CANH-007, CANH-008, CANH-011, CANH-019; Lỗi không; Chờ QA không. Đạt ≥70: 698 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 0 · Tổng: 698. Kế tiếp: ?.
- V2 lô 192 (2026-12-25): Đạt CANH-038, CANH-041, CANH-043, CANH-006; Lỗi không; Chờ QA không. Đạt ≥70: 698 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 0 · Tổng: 698. Kế tiếp: ?.
- V2 lô 193 (2026-12-25): Đạt GIONG-023, GIONG-024, GIONG-025; Lỗi không; Chờ QA không. Đạt ≥70: 701 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 4 · Tổng: 705. Kế tiếp: NGUOI-033.
- V2 lô 194 (2026-12-25): Đạt NGUOI-033, NGUOI-035; Lỗi không; Chờ QA không. Đạt ≥70: 703 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 2 · Tổng: 705. Kế tiếp: NGUOI-034.
- V2 lô 195 (2026-12-25): Đạt NGUOI-034, NGUOI-036; Lỗi không; Chờ QA không. Đạt ≥70: 705 · Lỗi: 0 · Chờ QA: 0 · Còn lại: 0 · Tổng: 705. Kế tiếp: NGUOI-021 gói b, c.

- **Bổ sung 25/12/2026, chủ dự án duyệt, đã xong:** kho 705 món, 705 Đạt từ 70. Mới: NGUOI-033 bé trai 73, 034 bé gái 72, 035 bà cụ 74, 036 ông cụ 76; GIONG-023 78, 024 79, 025 76 (chấm bằng máy, chưa có người nghe). NGUOI-021 và 022 mỗi mã 8 người: gói `them-b` (người 4 đến 6), `them-c` (người 7, 8), điểm 81, 82, 78, 77. Đám đông: không xếp nam 1, 4, 7 cạnh nhau, nữ 1, 5, 7, 8 cạnh nhau. Ảnh: `bao-cao/v2/bo-sung-nhan-vat.jpg`. Phim số 1 vẫn chờ lệnh chủ dự án.
- **31/12/2026:** chép từ `youtube-phimtruong` bộ đọc thoại giận, gấp gáp và ba công cụ soát vào `cong-cu/soat/` (chủ dự án duyệt, kèm ghi công ViSEC). Đã chạy thử, xem README trong đó. Ảnh Muse bên repo đó chưa lấy vì chưa rõ quyền thương mại. Phim số 1 vẫn chờ lệnh chủ dự án.
- Chủ dự án duyệt giọng giận, gấp gáp cho các câu căng thẳng của Khải ở phim 1 và cho gộp nhánh làm việc vào `main`. Khi có lệnh "Quay phim 1": sửa diễn xuất của Khải, đọc lại các câu căng bằng `cong-cu/soat/vieneu_rust.py`, rồi quay 103 góc.
