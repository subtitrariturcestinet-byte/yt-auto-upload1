"""
generate_and_upload.py
Usage:
    python generate_and_upload.py channel1 --publish

Text file "script.txt" (isi folder mein) se poori video banayega:
1. Text ko scenes mein todega (AI)
2. Har scene Grok se 5-sec video clip banayega
3. Sab clips combine karega
4. gTTS se narration audio generate karke overlay karega
5. Thumbnail banayega
6. YouTube pe upload karega

Text kahan se aayega: isi folder mein "script.txt" file banao, jo bhi
video ka topic/script chahte ho wo likh do (Roman Urdu/Hindi ya jo bhi
zaban).
"""

import sys
import os

from scene_planner import plan_scenes
from video_generator import generate_all_clips
from audio_generator import generate_narration_audio
from video_assembler import assemble_video
from thumbnail_generator import make_thumbnail
from auth import get_youtube_client
from uploader import upload_video
from channels_config import CHANNELS
from anthropic import Anthropic


def generate_title_description_from_scenes(scenes: list, niche: str) -> dict:
    """Scenes ki narration jodkar, us se AI title+description banata hai."""
    import json
    full_narration = " ".join(s["narration"] for s in scenes)
    client = Anthropic()
    prompt = f"""Neeche ek video ka poora narration/script hai. Iske basis
par YouTube title aur description banao.

Niche: {niche}
Script: {full_narration[:6000]}

Sirf JSON format mein jawab do:
{{"title": "...", "description": "..."}}
"""
    resp = client.messages.create(
        model="claude-sonnet-4-6", max_tokens=800,
        messages=[{"role": "user", "content": prompt}],
    )
    text = resp.content[0].text.strip().replace("```json", "").replace("```", "").strip()
    return json.loads(text)


def run(channel_name: str, script_file: str = "script.txt", publish: bool = False):
    if channel_name not in CHANNELS:
        print(f"'{channel_name}' channels_config.py mein nahi mila.")
        return

    cfg = CHANNELS[channel_name]

    if not os.path.exists(script_file):
        print(f"'{script_file}' nahi mila. Is file mein apna video ka text likho.")
        return

    with open(script_file, "r", encoding="utf-8") as f:
        user_text = f.read()

    print("1/6: Text ko scenes mein toda ja raha hai...")
    scenes = plan_scenes(user_text, style_hint=cfg["niche"])
    print(f"   Total scenes: {len(scenes)} (~{len(scenes) * 5} seconds video)")

    print("2/6: Grok se video clips generate ho rahe hain (ismein time lagega)...")
    clip_paths = generate_all_clips(scenes)

    print("3/6: Narration audio (gTTS) generate ho raha hai...")
    audio_path = "narration.mp3"
    generate_narration_audio(scenes, audio_path)

    print("4/6: Clips combine ho rahe hain aur audio overlay ho raha hai...")
    final_video_path = "final_video.mp4"
    assemble_video(clip_paths, audio_path, final_video_path)

    print("5/6: Title/description/thumbnail generate ho rahe hain...")
    content = generate_title_description_from_scenes(scenes, cfg["niche"])
    thumb_path = "final_video_thumb.jpg"
    make_thumbnail(final_video_path, content["title"], thumb_path)
    print(f"   Title: {content['title']}")

    print("6/6: YouTube pe upload ho raha hai...")
    youtube = get_youtube_client(cfg["channel_key"])
    upload_video(
        youtube,
        video_path=final_video_path,
        title=content["title"],
        description=content["description"],
        tags=cfg["default_tags"],
        category_id=cfg["category_id"],
        privacy_status="public" if publish else "private",
        thumbnail_path=thumb_path,
    )

    print("\nDone! Video ready hai. 'private' hai to YouTube Studio se check karke publish karo.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_and_upload.py <channel_name> [script_file] [--publish]")
        sys.exit(1)

    channel_name = sys.argv[1]
    script_file = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "script.txt"
    publish = "--publish" in sys.argv

    run(channel_name, script_file, publish)
