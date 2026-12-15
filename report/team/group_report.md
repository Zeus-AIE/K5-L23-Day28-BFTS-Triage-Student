# Báo cáo gửi đội mô hình — Nhóm BFTS

Một trang. Chỉ ghi số tổng hợp; không dán ảnh, nhãn hay số liệu từng hộp của dữ liệu VinFast.

## Kết luận ngắn (2 câu)

Nhóm tái lập khớp 100% số liệu công bố nhưng **bác bỏ kết luận của đội mô hình** rằng suy giảm recall v2 là do nhãn dữ liệu và v2 ổn định hơn ở xe lớn: **85,7% lượng TP mất đi (210/245 hộp)** tập trung vào **Class 5 (Pedestrian, tụt −40,2 điểm % từ 84,5% xuống 44,3%)**, đồng thời v2 cắt ngắn chiều dài xe buýt (Class 3) khoảng 36–39% và làm IDSW tăng gần gấp đôi (`49 → 94`, `+91,8%`). Nhóm đề xuất **Rework (chặn phát hành) đối với mô hình v2**, sửa song song sự cố quy trình `sequence_03` (`f22–25`) và bộ nhãn, đồng thời **Hold** việc chấm điểm trên vùng mất tín hiệu LiDAR phía sau xe (`SNS`).

## Suy giảm recall và phân loại nguyên nhân

Recall gộp v1 = **83,4%** (`5683/6816`), v2 = **79,8%** (`5438/6816`). Chênh lệch = **−3,6 điểm phần trăm** (chính xác `−3,59` điểm %, mất `245` TP). Precision v1 = `96,8%` (`5683/5869`), v2 = `95,9%` (`5438/5673`); IDSW tăng `49 → 94` (`+45`); Frag tăng `207 → 225` (`+18`). Xu hướng suy giảm bền vững qua mọi ngưỡng IoU (`0,1 / 0,3 / 0,5 / 0,7`).

| Nguyên nhân | Số episode trong mẫu v2 | Số đã phân loại dùng làm mẫu số | Tỉ lệ trong mẫu v2 |
| --- | ---: | ---: | ---: |
| **MDL** (Mô hình) | 18 | 40 | 45,0% |
| **LBL** (Nhãn) | 11 | 40 | 27,5% |
| **SNS** (Cảm biến) | 10 | 40 | 25,0% |
| **PRC** (Quy trình) | 1 | 40 | 2,5% |

**Giới hạn suy luận:** Mẫu `40/1009` episode của mã `BFTS` là **mẫu ưu tiên loại lỗi** (chọn trước tối đa 24 episode `id`/`cls`/`yaw`/`size`, rồi `miss`/`fp` dài ≥ 3 frame) và chỉ rút từ bản v2, nên **chưa đủ chứng cứ để quy trực tiếp phần chênh lệch recall −3,6 điểm % từ tỉ lệ mẫu 40**. Thay vào đó, khi đối chiếu trực tiếp cùng tập `6816` hộp nhãn giữa v1 và v2 ở bước cắt lát: nhóm `< 8` điểm LiDAR (`8,2% [73/888] → 8,0% [71/888]`, giải thích `71,9%` FN của v1) và cụm sau khoảng đứt `sequence_03 f22–25` (`5,9% [5/85]` ở cả 2 bản) chỉ kéo thấp recall nền chứ **không giải thích chênh lệch v1→v2**; ngược lại, **`99,2%` (`243/245` TP)** phần suy giảm của v2 rơi vào nhóm có `≥ 8` điểm LiDAR (`94,6% → 90,5%`), trong đó riêng **Class 5 `≥ 8` điểm** giảm `−45,4` điểm % (`433/458 → 225/458`) trên cả `5/5` sequence.

## Căn cứ sửa nhãn

`ket-qua/fixes.csv` (đã chốt tag `fixes-d28`) gồm **13/30 thao tác hợp lệ tuần tự** từ trên xuống trên `error_triage.html`, xuất phát từ `11` ca `LBL` trong `ket-qua/triage.json`, hoàn toàn dựa trên bằng chứng cụm điểm LiDAR và quỹ đạo (không sửa cho khớp v2):

- **Dòng 1–4 (`split` ×2, `merge` ×2):** Tách 2 track bị tráo ID tại `f38` (`sequence_01`, sinh ID mới `30001`, `30002`) rồi gộp lại đúng quỹ đạo vật lý mượt trên LiDAR (nhãn cũ nhảy đột ngột `10,1 m`).
- **Dòng 5 (`set_class`):** Đổi 1 track (`sequence_01`, 9 frame) từ `class 2` (Truck) về `class 1` (Car) do cụm điểm LiDAR tại `f4` chỉ đo `4,40 × 1,52 m`.
- **Dòng 6 (`set_size`):** Đưa 1 track ô tô (`sequence_04`, 5 frame) bị phình `5,36 × 2,43 × 2,09 m` (`lab_size_jump = 3,96 m²`) về `3,95 × 1,82 × 1,58 m` theo cụm điểm LiDAR tại `f32` (`3,73 × 1,84 m`).
- **Dòng 7–8 (`delete_label` ×2):** Xóa 2 đoạn track chồng trùng trực tiếp trên cùng một xe đỗ (`sequence_01`, `f48–55` và `f56–59`, ổn định 119–158 điểm LiDAR) gây nhiễu ID ở cả v1 và v2.
- **Dòng 9–13 (`set_yaw` ×5):** Chỉnh hướng ngược `−90,3°` về `1,55 rad` (`88,8°`) cho 5 frame (`f0–f4`, `sequence_01`) theo đúng hướng chuyển động thực tế `4,94 m/s` trên LiDAR.
- **Lỗi nhãn ngoài 6 phép sửa (khuyến nghị bổ sung):** 3 ca `fp` thiếu hộp nhãn trên vật thật có mật độ điểm LiDAR cao (trung vị `90`, `147` và `312,5` điểm) không sửa được do `fixes.csv` không hỗ trợ `add_label` — chuyển vào danh sách bổ sung nhãn hậu kiểm. *(Mức cải thiện chất lượng nhãn sẽ cập nhật sau khi coach trả điểm tổng hợp.)*

## Phát hiện

| # | Nguyên nhân gốc | Bằng chứng (số) | Khuyến nghị | Ưu tiên |
| --- | --- | --- | --- | --- |
| 1 | **MDL** — Suy thoái nặng trên `Pedestrian` (Class 5), cắt ngắn chiều dài `Bus` (Class 3), tăng IDSW & FP 0 điểm | Class 5 tụt **84,5% → 44,3%** (`−40,2` điểm %, `210/245` TP; `≥ 8` điểm tụt `−45,4` điểm % trên cả 5 seq); 4/4 ep `size` Class 3 trong mẫu bị v2 co dài 36–39%; IDSW tăng `49 → 94` (`93,3%` phần tăng nằm ngoài gap); 2/5 ep `fp` là ảo giác 0 điểm mới ở v2 | **Rework mô hình v2:** kiểm tra lại ngưỡng/head phát hiện Class 5, nhánh hồi quy chiều dài Class 3, bộ lọc điểm tối thiểu chống FP 0 điểm và thuật toán ghép ID của tracker | **P0 (Khẩn cấp)** |
| 2 | **SNS** — Vùng mất tín hiệu LiDAR phía sau xe kéo dài nhiều frame & điểm thưa ở xa | 10/40 ep mẫu (`8 miss`, `2 id`) rơi vào đợt mất sạch 0 điểm LiDAR phía sau ở `seq_01` (`f40–54`), `seq_04` (`f10–24`), `seq_05` (`f42–46`) hoặc chỉ có `7` điểm ở `47 m`; lát `< 8` điểm chỉ đạt `8,2% → 8,0%` (`71,9%` FN v1) | Tách riêng lát vùng mù LiDAR phía sau khỏi chỉ số chính khi đánh giá mô hình; kiểm tra log phần cứng/che khuất cảm biến và bổ sung camera-fallback | **P1 (Cao)** |
| 3 | **PRC** — Cụm lỗi đồng bộ đa-track ngay sau khoảng đứt dữ liệu `gap 21` (`sequence_03`) | `sequence_03 f22–25` sụp còn **5,9% (`5/85`)** ở cả v1 & v2 kèm `102`/`97` FP đồng loạt (`co_eps = 87`, bước nhảy bù ego `11,49 m`), kéo Precision cả `sequence_03` xuống `85,1%` (so với `97,5–98,9%` ở 4 seq kia) | Sửa pipeline đồng bộ timestamp/frame quanh khoảng đứt `ego = null` cho `sequence_03`; kích hoạt cảnh báo `prc_burst_frame` tự động trước khi đưa vào tập đánh giá | **P1 (Cao)** |
| 4 | **LBL** — Hộp trùng lặp, tráo ID, phình kích thước, sai class, lật yaw & thiếu nhãn | 11/40 ep mẫu (`27,5%`) là lỗi nhãn; đã khắc phục 8/11 ca bằng 13 thao tác `fixes.csv`, còn 3 ca thiếu nhãn (`90–312,5` điểm LiDAR) | Áp `fixes.csv`, bổ sung 3 track thiếu nhãn và triển khai cổng kiểm tra nội tại **CVAT Track Guard** (`src/tinh-nang/cvat_track_guard.py`, giảm `91,3%` track sạch cần mở kiểm trong `126,8 ms`) | **P2 (Trung bình)** |

## Recall có trọng số theo class

Chọn bộ trọng số chính **`VRU ×2`**: **Class 4 (`Cyclist`) = 2, Class 5 (`Pedestrian`) = 2**, **Class 1–3 (`Car/Truck/Bus`) = 1** vì người đi bộ và xe hai bánh là nhóm dễ bị tổn thương nhất (VRU) khi bị bỏ sót ở tầm gần–trung (`10–30 m`). Dùng cùng bộ trọng số và cách khớp `BEV IoU ≥ 0,3` (class-agnostic) cho cả v1 và v2:

| Phiên bản | Tổng trọng số hộp nhãn đã khớp | Tổng trọng số mọi hộp nhãn | Recall có trọng số (`VRU ×2`) | Recall thường |
| --- | ---: | ---: | ---: | ---: |
| v1 | `7231` | `8658` | **83,5%** (`83,52%`) | 83,4% (`5683/6816`) |
| v2 | `6762` | `8658` | **78,1%** (`78,10%`) | 79,8% (`5438/6816`) |
| **Chênh lệch (v2 − v1)** | **`−469`** | — | **`−5,4` điểm % (`−5,42`)** | **`−3,6` điểm % (`−3,59`)** |

*(Kiểm độ nhạy 3 mức — `Class 1–3 = 1, Class 4 = 2, Class 5 = 3`: v1 = `83,6% [7672/9180]` → v2 = `76,2% [6993/9180]`, giảm **`−7,4` điểm %**.)* So với recall thường (`−3,6` điểm %), mức suy giảm từ v1 sang v2 **nới rộng thêm 1,5 lần ở `VRU ×2` (`−5,4` điểm %) và hơn 2 lần ở mức 3 bậc (`−7,4` điểm %)**, khẳng định tác động an toàn nghiêm trọng hơn nhiều so với số gộp. **Báo IDSW riêng:** v1 = **`49`** lần đổi ID (liền kề: `27`) → v2 = **`94`** lần đổi ID (liền kề: `51`, tăng `+45` lần / `+91,8%`, tăng trên cả `5/5` sequence).

## Quyết định: **Rework** mô hình v2; **Rework** quy trình `sequence_03` (`f22–25`) & bộ nhãn; **Hold** lát vùng mù LiDAR (`SNS`)

Điều kiện mở cổng phát hành v2: Recall Class 5 `≥ 84,5%` (`≥ 92%` ở lát `≥ 8` điểm), hết lỗi co chiều dài Class 3 (lệch kích thước `< 1,3×`), IDSW gộp `≤ 55` và Precision ổn định `≥ 96,5%` sau xử lý cụm `sequence_03`. Chi tiết trong `ket-qua/decision.md`.
