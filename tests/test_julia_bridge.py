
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
