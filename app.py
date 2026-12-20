"""MD Dönüştürücü masaüstü uygulaması giriş noktası."""

from __future__ import annotations

import ctypes
from pathlib import Path
import sys
import traceback

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from md_converter import APP_NAME, APP_USER_MODEL_ID
from md_converter.settings import append_error_log
from md_converter.ui import MainWindow


def _set_windows_app_id() -> None:
    if sys.platform.startswith("win"):
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        except Exception:
            pass


def _install_exception_hook(app: QApplication) -> None:
    def _handle_exception(exc_type, exc_value, exc_tb) -> None:
        details = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        log_path = append_error_log(details)
        QMessageBox.critical(
            app.activeWindow(),
            f"{APP_NAME} — Beklenmeyen Hata",
            f"Uygulamada beklenmeyen bir hata oluştu:\n\n{exc_value}\n\n"
            f"Ayrıntılar şuraya kaydedildi:\n{log_path}",
        )

    sys.excepthook = _handle_exception


def main() -> int:
    _set_windows_app_id()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    _install_exception_hook(app)

    icon_path = Path(__file__).resolve().parent / "assets" / "app_icon.ico"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    window = MainWindow(icon_path=icon_path)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
