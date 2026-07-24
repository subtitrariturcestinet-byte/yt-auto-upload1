"""
video_generator.py
Har scene ke visual_prompt ko Grok Imagine Video API se 5-second clip mein
convert karta hai, aur clips ko local disk pe download karta hai.

Requires XAI_API_KEY environment variable
(console.x.ai se milegi — https://console.x.ai)
"""

import os
import time
import requests

XAI_API_KEY = os.environ.get("XAI_API_KEY")
BASE_URL = "https://api.x.ai/v1/videos/generations"


def generate_clip(visual_prompt: str, duration: int = 5, aspect_ratio: str = "16:9") -> str:
    """Ek scene ke liye Grok se video clip banata hai, return: local file path"""
    if not XAI_API_KEY:
        raise EnvironmentError("XAI_API_KEY environment variable set nahi hai.")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {XAI_API_KEY}",
    }
    payload = {
        "model": "grok-imagine-video",
        "prompt": visual_prompt,
        "duration": duration,
        "aspect_ratio": aspect_ratio,
        "resolution": "720p",
    }

    resp = requests.post(BASE_URL, headers=headers, json=payload)
    resp.raise_for_status()
    request_id = resp.json()["request_id"]

    # Poll until video ready
    status_url = f"https://api.x.ai/v1/videos/{request_id}"
    while True:
        result = requests.get(status_url, headers=headers).json()
        status = result.get("status")
        if status == "done":
            video_url = result["video"]["url"]
            break
        elif status in ("failed", "expired"):
            raise RuntimeError(f"Grok video generation failed: {result}")
        time.sleep(5)

    # Download clip
    os.makedirs("clips", exist_ok=True)
    local_path = os.path.join("clips", f"{request_id}.mp4")
    video_data = requests.get(video_url).content
    with open(local_path, "wb") as f:
        f.write(video_data)

    return local_path


def generate_all_clips(scenes: list) -> list:
    """scenes: list of {"visual_prompt":..., "narration":...}. Returns list of clip file paths in order."""
    clip_paths = []
    for i, scene in enumerate(scenes):
        print(f"  Scene {i+1}/{len(scenes)}: generating clip...")
        path = generate_clip(scene["visual_prompt"])
        clip_paths.append(path)
    return clip_paths
