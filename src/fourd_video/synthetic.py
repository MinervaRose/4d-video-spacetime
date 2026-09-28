"""The three WO-002 analytical fixtures, with no spatial normalization."""

import argparse
from datetime import datetime, timezone
from pathlib import Path

from fourd_video.assets import (
    COORDINATE_SYSTEM,
    OPTIONAL_FIELDS,
    Asset,
    Sample,
    validate_asset,
    write_asset,
)

REFERENCE_TIMESTAMP = "2026-09-27T00:00:00Z"


def _generate(
    scene_id: str,
    trajectory_type: str,
    equation: str,
    parameters: dict,
    *,
    created_utc: str | None,
    git_commit: str | None,
) -> Asset:
    # linspace(-1, 1, 101), using double precision and inclusive endpoints.
    times = tuple(-1.0 + i * (2.0 / 100) for i in range(101))
    p = parameters
    samples = tuple(
        Sample(
            x=p["x0"] + p.get("v", p.get("v0", 0.0)) * t + 0.5 * p.get("a", 0.0) * t**2,
            y=p["y0"],
            z=p["z0"],
            t=t,
            point_id=i,
            track_id=0,
            confidence=1.0,
            frame_index=i,
            source_time_seconds=t + 1.0,
        )
        for i, t in enumerate(times)
    )
    if any(abs(value) > 1.0 + 1e-6 for sample in samples for value in sample[:3]):
        raise ValueError("Canonical spatial coordinates outside [-1, 1]")
    metadata = {
        "asset_spec_version": "1.0",
        "scene_id": scene_id,
        "record_count": len(samples),
        "coordinate_order": ["x", "y", "z", "t"],
        "coordinate_system": dict(COORDINATE_SYSTEM),
        "normalization": {
            "spatial": {
                "applied": False,
                "method": "already-normalized-ground-truth",
                "original_units": "dimensionless",
            },
            "time": {
                "applied": True,
                "source_min_seconds": 0.0,
                "source_max_seconds": 2.0,
                "target_min": -1.0,
                "target_max": 1.0,
                "source_time_mapping": "t + 1",
            },
        },
        "source": {
            "type": "synthetic",
            "fixture_name": scene_id,
            "generator_version": "1.0",
            "sample_count": len(samples),
        },
        "provenance": {
            "pipeline_version": "0.1.0",
            "git_commit": git_commit,
            "generator_version": "1.0",
            "random_seed": None,
        },
        "fields": dict.fromkeys(OPTIONAL_FIELDS, True),
        "created_utc": created_utc
        if created_utc is not None
        else datetime.now(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z"),
        "ground_truth": {
            "trajectory_type": trajectory_type,
            "equations": {"x": equation, "y": "y0", "z": "z0"},
            "parameters": parameters,
        },
    }
    asset = Asset(samples, metadata)
    validate_asset(asset)
    return asset


def generate_stationary(
    *,
    created_utc: str | None = None,
    git_commit: str | None = None,
) -> Asset:
    """101 stationary samples; optional provenance must be supplied explicitly."""
    return _generate(
        "stationary-point",
        "stationary",
        "x0",
        {"x0": 0.25, "y0": -0.20, "z0": 0.10},
        created_utc=created_utc,
        git_commit=git_commit,
    )


def generate_constant_velocity(
    *,
    created_utc: str | None = None,
    git_commit: str | None = None,
) -> Asset:
    """101 samples of x = x0 + v*t."""
    return _generate(
        "constant-velocity-x",
        "constant_velocity",
        "x0 + v*t",
        {"x0": 0.0, "y0": 0.15, "z0": -0.10, "v": 0.60},
        created_utc=created_utc,
        git_commit=git_commit,
    )


def generate_constant_acceleration(
    *,
    created_utc: str | None = None,
    git_commit: str | None = None,
) -> Asset:
    """101 samples of x = x0 + v0*t + 0.5*a*t^2."""
    return _generate(
        "constant-acceleration-x",
        "constant_acceleration",
        "x0 + v0*t + 0.5*a*t^2",
        {"x0": -0.10, "y0": -0.15, "z0": 0.20, "v0": 0.15, "a": 0.55},
        created_utc=created_utc,
        git_commit=git_commit,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--reference",
        action="store_true",
        help="Use the fixed timestamp for canonical reference assets",
    )
    args = parser.parse_args()
    for generate in (
        generate_stationary,
        generate_constant_velocity,
        generate_constant_acceleration,
    ):
        asset = generate(created_utc=REFERENCE_TIMESTAMP if args.reference else None)
        write_asset(asset, args.output / asset.metadata["scene_id"])


if __name__ == "__main__":
    main()
