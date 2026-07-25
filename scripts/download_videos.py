#!/usr/bin/env python3
"""Download a list of YouTube videos using yt-dlp."""

from pathlib import Path

import yt_dlp

VIDEO_URLS = [
    "https://www.youtube.com/watch?v=ojxwl0SR-zM&t=334s",
    "https://www.youtube.com/watch?v=aVepPlths4s",
    "https://www.youtube.com/watch?v=ieKRxpoh_1c&t=247s",
    "https://www.youtube.com/watch?v=Rm9f2E-mygM",
    "https://www.youtube.com/watch?v=PYHEDhybAuY",
]

OUTPUT_DIR = Path(__file__).parent / "downloads"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "outtmpl": str(OUTPUT_DIR / "%(title)s [%(id)s].%(ext)s"),
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "ignoreerrors": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download(VIDEO_URLS)


if __name__ == "__main__":
    main()
