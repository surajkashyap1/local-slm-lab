from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class BenchmarkTask(BaseModel):
    id: str
    title: str
    evaluation_type: str
    prompt: str
    expected_text: str | None = None
    expected_keywords: list[str] | None = None
    expected_fields: dict[str, str] | None = None
    json_schema: dict[str, Any] | None = None


class BenchmarkSuite(BaseModel):
    suite_name: str
    description: str
    tasks: list[BenchmarkTask]


class BenchmarkRunRequest(BaseModel):
    models: list[str] = Field(..., min_length=1)
    suite_path: str | None = None


class BenchmarkResultRow(BaseModel):
    run_id: str
    model: str
    task_id: str
    title: str
    evaluation_type: str
    response: str
    quality_score: float
    load_duration_ns: int | None = None
    prompt_eval_count: int | None = None
    prompt_eval_duration_ns: int | None = None
    total_duration_ns: int | None = None
    eval_count: int | None = None
    eval_duration_ns: int | None = None
    tokens_per_second: float | None = None
    created_at: datetime


class BenchmarkRunSummary(BaseModel):
    run_id: str
    suite_name: str
    models: list[str]
    created_at: datetime
    result_count: int
    average_quality_score: float | None = None


class BenchmarkRunResponse(BaseModel):
    run: BenchmarkRunSummary
    results: list[BenchmarkResultRow]
