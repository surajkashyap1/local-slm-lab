from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from local_slm_lab.schemas.benchmark import BenchmarkResultRow, BenchmarkRunSummary


class BenchmarkStorage:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS benchmark_runs (
                    run_id TEXT PRIMARY KEY,
                    suite_name TEXT NOT NULL,
                    models_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    result_count INTEGER NOT NULL,
                    average_quality_score REAL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS benchmark_results (
                    run_id TEXT NOT NULL,
                    model TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    evaluation_type TEXT NOT NULL,
                    response TEXT NOT NULL,
                    quality_score REAL NOT NULL,
                    load_duration_ns INTEGER,
                    prompt_eval_count INTEGER,
                    prompt_eval_duration_ns INTEGER,
                    total_duration_ns INTEGER,
                    eval_count INTEGER,
                    eval_duration_ns INTEGER,
                    tokens_per_second REAL,
                    created_at TEXT NOT NULL
                )
                """
            )
            self._ensure_column(connection, "benchmark_results", "load_duration_ns", "INTEGER")
            self._ensure_column(connection, "benchmark_results", "prompt_eval_count", "INTEGER")
            self._ensure_column(connection, "benchmark_results", "prompt_eval_duration_ns", "INTEGER")

    def _ensure_column(self, connection: sqlite3.Connection, table_name: str, column_name: str, column_type: str) -> None:
        existing_columns = {
            row["name"]
            for row in connection.execute(f"PRAGMA table_info({table_name})").fetchall()
        }
        if column_name not in existing_columns:
            connection.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")

    def save_run(self, summary: BenchmarkRunSummary, results: list[BenchmarkResultRow]) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO benchmark_runs
                (run_id, suite_name, models_json, created_at, result_count, average_quality_score)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    summary.run_id,
                    summary.suite_name,
                    json.dumps(summary.models),
                    summary.created_at.isoformat(),
                    summary.result_count,
                    summary.average_quality_score,
                ),
            )
            connection.executemany(
                """
                INSERT INTO benchmark_results
                (run_id, model, task_id, title, evaluation_type, response, quality_score,
                 load_duration_ns, prompt_eval_count, prompt_eval_duration_ns,
                 total_duration_ns, eval_count, eval_duration_ns, tokens_per_second, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        row.run_id,
                        row.model,
                        row.task_id,
                        row.title,
                        row.evaluation_type,
                        row.response,
                        row.quality_score,
                        row.load_duration_ns,
                        row.prompt_eval_count,
                        row.prompt_eval_duration_ns,
                        row.total_duration_ns,
                        row.eval_count,
                        row.eval_duration_ns,
                        row.tokens_per_second,
                        row.created_at.isoformat(),
                    )
                    for row in results
                ],
            )

    def list_runs(self) -> list[BenchmarkRunSummary]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT run_id, suite_name, models_json, created_at, result_count, average_quality_score
                FROM benchmark_runs
                ORDER BY created_at DESC
                """
            ).fetchall()

        return [
            BenchmarkRunSummary(
                run_id=row["run_id"],
                suite_name=row["suite_name"],
                models=json.loads(row["models_json"]),
                created_at=row["created_at"],
                result_count=row["result_count"],
                average_quality_score=row["average_quality_score"],
            )
            for row in rows
        ]

    def get_results(self, run_id: str) -> list[BenchmarkResultRow]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT run_id, model, task_id, title, evaluation_type, response, quality_score,
                       load_duration_ns, prompt_eval_count, prompt_eval_duration_ns,
                       total_duration_ns, eval_count, eval_duration_ns, tokens_per_second, created_at
                FROM benchmark_results
                WHERE run_id = ?
                ORDER BY model, task_id
                """,
                (run_id,),
            ).fetchall()

        return [BenchmarkResultRow(**dict(row)) for row in rows]

    def get_run_summary(self, run_id: str) -> BenchmarkRunSummary:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT run_id, suite_name, models_json, created_at, result_count, average_quality_score
                FROM benchmark_runs
                WHERE run_id = ?
                """,
                (run_id,),
            ).fetchone()

        if row is None:
            raise ValueError(f"Unknown run_id: {run_id}")

        return BenchmarkRunSummary(
            run_id=row["run_id"],
            suite_name=row["suite_name"],
            models=json.loads(row["models_json"]),
            created_at=row["created_at"],
            result_count=row["result_count"],
            average_quality_score=row["average_quality_score"],
        )
