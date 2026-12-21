#!/usr/bin/env python3
"""Generate public/sitemap.xml with Google Image sitemap extensions for kuchiuyas.com."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
NFTS_JSON = PUBLIC / "data" / "nfts.json"
SITEMAP_OUT = PUBLIC / "sitemap.xml"
BASE_URL = "https://kuchiuyas.com"


def build_url_block(
    loc: str,
    lastmod: str,
    changefreq: str,
    priority: str,
    image_loc: str | None = None,
    image_title: str | None = None,
) -> str:
    lines = [
        "  <url>",
        f"    <loc>{escape(loc)}</loc>",
        f"    <lastmod>{escape(lastmod)}</lastmod>",
        f"    <changefreq>{escape(changefreq)}</changefreq>",
        f"    <priority>{escape(priority)}</priority>",
    ]
    if image_loc:
        lines.append("    <image:image>")
        lines.append(f"      <image:loc>{escape(image_loc)}</image:loc>")
        if image_title:
            lines.append(f"      <image:title>{escape(image_title)}</image:title>")
        lines.append("    </image:image>")
    lines.append("  </url>")
    return "\n".join(lines)


def main() -> None:
    today = dt.date.today().isoformat()
    nfts = json.loads(NFTS_JSON.read_text(encoding="utf-8"))

    blocks = [
        build_url_block(
            f"{BASE_URL}/",
            today,
            "weekly",
            "1.0",
            f"{BASE_URL}/media/nfts/KUCHIUYA-NFT-022.webp",
            "Los Kuchiuyas · 54 NFTs ARC-3 & Códice de Ariplanteater",
        ),
        build_url_block(
            f"{BASE_URL}/whitepaper.html",
            today,
            "monthly",
            "0.9",
        ),
        build_url_block(
            f"{BASE_URL}/kuchitv",
            today,
            "weekly",
            "0.9",
            f"{BASE_URL}/media/branding/fb-kuchitv-cover-1640x624.jpg",
            "Kuchi TV · Música, Video y Podcast | Los Kuchiuyas",
        ),
        build_url_block(
            f"{BASE_URL}/pelicula",
            today,
            "weekly",
            "0.95",
            f"{BASE_URL}/media/pelicula/retratos/01_dr_chelo_vargo_1981_closeup.jpg",
            "El Anestesiólogo · Capítulo 1, Retratos 35mm y Guion | Los Kuchiuyas",
        ),
        build_url_block(
            f"{BASE_URL}/privacidad.html",
            today,
            "monthly",
            "0.5",
        ),
        build_url_block(
            f"{BASE_URL}/.well-known/ecosystem-accreditation.json",
            today,
            "monthly",
            "0.7",
        ),
    ]

    for nft in nfts:
        nft_id = str(nft["nft_id"])
        name = str(nft.get("kuchiuya_name", nft_id))
        img_rel = str(nft.get("image_url", f"/media/nfts/{nft_id}.webp"))
        blocks.append(
            build_url_block(
                f"{BASE_URL}/nft/{nft_id}",
                today,
                "monthly",
                "0.8",
                f"{BASE_URL}{img_rel}",
                f"{name} ({nft_id}) · Los Kuchiuyas",
            )
        )

    xml = "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
            '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
            *blocks,
            "</urlset>",
            "",
        ]
    )
    SITEMAP_OUT.write_text(xml, encoding="utf-8")
    print(f"Generated {SITEMAP_OUT} with {len(blocks)} URLs.")


if __name__ == "__main__":
    main()
