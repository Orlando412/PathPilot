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
    robot_position_changed = Signal(int, int)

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
        self.grid_layout.setVerticalSpacing(1)
        self.grid_layout.setContentsMargins(1, 1, 1, 1)
        self.grid_layout.setAlignment(Qt.AlignmentFlag(0))
        #self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        #IMPORTANT: Attach layout to GridWidget
        self.setLayout(self.grid_layout)
        self.setFixedSize(500, 500)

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
                cell_button = GridCellButton()

                cell_button.mouse_pressed.connect(
                    lambda button, r=row, c=col:
                    self.handle_cell_click(r, c, button)
                )
                cell_button.mouse_entered.connect(
                    lambda r=row, c=col:
                    self.handle_cell_hover(r, c)
                )

                cell_button.mouse_left.connect(self.handle_cell_leave)
                
                self.grid_layout.addWidget(cell_button, row, col)

                button_row.append(cell_button)

            self.cell_buttons.append(button_row)

        self.update_grid()
        
        QTimer.singleShot(0, self.resize_cells)

    def rebuild_grid(self):
        #stop any active animation
        self.animation_timer.stop()
        self.is_paused = False
        self.animation_steps = []
        self.animation_index = 0

        #remove existing buttons from layout
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

        #clear old button references
        self.cell_buttons = []

        #recreate buttons using new environment dimensions
        self.create_grid()

        #reset interaction state
        self.hovered_cell = None
        self.selected_cell = None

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

        #RIGHT CLICK - remove obstacles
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
        #clear previous visualization
        for row in self.environment.grid:
            for cell in row:
                cell.is_visited = False
                cell.is_path = False

        #mark visited cells
        for row, col in result.visited:
            self.environment.get_cell(row, col).is_visited = True

        #mark final path
        for row, col in result.path:
            self.environment.get_cell(row, col).is_path = True

        #refresh grid appearance
        self.update_grid()

    def start_animation(self, result):
        self.animation_timer.stop()
        self.is_paused = False
        self.progress_changed.emit(0)
  
        for row in self.environment.grid:
            for cell in row:
                cell.is_visited = False
                cell.is_path = False

        self.animation_steps = []

        for position in result.visited:
            self.animation_steps.append(("visited", position))

        for position in result.path:
            self.animation_steps.append(("path", position))

        self.animation_index = 0
        print("\n--- GRID ANIMATION DEBUG ---")
        print("Animation Steps:", len(self.animation_steps))
        print("Animation Index:", self.animation_index)
        print("Timer Active Before Start:", self.animation_timer.isActive())

        start_row, start_col = self.environment.robot_start_position
        self.robot_position_changed.emit(start_row, start_col)

        self.update_grid()

        #start animation (milliseconds)
        self.animation_timer.start(50)
        print("Timer Active After Start:", self.animation_timer.isActive())

    def animate_next_step(self):
        #stop when all animation steps are complete
        if self.animation_index >= len(self.animation_steps):
            self.animation_timer.stop()
            self.progress_changed.emit(100)
            self.animation_finished.emit()
            return

        step_type, position = self.animation_steps[self.animation_index]

        row, col = position
        cell = self.environment.get_cell(row, col)

        if step_type == "visited":
            cell.is_visited = True

        elif step_type == "path":
            cell.is_path = True
            self.robot_position_changed.emit(row, col)

        #refresh grid
        self.update_grid()

        #move to next step
        self.animation_index += 1

        #calculate progress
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
        #stop any active animation
        self.animation_timer.stop()

        #reset animation state
        self.is_paused = False
        self.animation_steps = []
        self.animation_index = 0

        #clear visualization from every cell
        for row in self.environment.grid:
            for cell in row:
                cell.is_visited = False
                cell.is_path = False

        # Refresh grid appearance
        self.update_grid()

    def resize_cells(self):
        if not self.cell_buttons:
            return

        rows = len(self.cell_buttons)
        cols = len(self.cell_buttons[0])

        available_width = self.grid_layout.contentsRect().width()
        available_height = self.grid_layout.contentsRect().height()

        #wait until Qt has calculated the layout dimensions
        if available_width <= 0 or available_height <= 0:
            return

        spacing_x = self.grid_layout.horizontalSpacing()
        spacing_y = self.grid_layout.verticalSpacing()

        usable_width = available_width - spacing_x * (cols - 1)
        usable_height = available_height - spacing_y * (rows - 1)

        #ensure there is enough room for every cell
        if usable_width < cols or usable_height < rows:
            return

        base_width, extra_width = divmod(usable_width, cols)
        base_height, extra_height = divmod(usable_height, rows)

        for row in range(rows):
            for col in range(cols):

                cell_width = base_width + (1 if col < extra_width else 0)
                cell_height = base_height + (1 if row < extra_height else 0)

                self.cell_buttons[row][col].setFixedSize(
                    max(1, cell_width),
                    max(1, cell_height)
                )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(0, self.resize_cells)

