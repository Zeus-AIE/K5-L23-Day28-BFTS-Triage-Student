# Tóm tắt sửa nhãn (`ket-qua/fixes.csv`) · Nhóm BFTS (`P3` – Nguyễn Thế Phách)

- **Tổng số ca `LBL` tiếp nhận:** 11/40 episode từ `ket-qua/triage.json`.
- **Tổng số thao tác trong `ket-qua/fixes.csv`:** **13/30 thao tác** (kiểm tra hợp lệ 13/13 từ trên xuống trên `error_triage.html`, chỉ dựa trên bằng chứng LiDAR, không sửa theo v2):
  1. **Tráo ID nhãn (`01-id-L1329-38`, `01-id-L1324-38` — 4 dòng):** `split` track `1329` và `1324` tại frame `38` (tạo ID mới `30001`, `30002`), sau đó `merge` lại đúng quỹ đạo vật lý trên LiDAR (`1329 ← 30002`, `1324 ← 30001`).
  2. **Sai class (`01-cls-L1116-0` — 1 dòng):** `set_class` track `1116` (`sequence_01`) về class `1` (Car), căn cứ cụm điểm LiDAR tại `f4` đo `4.40 × 1.52 m` (cỡ xe con, không phải Truck).
  3. **Sai kích thước (`04-size-L1351-30` — 1 dòng):** `set_size` track `1351` (`sequence_04`) về `3.95 × 1.82 × 1.58 m`, căn cứ cụm điểm LiDAR tại `f32` dài `3.73 m`, rộng `1.84 m` (nhãn cũ phồng lên `5.36 × 2.43 × 2.09 m`).
  4. **Hộp nhãn chồng trùng (`01-id-P20318-58`, `01-id-P20271-54`, `01-id-L1404-56` — 2 dòng):** `delete_label` 2 track nhãn trùng `1385` (`f48–55`) và `1434` (`f56–59`) trên `sequence_01` do chồng trực tiếp lên xe đỗ `L1404`.
  5. **Ngược hướng yaw (`01-yaw-L1121-0` — 5 dòng):** `set_yaw` track `1121` (`sequence_01`) tại `f0–f4` về `1.55 rad` (`88.8°`), căn cứ hướng chuyển động thực tế của xe trên LiDAR (`4.94 m/s`, nhãn cũ ghi `-90.3°`).
  6. **3 ca `fp` thiếu hộp nhãn (`01-fp-P20006-0`, `03-fp-P20187-25`, `04-fp-P20161-21`):** Không tạo dòng trong `fixes.csv` do định dạng không hỗ trợ lệnh `add_label`; ghi nhận vào danh sách lỗi nhãn cần bổ sung ở bước hậu kiểm.
