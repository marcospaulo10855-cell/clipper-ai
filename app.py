from fastapi import FastAPI
from pydantic import BaseModel
import subprocess, uuid, os

app = FastAPI()

class Video(BaseModel):
    url: str

@app.post("/generate")
def generate(video: Video):
    uid = str(uuid.uuid4())
    os.makedirs("data", exist_ok=True)

    video_path = f"data/{uid}.mp4"

    # baixar vídeo
    subprocess.run([
        "yt-dlp", "-f", "mp4", "-o", video_path, video.url
    ], check=True)

    # gerar legendas
    subprocess.run([
        "whisper", video_path,
        "--model", "small",
        "--output_format", "srt",
        "--output_dir", "data"
    ], check=True)

    clips = []

    for i in range(5):
        start = i * 120
        out = f"data/clip_{uid}_{i}.mp4"

        subprocess.run([
            "ffmpeg", "-y",
            "-i", video_path,
            "-ss", str(start),
            "-t", "90",
            "-vf", "scale=1080:1920",
            out
        ], check=True)

        clips.append(out)

    return {"clips": clips}
