"""
uploader.py
YouTube pe video upload karta hai, title/description set karta hai,
aur thumbnail attach karta hai.
"""

from googleapiclient.http import MediaFileUpload


def upload_video(youtube, video_path: str, title: str, description: str,
                  tags=None, category_id="22", privacy_status="private",
                  thumbnail_path: str = None):
    """
    privacy_status: "private" | "unlisted" | "public"
    Pehle "private" ya "unlisted" rakhna safe hai taake upload check karke
    khud publish karo, phir "public" karo jab confident ho.
    """
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags or [],
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    print("Upload shuru ho raha hai...")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"Upload complete. Video ID: {video_id}")

    if thumbnail_path:
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(thumbnail_path),
        ).execute()
        print("Thumbnail set ho gaya.")

    return video_id
