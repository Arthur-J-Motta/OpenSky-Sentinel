import numpy as np

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QFont, QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QTextEdit,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
    QPushButton,
    QFileDialog,
    QMessageBox,
)

from app.services.live_capture import LiveCaptureController


GREEN = "#91C99A"
DIM_GREEN = "#527B5B"
DARK_GREEN = "#294532"


class AnalysisWorker(QThread):
    completed = Signal(str, object, str)

    def __init__(
        self,
        application_services,
        analysis_type,
        file_path=None,
        report=None,
    ):
        super().__init__()

        self.application_services = application_services
        self.analysis_type = analysis_type
        self.file_path = file_path
        self.report = report

    def run(self):
        try:
            if self.analysis_type == "dataset":
                result = self.application_services.analyze_dataset(
                    self.file_path
                )
            elif self.analysis_type == "image":
                result = self.application_services.analyze_image(
                    self.file_path
                )
            elif self.analysis_type == "audio":
                result = self.application_services.analyze_audio(
                    self.file_path
                )
            elif self.analysis_type == "ai_insights":
                result = self.application_services.generate_ai_insights(
                    self.report
                )
            else:
                raise ValueError("Unknown analysis type.")

            if self.analysis_type == "ai_insights":
                if not isinstance(result, str) or not result.strip():
                    raise RuntimeError(
                        "The AI service returned an empty interpretation. "
                        "No report was generated."
                    )
                result = result.strip()

            self.completed.emit(self.analysis_type, result, "")

        except Exception as error:
            self.completed.emit(
                self.analysis_type,
                None,
                str(error),
            )


class RadarDisplay(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(300, 300)

    def paintEvent(self, event):
        import math

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx = self.width() / 2
        cy = self.height() / 2
        radius = min(self.width(), self.height()) / 2 - 38

        painter.setPen(QPen(QColor(DARK_GREEN), 1))

        for fraction in (0.2, 0.4, 0.6, 0.8, 1.0):
            r = radius * fraction
            painter.drawEllipse(
                int(cx - r), int(cy - r), int(r * 2), int(r * 2)
            )

        painter.drawLine(
            int(cx - radius - 15), int(cy),
            int(cx + radius + 15), int(cy),
        )
        painter.drawLine(
            int(cx), int(cy - radius - 15),
            int(cx), int(cy + radius + 15),
        )

        painter.setPen(QPen(QColor(DIM_GREEN), 1))

        for angle in range(0, 360, 5):
            radians = math.radians(angle)
            inner = radius - (9 if angle % 15 == 0 else 4)

            x1 = cx + inner * math.cos(radians)
            y1 = cy + inner * math.sin(radians)
            x2 = cx + radius * math.cos(radians)
            y2 = cy + radius * math.sin(radians)

            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        painter.setPen(QPen(QColor(GREEN), 1))
        painter.drawEllipse(int(cx - 13), int(cy - 13), 26, 26)
        painter.drawLine(int(cx - 20), int(cy), int(cx + 20), int(cy))
        painter.drawLine(int(cx), int(cy - 20), int(cx), int(cy + 20))

        painter.setFont(QFont("Monospace", 8))
        painter.setPen(QColor(DIM_GREEN))

        painter.drawText(int(cx - 5), int(cy - radius - 17), "N")
        painter.drawText(int(cx - 5), int(cy + radius + 28), "S")
        painter.drawText(int(cx + radius + 14), int(cy + 4), "E")
        painter.drawText(int(cx - radius - 24), int(cy + 4), "W")

        painter.setPen(QColor(GREEN))
        painter.drawText(
            int(cx - radius),
            int(cy + radius + 45),
            "ILLUSTRATIVE DISPLAY // NOT A RADAR SENSOR",
        )


class DataPanel(QFrame):
    def __init__(self, title, lines):
        super().__init__()
        self.setObjectName("dataPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        heading = QLabel(title)
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setObjectName("separator")
        layout.addWidget(separator)

        for line in lines:
            label = QLabel(line)
            label.setObjectName("dataText")
            label.setWordWrap(True)
            layout.addWidget(label)

        layout.addStretch()


class AIResultDialog(QDialog):
    def __init__(self, insights, parent=None):
        super().__init__(parent)

        self.setWindowTitle("OPENSKY SENTINEL // AI INTERPRETATION")
        self.setMinimumSize(600, 420)
        self.resize(780, 620)

        self.setStyleSheet("""
            QDialog {
                background-color: #071009;
                color: #91C99A;
            }

            QLabel {
                color: #A6D5AC;
                font-family: "DejaVu Sans Mono", monospace;
                font-weight: bold;
                font-size: 11px;
            }

            QTextEdit {
                background-color: #09130B;
                color: #A6D5AC;
                border: 1px solid #294532;
                padding: 12px;
                font-family: "DejaVu Sans Mono", monospace;
                font-size: 10px;
                selection-background-color: #294532;
            }

            QPushButton {
                background-color: #102417;
                color: #A6D5AC;
                border: 1px solid #527B5B;
                padding: 9px 16px;
                font-weight: bold;
                font-size: 9px;
            }

            QPushButton:hover {
                background-color: #1B3824;
                border: 1px solid #91C99A;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        heading = QLabel("GEMMA // ANALYTICAL INTERPRETATION")
        layout.addWidget(heading)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setObjectName("separator")
        layout.addWidget(separator)

        self.editor = QTextEdit()
        self.editor.setReadOnly(True)
        self.editor.setLineWrapMode(
            QTextEdit.LineWrapMode.WidgetWidth
        )

        if isinstance(insights, str) and insights.strip():
            self.editor.setPlainText(insights.strip())
        else:
            self.editor.setPlainText(
                "NO AI INTERPRETATION AVAILABLE.\n\n"
                "The AI service did not return any text. "
                "Run the interpretation again and check the application "
                "event log if the problem persists."
            )

        layout.addWidget(self.editor, 1)

        buttons_layout = QHBoxLayout()

        copy_button = QPushButton("COPY REPORT")
        copy_button.clicked.connect(self.copy_report)

        close_button = QPushButton("CLOSE")
        close_button.clicked.connect(self.accept)

        buttons_layout.addStretch()
        buttons_layout.addWidget(copy_button)
        buttons_layout.addWidget(close_button)

        layout.addLayout(buttons_layout)

    def copy_report(self):
        QApplication.clipboard().setText(
            self.editor.toPlainText()
        )


class MainWindow(QMainWindow):
    def __init__(self, application_services, system_state):
        super().__init__()

        self.application_services = application_services
        self.system_state = system_state

        self.module_status_labels = {}
        self.event_labels = []
        self.analysis_worker = None

        self.analysis_buttons = []
        self.last_analysis_report = None

        self.capture_controller = None

        self.setWindowTitle("OPENSKY SENTINEL // MONITORING SYSTEM")
        self.setMinimumSize(1100, 720)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #071009;
                color: #91C99A;
                font-family: "DejaVu Sans Mono", monospace;
            }

            QFrame#dataPanel {
                background-color: #09130B;
                border: 1px solid #294532;
            }

            QFrame#separator {
                color: #294532;
                background-color: #294532;
                max-height: 1px;
                border: none;
            }

            QLabel#header {
                color: #A6D5AC;
                font-size: 15px;
                font-weight: bold;
                letter-spacing: 2px;
            }

            QLabel#panelHeading {
                color: #A6D5AC;
                font-size: 10px;
                font-weight: bold;
            }

            QLabel#dataText {
                color: #82A88A;
                font-size: 9px;
            }

            QLabel#status {
                color: #91C99A;
                font-size: 10px;
                font-weight: bold;
            }

            QLabel#dim {
                color: #527B5B;
                font-size: 9px;
            }

            QLabel#log {
                color: #82A88A;
                font-size: 9px;
            }

            QLabel#cameraPreview {
                background-color: #030805;
                color: #527B5B;
                border: 1px solid #294532;
                font-size: 10px;
            }

            QPushButton {
                background-color: #102417;
                color: #A6D5AC;
                border: 1px solid #527B5B;
                padding: 9px 12px;
                font-weight: bold;
                font-size: 9px;
            }

            QPushButton:hover {
                background-color: #1B3824;
                border: 1px solid #91C99A;
            }

            QPushButton:pressed {
                background-color: #294532;
            }

            QPushButton:disabled {
                color: #527B5B;
                background-color: #09130B;
                border: 1px solid #294532;
            }
        """)

        self.build_interface()
        self.refresh_module_status()
        self.refresh_event_log()

    def build_interface(self):
        root = QWidget()
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(14, 12, 14, 12)
        main_layout.setSpacing(10)

        main_layout.addWidget(self.create_header())

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setObjectName("separator")
        main_layout.addWidget(separator)

        main_layout.addLayout(self.create_main_area(), 1)
        main_layout.addWidget(self.create_footer())

        self.setCentralWidget(root)

    def create_header(self):
        header = QWidget()
        layout = QHBoxLayout(header)
        layout.setContentsMargins(4, 4, 4, 4)

        identity = QVBoxLayout()

        title = QLabel("OPENSKY SENTINEL")
        title.setObjectName("header")

        subtitle = QLabel("AERIAL OBSERVATION AND RESEARCH SYSTEM")
        subtitle.setObjectName("dim")

        identity.addWidget(title)
        identity.addWidget(subtitle)

        status = QLabel("● SYSTEM OPERATIONAL")
        status.setObjectName("status")

        layout.addLayout(identity)
        layout.addStretch()
        layout.addWidget(status)

        return header

    def create_left_panel(self):
        panel = QFrame()
        panel.setObjectName("dataPanel")
        panel.setFixedWidth(190)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)

        heading = QLabel("SYSTEM INFORMATION")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        for line in (
            "SYSTEM: OPENSKY",
            "MODE: LOCAL",
            "ENVIRONMENT: RESEARCH",
            "INPUTS: 02",
            "",
            "MODULE STATUS",
            "----------------",
        ):
            label = QLabel(line)
            label.setObjectName("dataText")
            layout.addWidget(label)

        module_names = {
            "computer_vision": "COMPUTER VISION",
            "machine_learning": "MACHINE LEARNING",
            "data_analysis": "DATA ANALYSIS",
            "signal_processing": "SIGNAL PROCESSING",
        }

        for key, display_name in module_names.items():
            name_label = QLabel(display_name)
            name_label.setObjectName("dataText")

            status_label = QLabel("STANDBY")
            status_label.setObjectName("status")

            layout.addWidget(name_label)
            layout.addWidget(status_label)

            self.module_status_labels[key] = status_label

        layout.addStretch()
        return panel

    def create_main_area(self):
        layout = QHBoxLayout()
        layout.setSpacing(10)

        left_panel = self.create_left_panel()

        monitoring_panel = QFrame()
        monitoring_panel.setObjectName("dataPanel")

        monitoring_layout = QVBoxLayout(monitoring_panel)
        monitoring_layout.setContentsMargins(12, 10, 12, 10)
        monitoring_layout.setSpacing(8)

        top_bar = QHBoxLayout()

        radar_heading = QLabel("PRIMARY MONITORING DISPLAY")
        radar_heading.setObjectName("panelHeading")

        self.load_dataset_button = QPushButton("LOAD BASE")
        self.load_dataset_button.clicked.connect(self.load_dataset)

        self.load_image_button = QPushButton("LOAD IMAGE")
        self.load_image_button.clicked.connect(self.load_image)

        self.load_audio_button = QPushButton("LOAD AUDIO")
        self.load_audio_button.clicked.connect(self.load_audio)

        self.ai_button = QPushButton("AI INTERPRETATION")
        self.ai_button.setEnabled(False)
        self.ai_button.clicked.connect(self.start_ai_interpretation)

        self.analysis_buttons = [
            self.load_dataset_button,
            self.load_image_button,
            self.load_audio_button,
        ]

        top_bar.addWidget(radar_heading)
        top_bar.addStretch()
        top_bar.addWidget(self.load_dataset_button)
        top_bar.addWidget(self.load_image_button)
        top_bar.addWidget(self.load_audio_button)
        top_bar.addWidget(self.ai_button)

        monitoring_layout.addLayout(top_bar)

        self.radar_display = RadarDisplay()
        monitoring_layout.addWidget(self.radar_display, 3)

        camera_heading = QLabel("LOCAL CAMERA FEED // LIVE PREVIEW")
        camera_heading.setObjectName("panelHeading")
        monitoring_layout.addWidget(camera_heading)

        self.camera_preview = QLabel(
            "CAMERA INACTIVE\n\n"
            "Start capture to display the local camera feed."
        )
        self.camera_preview.setObjectName("cameraPreview")
        self.camera_preview.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.camera_preview.setMinimumHeight(180)
        self.camera_preview.setMinimumWidth(300)
        self.camera_preview.setScaledContents(False)
        monitoring_layout.addWidget(self.camera_preview, 2)

        capture_bar = QHBoxLayout()

        self.start_capture_button = QPushButton("START CAPTURE")
        self.start_capture_button.clicked.connect(
            self.start_live_capture
        )

        self.stop_capture_button = QPushButton("STOP CAPTURE")
        self.stop_capture_button.setEnabled(False)
        self.stop_capture_button.clicked.connect(
            self.stop_live_capture
        )

        self.camera_status_label = QLabel("CAMERA: STANDBY")
        self.camera_status_label.setObjectName("status")

        self.microphone_status_label = QLabel(
            "MICROPHONE: STANDBY"
        )
        self.microphone_status_label.setObjectName("status")

        capture_bar.addWidget(self.start_capture_button)
        capture_bar.addWidget(self.stop_capture_button)
        capture_bar.addStretch()
        capture_bar.addWidget(self.camera_status_label)
        capture_bar.addWidget(self.microphone_status_label)

        monitoring_layout.addLayout(capture_bar)

        self.audio_metrics_label = QLabel(
            "AUDIO RMS: --    PEAK: --"
        )
        self.audio_metrics_label.setObjectName("dim")
        monitoring_layout.addWidget(self.audio_metrics_label)

        right_panel = DataPanel(
            "SYSTEM TELEMETRY",
            [
                "SESSION STATUS",
                "----------------",
                "APPLICATION: ACTIVE",
                "CONNECTION: LOCAL",
                "SENSOR INPUT: LOCAL DEVICES",
                "",
                "DATA PROCESSING",
                "----------------",
                "INPUT: USER SELECTED FILES",
                "OUTPUT: ANALYSIS REPORT",
                "",
                "OBSERVATION",
                "----------------",
                "NO AUTOMATIC RECORDING",
            ],
        )
        right_panel.setFixedWidth(190)

        layout.addWidget(left_panel)
        layout.addWidget(monitoring_panel, 1)
        layout.addWidget(right_panel)

        return layout

    def create_footer(self):
        footer = QFrame()
        footer.setObjectName("dataPanel")

        layout = QVBoxLayout(footer)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(5)

        heading = QLabel("SYSTEM EVENT LOG")
        heading.setObjectName("panelHeading")
        layout.addWidget(heading)

        for _ in range(4):
            label = QLabel("")
            label.setObjectName("log")
            layout.addWidget(label)
            self.event_labels.append(label)

        return footer

    def start_live_capture(self):
        if self.capture_controller is not None:
            return

        controller = LiveCaptureController(parent=self)
        self.capture_controller = controller

        controller.camera_frame_received.connect(
            self.update_camera_preview
        )
        controller.audio_metrics_received.connect(
            self.update_audio_metrics
        )
        controller.status_changed.connect(
            self.handle_capture_status
        )
        controller.capture_error.connect(
            self.handle_capture_error
        )

        self.start_capture_button.setEnabled(False)
        self.camera_status_label.setText("CAMERA: STARTING")
        self.microphone_status_label.setText(
            "MICROPHONE: STARTING"
        )
        self.camera_preview.setText(
            "WAITING FOR CAMERA FRAME..."
        )

        controller.start()

        if controller.active:
            self.stop_capture_button.setEnabled(True)
        else:
            self.start_capture_button.setEnabled(True)
            self.stop_capture_button.setEnabled(False)

    def stop_live_capture(self):
        controller = self.capture_controller

        if controller is None:
            return

        self.stop_capture_button.setEnabled(False)
        controller.stop()

        self.capture_controller = None

        self.start_capture_button.setEnabled(True)
        self.camera_status_label.setText("CAMERA: STANDBY")
        self.microphone_status_label.setText(
            "MICROPHONE: STANDBY"
        )
        self.audio_metrics_label.setText(
            "AUDIO RMS: --    PEAK: --"
        )
        self.camera_preview.setPixmap(QPixmap())
        self.camera_preview.setText(
            "CAMERA INACTIVE\n\n"
            "Start capture to display the local camera feed."
        )

        controller.deleteLater()

    def update_camera_preview(self, frame):
        if frame is None or not isinstance(frame, np.ndarray):
            return

        height, width, channels = frame.shape

        if channels != 3:
            return

        image = QImage(
            frame.data,
            width,
            height,
            frame.strides[0],
            QImage.Format.Format_RGB888,
        ).copy()

        pixmap = QPixmap.fromImage(image)

        scaled = pixmap.scaled(
            self.camera_preview.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.camera_preview.setPixmap(scaled)
        self.camera_status_label.setText("CAMERA: ACTIVE")

    def update_audio_metrics(self, rms, peak, byte_count):
        self.microphone_status_label.setText(
            "MICROPHONE: ACTIVE"
        )

        self.audio_metrics_label.setText(
            f"AUDIO RMS: {rms:.4f}    "
            f"PEAK: {peak:.4f}    "
            f"BUFFER: {byte_count} BYTES"
        )

    def handle_capture_status(self, status):
        if status == "CAPTURE ACTIVE":
            self.microphone_status_label.setText(
                "MICROPHONE: ACTIVE"
            )
        elif status == "CAPTURE STOPPED":
            self.microphone_status_label.setText(
                "MICROPHONE: STANDBY"
            )

    def handle_capture_error(self, message):
        self.stop_live_capture()

        QMessageBox.warning(
            self,
            "LIVE CAPTURE ERROR",
            (
                "The local capture could not continue.\n\n"
                f"{message}"
            ),
        )

    def set_analysis_buttons_enabled(self, enabled):
        for button in self.analysis_buttons:
            button.setEnabled(enabled)

        self.ai_button.setEnabled(
            enabled and self.last_analysis_report is not None
        )

    def start_analysis(
        self,
        analysis_type,
        file_path=None,
        report=None,
    ):
        if self.analysis_worker is not None:
            return

        self.set_analysis_buttons_enabled(False)

        worker = AnalysisWorker(
            self.application_services,
            analysis_type,
            file_path,
            report,
        )

        self.analysis_worker = worker

        worker.completed.connect(self.handle_analysis_completed)
        worker.finished.connect(
            lambda: self.cleanup_analysis_worker(worker)
        )

        worker.start()

    def start_ai_interpretation(self):
        if self.last_analysis_report is None:
            QMessageBox.warning(
                self,
                "NO ANALYSIS REPORT",
                "Load and analyze a file before requesting AI interpretation.",
            )
            return

        self.start_analysis(
            "ai_insights",
            report=self.last_analysis_report,
        )

    def cleanup_analysis_worker(self, worker):
        if self.analysis_worker is worker:
            self.analysis_worker = None

        worker.deleteLater()

    def handle_analysis_completed(
        self,
        analysis_type,
        report,
        error_message,
    ):
        self.refresh_module_status()
        self.refresh_event_log()

        if error_message:
            self.set_analysis_buttons_enabled(True)

            error_titles = {
                "dataset": "DATA ANALYSIS ERROR",
                "image": "IMAGE ANALYSIS ERROR",
                "audio": "AUDIO ANALYSIS ERROR",
                "ai_insights": "AI INTERPRETATION ERROR",
            }

            error_names = {
                "dataset": "dataset",
                "image": "image",
                "audio": "audio",
                "ai_insights": "AI interpretation",
            }

            QMessageBox.critical(
                self,
                error_titles.get(analysis_type, "ANALYSIS ERROR"),
                (
                    f"The {error_names.get(analysis_type, 'operation')} "
                    f"could not be completed.\n\n{error_message}"
                ),
            )
            return

        if analysis_type in ("dataset", "image", "audio"):
            self.last_analysis_report = report
            self.set_analysis_buttons_enabled(True)

            if analysis_type == "dataset":
                self.show_analysis_report(report)
            elif analysis_type == "image":
                self.show_media_report("IMAGE ANALYSIS REPORT", report)
            elif analysis_type == "audio":
                self.show_media_report("AUDIO ANALYSIS REPORT", report)

        elif analysis_type == "ai_insights":
            self.set_analysis_buttons_enabled(True)
            self.show_ai_insights(report)

    def load_dataset(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select research dataset",
            "",
            "CSV files (*.csv)",
        )

        if file_path:
            self.start_analysis("dataset", file_path)

    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select research image",
            "",
            "Image files (*.png *.jpg *.jpeg *.bmp *.tiff *.webp)",
        )

        if file_path:
            self.start_analysis("image", file_path)

    def load_audio(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select research audio",
            "",
            "Audio files (*.wav *.mp3 *.flac *.ogg *.m4a)",
        )

        if file_path:
            self.start_analysis("audio", file_path)

    def show_ai_insights(self, insights):
        if not isinstance(insights, str) or not insights.strip():
            QMessageBox.warning(
                self,
                "EMPTY AI INTERPRETATION",
                (
                    "The AI service completed without returning a usable "
                    "interpretation. No empty report will be displayed.\n\n"
                    "Try again. If the problem persists, check the Ollama "
                    "service and the application event log."
                ),
            )
            return

        dialog = AIResultDialog(insights.strip(), self)
        dialog.exec()

    def show_media_report(self, title, report):
        lines = []

        for key, value in report.items():
            display_name = key.replace("_", " ").upper()

            if isinstance(value, float):
                display_value = f"{value:.4f}"
            else:
                display_value = str(value)

            lines.append(f"{display_name}: {display_value}")

        message = QMessageBox(self)
        message.setWindowTitle(title)
        message.setIcon(QMessageBox.Icon.Information)
        message.setText("\n".join(lines))
        message.setStandardButtons(QMessageBox.StandardButton.Ok)
        message.exec()

    def show_analysis_report(self, report):
        lines = [
            f"FILE: {report['file']}",
            f"TOTAL ROWS: {report['total_rows']}",
            f"TOTAL COLUMNS: {report['total_columns']}",
            "",
            "PYTHON DATA ANALYSIS",
            "------------------------------",
        ]

        for column, details in report["columns"].items():
            lines.append(f"\n[{column}]")
            lines.append(
                f"MISSING VALUES: {details['missing_values']}"
            )

            if details["numeric"]:
                lines.append(
                    f"NUMERIC VALUES: {details['numeric_count']}"
                )
                lines.append(f"MINIMUM: {details['minimum']:.2f}")
                lines.append(f"MAXIMUM: {details['maximum']:.2f}")
                lines.append(f"MEAN: {details['mean']:.2f}")
            else:
                lines.append("TYPE: NON-NUMERIC")

        lines.extend([
            "",
            "JULIA NUMERICAL ANALYSIS",
            "------------------------------",
        ])

        numerical_analysis = report.get(
            "numerical_analysis",
            {},
        )

        for column, results in numerical_analysis.items():
            lines.append(f"\n[{column}]")
            lines.append(f"COUNT: {results['count']}")
            lines.append(f"MEDIAN: {results['median']:.2f}")
            lines.append(
                "STANDARD DEVIATION: "
                f"{results['standard_deviation']:.4f}"
            )

        message = QMessageBox(self)
        message.setWindowTitle("DATASET ANALYSIS REPORT")
        message.setIcon(QMessageBox.Icon.Information)
        message.setText("\n".join(lines))
        message.setStandardButtons(QMessageBox.StandardButton.NoButton)

        ok_button = message.addButton(
            "OK",
            QMessageBox.ButtonRole.AcceptRole,
        )

        message.setDefaultButton(ok_button)
        message.exec()

    def refresh_module_status(self):
        for module_name, label in self.module_status_labels.items():
            status = self.system_state.get_module_status(module_name)
            label.setText(status.value)

    def refresh_event_log(self):
        events = self.system_state.get_events()[-4:]

        for index, label in enumerate(self.event_labels):
            if index < len(events):
                event = events[index]
                timestamp = event.timestamp.split("T")[-1]

                label.setText(
                    f"[{timestamp}] [{event.source}] {event.message}"
                )
            else:
                label.setText("")

    def closeEvent(self, event):
        if (
            self.analysis_worker is not None
            and self.analysis_worker.isRunning()
        ):
            QMessageBox.warning(
                self,
                "ANALYSIS IN PROGRESS",
                "Wait for the current analysis to finish before closing.",
            )
            event.ignore()
            return

        if self.capture_controller is not None:
            self.stop_live_capture()

        event.accept()
