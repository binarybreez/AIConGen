import os
import time
import random
import base64
import replicate
from dotenv import load_dotenv
from elevenlabs import ElevenLabs, save


from app.lib.schemas import VoiceId

load_dotenv()
# Initialize Clients
eleven = ElevenLabs(api_key=os.getenv("XI_API_KEY"))

# Ensure static folder exists
STATIC_DIR = "static"
os.makedirs(STATIC_DIR, exist_ok=True)

VOICE_MAP = {
    VoiceId.NARRATOR: "nPczCjzI2devNBz1zQrb",  # Brian
    VoiceId.YOUNG_FEMALE: "6AUOG2nbfr0yFEeI0784",  # Rachel
    VoiceId.YOUNG_MALE: "Pcfg2Zc6kmNWQ9ji3J5F",  # Ethan
    VoiceId.ROBOT: "wyWA56cQNU2KqUW4eCsI",  # Clyde
}


def align_characters_to_words(alignment):
    """
    Converts ElevenLabs alignment object into word-level captions.
    Adapted to handle the SDK Object response (dot notation).
    """
    # Access attributes via dot notation, NOT dictionary keys
    characters = alignment.characters
    starts = alignment.character_start_times_seconds
    ends = alignment.character_end_times_seconds

    words = []
    current_word = ""
    word_start = None

    for i, char in enumerate(characters):
        if char == " ":
            # Space detected: End the current word
            if current_word:
                words.append(
                    {
                        "word": current_word,
                        "start": word_start,
                        "end": ends[i - 1],  # End time of the last character
                    }
                )
                current_word = ""
                word_start = None
        else:
            # Character detected: Add to current word
            if current_word == "":
                word_start = starts[i]  # Start time of the first character
            current_word += char

    # Handle the final word if the string doesn't end with a space
    if current_word:
        words.append({"word": current_word, "start": word_start, "end": ends[-1]})

    return words


def generate_audio_with_captions(
    text: str, scene_id: int, project_id: str, speaker: VoiceId
):
    """
    1. Generates Audio AND Timestamps from ElevenLabs.
    2. Decodes Base64 audio and saves to disk.
    3. Processes alignment data into Captions.
    Returns: (public_url, duration, captions_list)
    """
    filename = f"{project_id}_scene_{scene_id}.mp3"
    filepath = os.path.join(STATIC_DIR, filename)

    selected_voice_id = VOICE_MAP.get(speaker, VOICE_MAP[VoiceId.NARRATOR])

    print(
        f"🎤 [Scene {scene_id}] Calling ElevenLabs Turbo v2.5 with voice: {speaker.name} ({selected_voice_id})..."
    )

    # 1. API CALL
    response = eleven.text_to_speech.convert_with_timestamps(
        text=text, voice_id=selected_voice_id, model_id="eleven_turbo_v2_5"
    )

    # 2. SAVE AUDIO (Decode Base64)
    # FIX: Use dot notation (response.audio_base64) instead of dictionary syntax
    audio_bytes = base64.b64decode(response.audio_base_64)

    with open(filepath, "wb") as f:
        f.write(audio_bytes)

    # 3. PROCESS CAPTIONS
    # FIX: Pass the alignment object directly
    captions = align_characters_to_words(response.alignment)

    # 4. GET DURATION
    if captions:
        duration = captions[-1]["end"]
    else:
        duration = 0.0

    public_url = f"http://localhost:8000/static/{filename}"

    return public_url, duration, captions


def generate_video_clip(prompt: str, aspect_ratio: str):
    
    vid = [
        "https://videos.pexels.com/video-files/35426603/15010092_360_640_30fps.mp4",
        "https://videos.pexels.com/video-files/35070918/14855915_360_640_50fps.mp4",
        "https://videos.pexels.com/video-files/35457955/15022310_360_640_30fps.mp4",
        "https://videos.pexels.com/video-files/35037589/14842033_360_640_30fps.mp4",
    ]
    num = random.randint(0, 3)
    print(f"log from generate_video_clip() {prompt} {aspect_ratio} {num}")
    return vid[num]
