"""Canonical signs, column semantics, invariants, projection, and slicing."""

import numpy as np
import pytest
from numpy.testing import assert_allclose

from fourd_video import math4d as m

PLANES = [
    (m.rotation_xy, 0, 1),
    (m.rotation_xz, 0, 2),
    (m.rotation_yz, 1, 2),
    (m.rotation_xt, 0, 3),
    (m.rotation_yt, 1, 3),
    (m.rotation_zt, 2, 3),
]
TOL = {"atol": 1e-6, "rtol": 1e-6}


@pytest.mark.parametrize("rotation,a,b", PLANES)
def test_rotation_invariants_and_orientation(rotation, a, b):
    points = np.vstack(
        ([1, 2, 3, 4], np.eye(4), np.random.default_rng(3).normal(size=(100, 4)))
    )
    original = points.copy()
    for angle in (0, 2 * np.pi):
        assert_allclose(m.apply_rotation(points, rotation(angle)), points, **TOL)
    quarter = points.copy()
    quarter[:, a], quarter[:, b] = -points[:, b], points[:, a]
    assert_allclose(m.apply_rotation(points, rotation(np.pi / 2)), quarter, **TOL)
    for angle in (0.37, -1.2, 2.8):
        matrix = rotation(angle)
        assert matrix.shape == (4, 4)
        assert matrix.dtype == np.float64
        assert_allclose(matrix.T @ matrix, np.eye(4), **TOL)
        assert_allclose(np.linalg.det(matrix), 1, **TOL)
        rotated = m.apply_rotation(points, matrix)
        assert_allclose(
            np.linalg.norm(rotated, axis=-1), np.linalg.norm(points, axis=-1), **TOL
        )
        assert_allclose(m.apply_rotation(rotated, rotation(-angle)), points, **TOL)
    assert_allclose(points, original, atol=0, rtol=0)


def test_composition_order_and_noncommutativity():
    xt, zt = m.rotation_xt(np.pi / 2), m.rotation_zt(np.pi / 2)
    matrix = m.compose_rotations([xt, zt])
    assert_allclose(matrix, zt @ xt, **TOL)
    assert_allclose(m.apply_rotation([1, 2, 3, 4], matrix), [-4, 2, -1, 3], **TOL)
    assert_allclose(
        m.apply_rotation([1, 2, 3, 4], matrix),
        m.apply_rotation(m.apply_rotation([1, 2, 3, 4], xt), zt),
        **TOL,
    )
    assert not np.allclose(matrix, m.compose_rotations([zt, xt]))
    xt, yt = m.rotation_xt(0.7), m.rotation_yt(-0.4)
    assert not np.allclose(xt @ yt, yt @ xt)
    assert_allclose(matrix.T @ matrix, np.eye(4), **TOL)
    assert_allclose(np.linalg.det(matrix), 1, **TOL)
    assert_allclose(m.compose_rotations([]), np.eye(4), **TOL)


def test_batch_shapes_precision_and_no_mutation():
    points = np.ones((2, 3, 4), dtype=np.float32)
    matrix = m.rotation_xt(0.3)
    saved = matrix.copy()
    for output in (
        m.apply_rotation(points, matrix),
        m.project_orthographic(points),
        m.project_perspective(points),
    ):
        assert output.shape[:-1] == (2, 3)
        assert output.dtype == np.float64
        assert not np.shares_memory(output, points)
    assert_allclose(points, 1)
    assert_allclose(matrix, saved)
    assert m.apply_rotation(np.empty((0, 4)), matrix).shape == (0, 4)
    assert m.project_perspective(np.empty((0, 4))).shape == (0, 3)
    assert m.project_orthographic(np.empty((0, 4))).shape == (0, 3)
    assert m.apply_rotation(np.zeros((100_000, 4)), matrix).shape == (100_000, 4)


def test_projections():
    points = np.array([[1, 2, -3, -1], [1, 2, -3, 0], [1, 2, -3, 1]])
    assert_allclose(m.project_orthographic(points), points[:, :3], **TOL)
    assert_allclose(m.project_orthographic([1, 2, 3, 4]), [1, 2, 3], **TOL)
    projected = m.project_perspective(points)
    assert_allclose(projected, [[0.75, 1.5, -2.25], [1, 2, -3], [1.5, 3, -4.5]], **TOL)
    assert np.all(np.diff(np.linalg.norm(projected, axis=-1)) > 0)
    assert_allclose(m.project_perspective([1, 2, 3, 0]), [1, 2, 3], **TOL)
    # Exact margin equality is valid, without clipping.
    assert_allclose(m.project_perspective([1, 0, 0, 2.5], margin=0.5), [6, 0, 0], **TOL)
    rotated = m.apply_rotation([1, 2, 3, 0], m.rotation_xt(np.pi / 2))
    assert_allclose(m.project_orthographic(rotated), [0, 2, 3], **TOL)
    assert_allclose(m.project_perspective(rotated), [0, 3, 4.5], **TOL)


@pytest.mark.parametrize("time", [2.95, 3 - 1e-7, 3, 3.1, 4])
def test_perspective_rejects_entire_unsafe_batch(time):
    with pytest.raises(ValueError, match="margin"):
        m.project_perspective([[1, 0, 0, 0], [1, 0, 0, time]])


@pytest.mark.parametrize(
    "kwargs",
    [
        {"margin": 0},
        {"margin": -1},
        {"margin": 1e-6},
        {"epsilon": 0},
        {"epsilon": -1},
        {"epsilon": 0.01},
        {"d4": 0},
        {"d4": -1},
        {"d4": np.inf},
        {"margin": np.nan},
        {"epsilon": np.inf},
    ],
)
def test_invalid_perspective_parameters(kwargs):
    with pytest.raises(ValueError):
        m.project_perspective([1, 2, 3, 0], **kwargs)


def test_perspective_overflow_is_explicit():
    with pytest.raises(FloatingPointError):
        m.project_perspective([1e308, 0, 0, 2.5], margin=0.5)


@pytest.mark.parametrize(
    "points", [0, [], [1, 2, 3], [[1, 2, 3, np.nan]], [1, 2, np.inf, 0]]
)
def test_invalid_points(points):
    for operation in (
        m.project_orthographic,
        m.project_perspective,
        lambda p: m.apply_rotation(p, np.eye(4)),
        lambda p: m.source_time_mask(p, 0, 0),
    ):
        with pytest.raises(ValueError):
            operation(points)


def test_invalid_matrices_and_angles():
    for matrix in (np.eye(3), np.full((4, 4), np.nan)):
        with pytest.raises(ValueError):
            m.apply_rotation([1, 2, 3, 4], matrix)
        with pytest.raises(ValueError):
            m.compose_rotations([matrix])
    for rotation, _, _ in PLANES:
        with pytest.raises(ValueError):
            rotation(np.inf)


@pytest.mark.parametrize(
    "tau,delta,expected",
    [
        (0, 0, [2]),
        (0, 0.5, [1, 2, 3]),
        (-1, 0.5, [0, 1]),
        (1, 0.5, [3, 4]),
        (0.25, 0, []),
        (0, 2, [0, 1, 2, 3, 4]),
    ],
)
def test_source_time_slice(tau, delta, expected):
    points = np.array([[0.25, 0, 0, t] for t in [-1, -0.5, 0, 0.5, 1]])
    mask = m.source_time_mask(points, tau, delta)
    assert np.flatnonzero(mask).tolist() == expected
    assert mask.dtype == np.bool_
    # Retain membership before rotation; transformed t is constant at this angle.
    rotated_slice = m.apply_rotation(points[mask], m.rotation_xt(np.pi / 2))
    assert_allclose(rotated_slice[:, 0], -points[expected, 3], **TOL)
    assert m.source_time_mask(np.empty((0, 4)), tau, delta).shape == (0,)


@pytest.mark.parametrize(
    "tau,delta", [(0, -1), (-1.1, 0), (1.1, 0), (np.nan, 0), (0, np.inf)]
)
def test_invalid_slice_parameters(tau, delta):
    with pytest.raises(ValueError):
        m.source_time_mask([0, 0, 0, 0], tau, delta)
