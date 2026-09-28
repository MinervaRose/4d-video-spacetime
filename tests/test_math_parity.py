"""The checked-in analytical reference is independent of implementation output."""

import json
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose

from fourd_video import math4d as m

REFERENCE = (
    Path(__file__).resolve().parents[1]
    / "examples"
    / "math-parity"
    / "reference-cases.json"
)


def test_reference_schema_and_known_cases():
    raw = REFERENCE.read_text(encoding="utf-8")
    reference = json.loads(raw)
    assert reference["schema_version"] == reference["math_spec_version"] == "1.0"
    assert reference["coordinate_order"] == ["x", "y", "z", "t"]
    assert reference["angle_unit"] == "radians"
    assert reference["matrix_layout"] == "rows; matrix[row][column]"
    assert reference["vector_convention"] == "column; transformed = matrix @ input"
    assert reference["operation_order"] == (
        "listed execution order; [XT, ZT] composes as R_ZT @ R_XT"
    )
    assert reference["tolerance"] == {"atol": 1e-6, "rtol": 1e-6}
    expected = {
        "xt-quarter-turn": [-4, 2, 3, 1],
        "yt-quarter-turn": [1, -4, 3, 2],
        "zt-quarter-turn": [1, 2, -4, 3],
        "composed-xt-zt": [-4, 2, -1, 3],
        "orthographic-projection": [-4, 2, 3, 1],
        "perspective-projection": [-4, 2, 3, 1],
    }
    cases = reference["cases"]
    assert [case["name"] for case in cases] == list(expected)
    for case in cases:
        assert case["input"] == [1, 2, 3, 4]
        assert case["expected4d"] == expected[case["name"]]
        rotations = [
            getattr(m, "rotation_" + op["rotation"].lower())(op["theta"])
            for op in case["operations"]
        ]
        matrix = m.compose_rotations(rotations)
        result = m.apply_rotation(case["input"], matrix)
        assert_allclose(result, case["expected4d"], **reference["tolerance"])
        assert np.isfinite(result).all()
        if "expected_matrix" in case:
            assert_allclose(matrix, case["expected_matrix"], **reference["tolerance"])
        if "projection" in case:
            options = case["projection"].copy()
            mode = options.pop("mode")
            result3d = getattr(m, "project_" + mode)(result, **options)
            assert_allclose(result3d, case["expected3d"], **reference["tolerance"])
    # A static fixture: repeated evaluations neither rewrite nor timestamp it.
    assert REFERENCE.read_text(encoding="utf-8") == raw
    assert json.loads(json.dumps(reference, allow_nan=False)) == reference
