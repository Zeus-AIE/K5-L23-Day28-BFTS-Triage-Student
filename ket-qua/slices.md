# Cắt lát & phân tích theo thời gian — Nhóm BFTS

- Người phụ trách: **P1 — Lã Thái Hòa (`2A202603069`)**, Trưởng đánh giá
- Phương pháp: Dùng cùng tập `6816` hộp nhãn của 5 sequence cho cả v1 và v2 (`python local/p1_analysis.py` dùng `evalkit`, ngưỡng `BEV IoU ≥ 0,3`, `lab_match >= 0`). Mọi lát bên dưới đều có mẫu số `b ≥ 34` (lát nhỏ nhất là `1–4 điểm` với `b = 34`, không có lát nào `< 30` mẫu).

## 1. Bảng cắt lát tổng hợp

| Nhóm lát | Lát | Định nghĩa | Recall v1 (a/b) | Recall v2 (a/b) | Chênh lệch (ΔTP) | Nhận xét |
| --- | --- | --- | ---: | ---: | ---: | --- |
| **Khoảng cách** | **0–10 m** | `hypot(x, y) < 10 m` | 92,3% (`492/533`) | 91,2% (`486/533`) | `-1,1` điểm % (`-6`) | Gần xe, giảm nhẹ |
| Khoảng cách | 10–20 m | `10 ≤ hypot(x, y) < 20 m` | 89,2% (`1044/1171`) | 80,8% (`946/1171`) | `-8,4` điểm % (`-98`) | Giảm mạnh nhất theo khoảng cách (`40,0%` tổng TP mất) |
| Khoảng cách | 20–30 m | `20 ≤ hypot(x, y) < 30 m` | 84,8% (`1077/1270`) | 79,1% (`1004/1270`) | `-5,7` điểm % (`-73`) | Suy giảm rõ |
| Khoảng cách | 30–40 m | `30 ≤ hypot(x, y) < 40 m` | 83,2% (`1157/1390`) | 78,9% (`1097/1390`) | `-4,3` điểm % (`-60`) | Suy giảm trung bình |
| Khoảng cách | 40–50 m | `40 ≤ hypot(x, y) < 50 m` | 83,1% (`828/996`) | 82,5% (`822/996`) | `-0,6` điểm % (`-6`) | Gần như giữ nguyên |
| Khoảng cách | ≥ 50 m | `hypot(x, y) ≥ 50 m` | 74,5% (`1085/1456`) | 74,4% (`1083/1456`) | `-0,1` điểm % (`-2`) | Thấp ở cả hai bản do xa/thưa điểm |
| **Class (1–5)** | Class 1 (`Car`) | `cls == 1` | 82,8% (`3808/4597`) | 82,4% (`3787/4597`) | `-0,5` điểm % (`-21`) | Ổn định giữa hai bản |
| Class (1–5) | Class 2 (`Truck`) | `cls == 2` | 91,0% (`202/222`) | 91,0% (`202/222`) | `0,0` điểm % (`0`) | Không đổi |
| Class (1–5) | Class 3 (`Bus`) | `cls == 3` | 80,6% (`125/155`) | 80,6% (`125/155`) | `0,0` điểm % (`0`) | Không đổi |
| Class (1–5) | Class 4 (`Cyclist`) | `cls == 4` | 83,9% (`1107/1320`) | 82,8% (`1093/1320`) | `-1,1` điểm % (`-14`) | Giảm nhẹ |
| **Class (1–5)** | **Class 5 (`Pedestrian`)** | `cls == 5` | **84,5% (`441/522`)** | **44,3% (`231/522`)** | **`-40,2` điểm % (`-210`)** | **Sụp đổ ở v2; chiếm `85,7%` (`210/245`) toàn bộ TP mất** |
| **Số điểm LiDAR** | 0 điểm | `n_points == 0` (`src=label`) | 7,1% (`46/649`) | 6,9% (`45/649`) | `-0,2` điểm % (`-1`) | Chiếm `53,2%` (`603/1133`) FN của v1 |
| Số điểm LiDAR | 1–4 điểm | `1 ≤ n_points ≤ 4` | 11,8% (`4/34`) | 8,8% (`3/34`) | `-2,9` điểm % (`-1`) | Mẫu nhỏ nhất (`b = 34`, vẫn `≥ 30`); thưa cực độ |
| Số điểm LiDAR | 5–7 điểm | `5 ≤ n_points ≤ 7` | 11,2% (`23/205`) | 11,2% (`23/205`) | `0,0` điểm % (`0`) | Thấp ở cả hai bản |
| **Số điểm LiDAR** | **< 8 điểm (gộp)** | `n_points < 8` | **8,2% (`73/888`)** | **8,0% (`71/888`)** | `-0,2` điểm % (`-2`) | **Thấp như nhau ở cả v1 & v2 (`71,9%` FN v1)** |
| Số điểm LiDAR | 8–19 điểm | `8 ≤ n_points < 20` | 93,8% (`1010/1077`) | 91,5% (`985/1077`) | `-2,3` điểm % (`-25`) | Suy giảm nhẹ |
| Số điểm LiDAR | 20–49 điểm | `20 ≤ n_points < 50` | 91,5% (`1353/1479`) | 85,3% (`1262/1479`) | `-6,2` điểm % (`-91`) | Điểm đủ dày vẫn tụt mạnh |
| Số điểm LiDAR | ≥ 50 điểm | `n_points ≥ 50` | 96,3% (`3247/3372`) | 92,5% (`3120/3372`) | `-3,8` điểm % (`-127`) | Vật rất rõ vẫn bị v2 bỏ sót thêm `127` hộp |
| **Số điểm LiDAR** | **≥ 8 điểm (gộp)** | `n_points ≥ 8` | **94,6% (`5610/5928`)** | **90,5% (`5367/5928`)** | **`-4,1` điểm % (`-243`)** | **Chiếm `99,2%` (`243/245`) toàn bộ phần suy giảm của v2** |
| **Vị trí & Gap** | Đầu sequence | `frame 0–19` | 88,0% (`2427/2758`) | 83,8% (`2310/2758`) | `-4,2` điểm % (`-117`) | Giảm ở vùng đầu rõ hơn cuối |
| Vị trí & Gap | Giữa sequence | `frame 20–39` | 83,2% (`1808/2174`) | 79,2% (`1722/2174`) | `-4,0` điểm % (`-86`) | Chứa cụm lỗi `seq03 f22–25` & `seq04 f20–24` |
| Vị trí & Gap | Cuối sequence | `frame 40–59` | 76,9% (`1448/1884`) | 74,6% (`1406/1884`) | `-2,2` điểm % (`-42`) | Recall nền thấp ở cả 2 bản |
| **Vị trí & Gap** | **Gần khoảng đứt (`±1`)** | `abs(f−g) ≤ 1` hoặc `abs(f−(g−1)) ≤ 1` | 89,9% (`968/1077`) | 85,7% (`923/1077`) | `-4,2` điểm % (`-45`) | Toàn bộ `g` trong `ego.json` (gồm cả `f ∈ gaps`: `92,6% → 89,1%`, `263/284 → 253/284`) |
| Vị trí & Gap | Ngoài vùng đứt (`>1`) | `seq01–05` ngoài cửa sổ `±1` | 82,2% (`4715/5739`) | 78,7% (`4515/5739`) | `-3,5` điểm % (`-200`) | Phần lớn suy giảm nằm ngoài khoảng đứt (`seq01` không có gap cũng giảm `-4,9` điểm %) |
| **Lát chéo (tự chọn)** | **Gần `<20 m` & `≥20 điểm`** | `dist < 20 m` và `n_points ≥ 20` | 97,4% (`1513/1553`) | 91,0% (`1414/1553`) | `-6,4` điểm % (`-99`) | Tách trực tiếp `MDL` khỏi `SNS`: gần & đủ điểm vẫn tụt mạnh |
| Lát chéo | Xa `≥30 m` & `<8 điểm` | `dist ≥ 30 m` và `n_points < 8` | 8,8% (`53/599`) | 8,8% (`53/599`) | `0,0` điểm % (`0`) | Thuần giới hạn cảm biến/nhãn ở xa |
| **Lát chéo** | **Class 5 & `≥8 điểm`** | `cls == 5` và `n_points ≥ 8` | **94,5% (`433/458`)** | **49,1% (`225/458`)** | **`-45,4` điểm % (`-208`)** | **Bằng chứng rõ nhất cho `MDL` ở bộ phát hiện Pedestrian v2** |
| Lát chéo | Class 1–3 & `≥8 điểm` | `cls ∈ {1,2,3}` và `n_points ≥ 8` | 94,8% (`4081/4307`) | 94,3% (`4060/4307`) | `-0,5` điểm % (`-21`) | Xe cơ giới đủ điểm gần như không đổi |

---

## 2. Phân rã Class 5 (`Pedestrian`) theo từng sequence

Để kiểm tra xem lỗi Pedestrian có chỉ nằm ở một sequence cá biệt hay mang tính hệ thống toàn mô hình v2:

| Sequence | Toàn bộ Class 5 v1 (a/b) | Toàn bộ Class 5 v2 (a/b) | Chênh lệch | Riêng `≥ 8 điểm` v1 → v2 | Số hộp `< 8 điểm` |
| --- | ---: | ---: | ---: | --- | ---: |
| `sequence_01` | 87,4% (`132/151`) | 39,1% (`59/151`) | `-48,3` điểm % | `96,2% (128/133) → 42,9% (57/133)` | 18 |
| `sequence_02` | 88,9% (`96/108`) | 41,7% (`45/108`) | `-47,2` điểm % | `92,2% (94/102) → 42,2% (43/102)` | 6 |
| `sequence_03` | 74,5% (`70/94`) | 36,2% (`34/94`) | `-38,3` điểm % | `93,3% (70/75) → 45,3% (34/75)` | 19 |
| `sequence_04` | 80,8% (`59/73`) | 38,4% (`28/73`) | `-42,5` điểm % | `93,7% (59/63) → 44,4% (28/63)` | 10 |
| `sequence_05` | 87,5% (`84/96`) | 67,7% (`65/96`) | `-19,8` điểm % | `96,5% (82/85) → 74,1% (63/85)` | 11 |

→ **Suy giảm xảy ra trên cả `5/5` sequence** (kể cả khi chỉ giữ các hộp `≥ 8` điểm LiDAR), khẳng định lỗi mang tính hệ thống ở nhánh dự đoán `Pedestrian` của mô hình v2 (`MDL`).

---

## 3. Phân tích theo thời gian và khoảng đứt dữ liệu

Khoảng đứt (`ego.json = null`): `sequence_01` (`[]`), `sequence_02` (`[28, 49, 52]`), `sequence_03` (`[5, 21]`), `sequence_04` (`[4, 7]`), `sequence_05` (`[3, 20, 26, 29, 36]`).

### 3.1 Các cửa sổ thời gian lỗi tập trung đa-track

| Đoạn frame | Recall v1 (a/b) | FP v1 | Recall v2 (a/b) | FP v2 | Hộp `<8` điểm | Hộp `0` điểm | Nhận định nguyên nhân sơ bộ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `sequence_03` `f0–21` (trước cụm) | 93,9% (`555/591`) | 6 | 87,8% (`519/591`) | 6 | `20/591` | `2/591` | Bình thường; v2 giảm nhẹ |
| **`sequence_03` `f22–25` (sau gap `21`)** | **5,9% (`5/85`)** | **102** | **5,9% (`5/85`)** | **97** | **`70/85`** | **`59/85`** | **Cả v1 & v2 sụp đổ y hệt nhau và sinh `~100` FP đồng loạt ngay sau gap `21` → dấu hiệu mạnh lệch frame / đồng bộ (`PRC`)** |
| `sequence_03` `f26–59` (đoạn sau) | 64,5% (`309/479`) | 29 | 62,8% (`301/479`) | 41 | `155/479` | `150/479` | Recall thấp ở cả hai bản kèm nhiều hộp `0` điểm |
| `sequence_04` `f20–24` | 57,0% (`146/256`) | 8 | 52,7% (`135/256`) | 8 | `117/256` | `110/256` | Cụm nhiều hộp `0` điểm (kiểm nhãn thừa/hộp trống `LBL` vs che khuất `SNS` ở T4) |
| `sequence_05` `f44–46` | 52,0% (`53/102`) | 0 | 52,0% (`53/102`) | 0 | `53/102` | `49/102` | Hai bản giống hệt nhau; `49/49` ca miss khớp đúng `49` hộp `0` điểm |
| `sequence_01` `f40–59` (không gap) | 77,9% (`546/701`) | 0 | 74,0% (`519/701`) | 4 | `123/701` | `82/701` | Suy giảm cuối sequence không liên quan khoảng đứt |
| `sequence_02` `f0–15` (trước gap `28`) | 90,3% (`418/463`) | 0 | 84,2% (`390/463`) | 6 | `21/463` | `0/463` | `0` hộp `0` điểm nhưng v2 vẫn mất `28` TP → lỗi mô hình `MDL` |

### 3.2 Phân rã IDSW theo khoảng đứt dữ liệu

| Chỉ số IDSW | v1 | v2 | Thay đổi | Ý nghĩa |
| --- | ---: | ---: | ---: | --- |
| **Tổng IDSW** | **49** | **94** | **`+45` (`+91,8%`)** | Tăng ở cả 5 sequence (`seq01`: `18→25`; `seq02`: `0→11`; `seq03`: `12→22`; `seq04`: `10→20`; `seq05`: `9→16`) |
| Vượt qua một khoảng đứt (`last_f < g ≤ f`) | 5 | 5 | `0` | Khoảng đứt **không** gây thêm ca IDSW nào cho v2 |
| Trong vùng gần gap (`±1` frame) | 6 | 9 | `+3` | Chỉ chiếm `3/45` (`6,7%`) phần tăng thêm |
| **Ngoài vùng gap (`>1` frame)** | **43** | **85** | **`+42` (`93,3%` mức tăng)** | **`sequence_01` (không có gap) tăng `18 → 25`, `sequence_02` tăng `0 → 11` → lỗi thuộc tracker v2 (`MDL`)** |
| Đổi ID ở frame liền kề (`--consecutive-idsw`) | 27 | 51 | `+24` (`+88,9%`) | Hơn một nửa số ca đổi ID xảy ra trực tiếp giữa 2 frame liên tiếp |
| Theo class (`cls 1/2/3/4/5`) | `39 / 8 / 0 / 2 / 0` | `66 / 10 / 0 / 11 / 7` | `+27 / +2 / 0 / +9 / +7` | IDSW tăng thêm chủ yếu trên `Car` (`+27`), `Cyclist` (`+9`) và `Pedestrian` (`+7`) |

---

## 4. Kết luận chốt của chặng cắt lát

### Lát nào suy giảm nhiều nhất từ v1 sang v2 (và làm thay đổi bức tranh chung)?
1. **Class 5 (`Pedestrian`)** suy giảm mạnh nhất: từ **`84,5% (441/522)`** xuống **`44,3% (231/522)`** (`-40,2` điểm %, mất `210` TP — chiếm **`85,7%` tổng số `245` TP bị mất** trên toàn bộ tập dữ liệu). Nếu loại trừ vùng `< 8` điểm LiDAR, Class 5 (`≥ 8` điểm) sụp đổ **`-45,4` điểm % (`94,5% [433/458] → 49,1% [225/458]`)** và xảy ra đồng loạt trên cả `5/5` sequence.
2. **Làm thay đổi hoàn toàn kết luận của đội mô hình:** Đội mô hình quy kết v2 giảm Recall là *"do nhãn dữ liệu"*, nhưng lát `≥ 8 điểm LiDAR` cho thấy **`99,2%` phần suy giảm (`243/245` TP)** nằm ở các hộp nhãn có từ 8 điểm LiDAR trở lên (trong đó dải gần `10–20 m` giảm `-8,4` điểm % từ `89,2% → 80,8%`, và lát `<20 m & ≥20 điểm` giảm `-6,4` điểm % từ `97,4% → 91,0%`). Đồng thời `93,3%` (`42/45`) phần tăng thêm của IDSW nằm ngoài vùng khoảng đứt dữ liệu. Đây là bằng chứng định lượng mạnh chỉ về **lỗi mô hình (`MDL`)** ở bộ phát hiện người đi bộ và tracker v2.

### Lát nào có recall thấp ở cả hai bản (khả năng không phải do mô hình v2)?
1. **Hộp nhãn có `< 8 điểm LiDAR`:** Recall ở cả hai bản đều rất thấp và gần như bằng nhau: **`8,2% (73/888)` ở v1** vs **`8,0% (71/888)` ở v2** (trong đó `0 điểm` là `7,1% [46/649] → 6,9% [45/649]`). Lát này giải thích **`71,9%` (`815/1133`) tổng số FN của v1**, phản ánh vùng vật bị che khuất / ở xa thiếu điểm LiDAR (`SNS`) hoặc hộp nhãn trống không có vật (`LBL`), **không phải** nguyên nhân làm v2 kém đi so với v1.
2. **Khoảng `sequence_03` frame `22–25` ngay sau khoảng đứt `21`:** Cả v1 và v2 đều đạt đúng **`5,9% (5/85)`** và cùng tạo lượng dự đoán thừa bất thường (`102` FP ở v1, `97` FP ở v2) kèm `70/85` hộp nhãn `< 8` điểm (`59/85` có `0` điểm) — đặc trưng của sự cố lệch frame / ghép dữ liệu quy trình (`PRC`).
3. **Các cụm đa-track tụt đồng thời ở cả hai bản:** `sequence_05 f44–46` (`52,0% [53/102]` y hệt ở cả v1 & v2, `49` hộp `0` điểm) và `sequence_04 f20–24` (`57,0% [146/256]` → `52,7% [135/256]`, `110` hộp `0` điểm) — cần nhóm kiểm định trực tiếp tại T4 để tách `SNS` (bị che/thưa điểm) khỏi `LBL` (hộp ma/nhãn giữ thừa).
