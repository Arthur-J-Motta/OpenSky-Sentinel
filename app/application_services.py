
import json

from app.core.analysis_report import AnalysisReport
from app.core.system_state import EventLevel, ModuleStatus
from app.modules.data_analysis import DatasetAnalyzer
from app.modules.computer_vision.analyzer import ImageAnalyzer
from app.modules.signal_processing.analyzer import AudioAnalyzer
from app.services.julia_bridge import JuliaBridge
from app.services.ollama_service import OllamaService


class ApplicationServices:
    def __init__(self, system_state):
        self.system_state = system_state
        self.julia_bridge = JuliaBridge()
        self.ollama_service = OllamaService()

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

    def generate_ai_insights(self, report):
        if not isinstance(report, dict):
            raise TypeError(
                "Analysis report must be a dictionary."
            )

        if report.get("source_type") not in AnalysisReport.SUPPORTED_TYPES:
            raise ValueError(
                "Unsupported analysis report type."
            )

        self.system_state.add_event(
            EventLevel.INFO,
            "MACHINE_LEARNING",
            "AI interpretation started.",
        )

        system_prompt = (
            "You are the analytical assistant of OpenSky Sentinel, "
            "a civilian research project. Analyze only the supplied "
            "report. Never invent measurements, detections, causes, "
            "or conclusions. Clearly separate measured facts from "
            "hypotheses. State uncertainty and relevant limitations. "
            "Do not infer aircraft identity, origin, intent, or threat "
            "level without sufficient evidence. "
            "Be concise, precise, and technically objective. "
            "Avoid repetition and unnecessary introductions. "
            "Use plain text with the following exact sections: "
            "1. MEASURED FACTS: the most relevant measurements. "
            "2. OBSERVATIONS: supported patterns, if any. "
            "3. LIMITATIONS: important uncertainties. "
            "4. VALIDATION: up to three useful next steps. "
            "Use no more than 200 words. If evidence is insufficient, "
            "state that explicitly."
        )

        prompt = (
            "Analyze this report. Follow the required section format "
            "and word limit. Do not repeat the entire dataset.\n\n"
            f"{json.dumps(report, ensure_ascii=False, separators=(',', ':'))}"
        )

        try:
            insights = self.ollama_service.generate_response(
                prompt,
                system_prompt=system_prompt,
            )

            self.system_state.add_event(
                EventLevel.INFO,
                "MACHINE_LEARNING",
                "AI interpretation completed successfully.",
            )

            return insights

        except Exception as error:
            self.system_state.add_event(
                EventLevel.WARNING,
                "MACHINE_LEARNING",
                f"AI interpretation failed: {error}",
            )

            raise
