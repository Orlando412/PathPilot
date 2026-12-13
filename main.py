import sys
from PySide6.QtWidgets import QApplication
from PySide6 import QtCore
from gui.main_window import MainWindow
from analytics.analytics_manager import AnalyticsManager

def main():
    #creates application
    app = QApplication(sys.argv)

    #main window
    window = MainWindow()
    window.show()

    #event loop
    app.exec()



if __name__ == "__main__":

    main()