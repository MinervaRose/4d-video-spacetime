"""Check that the installed package can be imported by the test runner."""

import importlib


def test_package_import():
    package = importlib.import_module("fourd_video")
    assert package.__name__ == "fourd_video"
