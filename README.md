# youlinkdownloader

Save videos from a link. The website is the front page; the downloading is done by a small app that runs on your own computer.

> Only download videos you have the right to. Respect copyright and the terms of the sites you use.

## Use it (Windows)

1. Open the website (the GitHub Pages link for this repo) and press **Get the app**, or go to **Releases** and download `youlinkdownloader.exe`.
2. Double-click it. Windows may warn that it protected your PC because the app isn't code-signed: click **More info**, then **Run anyway**.
3. Your browser opens on the downloader. Paste a link, pick a quality, press Download. Keep the black window open while you use it.

For best results, also install [ffmpeg](https://ffmpeg.org/) (HD video and MP3) and [Deno](https://deno.com/) (needed for many YouTube videos).

## Run from source (any OS)

```
pip install -r requirements.txt
python server.py
```

Then open http://127.0.0.1:5000. On Windows you can double-click `start.bat` instead.

## How the .exe is built

`.github/workflows/build.yml` builds `youlinkdownloader.exe` with PyInstaller on GitHub and attaches it to the **latest** release every time you push to `main`.

## Files

- `index.html` – the interface (also the GitHub Pages front page)
- `server.py` – the local download server
- `start.bat` – Windows launcher for running from source
