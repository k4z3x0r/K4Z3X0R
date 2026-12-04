#!/usr/bin/env python3
"""Generate self-hosted Cyberdeck SVG telemetry & featured repository cards for K4Z3X0R."""

from __future__ import annotations

import datetime
import html
import json
import os
import urllib.request
from pathlib import Path

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "K4Z3X0R")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

FONT_STACK = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI','JetBrains Mono','Fira Code',Roboto,monospace"

LANG_COLORS = {
    "JavaScript": "#facc15",
    "Python": "#38bdf8",
    "C++": "#f43f5e",
    "Kotlin": "#a855f7",
    "Shell": "#10b981",
    "TypeScript": "#3b82f6",
    "Rust": "#fb923c",
    "CSS": "#a855f7",
    "HTML": "#f97316",
}

FEATURED_SPEC = [
    {
        "repo": "NguyenNgocAnhTu",
        "title": "NguyenNgocAnhTu",
        "line1": "Premium iOS Networking &amp; Adblock",
        "line2": "Shadowrocket · Loon · Surge · QX · Egern",
        "badge": "v3.2.6-apex",
        "accent": "#00f0ff",
    },
    {
        "repo": "GDrive_Turbo_Copy",
        "title": "GDrive_Turbo_Copy",
        "line1": "Server-Side Multi-Thread GDrive Copier",
        "line2": "Resumable · Idempotent · Google Colab",
        "badge": "v2.5.0",
        "accent": "#38bdf8",
    },
    {
        "repo": "kaze-core",
        "title": "kaze-core",
        "line1": "C++23 Lock-Free SPSC (384M ops/s)",
        "line2": "PE/ELF Auditor · .pdata · IDA Scanner",
        "badge": "v1.1.0",
        "accent": "#f43f5e",
    },
    {
        "repo": "bypass-webfilm",
        "title": "bypass-webfilm",
        "line1": "Cinema Pro Suite · 68+ Streaming Sites",
        "line2": "Anti-Adblock · M3U8 · 1407/1407 Tests",
        "badge": "v5.0.0",
        "accent": "#10b981",
    },
    {
        "repo": "VMware-Workstation-Pro-For-broadcom",
        "title": "VMware-Workstation-Pro",
        "line1": "Broadcom Permanent Archive.org Mirror",
        "line2": "Windows · Linux · macOS · SHA-256",
        "badge": "v1.0.0",
        "accent": "#f59e0b",
    },
    {
        "repo": "K4Z3X0R.github.io",
        "title": "K4Z3X0R.github.io",
        "line1": "Sovereign Cyberdeck Portfolio Site",
        "line2": "Interactive kaze-audit · GitHub Pages",
        "badge": "LIVE",
        "accent": "#a855f7",
    },
]


def gh_get(url: str) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "k4z3x0r-telemetry-generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_telemetry_svg(user: dict, repos: list[dict], synced: str) -> str:
    public_repos = [r for r in repos if not r.get("private", False)]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in public_repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in public_repos)
    followers = int(user.get("followers", 0))
    arsenal_count = sum(1 for r in public_repos if r.get("name") not in (OWNER, ".github"))

    lang_counts: dict[str, int] = {}
    for r in public_repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    sorted_langs = sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    total_lang = max(1, sum(v for _, v in sorted_langs))

    # Build segmented language bar (width = 944, x = 28, y = 148)
    bar_x = 28.0
    bar_w = 944.0
    bar_segments = []
    legend_items = []
    cur_x = bar_x
    for idx, (lang, cnt) in enumerate(sorted_langs[:6]):
        seg_w = (cnt / total_lang) * bar_w
        if idx == len(sorted_langs[:6]) - 1:
            seg_w = max(4.0, (bar_x + bar_w) - cur_x)
        color = LANG_COLORS.get(lang, "#94a3b8")
        bar_segments.append(
            f'<rect x="{cur_x:.1f}" y="148" width="{max(2.0, seg_w - 2):.1f}" height="6" rx="3" fill="{color}"/>'
        )
        cur_x += seg_w
        pct = round((cnt / total_lang) * 100)
        lx = 28 + idx * 155
        legend_items.append(
            f'<circle cx="{lx + 4}" cy="169" r="3.5" fill="{color}"/>'
            f'<text x="{lx + 14}" y="173" fill="#cbd5e1" font-size="11" font-weight="600">{html.escape(lang)}</text>'
            f'<text x="{lx + 14 + len(lang) * 7.2 + 6:.1f}" y="173" fill="#64748b" font-size="10.5">{pct}%</text>'
        )

    cards = [
        ("TOTAL STARS", str(total_stars), "ACROSS PUBLIC REPOS", "#00f0ff"),
        ("FOLLOWERS", str(followers), "VERIFIED DEVELOPERS", "#10b981"),
        ("FLAGSHIP REPOS", str(arsenal_count), "PRODUCTION PUBLIC", "#818cf8"),
        ("COMMUNITY FORKS", str(total_forks), "ACTIVE ADOPTION", "#f43f5e"),
    ]

    tiles_svg = []
    for i, (label, val, sub, color) in enumerate(cards):
        tx = 28 + i * 240
        tiles_svg.append(
            f'''  <g>
    <rect x="{tx}" y="52" width="224" height="80" rx="10" fill="#070d1b" fill-opacity="0.92" stroke="#1e293b" stroke-width="1"/>
    <rect x="{tx}" y="52" width="224" height="2.5" rx="1.25" fill="{color}" fill-opacity="0.9"/>
    <text x="{tx + 16}" y="74" fill="#94a3b8" font-size="10" font-weight="700" letter-spacing="1.4">{label}</text>
    <text x="{tx + 16}" y="106" fill="#f8fafc" font-size="28" font-weight="800">{html.escape(val)}</text>
    <text x="{tx + 16}" y="122" fill="{color}" font-size="9.5" font-weight="600" letter-spacing="0.8">{sub}</text>
  </g>'''
        )

    return f'''<svg viewBox="0 0 1000 190" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="K4Z3X0R Live GitHub Telemetry HUD" font-family="{FONT_STACK}">
  <title>K4Z3X0R Live GitHub Telemetry HUD</title>
  <defs>
    <linearGradient id="tel-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#040711"/>
      <stop offset="100%" stop-color="#010206"/>
    </linearGradient>
    <linearGradient id="tel-bezel" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#00f0ff" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="#6366f1" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0.85"/>
    </linearGradient>
    <radialGradient id="tel-glow" cx="15%" cy="15%" r="60%">
      <stop offset="0%" stop-color="#00f0ff" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <rect x="1" y="1" width="998" height="188" rx="16" fill="url(#tel-bg)" stroke="url(#tel-bezel)" stroke-width="1.4"/>
  <rect x="1" y="1" width="998" height="188" rx="16" fill="url(#tel-glow)"/>

  <!-- Header Row -->
  <circle cx="34" cy="28" r="4" fill="#10b981"/>
  <text x="48" y="32" fill="#e2e8f0" font-size="11.5" font-weight="700" letter-spacing="1.8">LIVE TELEMETRY // GITHUB INFRASTRUCTURE</text>
  <text x="972" y="32" text-anchor="end" fill="#64748b" font-size="10.5" font-weight="600" letter-spacing="1.0">SYNCED · {html.escape(synced)}</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="#1e293b" stroke-width="1"/>

{chr(10).join(tiles_svg)}

  <!-- Language Distribution Bar -->
  {"".join(bar_segments)}
  {"".join(legend_items)}
</svg>
'''


def build_featured_svg(repos: list[dict]) -> str:
    by_name = {r["name"]: r for r in repos}
    cards_svg = []

    for idx, spec in enumerate(FEATURED_SPEC):
        col = idx % 3
        row = idx // 3
        cx = 28 + col * 320
        cy = 56 + row * 154
        w = 304
        h = 138

        meta = by_name.get(spec["repo"], {})
        stars = int(meta.get("stargazers_count", 0))
        forks = int(meta.get("forks_count", 0))
        lang = meta.get("language") or ("C++" if spec["repo"] == "kaze-core" else "Code")
        lang_color = LANG_COLORS.get(lang, "#94a3b8")
        accent = spec["accent"]

        cards_svg.append(
            f'''  <g>
    <rect x="{cx}" y="{cy}" width="{w}" height="{h}" rx="12" fill="#070d1b" fill-opacity="0.94" stroke="#1e293b" stroke-width="1"/>
    <rect x="{cx}" y="{cy}" width="{w}" height="2.5" rx="1.25" fill="{accent}" fill-opacity="0.95"/>

    <text x="{cx + 16}" y="{cy + 28}" fill="#f8fafc" font-size="14" font-weight="800">{html.escape(spec["title"])}</text>
    <rect x="{cx + w - 88}" y="{cy + 13}" width="74" height="20" rx="10" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.55" stroke-width="0.9"/>
    <text x="{cx + w - 51}" y="{cy + 26.5}" text-anchor="middle" fill="{accent}" font-size="9.5" font-weight="700">{html.escape(spec["badge"])}</text>

    <text x="{cx + 16}" y="{cy + 58}" fill="#cbd5e1" font-size="11.5" font-weight="600">{spec["line1"]}</text>
    <text x="{cx + 16}" y="{cy + 78}" fill="#94a3b8" font-size="10.5">{spec["line2"]}</text>

    <line x1="{cx + 16}" y1="{cy + 98}" x2="{cx + w - 16}" y2="{cy + 98}" stroke="#1e293b" stroke-width="1"/>

    <circle cx="{cx + 21}" cy="{cy + 118}" r="4.2" fill="{lang_color}"/>
    <text x="{cx + 32}" y="{cy + 122}" fill="#e2e8f0" font-size="11" font-weight="600">{html.escape(lang)}</text>

    <text x="{cx + w - 16}" y="{cy + 122}" text-anchor="end" fill="#94a3b8" font-size="11" font-weight="700">&#9733; {stars}   &#9095; {forks}</text>
  </g>'''
        )

    return f'''<svg viewBox="0 0 1000 374" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="K4Z3X0R Flagship Public Repositories Showcase" font-family="{FONT_STACK}">
  <title>K4Z3X0R Flagship Public Repositories Showcase</title>
  <defs>
    <linearGradient id="feat-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#040711"/>
      <stop offset="100%" stop-color="#010206"/>
    </linearGradient>
    <linearGradient id="feat-bezel" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#00f0ff" stop-opacity="0.8"/>
      <stop offset="50%" stop-color="#f43f5e" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0.8"/>
    </linearGradient>
    <radialGradient id="feat-glow" cx="85%" cy="20%" r="60%">
      <stop offset="0%" stop-color="#f43f5e" stop-opacity="0.1"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <rect x="1" y="1" width="998" height="372" rx="16" fill="url(#feat-bg)" stroke="url(#feat-bezel)" stroke-width="1.4"/>
  <rect x="1" y="1" width="998" height="372" rx="16" fill="url(#feat-glow)"/>

  <circle cx="34" cy="28" r="4" fill="#00f0ff"/>
  <text x="48" y="32" fill="#e2e8f0" font-size="11.5" font-weight="700" letter-spacing="1.8">DEPLOYED ARSENAL // FLAGSHIP PUBLIC SYSTEMS</text>
  <text x="972" y="32" text-anchor="end" fill="#64748b" font-size="10.5" font-weight="600" letter-spacing="1.0">6 VERIFIED PRODUCTION REPOSITORIES</text>
  <line x1="28" y1="42" x2="972" y2="42" stroke="#1e293b" stroke-width="1"/>

{chr(10).join(cards_svg)}
</svg>
'''


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    assets = root / "assets"
    assets.mkdir(exist_ok=True)

    user = gh_get(f"https://api.github.com/users/{OWNER}")
    repos = gh_get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner")
    synced = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    (assets / "telemetry.svg").write_text(build_telemetry_svg(user, repos, synced), encoding="utf-8")
    (assets / "featured.svg").write_text(build_featured_svg(repos), encoding="utf-8")
    print(f"[+] Generated telemetry.svg & featured.svg for {OWNER} at {synced}")


if __name__ == "__main__":
    main()
