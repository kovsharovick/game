import os
import sys

plugins_path = r"C:\Users\Vova\AppData\Roaming\Python\Python313\site-packages\PyQt5\Qt5\plugins"
os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = plugins_path
if sys.platform == "win32" and hasattr(os, "add_dll_directory"):
    os.add_dll_directory(plugins_path)

import traceback
from MainWindow import MainWindow
from PyQt5.QtWidgets import QApplication, QMessageBox

def main():
    app = QApplication(sys.argv)
    mw = MainWindow()

    def exception_hook(type_, value, tb):
        msg = '\n'.join(traceback.format_exception(type_, value, tb))
        QMessageBox.critical(mw, 'Unhandled top level exception', msg)

    sys.excepthook = exception_hook

    mw.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
