import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import yaml

from local_slm_lab.clients.ollama import OllamaClient
from local_slm_lab.schemas.benchmark import (
    BenchmarkResultRow,
    BenchmarkRunRequest,
    BenchmarkRunResponse,
    BenchmarkRunSummary,
    BenchmarkSuite,
    BenchmarkTask,
)
from local_slm_lab.services.storage import BenchmarkStorage


class BenchmarkService:
    def __init__(self, client: OllamaClient, storage: BenchmarkStorage, suite_path: Path) -> None:
        self.client = client
        self.storage = storage
        self.suite_path = suite_path

    def load_suite(self, suite_path: str | None = None) -> BenchmarkSuite:
        path = Path(suite_path) if suite_path else self.suite_path
        with path.open("r", encoding="utf-8") as handle:
            payload = yaml.safe_load(handle)
        return BenchmarkSuite(**payload)

    async def run(self, request: BenchmarkRunRequest) -> BenchmarkRunResponse:
        suite = self.load_suite(request.suite_path)
        run_id = str(uuid4())
        created_at = datetime.now(timezone.utc)
        results: list[BenchmarkResultRow] = []

        for model in request.models:
            for task in suite.tasks:
                response_payload = await self.client.generate(
                    model=model,
                    prompt=task.prompt,
                    response_format=task.json_schema if task.json_schema else None,
                )
                response_text = response_payload.get("response", "")
                quality_score = self._score_task(task, response_text)
                eval_duration = response_payload.get("eval_duration")
                eval_count = response_payload.get("eval_count")
                tokens_per_second = None
                if eval_duration and eval_count:
                    tokens_per_second = (eval_count / eval_duration) * 1_000_000_000

                results.append(
                    BenchmarkResultRow(
                        run_id=run_id,
                        model=model,
                        task_id=task.id,
                        title=task.title,
                        evaluation_type=task.evaluation_type,
                        response=response_text,
                        quality_score=quality_score,
                        load_duration_ns=response_payload.get("load_duration"),
                        prompt_eval_count=response_payload.get("prompt_eval_count"),
                        prompt_eval_duration_ns=response_payload.get("prompt_eval_duration"),
                        total_duration_ns=response_payload.get("total_duration"),
                        eval_count=eval_count,
                        eval_duration_ns=eval_duration,
                        tokens_per_second=tokens_per_second,
                        created_at=created_at,
                    )
                )

        average_quality = None
        if results:
            average_quality = sum(row.quality_score for row in results) / len(results)

        summary = BenchmarkRunSummary(
            run_id=run_id,
            suite_name=suite.suite_name,
            models=request.models,
            created_at=created_at,
            result_count=len(results),
            average_quality_score=average_quality,
        )
        self.storage.save_run(summary, results)
        return BenchmarkRunResponse(run=summary, results=results)

    def list_runs(self) -> list[BenchmarkRunSummary]:
        return self.storage.list_runs()

    def get_run(self, run_id: str) -> BenchmarkRunResponse:
        summary = self.storage.get_run_summary(run_id)
        results = self.storage.get_results(run_id)
        return BenchmarkRunResponse(run=summary, results=results)

    def get_run_results(self, run_id: str) -> list[BenchmarkResultRow]:
        return self.storage.get_results(run_id)

    def _score_task(self, task: BenchmarkTask, response_text: str) -> float:
        normalized = response_text.strip().lower()

        if task.evaluation_type == "exact_match" and task.expected_text:
            return 1.0 if normalized == task.expected_text.strip().lower() else 0.0

        if task.evaluation_type == "keyword_coverage" and task.expected_keywords:
            hits = sum(1 for keyword in task.expected_keywords if keyword.lower() in normalized)
            return hits / len(task.expected_keywords)

        if task.evaluation_type == "json_field_match" and task.expected_fields:
            try:
                payload = json.loads(response_text)
            except json.JSONDecodeError:
                return 0.0
            hits = 0
            for key, expected_value in task.expected_fields.items():
                actual_value = str(payload.get(key, "")).strip().lower()
                if actual_value == expected_value.strip().lower():
                    hits += 1
            return hits / len(task.expected_fields)

        return 0.0
