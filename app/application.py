import sys

from PySide6.QtWidgets import QApplication

from app.interface.main_window import MainWindow


class Application:
    def __init__(self):
        self.qt_app = QApplication(sys.argv)
        self.main_window = MainWindow()

    def run(self):
        self.main_window.show()
        return self.qt_app.exec()


def main():
    application = Application()
    sys.exit(application.run())
