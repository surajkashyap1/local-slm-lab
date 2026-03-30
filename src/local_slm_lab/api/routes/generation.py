from fastapi import APIRouter, Depends

from local_slm_lab.api.main import get_generation_service
from local_slm_lab.schemas.generation import (
    ContactCard,
    ContactExtractionRequest,
    GenerateRequest,
    GenerateResponse,
)
from local_slm_lab.services.generation_service import GenerationService

router = APIRouter(tags=["generation"])


@router.post("/generate", response_model=GenerateResponse)
async def generate(
    request: GenerateRequest,
    service: GenerationService = Depends(get_generation_service),
) -> GenerateResponse:
    return await service.generate(request)


@router.post("/extract/contact-card", response_model=ContactCard)
async def extract_contact_card(
    request: ContactExtractionRequest,
    service: GenerationService = Depends(get_generation_service),
) -> ContactCard:
    return await service.extract_contact_card(request)

