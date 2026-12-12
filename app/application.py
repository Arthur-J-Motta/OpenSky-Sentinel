
import sys

from PySide6.QtWidgets import QApplication

from app.core.system_state import SystemState, ModuleStatus
from app.application_services import ApplicationServices
from app.interface.main_window import MainWindow


class Application:
    def __init__(self):
        self.qt_app = QApplication(sys.argv)

        self.system_state = SystemState()
        self.application_services = ApplicationServices(
            self.system_state
        )

        self.system_state.set_module_status(
            "computer_vision",
            ModuleStatus.READY,
        )

        self.main_window = MainWindow(
            self.application_services,
            self.system_state,
        )

    def run(self):
        self.main_window.show()
        return self.qt_app.exec()


def main():
    application = Application()
    sys.exit(application.run())


if __name__ == "__main__":
    main()
