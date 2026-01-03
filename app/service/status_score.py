# backend/app/services/status_store.py
from typing import Dict, Any

# A global dictionary to hold job status
# Structure: { "job_id": { "status": "processing", "progress": 0, "result": None, "error": None } }
JOBS: Dict[str, Dict[str, Any]] = {}

def update_job(job_id: str, status: str, progress: int = 0, result: Any = None, error: str|None = None):
    JOBS[job_id] = {
        "status": status,
        "progress": progress,
        "result": result,
        "error": error
    }

def get_job(job_id: str):
    return JOBS.get(job_id, {"status": "not_found"})