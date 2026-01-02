import uuid
import os
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from fastapi import FastAPI, BackgroundTasks, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Import the schemas we created earlier
from .service.worker import generate_video_pipeline
from .service.status_score import get_job
from .lib.schemas import Scene, VisualAsset, AspectRatio
from .api import photo, video, generate


load_dotenv()
app = FastAPI(title="AI Video Director")


# --- 1. CORS CONFIGURATION ---
origins = ["http://localhost:3000", "https://your-nextjs-app.vercel.app"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static", exist_ok=True) 
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- 2. REQUEST MODELS ---
class GenerateRequest(BaseModel):
    user_prompt: str
    aspect_ratio: AspectRatio = AspectRatio.PORTRAIT


# --- 3. ENDPOINTS ---

app.include_router(photo.router)
app.include_router(video.router)
app.include_router(generate.router)


@app.get("/")
def health_check():
    return {"status": "Director Service is Online"}



@app.post("/create-video")
async def create_video(request: GenerateRequest, background_tasks: BackgroundTasks):
    # 1. Create a Job ID
    job_id = str(uuid.uuid4())

    # 2. Trigger the Async Worker in Background
    # This returns immediately, preventing timeout
    background_tasks.add_task(
        generate_video_pipeline, job_id, request.user_prompt, request.aspect_ratio
    )

    # 3. Return ID to Frontend
    return {"job_id": job_id, "status": "processing"}


@app.get("/jobs/{job_id}")
async def check_job_status(job_id: str):
    # Frontend polls this every 2 seconds
    return get_job(job_id)
