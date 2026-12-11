from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen, QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)


GREEN = "#91C99A"
DIM_GREEN = "#527B5B"
DARK_GREEN = "#294532"
BACKGROUND = "#071009"


class RadarDisplay(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(420, 420)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx = self.width() / 2
        cy = self.height() / 2
        radius = min(self.width(), self.height()) / 2 - 38

        painter.setPen(QPen(QColor(DARK_GREEN), 1))

        for fraction in (0.2, 0.4, 0.6, 0.8, 1.0):
            r = radius * fraction
            painter.drawEllipse(
                int(cx - r),
                int(cy - r),
                int(r * 2),
                int(r * 2),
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
            import math

            radians = math.radians(angle)
            inner = radius - (9 if angle % 15 == 0 else 4)
            outer = radius

            x1 = cx + inner * math.cos(radians)
            y1 = cy + inner * math.sin(radians)
            x2 = cx + outer * math.cos(radians)
            y2 = cy + outer * math.sin(radians)

            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        painter.setPen(QPen(QColor(GREEN), 1))

        painter.drawEllipse(
            int(cx - 13), int(cy - 13), 26, 26
        )
        painter.drawLine(
            int(cx - 20), int(cy), int(cx + 20), int(cy)
        )
        painter.drawLine(
            int(cx), int(cy - 20), int(cx), int(cy + 20)
        )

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
            "ILLUSTRATIVE DISPLAY // NO LIVE SENSOR DATA",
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


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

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
        """)

        self.build_interface()

    def build_interface(self):
        root = QWidget()
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(14, 12, 14, 12)
        main_layout.setSpacing(10)

        header = self.create_header()
        main_layout.addWidget(header)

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

        subtitle = QLabel(
            "AERIAL OBSERVATION AND RESEARCH SYSTEM"
        )
        subtitle.setObjectName("dim")

        identity.addWidget(title)
        identity.addWidget(subtitle)

        status = QLabel("● SYSTEM INITIALIZED")
        status.setObjectName("status")

        layout.addLayout(identity)
        layout.addStretch()
        layout.addWidget(status)

        return header

    def create_main_area(self):
        layout = QHBoxLayout()
        layout.setSpacing(10)

        left_panel = DataPanel(
            "SYSTEM INFORMATION",
            [
                "SYSTEM: OPENSKY",
                "MODE: LOCAL",
                "ENVIRONMENT: RESEARCH",
                "SENSORS: 00",
                "EVENTS: 000",
                "",
                "MODULE STATUS",
                "----------------",
                "COMPUTER VISION",
                "INITIALIZED",
                "",
                "DATA ANALYSIS",
                "STANDBY",
                "",
                "SIGNAL PROCESSING",
                "STANDBY",
            ],
        )

        left_panel.setFixedWidth(190)

        radar_panel = QFrame()
        radar_panel.setObjectName("dataPanel")

        radar_layout = QVBoxLayout(radar_panel)
        radar_layout.setContentsMargins(12, 10, 12, 10)
        radar_layout.setSpacing(4)

        radar_heading = QLabel("PRIMARY MONITORING DISPLAY")
        radar_heading.setObjectName("panelHeading")

        radar_layout.addWidget(radar_heading)

        radar_layout.addWidget(RadarDisplay(), 1)

        right_panel = DataPanel(
            "SYSTEM TELEMETRY",
            [
                "SESSION STATUS",
                "----------------",
                "APPLICATION: ACTIVE",
                "CONNECTION: LOCAL",
                "SENSOR INPUT: NONE",
                "",
                "DATA PROCESSING",
                "----------------",
                "INPUT: NONE",
                "OUTPUT: NONE",
                "",
                "OBSERVATION",
                "----------------",
                "NO ACTIVE EVENTS",
                "NO SENSOR DATA",
            ],
        )

        right_panel.setFixedWidth(190)

        layout.addWidget(left_panel)
        layout.addWidget(radar_panel, 1)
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

        log1 = QLabel(
            "[SYSTEM] OpenSky Sentinel interface initialized."
        )
        log2 = QLabel(
            "[SYSTEM] Local research environment active."
        )
        log3 = QLabel(
            "[SENSOR] No sensor connection established."
        )

        for label in (log1, log2, log3):
            label.setObjectName("log")

        layout.addWidget(heading)
        layout.addWidget(log1)
        layout.addWidget(log2)
        layout.addWidget(log3)

        return footer
