#!/usr/bin/env python3
"""Generate dual-theme (dark & light) bespoke architectural SVG assets for k4z3x0r."""

from __future__ import annotations

import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "k4z3x0r")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

SANS_FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Inter','Segoe UI',Helvetica,Arial,sans-serif"
SERIF_FONT = "Georgia,'Iowan Old Style','Times New Roman',serif"
MONO_FONT = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg_top": "#131923",
        "bg_bot": "#0d1117",
        "surface": "#11161f",
        "border": "#262f3d",
        "border_strong": "#364152",
        "rim": "#ffffff",
        "rim_opacity": "0.18",
        "ink": "#f2f5f9",
        "ink_sub": "#9aa6b8",
        "ink_muted": "#6c7a8e",
        "accent": "#7db8ff",
        "accent_fill_op": "0.12",
        "accent_stroke_op": "0.38",
        "pill_bg": "#1a2332",
        "pill_border": "#2c384b",
        "pill_ink": "#cbd5e1",
        "grid_dot": "#94a3b8",
        "grid_op": "0.11",
        "glass_top": "#ffffff",
        "glass_top_op": "0.075",
        "glass_mid_op": "0.042",
        "glass_bot_op": "0.022",
        "line_soft": "#3a475c",
        "divider": "#1f2836",
        "bar_track": "#1a2230",
    },
    "light": {
        "bg_top": "#ffffff",
        "bg_bot": "#f6f8fb",
        "surface": "#ffffff",
        "border": "#d6dfe9",
        "border_strong": "#b8c5d6",
        "rim": "#ffffff",
        "rim_opacity": "0.95",
        "ink": "#0f172a",
        "ink_sub": "#475569",
        "ink_muted": "#64748b",
        "accent": "#2563eb",
        "accent_fill_op": "0.08",
        "accent_stroke_op": "0.30",
        "pill_bg": "#f1f5f9",
        "pill_border": "#d7e0ea",
        "pill_ink": "#334155",
        "grid_dot": "#64748b",
        "grid_op": "0.14",
        "glass_top": "#1e293b",
        "glass_top_op": "0.055",
        "glass_mid_op": "0.032",
        "glass_bot_op": "0.018",
        "line_soft": "#cbd5e1",
        "divider": "#e5ebf2",
        "bar_track": "#e6ecf3",
    },
}

LANG_COLORS: dict[str, dict[str, str]] = {
    "dark": {
        "Java": "#e09f67",
        "Kotlin": "#a78bfa",
        "JavaScript": "#e5c07b",
        "Python": "#6cb6ff",
        "Shell": "#6ee7b7",
        "TypeScript": "#60a5fa",
    },
    "light": {
        "Java": "#b45309",
        "Kotlin": "#7c3aed",
        "JavaScript": "#b7791f",
        "Python": "#2563eb",
        "Shell": "#047857",
        "TypeScript": "#1d4ed8",
    },
}

PROJECTS = [
    {
        "slug": "kazexor",
        "repo": "kazexor-patches",
        "title": "kazexor-patches",
        "fallback_tag": "v1.87.0",
        "line1": "Non-root Android patch suite for Morphe across 49+ apps, featuring",
        "line2": "the Aurora X0R adaptive UI, 200+ locales, CI gates & SLSA releases.",
        "stack": "Java · Kotlin",
        "lang_key": "Java",
        "layout": "wide",
    },
    {
        "slug": "ios",
        "repo": "NguyenNgocAnhTu",
        "title": "NguyenNgocAnhTu",
        "fallback_tag": "v3.2.6-apex",
        "line1": "iOS networking, DNS & ad-blocking suite for",
        "line2": "Shadowrocket, Loon, Quantumult X, Surge & Egern.",
        "stack": "JavaScript",
        "lang_key": "JavaScript",
        "layout": "half_tall",
    },
    {
        "slug": "gdrive",
        "repo": "GDrive_Turbo_Copy",
        "title": "GDrive_Turbo_Copy",
        "fallback_tag": "v2.5.0",
        "line1": "Multi-threaded server-side Drive copier with",
        "line2": "resumable state, AIMD pacing, CLI, Web UI & Colab.",
        "stack": "Python",
        "lang_key": "Python",
        "layout": "half_tall",
    },
    {
        "slug": "webfilm",
        "repo": "bypass-webfilm",
        "title": "bypass-webfilm",
        "fallback_tag": "v5.0.0",
        "line1": "Streaming adblock, anti-adblock mitigation &",
        "line2": "M3U8 handoff (PotPlayer, VLC, IINA) on 68+ sites.",
        "stack": "JavaScript",
        "lang_key": "JavaScript",
        "layout": "half_compact",
    },
    {
        "slug": "vmware",
        "repo": "VMware-Workstation-Pro-For-broadcom",
        "title": "VMware-Workstation-Pro",
        "fallback_tag": "v1.0.0",
        "line1": "Curated VMware Workstation & Fusion Pro archive",
        "line2": "(Windows, Linux, macOS) with SHA-256 checksums.",
        "stack": "Shell",
        "lang_key": "Shell",
        "layout": "half_compact",
    },
]

LINKS = [
    {"slug": "portal", "label": "Portal", "icon": "globe"},
    {"slug": "telegram", "label": "Telegram", "icon": "telegram"},
    {"slug": "facebook", "label": "Facebook", "icon": "facebook"},
    {"slug": "instagram", "label": "Instagram", "icon": "instagram"},
]


def gh_get(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "k4z3x0r-profile-renderer",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_latest_tag(owner: str, repo: str, fallback: str) -> str:
    try:
        data = gh_get(f"https://api.github.com/repos/{owner}/{repo}/releases/latest")
        tag = data.get("tag_name")
        if isinstance(tag, str) and tag.strip():
            return tag.strip()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError):
        pass
    return fallback


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def pill_width(text: str, char_w: float = 6.2, pad: float = 20.0) -> int:
    return max(54, int(round(len(text) * char_w + pad)))


def render_stats_cluster(right_x: float, baseline_y: float, stars: int, forks: int, color: str) -> str:
    """Render crisp cross-platform vector star, fork, and arrow icons aligned right."""
    s_txt = str(stars)
    f_txt = str(forks)
    s_w = len(s_txt) * 7.2
    f_w = len(f_txt) * 7.2

    # Build right-to-left so everything snaps cleanly to right_x
    arrow_x = right_x - 10
    cy = baseline_y - 4.2
    parts = [
        # Crisp diagonal arrow icon (10x10)
        f'    <g transform="translate({arrow_x:.1f}, {cy - 4.5:.1f})" fill="none" stroke="{color}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M 2 8 L 8 2 M 3.5 2 L 8 2 L 8 6.5"/>'
        f"</g>"
    ]

    cursor = arrow_x - 16
    if forks > 0:
        fork_text_x = cursor
        fork_icon_x = fork_text_x - f_w - 14
        parts.append(
            f'    <g transform="translate({fork_icon_x:.1f}, {cy - 5.5:.1f})" fill="none" stroke="{color}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round">'
            f'<circle cx="3" cy="2.5" r="1.4"/><circle cx="9" cy="2.5" r="1.4"/><circle cx="6" cy="9.5" r="1.4"/>'
            f'<path d="M 3 3.9 C 3 6.2 6 6 6 8.1 M 9 3.9 C 9 6.2 6 6 6 8.1"/>'
            f"</g>"
        )
        parts.append(
            f'    <text x="{fork_text_x:.1f}" y="{baseline_y:.1f}" text-anchor="end" fill="{color}" font-family="{MONO_FONT}" font-size="11.8" font-weight="500">{f_txt}</text>'
        )
        cursor = fork_icon_x - 14

    star_text_x = cursor
    star_icon_x = star_text_x - s_w - 15
    parts.append(
        f'    <g transform="translate({star_icon_x:.1f}, {cy - 5.5:.1f})" fill="none" stroke="{color}" stroke-width="1.2" stroke-linejoin="round">'
        f'<polygon points="6,1 7.55,4.15 11,4.65 8.5,7.08 9.09,10.5 6,8.88 2.91,10.5 3.5,7.08 1,4.65 4.45,4.15"/>'
        f"</g>"
    )
    parts.append(
        f'    <text x="{star_text_x:.1f}" y="{baseline_y:.1f}" text-anchor="end" fill="{color}" font-family="{MONO_FONT}" font-size="11.8" font-weight="500">{s_txt}</text>'
    )
    return "\n".join(parts)


def build_hero_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 920, 252

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Nguyễn Ngọc Anh Tú (k4z3x0r) — Profile Header">
  <title>Nguyễn Ngọc Anh Tú (k4z3x0r)</title>
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rim-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{t['rim']}" stop-opacity="{t['rim_opacity']}"/>
      <stop offset="56%" stop-color="{t['accent']}" stop-opacity="0.34"/>
      <stop offset="82%" stop-color="{t['rim']}" stop-opacity="{t['rim_opacity']}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="ambient-{theme_name}" cx="78%" cy="42%" r="48%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{'0.13' if theme_name == 'dark' else '0.08'}"/>
      <stop offset="58%" stop-color="{t['accent']}" stop-opacity="0.02"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots-{theme_name}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="10" cy="10" r="0.85" fill="{t['grid_dot']}" fill-opacity="{t['grid_op']}"/>
    </pattern>
    <radialGradient id="dot-fade-{theme_name}" cx="76%" cy="50%" r="54%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="70%" stop-color="#ffffff" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <mask id="dot-mask-{theme_name}">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#dot-fade-{theme_name})"/>
    </mask>
    <linearGradient id="plane-stroke-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.78"/>
      <stop offset="50%" stop-color="{t['border_strong']}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0.38"/>
    </linearGradient>
    <linearGradient id="plane-sheen-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{'0.14' if theme_name == 'dark' else '0.09'}"/>
      <stop offset="48%" stop-color="{t['glass_top']}" stop-opacity="{t['glass_top_op']}"/>
      <stop offset="100%" stop-color="{t['glass_top']}" stop-opacity="0.01"/>
    </linearGradient>
    <clipPath id="frame-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16"/>
    </clipPath>
  </defs>

  <style>
    .pulse {{ animation: breathe 5.5s ease-in-out infinite; }}
    .drift {{ animation: floatY 8s ease-in-out infinite; }}
    @keyframes breathe {{
      0%, 100% {{ opacity: 0.48; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes floatY {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-3px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .pulse, .drift {{ animation: none; }}
    }}
  </style>

  <!-- Base Surface -->
  <g clip-path="url(#frame-clip-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bg-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#ambient-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#dots-{theme_name})" mask="url(#dot-mask-{theme_name})"/>

    <!-- Top Specular Highlight Hairline -->
    <line x1="24" y1="1.2" x2="{w - 24}" y2="1.2" stroke="url(#rim-{theme_name})" stroke-width="1.2"/>

    <!-- Architectural Isometric Layered Glass Stack (Right Visual Anchor) -->
    <g transform="translate(736, 130)">
      <!-- Subtle vertical & horizontal reference axes -->
      <line x1="0" y1="-90" x2="0" y2="88" stroke="{t['line_soft']}" stroke-width="0.75" stroke-dasharray="2 4" opacity="0.7"/>
      <line x1="-116" y1="0" x2="116" y2="0" stroke="{t['line_soft']}" stroke-width="0.6" stroke-dasharray="2 5" opacity="0.38"/>

      <!-- Plane 1 (Bottom / Core Layer) -->
      <g transform="translate(0, 35)">
        <polygon points="0,-43 106,0 0,43 -106,0" fill="{t['glass_top']}" fill-opacity="{t['glass_bot_op']}" stroke="{t['border_strong']}" stroke-width="0.95"/>
        <line x1="-53" y1="-21.5" x2="53" y2="21.5" stroke="{t['line_soft']}" stroke-width="0.65" opacity="0.5"/>
        <line x1="53" y1="-21.5" x2="-53" y2="21.5" stroke="{t['line_soft']}" stroke-width="0.65" opacity="0.5"/>
      </g>

      <!-- Plane 2 (Middle / Runtime Layer) -->
      <g transform="translate(0, 0)">
        <polygon points="0,-43 106,0 0,43 -106,0" fill="{t['glass_top']}" fill-opacity="{t['glass_mid_op']}" stroke="{t['border_strong']}" stroke-width="1.05"/>
        <polygon points="0,-24 60,0 0,24 -60,0" fill="none" stroke="{t['accent']}" stroke-width="0.8" stroke-opacity="0.4"/>
        <circle cx="-60" cy="0" r="2.1" fill="{t['accent']}" fill-opacity="0.65"/>
        <circle cx="60" cy="0" r="2.1" fill="{t['accent']}" fill-opacity="0.65"/>
      </g>

      <!-- Plane 3 (Top / Precision Glass Layer — calm drift) -->
      <g class="drift">
        <g transform="translate(0, -35)">
          <polygon points="0,-43 106,0 0,43 -106,0" fill="url(#plane-sheen-{theme_name})" stroke="url(#plane-stroke-{theme_name})" stroke-width="1.25"/>
          <polygon points="0,-16.5 41,0 0,16.5 -41,0" fill="{t['accent']}" fill-opacity="{t['accent_fill_op']}" stroke="{t['accent']}" stroke-width="0.95" stroke-opacity="0.7"/>
          <line x1="0" y1="-43" x2="0" y2="-16.5" stroke="{t['accent']}" stroke-width="0.8" stroke-opacity="0.5"/>
          <line x1="0" y1="16.5" x2="0" y2="43" stroke="{t['accent']}" stroke-width="0.8" stroke-opacity="0.5"/>
          <circle cx="0" cy="0" r="6" fill="{t['accent']}" fill-opacity="0.16" class="pulse"/>
          <circle cx="0" cy="0" r="3" fill="{t['accent']}" class="pulse"/>
        </g>
      </g>

      <!-- Vertical Corner Alignment Pins -->
      <line x1="-106" y1="-35" x2="-106" y2="35" stroke="{t['line_soft']}" stroke-width="0.75" stroke-dasharray="2 3" opacity="0.6"/>
      <line x1="106" y1="-35" x2="106" y2="35" stroke="{t['line_soft']}" stroke-width="0.75" stroke-dasharray="2 3" opacity="0.6"/>
      <circle cx="0" cy="-78" r="1.9" fill="{t['ink_muted']}" opacity="0.7"/>
      <circle cx="0" cy="78" r="1.9" fill="{t['ink_muted']}" opacity="0.7"/>
    </g>

    <!-- Left Editorial Content -->
    <g transform="translate(40, 36)">
      <!-- Monogram Mark & Handle -->
      <g>
        <rect x="0" y="0" width="24" height="24" rx="6" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
        <path d="M 8 7 L 8 17 M 8 12 L 15.5 7 M 10.5 10.5 L 16 17" fill="none" stroke="{t['ink']}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="34" y="16" fill="{t['ink_sub']}" font-family="{MONO_FONT}" font-size="12.5" font-weight="600" letter-spacing="0.4">k4z3x0r</text>
        <circle cx="102" cy="12" r="1.5" fill="{t['ink_muted']}" opacity="0.65"/>
        <text x="114" y="16" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="12" font-weight="500">Vietnam · UTC+7</text>
      </g>

      <!-- Primary Display Name -->
      <text x="0" y="76" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="34" font-weight="700" letter-spacing="-0.8">Nguyễn Ngọc Anh Tú</text>

      <!-- Authentic Epigraph -->
      <text x="0" y="110" fill="{t['ink_sub']}" font-family="{SERIF_FONT}" font-size="17" font-style="italic">“how is the system used?”</text>

      <!-- Quiet Hairline Rule -->
      <line x1="0" y1="132" x2="468" y2="132" stroke="{t['divider']}" stroke-width="1"/>

      <!-- Grounded Focus Copy -->
      <text x="0" y="158" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="13" font-weight="400">Software developer building non-root Android patching suites, iOS network</text>
      <text x="0" y="178" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="13" font-weight="400">privacy rulesets, browser userscripts, and practical automation utilities.</text>
    </g>
  </g>

  <!-- Crisp Outer Border -->
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def build_kazexor_card(theme_name: str, meta: dict[str, Any], tag: str) -> str:
    t = THEMES[theme_name]
    w, h = 920, 168
    stars = int(meta.get("stargazers_count", 0))
    forks = int(meta.get("forks_count", 0))
    lang_color = LANG_COLORS[theme_name]["Java"]
    p_w = pill_width(tag)

    # Refined 8x4 modular patch matrix artwork
    matrix_rects = []
    opacities = [
        [0.14, 0.24, 0.42, 0.20, 0.68, 0.30, 0.18, 0.12],
        [0.22, 0.55, 0.28, 0.84, 0.32, 0.48, 0.22, 0.16],
        [0.16, 0.30, 0.74, 0.36, 0.26, 0.64, 0.34, 0.14],
        [0.10, 0.18, 0.25, 0.44, 0.52, 0.24, 0.16, 0.10],
    ]
    for r_idx, row in enumerate(opacities):
        for c_idx, op in enumerate(row):
            rx = 656 + c_idx * 28
            ry = 28 + r_idx * 28
            is_hi = op >= 0.62
            fill = t["accent"] if is_hi else t["grid_dot"]
            fill_op = f"{op * (0.40 if theme_name == 'dark' else 0.26):.2f}"
            stroke = t["accent"] if is_hi else t["border_strong"]
            stroke_op = f"{min(0.88, op):.2f}" if is_hi else "0.55"
            matrix_rects.append(
                f'    <rect x="{rx}" y="{ry}" width="21" height="21" rx="5" fill="{fill}" fill-opacity="{fill_op}" stroke="{stroke}" stroke-opacity="{stroke_op}" stroke-width="0.9"/>'
            )

    tag_x = 36 + 162

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="kazexor-patches — Featured Repository">
  <title>kazexor-patches ({esc(tag)})</title>
  <defs>
    <linearGradient id="bg-k-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rim-k-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['accent']}" stop-opacity="0.40"/>
      <stop offset="70%" stop-color="{t['rim']}" stop-opacity="{t['rim_opacity']}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="glow-k-{theme_name}" cx="86%" cy="50%" r="42%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{'0.10' if theme_name == 'dark' else '0.06'}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip-k-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip-k-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bg-k-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#glow-k-{theme_name})"/>
    <line x1="20" y1="1.1" x2="{w - 20}" y2="1.1" stroke="url(#rim-k-{theme_name})" stroke-width="1.2"/>

    <!-- Right Modular Patch Matrix -->
    <g>
{chr(10).join(matrix_rects)}
    </g>

    <!-- Left Content -->
    <text x="36" y="45" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="19.5" font-weight="700" letter-spacing="-0.4">kazexor-patches</text>

    <!-- Release Tag Pill -->
    <rect x="{tag_x}" y="27" width="{p_w}" height="22" rx="11" fill="{t['accent']}" fill-opacity="{t['accent_fill_op']}" stroke="{t['accent']}" stroke-opacity="{t['accent_stroke_op']}" stroke-width="0.9"/>
    <text x="{tag_x + p_w / 2:.1f}" y="41.5" text-anchor="middle" fill="{t['accent']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600">{esc(tag)}</text>

    <!-- Featured Label -->
    <rect x="{tag_x + p_w + 8}" y="27" width="68" height="22" rx="11" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="0.9"/>
    <text x="{tag_x + p_w + 42}" y="41.5" text-anchor="middle" fill="{t['pill_ink']}" font-family="{SANS_FONT}" font-size="10.5" font-weight="600">Featured</text>

    <!-- Description -->
    <text x="36" y="79" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="13.2" font-weight="400">Non-root Android patch suite for Morphe across 49+ apps, featuring</text>
    <text x="36" y="100" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="13.2" font-weight="400">the Aurora X0R adaptive UI, 200+ locales, CI gates &amp; SLSA releases.</text>

    <!-- Subtle Divider -->
    <line x1="36" y1="120" x2="612" y2="120" stroke="{t['divider']}" stroke-width="1"/>

    <!-- Footer Metadata -->
    <circle cx="42" cy="141" r="4" fill="{lang_color}"/>
    <text x="54" y="145" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="12" font-weight="500">Java · Kotlin</text>

{render_stats_cluster(612, 145, stars, forks, t['ink_muted'])}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def card_motif(slug: str, t: dict[str, str], w: int) -> str:
    """Whisper-quiet architectural geometric motif centered in a uniform 44x44 optical box."""
    cx = w - 50
    cy = 44
    stroke = t["border_strong"]
    acc = t["accent"]
    if slug == "ios":
        return f'''    <g transform="translate({cx}, {cy})" opacity="0.62">
      <circle cx="0" cy="0" r="20" fill="none" stroke="{stroke}" stroke-width="0.95"/>
      <circle cx="0" cy="0" r="12.5" fill="none" stroke="{stroke}" stroke-width="0.9" stroke-dasharray="3 3"/>
      <circle cx="0" cy="0" r="5.5" fill="none" stroke="{acc}" stroke-width="1.15"/>
      <circle cx="0" cy="0" r="2" fill="{acc}"/>
    </g>'''
    if slug == "gdrive":
        return f'''    <g transform="translate({cx - 20}, {cy - 13})" opacity="0.62">
      <line x1="3" y1="3" x2="36" y2="3" stroke="{stroke}" stroke-width="1.2" stroke-linecap="round"/>
      <line x1="10" y1="13" x2="40" y2="13" stroke="{acc}" stroke-width="1.35" stroke-linecap="round"/>
      <line x1="0" y1="23" x2="32" y2="23" stroke="{stroke}" stroke-width="1.2" stroke-linecap="round"/>
      <circle cx="40" cy="13" r="2.4" fill="{acc}"/>
      <circle cx="3" cy="3" r="1.5" fill="{stroke}"/>
      <circle cx="0" cy="23" r="1.5" fill="{stroke}"/>
    </g>'''
    if slug == "webfilm":
        return f'''    <g transform="translate({cx - 21}, {cy - 14})" opacity="0.62">
      <rect x="0" y="0" width="42" height="28" rx="6" fill="none" stroke="{stroke}" stroke-width="1.05"/>
      <polygon points="17,8.5 17,19.5 27.5,14" fill="none" stroke="{acc}" stroke-width="1.2" stroke-linejoin="round"/>
    </g>'''
    # vmware
    return f'''    <g transform="translate({cx - 17}, {cy - 16})" opacity="0.62">
      <rect x="0" y="10" width="22" height="22" rx="4.5" fill="none" stroke="{stroke}" stroke-width="1.05"/>
      <rect x="13" y="0" width="22" height="22" rx="4.5" fill="{t['surface']}" stroke="{acc}" stroke-width="1.15"/>
    </g>'''


def build_half_card(theme_name: str, spec: dict[str, Any], meta: dict[str, Any], tag: str) -> str:
    t = THEMES[theme_name]
    w = 452
    h = 168 if spec["layout"] == "half_tall" else 156
    stars = int(meta.get("stargazers_count", 0))
    forks = int(meta.get("forks_count", 0))
    lang_color = LANG_COLORS[theme_name].get(spec["lang_key"], t["ink_muted"])
    p_w = pill_width(tag)

    desc_y1 = 90 if h == 168 else 85
    desc_y2 = 110 if h == 168 else 104
    div_y = h - 46
    foot_y = h - 22
    tag_y = 48

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['title'])} repository card">
  <title>{esc(spec['title'])} ({esc(tag)})</title>
  <defs>
    <linearGradient id="bg-{spec['slug']}-{theme_name}" x1="0" y1="0" x2="0.6" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rim-{spec['slug']}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{t['rim']}" stop-opacity="{t['rim_opacity']}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clip-{spec['slug']}-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip-{spec['slug']}-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bg-{spec['slug']}-{theme_name})"/>
    <line x1="18" y1="1.1" x2="{w - 18}" y2="1.1" stroke="url(#rim-{spec['slug']}-{theme_name})" stroke-width="1.1"/>

{card_motif(spec['slug'], t, w)}

    <!-- Title & Version Pill -->
    <text x="28" y="38" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="16.5" font-weight="700" letter-spacing="-0.3">{esc(spec['title'])}</text>
    <rect x="28" y="{tag_y}" width="{p_w}" height="19" rx="9.5" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="0.85"/>
    <text x="{28 + p_w / 2:.1f}" y="{tag_y + 13}" text-anchor="middle" fill="{t['pill_ink']}" font-family="{MONO_FONT}" font-size="10" font-weight="600">{esc(tag)}</text>

    <!-- Description -->
    <text x="28" y="{desc_y1}" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="12.8" font-weight="400">{esc(spec['line1'])}</text>
    <text x="28" y="{desc_y2}" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="12.8" font-weight="400">{esc(spec['line2'])}</text>

    <!-- Divider -->
    <line x1="28" y1="{div_y}" x2="{w - 28}" y2="{div_y}" stroke="{t['divider']}" stroke-width="1"/>

    <!-- Footer -->
    <circle cx="34" cy="{foot_y - 4}" r="3.8" fill="{lang_color}"/>
    <text x="45" y="{foot_y}" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="12" font-weight="500">{esc(spec['stack'])}</text>

{render_stats_cluster(w - 28, foot_y, stars, forks, t['ink_muted'])}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def build_metrics_svg(theme_name: str, user: dict[str, Any], repos: list[dict[str, Any]]) -> str:
    t = THEMES[theme_name]
    w, h = 920, 114
    public_repos = [r for r in repos if not r.get("private", False)]
    project_repos = [r for r in public_repos if r.get("name") not in (OWNER, OWNER.upper(), ".github")]

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in public_repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in public_repos)
    followers = int(user.get("followers", 0))
    active_projects = len(project_repos)

    lang_counts: dict[str, int] = {}
    for r in project_repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
    sorted_langs = sorted(lang_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    total_lang = max(1, sum(v for _, v in sorted_langs))

    stats = [
        (str(total_stars), "Total stars"),
        (str(followers), "Followers"),
        (str(total_forks), "Public forks"),
        (str(active_projects), "Public projects"),
    ]

    cols_svg = []
    col_w = (w - 72) / 4.0
    for idx, (val, label) in enumerate(stats):
        cx = 36 + idx * col_w
        if idx > 0:
            cols_svg.append(
                f'    <line x1="{cx - 14:.1f}" y1="22" x2="{cx - 14:.1f}" y2="62" stroke="{t["divider"]}" stroke-width="1"/>'
            )
        cols_svg.append(
            f'    <text x="{cx:.1f}" y="44" fill="{t["ink"]}" font-family="{SANS_FONT}" font-size="24" font-weight="700" letter-spacing="-0.6">{esc(val)}</text>\n'
            f'    <text x="{cx:.1f}" y="62" fill="{t["ink_muted"]}" font-family="{SANS_FONT}" font-size="11.5" font-weight="500">{esc(label)}</text>'
        )

    bar_x = 36.0
    bar_w = float(w - 72)
    bar_y = 78
    segs = []
    legend = []
    cur_x = bar_x
    # Even optical spacing across legend items using native tspan kerning
    lx = 36.0
    for idx, (lang, cnt) in enumerate(sorted_langs):
        seg_w = (cnt / total_lang) * bar_w
        if idx == len(sorted_langs) - 1:
            seg_w = max(4.0, (bar_x + bar_w) - cur_x)
        color = LANG_COLORS[theme_name].get(lang, t["ink_muted"])
        segs.append(
            f'    <rect x="{cur_x:.1f}" y="{bar_y}" width="{max(2.0, seg_w - 3):.1f}" height="4" rx="2" fill="{color}"/>'
        )
        cur_x += seg_w
        pct = round((cnt / total_lang) * 100)
        legend.append(
            f'    <circle cx="{lx + 3:.1f}" cy="96" r="3" fill="{color}"/>'
            f'<text x="{lx + 12:.1f}" y="99.5" fill="{t["ink_sub"]}" font-family="{SANS_FONT}" font-size="11.2" font-weight="500">'
            f'{esc(lang)}<tspan dx="6" fill="{t["ink_muted"]}" font-family="{MONO_FONT}" font-size="10.5">{pct}%</tspan></text>'
        )
        lx += max(96.0, len(lang) * 6.5 + 62.0)

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="k4z3x0r GitHub Overview Metrics">
  <title>GitHub Overview</title>
  <defs>
    <linearGradient id="bg-m-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rim-m-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['rim']}" stop-opacity="{t['rim_opacity']}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clip-m-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip-m-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bg-m-{theme_name})"/>
    <line x1="20" y1="1.1" x2="{w - 20}" y2="1.1" stroke="url(#rim-m-{theme_name})" stroke-width="1.1"/>

{chr(10).join(cols_svg)}

    <rect x="{bar_x:.1f}" y="{bar_y}" width="{bar_w:.1f}" height="4" rx="2" fill="{t['bar_track']}"/>
{chr(10).join(segs)}
{chr(10).join(legend)}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def link_icon_svg(icon: str, stroke: str) -> str:
    if icon == "globe":
        return (
            f'<circle cx="9" cy="9" r="7" fill="none" stroke="{stroke}" stroke-width="1.4"/>'
            f'<ellipse cx="9" cy="9" rx="3.2" ry="7" fill="none" stroke="{stroke}" stroke-width="1.2"/>'
            f'<line x1="2.2" y1="9" x2="15.8" y2="9" stroke="{stroke}" stroke-width="1.2"/>'
        )
    if icon == "telegram":
        return (
            f'<path d="M 16 2.5 L 2 8.3 L 7.4 10.4 L 14 5.2 L 9.4 11.7 L 9.4 15.5 L 12 12.8 L 14.8 14.8 Z" '
            f'fill="none" stroke="{stroke}" stroke-width="1.35" stroke-linejoin="round" stroke-linecap="round"/>'
        )
    if icon == "facebook":
        return (
            f'<rect x="2" y="2" width="14" height="14" rx="3.5" fill="none" stroke="{stroke}" stroke-width="1.35"/>'
            f'<path d="M 10 15.5 L 10 9.2 L 12.2 9.2 M 10 9.2 L 8 9.2 M 10 9.2 L 10 7.1 C 10 6.1 10.6 5.5 11.8 5.5 L 12.6 5.5" '
            f'fill="none" stroke="{stroke}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    # instagram
    return (
        f'<rect x="2" y="2" width="14" height="14" rx="4" fill="none" stroke="{stroke}" stroke-width="1.35"/>'
        f'<circle cx="9" cy="9" r="3.2" fill="none" stroke="{stroke}" stroke-width="1.35"/>'
        f'<circle cx="13" cy="5" r="0.95" fill="{stroke}"/>'
    )


def build_link_pill(theme_name: str, spec: dict[str, str]) -> str:
    t = THEMES[theme_name]
    w, h = 218, 46
    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['label'])}">
  <title>{esc(spec['label'])}</title>
  <defs>
    <linearGradient id="bg-l-{spec['slug']}-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rim-l-{spec['slug']}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['rim']}" stop-opacity="{t['rim_opacity']}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="url(#bg-l-{spec['slug']}-{theme_name})" stroke="{t['border']}" stroke-width="1"/>
  <line x1="14" y1="1.1" x2="{w - 14}" y2="1.1" stroke="url(#rim-l-{spec['slug']}-{theme_name})" stroke-width="1"/>

  <g transform="translate(16, 14)">
    {link_icon_svg(spec['icon'], t['ink_sub'])}
  </g>
  <text x="44" y="27.5" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="13" font-weight="600">{esc(spec['label'])}</text>
  <g transform="translate({w - 25}, 18)" fill="none" stroke="{t['ink_muted']}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">
    <path d="M 2 8 L 8 2 M 3.5 2 L 8 2 L 8 6.5"/>
  </g>
</svg>
'''


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    assets = root / "assets"
    assets.mkdir(exist_ok=True)

    user = gh_get(f"https://api.github.com/users/{OWNER}")
    repos = gh_get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner")
    by_name = {r["name"]: r for r in repos}

    tags: dict[str, str] = {}
    for spec in PROJECTS:
        tags[spec["repo"]] = fetch_latest_tag(OWNER, spec["repo"], spec["fallback_tag"])

    written = 0
    for theme_name in ("dark", "light"):
        (assets / f"hero-{theme_name}.svg").write_text(build_hero_svg(theme_name), encoding="utf-8")
        written += 1

        for spec in PROJECTS:
            meta = by_name.get(spec["repo"], {})
            tag = tags[spec["repo"]]
            if spec["layout"] == "wide":
                svg = build_kazexor_card(theme_name, meta, tag)
            else:
                svg = build_half_card(theme_name, spec, meta, tag)
            (assets / f"card-{spec['slug']}-{theme_name}.svg").write_text(svg, encoding="utf-8")
            written += 1

        (assets / f"metrics-{theme_name}.svg").write_text(
            build_metrics_svg(theme_name, user, repos), encoding="utf-8"
        )
        written += 1

        for link in LINKS:
            (assets / f"link-{link['slug']}-{theme_name}.svg").write_text(
                build_link_pill(theme_name, link), encoding="utf-8"
            )
            written += 1

    print(f"OK: Generated {written} dual-theme architectural SVG assets for {OWNER}.")


if __name__ == "__main__":
    main()
