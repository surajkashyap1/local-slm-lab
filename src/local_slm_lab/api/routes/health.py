from fastapi import APIRouter, Depends
from httpx import HTTPError

from local_slm_lab.api.main import get_ollama_client
from local_slm_lab.clients.ollama import OllamaClient

router = APIRouter(tags=["health"])


@router.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ollama")
async def ollama_health(client: OllamaClient = Depends(get_ollama_client)) -> dict[str, str | bool]:
    try:
        return {"status": "ok", "ollama_reachable": await client.health()}
    except HTTPError:
        return {"status": "degraded", "ollama_reachable": False}
