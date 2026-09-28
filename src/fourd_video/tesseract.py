"""Canonical 4D geometry; transform/project with fourd_video.math4d."""

from itertools import combinations, product

import numpy as np
from numpy.typing import NDArray


def generate_tesseract() -> tuple[NDArray[np.float64], NDArray[np.int64]]:
    """Return fresh (16, 4) vertices and (32, 2) undirected index pairs.

    Vertices are lexicographic in [x, y, z, t], -1 before +1 (t varies fastest).
    Edges are lexicographic pairs i < j, differing in exactly one coordinate.
    """
    vertices = np.array(list(product((-1.0, 1.0), repeat=4)), dtype=np.float64)
    edges = np.array(
        [
            (i, j)
            for i, j in combinations(range(16), 2)
            if np.count_nonzero(vertices[i] != vertices[j]) == 1
        ],
        dtype=np.int64,
    )
    return vertices, edges
