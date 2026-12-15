# Báo cáo cá nhân · Day 28

- **MSSV:** `2A202603133`
- **Họ và tên:** Nguyễn Huy Vượng
- **Mã nhóm và vai trò:** `BFTS` — `P5` (Điều phối, cả buổi 0–180′)

## Việc đã thực hiện

- **T1 (0–10′) & Chuẩn bị:** Kiểm tra môi trường Python/`evalkit`, giải nén `student_pack/`, xác nhận `python check_setup.py` đạt `Sẵn sàng.`, theo dõi tiến độ, quyền truy cập repo và quy tắc bảo mật dữ liệu VinFast (`TEAM.md`).
- **T4 (45–90′):** Phân loại 8 episode được phân công (`#33–#40` trong `ket-qua/sample40.json`: 5 `miss`, 3 `fp`), kiểm chứng BEV và gửi phần `triage.json` cho `P2` hợp nhất đủ 40/40 (`MDL` 18 · `LBL` 11 · `SNS` 10 · `PRC` 1) trong `ket-qua/triage.json`; tham gia phản biện chéo nhóm `#1–#5`.
- **T5 (90–110′):** Tiếp nhận `ket-qua/fixes.csv` (13/30 thao tác hợp lệ tuần tự) từ `P3`, kiểm tra `git status --short` bảo đảm không lọt dữ liệu cấm, tạo và push tag **`fixes-d28`** đúng mốc phút 110.
- **T6 (110–135′):** Chủ trì dàn trang 6 slide `ket-qua/present.pdf` (gồm 5 slide chính + Slide 6 phần nâng cao CVAT Track Guard), rà soát đủ danh sách tệp T1–T6 theo `SUBMISSION.md`, tạo và push tag **`nop-d28`** cùng nhánh nộp trước phút 135.
- **T7 (135–180′):** Điều phối trình bày 6′ + chất vấn chéo 2′ và hoàn thành exit ticket cá nhân.

## Kiểm chứng và điều đã học

- **Kết quả đã kiểm chứng:** Tự đối chiếu dữ liệu tổng hợp giữa `ket-qua/triage.json` (40/40 episode), `ket-qua/fixes.csv` (13/30 thao tác: 5 `set_yaw`, 2 `split`, 2 `merge`, 2 `delete_label`, 1 `set_class`, 1 `set_size`) và số liệu cắt lát trong `ket-qua/slices.md` (`99,2%` = `243/245` TP mất ở v2 có `≥ 8` điểm LiDAR; Class 5 tụt `−40,2` điểm % từ `84,5% → 44,3%`; `Recall VRU ×2` tụt `−5,4` điểm % so với `−3,6` điểm % thường). Kiểm tra Git trước mỗi mốc nộp xác nhận `student_pack/` và mọi tệp nháp đều nằm ngoài Git.
- **Điều đã học:** Không thể dựa vào một con số recall gộp duy nhất để kết luận nguyên nhân suy giảm mô hình — chỉ khi kết hợp cắt lát (`n_points`, `class`, khoảng đứt dữ liệu), làm việc theo đơn vị episode có bằng chứng định lượng và sửa nhãn dựa hoàn toàn trên LiDAR thì mới tách rạch ròi lỗi mô hình (`MDL`), lỗi nhãn (`LBL`), cảm biến (`SNS`) và quy trình (`PRC`) mà không bị thiên lệch theo mô hình.
