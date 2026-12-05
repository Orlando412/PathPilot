from PySide6.QtWidgets import QWidget, QGridLayout, QPushButton
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent

class GridCellButton(QPushButton):
    mouse_pressed = Signal(object)
    mouse_entered = Signal()
    mouse_left = Signal()

    def enterEvent(self, event):
        self.mouse_entered.emit()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.mouse_left.emit()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        self.mouse_pressed.emit(event.button())
        super().mousePressEvent(event)


class GridWidget(QWidget):

    cell_clicked = Signal(int, int)

    def __init__(self, environment, parent=None):
        super().__init__(parent)

        self.environment = environment
        self.mode = "obstacle"
        self.hovered_cell = None
        self.selected_cell = None
        self.grid_layout = QGridLayout()

        #self.grid_layout.setSpacing(2)
        self.grid_layout.setHorizontalSpacing(1)
        self.grid_layout.setVerticalSpacing(4)
        self.grid_layout.setContentsMargins(5, 5, 5, 5)

        #IMPORTANT: Attach layout to GridWidget
        self.setLayout(self.grid_layout)

        #Background styling
        self.setObjectName("GridWidget")
        self.setAttribute(Qt.WA_StyledBackground, True)
        
        #Grid background styling
        self.setStyleSheet("""
            QWidget#GridWidget {
                background-color: #000080;
                border: 2px solid #344255;
                border-radius: 10px;
            }
        """)

        self.cell_buttons = []

        self.create_grid()

    #creates grid
    def create_grid(self):
        rows = len(self.environment.grid)
        cols = len(self.environment.grid[0])

        #click event for cells
        for row in range(rows):
            button_row = []

            for col in range(cols):
                #cell_button = QPushButton()
                cell_button = GridCellButton()
                cell_button.setFixedSize(35, 35)

                cell_button.mouse_pressed.connect(
                    lambda button, r=row, c=col:
                    self.handle_cell_click(r, c, button)
                )
                cell_button.mouse_entered.connect(
                    lambda r=row, c=col:
                    self.handle_cell_hover(r, c)
                )

                cell_button.mouse_left.connect(
                    self.handle_cell_leave
                )
                self.grid_layout.addWidget(
                    cell_button, row, col
                )

                button_row.append(cell_button)

            self.cell_buttons.append(button_row)

        self.update_grid()


    def set_mode(self, mode):
        self.mode = mode
        print("Current mode:", self.mode)

    def handle_cell_hover(self, row, col):
        self.hovered_cell = (row, col)
        self.update_grid()


    def handle_cell_leave(self):
        self.hovered_cell = None
        self.update_grid()


    def handle_cell_click(self, row, col, button):
        cell = self.environment.get_cell(row, col)

        #RIGHT CLICK - Remove obstacles
        if button == Qt.MouseButton.RightButton:
            if cell.is_obstacle:
                self.environment.set_obstacle(row, col, False)

            self.update_grid()
            return

        #Only process left-click below
        if button != Qt.MouseButton.LeftButton:
            return

        #START MODE
        if self.mode == "start":
            if not cell.is_obstacle:
                if (row, col) != self.environment.robot_end_position:
                    self.environment.set_start_position(row, col)
        #GOAL MODE
        elif self.mode == "goal":
            if not cell.is_obstacle:
                if (row, col) != self.environment.robot_start_position:
                    self.environment.set_end_position(row, col)
        #OBSTACLE MODE
        elif self.mode == "obstacle":
            if not cell.is_start and not cell.is_end:
                # Toggle obstacle on/off
                self.environment.set_obstacle(
                    row, col, not cell.is_obstacle
                )

        self.update_grid()

    def update_grid(self):
        for row in range(len(self.environment.grid)):
            for col in range(len(self.environment.grid[0])):
                cell = self.environment.get_cell(row, col)
                if cell.is_obstacle:
                    color = "#222222"
                elif (row, col) == self.environment.robot_start_position:
                    color = "#2ecc71"
                elif (row, col) == self.environment.robot_end_position:
                    color = "#e74c3c"
                else:
                    color = "#ecf0f1"

                self.cell_buttons[row][col].setStyleSheet(
                    f""" QPushButton {{background-color: {color}; border: 1px solid #bdc3c7; border-radius: 3px; }}"""
                )