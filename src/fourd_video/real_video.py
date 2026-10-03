"""Deterministic WO-005 transformations; upstream inference is deliberately separate.

Coordinates use continuous source raster coordinates (origin at top left). Depth
maps are sampled at corresponding pixel centres. No operation works per frame
when setting a depth scale or spatial normalization.
"""

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from math import ceil
from pathlib import Path

import numpy as np

from fourd_video.assets import COORDINATE_SYSTEM, Asset, Sample, validate_asset

SOURCE_SHA256 = "eeed18c4fc74520b7b54759edccfa340743b27aff49660895416d1f5b12ad64a"
ORIGINAL_SHA256 = "bc232f1c41734f30242cca1d107712790f4255f3ab004982939e8e18c5b67cfa"
SOURCE_WIDTH = 1920
SOURCE_HEIGHT = 1080
ROI = (620, 20, 1160, 980)  # Human approved; never inferred or tightened.


@dataclass(frozen=True)
class Settings:
    grid_columns: int = 21
    grid_rows: int = 31
    min_visible_fraction: float = 0.5

    def validate(self) -> None:
        if self.grid_columns < 2 or self.grid_rows < 2:
            raise ValueError("Query grid must have at least two rows and columns")
        if not 0 < self.min_visible_fraction <= 1:
            raise ValueError("min_visible_fraction must be in (0, 1]")


def verify_source(path: str | Path) -> str:
    digest = sha256(Path(path).read_bytes()).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError(f"Unexpected WO-005 source SHA-256: {digest}")
    return digest


def query_grid(settings: Settings = Settings()) -> np.ndarray:
    """Return stable query IDs in row-major order, as source (u,v) pixels."""
    settings.validate()
    left, top, right, bottom = ROI
    u = np.linspace(left, right, settings.grid_columns, dtype=np.float64)
    v = np.linspace(top, bottom, settings.grid_rows, dtype=np.float64)
    uu, vv = np.meshgrid(u, v)
    return np.column_stack((uu.ravel(), vv.ravel()))


def normalized_time(timestamps: np.ndarray) -> np.ndarray:
    times = np.asarray(timestamps, dtype=np.float64)
    if times.ndim != 1 or not len(times) or not np.isfinite(times).all():
        raise ValueError("Retained timestamps must be a nonempty finite vector")
    if len(times) > 1 and np.any(np.diff(times) <= 0):
        raise ValueError("Retained timestamps must increase strictly")
    if len(times) == 1:
        return np.zeros(1, dtype=np.float64)
    return 2 * (times - times[0]) / (times[-1] - times[0]) - 1


def image_xy(uv: np.ndarray, width: int, height: int) -> np.ndarray:
    """Map source raster boundaries [0,W]x[0,H] to canonical image axes."""
    points = np.asarray(uv, dtype=np.float64)
    if width <= 0 or height <= 0 or points.shape[-1] != 2:
        raise ValueError("Invalid image dimensions or coordinates")
    result = np.empty_like(points)
    result[..., 0] = 2 * points[..., 0] / width - 1
    result[..., 1] = 1 - 2 * points[..., 1] / height
    return result


def sample_depth(
    depth: np.ndarray, uv: np.ndarray, width: int, height: int
) -> np.ndarray:
    """Bilinear depth at source pixels, mapping pixel centres across resolutions.

    An unavailable source location or any nonfinite contributing depth pixel
    yields NaN. No boundary clipping or replacement is performed.
    """
    maps = np.asarray(depth, dtype=np.float64)
    points = np.asarray(uv, dtype=np.float64)
    if (
        maps.ndim != 3
        or points.ndim != 3
        or points.shape[0] != maps.shape[0]
        or points.shape[2] != 2
    ):
        raise ValueError("Expected depth [frame,height,width] and uv [frame,track,2]")
    if width <= 0 or height <= 0 or min(maps.shape) <= 0:
        raise ValueError("Invalid image or depth dimensions")
    frames, depth_height, depth_width = maps.shape
    output = np.full(points.shape[:2], np.nan, dtype=np.float64)
    for frame in range(frames):
        for track, (u, v) in enumerate(points[frame]):
            if not np.isfinite((u, v)).all() or not (
                0 <= u < width and 0 <= v < height
            ):
                continue
            du = (u + 0.5) * depth_width / width - 0.5
            dv = (v + 0.5) * depth_height / height - 0.5
            # At the outer half-pixel only, replicate the edge pixel. This is
            # the usual bilinear boundary convention, not a depth imputation.
            du = min(max(du, 0.0), depth_width - 1.0)
            dv = min(max(dv, 0.0), depth_height - 1.0)
            x0, y0 = int(np.floor(du)), int(np.floor(dv))
            x1, y1 = min(x0 + 1, depth_width - 1), min(y0 + 1, depth_height - 1)
            wx, wy = du - x0, dv - y0
            values = maps[frame, [y0, y0, y1, y1], [x0, x1, x0, x1]]
            weights = np.array(
                [(1 - wx) * (1 - wy), wx * (1 - wy), (1 - wx) * wy, wx * wy]
            )
            if np.isfinite(values[weights > 0]).all():
                output[frame, track] = float(
                    np.sum(values[weights > 0] * weights[weights > 0])
                )
    return output


def sequence_relative_z(
    depth: np.ndarray, sampled: np.ndarray
) -> tuple[np.ndarray, dict]:
    """Use one full-sequence range; larger inverse-depth means nearer (+z)."""
    values = np.asarray(depth, dtype=np.float64)
    finite = values[np.isfinite(values)]
    if not finite.size:
        raise ValueError("No finite numerical relative depth")
    lower, upper = float(finite.min()), float(finite.max())
    tracks = np.asarray(sampled, dtype=np.float64)
    if lower == upper:
        z = np.where(np.isfinite(tracks), 0.0, np.nan)
    else:
        z = 2 * (tracks - lower) / (upper - lower) - 1
    return z, {
        "method": "full-sequence-affine-inverse-depth",
        "raw_min": lower,
        "raw_max": upper,
        "larger_raw_is_nearer": True,
        "constant_depth_maps_to_zero": lower == upper,
    }


def normalize_scene(xyz: np.ndarray) -> tuple[np.ndarray, dict]:
    """Mean centre all exported observations, then uniformly fit max |axis| to 1."""
    points = np.asarray(xyz, dtype=np.float64)
    if (
        points.ndim != 2
        or points.shape[1] != 3
        or not len(points)
        or not np.isfinite(points).all()
    ):
        raise ValueError("Expected nonempty finite [sample,3] coordinates")
    center = points.mean(axis=0)
    centered = points - center
    extent = float(np.max(np.abs(centered)))
    scale = 1.0 / extent if extent else 1.0
    result = centered * scale
    return result, {
        "applied": True,
        "method": "sample-mean-and-uniform-max-abs",
        "center_original": center.tolist(),
        "scale_factor": scale,
        "target_extent": [-1.0, 1.0],
        "original_units": "normalized-image-and-relative-depth",
        "raw_min": points.min(axis=0).tolist(),
        "raw_max": points.max(axis=0).tolist(),
        "final_min": result.min(axis=0).tolist(),
        "final_max": result.max(axis=0).tolist(),
        "outlier_policy": "none",
    }


def construct_asset(
    *,
    frame_indices: np.ndarray,
    timestamps: np.ndarray,
    tracks_uv: np.ndarray,
    visible: np.ndarray,
    depth: np.ndarray,
    provenance: dict,
    settings: Settings = Settings(),
    created_utc: str | None = None,
) -> tuple[Asset, dict]:
    """Join aligned offline outputs and return a v1 asset plus diagnostics.

    Input tracks are source-resolution (u,v) with shape [frame,query,2].
    Query index is the stable track ID. Invisible and invalid observations are
    counted, never interpolated. `provenance` is the caller's verified record
    of exact upstream revisions, checkpoints and processing parameters.
    """
    settings.validate()
    indices = np.asarray(frame_indices)
    times = np.asarray(timestamps, dtype=np.float64)
    uv = np.asarray(tracks_uv, dtype=np.float64)
    visibility = np.asarray(visible)
    maps = np.asarray(depth, dtype=np.float64)
    count = len(times)
    if (
        indices.shape != (count,)
        or not np.issubdtype(indices.dtype, np.integer)
        or np.any(indices < 0)
        or np.any(np.diff(indices) <= 0)
    ):
        raise ValueError("frame_indices must be unique increasing nonnegative integers")
    if (
        uv.ndim != 3
        or uv.shape[0] != count
        or uv.shape[2] != 2
        or visibility.shape != uv.shape[:2]
        or visibility.dtype != np.bool_
        or maps.ndim != 3
        or maps.shape[0] != count
        or uv.shape[1] == 0
    ):
        raise ValueError("Tracking, visibility and depth frame shapes disagree")
    expected_queries = settings.grid_columns * settings.grid_rows
    if uv.shape[1] != expected_queries:
        raise ValueError(
            f"Track count {uv.shape[1]} does not match query grid "
            f"{settings.grid_columns} x {settings.grid_rows} ({expected_queries})"
        )
    t = normalized_time(times)
    sampled = sample_depth(maps, uv, SOURCE_WIDTH, SOURCE_HEIGHT)
    z, depth_mapping = sequence_relative_z(maps, sampled)
    inside = (
        np.isfinite(uv).all(axis=2)
        & (uv[..., 0] >= 0)
        & (uv[..., 0] < SOURCE_WIDTH)
        & (uv[..., 1] >= 0)
        & (uv[..., 1] < SOURCE_HEIGHT)
    )
    valid = visibility & inside & np.isfinite(z)
    minimum = ceil(settings.min_visible_fraction * count)
    retained = np.flatnonzero(np.sum(valid, axis=0) >= minimum)
    export_mask = valid.copy()
    export_mask[:, np.setdiff1d(np.arange(uv.shape[1]), retained)] = False
    frame_ids, track_ids = np.nonzero(export_mask)
    if not len(frame_ids):
        raise ValueError("No tracks satisfy the declared retention rule")
    xy = image_xy(uv[frame_ids, track_ids], SOURCE_WIDTH, SOURCE_HEIGHT)
    raw_xyz = np.column_stack((xy, z[frame_ids, track_ids]))
    xyz, spatial = normalize_scene(raw_xyz)
    samples = tuple(
        Sample(
            x=float(p[0]),
            y=float(p[1]),
            z=float(p[2]),
            t=float(t[f]),
            point_id=i,
            track_id=int(q),
            frame_index=int(indices[f]),
            source_time_seconds=float(times[f]),
        )
        for i, (f, q, p) in enumerate(zip(frame_ids, track_ids, xyz, strict=True))
    )
    diagnostics = {
        "source_frame_count": None,
        "processed_frame_count": count,
        "first_retained_timestamp": float(times[0]),
        "last_retained_timestamp": float(times[-1]),
        "initial_query_count": int(uv.shape[1]),
        "retained_track_count": int(len(retained)),
        "retained_track_ids": retained.tolist(),
        "retained_valid_track_lengths": valid.sum(axis=0)[retained]
        .astype(int)
        .tolist(),
        "retained_track_length_quartiles": np.percentile(
            valid.sum(axis=0)[retained], [0, 25, 50, 75, 100]
        ).tolist(),
        "visible_observations_per_track": visibility.sum(axis=0).astype(int).tolist(),
        "valid_observations_per_track": valid.sum(axis=0).astype(int).tolist(),
        "occluded_observations": int((~visibility).sum()),
        "invalid_or_outside_track_positions": int((visibility & ~inside).sum()),
        "missing_or_invalid_track_depth": int(
            (visibility & inside & ~np.isfinite(z)).sum()
        ),
        "frames_with_retained_tracks": int(np.any(export_mask, axis=1).sum()),
        "persistent_frame_fraction": float(np.any(export_mask, axis=1).mean()),
        "raw_depth_range": [depth_mapping["raw_min"], depth_mapping["raw_max"]],
        "retained_track_depth_range": [
            float(np.min(sampled[export_mask])),
            float(np.max(sampled[export_mask])),
        ],
        "raw_coordinate_range": {"min": spatial["raw_min"], "max": spatial["raw_max"]},
        "final_coordinate_range": {
            "min": spatial["final_min"],
            "max": spatial["final_max"],
        },
        "min_visible_fraction": settings.min_visible_fraction,
        "minimum_valid_observations": minimum,
    }
    metadata = {
        "asset_spec_version": "1.0",
        "scene_id": "grundig",
        "record_count": len(samples),
        "coordinate_order": ["x", "y", "z", "t"],
        "coordinate_system": dict(COORDINATE_SYSTEM),
        "normalization": {
            "spatial": spatial,
            "time": {
                "applied": True,
                "source_min_seconds": float(times[0]),
                "source_max_seconds": float(times[-1]),
                "target_min": -1.0,
                "target_max": 1.0,
            },
        },
        "source": {
            "type": "video",
            "filename": "source.webm",
            "width": SOURCE_WIDTH,
            "height": SOURCE_HEIGHT,
            "original_title": "Grundig Tele Pilot Fernsehfernbedienung.webm",
            "original_filename": "Grundig_Tele_Pilot_Fernsehfernbedienung.webm",
            "original_container": "WebM",
            "original_video_codec": "VP8",
            "original_sha256": ORIGINAL_SHA256,
            "derivative_sha256": SOURCE_SHA256,
            "derivative_container_duration_seconds": 3.003,
            "derivative_codec": "VP9",
            "derivative_average_frame_rate": "24000/1001",
            "human_selected_interval_seconds_approx": [23, 26],
            "trim_ffmpeg_version": "9.0.2-full_build-www.gyan.dev",
            "trim_command": (
                'ffmpeg -y -i "$HOME\\Downloads\\'
                'Grundig_Tele_Pilot_Fernsehfernbedienung.webm" '
                '-ss 23 -t 3 -an -c:v libvpx-vp9 -crf 15 -b:v 0 '
                '"$HOME\\Downloads\\grundig-wo005-0023-0026.webm"'
            ),
            "audio_removed": True,
            "audio_used": False,
            "sampled_frame_count": count,
            "sampled_frame_indices": indices.astype(int).tolist(),
            "source_sha256": SOURCE_SHA256,
            "source_url": "https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm",
            "description": (
                "Turntable video of a Grundig Telepilot 8 television remote, "
                "made in Germany by Grundig in 1977."
            ),
            "creator": "Maximilian Schönherr",
            "source_date": "2018-07-29",
            "source_credit": "Own work",
            "license": "CC BY-SA 4.0",
            "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        },
        "provenance": {
            **provenance,
            "coordinate_embedding": "camera-relative-depth-augmented-image-space",
            "roi_source_pixels": list(ROI),
            "query_grid": {
                "columns": settings.grid_columns,
                "rows": settings.grid_rows,
            },
            "xy_formula": "x=2u/1920-1; y=1-2v/1080",
            "depth_sampling": "bilinear-pixel-centre-mapping",
            "relative_depth_mapping": depth_mapping,
            "retention": {
                "min_valid_fraction": settings.min_visible_fraction,
                "no_interpolation": True,
            },
        },
        "fields": {
            "point_id": True,
            "track_id": True,
            "rgb": False,
            "alpha": False,
            "confidence": False,
            "frame_index": True,
            "source_time_seconds": True,
        },
        "created_utc": created_utc
        or datetime.now(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z"),
    }
    asset = Asset(samples, metadata)
    validate_asset(asset)
    return asset, diagnostics
