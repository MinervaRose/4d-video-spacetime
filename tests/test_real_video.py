"""WO-005 tests use observations, never synthetic substitutes for model inference."""

import hashlib
from pathlib import Path

import numpy as np
import pytest

from fourd_video.assets import read_asset, write_asset
from fourd_video.real_video import (
    ROI,
    Settings,
    construct_asset,
    image_xy,
    normalize_scene,
    normalized_time,
    query_grid,
    sample_depth,
    sequence_relative_z,
    verify_source,
)


def test_locked_source_and_query_grid(tmp_path):
    approved = Path(__file__).resolve().parents[1] / "examples/real/grundig/source.webm"
    assert verify_source(approved) == (
        "eeed18c4fc74520b7b54759edccfa340743b27aff49660895416d1f5b12ad64a"
    )
    path = tmp_path / "source.webm"
    path.write_bytes(b"wrong source")
    with pytest.raises(ValueError, match="SHA-256"):
        verify_source(path)
    grid = query_grid()
    assert grid.shape == (651, 2)
    assert tuple(grid[0]) == ROI[:2]
    assert tuple(grid[-1]) == ROI[2:]
    assert tuple(grid[21]) == (620, 52)


def test_image_axes_and_actual_time():
    np.testing.assert_allclose(
        image_xy(np.array([[0, 0], [960, 540], [1920, 1080]]), 1920, 1080),
        [[-1, 1], [0, 0], [1, -1]],
    )
    assert normalized_time([0.02, 0.12, 0.42]).tolist() == pytest.approx([-1, -0.5, 1])
    assert normalized_time([3.14]).tolist() == [0]
    with pytest.raises(ValueError, match="strictly"):
        normalized_time([0, 0])


def test_depth_sampling_uses_pixel_centres_and_rejects_missing_values():
    depth = np.array([[[1, 2], [3, 4]]], dtype=float)
    uv = np.array([[[1.5, 1.5], [0.5, 0.5], [4, 1]]], dtype=float)
    sampled = sample_depth(depth, uv, 4, 4)
    np.testing.assert_allclose(sampled[:, :2], [[2.5, 1]])
    assert np.isnan(sampled[0, 2])
    depth[0, 1, 1] = np.nan
    assert np.isnan(sample_depth(depth, uv[:, :1], 4, 4)[0, 0])


def test_depth_mapping_and_scene_normalization_use_one_sequence_scale():
    maps = np.array([[[0, 2]], [[10, 20]]], dtype=float)
    z, info = sequence_relative_z(maps, np.array([[2], [10]], dtype=float))
    assert z[:, 0] == pytest.approx([-0.8, 0.0])
    assert info["raw_min"] == 0 and info["raw_max"] == 20
    points, spatial = normalize_scene(np.array([[0, 2, -1], [2, 4, 1]], dtype=float))
    np.testing.assert_allclose(points, [[-1, -1, -1], [1, 1, 1]])
    assert spatial["center_original"] == [1, 3, 0]


def test_asset_retains_track_ids_time_and_gaps(tmp_path):
    indices = np.array([0, 2, 4])
    times = np.array([0.02, 0.12, 0.42])
    tracks = np.array(
        [
            [[960, 540], [1000, 500], [900, 500], [1100, 500]],
            [[970, 540], [1000, 500], [900, 500], [1100, 500]],
            [[980, 540], [1000, 500], [900, 500], [1100, 500]],
        ],
        dtype=float,
    )
    visible = np.array(
        [
            [True, True, False, False],
            [False, True, False, False],
            [True, True, False, False],
        ]
    )
    depth = np.array([[[1, 2]], [[2, 3]], [[3, 4]]], dtype=float)
    asset, diagnostics = construct_asset(
        frame_indices=indices,
        timestamps=times,
        tracks_uv=tracks,
        visible=visible,
        depth=depth,
        provenance={"test": True},
        settings=Settings(grid_columns=2, grid_rows=2, min_visible_fraction=0.5),
        created_utc="2026-10-01T00:00:00Z",
    )
    assert len(asset.samples) == 5
    assert [s.track_id for s in asset.samples] == [0, 1, 1, 0, 1]
    assert [s.frame_index for s in asset.samples] == [0, 0, 2, 4, 4]
    assert [s.t for s in asset.samples] == pytest.approx([-1, -1, -0.5, 1, 1])
    assert [s.source_time_seconds for s in asset.samples] == pytest.approx(
        [0.02, 0.02, 0.12, 0.42, 0.42]
    )
    assert diagnostics["occluded_observations"] == 7
    assert diagnostics["retained_track_count"] == 2
    write_asset(asset, tmp_path)
    restored = read_asset(tmp_path)
    assert len(restored.samples) == 5
    assert restored.metadata["scene_id"] == "grundig"
    assert restored.metadata["source"]["derivative_sha256"] == (
        "eeed18c4fc74520b7b54759edccfa340743b27aff49660895416d1f5b12ad64a"
    )
    assert restored.metadata["source"]["license"] == "CC BY-SA 4.0"
    assert restored.metadata["provenance"]["roi_source_pixels"] == list(ROI)
    for line in (tmp_path / "checksums.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == digest


def test_invalid_depth_is_counted_and_never_exported():
    kwargs = dict(
        frame_indices=np.array([0, 1]),
        timestamps=np.array([0.0, 1.0]),
        tracks_uv=np.array([[[960.0, 540.0]] * 4] * 2),
        visible=np.array([[True, False, False, False]] * 2),
        provenance={},
        settings=Settings(grid_columns=2, grid_rows=2, min_visible_fraction=0.5),
    )
    with pytest.raises(ValueError, match="No finite"):
        construct_asset(**kwargs, depth=np.full((2, 1, 1), np.nan))
    asset, diagnostic = construct_asset(
        **kwargs,
        depth=np.array([[[2.0]], [[np.nan]]]),
    )
    assert len(asset.samples) == 1
    assert diagnostic["missing_or_invalid_track_depth"] == 1
    assert np.isfinite(np.array(asset.samples[0][:4])).all()


def test_asset_rejects_track_count_that_disagrees_with_query_grid():
    with pytest.raises(
        ValueError, match="Track count 2 does not match query grid 2 x 2"
    ):
        construct_asset(
            frame_indices=np.array([0, 1]),
            timestamps=np.array([0.0, 1.0]),
            tracks_uv=np.full((2, 2, 2), 500.0),
            visible=np.ones((2, 2), dtype=bool),
            depth=np.ones((2, 1, 1)),
            provenance={},
            settings=Settings(grid_columns=2, grid_rows=2),
        )
