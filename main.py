import sys
from PySide6.QtWidgets import QApplication
from PySide6 import QtCore
from gui.main_window import MainWindow
from analytics.analytics_manager import AnalyticsManager

def main():
    #creates application
    app = QApplication(sys.argv)

    #Apply global PathPilot theme
    app.setStyleSheet("""
        /* Main application */
        QMainWindow {
            background-color: #071525;
        }

        QWidget {
            color: #EAF3FC;
            font-family: "Segoe UI";
            font-size: 10pt;
        }

        /* Section headings and labels */
        QLabel {
            color: #DCEAF7;
            background: transparent;
        }

        /* Buttons */
        QPushButton {
            background-color: #142B42;
            color: #EAF3FC;
            border: 1px solid #285071;
            border-radius: 7px;
            padding: 8px 12px;
            min-height: 20px;
        }

        QPushButton:hover {
            background-color: #1B4261;
            border: 1px solid #08A9F5;
        }

        QPushButton:pressed {
            background-color: #087DBD;
        }

        QPushButton:disabled {
            background-color: #172333;
            color: #718096;
            border: 1px solid #29394A;
        }

        /* Dropdowns */
        QComboBox {
            background-color: #10243A;
            color: #EAF3FC;
            border: 1px solid #285071;
            border-radius: 6px;
            padding: 7px;
            min-height: 22px;
        }

        QComboBox:hover {
            border: 1px solid #08A9F5;
        }

        QComboBox QAbstractItemView {
            background-color: #10243A;
            color: #EAF3FC;
            selection-background-color: #087DBD;
            selection-color: white;
            border: 1px solid #285071;
        }

        /* Sliders */
        QSlider::groove:horizontal {
            background-color: #263B50;
            height: 6px;
            border-radius: 3px;
        }

        QSlider::handle:horizontal {
            background-color: #08A9F5;
            width: 15px;
            margin: -5px 0;
            border-radius: 7px;
        }

        QSlider::handle:horizontal:hover {
            background-color: #45C4FF;
        }

        /* Scrollbars */
        QScrollBar:vertical {
            background-color: #0B1C2E;
            width: 10px;
            margin: 0;
        }

        QScrollBar::handle:vertical {
            background-color: #285071;
            min-height: 25px;
            border-radius: 4px;
        }

        QScrollBar::handle:vertical:hover {
            background-color: #08A9F5;
        }

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0;
        }
    """)


    # Create one shared analytics manager
    analytics_manager = AnalyticsManager()

    #main window
    window = MainWindow(analytics_manager)
    window.show()

    #event loop
    app.exec()



if __name__ == "__main__":

    main()