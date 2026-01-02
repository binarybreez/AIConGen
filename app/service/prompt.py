import json
import os
from google import genai
from app.lib.schemas import VideoManifest, Scene, VisualAsset, AspectRatio
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """
You are a Video Director API. Output STRICT JSON.
You have a cast of voice actors:
- NARRATOR (Standard)
- YOUNG_FEMALE (Casual, 20s)
- YOUNG_MALE (Casual, 20s)
- ROBOT (Deep, Sarcastic)

For every scene:
1. Write the visual prompt for the video generator (Replicate).
2. Break the audio down into 'dialogue' lines.
4. for each scene, assign one id like scene_number: 1, 2, 3...
5. Assign the correct 'speaker_id' from the list above.
6. Strip all stage directions like '(Sighs)' from the 'text' field.
"""


def generate_video_script(topic: str, aspect_ratio: str) -> dict:
    # 1. Ask Gemini to generate the JSON structure
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",  # Use the stable model version
        contents=[
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=(
                            f"Create a video script about: {topic}. "
                            f"Aspect Ratio: {aspect_ratio}. "
                            "Determine the optimal number of scenes (3-6) to effectively tell this story."
                        )
                    )
                ],
            )
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json", system_instruction=SYSTEM_PROMPT
        ),
    )

    # 2. Parse the raw JSON
    # ERROR FIX: Gemini stores the result string in .text, not choices[0]...
    raw_content = response.text

    # Optional: Clean potential markdown code blocks if the model adds them (e.g. ``````)
    if raw_content.startswith("```json"):  # type: ignore
        raw_content = raw_content[7:]  # Slicing is safer than strip()

    # 2. Handle generic "```
    elif raw_content.startswith("```"):
        raw_content = raw_content[3:]

    # 3. Handle closing "```
    if raw_content.endswith("```"):
        raw_content = raw_content[:-3]

    # 4. Clean whitespace and parse
    script_data = json.loads(raw_content.strip())

    return script_data
