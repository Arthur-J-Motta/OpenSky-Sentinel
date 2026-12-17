from app.core.analysis_report import AnalysisReport
from app.core.system_state import EventLevel, ModuleStatus
from app.modules.data_analysis import DatasetAnalyzer
from app.modules.computer_vision.analyzer import ImageAnalyzer
from app.modules.signal_processing.analyzer import AudioAnalyzer
from app.services.julia_bridge import JuliaBridge


class ApplicationServices:
    def __init__(self, system_state):
        self.system_state = system_state
        self.julia_bridge = JuliaBridge()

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

            report, numeric_values = (
                analyzer.analyze_with_numeric_values()
            )

            report["numerical_analysis"] = (
                self.julia_bridge.analyze_columns(numeric_values)
            )

            result = AnalysisReport(
                "dataset",
                report,
            ).to_dict()

            self.system_state.set_module_status(
                "data_analysis",
                ModuleStatus.READY,
            )

            self.system_state.add_event(
                EventLevel.INFO,
                "DATA_ANALYSIS",
                "Dataset analysis completed successfully.",
            )

            return result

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

    def analyze_image(self, file_path):
        self.system_state.set_module_status(
            "computer_vision",
            ModuleStatus.RUNNING,
        )

        self.system_state.add_event(
            EventLevel.INFO,
            "COMPUTER_VISION",
            "Image analysis started.",
        )

        try:
            analyzer = ImageAnalyzer(file_path)
            report = analyzer.analyze()

            result = AnalysisReport(
                "image",
                report,
            ).to_dict()

            self.system_state.set_module_status(
                "computer_vision",
                ModuleStatus.READY,
            )

            self.system_state.add_event(
                EventLevel.INFO,
                "COMPUTER_VISION",
                "Image analysis completed successfully.",
            )

            return result

        except Exception as error:
            self.system_state.set_module_status(
                "computer_vision",
                ModuleStatus.ERROR,
            )

            self.system_state.add_event(
                EventLevel.ERROR,
                "COMPUTER_VISION",
                f"Image analysis failed: {error}",
            )

            raise

    def analyze_audio(self, file_path):
        self.system_state.set_module_status(
            "signal_processing",
            ModuleStatus.RUNNING,
        )

        self.system_state.add_event(
            EventLevel.INFO,
            "SIGNAL_PROCESSING",
            "Audio analysis started.",
        )

        try:
            analyzer = AudioAnalyzer(file_path)
            report = analyzer.analyze()

            result = AnalysisReport(
                "audio",
                report,
            ).to_dict()

            self.system_state.set_module_status(
                "signal_processing",
                ModuleStatus.READY,
            )

            self.system_state.add_event(
                EventLevel.INFO,
                "SIGNAL_PROCESSING",
                "Audio analysis completed successfully.",
            )

            return result

        except Exception as error:
            self.system_state.set_module_status(
                "signal_processing",
                ModuleStatus.ERROR,
            )

            self.system_state.add_event(
                EventLevel.ERROR,
                "SIGNAL_PROCESSING",
                f"Audio analysis failed: {error}",
            )

            raise
