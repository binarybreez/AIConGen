from fastapi import APIRouter, Depends
import httpx
from typing import Annotated
from app.service.pexel_service import PexelsService

router = APIRouter(prefix="/photos", tags=["Photos"])

# Shared Dependency for HTTP Client
async def get_pexels_service():
    async with httpx.AsyncClient() as client:
        yield PexelsService(client)

@router.get("/{photo_id}")
async def get_photo_endpoint(
    photo_id: int,
    service: Annotated[PexelsService, Depends(get_pexels_service)]
):
    return await service.get_photo(photo_id)
