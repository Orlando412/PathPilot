from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QLabel, QHBoxLayout, QFrame, QPushButton, QComboBox, QSlider, QScrollArea, QSizePolicy)
from simulation.environment import Environment
from gui.grid_widget import GridWidget
from PySide6.QtCore import Qt
from algorithms.breadth_first_search import BFS
from algorithms.depth_first_search import DFS
from algorithms.dijkstra import Dijkstra
from algorithms.a_star import AStar
from algorithms.maze_generator import MazeGenerator
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from gui.historical_data import HistoricalDataWidget

class MainWindow(QMainWindow):
    def __init__(self, analytics_manager):
        super().__init__()
        self.setWindowTitle("Path Pilot Simulator")
        self.setMinimumSize(1100, 700)

        #self.analytics_manager = AnalyticsManager()
        self.analytics_manager = analytics_manager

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
        sidebar.setObjectName("Sidebar")
        sidebar.setFrameShape(QFrame.Shape.StyledPanel)

        sidebar_layout = QVBoxLayout(sidebar)

        sidebar_title = QLabel("Simulation Controls")
        sidebar_layout.addWidget(sidebar_title)

        #algorithm selection
        sidebar_layout.addWidget(QLabel("Algorithm Selection"))

        self.algorithm_dropdown = QComboBox()
        self.algorithm_dropdown.addItems([ "BFS","DFS", "Dijkstra", "A*"])

        sidebar_layout.addWidget(self.algorithm_dropdown)

        #Algorithm Information
        self.selected_algorithm_label = QLabel("Selected Algorithm: BFS")
        self.progress_label = QLabel("Simulation Progress: 0%")

        #Connect dropdown to information panel
        self.algorithm_dropdown.currentTextChanged.connect(self.update_selected_algorithm)

        #grid interaction controls
        sidebar_layout.addWidget(QLabel("Grid Configuration"))

        #Grid Size Selection
        sidebar_layout.addWidget(QLabel("Grid Size"))
        self.grid_size_dropdown = QComboBox()
        self.grid_size_dropdown.addItems([
            "10 x 10",
            "15 x 15",
            "20 x 20",
            "25 x 25",
            "30 x 30"
        ])

        #Keep dropdown compact
        self.grid_size_dropdown.setFixedWidth(110)
        sidebar_layout.addWidget(self.grid_size_dropdown)
        self.start_button = QPushButton("Select Start")
        self.goal_button = QPushButton("Select Goal")
        self.obstacle_button = QPushButton("Set Obstacles")
        self.clear_path_button = QPushButton("Clear Path")

        sidebar_layout.addWidget(self.start_button)
        sidebar_layout.addWidget(self.goal_button)
        sidebar_layout.addWidget(self.obstacle_button)

        #Obstacle density controls
        sidebar_layout.addWidget(QLabel("Obstacle Density"))

        self.density_label = QLabel("30%")
        sidebar_layout.addWidget(self.density_label)

        self.density_slider = QSlider(Qt.Orientation.Horizontal)
        self.density_slider.setMinimum(10)
        self.density_slider.setMaximum(60)
        self.density_slider.setSingleStep(5)
        self.density_slider.setValue(30)
        sidebar_layout.addWidget(self.density_slider)

        self.density_slider.valueChanged.connect(
            lambda value: self.density_label.setText(f"{value}%")
        )

        self.generate_obstacles_button = QPushButton("Generate Random Obstacles")

        sidebar_layout.addWidget(self.generate_obstacles_button)
        sidebar_layout.addWidget(self.clear_path_button)
        
        #simulation controls
        sidebar_layout.addSpacing(20)

        sidebar_layout.addWidget(QLabel("Simulation Controls"))
        self.run_button = QPushButton("Start Simulation")
        self.pause_button = QPushButton("Pause")
        self.reset_button = QPushButton("Reset Grid")
        self.generate_maze_button = QPushButton("Generate Maze")

        sidebar_layout.addWidget(self.run_button)
        sidebar_layout.addWidget(self.pause_button)
        sidebar_layout.addWidget(self.reset_button)
        sidebar_layout.addWidget(self.generate_maze_button)

        sidebar_layout.addStretch()

        #center workspace
        workspace = QFrame()
        workspace.setObjectName("Workspace")
        workspace.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        workspace.setStyleSheet("""
            QFrame#Workspace {
                background-color: #10243A;
                border: none;
            }
        """)
        workspace_layout = QVBoxLayout(workspace)

        #analytics dashboard
        analytics_dashboard = self.create_analytics_dashboard()
        workspace_layout.addWidget(analytics_dashboard, 2)

        #historical simulation results
        self.historical_data_widget = HistoricalDataWidget(self.analytics_manager)
        workspace_layout.addWidget(self.historical_data_widget, 3)

        self.grid_widget = GridWidget(self.environment)

        self.grid_size_dropdown.currentTextChanged.connect(self.resize_grid)

        self.grid_widget.robot_position_changed.connect(self.update_robot_position)

        #connect simulation progress signals
        self.grid_widget.progress_changed.connect(self.update_simulation_progress)
        
        self.grid_widget.animation_finished.connect(self.on_animation_finished)
        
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
        workspace_layout.addWidget(
            self.grid_widget,
            0,
            Qt.AlignmentFlag.AlignHCenter
        )
        #workspace_layout.addWidget(self.grid_widget, 3)
        self.clear_path_button.clicked.connect(self.grid_widget.clear_path)

        #reset button
        self.reset_button.clicked.connect(self.reset_grid)

        #Right information panel
        info_panel = QFrame()
        info_panel.setObjectName("InfoPanel")
        info_panel.setFixedWidth(220)
        info_panel.setFrameShape(QFrame.Shape.StyledPanel)

        info_layout = QVBoxLayout(info_panel)

        #robot Status
        info_layout.addWidget(QLabel("Robot Status"))

        #create labels and assign references
        self.robot_status_label = QLabel("Status: Waiting")
        self.robot_position_label = QLabel("Position: (0, 0)")

        #keep labels from changing height
        for label in [self.robot_status_label, self.robot_position_label, self.robot_position_label]:
            label.setFixedHeight(22)
            label.setWordWrap(False)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        #adds labels to layout
        info_layout.addWidget(self.robot_status_label)
        info_layout.addWidget(self.robot_position_label)

        info_layout.addSpacing(20)

        info_layout.addWidget(QLabel("Path Information"))
        self.path_length_label = QLabel("Path Length: --")
        self.execution_time_label = QLabel("Execution Time: --")
        self.nodes_explored_label = QLabel("Nodes Explored: --")
        self.total_cost_label = QLabel("Total Cost: --")

        info_layout.addWidget(self.path_length_label)
        info_layout.addWidget(self.execution_time_label)
        info_layout.addWidget(self.nodes_explored_label)
        info_layout.addWidget(self.total_cost_label)

        info_layout.addSpacing(20)

        #Simulation Results
        info_layout.addWidget(QLabel("Simulation Results"))
        self.path_found_label = QLabel("Path Found: Pending")
        self.simulation_state_label = QLabel("Simulation State: Idle")

        info_layout.addWidget(self.path_found_label)
        info_layout.addWidget(self.simulation_state_label)

        info_layout.addStretch()
        self.algorithm_dropdown.currentTextChanged.connect(self.update_selected_algorithm)

        # Create scrollable center workspace
        workspace_scroll = QScrollArea()
        workspace_scroll.setWidgetResizable(True)
        workspace_scroll.setFrameShape(QFrame.Shape.NoFrame)
        workspace_scroll.setStyleSheet("""
            QScrollArea {
                background-color: #10243A;
                border: none;
            }

            QScrollArea QWidget#qt_scrollarea_viewport {
                background-color: #10243A;
            }
        """)
        #Control workspace spacing
        workspace_layout.setContentsMargins(8, 8, 8, 8)
        workspace_layout.setSpacing(8)

        #place workspace inside scroll area
        workspace_scroll.setWidget(workspace)

        #Add sections to main layout
        main_layout.addWidget(sidebar)
        main_layout.addWidget(workspace_scroll, 1)
        main_layout.addWidget(info_panel)

        #Algorithm Information
        info_layout.addWidget(QLabel("Algorithm Information"))

        self.selected_algorithm_label = QLabel("Selected Algorithm: BFS")
        self.progress_label = QLabel("Simulation Progress: 0%")

        info_layout.addWidget(self.selected_algorithm_label)
        info_layout.addWidget(self.progress_label)

        #Connect dropdown to information panel
        self.algorithm_dropdown.currentTextChanged.connect(self.update_selected_algorithm)
        self.run_button.clicked.connect(self.run_simulation)
        self.pause_button.clicked.connect(self.toggle_pause)

        self.generate_obstacles_button.clicked.connect(self.generate_random_obstacles)
        
        self.generate_maze_button.clicked.connect(self.generate_maze)
        

    def update_analytics_charts(self):
         #Retrieve recorded simulation results
        results = self.analytics_manager.get_current_comparison()

        if not results:
            return

        #Extract analytics data
        algorithms = [r["algorithm"] for r in results]
        execution_times = [r["execution_time"] * 1000 for r in results]
        nodes_explored = [r["nodes_explored"] for r in results]
        path_lengths = [r["path_length"] for r in results]

        #only weighted algorithms have total cost
        cost_results = [
            (r["algorithm"], r["total_cost"])
            for r in results
            if r["total_cost"] is not None
        ]

        #clear previous chart data
        for i, ax in enumerate(self.axes.flatten()):
            ax.clear()
            # Restore original chart dimensions
            ax.set_position(self.chart_positions[i])
            # Keep chart aspect ratio flexible
            ax.set_aspect("auto")

        #Prevent automatic layout resizing
        self.figure.set_layout_engine(None)

        #Execution Time chart
        self.axes[0, 0].bar(algorithms, execution_times)
        self.axes[0, 0].set_title("Execution Time", fontsize=10)
        self.axes[0, 0].set_ylabel("Milliseconds (ms)", fontsize=8)

        #Nodes Explored chart
        self.axes[0, 1].bar(algorithms, nodes_explored)
        self.axes[0, 1].set_title("Nodes Explored", fontsize=10)
        self.axes[0, 1].set_ylabel("Number of Nodes", fontsize=8)

        #Path Length chart
        self.axes[1, 0].bar(algorithms, path_lengths)
        self.axes[1, 0].set_title("Path Length", fontsize=10)
        self.axes[1, 0].set_ylabel("Number of Moves", fontsize=8)

        #Total Cost chart
        if cost_results:
            cost_algorithms = [item[0] for item in cost_results]
            costs = [item[1] for item in cost_results]

            self.axes[1, 1].bar(cost_algorithms, costs)

        self.axes[1, 1].set_title("Total Cost", fontsize=10)
        self.axes[1, 1].set_ylabel("Path Cost", fontsize=8)

        
        #Restore chart formatting after clearing
        chart_info = [
            ("Execution Time", "Milliseconds (ms)"),
            ("Nodes Explored", "Number of Nodes"),
            ("Path Length", "Number of Moves"),
            ("Total Cost", "Path Cost")
        ]

        for ax, (title, ylabel) in zip(self.axes.flatten(), chart_info):
            #restore dark chart background
            ax.set_facecolor("#10243A")

            #Chart title
            ax.set_title(
                title,
                fontsize=12,
                color="#EAF3FC",
                pad=8
            )

            #Y-axis label
            ax.set_ylabel(
                ylabel,
                fontsize=10,
                color="#B8CCE0",
                labelpad=8
            )

            ax.yaxis.label.set_visible(True)

            #Axis tick labels
            ax.tick_params(
                axis="both",
                colors="#B8CCE0",
                labelsize=9
            )

            #Gridlines
            ax.grid(
                axis="y",
                color="#35516B",
                alpha=0.45,
                linestyle="--"
            )

            ax.set_axisbelow(True)

            #Chart borders
            for spine in ax.spines.values():
                spine.set_color("#35516B")     

        self.analytics_canvas.draw_idle()

    def create_analytics_dashboard(self):
        #Create Matplotlib figure
        self.figure = Figure(
            figsize=(8, 3.2),
            dpi=100,
            facecolor="#10243A"
        )
        #Create four chart areas
        self.axes = self.figure.subplots(2, 2)

        #Chart titles and labels
        chart_info = [
            ("Execution Time", "Milliseconds (ms)"),
            ("Nodes Explored", "Number of Nodes"),
            ("Path Length", "Number of Moves"),
            ("Total Cost", "Path Cost")
        ]

        for ax, (title, ylabel) in zip(self.axes.flatten(), chart_info):
            ax.set_title(title, fontsize=11)
            ax.set_ylabel(ylabel, fontsize=9)

            ax.set_facecolor("#10243A")

            ax.set_title(
                title,
                fontsize=11,
                color="#EAF3FC"
            )

            ax.set_ylabel(
                ylabel,
                fontsize=9,
                color="#B8CCE0"
            )

            #Set the x and y tick numbers to a readable color
            ax.tick_params(
                axis="both",
                colors="#B8CCE0",
                labelsize=9
            )

            ax.xaxis.label.set_color("#B8CCE0")
            ax.yaxis.label.set_color("#B8CCE0")

            ax.grid(
                axis="y",
                color="#35516B",
                alpha=0.45,
                linestyle="--"
            )


            # Keep Y-axis labels in a consistent position
            ax.grid(axis="y", alpha=0.25)
            ax.set_axisbelow(True)
            for spine in ax.spines.values():
                spine.set_color("#35516B")

        #Establish consistent chart spacing
        self.figure.subplots_adjust(
            left=0.17,
            right=0.98,
            top=0.90,
            bottom=0.15,
            wspace=0.55,
            hspace=0.75
        )

        #Save the original positions of all four charts
        self.chart_positions = [
            ax.get_position().frozen()
            for ax in self.axes.flatten()
        ]

        #Create canvas ONCE, outside the loop
        self.analytics_canvas = FigureCanvasQTAgg(
            self.figure
        )

        #self.analytics_canvas.setFixedHeight(320)
        self.analytics_canvas.setMinimumHeight(300)
        self.analytics_canvas.setMaximumHeight(340)

        self.analytics_canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred
        )

        return self.analytics_canvas

    def update_selected_algorithm(self, algorithm):
        self.selected_algorithm_label.setText(f"Selected Algorithm: {algorithm}")

    def resize_grid(self, size_text):
        #Extract grid dimensions
        rows, cols = map(int, size_text.split("x"))

        #Resize environment first
        self.environment.resize(rows, cols)

        #Reset start and goal positions
        self.environment.set_start_position(0, 0)
        self.environment.set_end_position(rows - 1, cols - 1)

        #Rebuilds grid buttons
        self.grid_widget.rebuild_grid()

        #Reset simulation information
        self.last_result = None

        self.progress_label.setText("Simulation Progress: 0%")
        self.path_found_label.setText("Path Found: Pending")
        self.simulation_state_label.setText("Simulation State: Idle")

        self.path_length_label.setText("Path Length: --")
        self.execution_time_label.setText("Execution Time: --")
        self.nodes_explored_label.setText("Nodes Explored: --")
        self.total_cost_label.setText("Total Cost: --")

        #Reset pause button
        self.pause_button.setText("Pause")

        #Preserve obstacle interaction mode
        self.grid_widget.set_mode("obstacle")

        print(f"Grid resized to {rows} x {cols}") 

    def reset_grid(self):
        #Stop animation and clear visualization
        self.grid_widget.clear_path()
        self.environment.reset()
        self.grid_widget.set_mode("obstacle")

        #Reset pause button
        self.pause_button.setText("Pause")

        #Reset simulation information
        self.path_found_label.setText("Path Found: Pending")
        self.simulation_state_label.setText("Simulation State: Idle")
        self.path_length_label.setText("Path Length: --")
        self.execution_time_label.setText("Execution Time: --")
        self.nodes_explored_label.setText("Nodes Explored: --")
        self.total_cost_label.setText("Total Cost: --")

        self.update_robot_status("Waiting",self.environment.robot_start_position)
        

        #Refresh grid
        self.grid_widget.update_grid()

    def run_simulation(self):
        #Get selected algorithm
        selected_algorithm = self.algorithm_dropdown.currentText()

        #Map dropdown selection to algorithm class
        algorithms = {
            "BFS": BFS,
            "DFS": DFS,
            "Dijkstra": Dijkstra,
            "A*": AStar
        }

        #Create selected algorithm
        algorithm = algorithms[selected_algorithm]()

        #Execute pathfinding
        result = algorithm.search(self.environment)

        #Store result for future visualization
        self.last_result = result
        self.analytics_manager.record_result(selected_algorithm, result, self.environment)
        self.historical_data_widget.load_results()

        #Refresh analytics dashboard
        self.update_analytics_charts()

        #Debug: Display all recorded analytics results
        print("\nAnalytics Results:")
        print(self.analytics_manager.get_results())
        print("\nHistorical Results:")
        print(self.analytics_manager.get_results())

        print("\nCurrent Comparison:")
        print(self.analytics_manager.get_current_comparison())
        
        self.grid_widget.start_animation(result)
        print("\n--- ANIMATION DEBUG ---")
        print("Algorithm:", selected_algorithm)
        print("Path Found:", result.found)
        print("Visited Cells:", len(result.visited))
        print("Path Cells:", len(result.path))
        print("Path:", result.path)
        print("Visited:", result.visited)

        self.update_robot_status(
            "Running",
            self.environment.robot_start_position
        )

        #Update simulation results
        self.path_found_label.setText(
            f"Path Found: {'Yes' if result.found else 'No'}"
        )

        self.simulation_state_label.setText("Simulation State: Running")

        self.pause_button.setText("Pause")

        #Update path information
        self.path_length_label.setText(
            f"Path Length: {len(result.path)}"
        )

        self.execution_time_label.setText(
            f"Execution Time: {result.execution_time:.6f} seconds"
        )

        self.nodes_explored_label.setText(
            f"Nodes Explored: {result.nodes_explored}"
        )

        #Some algorithms provide total_cost, others don't.
        total_cost = getattr(result, "total_cost", None)

        self.total_cost_label.setText(
            f"Total Cost: {total_cost if total_cost is not None else '--'}"
        )

        #Print results for debugging
        print(f"\nAlgorithm: {selected_algorithm}")
        print(f"Path Found: {result.found}")
        print(f"Path: {result.path}")
        print(f"Nodes Explored: {result.nodes_explored}")
        print(f"Execution Time: {result.execution_time}")
        print(f"Total Cost: {total_cost}")

    def toggle_pause(self):
        if self.grid_widget.is_paused:
            self.grid_widget.resume_animation()
            self.pause_button.setText("Pause")
            self.simulation_state_label.setText("Simulation State: Running")
            self.update_robot_status("Running")
        elif self.grid_widget.animation_timer.isActive():
            self.grid_widget.pause_animation()
            self.pause_button.setText("Resume")
            self.simulation_state_label.setText("Simulation State: Paused")
            self.update_robot_status("Paused")

    def generate_random_obstacles(self):
        #Get selected density
        density = self.density_slider.value() / 100

        #Stop and clear previous animation
        self.grid_widget.clear_path()

        #Generate obstacles
        obstacles = self.environment.generate_random_obstacles(density)

        #Refresh grid
        self.grid_widget.update_grid()

        #Reset pause button
        self.pause_button.setText("Pause")

        #Update simulation status
        self.simulation_state_label.setText("Simulation State: Environment Generated")

        #Print results
        print(f"Generated {len(obstacles)} obstacles")
        print(f"Obstacle density: {density * 100}%")

    def update_simulation_progress(self, progress):
        self.progress_label.setText(
            f"Simulation Progress: {progress}%"
        )


    def on_animation_finished(self):
        self.simulation_state_label.setText("Simulation State: Completed")
        self.update_robot_status("Completed")
        self.pause_button.setText("Pause")

    def generate_maze(self):
        #Stop animation and clear previous visualization
        self.grid_widget.clear_path()

        #Generate maze
        maze_generator = MazeGenerator()
        obstacles = maze_generator.generate(self.environment)

        #Refresh grid display
        self.grid_widget.update_grid()

        #Reset simulation progress
        self.progress_label.setText("Simulation Progress: 0%")

        #Reset pause button
        self.pause_button.setText("Pause")

        #Reset previous simulation results
        self.path_found_label.setText("Path Found: Pending")
        self.path_length_label.setText("Path Length: --")
        self.execution_time_label.setText("Execution Time: --")
        self.nodes_explored_label.setText("Nodes Explored: --")
        self.total_cost_label.setText("Total Cost: --")

        self.simulation_state_label.setText("Simulation State: Maze Generated")

        # Store no previous result
        self.last_result = None

        print("Maze generated successfully!")
        print("Obstacles:", len(obstacles))

    def update_robot_status(self, status, position=None):

        self.robot_status_label.setText(f"Status: {status}")
        
        if position is not None:
            row, col = position
            self.robot_position_label.setText(f"Position: ({row}, {col})")

    def update_robot_position(self, row, col):
        self.robot_position_label.setText(
            f"Position: ({row}, {col})"
        )
            
                