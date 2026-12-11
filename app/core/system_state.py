from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum


class ModuleStatus(Enum):
    INITIALIZED = "INITIALIZED"
    READY = "READY"
    RUNNING = "RUNNING"
    STANDBY = "STANDBY"
    ERROR = "ERROR"


class EventLevel(Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    OBSERVATION = "OBSERVATION"


@dataclass
class SystemEvent:
    timestamp: str
    level: EventLevel
    source: str
    message: str


class SystemState:
    def __init__(self):
        self.modules = {
            "computer_vision": ModuleStatus.INITIALIZED,
            "machine_learning": ModuleStatus.STANDBY,
            "data_analysis": ModuleStatus.STANDBY,
            "signal_processing": ModuleStatus.STANDBY,
        }

        self.events = []

        self.add_event(
            EventLevel.INFO,
            "SYSTEM",
            "OpenSky Sentinel core initialized.",
        )

    def set_module_status(self, module_name, status):
        if module_name not in self.modules:
            raise ValueError(f"Unknown module: {module_name}")

        if not isinstance(status, ModuleStatus):
            raise TypeError("Status must be a ModuleStatus value.")

        self.modules[module_name] = status

        self.add_event(
            EventLevel.INFO,
            module_name.upper(),
            f"Module status changed to {status.value}.",
        )

    def add_event(self, level, source, message):
        if not isinstance(level, EventLevel):
            raise TypeError("Level must be an EventLevel value.")

        event = SystemEvent(
            timestamp=datetime.now(timezone.utc).isoformat(
                timespec="seconds"
            ),
            level=level,
            source=source,
            message=message,
        )

        self.events.append(event)
        return event

    def get_events(self):
        return list(self.events)

    def get_module_status(self, module_name):
        if module_name not in self.modules:
            raise ValueError(f"Unknown module: {module_name}")

        return self.modules[module_name]

    def get_snapshot(self):
        return {
            "modules": {
                name: status.value
                for name, status in self.modules.items()
            },
            "event_count": len(self.events),
            "events": [
                {
                    "timestamp": event.timestamp,
                    "level": event.level.value,
                    "source": event.source,
                    "message": event.message,
                }
                for event in self.events
            ],
        }
