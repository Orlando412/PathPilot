from PySide6.QtWidgets import QWidget, QGridLayout, QPushButton
from PySide6.QtCore import Qt, Signal, QTimer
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
    progress_changed = Signal(int)
    animation_finished = Signal()

    def __init__(self, environment, parent=None):
        super().__init__(parent)

        self.environment = environment
        self.animation_timer = QTimer(self)
        self.is_paused = False
        self.animation_timer.timeout.connect(self.animate_next_step)
        self.animation_steps = []
        self.animation_index = 0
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
                elif cell.is_path:
                    color = "#f1c40f"
                elif cell.is_visited:
                    color = "#3498db"
                else:
                    color = "#ecf0f1"

                self.cell_buttons[row][col].setStyleSheet(
                    f""" QPushButton {{background-color: {color}; border: 1px solid #bdc3c7; border-radius: 3px; }}"""
                )

    def display_result(self, result):
        # Clear previous visualization
        for row in self.environment.grid:
            for cell in row:
                cell.is_visited = False
                cell.is_path = False

        # Mark visited cells
        for row, col in result.visited:
            self.environment.get_cell(row, col).is_visited = True

        # Mark final path
        for row, col in result.path:
            self.environment.get_cell(row, col).is_path = True

        # Refresh grid appearance
        self.update_grid()

    def start_animation(self, result):
        # Stop any previous animation
        self.animation_timer.stop()
        self.is_paused = False
        self.progress_changed.emit(0)

        # Clear previous visualization
        for row in self.environment.grid:
            for cell in row:
                cell.is_visited = False
                cell.is_path = False

        # Prepare animation steps
        self.animation_steps = []

        # First: animate explored cells
        for position in result.visited:
            self.animation_steps.append(("visited", position))

        # Second: animate final path
        for position in result.path:
            self.animation_steps.append(("path", position))

        self.animation_index = 0

        self.update_grid()

        # Start animation (milliseconds)
        self.animation_timer.start(50)

    def animate_next_step(self):
        # Stop when all animation steps are complete
        if self.animation_index >= len(self.animation_steps):
            self.animation_timer.stop()
            self.progress_changed.emit(100)
            self.animation_finished.emit()
            return

        # Get current animation step
        step_type, position = self.animation_steps[self.animation_index]

        row, col = position
        cell = self.environment.get_cell(row, col)

        # Update cell visualization
        if step_type == "visited":
            cell.is_visited = True

        elif step_type == "path":
            cell.is_path = True

        # Refresh grid
        self.update_grid()

        # Move to next step
        self.animation_index += 1

        # Calculate progress
        progress = int((self.animation_index / len(self.animation_steps)) * 100)
        
        self.progress_changed.emit(progress)

    def pause_animation(self):
        if self.animation_timer.isActive():
            self.animation_timer.stop()
            self.is_paused = True


    def resume_animation(self):
        if self.is_paused:
            self.animation_timer.start(50)
            self.is_paused = False

    def clear_path(self):
        # Stop any active animation
        self.animation_timer.stop()

        # Reset animation state
        self.is_paused = False
        self.animation_steps = []
        self.animation_index = 0

        # Clear visualization from every cell
        for row in self.environment.grid:
            for cell in row:
                cell.is_visited = False
                cell.is_path = False

        # Refresh grid appearance
        self.update_grid()