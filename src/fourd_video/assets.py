"""Minimal canonical v1 asset I/O; no coordinate transformations are applied."""

import csv
import hashlib
import json
import math
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

HEADER = struct.Struct("<4sHHIIII")
RECORD = struct.Struct("<ffffIiBBBBfIf")
OPTIONAL_FIELDS = (
    "point_id",
    "track_id",
    "rgb",
    "alpha",
    "confidence",
    "frame_index",
    "source_time_seconds",
)
CSV_FIELDS = (
    "point_id",
    "track_id",
    "x",
    "y",
    "z",
    "t",
    "r",
    "g",
    "b",
    "a",
    "confidence",
    "frame_index",
    "source_time_seconds",
)
COORDINATE_SYSTEM = {
    "spatial_handedness": "right-handed",
    "x": "right",
    "y": "up",
    "z": "toward_viewer_before_3d_camera",
    "t": "increasing_source_time",
}


class Sample(NamedTuple):
    """Fields in wire order; Python floats retain analytical precision in memory."""

    x: float
    y: float
    z: float
    t: float
    point_id: int = 0
    track_id: int = -1
    r: int = 255
    g: int = 255
    b: int = 255
    a: int = 255
    confidence: float = math.nan
    frame_index: int = 0
    source_time_seconds: float = math.nan


@dataclass
class Asset:
    samples: tuple[Sample, ...]
    metadata: dict


def validate_asset(asset: Asset) -> None:
    """Raise ValueError with a diagnostic; read_asset also validates the header."""
    metadata = asset.metadata
    required = {
        "asset_spec_version",
        "scene_id",
        "record_count",
        "coordinate_order",
        "coordinate_system",
        "normalization",
        "source",
        "provenance",
        "fields",
        "created_utc",
    }
    if not isinstance(metadata, dict) or required - metadata.keys():
        raise ValueError("Missing required metadata keys")
    if metadata["asset_spec_version"] != "1.0":
        raise ValueError("Unsupported metadata version")
    if type(metadata["record_count"]) is not int or metadata["record_count"] != len(
        asset.samples
    ):
        raise ValueError("Metadata record_count does not match records")
    if metadata["coordinate_order"] != ["x", "y", "z", "t"]:
        raise ValueError("Invalid coordinate_order")
    if metadata["coordinate_system"] != COORDINATE_SYSTEM:
        raise ValueError("Invalid coordinate_system")
    for key in ("normalization", "source", "provenance", "fields"):
        if not isinstance(metadata[key], dict):
            raise ValueError(f"Metadata {key} must be an object")
    for key in ("scene_id", "created_utc"):
        if not isinstance(metadata[key], str) or not metadata[key]:
            raise ValueError(f"Metadata {key} must be a nonempty string")
    if any(type(metadata["fields"].get(key)) is not bool for key in OPTIONAL_FIELDS):
        raise ValueError("Optional field declarations must be booleans")
    if metadata["source"].get("type") == "synthetic":
        truth = metadata.get("ground_truth")
        if (
            not isinstance(truth, dict)
            or not {"trajectory_type", "equations", "parameters"} <= truth.keys()
        ):
            raise ValueError("Synthetic metadata requires ground_truth")
    time = metadata["normalization"].get("time", {})
    if not isinstance(time, dict):
        raise ValueError("Invalid time normalization metadata")
    lower, upper = time.get("target_min", -1.0), time.get("target_max", 1.0)
    if (
        not isinstance(lower, (int, float))
        or not isinstance(upper, (int, float))
        or not math.isfinite(lower)
        or not math.isfinite(upper)
        or lower > upper
    ):
        raise ValueError("Invalid documented time range")
    for index, sample in enumerate(asset.samples):
        if not all(math.isfinite(value) for value in sample[:4]):
            raise ValueError(f"Record {index}: required coordinates must be finite")
        if not lower - 1e-6 <= sample.t <= upper + 1e-6:
            raise ValueError(f"Record {index}: t outside documented range")
        try:
            RECORD.pack(*sample)
        except (struct.error, OverflowError) as error:
            raise ValueError(f"Record {index}: not representable in v1") from error
        for key in ("confidence", "source_time_seconds"):
            value = getattr(sample, key)
            if math.isinf(value) or (metadata["fields"][key] and math.isnan(value)):
                raise ValueError(f"Record {index}: invalid meaningful {key}")


def _flags(metadata: dict) -> int:
    return sum(
        1 << bit for bit, key in enumerate(OPTIONAL_FIELDS) if metadata["fields"][key]
    )


def read_asset(directory: str | Path) -> Asset:
    """Read the scene pair, rejecting malformed headers, payloads, and metadata."""
    directory = Path(directory)
    data = (directory / "scene.4dv").read_bytes()
    if len(data) < HEADER.size:
        raise ValueError("Truncated 24-byte header")
    magic, major, minor, count, stride, flags, reserved = HEADER.unpack_from(data)
    if magic != b"4DVS":
        raise ValueError("Invalid header magic")
    if (major, minor) != (1, 0):
        raise ValueError("Unsupported asset version")
    if stride != RECORD.size:
        raise ValueError("Invalid record stride: expected 40 bytes")
    if reserved or flags & ~127:
        raise ValueError("Reserved header field and unused flag bits must be zero")
    if len(data) != HEADER.size + count * stride:
        raise ValueError("File length does not match record_count (truncated or extra)")
    metadata = json.loads((directory / "scene_metadata.json").read_text("utf-8"))
    samples = tuple(Sample(*row) for row in RECORD.iter_unpack(data[HEADER.size :]))
    asset = Asset(samples, metadata)
    validate_asset(asset)
    if flags != _flags(metadata):
        raise ValueError("Header flags disagree with metadata fields")
    return asset


def write_asset(asset: Asset, directory: str | Path) -> None:
    """Write the scene pair, CSV of wire values, and SHA-256 manifest.

    Sort by frame (or time when frame is unavailable), track, then point ID.
    Metadata, including its timestamp, is supplied by the caller.
    """
    validate_asset(asset)
    first = "frame_index" if asset.metadata["fields"]["frame_index"] else "t"
    samples = sorted(
        asset.samples, key=lambda s: (getattr(s, first), s.track_id, s.point_id)
    )
    payload = b"".join(RECORD.pack(*sample) for sample in samples)
    metadata = json.dumps(asset.metadata, indent=2, sort_keys=True, allow_nan=False)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "scene.4dv").write_bytes(
        HEADER.pack(b"4DVS", 1, 0, len(samples), RECORD.size, _flags(asset.metadata), 0)
        + payload
    )
    (directory / "scene_metadata.json").write_text(
        metadata + "\n", encoding="utf-8", newline="\n"
    )
    with (directory / "scene.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(CSV_FIELDS)
        for row in RECORD.iter_unpack(payload):
            sample = Sample(*row)
            writer.writerow(getattr(sample, key) for key in CSV_FIELDS)
    names = ("scene.4dv", "scene_metadata.json", "scene.csv")
    checksums = "".join(
        f"{hashlib.sha256((directory / name).read_bytes()).hexdigest()}  {name}\n"
        for name in names
    )
    (directory / "checksums.sha256").write_text(
        checksums, encoding="utf-8", newline="\n"
    )
