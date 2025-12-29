from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid

# Import the schemas we created earlier
from .lib.schemas import VideoManifest, Scene, VisualAsset, AspectRatio
from .service.prompt import generate_video_script
from app.service.worker import generate_video_pipeline
from app.service.status_score import get_job

app = FastAPI(title="AI Video Director")

# --- 1. CORS CONFIGURATION (CRITICAL for Next.js) ---
# Allow your Next.js app (running on localhost:3000) to talk to this API
origins = [
    "http://localhost:3000",
    "https://your-nextjs-app.vercel.app"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. REQUEST MODELS ---
class GenerateRequest(BaseModel):
    user_prompt: str
    aspect_ratio: AspectRatio = AspectRatio.PORTRAIT

# --- 3. ENDPOINTS ---

@app.get("/")
def health_check():
    return {"status": "Director Service is Online"}

@app.post("/generate-manifest", response_model=VideoManifest)
async def generate_video_manifest(request: GenerateRequest):
    """
    Step 1: Next.js calls this with a user prompt.
    Step 2: This function orchestrates LLM + TTS + Image Gen (Mocked for Phase 1).
    Step 3: Returns the JSON Manifest immediately for preview.
    """
    print(f"Received prompt: {request.user_prompt}")
    
    # --- TODO: Connect to AI Services (Phase 2) ---
    # For now, we return a valid Mock Manifest so your Frontend team can work.
    
    # MOCK DATA RETURN
    return VideoManifest(
        project_id="mock_123",
        aspect_ratio=request.aspect_ratio,
        scenes=[
            Scene(
                id=1,
                duration=4.0, # This would normally come from audio length
                audio_url="https://commondatastorage.googleapis.com/codeskulptor-assets/Epoq-Lepidoptera.ogg",
                visual=VisualAsset(
                    url="https://images.unsplash.com/photo-1596766324294-754e3894751f",
                    type="image",
                    animation="zoom_in"
                ),
                title_text=f"Topic: {request.user_prompt}", 
                captions=[]
            )
        ]
    )

@app.post("/generate-prompt")
async def generate_prompt(request:GenerateRequest):
    """
    Endpoint to generate detailed video script using LLM.
    This is a placeholder to show where LLM integration would occur.
    """
    return generate_video_script(request.user_prompt, request.aspect_ratio.value)

@app.post("/create-video")
async def create_video(request: CreateRequest, background_tasks: BackgroundTasks):
    # 1. Create a Job ID
    job_id = str(uuid.uuid4())
    
    # 2. Trigger the Async Worker in Background
    # This returns immediately, preventing timeout
    background_tasks.add_task(
        generate_video_pipeline, 
        job_id, 
        request.prompt, 
        request.aspect_ratio
    )
    
    # 3. Return ID to Frontend
    return {"job_id": job_id, "status": "processing"}

@app.get("/jobs/{job_id}")
async def check_job_status(job_id: str):
    # Frontend polls this every 2 seconds
    return get_job(job_id)