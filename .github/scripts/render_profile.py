#!/usr/bin/env python3
"""Generate the K4Z3X0R Living 3D Isometric Contribution Monolith & Dock (Dark & Light)."""

from __future__ import annotations

import datetime
import html
import json
import math
import os
import urllib.request
from pathlib import Path
from typing import Any

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "k4z3x0r")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

SANS_FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Inter','Segoe UI',Helvetica,Arial,sans-serif"
SERIF_FONT = "Georgia,'Iowan Old Style','Times New Roman',serif"
MONO_FONT = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER) {
      nodes {
        stargazerCount
        forkCount
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "bg_top": "#0e1118",
        "bg_mid": "#0a0d13",
        "bg_bot": "#07090e",
        "border": "#222733",
        "border_soft": "#191e28",
        "rim": "#ffffff",
        "rim_op": "0.14",
        "gold": "#e6c687",
        "gold_deep": "#b98e42",
        "gold_glow_op": "0.17",
        "ink": "#f3f5f8",
        "ink_sub": "#9ba3b0",
        "ink_muted": "#626b7a",
        "ink_faint": "#3b4250",
        "divider": "#1c212c",
        "plinth_top": "#0d1017",
        "plinth_left": "#06080c",
        "plinth_right": "#0a0d14",
        "plinth_stroke": "#252b38",
        "shadow_op": "0.55",
        "dot_color": "#94a3b8",
        "dot_op": "0.08",
        "pill_bg_top": "#12161f",
        "pill_bg_bot": "#0b0e14",
        "tiers": [
            # (top_fill, left_fill, right_fill, ridge_stroke, ridge_op)
            ("#131822", "#0c0f16", "#10141d", "#1e2533", "0.70"),  # 0: flush obsidian tile
            ("#222938", "#131722", "#1a202e", "#323c50", "0.75"),  # 1: basalt low
            ("#394457", "#1e2532", "#2b3446", "#56657e", "0.80"),  # 2: dark brushed titanium
            ("#7e8da3", "#343e4f", "#546278", "#c2cfdf", "0.85"),  # 3: burnished platinum
            ("#f0d396", "#7c5b24", "#b88a3c", "#fff0cb", "0.95"),  # 4: liquid champagne gold
        ],
    },
    "light": {
        "bg_top": "#fdfcfa",
        "bg_mid": "#f8f6f2",
        "bg_bot": "#f2efe9",
        "border": "#ddd8ce",
        "border_soft": "#e8e3da",
        "rim": "#ffffff",
        "rim_op": "0.95",
        "gold": "#b68129",
        "gold_deep": "#8b5f19",
        "gold_glow_op": "0.10",
        "ink": "#14161a",
        "ink_sub": "#4f5561",
        "ink_muted": "#7c828f",
        "ink_faint": "#b5b0a6",
        "divider": "#e5e0d7",
        "plinth_top": "#eae6de",
        "plinth_left": "#cbc5b9",
        "plinth_right": "#dcd7cc",
        "plinth_stroke": "#cfc9bc",
        "shadow_op": "0.14",
        "dot_color": "#78716c",
        "dot_op": "0.11",
        "pill_bg_top": "#ffffff",
        "pill_bg_bot": "#f6f3ee",
        "tiers": [
            ("#ece8e0", "#ddd8ce", "#e4dfd6", "#dad4c9", "0.85"),  # 0: etched alabaster
            ("#d9d5cc", "#b6b1a7", "#c9c4ba", "#e8e4dc", "0.85"),  # 1: pale limestone
            ("#a7aeb9", "#727a88", "#8e96a4", "#cdd3dc", "0.80"),  # 2: satin pewter
            ("#4e596b", "#2a323f", "#3d4758", "#8d99ab", "0.80"),  # 3: architectural graphite
            ("#e3ba6a", "#8a601d", "#ba8834", "#fae4b2", "0.95"),  # 4: satin gallery bronze-gold
        ],
    },
}

LINKS = [
    {"slug": "portal", "label": "Portal", "icon": "globe"},
    {"slug": "telegram", "label": "Telegram", "icon": "telegram"},
    {"slug": "facebook", "label": "Facebook", "icon": "facebook"},
    {"slug": "instagram", "label": "Instagram", "icon": "instagram"},
]


def fetch_github_data() -> dict[str, Any]:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required for GraphQL contribution calendar queries.")
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": OWNER}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "k4z3x0r-monolith-renderer",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def tier_index(count: int, max_c: int) -> int:
    if count <= 0:
        return 0
    if count >= max(45, int(max_c * 0.13)):
        return 4
    if count >= 15:
        return 3
    if count >= 5:
        return 2
    return 1


def pillar_height(count: int, max_c: int) -> float:
    if count <= 0:
        return 0.0
    norm = math.log1p(count) / math.log1p(max(1, max_c))
    return 6.5 + 168.0 * (norm ** 1.75)


def fmt_pts(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def build_monolith_svg(theme_name: str, data: dict[str, Any]) -> str:
    t = THEMES[theme_name]
    w_svg, h_svg = 920, 560

    cal = data["contributionsCollection"]["contributionCalendar"]
    all_weeks = cal["weeks"]
    weeks = all_weeks[-52:] if len(all_weeks) >= 52 else all_weeks
    n_weeks = len(weeks)

    # Compute real summary telemetry
    total_contribs = int(cal["totalContributions"])
    followers = int(data["followers"]["totalCount"])
    total_stars = sum(int(n["stargazerCount"]) for n in data["repositories"]["nodes"])

    active_days = sum(
        1
        for wk in all_weeks
        for day in wk["contributionDays"]
        if int(day["contributionCount"]) > 0
    )
    max_count = 1
    peak_info = (0, 0, 0, "")  # (count, wi, di, date)
    grid: list[list[tuple[int, str]]] = []
    for wi, wk in enumerate(weeks):
        days = wk["contributionDays"]
        col: list[tuple[int, str]] = []
        for di in range(7):
            if di < len(days):
                cnt = int(days[di]["contributionCount"])
                dt = str(days[di]["date"])
            else:
                cnt, dt = 0, ""
            if cnt > max_count:
                max_count = cnt
            if cnt > peak_info[0]:
                peak_info = (cnt, wi, di, dt)
            col.append((cnt, dt))
        grid.append(col)

    # Extract year span from calendar
    first_date = weeks[0]["contributionDays"][0]["date"]
    last_date = weeks[-1]["contributionDays"][-1]["date"]
    year_span = f"{first_date[:4]} — {last_date[:4]}" if first_date[:4] != last_date[:4] else last_date[:4]

    # Isometric panoramic axonometric basis
    # u = week vector (52 steps right & gently up-right)
    # v = day vector (7 steps down-right & forward)
    ux, uy = 13.75, -2.35
    vx, vy = 14.35, 9.15
    ox, oy = 64.0, 412.0

    def proj(wf: float, df: float) -> tuple[float, float]:
        return (ox + wf * ux + df * vx, oy + wf * uy + df * vy)

    # Architectural plinth polygon (with subtle margin around the 52x7 tiles)
    pad_w = 0.85
    pad_d = 0.72
    plinth_thick = 15.0
    pb_back = proj(n_weeks - 1 + pad_w, -pad_d)
    pb_right = proj(n_weeks - 1 + pad_w, 6 + pad_d)
    pb_front = proj(-pad_w, 6 + pad_d)
    pb_left = proj(-pad_w, -pad_d)

    plinth_top_pts = [pb_back, pb_right, pb_front, pb_left]
    plinth_left_pts = [
        pb_left,
        pb_front,
        (pb_front[0], pb_front[1] + plinth_thick),
        (pb_left[0], pb_left[1] + plinth_thick),
    ]
    plinth_right_pts = [
        pb_front,
        pb_right,
        (pb_right[0], pb_right[1] + plinth_thick),
        (pb_front[0], pb_front[1] + plinth_thick),
    ]
    shadow_pts = [(x, y + plinth_thick + 8.0) for (x, y) in plinth_top_pts]

    # Subtle month engravings at evenly spaced calendar month starts along front-right plinth bevel
    month_labels_svg: list[str] = []
    target_months = {1, 3, 5, 7, 9, 11}
    seen_ym: set[tuple[int, int]] = set()
    for wi in range(n_weeks):
        dt_str = grid[wi][0][1]
        if not dt_str:
            continue
        d_obj = datetime.date.fromisoformat(dt_str)
        ym = (d_obj.year, d_obj.month)
        if d_obj.month in target_months and ym not in seen_ym and wi >= 2 and wi <= n_weeks - 2:
            seen_ym.add(ym)
            m_abbr = d_obj.strftime("%b").upper()
            mx, my = proj(float(wi), 6 + pad_d + 0.35)
            month_labels_svg.append(
                f'    <text x="{mx:.1f}" y="{my + plinth_thick + 14:.1f}" text-anchor="middle" fill="{t["ink_faint"]}" '
                f'font-family="{MONO_FONT}" font-size="8.4" font-weight="600" letter-spacing="1.4">{m_abbr}</text>'
            )

    # Precompute tile half-extents (gap factor 0.84 for crisp architectural grooves)
    g = 0.415
    dux, duy = g * ux, g * uy
    dvx, dvy = g * vx, g * vy

    # Painter's Algorithm: back-to-front => wi descending (51..0), di ascending (0..6)
    pillars_svg: list[str] = []
    gold_halos_svg: list[str] = []
    peak_top_xy = (0.0, 0.0)

    for wi in range(n_weeks - 1, -1, -1):
        for di in range(7):
            cnt, _ = grid[wi][di]
            cx, cy = proj(float(wi), float(di))
            h_p = pillar_height(cnt, max_count)
            ti = tier_index(cnt, max_count)
            top_c, left_c, right_c, ridge_c, ridge_op = t["tiers"][ti]

            # 4 base vertices of tile
            p_back = (cx + dux - dvx, cy + duy - dvy)
            p_right = (cx + dux + dvx, cy + duy + dvy)
            p_front = (cx - dux + dvx, cy - duy + dvy)
            p_left = (cx - dux - dvx, cy - duy - dvy)

            if h_p <= 0.0:
                # Recessed matte plinth tile
                pillars_svg.append(
                    f'    <polygon points="{fmt_pts([p_back, p_right, p_front, p_left])}" '
                    f'fill="{top_c}" stroke="{ridge_c}" stroke-width="0.45" stroke-opacity="{ridge_op}"/>'
                )
            else:
                t_back = (p_back[0], p_back[1] - h_p)
                t_right = (p_right[0], p_right[1] - h_p)
                t_front = (p_front[0], p_front[1] - h_p)
                t_left = (p_left[0], p_left[1] - h_p)

                top_fill = f"url(#gold-cap-{theme_name})" if ti == 4 else top_c
                right_fill = f"url(#gold-side-{theme_name})" if ti == 4 else right_c

                # Left-front face (shadow), Right-front face (mid), Top cap (lit)
                pillars_svg.append(
                    f'    <g>'
                    f'<polygon points="{fmt_pts([t_left, t_front, p_front, p_left])}" fill="{left_c}"/>'
                    f'<polygon points="{fmt_pts([t_front, t_right, p_right, p_front])}" fill="{right_fill}"/>'
                    f'<polygon points="{fmt_pts([t_back, t_right, t_front, t_left])}" fill="{top_fill}"/>'
                    f'<polyline points="{fmt_pts([t_left, t_back, t_right])}" fill="none" stroke="{ridge_c}" stroke-width="0.65" stroke-opacity="{ridge_op}"/>'
                    f'<line x1="{t_front[0]:.1f}" y1="{t_front[1]:.1f}" x2="{p_front[0]:.1f}" y2="{p_front[1]:.1f}" stroke="{ridge_c}" stroke-width="0.4" stroke-opacity="0.32"/>'
                    f'</g>'
                )

                if ti == 4:
                    # Subtle warm gallery light puddle on the summit
                    gold_halos_svg.append(
                        f'    <circle cx="{cx:.1f}" cy="{cy - h_p:.1f}" r="18" fill="url(#peak-halo-{theme_name})" class="breathe"/>'
                    )

                if wi == peak_info[1] and di == peak_info[2]:
                    peak_top_xy = (cx, cy - h_p)

    # Architectural elevation callout pin directly above the undisputed highest spire
    px, py = peak_top_xy
    peak_date_fmt = (
        datetime.date.fromisoformat(peak_info[3]).strftime("%b %d").upper()
        if peak_info[3]
        else ""
    )
    callout_y = max(112.0, py - 32.0)
    callout_svg = f'''    <g>
      <line x1="{px:.1f}" y1="{py - 4:.1f}" x2="{px:.1f}" y2="{callout_y + 10.5:.1f}" stroke="{t['gold']}" stroke-width="0.95" stroke-dasharray="2 2.5" opacity="0.85"/>
      <circle cx="{px:.1f}" cy="{py - 3:.1f}" r="2.3" fill="{t['gold']}" class="breathe"/>
      <rect x="{px - 63:.1f}" y="{callout_y - 11:.1f}" width="126" height="21" rx="10.5" fill="{t['pill_bg_top']}" fill-opacity="0.94" stroke="{t['gold']}" stroke-opacity="0.50" stroke-width="0.9"/>
      <text x="{px:.1f}" y="{callout_y + 3:.1f}" text-anchor="middle" fill="{t['gold']}" font-family="{MONO_FONT}" font-size="9.2" font-weight="600" letter-spacing="0.9">PEAK {peak_info[0]} · {peak_date_fmt}</text>
    </g>'''

    # Legend 5 isometric diamonds flush with right margin (x = 876)
    peak_str = str(peak_info[0])
    peak_w = len(peak_str) * 6.0
    legend_right_x = 876.0 - peak_w - 14.0
    legend_diamonds = []
    for idx, tier in enumerate(t["tiers"]):
        lx = legend_right_x - (4 - idx) * 18.0
        ly = 534
        legend_diamonds.append(
            f'    <polygon points="{lx:.1f},{ly - 4.5} {lx + 6.5:.1f},{ly} {lx:.1f},{ly + 4.5} {lx - 6.5:.1f},{ly}" '
            f'fill="{tier[0]}" stroke="{tier[3]}" stroke-width="0.55" stroke-opacity="0.75"/>'
        )
    legend_zero_x = legend_right_x - 4 * 18.0 - 15.0

    # 3 quiet monumental metrics under the quote
    stat_items = [
        (f"{total_contribs:,}", "contributions"),
        (f"{active_days}", "active days"),
        (f"{total_stars:,}", "stars"),
        (f"{followers:,}", "followers"),
    ]
    stats_svg = []
    for idx, (val, lbl) in enumerate(stat_items):
        sx = 44 + idx * 102
        if idx > 0:
            stats_svg.append(
                f'      <line x1="{sx - 16}" y1="158" x2="{sx - 16}" y2="192" stroke="{t["divider"]}" stroke-width="1"/>'
            )
        val_color = t["gold"] if idx == 0 else t["ink"]
        stats_svg.append(
            f'      <text x="{sx}" y="177" fill="{val_color}" font-family="{SANS_FONT}" font-size="20" font-weight="700" letter-spacing="-0.4">{esc(val)}</text>\n'
            f'      <text x="{sx}" y="193" fill="{t["ink_muted"]}" font-family="{SANS_FONT}" font-size="10.5" font-weight="500">{esc(lbl)}</text>'
        )

    return f'''<svg viewBox="0 0 {w_svg} {h_svg}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Nguyễn Ngọc Anh Tú (k4z3x0r) — Living 3D Contribution Monolith">
  <title>Nguyễn Ngọc Anh Tú (k4z3x0r) — Living 3D Contribution Monolith</title>
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="55%" stop-color="{t['bg_mid']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>

    <linearGradient id="rim-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="20%" stop-color="{t['rim']}" stop-opacity="{t['rim_op']}"/>
      <stop offset="68%" stop-color="{t['gold']}" stop-opacity="0.48"/>
      <stop offset="86%" stop-color="{t['rim']}" stop-opacity="{t['rim_op']}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>

    <radialGradient id="studio-spot-{theme_name}" cx="78%" cy="42%" r="44%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="{t['gold_glow_op']}"/>
      <stop offset="48%" stop-color="{t['gold']}" stop-opacity="0.035"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="peak-halo-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="{'0.34' if theme_name == 'dark' else '0.18'}"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="gold-cap-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{'#fff0c7' if theme_name == 'dark' else '#f4d38d'}"/>
      <stop offset="55%" stop-color="{'#e7c47a' if theme_name == 'dark' else '#dfb25c'}"/>
      <stop offset="100%" stop-color="{'#c89844' if theme_name == 'dark' else '#bd8a31'}"/>
    </linearGradient>

    <linearGradient id="gold-side-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{'#d0a352' if theme_name == 'dark' else '#c9963d'}"/>
      <stop offset="100%" stop-color="{'#6d4f1d' if theme_name == 'dark' else '#7d5618'}"/>
    </linearGradient>

    <linearGradient id="sheen-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['gold']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['gold']}" stop-opacity="{'0.055' if theme_name == 'dark' else '0.045'}"/>
      <stop offset="100%" stop-color="{t['gold']}" stop-opacity="0"/>
    </linearGradient>

    <pattern id="micro-grid-{theme_name}" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="11" cy="11" r="0.75" fill="{t['dot_color']}" fill-opacity="{t['dot_op']}"/>
    </pattern>

    <radialGradient id="grid-fade-{theme_name}" cx="68%" cy="48%" r="58%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="75%" stop-color="#ffffff" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <mask id="grid-mask-{theme_name}">
      <rect x="0" y="0" width="{w_svg}" height="{h_svg}" fill="url(#grid-fade-{theme_name})"/>
    </mask>

    <filter id="plinth-shadow-{theme_name}" x="-10%" y="-20%" width="120%" height="150%">
      <feGaussianBlur stdDeviation="10"/>
    </filter>

    <clipPath id="monolith-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="{w_svg - 1}" height="{h_svg - 1}" rx="16"/>
    </clipPath>
  </defs>

  <style>
    .breathe {{ animation: pulseSoft 5.4s ease-in-out infinite; }}
    .sweep {{ animation: glide 14s linear infinite; }}
    @keyframes pulseSoft {{
      0%, 100% {{ opacity: 0.55; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes glide {{
      0% {{ transform: translateX(-340px); }}
      100% {{ transform: translateX(1260px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .breathe, .sweep {{ animation: none; }}
    }}
  </style>

  <g clip-path="url(#monolith-clip-{theme_name})">
    <!-- Gallery Background & Studio Spotlight -->
    <rect x="0" y="0" width="{w_svg}" height="{h_svg}" fill="url(#bg-{theme_name})"/>
    <rect x="0" y="0" width="{w_svg}" height="{h_svg}" fill="url(#studio-spot-{theme_name})"/>
    <rect x="0" y="0" width="{w_svg}" height="{h_svg}" fill="url(#micro-grid-{theme_name})" mask="url(#grid-mask-{theme_name})"/>

    <!-- Whisper-slow gallery light sweep -->
    <rect x="0" y="0" width="240" height="{h_svg}" fill="url(#sheen-{theme_name})" class="sweep"/>

    <!-- Top Specular Bezel Rim -->
    <line x1="24" y1="1.2" x2="{w_svg - 24}" y2="1.2" stroke="url(#rim-{theme_name})" stroke-width="1.2"/>

    <!-- Top Architectural Colophon Bar -->
    <g>
      <!-- Faceted K Monogram Emblem -->
      <polygon points="56,28 68,35 68,49 56,56 44,49 44,35" fill="{t['pill_bg_top']}" stroke="{t['gold']}" stroke-opacity="0.55" stroke-width="1"/>
      <path d="M 52.5 36.5 L 52.5 47.5 M 52.5 42 L 59.5 36.5 M 55 40.5 L 60 47.5" fill="none" stroke="{t['ink']}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="80" y="45.5" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="11.5" font-weight="700" letter-spacing="2.6">K4Z3X0R</text>
      <circle cx="164" cy="42" r="1.4" fill="{t['gold']}" opacity="0.75"/>
      <text x="176" y="45.5" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5" letter-spacing="0.8">{esc(year_span)}</text>

      <text x="876" y="45.5" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10" letter-spacing="1.4">10°46′N · 106°42′E · UTC+7</text>
      <line x1="44" y1="68" x2="876" y2="68" stroke="{t['divider']}" stroke-width="0.9"/>
    </g>

    <!-- Upper-Left Monumental Editorial Identity -->
    <g>
      <text x="44" y="114" fill="{t['ink']}" font-family="{SANS_FONT}" font-size="35" font-weight="700" letter-spacing="-0.9">Nguyễn Ngọc Anh Tú</text>
      <text x="44" y="143" fill="{t['ink_sub']}" font-family="{SERIF_FONT}" font-size="17.5" font-style="italic">“how is the system used?”</text>
{chr(10).join(stats_svg)}
    </g>

    <!-- Architectural Plinth Cast Shadow -->
    <polygon points="{fmt_pts(shadow_pts)}" fill="#000000" fill-opacity="{t['shadow_op']}" filter="url(#plinth-shadow-{theme_name})"/>

    <!-- Extruded Architectural Plinth Slab -->
    <g>
      <polygon points="{fmt_pts(plinth_left_pts)}" fill="{t['plinth_left']}"/>
      <polygon points="{fmt_pts(plinth_right_pts)}" fill="{t['plinth_right']}"/>
      <polygon points="{fmt_pts(plinth_top_pts)}" fill="{t['plinth_top']}" stroke="{t['plinth_stroke']}" stroke-width="0.9"/>
      <polyline points="{fmt_pts([pb_left, pb_front, pb_right])}" fill="none" stroke="{t['gold']}" stroke-opacity="0.22" stroke-width="0.85"/>
    </g>

    <!-- Month Engravings along Plinth Bevel -->
{chr(10).join(month_labels_svg)}

    <!-- 3D Sculptural 365-Day Contribution Monoliths (Exact Painter's Order) -->
    <g>
{chr(10).join(pillars_svg)}
    </g>

    <!-- Summit Golden Ambient Halos -->
    <g>
{chr(10).join(gold_halos_svg)}
    </g>

    <!-- Highest Spire Architectural Callout -->
{callout_svg}

    <!-- Gallery Placard Footer -->
    <line x1="44" y1="514" x2="876" y2="514" stroke="{t['divider']}" stroke-width="0.9"/>
    <text x="44" y="538" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" letter-spacing="1.4">SCULPTED FROM 365 DAYS OF LIVE GITHUB ACTIVITY</text>
    <text x="{legend_zero_x:.1f}" y="538" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.2" letter-spacing="0.8">0</text>
{chr(10).join(legend_diamonds)}
    <text x="876" y="538" text-anchor="end" fill="{t['gold']}" font-family="{MONO_FONT}" font-size="9.2" font-weight="600" letter-spacing="0.6">{peak_info[0]}</text>
  </g>

  <!-- Crisp Precision Outer Border -->
  <rect x="0.5" y="0.5" width="{w_svg - 1}" height="{h_svg - 1}" rx="16" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def link_icon_svg(icon: str, stroke: str) -> str:
    if icon == "globe":
        return (
            f'<circle cx="9" cy="9" r="7" fill="none" stroke="{stroke}" stroke-width="1.35"/>'
            f'<ellipse cx="9" cy="9" rx="3.2" ry="7" fill="none" stroke="{stroke}" stroke-width="1.15"/>'
            f'<line x1="2.2" y1="9" x2="15.8" y2="9" stroke="{stroke}" stroke-width="1.15"/>'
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
            f'fill="none" stroke="{stroke}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>'
        )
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
      <stop offset="0%" stop-color="{t['pill_bg_top']}"/>
      <stop offset="100%" stop-color="{t['pill_bg_bot']}"/>
    </linearGradient>
    <linearGradient id="rim-l-{spec['slug']}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['gold']}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="url(#bg-l-{spec['slug']}-{theme_name})" stroke="{t['border']}" stroke-width="1"/>
  <line x1="16" y1="1.1" x2="{w - 16}" y2="1.1" stroke="url(#rim-l-{spec['slug']}-{theme_name})" stroke-width="1"/>

  <g transform="translate(16, 14)">
    {link_icon_svg(spec['icon'], t['gold'])}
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

    data = fetch_github_data()
    written = 0
    for theme_name in ("dark", "light"):
        (assets / f"monolith-{theme_name}.svg").write_text(
            build_monolith_svg(theme_name, data), encoding="utf-8"
        )
        written += 1

        for link in LINKS:
            (assets / f"link-{link['slug']}-{theme_name}.svg").write_text(
                build_link_pill(theme_name, link), encoding="utf-8"
            )
            written += 1

    print(f"OK: Generated {written} living 3D monolith & dock SVGs for {OWNER}.")


if __name__ == "__main__":
    main()
