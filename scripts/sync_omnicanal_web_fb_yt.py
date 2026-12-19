#!/usr/bin/env python3
"""Sincronizador Omnicanal ($0 API): kuchiuyas.com <-> Facebook Kuchi TV <-> YouTube @KUCHIUYA.

Genera:
  - public/podcast.xml (RSS 2.0 + iTunes compatible con YouTube Podcasts / Spotify / Apple)
  - public/feed.xml (RSS 2.0 unificado de Música, Video y Podcast para automatización)
  - public/data/social_sync_manifest.json (manifiesto verificado de los canales)
Y ejecuta generate_sitemap.py + hub_conectores_kuchiuyas.py --sync-all.
"""
from __future__ import annotations

import datetime as dt
import email.utils
import json
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
DATA = PUBLIC / "data"
BASE_URL = "https://kuchiuyas.com"
YT_CHANNEL_ID = "UC9gM7kV8JNR4As6a_ifoY1A"
YT_ATOM_URL = f"https://www.youtube.com/feeds/videos.xml?channel_id={YT_CHANNEL_ID}"


def format_itunes_duration(seconds: int) -> str:
    m, s = divmod(max(0, int(seconds)), 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"


def fetch_youtube_atom(limit: int = 12) -> list[dict]:
    req = urllib.request.Request(
        YT_ATOM_URL,
        headers={"User-Agent": "KuchiuyasOmnicanalSync/1.0 (+https://kuchiuyas.com)"},
    )
    items: list[dict] = []
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw = resp.read()
        root = ET.fromstring(raw)
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "yt": "http://www.youtube.com/xml/schemas/2015",
            "media": "http://search.yahoo.com/mrss/",
        }
        for entry in root.findall("atom:entry", ns)[:limit]:
            vid_el = entry.find("yt:videoId", ns)
            if vid_el is None or not vid_el.text:
                continue
            vid_id = vid_el.text.strip()
            title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
            published = (entry.findtext("atom:published", default="", namespaces=ns) or "").strip()
            desc = ""
            mg = entry.find("media:group", ns)
            if mg is not None:
                desc = (mg.findtext("media:description", default="", namespaces=ns) or "").strip()
            items.append(
                {
                    "video_id": vid_id,
                    "title": title,
                    "url": f"https://www.youtube.com/watch?v={vid_id}",
                    "thumbnail": f"https://i.ytimg.com/vi/{vid_id}/hqdefault.jpg",
                    "published": published,
                    "excerpt": desc[:220],
                }
            )
    except Exception as exc:
        print(f"[WARN] Could not fetch YouTube Atom feed ({exc}); continuing offline.")
    return items


def build_podcast_rss(podcasts: list[dict]) -> str:
    now_rfc = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc))
    cover_abs = f"{BASE_URL}/media/branding/podcast-kuchiuyas-cover-1400x1400.jpg"
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0"',
        '     xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"',
        '     xmlns:atom="http://www.w3.org/2005/Atom"',
        '     xmlns:content="http://purl.org/rss/1.0/modules/content/">',
        "  <channel>",
        "    <title>Podcast Los Kuchiuyas · MUSA &amp; Ariplantéater</title>",
        f"    <link>{BASE_URL}/kuchitv#podcast</link>",
        f'    <atom:link href="{BASE_URL}/podcast.xml" rel="self" type="application/rss+xml" />',
        "    <language>es</language>",
        "    <copyright>© 2026 Los Kuchiuyas · Ariplantéater · Kuchi TV</copyright>",
        "    <description>Podcast oficial de Los Kuchiuyas, Kuchi TV y la Serie-Película El Anestesiólogo (1952–2020): relatos narrados por MUSA, música Suno AI en La menor (85.5 BPM), crónicas de Sudachonia y sátira cultural sin ofensas.</description>",
        f"    <lastBuildDate>{escape(now_rfc)}</lastBuildDate>",
        "    <itunes:author>Los Kuchiuyas · MUSA &amp; Kuchi TV</itunes:author>",
        "    <itunes:subtitle>MUSA, Ariplantéater y El Anestesiólogo</itunes:subtitle>",
        "    <itunes:summary>Episodios sonoros oficiales de Los Kuchiuyas &amp; Ariplantéater: crónicas de Sudachonia, visión creativa de MUSA y banda sonora original.</itunes:summary>",
        "    <itunes:owner>",
        "      <itunes:name>Los Kuchiuyas · Kuchi TV</itunes:name>",
        "      <itunes:email>drtvceo@gmail.com</itunes:email>",
        "    </itunes:owner>",
        f'    <itunes:image href="{escape(cover_abs)}" />',
        "    <image>",
        f"      <url>{escape(cover_abs)}</url>",
        "      <title>Podcast Los Kuchiuyas · MUSA &amp; Ariplantéater</title>",
        f"      <link>{BASE_URL}/kuchitv#podcast</link>",
        "    </image>",
        '    <itunes:category text="Arts" />',
        '    <itunes:category text="Society &amp; Culture" />',
        "    <itunes:explicit>false</itunes:explicit>",
        "    <itunes:type>episodic</itunes:type>",
    ]

    for ep in podcasts:
        audio_abs = f"{BASE_URL}{ep['audio_url']}"
        ep_link = f"{BASE_URL}/kuchitv#{ep['id']}"
        length = int(ep.get("bytes", 0))
        dur = format_itunes_duration(int(ep.get("duration_sec", 0)))
        pub = str(ep.get("pub_date", now_rfc))
        desc = str(ep.get("description", ep.get("subtitle", "")))
        lines.extend(
            [
                "    <item>",
                f"      <title>{escape(str(ep['title']))}</title>",
                f"      <link>{escape(ep_link)}</link>",
                f'      <guid isPermaLink="false">{escape(str(ep["id"]))}</guid>',
                f"      <pubDate>{escape(pub)}</pubDate>",
                f"      <description>{escape(desc)}</description>",
                f"      <itunes:subtitle>{escape(str(ep.get('subtitle', '')))}</itunes:subtitle>",
                f"      <itunes:summary>{escape(desc)}</itunes:summary>",
                f"      <itunes:episode>{int(ep.get('episode_number', 1))}</itunes:episode>",
                "      <itunes:episodeType>full</itunes:episodeType>",
                f"      <itunes:duration>{escape(dur)}</itunes:duration>",
                f'      <itunes:image href="{escape(cover_abs)}" />',
                "      <itunes:explicit>false</itunes:explicit>",
                f'      <enclosure url="{escape(audio_abs)}" length="{length}" type="audio/mpeg" />',
                "    </item>",
            ]
        )

    lines.extend(["  </channel>", "</rss>", ""])
    return "\n".join(lines)


def build_omnicanal_rss(tracks: list[dict], videos: list[dict], podcasts: list[dict], yt_videos: list[dict]) -> str:
    now_rfc = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc))
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        "  <channel>",
        "    <title>Los Kuchiuyas · Kuchi TV Omnicanal (Música, Video y Podcast)</title>",
        f"    <link>{BASE_URL}/kuchitv</link>",
        f'    <atom:link href="{BASE_URL}/feed.xml" rel="self" type="application/rss+xml" />',
        "    <language>es</language>",
        "    <description>Feed unificado de estrenos de música Suno AI, videos Kuchi TV, episodios de Podcast MUSA y lanzamientos de YouTube @KUCHIUYA.</description>",
        f"    <lastBuildDate>{escape(now_rfc)}</lastBuildDate>",
    ]

    for ep in podcasts:
        lines.extend(
            [
                "    <item>",
                f"      <title>[Podcast] {escape(str(ep['title']))}</title>",
                f"      <link>{BASE_URL}/kuchitv#{escape(str(ep['id']))}</link>",
                f'      <guid isPermaLink="false">podcast-{escape(str(ep["id"]))}</guid>',
                f"      <pubDate>{escape(str(ep.get('pub_date', now_rfc)))}</pubDate>",
                f"      <description>{escape(str(ep.get('description', '')))}</description>",
                "      <category>Podcast</category>",
                "    </item>",
            ]
        )

    for vid in videos:
        lines.extend(
            [
                "    <item>",
                f"      <title>[Video] {escape(str(vid['title']))}</title>",
                f"      <link>{BASE_URL}/kuchitv#{escape(str(vid['id']))}</link>",
                f'      <guid isPermaLink="false">video-{escape(str(vid["id"]))}</guid>',
                f"      <pubDate>{escape(now_rfc)}</pubDate>",
                f"      <description>{escape(str(vid.get('subtitle', '')))} ({escape(str(vid.get('duration', '')))})</description>",
                "      <category>Video</category>",
                "    </item>",
            ]
        )

    for tr in tracks:
        lines.extend(
            [
                "    <item>",
                f"      <title>[Música] {escape(str(tr['title']))}</title>",
                f"      <link>{BASE_URL}/#ocio</link>",
                f'      <guid isPermaLink="false">music-{escape(str(tr["id"]))}</guid>',
                f"      <pubDate>{escape(now_rfc)}</pubDate>",
                f"      <description>{escape(str(tr.get('subtitle', '')))} · {escape(str(tr.get('bpm', '')))} · {escape(str(tr.get('duration', '')))}</description>",
                "      <category>Música</category>",
                "    </item>",
            ]
        )

    for yv in yt_videos[:6]:
        pub_rfc = now_rfc
        try:
            if yv.get("published"):
                parsed_dt = dt.datetime.fromisoformat(yv["published"].replace("Z", "+00:00"))
                pub_rfc = email.utils.format_datetime(parsed_dt)
        except Exception:
            pass
        lines.extend(
            [
                "    <item>",
                f"      <title>[YouTube @KUCHIUYA] {escape(str(yv['title']))}</title>",
                f"      <link>{escape(str(yv['url']))}</link>",
                f'      <guid isPermaLink="false">yt-{escape(str(yv["video_id"]))}</guid>',
                f"      <pubDate>{escape(pub_rfc)}</pubDate>",
                f"      <description>{escape(str(yv.get('excerpt', '')))}</description>",
                "      <category>YouTube</category>",
                "    </item>",
            ]
        )

    lines.extend(["  </channel>", "</rss>", ""])
    return "\n".join(lines)


def main() -> None:
    tracks = json.loads((DATA / "tracks.json").read_text(encoding="utf-8"))
    videos = json.loads((DATA / "videos.json").read_text(encoding="utf-8"))
    podcasts = json.loads((DATA / "podcasts.json").read_text(encoding="utf-8"))
    yt_videos = fetch_youtube_atom(12)

    podcast_xml = build_podcast_rss(podcasts)
    (PUBLIC / "podcast.xml").write_text(podcast_xml, encoding="utf-8")

    feed_xml = build_omnicanal_rss(tracks, videos, podcasts, yt_videos)
    (PUBLIC / "feed.xml").write_text(feed_xml, encoding="utf-8")

    manifest = {
        "updated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "web": BASE_URL,
        "kuchitv_hub": f"{BASE_URL}/kuchitv",
        "facebook": {
            "name": "Kuchi TV",
            "handle": "@kuchiuya",
            "page_id": "100315271460546",
            "url": "https://www.facebook.com/kuchiuya/",
        },
        "youtube": {
            "handle": "@KUCHIUYA",
            "channel_id": YT_CHANNEL_ID,
            "url": "https://www.youtube.com/@KUCHIUYA",
            "atom_feed": YT_ATOM_URL,
            "recent_videos_count": len(yt_videos),
        },
        "counts": {
            "tracks": len(tracks),
            "videos": len(videos),
            "podcasts": len(podcasts),
        },
        "feeds": {
            "podcast_rss": f"{BASE_URL}/podcast.xml",
            "omnicanal_rss": f"{BASE_URL}/feed.xml",
            "social_sync_api": f"{BASE_URL}/api/social_sync.php",
        },
    }
    (DATA / "social_sync_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    subprocess.run(["python3", str(ROOT / "scripts" / "generate_sitemap.py")], check=True)
    hub_script = ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "conectores" / "hub_conectores_kuchiuyas.py"
    if hub_script.exists():
        subprocess.run(["python3", str(hub_script), "--sync-all"], check=True)

    print(
        json.dumps(
            {
                "ok": True,
                "podcast_episodes": len(podcasts),
                "tracks": len(tracks),
                "videos": len(videos),
                "youtube_atom_items": len(yt_videos),
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
