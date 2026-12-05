from PySide6.QtWidgets import ( QWidget, QVBoxLayout, QPushButton, QLabel,  QComboBox, QFrame)

class Sidebar(QWidget):

    def __init__(self, grid_widget, parent=None):
        super().__init__(parent)

        self.grid_widget = grid_widget

        #Main layout
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        #Sidebar title
        self.title = QLabel("Grid Controls")
        self.layout.addWidget(self.title)

        #Start button
        self.start_button = QPushButton("Start")
        self.start_button.clicked.connect(
            lambda: self.grid_widget.set_mode("start")
        )
        self.layout.addWidget(self.start_button)

        #Goal button
        self.goal_button = QPushButton("Goal")
        self.goal_button.clicked.connect(
            lambda: self.grid_widget.set_mode("goal")
        )
        self.layout.addWidget(self.goal_button)

        #Obstacle button
        self.obstacle_button = QPushButton("Obstacle")
        self.obstacle_button.clicked.connect(
            lambda: self.grid_widget.set_mode("obstacle")
        )
        self.layout.addWidget(self.obstacle_button)

        #Default mode
        self.grid_widget.set_mode("obstacle")

        