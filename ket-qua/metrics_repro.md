# Tái lập số liệu — Nhóm BFTS

- Người phụ trách: **P1 — Lã Thái Hòa (`2A202603069`)**, Trưởng đánh giá
- Gói dữ liệu: `student_pack/` (đã kiểm `python check_setup.py` → `Sẵn sàng.`)

Lệnh đã chạy (dán nguyên văn):

```sh
python -m evalkit --metrics all --v1
python -m evalkit --metrics all
python -m evalkit --metrics all --v1 --iou 0.1
python -m evalkit --metrics all --iou 0.1
python -m evalkit --metrics all --v1 --iou 0.5
python -m evalkit --metrics all --iou 0.5
python -m evalkit --metrics all --v1 --iou 0.7
python -m evalkit --metrics all --iou 0.7
python -m evalkit --metrics all --v1 --consecutive-idsw
python -m evalkit --metrics all --consecutive-idsw
```

## Gộp 5 sequence

| Chỉ số | Bản | Đội mô hình công bố | Nhóm đo | Chênh lệch | Tử số / mẫu số (hoặc cách đếm) | Giải thích chênh lệch |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Recall | v1 | 83,4% (`0,8338`) | 83,4% (`83,38%`) | 0,0 điểm % | `5683/6816` | Khớp hoàn toàn theo giao thức gộp micro (`sum(TP)/sum(n_gt)`). |
| Recall | v2 | 79,8% (`0,7978`) | 79,8% (`79,78%`) | 0,0 điểm % | `5438/6816` | Khớp hoàn toàn; v2 mất `245` TP (`-3,59` điểm % chính xác, hiển thị `-3,6` điểm %). |
| Precision | v1 | 96,8% (`0,9683`) | 96,8% (`96,83%`) | 0,0 điểm % | `5683/5869` | Khớp hoàn toàn (`sum(TP)/sum(n_pred)`). |
| Precision | v2 | 95,9% (`0,9586`) | 95,9% (`95,86%`) | 0,0 điểm % | `5438/5673` | Khớp hoàn toàn; mức giảm thực là `-0,97` điểm % (làm tròn thành `-1,0` điểm % trên thẻ báo cáo). |
| IDSW | v1 | 49 | 49 | 0 | Đếm lần đổi `pred_id` trên mỗi track nhãn giữa 2 lần khớp (`consecutive_idsw=False`) | Khớp hoàn toàn (`27` nếu bật `--consecutive-idsw`). |
| IDSW | v2 | 94 | 94 | 0 | Đếm lần đổi `pred_id` trên mỗi track nhãn giữa 2 lần khớp (`consecutive_idsw=False`) | Khớp hoàn toàn; tăng `+45` lần (`+91,8%`; `51` nếu bật `--consecutive-idsw`). |
| Frag | v1 | 207 | 207 | 0 | Tổng `(số đoạn frame khớp liên tiếp − 1)` trên từng track nhãn có ≥ 1 lần khớp | Khớp hoàn toàn. |
| Frag | v2 | 225 | 225 | 0 | Tổng `(số đoạn frame khớp liên tiếp − 1)` trên từng track nhãn có ≥ 1 lần khớp | Khớp hoàn toàn; tăng `+18` đoạn đứt (`+8,7%`). |

## Theo sequence (v1)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall | Precision | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sequence_01` | 1662 | 1450 | 1431 | 86,1% (`1431/1662`) | 98,7% (`1431/1450`) | 18 | 57 |
| `sequence_02` | 1079 | 987 | 987 | 91,5% (`987/1079`) | 100,0% (`987/987`) | 0 | 26 |
| `sequence_03` | 1155 | 1006 | 869 | 75,2% (`869/1155`) | 86,4% (`869/1006`) | 12 | 33 |
| `sequence_04` | 1422 | 1125 | 1110 | 78,1% (`1110/1422`) | 98,7% (`1110/1125`) | 10 | 50 |
| `sequence_05` | 1498 | 1301 | 1286 | 85,8% (`1286/1498`) | 98,8% (`1286/1301`) | 9 | 41 |
| **GỘP** | **6816** | **5869** | **5683** | **83,4% (`5683/6816`)** | **96,8% (`5683/5869`)** | **49** | **207** |

## Theo sequence (v2)

| Sequence | Số hộp nhãn | Số hộp dự đoán | TP | Recall | Precision | IDSW | Frag |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sequence_01` | 1662 | 1378 | 1350 | 81,2% (`1350/1662`) | 98,0% (`1350/1378`) | 25 | 62 |
| `sequence_02` | 1079 | 941 | 931 | 86,3% (`931/1079`) | 98,9% (`931/941`) | 11 | 32 |
| `sequence_03` | 1155 | 969 | 825 | 71,4% (`825/1155`) | 85,1% (`825/969`) | 22 | 34 |
| `sequence_04` | 1422 | 1099 | 1071 | 75,3% (`1071/1422`) | 97,5% (`1071/1099`) | 20 | 54 |
| `sequence_05` | 1498 | 1286 | 1261 | 84,2% (`1261/1498`) | 98,1% (`1261/1286`) | 16 | 43 |
| **GỘP** | **6816** | **5673** | **5438** | **79,8% (`5438/6816`)** | **95,9% (`5438/5673`)** | **94** | **225** |

**Nhận xét nhanh theo sequence:**
1. **Cả `5/5` sequence đều giảm Recall và tăng IDSW** ở v2 (`sequence_02`: Recall giảm `-5,2` điểm % từ `91,5% → 86,3%` và IDSW tăng từ `0 → 11`; `sequence_01`: giảm `-4,9` điểm % và IDSW `18 → 25`; `sequence_03`: giảm `-3,8` điểm % và IDSW `12 → 22`; `sequence_04`: giảm `-2,8` điểm % và IDSW `10 → 20`; `sequence_05`: giảm `-1,6` điểm % và IDSW `9 → 16`).
2. **`sequence_03` có Precision bất thường ở cả hai bản (`86,4%` ở v1 và `85,1%` ở v2)** trong khi `4` sequence còn lại đều đạt `97,5%–100,0%` → cho thấy `sequence_03` có cụm lỗi không phụ thuộc riêng v2 (được tách ở bước cắt lát [slices.md](slices.md)).

## Giao thức đã kiểm

- **Ngưỡng IoU:** `BEV IoU ≥ 0,3` (bỏ qua cao độ `z` và chiều cao `h`).
- **Cách khớp:** Khớp tham lam (greedy) 1-1 theo cặp có BEV IoU cao nhất trước trong từng frame (hòa thì theo thứ tự chỉ số nhãn rồi dự đoán).
- **Có xét class không:** Không (`class_agnostic = true` trong `model_report.json`); nghĩa là dự đoán sai class vẫn được tính vào TP nếu BEV IoU `≥ 0,3`.
- **Cách gộp sequence:** Gộp micro (cộng tử số và mẫu số của 5 sequence rồi mới chia). Nếu tính trung bình cộng 5 sequence (macro), Recall v1 = `83,34%`, Recall v2 = `79,69%` (chênh `-3,65` điểm %), gần như không đổi.
- **Đối chiếu số công bố & kiểm độ nhạy giao thức:** Toàn bộ số đo của nhóm khớp `0` sai lệch với `student_pack/model_report.json`. Thử thay đổi một yếu tố giao thức mỗi lần cho thấy xu hướng v2 kém hơn v1 là **bền vững** qua mọi ngưỡng:

| Cấu hình thử | Recall v1 | Recall v2 | Δ Recall (v2 − v1) | Precision v1 → v2 | IDSW v1 → v2 | Frag v1 → v2 |
| --- | --- | --- | ---: | --- | ---: | ---: |
| `--iou 0.1` | 83,69% (`5704/6816`) | 80,09% (`5459/6816`) | `-3,59` điểm % | `97,19% → 96,23%` | `51 → 96` | `204 → 222` |
| `--iou 0.3` *(chuẩn)* | 83,38% (`5683/6816`) | 79,78% (`5438/6816`) | `-3,59` điểm % | `96,83% → 95,86%` | `49 → 94` | `207 → 225` |
| `--iou 0.3 --consecutive-idsw` | 83,38% (`5683/6816`) | 79,78% (`5438/6816`) | `-3,59` điểm % | `96,83% → 95,86%` | `27 → 51` | `207 → 225` |
| `--iou 0.5` | 82,13% (`5598/6816`) | 78,62% (`5359/6816`) | `-3,51` điểm % | `95,38% → 94,47%` | `48 → 92` | `221 → 233` |
| `--iou 0.7` | 70,31% (`4792/6816`) | 66,15% (`4509/6816`) | `-4,15` điểm % | `81,65% → 79,48%` | `47 → 87` | `345 → 329` |

- Tại `--iou 0.7`, độ chính xác định vị của cả hai bản đều rớt mạnh (`-13,1` đến `-13,6` điểm % Recall), nhưng v2 vẫn thấp hơn v1 `-4,15` điểm %.
- Tại `--consecutive-idsw`, số IDSW giảm gần một nửa (`49 → 27` ở v1 và `94 → 51` ở v2), cho thấy gần một nửa số lần đổi ID xảy ra sau ít nhất 1 frame mất dấu (`miss`), nhưng tỷ lệ tăng gần gấp đôi từ v1 sang v2 (`+88,9%`) vẫn giữ nguyên.
