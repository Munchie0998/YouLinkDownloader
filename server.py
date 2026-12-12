"""
youlinkdownloader - local video download website.

Setup (once):
    pip install flask yt-dlp
    Install ffmpeg (for HD + MP3) and Deno (YouTube needs it for many videos).

Run:
    python server.py
Your browser opens at http://127.0.0.1:5000
"""
import re
import shutil
import sys
import tempfile
import threading
import time
import uuid
import webbrowser
from pathlib import Path

from flask import Flask, jsonify, request, send_file, send_from_directory

try:
    import yt_dlp
except ImportError:
    raise SystemExit("Missing dependency. Run:  pip install flask yt-dlp")

# When packaged as an .exe, index.html is unpacked into sys._MEIPASS.
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
WORK = Path(tempfile.gettempdir()) / "ytsite_downloads"
WORK.mkdir(exist_ok=True)

app = Flask(__name__)
jobs = {}
HAS_FFMPEG = shutil.which("ffmpeg") is not None

HD = ["bv*+ba/b", "bv*[height<=1080]+ba/b[height<=1080]",
      "bv*[height<=720]+ba/b[height<=720]", "bv*[height<=480]+ba/b[height<=480]", "bestaudio/best"]
SD = ["b[ext=mp4]/b", "b[height<=1080][ext=mp4]/b[height<=1080]/b",
      "b[height<=720][ext=mp4]/b[height<=720]/b", "b[height<=480][ext=mp4]/b[height<=480]/b",
      "bestaudio[ext=m4a]/bestaudio"]
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def cleanup_old():
    cutoff = time.time() - 3600
    for jid, job in list(jobs.items()):
        if job["created"] < cutoff:
            shutil.rmtree(WORK / jid, ignore_errors=True)
            jobs.pop(jid, None)


def run(jid, url, quality):
    job = jobs[jid]
    folder = WORK / jid
    folder.mkdir(parents=True, exist_ok=True)

    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            job["percent"] = round(d.get("downloaded_bytes", 0) / total * 100, 1) if total else 0
            job["message"] = "Downloading…"
        elif d["status"] == "finished":
            job["percent"] = 100
            job["message"] = "Finishing up…"

    opts = {
        "format": (HD if HAS_FFMPEG else SD)[quality],
        "outtmpl": str(folder / "%(title).150B.%(ext)s"),
        "noplaylist": True,
        "merge_output_format": "mp4",
        "progress_hooks": [hook],
        "quiet": True,
        "no_warnings": True,
        "no_color": True,
        "windowsfilenames": True,
    }
    if quality == 4 and HAS_FFMPEG:
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                   "preferredcodec": "mp3", "preferredquality": "192"}]
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        files = [p for p in folder.iterdir() if p.suffix not in (".part", ".ytdl", ".temp")]
        if not files:
            raise RuntimeError("No file was produced.")
        best = max(files, key=lambda p: p.stat().st_size)
        job.update(state="done", file=str(best), name=best.name)
    except Exception as e:
        text = ANSI.sub("", str(e)).replace("ERROR: ", "").strip()
        job.update(state="error", error=text or "Download failed.")


@app.get("/")
@app.get("/index.html")
def index():
    if not (BASE / "index.html").is_file():
        return ("index.html was not found next to server.py.\n"
                f"Looked in: {BASE}\n"
                "Put index.html in the same folder as server.py and restart.", 500,
                {"Content-Type": "text/plain; charset=utf-8"})
    return send_from_directory(BASE, "index.html")


@app.errorhandler(404)
def not_found(e):
    # Any wrong address (that isn't an API call) just opens the main page.
    if request.path.startswith("/api/"):
        return jsonify(error="Not found."), 404
    return index()


@app.get("/api/config")
def config():
    return jsonify(ffmpeg=HAS_FFMPEG)


@app.post("/api/start")
def start():
    data = request.get_json(silent=True) or {}
    url = str(data.get("url", "")).strip()
    try:
        quality = int(data.get("quality", 0))
    except (TypeError, ValueError):
        quality = 0
    if not re.match(r"^https?://", url, re.I):
        return jsonify(error="Paste a full link that starts with https://"), 400
    if quality not in range(5):
        quality = 0
    cleanup_old()
    jid = uuid.uuid4().hex
    jobs[jid] = {"state": "working", "percent": 0, "message": "Getting your video ready…",
                 "created": time.time()}
    threading.Thread(target=run, args=(jid, url, quality), daemon=True).start()
    return jsonify(id=jid)


@app.get("/api/status/<jid>")
def status(jid):
    job = jobs.get(jid)
    if not job:
        return jsonify(state="error", error="That download expired. Try again."), 404
    return jsonify({k: v for k, v in job.items() if k not in ("file", "created")})


@app.get("/api/file/<jid>")
def file(jid):
    job = jobs.get(jid)
    if not job or job.get("state") != "done":
        return jsonify(error="File not ready."), 404
    return send_file(job["file"], as_attachment=True, download_name=job["name"])


if __name__ == "__main__":
    port = 5000
    threading.Timer(1.0, lambda: webbrowser.open(f"http://127.0.0.1:{port}")).start()
    print(f"Open http://127.0.0.1:{port}  (press Ctrl+C to stop)")
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
