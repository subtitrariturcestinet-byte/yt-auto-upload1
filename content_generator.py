"""
content_generator.py
Video ka transcript nikal kar AI se title + description generate karta hai.
"""

import json
import os
import whisper
from anthropic import Anthropic

_whisper_model = None


def transcribe_video(video_path: str) -> str:
    """Video ka audio transcribe karke text return karta hai."""
    global _whisper_model
    if _whisper_model is None:
        # "base" model chota aur fast hai; behtar accuracy ke liye "small" ya "medium" use karo
        _whisper_model = whisper.load_model("base")

    result = _whisper_model.transcribe(video_path)
    return result["text"]


def generate_title_and_description(transcript: str, channel_niche: str = "") -> dict:
    """
    Transcript ke basis pe AI se YouTube title aur description generate karta hai.
    Requires ANTHROPIC_API_KEY environment variable.
    """
    client = Anthropic()  # reads ANTHROPIC_API_KEY from env automatically

    prompt = f"""Neeche ek YouTube video ka transcript diya hai. Iske basis par ek
achha, click-worthy (lekin clickbait-y nahi) YouTube title aur ek detailed
description likho.

Channel niche/topic: {channel_niche or "general"}

Transcript:
{transcript[:6000]}

Sirf is exact JSON format mein jawab do, kuch aur text mat likho:
{{
  "title": "...",
  "description": "..."
}}

Rules:
- Title 100 characters se kam ho
- Description mein 2-3 paragraphs + relevant hashtags (3-5) ho
- Description ke end mein koi generic call-to-action line bhi ho
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )

    text = response.content[0].text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)
