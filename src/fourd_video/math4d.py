"""Canonical v1 float64 mathematics in [x, y, z, t] order.

Matrices are indexed [row, column] and act on column vectors: p' = R @ p.
Arrays store points on the last axis; points @ R.T implements that same action.
All public operations return new arrays and leave inputs unchanged.
"""

from collections.abc import Iterable

import numpy as np
from numpy.typing import ArrayLike, NDArray

FloatArray = NDArray[np.float64]


def _points(points: ArrayLike) -> FloatArray:
    result = np.asarray(points, dtype=np.float64)
    if result.ndim < 1 or result.shape[-1] != 4:
        raise ValueError("points must have shape (..., 4) in [x, y, z, t] order")
    if not np.isfinite(result).all():
        raise ValueError("points must be finite")
    return result


def _matrix(matrix: ArrayLike) -> FloatArray:
    result = np.asarray(matrix, dtype=np.float64)
    if result.shape != (4, 4) or not np.isfinite(result).all():
        raise ValueError("matrix must be a finite 4 by 4 array")
    return result


def _rotation(a: int, b: int, theta: float) -> FloatArray:
    if not np.isfinite(theta):
        raise ValueError("theta must be finite radians")
    c, s = np.cos(theta), np.sin(theta)
    matrix = np.eye(4, dtype=np.float64)
    matrix[a, a] = matrix[b, b] = c
    matrix[a, b], matrix[b, a] = -s, s
    return matrix


def rotation_xy(theta: float) -> FloatArray:
    """Rotate XY: x' = x*cos(theta) - y*sin(theta)."""
    return _rotation(0, 1, theta)


def rotation_xz(theta: float) -> FloatArray:
    """Rotate XZ: x' = x*cos(theta) - z*sin(theta)."""
    return _rotation(0, 2, theta)


def rotation_yz(theta: float) -> FloatArray:
    """Rotate YZ: y' = y*cos(theta) - z*sin(theta)."""
    return _rotation(1, 2, theta)


def rotation_xt(theta: float) -> FloatArray:
    """Rotate XT: x' = x*cos(theta) - t*sin(theta)."""
    return _rotation(0, 3, theta)


def rotation_yt(theta: float) -> FloatArray:
    """Rotate YT: y' = y*cos(theta) - t*sin(theta)."""
    return _rotation(1, 3, theta)


def rotation_zt(theta: float) -> FloatArray:
    """Rotate ZT: z' = z*cos(theta) - t*sin(theta)."""
    return _rotation(2, 3, theta)


def apply_rotation(points: ArrayLike, matrix: ArrayLike) -> FloatArray:
    """Apply a supplied rotation to one point or (..., 4) points, as R @ p."""
    with np.errstate(over="raise", invalid="raise"):
        return _points(points) @ _matrix(matrix).T


def compose_rotations(matrices: Iterable[ArrayLike]) -> FloatArray:
    """Apply matrices in listed order: [XT, ZT] returns ZT @ XT.

    An empty sequence returns identity. Inputs are expected to be rotations;
    shape/finiteness are checked, but orthogonality is not recomputed here.
    """
    result = np.eye(4, dtype=np.float64)
    with np.errstate(over="raise", invalid="raise"):
        for matrix in matrices:
            result = _matrix(matrix) @ result
    return result


def project_orthographic(points4d: ArrayLike) -> FloatArray:
    """Return transformed spatial coordinates directly, with shape (..., 3)."""
    return _points(points4d)[..., :3].copy()


def project_perspective(
    points4d: ArrayLike,
    d4: float = 3.0,
    *,
    margin: float = 0.1,
    epsilon: float = 1e-6,
) -> FloatArray:
    """Project rotated points using xyz * d4 / (d4 - t').

    Supply all geometry (including the rotated tesseract) to enforce the global
    condition d4 >= max(t') + margin. Recheck after any geometry/rotation change.
    Default margin 0.1 is 100,000 times epsilon; custom margins must be at least
    100 times epsilon. d4 and epsilon must be positive and finite. Empty batches
    return empty arrays. Unsafe geometry raises ValueError without clipping;
    arithmetic overflow raises FloatingPointError, never silent infinities.
    This distance has no relationship to an ordinary 3D camera.
    """
    points = _points(points4d)
    if not all(np.isfinite(v) and v > 0 for v in (d4, margin, epsilon)):
        raise ValueError("d4, margin and epsilon must be positive and finite")
    if margin / 100 < epsilon:
        raise ValueError("margin must be at least 100 times epsilon")
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        times = points[..., 3]
        denominators = d4 - times
        if times.size and (
            d4 < float(np.max(times)) + margin
            or np.any(times >= d4)
            or np.any(denominators <= epsilon)
        ):
            raise ValueError("Unsafe perspective: require d4 >= max(t') + margin")
        return points[..., :3] * (d4 / denominators)[..., np.newaxis]


def source_time_mask(
    points4d: ArrayLike,
    tau: float,
    delta: float,
) -> NDArray[np.bool_]:
    """Select abs(t - tau) <= delta on SOURCE coordinates, before rotation.

    Returns a mask with shape points.shape[:-1], also usable on sample metadata.
    Callers must supply canonical points, never transformed points.
    """
    points = _points(points4d)
    if not np.isfinite(tau) or not -1 <= tau <= 1:
        raise ValueError("tau must be finite and in [-1, 1]")
    if not np.isfinite(delta) or delta < 0:
        raise ValueError("delta must be finite and nonnegative")
    with np.errstate(over="raise", invalid="raise"):
        return np.abs(points[..., 3] - tau) <= delta
