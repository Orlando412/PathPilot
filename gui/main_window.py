from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QLabel, QHBoxLayout, QFrame, QPushButton, QComboBox)
from simulation.environment import Environment
from gui.grid_widget import GridWidget
from PySide6.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Path Pilot Simulator")
        self.setMinimumSize(1100, 700)
        

        #simulation environment
        self.environment = Environment(10, 10)
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(9, 9)
        self.environment.set_obstacle(2, 3)

        #creates central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        #Main horizontal layout
        main_layout = QHBoxLayout(central_widget)

        #left sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(230)
        sidebar.setFrameShape(QFrame.Shape.StyledPanel)

        sidebar_layout = QVBoxLayout(sidebar)

        sidebar_title = QLabel("Simulation Controls")
        sidebar_layout.addWidget(sidebar_title)

        #algorithm selection
        sidebar_layout.addWidget(QLabel("Algorithm Selection"))

        self.algorithm_dropdown = QComboBox()
        self.algorithm_dropdown.addItems([ "BFS","DFS", "Dijkstra", "A*"])

        sidebar_layout.addWidget(self.algorithm_dropdown)

        # Algorithm Information
       

        self.selected_algorithm_label = QLabel("Selected Algorithm: BFS")
        self.progress_label = QLabel("Simulation Progress: 0%")

        

        # Connect dropdown to information panel
        self.algorithm_dropdown.currentTextChanged.connect(
            self.update_selected_algorithm
        )

        #grid interaction controls
        sidebar_layout.addWidget(QLabel("Grid Configuration"))

        self.start_button = QPushButton("Select Start")
        self.goal_button = QPushButton("Select Goal")
        self.obstacle_button = QPushButton("Set Obstacles")
        self.reset_button = QPushButton("Clear Path")

        sidebar_layout.addWidget(self.start_button)
        sidebar_layout.addWidget(self.goal_button)
        sidebar_layout.addWidget(self.obstacle_button)
        sidebar_layout.addWidget(self.reset_button)
        
        #simulation controls
        sidebar_layout.addSpacing(20)

        sidebar_layout.addWidget(QLabel("Simulation Controls"))

        self.run_button = QPushButton("Start Simulation")
        self.pause_button = QPushButton("Pause")
        self.reset_button = QPushButton("Reset")
        self.generate_maze_button = QPushButton("Generate Maze")

        sidebar_layout.addWidget(self.run_button)
        sidebar_layout.addWidget(self.pause_button)
        sidebar_layout.addWidget(self.reset_button)
        sidebar_layout.addWidget(self.generate_maze_button)

        sidebar_layout.addStretch()

        #center workspace
        workspace = QFrame()
        workspace_layout = QVBoxLayout(workspace)

        title = QLabel("Simulation Dashboard")
        title.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )

        workspace_layout.addWidget(title)

      
        self.grid_widget = GridWidget(self.environment)
        #connect sidebar buttons to grid modes
        self.start_button.clicked.connect(
            lambda: self.grid_widget.set_mode("start")
        )
        self.goal_button.clicked.connect(
            lambda: self.grid_widget.set_mode("goal")
        )
        self.obstacle_button.clicked.connect(
            lambda: self.grid_widget.set_mode("obstacle")
        )
        #default mode
        self.grid_widget.set_mode("obstacle")

        workspace_layout.addWidget(self.grid_widget)

        #reset button
        self.reset_button.clicked.connect(self.reset_grid)

        #right information panel
        info_panel = QFrame()
        info_panel.setFixedWidth(200)
        info_panel.setFrameShape(QFrame.Shape.StyledPanel)

        info_layout = QVBoxLayout(info_panel)

        info_layout.addWidget(QLabel("Robot Status"))
        info_layout.addWidget(QLabel("Status: Waiting"))
        info_layout.addWidget(QLabel("Position: (0, 0)"))

        info_layout.addSpacing(20)

        info_layout.addWidget(QLabel("Path Information"))
        info_layout.addWidget(QLabel("Path Length: --"))
        info_layout.addWidget(QLabel("Execution Time: --"))

        info_layout.addSpacing(20)

        #Simulation Results
        info_layout.addWidget(QLabel("Simulation Results"))
        self.path_found_label = QLabel("Path Found: Pending")
        self.simulation_state_label = QLabel("Simulation State: Idle")

        info_layout.addWidget(self.path_found_label)
        info_layout.addWidget(self.simulation_state_label)

        info_layout.addStretch()
        self.algorithm_dropdown.currentTextChanged.connect(self.update_selected_algorithm)
        #Add sections to main layout
        main_layout.addWidget(sidebar)
        main_layout.addWidget(workspace, 1)
        main_layout.addWidget(info_panel)

        # Algorithm Information
        info_layout.addWidget(QLabel("Algorithm Information"))

        self.selected_algorithm_label = QLabel("Selected Algorithm: BFS")
        self.progress_label = QLabel("Simulation Progress: 0%")

        info_layout.addWidget(self.selected_algorithm_label)
        info_layout.addWidget(self.progress_label)

        # Connect dropdown to information panel
        self.algorithm_dropdown.currentTextChanged.connect(self.update_selected_algorithm)


    def update_selected_algorithm(self, algorithm):
        self.selected_algorithm_label.setText(f"Selected Algorithm: {algorithm}")

    def reset_grid(self):
        self.environment.reset()
        self.grid_widget.set_mode("obstacle")
        self.grid_widget.update_grid()

    