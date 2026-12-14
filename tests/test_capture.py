import pytest

from targemly.capture import Region


def test_region_bbox():
    assert Region(10, 20, 100, 50).bbox == (10, 20, 110, 70)


def test_region_validation():
    with pytest.raises(ValueError):
        Region(0, 0, 0, 50).validate()
