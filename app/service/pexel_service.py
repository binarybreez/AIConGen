import os
import httpx
from fastapi import HTTPException, status
from dotenv import load_dotenv

load_dotenv()
class PexelsService:
    BASE_URL_PHOTOS = "https://api.pexels.com/v1"
    BASE_URL_VIDEOS = "https://api.pexels.com/videos"

    def __init__(self, client: httpx.AsyncClient):
        self.client = client
        self.headers = {"Authorization": os.getenv("PEXEL_KEY")}

    async def get_photo(self, photo_id: int) -> dict:
        url = f"{self.BASE_URL_PHOTOS}/photos/{photo_id}"
        response = await self.client.get(url, headers=self.headers)
        
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Photo not found")
        
        response.raise_for_status()
        return response.json()

    async def get_video(self, video_id: int) -> dict:
        url = f"{self.BASE_URL_VIDEOS}/videos/{video_id}"
        response = await self.client.get(url, headers=self.headers)

        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Video not found")

        response.raise_for_status()
        return response.json()
