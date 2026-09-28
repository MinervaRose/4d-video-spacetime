"""Analytical truth, canonical semantics, and reproducible reference packages."""

import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pytest

from fourd_video.assets import CSV_FIELDS, read_asset, write_asset
from fourd_video.synthetic import (
    REFERENCE_TIMESTAMP,
    generate_constant_acceleration,
    generate_constant_velocity,
    generate_stationary,
)

GENERATORS = (
    generate_stationary,
    generate_constant_velocity,
    generate_constant_acceleration,
)
REFERENCE_ROOT = Path(__file__).resolve().parents[1] / "examples" / "synthetic"


@pytest.mark.parametrize(
    "generate,y,z,endpoints",
    [
        (generate_stationary, -0.20, 0.10, (0.25, 0.25, 0.25)),
        (generate_constant_velocity, 0.15, -0.10, (-0.60, 0.0, 0.60)),
        (generate_constant_acceleration, -0.15, 0.20, (0.025, -0.10, 0.325)),
    ],
)
def test_canonical_values(generate, y, z, endpoints):
    asset = generate(created_utc=REFERENCE_TIMESTAMP)
    samples = asset.samples
    assert len(samples) == 101
    assert [samples[i].x for i in (0, 50, 100)] == pytest.approx(
        endpoints, abs=1e-6, rel=1e-6
    )
    assert [samples[i].t for i in (0, 50, 100)] == [-1, 0, 1]
    for i, sample in enumerate(samples):
        t = -1 + i * 0.02
        expected_x = (
            0.25
            if generate is generate_stationary
            else 0.60 * t
            if generate is generate_constant_velocity
            else -0.10 + 0.15 * t + 0.5 * 0.55 * t**2
        )
        assert sample[:4] == pytest.approx((expected_x, y, z, t), abs=1e-6, rel=1e-6)
        assert sample.point_id == sample.frame_index == i
        assert sample.track_id == 0
        assert sample.confidence == 1
        assert sample[6:10] == (255, 255, 255, 255)
        assert sample.source_time_seconds == sample.t + 1
        assert all(-1 <= value <= 1 for value in sample[:4])
    assert asset.metadata["normalization"]["spatial"]["applied"] is False
    assert sum(s.y for s in samples) / 101 == pytest.approx(y, abs=1e-6, rel=1e-6)
    second = [samples[i + 2].x - 2 * samples[i + 1].x + samples[i].x for i in range(99)]
    expected_second = (
        0.55 * 0.02**2 if generate is generate_constant_acceleration else 0
    )
    assert second == pytest.approx([expected_second] * 99, abs=1e-6, rel=1e-6)
    if generate is generate_constant_acceleration:
        assert all(value > 1e-6 for value in second)


@pytest.mark.parametrize("generate", GENERATORS)
def test_reference_reproducibility_and_round_trip(generate, tmp_path):
    asset = generate(created_utc=REFERENCE_TIMESTAMP)
    reference = REFERENCE_ROOT / asset.metadata["scene_id"]
    first, second = tmp_path / "first", tmp_path / "second"
    write_asset(asset, first)
    write_asset(generate(created_utc=REFERENCE_TIMESTAMP), second)
    assert {p.name for p in reference.iterdir()} == {
        "scene.4dv",
        "scene_metadata.json",
        "scene.csv",
        "checksums.sha256",
    }
    for path in reference.iterdir():
        assert path.read_bytes() == (first / path.name).read_bytes()
        assert path.read_bytes() == (second / path.name).read_bytes()
    for line in (reference / "checksums.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        assert hashlib.sha256((reference / name).read_bytes()).hexdigest() == digest
    restored = read_asset(reference)
    assert restored.metadata == asset.metadata
    assert len(restored.samples) == 101
    for original, parsed in zip(asset.samples, restored.samples, strict=True):
        assert parsed == pytest.approx(original, abs=1e-6, rel=1e-6)
    with (reference / "scene.csv").open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == list(CSV_FIELDS)
        rows = list(reader)
    assert len(rows) == 101
    for row, sample in zip(rows, restored.samples, strict=True):
        assert all(float(row[key]) == getattr(sample, key) for key in CSV_FIELDS)
    assert restored.metadata["source"]["sample_count"] == 101
    assert restored.metadata["provenance"]["random_seed"] is None
    assert restored.metadata["created_utc"] == REFERENCE_TIMESTAMP


def test_runtime_timestamp_and_explicit_provenance():
    before = datetime.now(timezone.utc).replace(microsecond=0)
    asset = generate_stationary(git_commit="caller-supplied-revision")
    after = datetime.now(timezone.utc)
    assert before <= datetime.fromisoformat(asset.metadata["created_utc"]) <= after
    assert asset.metadata["provenance"]["git_commit"] == "caller-supplied-revision"
