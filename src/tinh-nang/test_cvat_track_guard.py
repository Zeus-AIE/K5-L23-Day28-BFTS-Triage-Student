"""Kiểm thử cho cvat_track_guard.py (Phần nâng cao · Nhóm BFTS)."""
from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for p in (HERE, ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import cvat_track_guard as guard  # noqa: E402
from evalkit import find_pack  # noqa: E402


def _make_seq(name: str = "sequence_01", n_frames: int = 10, rows: list[tuple] | None = None,
              pts: dict[tuple[int, int], int] | None = None) -> dict:
    """Tạo dict sequence giả lập đúng định dạng evalkit.load_seq."""
    rows = rows or []
    pts = pts or {}
    frame = np.array([r[0] for r in rows], int)
    ts = np.array([r[0] * 1000 for r in rows], np.int64)
    tid = np.array([r[1] for r in rows], int)
    box = np.array([r[2] for r in rows], float).reshape(-1, 7)
    cls = np.array([r[3] for r in rows], int)
    support = {("label", int(r[0]), int(r[1])): (pts.get((int(r[0]), int(r[1])), 30), 15.0) for r in rows}
    ego = [None] + [np.eye(3, dtype=float) for _ in range(n_frames - 1)]
    return {
        "name": name,
        "n_frames": n_frames,
        "ts": [k * 1000 for k in range(n_frames)],
        "ego": ego,
        "gaps": [],
        "labels": {"frame": frame, "ts": ts, "id": tid, "box": box, "cls": cls},
        "support": support,
    }


def test_clean_sequence_has_zero_flags():
    rows = [
        (f, 1100, [10.0, -5.0 - f * 2.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1)
        for f in range(6)
    ]
    seq = _make_seq(rows=rows)
    res = guard.scan_sequence(seq)
    assert res["track_flags"] == {}
    assert res["flagged_frames"] == []
    assert all(v == 0 for v in res["rule_counts"].values())


def test_detects_all_intrinsic_rules():
    rows = []
    pts = {}
    # Track 1101: zero_pts_full_track (3 frame 0 điểm ngoài burst frame 8)
    for f in (0, 1, 2):
        rows.append((f, 1101, [5.0, 5.0, 0.0, 4.3, 1.8, 1.5, 0.0], 1))
        pts[(f, 1101)] = 0
    # Track 1102: cls_change (1 -> 2)
    rows.append((0, 1102, [12.0, 4.0, 0.0, 4.5, 1.8, 1.5, 0.0], 1))
    rows.append((1, 1102, [12.0, 4.0, 0.0, 4.5, 1.8, 1.5, 0.0], 2))
    # Track 1103: size_outlier_cls (Car dài 9.5 m) + size_jump_15_veh + yaw_flip_veh
    rows.append((0, 1103, [20.0, 0.0, 0.0, 4.5, 1.8, 1.5, 0.0], 1))
    rows.append((1, 1103, [20.0, 0.0, 0.0, 10.0, 1.8, 1.5, math.pi], 1))
    rows.append((2, 1103, [20.0, 0.0, 0.0, 10.0, 1.8, 1.5, math.pi], 1))
    # Track 1104: speed_25 (nhảy 35 m trong 1 giây)
    rows.append((3, 1104, [0.0, 10.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1))
    rows.append((4, 1104, [35.0, 10.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1))
    # Frame 8: prc_burst_frame (6/6 hộp có 0 điểm)
    for k in range(6):
        tid = 1200 + k
        rows.append((8, tid, [10.0 + k * 5.0, 10.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1))
        pts[(8, tid)] = 0

    res = guard.scan_sequence(_make_seq(rows=rows, pts=pts))
    assert res["burst_frames"] == [8]
    assert res["rule_counts"]["prc_burst_frame"] == 1
    assert "zero_pts_full_track" in res["track_flags"][1101]
    assert "zero_pts_run3_nonburst" in res["track_flags"][1101]
    assert "cls_change" in res["track_flags"][1102]
    assert {"size_outlier_cls", "size_jump_15_veh", "yaw_flip_veh"} <= set(res["track_flags"][1103])
    assert "speed_25" in res["track_flags"][1104]


def test_dry_run_fixes_split_id_tracking_and_anti_model_guard():
    rows = []
    pts = {}
    # Track 1101: frame 0-1 là Car (cls 1), frame 2-3 bị gộp nhầm sang Pedestrian (cls 5, dài 0.8 m)
    for f in (0, 1):
        rows.append((f, 1101, [10.0, 10.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1))
    for f in (2, 3):
        rows.append((f, 1101, [12.0, 10.0, 0.0, 0.8, 0.8, 1.7, 0.0], 5))
    # Track 1102: hộp ma 0 điểm 3 frame -> xóa sạch cờ
    for f in (0, 1, 2):
        rows.append((f, 1102, [30.0, 5.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1))
        pts[(f, 1102)] = 0
    # Track 1103: hộp thật 35 điểm -> nếu cố xóa sẽ kích hoạt Anti-Model-Fitting guard
    rows.append((0, 1103, [5.0, 5.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1))
    pts[(0, 1103)] = 35

    seq_map = {"sequence_01": _make_seq(rows=rows, pts=pts)}
    fixes = [
        {"op": "split", "seq": "sequence_01", "track": "1101", "a1": "2", "a2": "", "a3": "", "a4": ""},
        {"op": "set_class", "seq": "sequence_01", "track": "30001", "a1": "5", "a2": "", "a3": "", "a4": ""},
        {"op": "delete_label", "seq": "sequence_01", "track": "1102", "a1": "0", "a2": "2", "a3": "", "a4": ""},
        {"op": "delete_label", "seq": "sequence_01", "track": "1103", "a1": "0", "a2": "0", "a3": "", "a4": ""},
    ]
    out = guard.dry_run_fixes(fixes, seq_map)
    assert out["n_valid"] == 4 and out["n_invalid"] == 0
    assert out["rows"][0]["new_id"] == 30001
    assert out["rows"][1]["errors"] == []
    assert any("Chống khớp mô hình" in w for w in out["rows"][3]["warnings"])
    assert out["before"]["flagged_tracks"] == 2
    assert out["after"]["flagged_tracks"] == 0


def test_dry_run_rejects_over_30_and_invalid_rows():
    seq_map = {"sequence_01": _make_seq(rows=[(0, 1101, [5.0, 5.0, 0.0, 4.4, 1.8, 1.5, 0.0], 1)])}
    fixes = [
        {"op": "set_class", "seq": "sequence_01", "track": "1101", "a1": "1", "a2": "", "a3": "", "a4": ""}
        for _ in range(31)
    ]
    fixes[0]["a1"] = "9"  # lỗi class ngoài 1..5
    out = guard.dry_run_fixes(fixes, seq_map)
    assert out["n_invalid"] == 2
    assert out["rows"][0]["errors"]
    assert out["rows"][30]["errors"] == ["vượt 30 dòng, không chấm"]


def test_parse_fixes_csv_accepts_6_and_7_columns(tmp_path):
    csv6 = tmp_path / "fixes6.csv"
    csv6.write_text("op,seq,track,a1,a2,a3\nset_class,sequence_01,1116,1,,\n", encoding="utf-8")
    rows6 = guard.parse_fixes_csv(csv6)
    assert len(rows6) == 1
    assert rows6[0] == {"op": "set_class", "seq": "sequence_01", "track": "1116", "a1": "1", "a2": "", "a3": "", "a4": ""}

    csv7 = tmp_path / "fixes7.csv"
    csv7.write_text("op,seq,track,a1,a2,a3,a4\ndelete_label,sequence_01,1385,48,55,,\n", encoding="utf-8")
    rows7 = guard.parse_fixes_csv(csv7)
    assert len(rows7) == 1 and rows7[0]["a2"] == "55" and rows7[0]["a4"] == ""

    bad = tmp_path / "bad.csv"
    bad.write_text("op,seq,badcol,a1,a2,a3\n", encoding="utf-8")
    with pytest.raises(ValueError):
        guard.parse_fixes_csv(bad)


def test_scan_student_pack_integration():
    try:
        pack = find_pack()
    except FileNotFoundError:
        pytest.skip("chưa có student_pack")
    res = guard.scan_pack(pack=pack)
    assert res["tot_boxes"] == 6816
    assert res["tot_frames"] == 300
    assert 0 < res["flagged_tracks"] < res["tot_tracks"]
