"""
channels_config.py
Apne 4 channels ki details yahan set karo.
"channel_key" wahi naam hona chahiye jo auth.py mein token file naming ke
liye use hota hai — jab pehli baar us channel ke liye login karoge, isi
naam se token save hoga.
"""

CHANNELS = {
    "channel1": {
        "channel_key": "channel1",
        "niche": "e.g. tech reviews",   # AI ko context dene ke liye, apna niche likho
        "default_tags": ["tech", "review"],
        "category_id": "28",  # Science & Technology. Poori list Google se mil jayegi.
    },
    "channel2": {
        "channel_key": "channel2",
        "niche": "e.g. cooking recipes",
        "default_tags": ["recipe", "cooking"],
        "category_id": "26",  # Howto & Style
    },
    "channel3": {
        "channel_key": "channel3",
        "niche": "",
        "default_tags": [],
        "category_id": "22",  # People & Blogs
    },
    "channel4": {
        "channel_key": "channel4",
        "niche": "",
        "default_tags": [],
        "category_id": "22",
    },
}
