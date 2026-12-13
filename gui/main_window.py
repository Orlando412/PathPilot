from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QLabel, QHBoxLayout, QFrame, QPushButton, QComboBox, QSlider)
from simulation.environment import Environment
from gui.grid_widget import GridWidget
from PySide6.QtCore import Qt
from algorithms.breadth_first_search import BFS
from algorithms.depth_first_search import DFS
from algorithms.dijkstra import Dijkstra
from algorithms.a_star import AStar
from algorithms.maze_generator import MazeGenerator
from analytics.analytics_manager import AnalyticsManager
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Path Pilot Simulator")
        self.setMinimumSize(1100, 700)

        self.analytics_manager = AnalyticsManager()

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
        self.algorithm_dropdown.currentTextChanged.connect(self.update_selected_algorithm)

        #grid interaction controls
        sidebar_layout.addWidget(QLabel("Grid Configuration"))

        self.start_button = QPushButton("Select Start")
        self.goal_button = QPushButton("Select Goal")
        self.obstacle_button = QPushButton("Set Obstacles")
        self.clear_path_button = QPushButton("Clear Path")

        sidebar_layout.addWidget(self.start_button)
        sidebar_layout.addWidget(self.goal_button)
        sidebar_layout.addWidget(self.obstacle_button)
        # Obstacle density controls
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

        self.generate_obstacles_button = QPushButton(
            "Generate Random Obstacles"
        )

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
        workspace_layout = QVBoxLayout(workspace)

        # Analytics dashboard
        analytics_dashboard = self.create_analytics_dashboard()
        workspace_layout.addWidget(analytics_dashboard)

        self.grid_widget = GridWidget(self.environment)
        # Connect simulation progress signals
        self.grid_widget.progress_changed.connect(
            self.update_simulation_progress
        )
        self.grid_widget.animation_finished.connect(
            self.on_animation_finished
        )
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

        self.clear_path_button.clicked.connect(self.grid_widget.clear_path)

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
        self.run_button.clicked.connect(self.run_simulation)
        self.pause_button.clicked.connect(self.toggle_pause)

        self.generate_obstacles_button.clicked.connect(
            self.generate_random_obstacles
        )

        self.generate_maze_button.clicked.connect(
            self.generate_maze
        )

    def update_analytics_charts(self):

        # Retrieve recorded simulation results
        results = self.analytics_manager.get_current_comparison()

        if not results:
            return

        #Extract analytics data
        algorithms = [r["algorithm"] for r in results]
        execution_times = [r["execution_time"] * 1000 for r in results]
        nodes_explored = [r["nodes_explored"] for r in results]
        path_lengths = [r["path_length"] for r in results]

        #Only weighted algorithms have total cost
        cost_results = [
            (r["algorithm"], r["total_cost"])
            for r in results
            if r["total_cost"] is not None
        ]

        #Clear previous chart data
        for ax in self.axes.flatten():
            ax.clear()

        #Execution Time chart
        self.axes[0, 0].bar(algorithms, execution_times)
        self.axes[0, 0].set_title("Execution Time")
        self.axes[0, 0].set_ylabel("Milliseconds (ms)")

        #Nodes Explored chart
        self.axes[0, 1].bar(algorithms, nodes_explored)
        self.axes[0, 1].set_title("Nodes Explored")
        self.axes[0, 1].set_ylabel("Number of Nodes")

        #Path Length chart
        self.axes[1, 0].bar(algorithms, path_lengths)
        self.axes[1, 0].set_title("Path Length")
        self.axes[1, 0].set_ylabel("Number of Moves")

        #Total Cost chart
        if cost_results:
            cost_algorithms = [item[0] for item in cost_results]
            costs = [item[1] for item in cost_results]

            self.axes[1, 1].bar(cost_algorithms, costs)

        self.axes[1, 1].set_title("Total Cost")
        self.axes[1, 1].set_ylabel("Path Cost")

        # Improve chart appearance
        for ax in self.axes.flatten():
            ax.grid(axis="y", alpha=0.25)
            ax.set_axisbelow(True)
            ax.tick_params(axis="x", rotation=0)

        #self.figure.tight_layout()
         # Improve font sizing
            ax.title.set_fontsize(11)
            ax.xaxis.label.set_size(9)
            ax.yaxis.label.set_size(9)

        # Improve spacing between charts
        self.figure.subplots_adjust(
            left=0.09,
            right=0.98,
            top=0.90,
            bottom=0.13,
            wspace=0.35,
            hspace=0.55
        )


        # Refresh dashboard
        self.analytics_canvas.draw_idle()


    def create_analytics_dashboard(self):

        # Create Matplotlib figure
        self.figure = Figure(figsize=(8, 3), dpi=100)

        # Create four chart areas
        self.axes = self.figure.subplots(2, 2)

        # Chart 1: Execution Time
        self.axes[0, 0].set_title("Execution Time")
        self.axes[0, 0].set_ylabel("Milliseconds")

        # Chart 2: Nodes Explored
        self.axes[0, 1].set_title("Nodes Explored")
        self.axes[0, 1].set_ylabel("Nodes")

        # Chart 3: Path Length
        self.axes[1, 0].set_title("Path Length")
        self.axes[1, 0].set_ylabel("Moves")

        # Chart 4: Total Cost
        self.axes[1, 1].set_title("Total Cost")
        self.axes[1, 1].set_ylabel("Cost")

        # Improve chart spacing
        self.figure.tight_layout()

        # Create PySide6 canvas
        self.analytics_canvas = FigureCanvasQTAgg(self.figure)

        # Limit dashboard height
        self.analytics_canvas.setFixedHeight(260)

        return self.analytics_canvas


    def update_selected_algorithm(self, algorithm):
        self.selected_algorithm_label.setText(f"Selected Algorithm: {algorithm}")

    def reset_grid(self):
        # Stop animation and clear visualization
        self.grid_widget.clear_path()
        self.environment.reset()
        self.grid_widget.set_mode("obstacle")

         # Reset pause button
        self.pause_button.setText("Pause")

        # Reset simulation information
        self.path_found_label.setText("Path Found: Pending")
        self.simulation_state_label.setText("Simulation State: Idle")
        self.path_length_label.setText("Path Length: --")
        self.execution_time_label.setText("Execution Time: --")
        self.nodes_explored_label.setText("Nodes Explored: --")
        self.total_cost_label.setText("Total Cost: --")

        # Refresh grid
        self.grid_widget.update_grid()

    def run_simulation(self):
        # Get selected algorithm
        selected_algorithm = self.algorithm_dropdown.currentText()

        # Map dropdown selection to algorithm class
        algorithms = {
            "BFS": BFS,
            "DFS": DFS,
            "Dijkstra": Dijkstra,
            "A*": AStar
        }

        # Create selected algorithm
        algorithm = algorithms[selected_algorithm]()

        # Execute pathfinding
        result = algorithm.search(self.environment)

        # Store result for future visualization
        self.last_result = result
        self.analytics_manager.record_result(selected_algorithm, result, self.environment)

        # Refresh analytics dashboard
        self.update_analytics_charts()

        # Debug: Display all recorded analytics results
        print("\nAnalytics Results:")
        print(self.analytics_manager.get_results())
        print("\nHistorical Results:")
        print(self.analytics_manager.get_results())

        print("\nCurrent Comparison:")
        print(self.analytics_manager.get_current_comparison())
        
        self.grid_widget.start_animation(result)

        # Update simulation results
        self.path_found_label.setText(
            f"Path Found: {'Yes' if result.found else 'No'}"
        )

        self.simulation_state_label.setText(
            "Simulation State: Running"
        )

        self.pause_button.setText("Pause")

        # Update path information
        self.path_length_label.setText(
            f"Path Length: {len(result.path)}"
        )

        self.execution_time_label.setText(
            f"Execution Time: {result.execution_time:.6f} seconds"
        )

        self.nodes_explored_label.setText(
            f"Nodes Explored: {result.nodes_explored}"
        )

        # Some algorithms provide total_cost, others don't.
        total_cost = getattr(result, "total_cost", None)

        self.total_cost_label.setText(
            f"Total Cost: {total_cost if total_cost is not None else '--'}"
        )

        # Print results for debugging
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
        elif self.grid_widget.animation_timer.isActive():
            self.grid_widget.pause_animation()
            self.pause_button.setText("Resume")
            self.simulation_state_label.setText("Simulation State: Paused")

    def generate_random_obstacles(self):
        # Get selected density
        density = self.density_slider.value() / 100

        # Stop and clear previous animation
        self.grid_widget.clear_path()

        # Generate obstacles
        obstacles = self.environment.generate_random_obstacles(
            density
        )

        # Refresh grid
        self.grid_widget.update_grid()

        # Reset pause button
        self.pause_button.setText("Pause")

        # Update simulation status
        self.simulation_state_label.setText(
            "Simulation State: Environment Generated"
        )

        # Print results
        print(f"Generated {len(obstacles)} obstacles")
        print(f"Obstacle density: {density * 100}%")

    def update_simulation_progress(self, progress):
        self.progress_label.setText(
            f"Simulation Progress: {progress}%"
        )


    def on_animation_finished(self):
        self.simulation_state_label.setText(
            "Simulation State: Completed"
        )

        self.pause_button.setText("Pause")

    def generate_maze(self):
        # Stop animation and clear previous visualization
        self.grid_widget.clear_path()

        # Generate maze
        maze_generator = MazeGenerator()
        obstacles = maze_generator.generate(self.environment)

        # Refresh grid display
        self.grid_widget.update_grid()

        # Reset simulation progress
        self.progress_label.setText("Simulation Progress: 0%")

        # Reset pause button
        self.pause_button.setText("Pause")

        # Reset previous simulation results
        self.path_found_label.setText("Path Found: Pending")
        self.path_length_label.setText("Path Length: --")
        self.execution_time_label.setText("Execution Time: --")
        self.nodes_explored_label.setText("Nodes Explored: --")
        self.total_cost_label.setText("Total Cost: --")

        self.simulation_state_label.setText(
            "Simulation State: Maze Generated"
        )

        # Store no previous result
        self.last_result = None

        print("Maze generated successfully!")
        print("Obstacles:", len(obstacles))
                