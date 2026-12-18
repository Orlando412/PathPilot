from analytics.database_manager import DatabaseManager

class AnalyticsManager:

    def __init__(self, database_path="pathpilot_analytics.db"):
        #Stores every simulation during the current session
        self.historical_results = []

        #Stores the latest result for each algorithm
        #on the current environment
        self.current_comparison = {}

        #Identifies the environment being tested
        self.current_environment = None

        #Initialize SQLite database
        self.database_manager = DatabaseManager(database_path)

    def get_environment_signature(self, environment):
        #Capture obstacle positions
        obstacles = tuple(
            (row, col)
            for row in range(environment.rows)
            for col in range(environment.cols)
            if environment.get_cell(row, col).is_obstacle
        )

        #Capture movement costs
        movement_costs = tuple(
            (row, col, getattr(
                environment.get_cell(row, col),
                "movement_cost",
                1
            ))
            for row in range(environment.rows)
            for col in range(environment.cols)
            if getattr(
                environment.get_cell(row, col),
                "movement_cost",
                1
            ) != 1
        )

        return (
            environment.rows,
            environment.cols,
            environment.robot_start_position,
            environment.robot_end_position,
            obstacles,
            movement_costs
        )

    def record_result(self, algorithm_name, result, environment):
        #Identify current environment
        environment_signature = self.get_environment_signature(environment)

        #Start a new comparison if the environment changed
        if environment_signature != self.current_environment:
            self.current_comparison.clear()
            self.current_environment = environment_signature

        #Create simulation record
        record = {
            "algorithm": algorithm_name,
            "execution_time": result.execution_time,
            "nodes_explored": result.nodes_explored,
            "path_length": result.path_length,
            "total_cost": result.total_cost,
            "path_found": result.found
        }

        #Store in historical records
        self.historical_results.append(record)

        #Update latest result for this algorithm
        self.current_comparison[algorithm_name] = record

        #Save result to SQLite
        self.database_manager.save_result(
            record,
            environment_signature
        )

        return record

    def get_results(self):
        return self.historical_results

    def get_current_comparison(self):
        return list(self.current_comparison.values())

    def get_algorithm_results(self, algorithm_name):
        return [
            result for result in self.historical_results
            if result["algorithm"] == algorithm_name
        ]

    def get_saved_results(self):
        """Retrieve all simulation results from SQLite."""

        return self.database_manager.get_all_results()

    def get_saved_results_by_algorithm(self, algorithm_name):
        """Retrieve saved results for a specific algorithm."""

        return self.database_manager.get_results_by_algorithm(algorithm_name)


    def get_saved_results_by_environment_signature(self, environment_signature):
        """Retrieve saved results for a selected environment signature."""

        return self.database_manager.get_results_by_environment(environment_signature)
        

    def get_saved_results_by_algorithm_and_environment_signature( self, algorithm_name, environment_signature
        ):
        """Retrieve results matching both algorithm and environment."""

        return self.database_manager.get_results_by_algorithm_and_environment(
            algorithm_name,
            environment_signature
        )


    def clear_results(self):
        self.historical_results.clear()
        self.current_comparison.clear()
        self.current_environment = None

    def get_saved_results_by_environment(self, environment):
        """Retrieve saved results for a specific environment."""
        environment_signature = self.get_environment_signature(environment)

        return self.database_manager.get_results_by_environment(environment_signature)

    def get_saved_results_by_algorithm_and_environment(self, algorithm_name, environment):
        """Retrieve saved results for an algorithm and environment."""
        environment_signature = self.get_environment_signature(environment)

        return self.database_manager.get_results_by_algorithm_and_environment(algorithm_name, environment_signature)
            