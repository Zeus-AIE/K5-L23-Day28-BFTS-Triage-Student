# Thành viên và phân công · Day 28

- Tên nhóm: **BFTS**
- Mã nhóm dùng cho `evalkit` và giao diện `error_triage.html`: **`BFTS`**
- Lớp / Level: Lớp A, Level 2 (`L2A`)
- Repo nhóm: [K5-L23-Day28-BFTS-Triage-Student](https://github.com/Zeus-AIE/K5-L23-Day28-BFTS-Triage-Student)

## Thành viên và phân công

Giữ nguyên danh sách 5 thành viên và bí danh `P1`–`P5` từ bài lab trước (Day 27).

| Mã | Họ và tên | MSSV | Email | Vai trò & Dẫn chặng | Phần việc chính |
| --- | --- | --- | --- | --- | --- |
| P1 | Lã Thái Hòa | `2A202603069` | `lathaihoa2003@gmail.com` | **Trưởng đánh giá** (Dẫn T2–T3, 10–45′) | Chạy `evalkit`, kiểm độ nhạy `--iou`/`--consecutive-idsw`, viết `ket-qua/metrics_repro.md` và `ket-qua/slices.md`; T4 làm `#1–#8` và phản biện `#9–#13`; T6 tính Recall có trọng số theo class; nếu làm nâng cao (+10đ) dẫn phần mã `src/tinh-nang/` |
| P2 | Phan Lê Hoàng Phúc | `2A202603180` | `phuchoang.path@gmail.com` | **Trưởng phân loại** (Dẫn T4, 45–90′) | Chốt khung tiêu chí `MDL`/`LBL`/`SNS`/`PRC` và bằng chứng có số; T4 làm `#9–#16` và phản biện `#17–#21`; người duy nhất hợp nhất `ket-qua/triage.json` (đủ 40/40 có mã và có số), đối chiếu `ket-qua/sample40.json`, gửi kênh nội bộ phút 90 và chuyển danh sách ca `LBL` sang `P3` |
| P3 | Nguyễn Thế Phách | `2A202603045` | `thephach5@gmail.com` | **Trưởng sửa nhãn** (Dẫn T5, 90–110′) | T4 làm `#17–#24` và phản biện `#25–#29`; người duy nhất chốt `ket-qua/fixes.csv` (≤ 30 thao tác hợp lệ tuần tự từ trên xuống, chỉ dựa trên bằng chứng LiDAR, không sửa theo v2), ghi căn cứ LiDAR gửi `P4` và bàn giao `fixes.csv` cho `P5` gắn tag `fixes-d28` trước phút 110 |
| P4 | Trịnh Đức Mạnh | `2A202603167` | `trinhducmanh204@gmail.com` | **Trưởng báo cáo** (Dẫn T6, 110–135′) | T4 làm `#25–#32` và phản biện `#33–#37`; giữ `report/team/group_report.md` (1 trang, đủ giới hạn suy luận mẫu ưu tiên loại lỗi, căn cứ sửa nhãn, phát hiện & khuyến nghị, Recall có trọng số từ `P1`) và `ket-qua/decision.md` (Release/Hold/Rework có điều kiện định lượng); phối hợp `P5` làm `ket-qua/present.pdf` |
| P5 | Nguyễn Huy Vượng | `2A202603133` | `vuongvnbn1@gmail.com` | **Điều phối** (Cả buổi 0–180′) | Giữ repo nhóm & quyền đọc của coach, chốt `TEAM.md` phút 10; T4 làm `#33–#40` và phản biện `#1–#5`; kiểm `git status --short` / `git diff --cached --name-only` và quy tắc bảo mật dữ liệu VinFast; commit & push tag `fixes-d28` (phút 110) và `nop-d28` (phút 135); chủ trì dàn trang `ket-qua/present.pdf` và điều phối trình bày 6′ + chất vấn 2′ |

## Phân công T4 · Mẫu 40 episode (`BFTS`) và phản biện chéo

Mẫu cố định cho mã `BFTS` gồm 40/1009 episode (`id`: 16, `miss`: 11, `fp`: 5, `size`: 5, `cls`: 2, `yaw`: 1). Chia đều 8 episode/người và phản biện chéo vòng tròn 5 episode/người (chốt nội bộ trước phút 78 để `P2` hợp nhất và xử lý xung đột trước phút 90):

| Thành viên | Episode phụ trách (8 ep) | Phân bố loại lỗi | Phản biện chéo (5 ep) |
| --- | --- | --- | --- |
| P1 (Lã Thái Hòa) | `#1–#8` | 6 `id`, 1 `cls`, 1 `size` | `#9–#13` (của P2) |
| P2 (Phan Lê Hoàng Phúc) | `#9–#16` | 6 `id`, 1 `size`, 1 `cls` | `#17–#21` (của P3) |
| P3 (Nguyễn Thế Phách) | `#17–#24` | 4 `id`, 3 `size`, 1 `yaw` | `#25–#29` (của P4) |
| P4 (Trịnh Đức Mạnh) | `#25–#32` | 6 `miss`, 2 `fp` | `#33–#37` (của P5) |
| P5 (Nguyễn Huy Vượng) | `#33–#40` | 5 `miss`, 3 `fp` | `#1–#5` (của P1) |

## Quy tắc phối hợp và mốc bàn giao

- **Mỗi tệp chỉ có một đầu mối ghi cuối:** `P1` giữ `metrics_repro.md` & `slices.md`; `P2` giữ `triage.json` & `sample40.json`; `P3` giữ `fixes.csv`; `P4` giữ `group_report.md` & `decision.md`; `P5` kiểm tra Git, tag và nộp cuối.
- **Bằng chứng & quy tắc sửa nhãn:** Mọi `evidence` trong `triage.json` bắt buộc có ít nhất một con số; không gán nguyên nhân hàng loạt theo loại lỗi. `fixes.csv` chỉ sửa trên track nhãn dựa vào LiDAR (không sửa cho khớp v2), kiểm hợp lệ từ trên xuống trước khi xuất và nộp đúng một lần ở phút 110.
- **Bảo mật dữ liệu VinFast:** Không commit `student_pack/`, ảnh chụp BEV/heatmap hoặc dữ liệu từng hộp; chỉ ghi số tổng hợp vào báo cáo và slide.
- **Các mốc giờ chính:**
  - Phút 10 (T1): Hoàn tất `TEAM.md`, chạy `python check_setup.py`.
  - Phút 30 (T2): Hoàn tất `ket-qua/metrics_repro.md`.
  - Phút 45 (T3): Hoàn tất `ket-qua/slices.md`.
  - Phút 78 (T4 nội bộ): Các thành viên xuất phần `triage.json` riêng gửi `P2` hợp nhất và giải quyết xung đột.
  - Phút 90 (T4): `P2` gửi `ket-qua/triage.json` (40/40 có mã & số) cùng `ket-qua/sample40.json` qua kênh nội bộ và chuyển ca `LBL` cho `P3`.
  - Phút 110 (T5 — **mốc cứng**): `P3` bàn giao `ket-qua/fixes.csv` (≤ 30 thao tác); `P5` commit, tạo và push tag `fixes-d28`.
  - Phút 135 (T6 — **mốc cứng**): Hoàn tất `report/team/group_report.md`, 5 báo cáo cá nhân, `ket-qua/decision.md`, `ket-qua/present.pdf` (và phần nâng cao nếu có); `P5` commit, tạo và push tag `nop-d28` + push nhánh nộp.
  - Phút 135–175 (T7): Trình bày 6′ + chất vấn chéo 2′.
  - Phút 175–180 (T7): Từng thành viên gửi 3 câu exit ticket cá nhân.

## Báo cáo cá nhân

Từng thành viên sao chép [mẫu báo cáo cá nhân](templates/individual_report.md) vào `report/team/`, ghi phần đóng góp và điều đã học trước phút 135:

- `report/team/2A202603069_LaThaiHoa.md`
- `report/team/2A202603180_PhanLeHoangPhuc.md`
- `report/team/2A202603045_NguyenThePhach.md`
- `report/team/2A202603167_TrinhDucManh.md`
- `report/team/2A202603133_NguyenHuyVuong.md`
