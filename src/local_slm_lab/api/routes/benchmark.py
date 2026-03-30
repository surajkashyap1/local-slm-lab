from fastapi import APIRouter, Depends

from local_slm_lab.api.main import get_benchmark_service
from local_slm_lab.schemas.benchmark import BenchmarkRunRequest, BenchmarkRunResponse, BenchmarkRunSummary
from local_slm_lab.services.benchmark_service import BenchmarkService

router = APIRouter(prefix="/benchmark", tags=["benchmark"])


@router.post("/run", response_model=BenchmarkRunResponse)
async def run_benchmark(
    request: BenchmarkRunRequest,
    service: BenchmarkService = Depends(get_benchmark_service),
) -> BenchmarkRunResponse:
    return await service.run(request)


@router.get("/runs", response_model=list[BenchmarkRunSummary])
async def list_runs(service: BenchmarkService = Depends(get_benchmark_service)) -> list[BenchmarkRunSummary]:
    return service.list_runs()

