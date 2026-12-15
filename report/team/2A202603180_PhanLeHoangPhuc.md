# Báo cáo cá nhân · Day 28

- **MSSV:** `2A202603180`
- **Họ và tên:** Phan Lê Hoàng Phúc
- **Mã nhóm và vai trò:** `BFTS` — **Trưởng phân loại** (Dẫn chặng T4, bí danh `P2`)

## Việc đã thực hiện

- **Chặng T4 (Phân loại nguyên nhân gốc cho mẫu 40 episode):**
  - Thiết lập khung tiêu chí phân biệt `MDL` / `LBL` / `SNS` / `PRC` và quy chuẩn viết bằng chứng có số liệu định lượng cho toàn nhóm.
  - Phân loại trực tiếp nhóm 8 episode `#9–#16` và phản biện chéo nhóm 5 episode `#17–#21` trên `error_triage.html` kết hợp đối chiếu với kết quả v1 qua `evalkit`.
  - Hợp nhất và kiểm định bản cuối [ket-qua/triage.json](../../ket-qua/triage.json) đảm bảo đủ `40/40` episode khớp 1-1 với [ket-qua/sample40.json](../../ket-qua/sample40.json), không trùng lặp, `40/40` mục `evidence` đều có số liệu đo kiểm cụ thể.
  - Tổng hợp phân bố nguyên nhân gốc trên mẫu 40 episode của v2: **`18` MDL (45,0%)**, **`11` LBL (27,5%)**, **`10` SNS (25,0%)**, **`1` PRC (2,5%)**.
- **Bàn giao liên chặng:**
  - Chuyển danh sách `11` ca `LBL` (kèm nhóm lỗi: sai class, nhảy kích thước, lật yaw, nhãn chồng trùng, tráo ID nhãn và thiếu nhãn) sang `P3` để thực hiện chặng T5 (`ket-qua/fixes.csv`).
  - Chuyển bảng tổng hợp phân bố T4 và các phát hiện chính sang `P4` để tích hợp vào [report/team/group_report.md](group_report.md) và `ket-qua/decision.md`.

## Kiểm chứng và điều đã học

- **Kết quả đã kiểm và cách kiểm:**
  - Kiểm chứng toàn bộ `40/40` episode bằng hai lớp độc lập: (1) đối chiếu định lượng giữa v2 và v1 trên cùng track/frame (số điểm LiDAR, khoảng cách, bước nhảy kích thước/yaw, tương quan với khoảng đứt dữ liệu) và (2) kiểm tra tính hợp lệ cấu trúc của `ket-qua/triage.json` so với `ket-qua/sample40.json` (đủ `40/40` mã, không trùng, `100%` `evidence` có số).
  - Đặc biệt, với nhóm các episode `miss`/`id` có `0` điểm LiDAR, thay vì vội kết luận là nhãn thừa (`LBL`), đã kiểm tra chéo tỷ lệ hộp `0` điểm trên toàn bộ vùng phía sau xe theo từng frame và đối chiếu với v1. Kết quả cho thấy các hộp phía sau đồng loạt tụt về `0` điểm trong cùng một khung thời gian rồi phục hồi điểm đồng loạt, đồng thời cả v1 và v2 đều bỏ sót giống hệt nhau — từ đó xác nhận chính xác đây là lỗi vùng cảm biến (`SNS`, `10` ca) chứ không phải lỗi nhãn.
- **Điều đã học:**
  - **Không bao giờ gán nguyên nhân hàng loạt theo loại lỗi:** Trong cùng loại lỗi `id` (`16` episode trong mẫu) hay `size` (`5` episode) và `fp` (`5` episode), nguyên nhân gốc hoàn toàn khác nhau giữa `MDL`, `LBL` và `SNS`. Việc so sánh song song v1 vs v2 kết hợp kiểm tra ngữ cảnh đám mây điểm LiDAR là phép đo then chốt để không đổ oan cho mô hình (khi lỗi thực chất do nhãn chồng trùng/tráo ID hoặc vùng mất điểm cảm biến) và cũng không đổ oan cho nhãn (khi v2 tự cắt ngắn chiều dài xe buýt hoặc tráo ID giữa các xe tách biệt).
  - **Nhận thức rõ giới hạn mẫu ưu tiên loại lỗi:** Tỉ lệ `45,0% MDL / 27,5% LBL / 25,0% SNS / 2,5% PRC` trên mẫu 40 episode phản ánh cơ cấu lỗi của tập mẫu v2 chứ không thể nhân trực tiếp để quy phần suy giảm `-3,6` điểm % Recall; cần kết hợp với kết quả cắt lát trên toàn bộ `6816` hộp nhãn (T3) để đưa ra kết luận định lượng vững chắc.
