import instructor

from local_slm_lab.clients.ollama import OllamaClient
from local_slm_lab.schemas.generation import (
    ContactCard,
    ContactExtractionRequest,
    GenerateRequest,
    GenerateResponse,
)


class GenerationService:
    def __init__(self, client: OllamaClient, ollama_base_url: str) -> None:
        self.client = client
        self.ollama_base_url = ollama_base_url.rstrip("/")

    async def generate(self, request: GenerateRequest) -> GenerateResponse:
        response = await self.client.generate(
            model=request.model,
            prompt=request.prompt,
            system=request.system,
            temperature=request.temperature,
        )
        eval_duration = response.get("eval_duration")
        eval_count = response.get("eval_count")
        tokens_per_second = None
        if eval_duration and eval_count:
            tokens_per_second = (eval_count / eval_duration) * 1_000_000_000

        return GenerateResponse(
            model=request.model,
            response=response.get("response", ""),
            total_duration_ns=response.get("total_duration"),
            eval_count=eval_count,
            eval_duration_ns=eval_duration,
            tokens_per_second=tokens_per_second,
        )

    async def extract_contact_card(self, request: ContactExtractionRequest) -> ContactCard:
        async_client = instructor.from_provider(
            f"ollama/{request.model}",
            async_client=True,
            base_url=f"{self.ollama_base_url}/v1",
            mode=instructor.Mode.JSON,
        )
        return await async_client.create(
            response_model=ContactCard,
            max_retries=request.max_retries,
            timeout=request.timeout_seconds,
            messages=[
                {
                    "role": "system",
                    "content": "Extract clean contact details. Do not invent missing fields.",
                },
                {
                    "role": "user",
                    "content": request.text,
                },
            ],
        )
