from fastapi import APIRouter, Depends

from local_slm_lab.api.main import get_ollama_client
from local_slm_lab.clients.ollama import OllamaClient
from local_slm_lab.services.model_registry import get_recommended_models

router = APIRouter(prefix="/models", tags=["models"])


@router.get("/recommended")
async def recommended_models() -> list[dict[str, str]]:
    return [model.model_dump() for model in get_recommended_models()]


@router.get("/local")
async def local_models(client: OllamaClient = Depends(get_ollama_client)) -> list[dict]:
    return await client.list_models()

