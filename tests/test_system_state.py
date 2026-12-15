
import pytest

from app.core.system_state import (
    SystemState,
    ModuleStatus,
    EventLevel,
)


def test_system_initialization():
    system = SystemState()

    assert (
        system.get_module_status("computer_vision")
        == ModuleStatus.INITIALIZED
    )

    assert (
        system.get_module_status("machine_learning")
        == ModuleStatus.STANDBY
    )

    assert len(system.get_events()) == 1


def test_change_module_status():
    system = SystemState()

    system.set_module_status(
        "computer_vision",
        ModuleStatus.READY,
    )

    assert (
        system.get_module_status("computer_vision")
        == ModuleStatus.READY
    )


def test_reject_unknown_module():
    system = SystemState()

    with pytest.raises(ValueError):
        system.set_module_status(
            "unknown_module",
            ModuleStatus.READY,
        )


def test_reject_invalid_status():
    system = SystemState()

    with pytest.raises(TypeError):
        system.set_module_status(
            "computer_vision",
            "READY",
        )


def test_add_event():
    system = SystemState()

    event = system.add_event(
        EventLevel.WARNING,
        "TEST",
        "Test warning event.",
    )

    assert event.level == EventLevel.WARNING
    assert event.source == "TEST"
    assert event.message == "Test warning event."
    assert event.timestamp


def test_reject_invalid_event_level():
    system = SystemState()

    with pytest.raises(TypeError):
        system.add_event(
            "WARNING",
            "TEST",
            "Invalid event.",
        )


def test_get_events_returns_copy():
    system = SystemState()

    events = system.get_events()
    events.clear()

    assert len(system.get_events()) == 1


def test_get_snapshot():
    system = SystemState()

    snapshot = system.get_snapshot()

    assert "modules" in snapshot
    assert "events" in snapshot
    assert snapshot["event_count"] == 1

    assert (
        snapshot["modules"]["computer_vision"]
        == "INITIALIZED"
    )
