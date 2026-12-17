from datetime import datetime, timezone


class AnalysisReport:
    SUPPORTED_TYPES = {
        "audio",
        "image",
        "dataset",
    }

    def __init__(self, source_type, report):
        if source_type not in self.SUPPORTED_TYPES:
            raise ValueError(
                f"Unsupported analysis type: {source_type}"
            )

        if not isinstance(report, dict):
            raise TypeError(
                "Analysis report must be a dictionary."
            )

        self.source_type = source_type
        self.features = report.copy()

    def to_dict(self):
        result = self.features.copy()

        result.update({
            "source_type": self.source_type,
            "file": self.features.get("file"),
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "features": self.features.copy(),
        })

        return result
