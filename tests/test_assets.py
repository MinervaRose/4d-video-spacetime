"""Independent wire-layout checks and malformed asset rejection."""

import json
import math
import struct

import pytest

from fourd_video.assets import Asset, read_asset, validate_asset, write_asset
from fourd_video.synthetic import REFERENCE_TIMESTAMP, generate_stationary


@pytest.fixture
def scene(tmp_path):
    write_asset(generate_stationary(created_utc=REFERENCE_TIMESTAMP), tmp_path)
    return tmp_path


def test_wire_layout(scene):
    data = (scene / "scene.4dv").read_bytes()
    assert len(data) == 24 + 101 * 40
    assert data[:24] == b"4DVS" + struct.pack("<HHIIII", 1, 0, 101, 40, 127, 0)
    for index in (0, 50, 100):
        offset = 24 + index * 40
        assert struct.unpack_from("<4f", data, offset) == pytest.approx(
            (0.25, -0.20, 0.10, -1 + index * 0.02), abs=1e-6, rel=1e-6
        )
        assert struct.unpack_from("<Ii", data, offset + 16) == (index, 0)
        assert data[offset + 24 : offset + 28] == b"\xff" * 4
        assert struct.unpack_from("<fIf", data, offset + 28) == pytest.approx(
            (1, index, index * 0.02), abs=1e-6, rel=1e-6
        )


@pytest.mark.parametrize(
    "field,bit",
    [
        ("point_id", 0),
        ("track_id", 1),
        ("rgb", 2),
        ("alpha", 3),
        ("confidence", 4),
        ("frame_index", 5),
        ("source_time_seconds", 6),
    ],
)
def test_v1_optional_field_flag_mapping(tmp_path, field, bit):
    asset = generate_stationary(created_utc=REFERENCE_TIMESTAMP)
    asset.metadata["fields"] = {key: key == field for key in asset.metadata["fields"]}
    write_asset(asset, tmp_path)
    data = (tmp_path / "scene.4dv").read_bytes()
    assert struct.unpack_from("<I", data, 16)[0] == 1 << bit


@pytest.mark.parametrize(
    "offset,fmt,value,message",
    [
        (0, "4s", b"BAD!", "magic"),
        (4, "H", 2, "version"),
        (6, "H", 1, "version"),
        (8, "I", 100, "length"),
        (12, "I", 44, "stride"),
        (16, "I", 126, "flags"),
        (16, "I", 255, "unused"),
        (20, "I", 1, "Reserved"),
    ],
)
def test_bad_headers(scene, offset, fmt, value, message):
    path = scene / "scene.4dv"
    data = bytearray(path.read_bytes())
    struct.pack_into("<" + fmt, data, offset, value)
    path.write_bytes(data)
    with pytest.raises(ValueError, match=message):
        read_asset(scene)


@pytest.mark.parametrize("size", [0, 23, 24, 4063, 4065])
def test_bad_lengths(scene, size):
    path = scene / "scene.4dv"
    path.write_bytes((path.read_bytes() + b"\0")[:size])
    with pytest.raises(ValueError, match="header|length"):
        read_asset(scene)


@pytest.mark.parametrize("coordinate", ["x", "y", "z", "t"])
@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_nonfinite_coordinates_on_write_and_read(scene, coordinate, value):
    asset = generate_stationary(created_utc=REFERENCE_TIMESTAMP)
    asset.samples = (asset.samples[0]._replace(**{coordinate: value}),) + asset.samples[
        1:
    ]
    with pytest.raises(ValueError, match="finite"):
        write_asset(asset, scene)
    path = scene / "scene.4dv"
    data = bytearray(path.read_bytes())
    struct.pack_into("<f", data, 24 + 4 * ["x", "y", "z", "t"].index(coordinate), value)
    path.write_bytes(data)
    with pytest.raises(ValueError, match="finite"):
        read_asset(scene)


@pytest.mark.parametrize(
    "key,value,message",
    [
        ("record_count", 100, "record_count"),
        ("record_count", 101.0, "record_count"),
        ("coordinate_order", ["t", "x", "y", "z"], "coordinate_order"),
        ("asset_spec_version", "2.0", "version"),
        ("fields", {}, "booleans"),
        ("ground_truth", None, "ground_truth"),
        ("normalization", [], "object"),
    ],
)
def test_bad_metadata(scene, key, value, message):
    path = scene / "scene_metadata.json"
    metadata = json.loads(path.read_text())
    metadata[key] = value
    path.write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        read_asset(scene)


def test_missing_metadata_key(scene):
    path = scene / "scene_metadata.json"
    metadata = json.loads(path.read_text())
    del metadata["provenance"]
    path.write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(ValueError, match="required metadata"):
        read_asset(scene)


def test_time_bounds_and_wire_overflow():
    asset = generate_stationary()
    for replacement, message in [
        ({"t": 1.01}, "range"),
        ({"x": 1e40}, "representable"),
    ]:
        broken = Asset(
            (asset.samples[0]._replace(**replacement),) + asset.samples[1:],
            asset.metadata,
        )
        with pytest.raises(ValueError, match=message):
            validate_asset(broken)
    asset.metadata["normalization"]["time"]["target_max"] = 2
    asset.samples = (asset.samples[0]._replace(t=2),) + asset.samples[1:]
    validate_asset(asset)


@pytest.mark.parametrize("frame_meaningful", [True, False])
def test_sorting_and_optional_sentinels(tmp_path, frame_meaningful):
    asset = generate_stationary(created_utc=REFERENCE_TIMESTAMP)
    asset.metadata["fields"].update(
        frame_index=frame_meaningful, confidence=False, source_time_seconds=False
    )
    asset.samples = tuple(
        s._replace(confidence=math.nan, source_time_seconds=math.nan)
        for s in reversed(asset.samples)
    )
    write_asset(asset, tmp_path)
    restored = read_asset(tmp_path)
    assert [s.point_id for s in restored.samples] == list(range(101))
    assert all(
        math.isnan(s.confidence) and math.isnan(s.source_time_seconds)
        for s in restored.samples
    )
