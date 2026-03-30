from fastapi import FastAPI

from local_slm_lab.clients.ollama import OllamaClient
from local_slm_lab.core.config import get_settings
from local_slm_lab.services.benchmark_service import BenchmarkService
from local_slm_lab.services.generation_service import GenerationService
from local_slm_lab.services.storage import BenchmarkStorage


settings = get_settings()
app = FastAPI(title=settings.app_name)


@app.get("/")
async def root() -> dict[str, object]:
    return {
        "app": settings.app_name,
        "docs": "/docs",
        "health": "/health",
        "ollama_base_url": settings.ollama_base_url,
        "default_models": settings.default_model_list,
    }


def get_ollama_client() -> OllamaClient:
    return OllamaClient(base_url=settings.ollama_base_url)


def get_generation_service() -> GenerationService:
    return GenerationService(
        client=get_ollama_client(),
        ollama_base_url=settings.ollama_base_url,
    )


def get_benchmark_service() -> BenchmarkService:
    storage = BenchmarkStorage(settings.results_db)
    return BenchmarkService(
        client=get_ollama_client(),
        storage=storage,
        suite_path=settings.benchmark_suite_path,
    )


from local_slm_lab.api.routes.benchmark import router as benchmark_router  # noqa: E402
from local_slm_lab.api.routes.generation import router as generation_router  # noqa: E402
from local_slm_lab.api.routes.health import router as health_router  # noqa: E402
from local_slm_lab.api.routes.models import router as models_router  # noqa: E402


app.include_router(health_router)
app.include_router(models_router)
app.include_router(generation_router)
app.include_router(benchmark_router)
