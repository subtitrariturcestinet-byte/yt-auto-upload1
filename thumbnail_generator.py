"""
thumbnail_generator.py
Video se ek sharp/bright frame nikal kar, us par title text overlay karke
thumbnail banata hai (1280x720, YouTube ka recommended size).
"""

import cv2
import numpy as np


def _frame_sharpness(frame) -> float:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(gray, cv2.CV_64F).var()


def extract_best_frame(video_path: str, sample_count: int = 15) -> np.ndarray:
    """Video se sabse sharp/clear frame chunta hai (blurry frames avoid karta hai)."""
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    best_frame = None
    best_score = -1

    for i in range(sample_count):
        # Shuru aur end ke 5% skip karo (intro/outro screens avoid karne ke liye)
        pos = int(total_frames * (0.05 + 0.9 * i / sample_count))
        cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
        ok, frame = cap.read()
        if not ok:
            continue
        score = _frame_sharpness(frame)
        if score > best_score:
            best_score = score
            best_frame = frame

    cap.release()
    if best_frame is None:
        raise ValueError("Video se koi frame nahi nikal saka.")
    return best_frame


def make_thumbnail(video_path: str, title_text: str, output_path: str):
    """Best frame nikal kar, resize karke, text overlay ke saath thumbnail save karta hai."""
    frame = extract_best_frame(video_path)
    frame = cv2.resize(frame, (1280, 720))

    # Neeche gradient-jaisa dark band, taake text readable ho
    overlay = frame.copy()
    band_height = 220
    cv2.rectangle(overlay, (0, 720 - band_height), (1280, 720), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.55, frame, 0.45, 0)

    # Title text wrap karke likhna
    words = title_text.upper().split()
    lines, current = [], ""
    for w in words:
        test = (current + " " + w).strip()
        if len(test) > 22:
            lines.append(current)
            current = w
        else:
            current = test
    if current:
        lines.append(current)
    lines = lines[:3]

    y = 720 - band_height + 70
    for line in lines:
        cv2.putText(
            frame, line, (40, y),
            cv2.FONT_HERSHEY_DUPLEX, 1.8, (255, 255, 255), 4, cv2.LINE_AA,
        )
        y += 65

    cv2.imwrite(output_path, frame)
    return output_path
