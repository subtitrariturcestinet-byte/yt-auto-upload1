"""
main.py
Usage:
    python main.py <video_path> <channel_name> [--publish]

Example:
    python main.py my_video.mp4 channel1
    python main.py my_video.mp4 channel1 --publish   # directly public karne ke liye

Ye script:
1. Video ka transcript banata hai
2. AI se title + description generate karta hai
3. Video se thumbnail banata hai
4. Sab kuch YouTube pe upload karta hai (default: private, review ke liye)
"""

import sys
import os

from auth import get_youtube_client
from content_generator import transcribe_video, generate_title_and_description
from thumbnail_generator import make_thumbnail
from uploader import upload_video
from channels_config import CHANNELS


def run(video_path: str, channel_name: str, publish: bool = False):
    if channel_name not in CHANNELS:
        print(f"'{channel_name}' channels_config.py mein nahi mila. Available: {list(CHANNELS.keys())}")
        return

    cfg = CHANNELS[channel_name]

    print("1/4: Video transcribe ho raha hai...")
    transcript = transcribe_video(video_path)

    print("2/4: AI se title/description generate ho raha hai...")
    content = generate_title_and_description(transcript, channel_niche=cfg["niche"])
    print(f"   Title: {content['title']}")

    print("3/4: Thumbnail ban raha hai...")
    thumb_path = os.path.splitext(video_path)[0] + "_thumb.jpg"
    make_thumbnail(video_path, content["title"], thumb_path)

    print("4/4: YouTube pe upload ho raha hai...")
    youtube = get_youtube_client(cfg["channel_key"])
    upload_video(
        youtube,
        video_path=video_path,
        title=content["title"],
        description=content["description"],
        tags=cfg["default_tags"],
        category_id=cfg["category_id"],
        privacy_status="public" if publish else "private",
        thumbnail_path=thumb_path,
    )

    print("\nDone! Agar 'private' rakha hai, YouTube Studio mein jaake check karke publish karo.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python main.py <video_path> <channel_name> [--publish]")
        sys.exit(1)

    video_path = sys.argv[1]
    channel_name = sys.argv[2]
    publish = "--publish" in sys.argv

    run(video_path, channel_name, publish)
