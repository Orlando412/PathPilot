import sqlite3
import json

class DatabaseManager:

    def __init__(self, database_path="pathpilot_analytics.db"):
        self.database_path = database_path
        self.create_table()

    def create_table(self):
        with sqlite3.connect(self.database_path) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS simulation_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    algorithm TEXT NOT NULL,
                    execution_time REAL NOT NULL,
                    nodes_explored INTEGER NOT NULL,
                    path_length INTEGER NOT NULL,
                    total_cost REAL,
                    path_found BOOLEAN NOT NULL,
                    environment_signature TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def save_result(self, record, environment_signature):
        signature_json = json.dumps(environment_signature)

        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute("""
                INSERT INTO simulation_results (
                    algorithm,
                    execution_time,
                    nodes_explored,
                    path_length,
                    total_cost,
                    path_found,
                    environment_signature
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                record["algorithm"],
                record["execution_time"],
                record["nodes_explored"],
                record["path_length"],
                record["total_cost"],
                bool(record["path_found"]),
                signature_json
            ))

            return cursor.lastrowid

    def get_all_results(self):
        with sqlite3.connect(self.database_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT * FROM simulation_results
                ORDER BY id
            """).fetchall()

            results = [dict(row) for row in rows]

            for result in results:
                result["path_found"] = bool(result["path_found"])
                result["environment_signature"] = json.loads(
                    result["environment_signature"]
                )

            return results

    def get_results_by_algorithm(self, algorithm):
        with sqlite3.connect(self.database_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT * FROM simulation_results
                WHERE algorithm = ?
                ORDER BY id
            """, (algorithm,)).fetchall()

            results = [dict(row) for row in rows]

            for result in results:
                result["path_found"] = bool(result["path_found"])
                result["environment_signature"] = json.loads(
                    result["environment_signature"]
                )

            return results

    def get_results_by_environment(self, environment_signature):
        signature_json = json.dumps(environment_signature)

        with sqlite3.connect(self.database_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT * FROM simulation_results
                WHERE environment_signature = ?
                ORDER BY id
            """, (signature_json,)).fetchall()

            results = [dict(row) for row in rows]

            for result in results:
                result["path_found"] = bool(result["path_found"])
                result["environment_signature"] = json.loads(
                    result["environment_signature"]
                )

            return results

    def get_results_by_algorithm_and_environment(self, algorithm, environment_signature):
        """Retrieve results matching both algorithm and environment."""

        signature_json = json.dumps(environment_signature)

        with sqlite3.connect(self.database_path) as connection:
            connection.row_factory = sqlite3.Row

            rows = connection.execute("""
                SELECT * FROM simulation_results
                WHERE algorithm = ?
                AND environment_signature = ?
                ORDER BY id
            """, (algorithm, signature_json)).fetchall()

            results = [dict(row) for row in rows]

            for result in results:
                result["path_found"] = bool(result["path_found"])
                result["environment_signature"] = json.loads(
                    result["environment_signature"]
                )

            return results

    def clear_results(self):
        with sqlite3.connect(self.database_path) as connection:
            connection.execute("DELETE FROM simulation_results")