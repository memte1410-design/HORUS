import json
from pathlib import Path

import pytest

from horus.youtube import service
from horus.youtube.service import open_video, parse_feed, resolve_channel, title_matches

FIX = Path(__file__).parent / "fixtures" / "uulf_feed.xml"


def test_parse_feed():
    vids = parse_feed(FIX.read_text(encoding="utf-8"))
    assert len(vids) == 15
    assert vids[0].url.startswith("https://www.youtube.com/watch?v=")
    assert len(vids[0].published) == 10


def test_resolve_channel_from_cache(tmp_path):
    c = tmp_path / "c.json"
    c.write_text(json.dumps({"enis": "UCXin0u5SrVEBjn5LhOoG97A"}))
    assert resolve_channel("@enis", c) == "UCXin0u5SrVEBjn5LhOoG97A"


def test_resolve_channel_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(service, "_get", lambda url: "<html>no id here</html>")
    with pytest.raises(ValueError, match="Kanal bulunamadi: @yokboyle"):
        resolve_channel("yokboyle", tmp_path / "c.json")


def test_title_match_literal():
    assert title_matches("Chrome | Playing | Yeni [4K] video *", "Yeni [4K] video *")
    assert not title_matches("Chrome | Playing | Yeni 4K video", "Yeni [4K] video")


async def test_n_out_of_range(tmp_path, monkeypatch):
    c = tmp_path / "c.json"
    c.write_text(json.dumps({"enis": "UCXin0u5SrVEBjn5LhOoG97A"}))
    monkeypatch.setattr(service, "_get", lambda url: FIX.read_text(encoding="utf-8"))

    def no_chrome(url):
        raise AssertionError("Chrome must not open")

    monkeypatch.setattr(service, "_launch_chrome", no_chrome)
    with pytest.raises(ValueError, match="Video yok: 16"):
        await open_video("enis", 16, cache_path=c)


def test_resolve_channel_http_404_is_turkish(tmp_path, monkeypatch):
    import requests

    def not_found(url):
        raise requests.HTTPError("404 Client Error: Not Found")

    monkeypatch.setattr(service, "_get", not_found)
    with pytest.raises(ValueError, match="Kanal bulunamadi: @yokboyle"):
        resolve_channel("yokboyle", tmp_path / "c.json")


async def test_unconfirmed_playback_is_reported(tmp_path, monkeypatch):
    c = tmp_path / "c.json"
    c.write_text(json.dumps({"enis": "UCXin0u5SrVEBjn5LhOoG97A"}))
    monkeypatch.setattr(service, "_get", lambda url: FIX.read_text(encoding="utf-8"))
    monkeypatch.setattr(service, "_launch_chrome", lambda url: None)

    async def other_video(cmd, app="Chrome"):
        return "Chrome | Playing | baska bir video"

    monkeypatch.setattr(service, "control", other_video)
    monkeypatch.setattr(service, "_PLAY_WAIT_TRIES", 2)
    result = await open_video("enis", 1, cache_path=c)
    assert result.endswith("(oynatma dogrulanamadi)")
