from fastapi import APIRouter, Depends
import httpx
from typing import Annotated
from app.service.pexel_service import PexelsService

router = APIRouter(prefix="/videos", tags=["Videos"])

# You can duplicate the dependency or move it to a shared `dependencies.py` file
async def get_pexels_service():
    async with httpx.AsyncClient() as client:
        yield PexelsService(client)

@router.get("/{video_id}")
async def get_video_endpoint(
    video_id: int,
    service: Annotated[PexelsService, Depends(get_pexels_service)]
):
    data = await service.get_video(video_id)
    
    # Optional logic (like finding best quality) can stay here or move to Service
    return data
