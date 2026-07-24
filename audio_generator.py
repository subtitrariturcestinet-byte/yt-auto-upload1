"""
audio_generator.py
Free gTTS (Google Text-to-Speech) se narration text ka audio banata hai.
"""

import os
from gtts import gTTS
from pydub import AudioSegment


def generate_narration_audio(scenes: list, output_path: str, lang: str = "hi") -> str:
    """
    Har scene ki narration ko alag audio mein convert karke, sab ko jodta hai.
    lang: "hi" (Hindi/Urdu jaisi awaaz ke liye) ya "en" (English)
    Returns: output_path
    """
    os.makedirs("audio_parts", exist_ok=True)
    combined = AudioSegment.empty()

    for i, scene in enumerate(scenes):
        part_path = os.path.join("audio_parts", f"part_{i}.mp3")
        tts = gTTS(text=scene["narration"], lang=lang)
        tts.save(part_path)

        segment = AudioSegment.from_mp3(part_path)
        # Har scene 5 second ki hai — agar narration chota hai to silence se pad karo,
        # agar zyada lamba hai to thoda trim karo taake video ke sath sync rahe
        target_ms = 5000
        if len(segment) < target_ms:
            segment = segment + AudioSegment.silent(duration=target_ms - len(segment))
        else:
            segment = segment[:target_ms]

        combined += segment

    combined.export(output_path, format="mp3")
    return output_path
