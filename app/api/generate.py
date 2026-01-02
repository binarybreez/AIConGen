from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.lib.schemas import AspectRatio

from app.service.prompt import generate_video_script

router = APIRouter(prefix="/generate", tags=["Generate"])

class GenerateRequest(BaseModel):
    user_prompt: str
    aspect_ratio: AspectRatio = AspectRatio.PORTRAIT

@router.post("/")
async def get_generated_prompt(request: GenerateRequest):
  return generate_video_script(request.user_prompt, request.aspect_ratio.value)