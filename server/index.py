import uvicorn
import requests
import random
import json
import os
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse, RedirectResponse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI()

# Global variable to store music metadata
music_metadata = []
playlist_tracks = []

DOMAIN = os.getenv('SERVER_DOMAIN', 'http://localhost:8000')
METADATA_URL = os.getenv('METADATA_URL')

if not METADATA_URL:
    raise ValueError("METADATA_URL environment variable is required")


@app.on_event("startup")
async def load_music_metadata():
    global music_metadata, playlist_tracks
    try:
        response = requests.get(METADATA_URL)
        response.raise_for_status()
        data = response.json()
        music_metadata = list(data.get('files', {}).values())

        # Generate 250 random songs for the playlist
        playlist_tracks = random.choices(music_metadata, k=250)
        print(f"Loaded {len(music_metadata)} songs from metadata. Generated playlist with {len(playlist_tracks)} songs.")
    except Exception as e:
        print(f"Error loading music metadata: {e}")
        # Fallback to empty list if loading fails
        music_metadata = []
        playlist_tracks = []


@app.get("/playlist.m3u")
def get_playlist():
    lines = ["#EXTM3U"]
    for i in range(1, 251):  # song1.mp3 … song250.mp3
        lines.append(f"{DOMAIN}/song{i}.mp3")
    return PlainTextResponse("\n".join(lines), media_type="audio/x-mpegurl")


@app.get("/song{slot}.mp3")
def get_song(slot: int):
    if 1 <= slot <= len(playlist_tracks):
        track = playlist_tracks[slot - 1]
        # Get the B2 URL from the metadata
        track_url = track.get('b2_url')
        if track_url:
            return RedirectResponse(track_url)
    return PlainTextResponse("Not found", status_code=404)


if __name__ == "__main__":
    # Run the server on localhost:8000
    uvicorn.run("index:app", host="0.0.0.0", port=8000, reload=True)
