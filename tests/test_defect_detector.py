"""Comprehensive tests for projects/defect-detector/detect.py."""

from __future__ import annotations

import importlib.util
import json
import os
import pytest

_DETECT_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "projects", "defect-detector", "detect.py")
)
_SPEC = importlib.util.spec_from_file_location("defect_detector_detect", _DETECT_PATH)
detect = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(detect)


def test_synthetic_clean_fabric_passes():
    clean = detect.generate_synthetic_fabric(width=64, height=64, defect_boxes=[], seed=7)
    res = detect.analyze(clean)
    assert res["backend"] == "pure-python"
    assert res["width"] == 64
    assert res["height"] == 64
    assert res["defect_regions"] == 0
    assert res["defect_area_percent"] == 0.0
    assert res["grade"] == "A"
    assert res["quality"] == "pass"


def test_synthetic_single_and_large_defects_grades():
    # ~1.56% defect area -> Grade A / pass
    small_defect = detect.generate_synthetic_fabric(width=100, height=100, defect_boxes=[(10, 10, 12, 12)], seed=1)
    r_small = detect.analyze(small_defect, min_area=20)
    assert r_small["defect_regions"] == 1
    assert r_small["grade"] == "A"
    assert r_small["quality"] == "pass"

    # ~4.0% defect area -> Grade B / review
    med_defect = detect.generate_synthetic_fabric(width=100, height=100, defect_boxes=[(10, 10, 20, 20)], seed=1)
    r_med = detect.analyze(med_defect, min_area=20)
    assert r_med["defect_regions"] == 1
    assert r_med["grade"] == "B"
    assert r_med["quality"] == "review"

    # ~16.0% defect area -> Reject
    big_defect = detect.generate_synthetic_fabric(width=100, height=100, defect_boxes=[(10, 10, 40, 40)], seed=1)
    r_big = detect.analyze(big_defect, min_area=20)
    assert r_big["defect_regions"] == 1
    assert r_big["grade"] == "Reject"
    assert r_big["quality"] == "reject"


def test_sobel_edges_and_otsu_threshold():
    matrix = [
        [200, 200, 200, 200, 200],
        [200, 20, 20, 20, 200],
        [200, 20, 20, 20, 200],
        [200, 20, 20, 20, 200],
        [200, 200, 200, 200, 200],
    ]
    edges = detect.sobel_edges(matrix)
    assert edges[0][0] == 0.0
    assert edges[1][1] > 100.0
    thresh = detect.otsu_threshold(matrix)
    assert 20 <= thresh < 200


def test_connected_components_iterative_bfs_large():
    # 1200-pixel snake would blow default Python recursion limit (1000) if recursive
    mask = [[0] * 60 for _ in range(30)]
    for y in range(25):
        for x in range(50):
            mask[y][x] = 1
    regions = detect.connected_components(mask, min_area=10)
    assert len(regions) == 1
    assert regions[0]["area"] == 1250
    assert regions[0]["bbox"] == [0, 0, 50, 25]


def test_pgm_p2_and_p5_file_loading(tmp_path):
    fabric = detect.generate_synthetic_fabric(width=40, height=40, defect_boxes=[(5, 5, 10, 10)], seed=3)

    p2_path = tmp_path / "sample_p2.pgm"
    lines = ["P2", "40 40", "255"] + [" ".join(str(v) for v in row) for row in fabric]
    p2_path.write_text("\n".join(lines), encoding="ascii")
    res_p2 = detect.analyze(str(p2_path), min_area=20)
    assert res_p2["defect_regions"] == 1
    assert res_p2["width"] == 40 and res_p2["height"] == 40

    p5_path = tmp_path / "sample_p5.pgm"
    header = b"P5\n40 40\n255\n"
    body = bytes(val for row in fabric for val in row)
    p5_path.write_bytes(header + body)
    res_p5 = detect.analyze(str(p5_path), min_area=20)
    assert res_p5["defect_regions"] == 1
    assert res_p5["defect_area_percent"] == res_p2["defect_area_percent"]


def test_library_errors_and_cli_exit(tmp_path, capsys):
    with pytest.raises(FileNotFoundError):
        detect.analyze(str(tmp_path / "missing.pgm"))

    bad_file = tmp_path / "bad.bin"
    bad_file.write_bytes(b"NOT_AN_IMAGE")
    with pytest.raises(ValueError):
        detect.analyze(str(bad_file))

    assert detect.main([str(tmp_path / "missing.pgm")]) == 1
    assert "Error:" in capsys.readouterr().err

    assert detect.main(["--synthetic"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["defect_regions"] >= 1
