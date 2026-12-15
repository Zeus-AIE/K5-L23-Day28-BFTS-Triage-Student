"""Cổng kiểm tra sức khỏe track 3D & kiểm định chống thiên lệch fixes.csv (Phần nâng cao · Nhóm BFTS).

Tính năng chỉ dùng dữ liệu nội tại của nhãn (labels.csv, support.csv src=label, ego.json),
hoàn toàn KHÔNG dùng dự đoán mô hình v1/v2 để đảm bảo sửa nhãn trung thực dựa trên LiDAR.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evalkit import SEQS, find_pack, load_seq  # noqa: E402
from evalkit.core import _track_rows, wrap  # noqa: E402

OPS = ("delete_label", "set_size", "set_yaw", "set_class", "merge", "split")
MAX_FIX = 30
SPLIT_ID_BASE = 30000

# Dải chiều dài hợp lý (m) theo 5 lớp cuboid Ngày 24: 1 Car, 2 Truck, 3 Bus, 4 Cyclist, 5 Pedestrian
LEN_BOUNDS = {
    1: (2.5, 6.5),
    2: (4.0, 15.0),
    3: (7.0, 16.0),
    4: (0.9, 3.5),
    5: (0.2, 2.0),
}

RULE_NAMES = (
    "prc_burst_frame",
    "zero_pts_full_track",
    "zero_pts_run3_nonburst",
    "cls_change",
    "size_outlier_cls",
    "size_jump_15_veh",
    "yaw_flip_veh",
    "speed_25",
)

_NUM_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")
_INT_RE = re.compile(r"^[+-]?\d+(?:\.0+)?$")


def _is_num(val: object) -> bool:
    s = str(val).strip()
    return bool(_NUM_RE.match(s)) and math.isfinite(float(s))


def _is_int(val: object) -> bool:
    s = str(val).strip()
    if not _INT_RE.match(s):
        return False
    return abs(int(float(s))) <= (1 << 53) - 1


def _to_int(val: object) -> int:
    return int(float(str(val).strip()))


def scan_sequence(seq: dict) -> dict:
    """Quét sức khỏe nội tại của nhãn + LiDAR + ego trong một sequence (không dùng dự đoán)."""
    L = seq["labels"]
    n_frames = int(seq["n_frames"])
    support = seq["support"]
    ego = seq["ego"]
    ts = seq["ts"]

    rule_counts = dict.fromkeys(RULE_NAMES, 0)
    burst_frames: set[int] = set()
    flagged_frames: set[int] = set()

    for f in range(n_frames):
        idx = np.flatnonzero(L["frame"] == f)
        if len(idx) >= 5:
            z = sum(1 for i in idx if support.get(("label", f, int(L["id"][i])), (0, 0))[0] == 0)
            if z / len(idx) >= 0.40 and z >= 6:
                burst_frames.add(f)
                flagged_frames.add(f)
                rule_counts["prc_burst_frame"] += 1

    tracks = _track_rows(L)
    track_flags: dict[int, list[str]] = {}

    for tid, rows in tracks.items():
        flags: list[str] = []
        clss = {int(L["cls"][i]) for i in rows}
        if len(clss) > 1:
            flags.append("cls_change")
            rule_counts["cls_change"] += 1

        main_cls = int(np.bincount(L["cls"][rows]).argmax()) if rows else 1
        pts_list = [support.get(("label", int(L["frame"][i]), tid), (0, 0))[0] for i in rows]

        if len(rows) >= 3 and all(p == 0 for p in pts_list):
            flags.append("zero_pts_full_track")
            rule_counts["zero_pts_full_track"] += 1

        run = 0
        has_zrun = False
        for i, p in zip(rows, pts_list):
            f = int(L["frame"][i])
            if p == 0 and f not in burst_frames:
                run += 1
                if run >= 3:
                    has_zrun = True
            else:
                run = 0
        if has_zrun:
            flags.append("zero_pts_run3_nonburst")
            rule_counts["zero_pts_run3_nonburst"] += 1

        if main_cls in LEN_BOUNDS and rows:
            lo, hi = LEN_BOUNDS[main_cls]
            med_l = float(np.median(L["box"][rows, 3]))
            if med_l < lo or med_l > hi:
                flags.append("size_outlier_cls")
                rule_counts["size_outlier_cls"] += 1

        sz = yw = sp = False
        for a, b in zip(rows[:-1], rows[1:]):
            fa, fb = int(L["frame"][a]), int(L["frame"][b])
            ba, bb = L["box"][a], L["box"][b]
            if main_cls in (1, 2, 3):
                ratio = np.abs(np.log(np.maximum(bb[3:6], 1e-3) / np.maximum(ba[3:6], 1e-3))).max()
                if ratio > math.log(1.5):
                    sz = True
                    flagged_frames.add(fb)
                dy = abs(math.degrees(float(wrap(bb[6] - ba[6]))))
                if fb == fa + 1 and dy > 90.0:
                    yw = True
                    flagged_frames.add(fb)
            if fb == fa + 1 and ego[fb] is not None:
                p = ego[fb] @ np.array([ba[0], ba[1], 1.0])
                dt = (ts[fb] - ts[fa]) / 1000.0
                if dt > 0:
                    v = math.hypot(bb[0] - p[0], bb[1] - p[1]) / dt
                    if v > 25.0:
                        sp = True
                        flagged_frames.add(fb)
        if sz:
            flags.append("size_jump_15_veh")
            rule_counts["size_jump_15_veh"] += 1
        if yw:
            flags.append("yaw_flip_veh")
            rule_counts["yaw_flip_veh"] += 1
        if sp:
            flags.append("speed_25")
            rule_counts["speed_25"] += 1

        if flags:
            track_flags[tid] = flags

    return {
        "seq": seq["name"],
        "n_frames": n_frames,
        "n_boxes": int(len(L["id"])),
        "n_tracks": len(tracks),
        "burst_frames": sorted(burst_frames),
        "flagged_frames": sorted(flagged_frames),
        "track_flags": track_flags,
        "rule_counts": rule_counts,
    }


def scan_seqs(seqs: list[dict]) -> dict:
    """Chạy scan_sequence trên danh sách sequence và gộp số liệu tổng hợp."""
    t0 = time.perf_counter()
    per_seq = [scan_sequence(s) for s in seqs]
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    tot_boxes = sum(r["n_boxes"] for r in per_seq)
    tot_tracks = sum(r["n_tracks"] for r in per_seq)
    tot_frames = sum(r["n_frames"] for r in per_seq)
    flagged_tracks = sum(len(r["track_flags"]) for r in per_seq)
    flagged_frames = sum(len(r["flagged_frames"]) for r in per_seq)
    rule_totals = {k: sum(r["rule_counts"][k] for r in per_seq) for k in RULE_NAMES}

    return {
        "per_seq": per_seq,
        "tot_boxes": tot_boxes,
        "tot_tracks": tot_tracks,
        "tot_frames": tot_frames,
        "flagged_tracks": flagged_tracks,
        "flagged_frames": flagged_frames,
        "rule_totals": rule_totals,
        "elapsed_ms": elapsed_ms,
    }


def scan_pack(pack: str | Path | None = None, seq_names: list[str] | None = None) -> dict:
    """Nạp gói student_pack/ và quét toàn bộ hoặc tập con sequence."""
    root = find_pack(pack)
    names = seq_names or list(SEQS)
    seqs = [load_seq(s, pack=root, v1=False) for s in names]
    return scan_seqs(seqs)


def _clone_seq(seq: dict) -> dict:
    L = seq["labels"]
    return {
        "name": seq["name"],
        "n_frames": seq["n_frames"],
        "ts": list(seq["ts"]),
        "ego": list(seq["ego"]),
        "gaps": list(seq["gaps"]),
        "labels": {
            "frame": L["frame"].copy(),
            "ts": L["ts"].copy(),
            "id": L["id"].copy(),
            "box": L["box"].copy(),
            "cls": L["cls"].copy(),
        },
        "support": dict(seq["support"]),
    }


def _track_frame_map(seq: dict) -> dict[int, list[int]]:
    L = seq["labels"]
    out: dict[int, list[int]] = {}
    for tid, rows in _track_rows(L).items():
        out[tid] = [int(L["frame"][r]) for r in rows]
    return out


def _validate_fix_row(fx: dict, tracks: dict[int, list[int]], n_frames: int) -> list[str]:
    op = fx["op"]
    if op not in OPS:
        return ["chọn thao tác"]
    if not _is_int(fx["track"]):
        return ["track phải là số nguyên"]
    tid = _to_int(fx["track"])
    frames = tracks.get(tid)
    if not frames:
        return [f"không có track nhãn {tid} trong {fx['seq']}"]

    a = [fx["a1"], fx["a2"], fx["a3"], fx["a4"]]
    def in_range(v: object) -> bool:
        return _is_int(v) and 0 <= _to_int(v) < n_frames

    frame_err = f"frame phải là số nguyên 0–{n_frames - 1}"

    if op == "delete_label":
        end_raw = a[1] or a[0]
        if not in_range(a[0]) or not in_range(end_raw):
            return [frame_err]
        f0, f1 = _to_int(a[0]), _to_int(end_raw)
        if f1 < f0:
            return ["frame đến < frame từ"]
        if not any(f0 <= f <= f1 for f in frames):
            return ["track không có dòng nào trong khoảng này"]
    elif op == "set_size":
        if not all(_is_num(v) and 0 < float(v) <= 25.0 for v in a[:3]):
            return ["l, w, h phải lớn hơn 0 và không quá 25 m"]
    elif op == "set_yaw":
        errs = []
        if not in_range(a[0]):
            errs.append(frame_err)
        elif _to_int(a[0]) not in frames:
            errs.append(f"track không có hộp ở frame {a[0]} sau các dòng trước")
        if not _is_num(a[1]) or abs(float(a[1])) > 2 * math.pi:
            errs.append("yaw phải trong khoảng ±2π radian")
        return errs
    elif op == "set_class":
        if not _is_int(a[0]) or not (1 <= _to_int(a[0]) <= 5):
            return ["class phải trong 1..5"]
    elif op == "merge":
        if not _is_int(a[0]):
            return ["a1 phải là ID nguyên của track gộp vào"]
        other_id = _to_int(a[0])
        if other_id == tid:
            return ["hai track trùng nhau"]
        other_frames = tracks.get(other_id)
        if not other_frames:
            return [f"không có track nhãn {a[0]} để gộp"]
        if any(f in frames for f in other_frames):
            return ["hai track có chung frame, không gộp được"]
    elif op == "split":
        if not in_range(a[0]):
            return [frame_err]
        sf = _to_int(a[0])
        if not any(f < sf for f in frames) or not any(f >= sf for f in frames):
            return ["điểm tách phải nằm giữa track"]
    return []


def _guard_warnings(fx: dict, seq: dict, seq_scan: dict) -> list[str]:
    """Cảnh báo khi thao tác có dấu hiệu sửa quá tay hoặc chạm vùng PRC."""
    op = fx["op"]
    tid = _to_int(fx["track"])
    L = seq["labels"]
    sup = seq["support"]
    t_flags = set(seq_scan["track_flags"].get(tid, ()))
    burst = set(seq_scan["burst_frames"])
    warnings: list[str] = []

    if op == "delete_label":
        f0 = _to_int(fx["a1"])
        f1 = _to_int(fx["a2"] or fx["a1"])
        mask = (L["id"] == tid) & (L["frame"] >= f0) & (L["frame"] <= f1)
        pts = [sup.get(("label", int(L["frame"][i]), tid), (0, 0))[0] for i in np.flatnonzero(mask)]
        if pts:
            med_p = float(np.median(pts))
            max_p = max(pts)
            if max_p >= 20 or med_p >= 8:
                warnings.append(
                    f"Chống khớp mô hình: delete_label xóa hộp có LiDAR rõ (med={med_p:.1f}, max={max_p} ≥ 8 điểm)"
                )
        if any(f in burst for f in range(f0, f1 + 1)):
            warnings.append("Chạm vùng PRC burst: kiểm tra lệch dữ liệu quy trình trước khi xóa nhãn")
    elif op == "set_size":
        new_l = float(fx["a1"])
        mask = L["id"] == tid
        main_cls = int(np.bincount(L["cls"][mask]).argmax())
        lo, hi = LEN_BOUNDS.get(main_cls, (0.1, 25.0))
        if new_l < lo or new_l > hi:
            warnings.append(f"Chống khớp mô hình: chiều dài mới l={new_l:.2f} m nằm ngoài dải lớp {main_cls} ({lo}–{hi} m)")
        if not (t_flags & {"size_outlier_cls", "size_jump_15_veh"}):
            warnings.append("Chống khớp mô hình: set_size trên track không có cờ bất thường kích thước nội tại")
    elif op == "set_yaw":
        f = _to_int(fx["a1"])
        if "yaw_flip_veh" not in t_flags:
            warnings.append("Chống khớp mô hình: set_yaw trên track không có cờ lật hướng >90° nội tại")
        if f in burst:
            warnings.append("Chạm vùng PRC burst: xác nhận lại hướng trên ảnh/LiDAR")
    elif op == "set_class":
        if not (t_flags & {"cls_change", "size_outlier_cls"}):
            warnings.append("Chống khớp mô hình: set_class trên track không có cờ đổi lớp hay lệch kích thước lớp")
    elif op == "split":
        sf = _to_int(fx["a1"])
        if sf in burst:
            warnings.append("Chạm vùng PRC burst tại điểm tách track")
    return warnings


def _apply_fix_in_memory(fx: dict, seq: dict, row_idx: int) -> int | None:
    """Áp một dòng fix hợp lệ vào bản sao seq trong bộ nhớ; trả về new_id nếu là split."""
    op = fx["op"]
    tid = _to_int(fx["track"])
    L = seq["labels"]
    sup = seq["support"]

    if op == "delete_label":
        f0 = _to_int(fx["a1"])
        f1 = _to_int(fx["a2"] or fx["a1"])
        keep = ~((L["id"] == tid) & (L["frame"] >= f0) & (L["frame"] <= f1))
        for k in ("frame", "ts", "id", "box", "cls"):
            L[k] = L[k][keep]
    elif op == "set_size":
        mask = L["id"] == tid
        L["box"][mask, 3] = float(fx["a1"])
        L["box"][mask, 4] = float(fx["a2"])
        L["box"][mask, 5] = float(fx["a3"])
    elif op == "set_yaw":
        f = _to_int(fx["a1"])
        mask = (L["id"] == tid) & (L["frame"] == f)
        L["box"][mask, 6] = float(fx["a2"])
    elif op == "set_class":
        mask = L["id"] == tid
        L["cls"][mask] = _to_int(fx["a1"])
    elif op == "merge":
        other_id = _to_int(fx["a1"])
        mask = L["id"] == other_id
        for i in np.flatnonzero(mask):
            f = int(L["frame"][i])
            if ("label", f, other_id) in sup:
                sup[("label", f, tid)] = sup.pop(("label", f, other_id))
        L["id"][mask] = tid
    elif op == "split":
        sf = _to_int(fx["a1"])
        new_id = SPLIT_ID_BASE + row_idx + 1
        mask = (L["id"] == tid) & (L["frame"] >= sf)
        for i in np.flatnonzero(mask):
            f = int(L["frame"][i])
            if ("label", f, tid) in sup:
                sup[("label", f, new_id)] = sup.pop(("label", f, tid))
        L["id"][mask] = new_id
        return new_id
    return None


def parse_fixes_csv(csv_path: str | Path) -> list[dict]:
    """Đọc tệp fixes.csv theo định dạng cột op,seq,track,a1,a2,a3[,a4]."""
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    rows = [[c.strip() for c in r] for r in rows if any(c.strip() for c in r)]
    if not rows:
        return []
    header = rows[0]
    expected = ["op", "seq", "track", "a1", "a2", "a3", "a4"]
    if header[:6] != expected[:6] or (len(header) >= 7 and header[6] != "a4"):
        raise ValueError("Tiêu đề fixes.csv phải bắt đầu bằng op,seq,track,a1,a2,a3[,a4]")
    out = []
    for r in rows[1:]:
        padded = r[:7] + [""] * max(0, 7 - len(r))
        out.append(dict(zip(expected, padded)))
    return out


def dry_run_fixes(rows: list[dict], seq_map: dict[str, dict]) -> dict:
    """Kiểm tra tuần tự, cảnh báo chống khớp mô hình và đo cờ nội tại Trước → Sau."""
    before_scan = scan_seqs([seq_map[s] for s in SEQS if s in seq_map])
    current_scans = {r["seq"]: r for r in before_scan["per_seq"]}

    working = {s: _clone_seq(seq) for s, seq in seq_map.items()}
    tracks_by_seq = {s: _track_frame_map(seq) for s, seq in working.items()}

    results = []
    n_valid = n_invalid = n_warn = 0
    for i, fx in enumerate(rows):
        if i >= MAX_FIX:
            results.append({"row": i + 1, "errors": ["vượt 30 dòng, không chấm"], "warnings": [], "new_id": None})
            n_invalid += 1
            continue
        seq_name = fx["seq"]
        if seq_name not in working:
            results.append({"row": i + 1, "errors": [f"sequence không hợp lệ: {seq_name}"], "warnings": [], "new_id": None})
            n_invalid += 1
            continue

        errs = _validate_fix_row(fx, tracks_by_seq[seq_name], working[seq_name]["n_frames"])
        if errs:
            results.append({"row": i + 1, "errors": errs, "warnings": [], "new_id": None})
            n_invalid += 1
            continue

        warns = _guard_warnings(fx, working[seq_name], current_scans[seq_name])
        new_id = _apply_fix_in_memory(fx, working[seq_name], i)
        tracks_by_seq[seq_name] = _track_frame_map(working[seq_name])
        if fx["op"] in ("merge", "split"):
            current_scans[seq_name] = scan_sequence(working[seq_name])
        n_valid += 1
        if warns:
            n_warn += 1
        results.append({"row": i + 1, "errors": [], "warnings": warns, "new_id": new_id})

    after_scan = scan_seqs([working[s] for s in SEQS if s in working])
    return {
        "n_rows": len(rows),
        "n_valid": n_valid,
        "n_invalid": n_invalid,
        "n_warned": n_warn,
        "rows": results,
        "before": before_scan,
        "after": after_scan,
    }


def _print_scan_summary(res: dict, detail: bool = False, top: int = 15) -> None:
    tot_t, flg_t = res["tot_tracks"], res["flagged_tracks"]
    tot_f, flg_f = res["tot_frames"], res["flagged_frames"]
    red_t = (1.0 - flg_t / tot_t) * 100.0 if tot_t else 0.0
    red_f = (1.0 - flg_f / tot_f) * 100.0 if tot_f else 0.0
    print(f"CVAT Track Guard · Thời gian quét: {res['elapsed_ms']:.1f} ms")
    print(f"Tổng quy mô: {res['tot_boxes']} hộp nhãn | {tot_t} track nhãn | {tot_f} frame")
    print(f"Track cần ưu tiên kiểm: {flg_t}/{tot_t} ({flg_t/tot_t*100:.1f}% — giảm {red_t:.1f}% track sạch)")
    print(f"Frame có xung đột/PRC burst: {flg_f}/{tot_f} ({flg_f/tot_f*100:.1f}% — giảm {red_f:.1f}% frame sạch)")
    print("\nTheo sequence:")
    print(f"{'sequence':<13}{'Tracks':>10}{'FlagTrk':>9}{'Frames':>8}{'FlagFrm':>9}{'BurstF':>8}")
    for r in res["per_seq"]:
        print(f"{r['seq']:<13}{r['n_tracks']:>10}{len(r['track_flags']):>9}{r['n_frames']:>8}"
              f"{len(r['flagged_frames']):>9}{len(r['burst_frames']):>8}")
    print("\nTheo luật kiểm tra nội tại:")
    for name in RULE_NAMES:
        print(f"  {name:<24}: {res['rule_totals'][name]}")

    if detail:
        shown = 0
        print(f"\nChi tiết tối đa {top} track gắn cờ (dùng cục bộ để mở trong CVAT/error_triage):")
        for r in res["per_seq"]:
            for tid, flgs in sorted(r["track_flags"].items()):
                print(f"  {r['seq']} · L{tid} -> {', '.join(flgs)}")
                shown += 1
                if shown >= top:
                    return


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scan", action="store_true", help="Quét sức khỏe track nhãn + LiDAR (mặc định)")
    ap.add_argument("--dry-run-fixes", metavar="CSV", help="Kiểm tra tuần tự fixes.csv và đo cờ Trước → Sau")
    ap.add_argument("--seq", metavar="SEQ", help="Chỉ quét một sequence (vd: sequence_01)")
    ap.add_argument("--pack", help="Đường dẫn student_pack/ (mặc định tự tìm)")
    ap.add_argument("--detail", action="store_true", help="In mã track bị gắn cờ để tra cứu cục bộ")
    ap.add_argument("--top", type=int, default=15, help="Số track tối đa khi bật --detail")
    args = ap.parse_args(argv)

    root = find_pack(args.pack)
    if args.dry_run_fixes:
        seq_map = {s: load_seq(s, pack=root, v1=False) for s in SEQS}
        rows = parse_fixes_csv(args.dry_run_fixes)
        out = dry_run_fixes(rows, seq_map)
        print(f"Kiểm định fixes.csv ({out['n_rows']}/{MAX_FIX} dòng): "
              f"hợp lệ {out['n_valid']}, lỗi {out['n_invalid']}, cảnh báo {out['n_warned']}")
        for r in out["rows"]:
            if r["errors"] or r["warnings"] or r["new_id"] is not None:
                parts = []
                if r["errors"]:
                    parts.append("LỖI: " + "; ".join(r["errors"]))
                if r["warnings"]:
                    parts.append("CẢNH BÁO: " + "; ".join(r["warnings"]))
                if r["new_id"] is not None:
                    parts.append(f"ID mới: {r['new_id']}")
                print(f"  Dòng {r['row']}: " + " | ".join(parts))
        b, a = out["before"], out["after"]
        print(f"\nCờ nội tại Trước → Sau: track gắn cờ {b['flagged_tracks']} → {a['flagged_tracks']}, "
              f"frame gắn cờ {b['flagged_frames']} → {a['flagged_frames']}")
        return 1 if out["n_invalid"] else 0

    names = [args.seq] if args.seq else list(SEQS)
    res = scan_pack(pack=root, seq_names=names)
    _print_scan_summary(res, detail=args.detail, top=args.top)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
