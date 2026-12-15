# Báo cáo cá nhân · Day 28

- **MSSV:** `2A202603167`
- **Họ và tên:** Trịnh Đức Mạnh
- **Mã nhóm và vai trò:** `BFTS` — `P4`, **Trưởng báo cáo** (dẫn chặng T6)

## Việc đã thực hiện

- **Chặng T4 (Phân loại mẫu `#25–#32` & phản biện chéo `#33–#37`):**
  - Trực tiếp phân tích và gán nguyên nhân gốc kèm bằng chứng số cho 8 episode phụ trách `#25–#32` (`6 miss`, `2 fp`: `2 MDL`, `1 LBL`, `5 SNS`) và phản biện chéo 5 episode `#33–#37` (`3 miss`, `2 fp`: `2 LBL`, `3 SNS`) của `P5`, gửi `P2` hợp nhất thành bản cuối `40/40` tại [ket-qua/triage.json](../../ket-qua/triage.json) (`18 MDL`, `11 LBL`, `10 SNS`, `1 PRC`, khớp 1-1 với [ket-qua/sample40.json](../../ket-qua/sample40.json)).
- **Chặng T6 (Dẫn chặng Báo cáo & Quyết định):**
  - Tiếp nhận số liệu tái lập, cắt lát và bảng Recall có trọng số `VRU ×2` (kèm độ nhạy 3 mức) từ `P1` ([metrics_repro.md](../../ket-qua/metrics_repro.md), [slices.md](../../ket-qua/slices.md)), bảng phân bố `40/40` episode từ `P2` ([triage.json](../../ket-qua/triage.json)) và tóm tắt 13 thao tác sửa nhãn đã chốt tag `fixes-d28` từ `P3` ([fixes.csv](../../ket-qua/fixes.csv), [fixes_summary.md](fixes_summary.md)).
  - Hoàn thiện báo cáo một trang gửi đội mô hình tại [report/team/group_report.md](group_report.md) (đủ giới hạn suy luận của mẫu ưu tiên loại lỗi, căn cứ 13 thao tác sửa nhãn, bảng phát hiện & khuyến nghị xếp ưu tiên, Recall có trọng số `VRU ×2` và báo cáo IDSW tách riêng).
  - Chốt bảng quyết định `Release / Hold / Rework` kèm điều kiện định lượng tại [ket-qua/decision.md](../../ket-qua/decision.md).
  - Phối hợp `P5` dựng bộ 6 slide trình bày tại [ket-qua/present.pdf](../../ket-qua/present.pdf) (gồm Slide 6 cho phần nâng cao **CVAT Track Guard** tại [cvat_features.md](../../ket-qua/cvat_features.md) và [cvat_track_guard.py](../../src/tinh-nang/cvat_track_guard.py)).

## Kiểm chứng và điều đã học

- **Kết quả đã kiểm và cách kiểm:**
  - Kiểm tra chéo toàn bộ số liệu tổng hợp giữa `P1`, `P2`, `P3` trước khi chốt báo cáo: Recall gộp v1 `83,4% (5683/6816)` → v2 `79,8% (5438/6816)` (`−3,6` điểm %, mất `245` TP), nhưng khi áp trọng số `VRU ×2` (`Class 4–5 = 2, Class 1–3 = 1`) mức suy giảm nới rộng lên **`−5,4` điểm %** (`83,5% [7231/8658] → 78,1% [6762/8658]`; mức 3 bậc `Class 5 = 3` giảm **`−7,4` điểm %**), nguyên nhân chính do `Class 5 (Pedestrian)` tụt `−40,2` điểm % (`441/522 → 231/522`, chiếm `85,7%` tổng TP mất; riêng lát `≥ 8` điểm tụt `−45,4` điểm % trên cả 5 sequence).
  - Đối chiếu nhất quán giữa phân bố mẫu `40/40` của `P2` (`18 MDL / 11 LBL / 10 SNS / 1 PRC`) với 13 thao tác sửa nhãn của `P3` (xử lý 8/11 ca `LBL`, tách riêng 3 ca thiếu hộp nhãn ngoài phạm vi `fixes.csv` thành khuyến nghị) và kết quả chạy thử `CVAT Track Guard` (`126,8 ms`, thu gọn `1763 → 154` track cần kiểm, `14 passed`).
- **Điều đã học:**
  - Không thể dựa vào một chỉ số gộp (`−3,6` điểm % Recall) hay nhân trực tiếp tỉ lệ trên mẫu ưu tiên 40 episode để quy nguyên nhân cho toàn bộ suy giảm: cần kết hợp đối chiếu v1 vs v2 theo từng lát trên toàn tập (`6816` hộp) với bằng chứng LiDAR từng episode mới tách rạch ròi phần suy giảm do mô hình (`MDL`: `Pedestrian`, co dài `Bus`, `IDSW`) khỏi nền lỗi cảm biến (`SNS`: mất điểm LiDAR phía sau xe), quy trình (`PRC`: `sequence_03 f22–25`) và nhãn (`LBL`).
