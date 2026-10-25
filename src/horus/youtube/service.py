"""Open the n-th newest video (no Shorts) of a YouTube channel in Chrome via the public RSS feed."""

import asyncio
import json
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import NamedTuple

import requests

from horus.media.service import control

DEFAULT_CACHE = Path(__file__).resolve().parents[3] / "data" / "yt_channels.json"
_PLAY_WAIT_TRIES = 30  # x 0.2 s
_NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


class Video(NamedTuple):
    title: str
    published: str
    url: str


def _get(url: str) -> str:
    resp = requests.get(url, headers={"Accept-Language": "en"}, timeout=10)
    resp.raise_for_status()
    return resp.text


def _launch_chrome(url: str) -> None:
    exe = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe"
    subprocess.Popen([str(exe), url])


def parse_feed(xml: str) -> list[Video]:
    root = ET.fromstring(xml)
    return [
        Video(
            e.findtext("a:title", "", _NS),
            e.findtext("a:published", "", _NS)[:10],
            f"https://www.youtube.com/watch?v={e.findtext('yt:videoId', '', _NS)}",
        )
        for e in root.findall("a:entry", _NS)
    ]


def resolve_channel(handle: str, cache_path: Path) -> str:
    h = handle.lstrip("@")
    cache = json.loads(cache_path.read_text(encoding="utf-8-sig")) if cache_path.exists() else {}
    if h not in cache:
        try:
            page = _get(f"https://www.youtube.com/@{h}")
        except requests.RequestException:
            page = ""
        m = re.search(r'"externalId":"(UC[\w-]{22})"', page)
        if not m:
            raise ValueError(f"Kanal bulunamadi: @{h}")
        cache[h] = m.group(1)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    return cache[h]


def title_matches(status_line: str, title: str) -> bool:
    return title in status_line


async def open_video(handle: str, n: int = 1, dry: bool = False, cache_path: Path = DEFAULT_CACHE) -> str:
    channel = await asyncio.to_thread(resolve_channel, handle, cache_path)
    playlist = "UULF" + channel[2:]  # UULF = uploads without Shorts
    videos = parse_feed(await asyncio.to_thread(_get, f"https://www.youtube.com/feeds/videos.xml?playlist_id={playlist}"))
    if not 1 <= n <= len(videos):
        raise ValueError(f"Video yok: {n}")
    video = videos[n - 1]
    line = f"{video.title} | {video.published} | {video.url}"
    if not dry:
        await control("pause")  # don't leave the previous Chrome video playing underneath
        _launch_chrome(video.url)
        # new tabs often start paused (autoplay); wait for the new session, then make sure it plays
        for _ in range(_PLAY_WAIT_TRIES):
            status = await control("status")
            if title_matches(status, video.title):
                if "| Paused |" in status:
                    await control("play")
                break
            await asyncio.sleep(0.2)
        else:
            return f"{line} (oynatma dogrulanamadi)"
    return line
