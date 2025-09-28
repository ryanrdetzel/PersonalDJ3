import json
import os
import random
import shutil
from datetime import datetime
from glob import glob

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse, RedirectResponse

# Load environment variables
load_dotenv()

app = FastAPI()

DOMAIN = os.getenv("SERVER_DOMAIN", "http://localhost:8000")


def get_today_playlist_path():
    today = datetime.now().strftime("%Y-%m-%d")
    return f"playlists/{today}.json"


def get_daily_playlist():
    playlist_path = get_today_playlist_path()

    # Check if today's playlist already exists
    if os.path.exists(playlist_path):
        with open(playlist_path, 'r') as f:
            return json.load(f)

    # Generate new playlist from random theme
    theme_files = glob("themes/*.json")
    if not theme_files:
        raise ValueError("No theme files found in themes/ directory")

    # Select random theme
    selected_theme = random.choice(theme_files)

    # Copy theme to today's playlist
    shutil.copy2(selected_theme, playlist_path)

    # Load and return the playlist
    with open(playlist_path, 'r') as f:
        return json.load(f)


@app.get("/playlist.m3u")
def get_playlist():
    try:
        daily_playlist = get_daily_playlist()
        songs = daily_playlist.get("songs", [])

        lines = ["#EXTM3U"]
        for i in range(1, len(songs) + 1):
            lines.append(f"{DOMAIN}/song{i}.mp3")
        return PlainTextResponse("\n".join(lines), media_type="audio/x-mpegurl")
    except Exception as e:
        return PlainTextResponse(f"Error generating playlist: {e}", status_code=500)


@app.get("/song{slot}.mp3")
def get_song(slot: int):
    try:
        daily_playlist = get_daily_playlist()
        songs = daily_playlist.get("songs", [])

        if 1 <= slot <= len(songs):
            track = songs[slot - 1]
            track_url = track.get("url")
            if track_url:
                return RedirectResponse(track_url)
        return PlainTextResponse("Not found", status_code=404)
    except Exception as e:
        return PlainTextResponse(f"Error: {e}", status_code=500)


if __name__ == "__main__":
    uvicorn.run("index:app", host="0.0.0.0", port=8000, reload=True)
