# youlinkdownloader

A small local website for saving videos from a link, built with Flask and yt-dlp.

> Only download videos you have the right to. Respect copyright and the terms of the sites you use.

## How it works

The page (`index.html`) talks to a small Python server (`server.py`) running on **your own computer**. The server uses yt-dlp to fetch the video and your browser saves it.

GitHub Pages can only host static files, so the public page shows the interface but cannot download anything by itself. To download, run the app locally.

## Run it

1. Install [Python](https://www.python.org/downloads/) (tick "Add to PATH").
2. Optional but recommended: install [ffmpeg](https://ffmpeg.org/) (HD video and MP3) and [Deno](https://deno.com/) (needed for many YouTube videos).
3. Windows: double-click `start.bat`.
   Any OS: `pip install -r requirements.txt` then `python server.py`.
4. Your browser opens at http://127.0.0.1:5000.

## Files

- `index.html` – the interface
- `server.py` – the local download server
- `start.bat` – Windows one-click launcher
