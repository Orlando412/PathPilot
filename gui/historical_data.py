from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView)
from PySide6.QtCore import Qt


class HistoricalDataWidget(QWidget):

    def __init__(self, analytics_manager):
        super().__init__()

        self.analytics_manager = analytics_manager

        #Historical results dark theme
        self.setObjectName("HistoricalDataWidget")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.setStyleSheet("""
            QWidget#HistoricalDataWidget {
                background-color: #10243A;
                color: #EAF3FC;
            }

            QWidget#HistoricalDataWidget QLabel {
                color: #EAF3FC;
                background-color: transparent;
            }

            QWidget#HistoricalDataWidget QComboBox {
                background-color: #1B344D;
                color: #EAF3FC;
                border: 1px solid #35516B;
                border-radius: 4px;
                padding: 5px;
            }

            QWidget#HistoricalDataWidget QPushButton {
                background-color: #244766;
                color: #EAF3FC;
                border: 1px solid #35516B;
                border-radius: 4px;
                padding: 5px 10px;
            }

            QWidget#HistoricalDataWidget QPushButton:hover {
                background-color: #315C7D;
            }
        """)

        #Main layout
        self.main_layout = QVBoxLayout(self)

        #Section title
        self.title_label = QLabel("Historical Simulation Results")
        self.main_layout.addWidget(self.title_label)

        self.create_filters()
        
        self.create_results_table()

        self.algorithm_dropdown.currentTextChanged.connect(self.load_results)
        
        self.environment_dropdown.currentIndexChanged.connect( self.load_results)
        
        self.refresh_button.clicked.connect(self.load_results)
        
        # Load historical records when widget opens
        self.load_results()

    def create_filters(self):
        #Filter layout
        filter_layout = QHBoxLayout()

        #Algorithm selection
        filter_layout.addWidget(QLabel("Algorithm:"))

        self.algorithm_dropdown = QComboBox()
        self.algorithm_dropdown.addItems([
            "All Algorithms",
            "BFS",
            "DFS",
            "Dijkstra",
            "A*"
        ])

        filter_layout.addWidget(self.algorithm_dropdown)

        #Environment selection
        filter_layout.addWidget(QLabel("Environment:"))

        self.environment_dropdown = QComboBox()
        self.environment_dropdown.addItem("All Environments")

        filter_layout.addWidget(self.environment_dropdown)
        self.environment_dropdown.setFixedWidth(250)

        # Refresh button
        self.refresh_button = QPushButton("Refresh Results")
        filter_layout.addWidget(self.refresh_button)

        self.main_layout.addLayout(filter_layout)

    def create_results_table(self):
        self.results_table = QTableWidget()
        self.results_table.verticalHeader().setVisible(False)

        self.results_table.setColumnCount(7)

        self.results_table.setHorizontalHeaderLabels([
            "ID",
            "Algorithm",
            "Execution Time",
            "Nodes Explored",
            "Path Length",
            "Total Cost",
            "Path Found"
        ])

        #Automatically size columns based on their contents
        header = self.results_table.horizontalHeader()

        #Allow the final column to use remaining available space
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(True)
       
        # Assign appropriate widths to each column
        self.results_table.setColumnWidth(0, 55)   # ID
        self.results_table.setColumnWidth(1, 100)  # Algorithm
        self.results_table.setColumnWidth(2, 145)  # Execution Time
        self.results_table.setColumnWidth(3, 145)  # Nodes Explored
        self.results_table.setColumnWidth(4, 105)  # Path Length
        self.results_table.setColumnWidth(5, 105)  # Total Cost
        self.results_table.setColumnWidth(6, 100)  # Path Found
        #Prevent users from editing historical records
        self.results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.results_table.setAlternatingRowColors(True)
        self.results_table.setStyleSheet("""
            QTableWidget {
                background-color: #142D45;
                alternate-background-color: #1B3A56;
                color: #EAF3FC;
                gridline-color: #35516B;
                border: 1px solid #35516B;
                selection-background-color: #315C7D;
                selection-color: #FFFFFF;
            }

            QTableWidget::item {
                padding: 5px;
                border: none;
            }

            QHeaderView::section {
                background-color: #1B344D;
                color: #EAF3FC;
                border: 1px solid #35516B;
                padding: 6px;
                font-weight: bold;
            }

            QTableCornerButton::section {
                background-color: #1B344D;
                border: 1px solid #35516B;
            }
        """)

        self.main_layout.addWidget(self.results_table)
        self.results_table.setMinimumHeight(190)

    def load_results(self, algorithm=None):
        #Retrieve all saved records
        all_results = self.analytics_manager.get_saved_results()

        #Preserve currently selected environment
        selected_environment = self.environment_dropdown.currentData()

        #Identify unique environments
        environments = {}

        for result in all_results:
            signature = result["environment_signature"]

            # Convert signature into a hashable representation
            environment_key = repr(signature)

            if environment_key not in environments:
                environments[environment_key] = signature

        #Prevent dropdown signals during refresh
        self.environment_dropdown.blockSignals(True)

        self.environment_dropdown.clear()
        self.environment_dropdown.addItem("All Environments", None)

        #Populate environment dropdown
        for key, signature in environments.items():
            rows, cols = signature[0], signature[1]
            start = signature[2]
            end = signature[3]
            obstacles = signature[4]
            movement_costs = signature[5]

            label = (
                f"{rows}x{cols} | "
                f"Start: {start} | "
                f"Goal: {end} | "
                f"Obstacles: {len(obstacles)} | "
                f"Weighted Cells: {len(movement_costs)}"
            )

            self.environment_dropdown.addItem(label, signature)

        #Restore previous environment selection
        if selected_environment is not None:
            index = self.environment_dropdown.findData(selected_environment)
            

            if index >= 0:
                self.environment_dropdown.setCurrentIndex(index)

        self.environment_dropdown.blockSignals(False)

        #Get selected filters
        selected_algorithm = self.algorithm_dropdown.currentText()
        selected_environment = self.environment_dropdown.currentData()

        #Apply filters
        if selected_environment is None:
            if selected_algorithm == "All Algorithms":
                results = all_results
            else:
                results = self.analytics_manager.get_saved_results_by_algorithm(selected_algorithm)
                

        else:
            if selected_algorithm == "All Algorithms":
                results = self.analytics_manager.get_saved_results_by_environment_signature(selected_environment)
                
            else:
                results = self.analytics_manager.get_saved_results_by_algorithm_and_environment_signature(
                    selected_algorithm,
                    selected_environment
                )

        #Populate historical table
        self.populate_table(results)       
        
    def populate_table(self, results):
        #Clear previous table contents
        self.results_table.setRowCount(0)

        #Handle empty results
        if not results:
            self.results_table.setRowCount(1)

            empty_item = QTableWidgetItem("No saved simulations found.")
            

            empty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            

            self.results_table.setItem(0, 0, empty_item)
            self.results_table.setSpan(0, 0, 1, 7)

            return

        #Create table rows
        self.results_table.setRowCount(len(results))

        for row, result in enumerate(results):

            #Database ID
            self.results_table.setItem(
                row, 0,
                QTableWidgetItem(str(result["id"]))
            )

            #Algorithm
            self.results_table.setItem(
                row, 1,
                QTableWidgetItem(result["algorithm"])
            )

            #Execution time (convert seconds to milliseconds)
            execution_time = result["execution_time"] * 1000

            self.results_table.setItem(
                row, 2,
                QTableWidgetItem(f"{execution_time:.3f} ms")
            )

            #Nodes explored
            self.results_table.setItem(
                row, 3,
                QTableWidgetItem(str(result["nodes_explored"]))
            )

            #Path length
            self.results_table.setItem(
                row, 4,
                QTableWidgetItem(str(result["path_length"]))
            )

            #Total cost
            total_cost = result["total_cost"]

            if result["algorithm"] in ["BFS", "DFS"]:
                cost_display = "N/A"
            elif total_cost is None:
                cost_display = "N/A"
            else:
                cost_display = str(total_cost)

            self.results_table.setItem(
                row, 5,
                QTableWidgetItem(cost_display)
            )

            #Path found
            path_found = "Yes" if result["path_found"] else "No"

            self.results_table.setItem(
                row, 6,
                QTableWidgetItem(path_found)
            )
