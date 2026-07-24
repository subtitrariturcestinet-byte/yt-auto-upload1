"""
config_manager.py
API keys ko local ".env" file mein save/load karta hai taake baar baar
terminal mein set na karne padein.
"""

import os
import paths

ENV_FILE = paths.path(".env")


def load_env():
    """.env file se saari keys environment mein load karta hai (agar file hai)."""
    if not os.path.exists(ENV_FILE):
        return
    with open(ENV_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ[key.strip()] = value.strip()


def save_key(key: str, value: str):
    """Ek key ko .env file mein save karta hai (existing keys ko preserve karke)."""
    lines = []
    found = False
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r") as f:
            for line in f:
                if line.strip().startswith(f"{key}="):
                    lines.append(f"{key}={value}\n")
                    found = True
                else:
                    lines.append(line)
    if not found:
        lines.append(f"{key}={value}\n")

    with open(ENV_FILE, "w") as f:
        f.writelines(lines)

    os.environ[key] = value


def get_key(key: str) -> str:
    return os.environ.get(key, "")
