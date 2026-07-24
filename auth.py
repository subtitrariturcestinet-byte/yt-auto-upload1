"""
auth.py
Handles OAuth login for each of your YouTube channels.

The FIRST time you run this for a channel, it opens a browser window,
you log in with that channel's Google account, and grant permission.
A token file (e.g. tokens/channel1_token.json) is saved so you don't
have to log in again next time.
"""

import os
import paths
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
]

CLIENT_SECRET_FILE = paths.path("client_secret.json")   # downloaded from Google Cloud Console
TOKEN_DIR = paths.path("tokens")


def get_youtube_client(channel_key: str):
    """
    channel_key: a short name you choose per channel, e.g. "channel1",
    "channel2", "channel3", "channel4". Each gets its own token file,
    so each can be logged into a different Google account/channel.
    """
    os.makedirs(TOKEN_DIR, exist_ok=True)
    token_path = os.path.join(TOKEN_DIR, f"{channel_key}_token.json")

    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRET_FILE):
                raise FileNotFoundError(
                    f"{CLIENT_SECRET_FILE} nahi mila. Google Cloud Console se "
                    "OAuth client (Desktop app) download karke isi folder mein rakho."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
            print(f"\n>>> Browser khulega '{channel_key}' ke liye login karne ke liye.")
            print(">>> Us channel wale Google account se login karo.\n")
            creds = flow.run_local_server(port=0)

        with open(token_path, "w") as f:
            f.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)
