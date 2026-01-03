import asyncio

from pydantic import HttpUrl
from app.lib.schemas import VideoManifest, Scene, VisualAsset, AspectRatio, AssetType, VoiceId, AnimationStyle
from app.service.media_engine import (
    generate_audio_with_captions, 
    generate_video_clip, 
)
from app.service.status_score import update_job
from app.service.prompt import generate_video_script

async def process_single_scene(scene_data: dict, project_id: str, aspect_ratio: str):
    """
    The 'Worker' unit. 
    Executes Audio -> Video -> Captions in sequence for ONE scene.
    """
    scene_id = scene_data['scene_id']
    print(f"   [Scene {scene_id}] Starting processing...")
    
    # Defaults
    audio_url = None
    captions = []
    duration = 5.0 

    dialogue_list = scene_data.get('dialogue', [])

    # --- 1. AUDIO & CAPTIONS ---
    if dialogue_list and len(dialogue_list) > 0:
        text_to_speak = dialogue_list[0]['text']
        speaker_str = dialogue_list[0]['speaker_id']
        
        # Safe Enum conversion (Default to NARRATOR if invalid)
        try:
            speaker_enum = VoiceId[speaker_str]
        except KeyError:
            print(f"   [Scene {scene_id}] Warning: Unknown speaker '{speaker_str}', defaulting to NARRATOR.")
            speaker_enum = VoiceId.NARRATOR

        # Run in thread to prevent blocking the event loop
        # We add a small sleep inside the thread wrapper if needed, but 
        # since we are running sequentially in the main loop, we are safe.
        audio_url, duration, captions = await asyncio.to_thread(
            generate_audio_with_captions, 
            speaker=speaker_enum,
            text=text_to_speak, 
            scene_id=scene_id, 
            project_id=project_id
        )
        print(f"   [Scene {scene_id}] Audio & Captions done ({duration:.2f}s)")
    else:
        print(f"   [Scene {scene_id}] Silent Scene.")

    # --- 2. VIDEO GENERATION ---
    # Running this sequentially now to save resources/bandwidth
    video_url = await asyncio.to_thread(
        generate_video_clip,
        prompt=scene_data['visual_prompt'],
        aspect_ratio=aspect_ratio
    )
    
    # --- 3. RETURN RESULT ---
    return Scene(
        id=scene_id,
        duration=duration,
        audio_url=HttpUrl(audio_url) if audio_url else None,
        visual=VisualAsset(
            url=HttpUrl(video_url) if video_url else None,
            type=AssetType.VIDEO,
            animation=AnimationStyle.ZOOM_IN,
            prompt_used=scene_data['visual_prompt']
        ),
        captions=captions
    )

async def generate_video_pipeline(job_id: str, user_prompt: str, aspect_ratio: AspectRatio):
    """
    The Main Async Task called by FastAPI.
    Processes scenes SEQUENTIALLY to avoid 403 Rate Limits.
    """
    try:
        update_job(job_id, "generating_script", 10)
        
        # --- STEP 1: LLM DIRECTING ---
        print(f"🎬 [Job {job_id}] Director AI thinking...")
        
        # Ensure we await the blocking call properly
        script = await asyncio.to_thread(generate_video_script, user_prompt, aspect_ratio.value)
        
        update_job(job_id, "processing_scenes", 20)

        # --- STEP 2: SEQUENTIAL ASSET GENERATION ---
        print(f"⚡ [Job {job_id}] Processing {len(script)} scenes SEQUENTIALLY...")
        
        final_scenes = []
        total_scenes = len(script)
        
        for index, scene_data in enumerate(script):
            # 1. Update Progress Bar (20% -> 90%)
            # Logic: Base 20% + (Scene Index / Total Scenes * 70%)
            progress = 20 + int(((index) / total_scenes) * 70)
            update_job(job_id, "processing_scenes", progress)
            
            # 2. Process ONE scene and WAIT for it to finish
            scene_result = await process_single_scene(scene_data, job_id, aspect_ratio)
            final_scenes.append(scene_result)
            
            # 3. Rate Limit Buffer (Sleep 1s between scenes)
            await asyncio.sleep(1.0)
        
        # Sort just in case (though loop preserves order)
        final_scenes.sort(key=lambda s: s.id)

        # --- STEP 3: MANIFEST ASSEMBLY ---
        manifest = VideoManifest(
            project_id=job_id,
            aspect_ratio=aspect_ratio,
            scenes=final_scenes
        )

        print(f"✅ [Job {job_id}] Finished!")
        update_job(job_id, "completed", 100, result=manifest.dict())

    except Exception as e:
        import traceback
        traceback.print_exc() # Print full error to console for debugging
        print(f"❌ [Job {job_id}] Error: {str(e)}")
        update_job(job_id, "failed", 0, error=str(e))