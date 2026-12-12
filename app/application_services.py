
from app.core.system_state import EventLevel, ModuleStatus
from app.modules.data_analysis import DatasetAnalyzer


class ApplicationServices:
    def __init__(self, system_state):
        self.system_state = system_state

    def analyze_dataset(self, file_path):
        self.system_state.set_module_status(
            "data_analysis",
            ModuleStatus.RUNNING,
        )

        self.system_state.add_event(
            EventLevel.INFO,
            "DATA_ANALYSIS",
            "Dataset analysis started.",
        )

        try:
            analyzer = DatasetAnalyzer(file_path)
            report = analyzer.analyze()

            self.system_state.set_module_status(
                "data_analysis",
                ModuleStatus.READY,
            )

            self.system_state.add_event(
                EventLevel.INFO,
                "DATA_ANALYSIS",
                "Dataset analysis completed successfully.",
            )

            return report

        except Exception as error:
            self.system_state.set_module_status(
                "data_analysis",
                ModuleStatus.ERROR,
            )

            self.system_state.add_event(
                EventLevel.ERROR,
                "DATA_ANALYSIS",
                f"Dataset analysis failed: {error}",
            )

            raise
