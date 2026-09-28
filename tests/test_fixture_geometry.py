"""Validate 4D structure independently of what a 3D projection can show."""

from pathlib import Path

import numpy as np
import pytest
from numpy.testing import assert_allclose

from fourd_video import math4d as m
from fourd_video.assets import read_asset
from fourd_video.tesseract import generate_tesseract

ROOT = Path(__file__).resolve().parents[1] / "examples" / "synthetic"
TOL = {"atol": 1e-6, "rtol": 1e-6}


@pytest.mark.parametrize(
    "name,rank",
    [
        ("stationary-point", 1),
        ("constant-velocity-x", 1),
        ("constant-acceleration-x", 2),
    ],
)
def test_fixture_structure_in_canonical_and_rotated_space(name, rank):
    asset = read_asset(ROOT / name)
    points = np.array([s[:4] for s in asset.samples], dtype=np.float64)
    t = points[:, 3]
    p = asset.metadata["ground_truth"]["parameters"]
    expected_x = p["x0"] + p.get("v", p.get("v0", 0)) * t + 0.5 * p.get("a", 0) * t**2
    assert_allclose(points[:, 0], expected_x, **TOL)
    assert_allclose(points[:, 1], p["y0"], **TOL)
    assert_allclose(points[:, 2], p["z0"], **TOL)
    matrix = m.compose_rotations([m.rotation_xt(0.6), m.rotation_zt(-0.4)])
    rotated = m.apply_rotation(points, matrix)
    assert_allclose(
        np.linalg.norm(points, axis=1), np.linalg.norm(rotated, axis=1), **TOL
    )
    # Affine rank 1 is a line; rank 2 rejects collinearity for acceleration.
    # 1e-6 covers float32 asset quantization; singular values are well separated.
    for coordinates in (points, rotated):
        assert np.linalg.matrix_rank(coordinates - coordinates[50], tol=1e-6) == rank
    second = np.diff(points, n=2, axis=0)
    rotated_second = np.diff(rotated, n=2, axis=0)
    assert_allclose(
        np.linalg.norm(second, axis=1), np.linalg.norm(rotated_second, axis=1), **TOL
    )
    if rank == 2:
        assert np.all(np.linalg.norm(second, axis=1) > 1e-4)
        assert_allclose(second[:, 0], 0.55 * 0.02**2, **TOL)
    else:
        assert_allclose(second, 0, **TOL)
    if name == "stationary-point":
        assert np.ptp(t) == 2
        assert_allclose(np.diff(points[:, :3], axis=0), 0, **TOL)
        assert np.ptp(rotated[:, 0]) > 1
        assert_allclose(rotated - rotated[50], t[:, None] * matrix[:, 3], **TOL)
        # Unrotated orthographic projection collapses this valid 4D line.
        assert_allclose(np.diff(m.project_orthographic(points), axis=0), 0, **TOL)
    mask = m.source_time_mask(points, 0, 0)
    assert np.flatnonzero(mask).tolist() == [50]
    # A ZT view retains independent x and source-time directions in 3D.
    visible = m.project_orthographic(m.apply_rotation(points, m.rotation_zt(0.7)))
    assert np.linalg.matrix_rank(visible - visible[50], tol=1e-6) == rank


def test_tesseract_topology():
    vertices, edges = generate_tesseract()
    assert vertices.shape == (16, 4)
    assert edges.shape == (32, 2)
    assert set(vertices.ravel()) == {-1, 1}
    assert len(set(map(tuple, vertices))) == 16
    assert len(set(map(tuple, edges))) == 32
    assert np.all(edges[:, 0] < edges[:, 1])
    assert edges.min() == 0 and edges.max() == 15
    assert_allclose(np.bincount(edges.ravel()), 4)
    for i in range(16):
        for j in range(i + 1, 16):
            assert ((i, j) in set(map(tuple, edges))) == (
                np.count_nonzero(vertices[i] != vertices[j]) == 1
            )
    again, again_edges = generate_tesseract()
    assert_allclose(again, vertices)
    assert_allclose(again_edges, edges)
    assert not np.shares_memory(again, vertices)


@pytest.mark.parametrize("rotation", [m.rotation_xt, m.rotation_yt, m.rotation_zt])
def test_tesseract_uses_scene_pipeline_and_global_projection_safety(rotation):
    vertices, edges = generate_tesseract()
    scene = np.array([s[:4] for s in read_asset(ROOT / "stationary-point").samples])
    combined = np.concatenate([scene, vertices])
    rotated = m.apply_rotation(combined, rotation(np.pi / 4))
    for project in (m.project_orthographic, m.project_perspective):
        projected = project(rotated)
        assert projected.shape == (117, 3)
        assert np.isfinite(projected).all()
    transformed_vertices = rotated[-16:]
    assert_allclose(
        np.linalg.norm(
            transformed_vertices[edges[:, 0]] - transformed_vertices[edges[:, 1]],
            axis=1,
        ),
        2,
        **TOL,
    )
    # Scene alone is safe at d4=1.5; rotated chamber violates the 0.1 margin.
    m.project_perspective(rotated[:-16], d4=1.5)
    with pytest.raises(ValueError, match="margin"):
        m.project_perspective(rotated, d4=1.5)
