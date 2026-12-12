class GridCell:
    def __init__(self, row, col):
        #cells location
        self.row = row
        self.col = col
        self.movement_cost = 1 #movement cost for cell
        self.is_obstacle = False #if cell is an obstacle
        self.is_visited = False
        self.is_start = False #robots starting point
        self.is_end = False #robots finish point
        self.is_path = False

    def set_obstacle(self, value=True):
        if value and (self.is_start or self.is_end):
            raise ValueError("Start and goal cells cannot be obstacles.")

        self.is_obstacle = value

    def set_start(self):
        self.is_start = True
        self.is_obstacle = False  
        self.is_end = False  

    def set_end(self):
            self.is_start = False
            self.is_obstacle = False  
            self.is_end = True  

    def reset(self):
            self.movement_cost = 1
            self.is_path = False
            self.is_start = False
            self.is_obstacle = False 
            self.is_visited = False
            self.is_end = False  