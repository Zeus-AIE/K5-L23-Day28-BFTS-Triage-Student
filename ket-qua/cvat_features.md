# Tính năng CVAT cần có — Nhóm BFTS (Phần nâng cao)

- Người thực hiện: **P1 — Lã Thái Hòa (`2A202603069`)**, Nhóm `BFTS`
- Dữ liệu đối chiếu: Số liệu tổng hợp từ [metrics_repro.md](metrics_repro.md), [slices.md](slices.md) và phép đo trên `student_pack/` (`6816` hộp nhãn, `1763` track nhãn, `300` frame across `sequence_01`–`05`).

## Phần A · Danh sách 5 tính năng CVAT đề xuất (+4 điểm)

| # | Vấn đề (sequence / track / episode, kèm số) | Hành vi mong muốn trong CVAT | Ưu tiên và lý do | Đo trước / sau bằng gì |
| --- | --- | --- | --- | --- |
| 1 | Toàn gói có `1763` track nhãn (`6816` hộp) nhưng phần lớn lỗi nội tại tập trung ở nhóm nhỏ: `67` track lật `yaw > 90°`, `19` track toàn `0` điểm LiDAR, `18` track lệch dải chiều dài lớp, `12` track tự đổi class; riêng `sequence_03 f22–25` có `59/85` hộp `0` điểm do sự cố quy trình (`PRC`). Quỹ sửa chỉ có `30` thao tác dễ sửa nhầm theo mô hình. | Chạy **Cổng kiểm tra sức khỏe track 3D** trước khi đóng job (`Pre-submit Gate`): chỉ dùng nhãn + LiDAR + `ego.json` (không dùng dự đoán mô hình) để gắn cờ các track/frame vi phạm quy tắc nội tại, khóa vùng `PRC burst` (cảnh báo trước khi xóa/sửa), và kiểm định chống xóa hộp có `≥ 8` điểm LiDAR *(đã làm thật ở Phần B)*. | **P0 (Bắt buộc)** — Lọc ngay `91,3%` track sạch để reviewer tập trung đúng ca nghi nhãn, đồng thời chặn sớm việc sửa nhãn khớp dự đoán v2. | Tỉ lệ track/frame phải mở kiểm (`1763 → 154` track, `-91,3%`); số cờ nội tại Trước → Sau khi mô phỏng sửa; số thao tác chạm vùng `≥ 8` điểm LiDAR (`0` ca lọt). |
| 2 | Lỗi v2 tập trung thành chuỗi/cụm theo thời gian: `1009` episode v2 (`724 miss`, `124 id`, `36 size`) và các cụm đa-track đồng thời như `sequence_03 f22–25` (`5,9%` Recall, `97` FP ngay sau `gap 21`), `sequence_04 f20–24` (`52,7%`), `sequence_05 f44–46` (`52,0%`). Duyệt từng frame rời rạc rất dễ bỏ sót mẫu hình chuỗi. | Thêm bảng **Bản đồ nhiệt episode (`track × frame`)** ngay trong giao diện job CVAT với vạch đỏ đánh dấu khoảng đứt `ego = null`; bấm vào ô màu trên lưới sẽ nhảy thẳng tới đúng `(frame, track_id)` trong khung nhìn 3D BEV. | **P0** — Giúp phân biệt tức thì lỗi quy trình đa-track (`PRC` dọc theo cột frame) khỏi lỗi đơn track (`LBL`/`MDL`), giảm sai sót gán nhầm nguyên nhân. | Thời gian nhận diện cụm `PRC` (giây/sequence); tỉ lệ phân loại đúng giữa `PRC` và `LBL/MDL` quanh các sequence có khoảng đứt (`sequence_02`–`05`). |
| 3 | Phát hiện `12` track nhãn tự đổi `cls`, `18` track lệch kích thước lớp Ngày 24, `10` track xe cơ giới nhảy kích thước `> 1,5×` giữa hai lần xuất hiện liên tiếp, và `36` episode `size` ở v2. | Bổ sung nút **Khóa kích thước (`l, w, h`) & Khóa `class` theo track** ở panel thuộc tính: mặc định đồng bộ `l, w, h` và `class` cho toàn track cứng (`Car/Truck/Bus/Cyclist`); khi annotator sửa ở 1 keyframe vượt `±15%`, CVAT hiện hộp thoại hỏi *"Áp cho cả track hay tách track mới (`split`)?"*. | **P1** — Ngăn lỗi trôi kích thước và nhảy class giữa chừng trên vật thể cứng ngay tại bước gán nhãn gốc. | Số ca `cls_change` (`12 → 0`) và `size_jump_15_veh` (`10 → 0`) trên toàn lô sau khi bật khóa. |
| 4 | Nhóm hộp `< 8` điểm LiDAR (`888/6816` hộp) chỉ đạt Recall `8,2% (v1)` và `8,0% (v2)` — chiếm `71,9%` tổng FN của v1 (`815/1133`), trong đó `649` hộp có `0` điểm LiDAR nhưng vẫn khó phân biệt hộp ma (`LBL`) với bị che khuất (`SNS`) nếu không kéo từng frame. | Hiện **Badge `n_points` & đồ thị số điểm LiDAR theo frame** ngay cạnh mỗi dòng trong danh sách track CVAT; tô đỏ các frame có `0` điểm và cho phép lọc nhanh track có chuỗi `≥ 3` frame `0` điểm để kiểm tra bằng ảnh/BEV. | **P1** — Tách nhanh hộp ma không có vật thật khỏi vật đi vào vùng khuất tạm thời, tiết kiệm thao tác trong quỹ hạn chế. | Thời gian kiểm tra 1 track nghi hộp ma (giây/track); tỉ lệ xóa đúng hộp ma vs giữ nhầm hộp `0` điểm có vật thật bị che. |
| 5 | `Class 5 (Pedestrian)` sụt `-40,2` điểm % (`84,5% → 44,3%`, riêng `≥ 8` điểm giảm `-45,4` điểm %) và IDSW tăng `49 → 94` (`93,3%` phần tăng nằm ngoài gap). Nếu bật dự đoán mô hình trực tiếp không khóa dễ dẫn tới thiên lệch *"sửa nhãn cho khớp v2"*. | Thêm chế độ **Lớp phủ dự đoán chỉ-đọc (Read-Only Model Overlay)** cho phép bật/tắt so sánh v1 vs v2 cạnh hộp nhãn, đi kèm **Cổng nhật ký bằng chứng bắt buộc có số** (không cho lưu sửa nhãn hoặc chốt triage nếu thiếu con số LiDAR/khoảng cách). | **P2** — Cho phép đội QC dùng ngữ cảnh mô hình để phát hiện lỗi hệ thống mà vẫn giữ độc lập dữ liệu nhãn sạch. | Tỉ lệ sửa nhãn/triage đạt chuẩn có số liệu (`100%`); số cờ thiên lệch khớp mô hình (`0` ca xóa hộp `≥ 8` điểm không căn cứ). |

---

## Phần B · Tính năng đã làm và trình diễn (+6 điểm)

- **Tên tính năng:** **CVAT Track Guard** (hiện thực hóa Tính năng `#1` — Cổng kiểm tra sức khỏe track 3D, khóa vùng `PRC burst` & kiểm định chống thiên lệch `fixes.csv`).
- **Mã nguồn:** [src/tinh-nang/cvat_track_guard.py](src/tinh-nang/cvat_track_guard.py) và bộ kiểm thử [src/tinh-nang/test_cvat_track_guard.py](src/tinh-nang/test_cvat_track_guard.py).

### Cách chạy (≤ 5 dòng)

```sh
python src/tinh-nang/cvat_track_guard.py --scan
python src/tinh-nang/cvat_track_guard.py --dry-run-fixes ket-qua/fixes.csv
python -m pytest -q src/tinh-nang/test_cvat_track_guard.py tests
```

*(Tùy chọn xem mã track bị gắn cờ ngay trên máy khi mở CVAT / `error_triage.html`: thêm `--detail --top 15` vào lệnh `--scan`.)*

### Số liệu đo hiệu quả thực tế trên `student_pack/` (đo trực tiếp từ lệnh `--scan`)

- **Hiệu năng & mức thu hẹp khối lượng kiểm tra:**
  - Thời gian quét toàn bộ **`6816` hộp nhãn / `1763` track / `300` frame**: **`126,8 ms`** (~`0,13` giây).
  - Track cần ưu tiên mở kiểm: giảm từ **`1763` xuống `154` track (`8,7%`) — giảm `91,3%` khối lượng track sạch**.
  - Frame có xung đột tức thời hoặc vùng `PRC burst`: giảm từ **`300` xuống `87` frame (`29,0%`) — giảm `71,0%` số frame**.
- **Chi tiết 8 luật nội tại (không dùng dự đoán v1/v2) trên 5 sequence:**
  - `prc_burst_frame`: `25` frame (`sequence_03`: `17`, `sequence_04`: `5`, `sequence_05`: `3`)
  - `yaw_flip_veh` (xe cơ giới lật `> 90°` giữa 2 frame liền kề): `67` track
  - `zero_pts_run3_nonburst`: `40` track; `zero_pts_full_track`: `19` track
  - `size_outlier_cls` (lệch dải chiều dài lớp Ngày 24): `18` track; `size_jump_15_veh`: `10` track
  - `cls_change` (tự đổi class trong track): `12` track; `speed_25` (vận tốc bù `ego.json > 25 m/s`): `4` track
- **Kiểm thử tự động:** `python -m pytest -q src/tinh-nang/test_cvat_track_guard.py tests` đạt **`14 passed in 2,69s`** (gồm `5` bài kiểm thử mới cho cả 8 luật, kiểm định tuần tự `fixes.csv` với ID `split = 30000 + dòng`, cổng chống xóa hộp `≥ 8` điểm LiDAR, và `9` bài kiểm thử gốc của `evalkit`).

### Phạm vi đã chạy được và những gì chưa làm được
- **Đã chạy được:** Chạy độc lập ngay trên toàn bộ gói `student_pack/` (cả `--scan` toàn bộ hoặc từng `--seq`, lẫn `--dry-run-fixes` mô phỏng áp tuần tự `fixes.csv` và đếm cờ nội tại Trước → Sau mà không cần nhãn chuẩn hay dự đoán v2).
- **Chưa làm được:** Chưa đóng gói thành plugin/extension nhúng trực tiếp vào giao diện web CVAT; chưa đọc ảnh camera 2D (do `student_pack/` chỉ phát dữ liệu LiDAR & CSV); và các cờ `0` điểm LiDAR mới dừng ở mức khoanh vùng ưu tiên — chưa thể tự tách tuyệt đối hộp bị che khuất thật (`SNS`) khỏi hộp ma (`LBL`), vẫn cần con người mở BEV/ảnh xác nhận trước khi sửa.

### Kịch bản trình diễn trực tiếp ≤ 2 phút (Slide 6)
1. **0:00–0:35 · Quét tự động toàn lô (`--scan`):** Chạy `python src/tinh-nang/cvat_track_guard.py --scan`, chỉ ra thời gian `126,8 ms`, mức giảm `91,3%` track sạch (`1763 → 154`) và bảng `25` frame `prc_burst_frame` dồn ở `sequence_03` (`17` frame).
2. **0:35–1:25 · Kiểm định chống thiên lệch (`--dry-run-fixes`):** Chạy kiểm thử trên một tệp mẫu có `split` (sinh ID `30001`), xóa hộp `0` điểm giúp giảm cờ nội tại và kích hoạt cảnh báo `Chống khớp mô hình` khi thử xóa hộp có nhiều điểm LiDAR hoặc chạm vùng `PRC burst`.
3. **1:25–2:00 · Chốt bộ kiểm thử & giới hạn:** Chạy `python -m pytest -q src/tinh-nang/test_cvat_track_guard.py tests` (`14 passed`) và nêu rõ các phần chưa tự động hóa cần người xem BEV.
