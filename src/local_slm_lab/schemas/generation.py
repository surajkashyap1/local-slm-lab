from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    model: str = Field(..., description="Ollama model tag, for example qwen2.5:3b")
    prompt: str
    temperature: float = 0.2
    system: str | None = None


class GenerateResponse(BaseModel):
    model: str
    response: str
    total_duration_ns: int | None = None
    eval_count: int | None = None
    eval_duration_ns: int | None = None
    tokens_per_second: float | None = None


class ContactCard(BaseModel):
    full_name: str
    email: str
    company: str | None = None
    city: str | None = None
    summary: str


class ContactExtractionRequest(BaseModel):
    model: str = Field(..., description="Ollama model tag used for extraction")
    text: str
    max_retries: int = 2
    timeout_seconds: float = 20.0

