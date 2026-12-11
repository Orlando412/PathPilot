class PathfindingContext:

    def __init__(self, strategy=None):
        self.strategy = strategy

    def set_strategy(self, strategy):
        self.strategy = strategy

    def find_path(self, environment):
        if self.strategy is None:
            raise ValueError("pathfinding strategy not selected.")

        return self.strategy.search(environment)