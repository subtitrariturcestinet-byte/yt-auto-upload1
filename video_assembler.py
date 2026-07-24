"""
video_assembler.py
Saare 5-second clips ko ek video mein jodta hai, aur narration audio
overlay karta hai (background clip audio ko mute karke, sirf voiceover
rakhta hai — clips ka apna audio hata diya jata hai taake voice clear rahe).
"""

from moviepy.editor import VideoFileClip, concatenate_videoclips, AudioFileClip


def assemble_video(clip_paths: list, narration_audio_path: str, output_path: str) -> str:
    clips = [VideoFileClip(p).without_audio() for p in clip_paths]
    final_video = concatenate_videoclips(clips, method="compose")

    narration = AudioFileClip(narration_audio_path)

    # Agar audio video se thoda chota/bada hai to video duration ke hisaab se trim karo
    if narration.duration > final_video.duration:
        narration = narration.subclip(0, final_video.duration)

    final_video = final_video.set_audio(narration)
    final_video.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=24)

    for c in clips:
        c.close()

    return output_path
