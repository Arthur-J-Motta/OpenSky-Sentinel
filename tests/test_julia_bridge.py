
import math

import pytest

from app.services.julia_bridge import JuliaBridge


def test_analyze_values_with_julia():
    bridge = JuliaBridge()
    result = bridge.analyze_values([10, 20, 30])

    assert result["count"] == 3
    assert result["minimum"] == 10.0
    assert result["maximum"] == 30.0
    assert result["mean"] == 20.0
    assert result["median"] == 20.0

    assert math.isclose(
        result["standard_deviation"],
        10.0,
        rel_tol=1e-9,
    )


def test_analyze_single_value():
    bridge = JuliaBridge()
    result = bridge.analyze_values([15])

    assert result["count"] == 1
    assert result["minimum"] == 15.0
    assert result["maximum"] == 15.0
    assert result["mean"] == 15.0
    assert result["median"] == 15.0
    assert result["standard_deviation"] == 0.0


def test_reject_empty_values():
    bridge = JuliaBridge()

    with pytest.raises(
        ValueError,
        match="The dataset cannot be empty",
    ):
        bridge.analyze_values([])


def test_analyze_multiple_columns_with_julia():
    bridge = JuliaBridge()

    result = bridge.analyze_columns({
        "altitude": [100, 200, 300],
        "speed": [40, 50, 60],
    })

    assert result["altitude"]["count"] == 3
    assert result["altitude"]["mean"] == 200.0

    assert result["speed"]["count"] == 3
    assert result["speed"]["mean"] == 50.0


def test_analyze_columns_with_single_value():
    bridge = JuliaBridge()

    result = bridge.analyze_columns({
        "altitude": [150],
    })

    assert result["altitude"]["count"] == 1
    assert result["altitude"]["standard_deviation"] == 0.0


def test_analyze_empty_columns():
    bridge = JuliaBridge()

    assert bridge.analyze_columns({}) == {}


def test_reject_empty_column():
    bridge = JuliaBridge()

    with pytest.raises(ValueError, match="cannot be empty"):
        bridge.analyze_columns({
            "altitude": [],
        })
