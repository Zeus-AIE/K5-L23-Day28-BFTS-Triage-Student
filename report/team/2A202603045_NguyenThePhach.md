# Báo cáo cá nhân · Day 28

- **MSSV:** `2A202603045`
- **Họ và tên:** Nguyễn Thế Phách
- **Mã nhóm và vai trò:** `BFTS` — `P3` (**Trưởng sửa nhãn**, dẫn chặng T5)

## Việc đã thực hiện

- **Chặng T4 (Phân loại & Phản biện chéo):**
  - Phân loại 8/40 episode được giao (`#17–#24`: `4 id`, `3 size`, `1 yaw`) trên `error_triage.html` kèm bằng chứng có số, gửi `P2` hợp nhất vào [ket-qua/triage.json](../../ket-qua/triage.json).
  - Thực hiện phản biện chéo 5 episode (`#25–#29`) của `P4`.
- **Chặng T5 (Dẫn chặng & Sửa nhãn):**
  - Tiếp nhận 11 ca `LBL` từ [ket-qua/triage.json](../../ket-qua/triage.json), kiểm tra trực tiếp trên cụm điểm LiDAR (không sửa theo dự đoán v2) và chốt [ket-qua/fixes.csv](../../ket-qua/fixes.csv) gồm **13/30 thao tác hợp lệ** (`2 split`, `2 merge`, `1 set_class`, `1 set_size`, `2 delete_label`, `5 set_yaw`; 3 ca `fp` thiếu nhãn không sửa do không có lệnh `add_label`).

## Kiểm chứng và điều đã học

- **Kết quả đã kiểm & cách kiểm:**
  - Trong 8 episode `#17–#24`, đối chiếu số điểm LiDAR (`12–264` điểm), khoảng cách (`28.61–55.6 m`), `near_gap`, `iou` (`0.547–0.888`) và độ nhảy nhãn (`sz_jump`/`yaw_jump`), thu được: `5 MDL`, `1 LBL` (`#20`: nhảy kích thước `4.59 m`), `1 SNS` (`#18`: `12` điểm ở `42.96 m`), `1 PRC` (`#21`: `near_gap=True`, `co_eps=12`).
  - Toàn bộ 13 dòng trong `ket-qua/fixes.csv` đã được nạp kiểm tra trên tab 4 của `error_triage.html` và đạt trạng thái **hợp lệ 13/13** (đặc biệt kiểm tra đúng thứ tự ID mới `30001`, `30002` sau `split` trước khi `merge`).
- **Điều đã học:** Không thể kết luận nguyên nhân chỉ từ loại episode (`id`/`size`/`yaw`) mà phải dựa vào số đo LiDAR và ngữ cảnh chuỗi frame; khi sửa nhãn (`fixes.csv`), chỉ sửa theo bằng chứng LiDAR và kiểm tra thứ tự thực thi từ trên xuống để tránh lệch ID khi `split`/`merge`.
