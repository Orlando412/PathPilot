from PySide6.QtWidgets import (QMainWindow,QWidget, QVBoxLayout, QLabel)


class MainWindow(QMainWindow):
    def __init__(self):

        super().__init__()
        self.setWindowTitle("Path Pilot Simulator")
        self.setMinimumSize(1100, 700)
        #try this next
        #self.setGeometry(100, 100, 800, 600)

        # Creates central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Creates layout for central widget
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Add a label to the layout
        label = QLabel("Welcome to PathPilot Simulator")
        label.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(label)


     