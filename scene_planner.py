"""
scene_planner.py
User ke diye hue text ko multiple 5-second "scenes" mein todta hai.
Har scene ke 2 parts hain:
  - visual_prompt: Grok Imagine Video ko dene wala prompt (scene kaisi dikhegi)
  - narration: is scene ke dauran bola jaane wala text (voiceover ke liye)
"""

import json
from anthropic import Anthropic


def plan_scenes(user_text: str, style_hint: str = "") -> list:
    """
    Returns a list of dicts: [{"visual_prompt": "...", "narration": "..."}, ...]
    Har scene lagbhag 5 second ki video banegi.
    """
    client = Anthropic()

    prompt = f"""Neeche user ka diya hua topic/script hai. Ise 5-second video
scenes mein todo — jitni zaroorat ho utne scenes (ek 2-3 minute video ke
liye typically 25-35 scenes chahiye, lekin content ki length ke hisaab se
khud decide karo).

Style/niche: {style_hint or "general"}

User ka text:
{user_text}

Har scene ke liye do cheezein do:
1. "visual_prompt": ek detailed, cinematic English prompt jo AI video
   generator (Grok Imagine) ko denge — scene mein kya dikhega, camera angle,
   mood, lighting waghera. Har scene visually thoda different ho taake video
   monotonous na lage.
2. "narration": is scene ke dauran bola jaane wala narration text (Roman
   Urdu/Hindi ya jo bhi language user ke text mein hai, wahi rakho). Har
   narration line lagbhag 12-15 words ki ho (5 second mein utna hi bola ja
   sakta hai).

Sirf is exact JSON format mein jawab do, kuch aur text mat likho:
{{
  "scenes": [
    {{"visual_prompt": "...", "narration": "..."}},
    {{"visual_prompt": "...", "narration": "..."}}
  ]
}}
"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )

    text = response.content[0].text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    data = json.loads(text)
    return data["scenes"]
