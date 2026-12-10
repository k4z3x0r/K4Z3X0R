#!/usr/bin/env python3
"""Generate K4Z3X0R Prism Optics dual-theme (dark & light) GitHub profile SVGs."""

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

DISPLAY_FONT = (
    "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI Variable Display',"
    "'Inter','Segoe UI',Helvetica,Arial,sans-serif"
)
SANS_FONT = (
    "-apple-system,BlinkMacSystemFont,'SF Pro Text','Segoe UI Variable Text',"
    "'Inter','Segoe UI',Helvetica,Arial,sans-serif"
)
MONO_FONT = (
    "'JetBrains Mono','Cascadia Code',ui-monospace,'SFMono-Regular',"
    "Menlo,Consolas,monospace"
)

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    bio
    location
    followers { totalCount }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        forkCount
        primaryLanguage {
          name
          color
        }
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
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
        "canvas_top": "#0b101b",
        "canvas_mid": "#090d16",
        "canvas_bot": "#070a11",
        "card_top": "#0e1421",
        "card_bot": "#0a0f19",
        "surface": "#121a2a",
        "surface_soft": "#162033",
        "border": "#1e293b",
        "border_hi": "#2e3d56",
        "divider": "#192336",
        "rim": "#ffffff",
        "rim_op": "0.14",
        "ink": "#f8fafc",
        "ink_soft": "#cbd5e1",
        "ink_sub": "#94a3b8",
        "ink_muted": "#64748b",
        "ink_faint": "#475569",
        "grid_line": "#1e293b",
        "grid_dot": "#64748b",
        "dot_op": "0.14",
        "cyan": "#38e8ff",
        "violet": "#a78bfa",
        "indigo": "#818cf8",
        "rose": "#fb7185",
        "emerald": "#34d399",
        "amber": "#fbbf24",
        "sky": "#38bdf8",
        "prism_glass_1": "#e2f5ff",
        "prism_glass_2": "#93c5fd",
        "prism_glass_3": "#312e81",
        "prism_edge": "#bae6fd",
        "bar_track": "#161f30",
        "badge_bg": "#111a2b",
        "badge_stroke": "#22314a",
        "heat": ["#131c2c", "#16354d", "#186284", "#289cc4", "#38e8ff"],
        "lang_palette": {
            "Java": "#f59e0b",
            "Kotlin": "#a78bfa",
            "JavaScript": "#38e8ff",
            "Python": "#34d399",
            "HTML": "#fb7185",
            "Shell": "#60a5fa",
            "TypeScript": "#38bdf8",
            "C": "#94a3b8",
        },
        "bloom_op": "0.18",
        "bloom_card_op": "0.16",
        "is_dark": True,
    },
    "light": {
        "canvas_top": "#ffffff",
        "canvas_mid": "#fafcff",
        "canvas_bot": "#f3f6fb",
        "card_top": "#ffffff",
        "card_bot": "#f8fafd",
        "surface": "#f1f5f9",
        "surface_soft": "#e9eff7",
        "border": "#dde5f0",
        "border_hi": "#c5d1e2",
        "divider": "#e6ecf4",
        "rim": "#ffffff",
        "rim_op": "0.95",
        "ink": "#0f172a",
        "ink_soft": "#334155",
        "ink_sub": "#475569",
        "ink_muted": "#64748b",
        "ink_faint": "#94a3b8",
        "grid_line": "#e2e8f0",
        "grid_dot": "#94a3b8",
        "dot_op": "0.20",
        "cyan": "#0284c7",
        "violet": "#7c3aed",
        "indigo": "#4f46e5",
        "rose": "#e11d48",
        "emerald": "#059669",
        "amber": "#d97706",
        "sky": "#0284c7",
        "prism_glass_1": "#ffffff",
        "prism_glass_2": "#dbeafe",
        "prism_glass_3": "#c7d2fe",
        "prism_edge": "#6366f1",
        "bar_track": "#e6edf5",
        "badge_bg": "#f1f5f9",
        "badge_stroke": "#d8e1ee",
        "heat": ["#e8eef6", "#bae6fd", "#60a5fa", "#4f46e5", "#0284c7"],
        "lang_palette": {
            "Java": "#d97706",
            "Kotlin": "#7c3aed",
            "JavaScript": "#0284c7",
            "Python": "#059669",
            "HTML": "#e11d48",
            "Shell": "#2563eb",
            "TypeScript": "#0369a1",
            "C": "#475569",
        },
        "bloom_op": "0.13",
        "bloom_card_op": "0.10",
        "is_dark": False,
    },
}

FLAGSHIP_REPOS = [
    {
        "slug": "ios",
        "repo": "NguyenNgocAnhTu",
        "display_name": "NguyenNgocAnhTu",
        "tag": "iOS Networking · Privacy",
        "line1": "Shadowrocket, Loon, Quantumult X, Surge & Egern",
        "line2": "modules, DNS filtering rulesets & privacy engine.",
        "accent_key": "cyan",
        "icon": "network",
        "stack": "JavaScript",
        "size": "large",
    },
    {
        "slug": "android",
        "repo": "kazexor-patches",
        "display_name": "kazexor-patches",
        "tag": "Android Morphe · 408 Patches",
        "line1": "Non-root patch bundle for Zalo, Locket, Netflix & Photos",
        "line2": "with Aurora X0R UI, 222 languages & SLSA releases.",
        "accent_key": "violet",
        "icon": "prism",
        "stack": "Java · Kotlin",
        "size": "large",
    },
    {
        "slug": "gdrive",
        "repo": "GDrive_Turbo_Copy",
        "display_name": "GDrive_Turbo_Copy",
        "tag": "Cloud Automation",
        "line1": "Multi-threaded Drive copier",
        "line2": "with checkpoints, CLI & Colab.",
        "accent_key": "emerald",
        "icon": "turbo",
        "stack": "Python",
        "size": "compact",
    },
    {
        "slug": "webfilm",
        "repo": "bypass-webfilm",
        "display_name": "bypass-webfilm",
        "tag": "Cinema Pro v5.0",
        "line1": "Adblock & M3U8 handoff for",
        "line2": "68+ VN film & anime sites.",
        "accent_key": "rose",
        "icon": "cinema",
        "stack": "JavaScript",
        "size": "compact",
    },
    {
        "slug": "vmware",
        "repo": "VMware-Workstation-Pro-For-broadcom",
        "display_name": "VMware Archive",
        "tag": "Broadcom Checksums",
        "line1": "Workstation & Fusion Pro",
        "line2": "installers with SHA-256 notes.",
        "accent_key": "amber",
        "icon": "cube",
        "stack": "Shell",
        "size": "compact",
    },
]

LINKS = [
    {"slug": "portal", "label": "Portal", "sub": "duckdns.org", "icon": "globe", "accent_key": "cyan"},
    {"slug": "telegram", "label": "Telegram", "sub": "@NguyenNgocAnhTu", "icon": "telegram", "accent_key": "sky"},
    {"slug": "facebook", "label": "Facebook", "sub": "NguyenNgocAnhTu.VN", "icon": "facebook", "accent_key": "indigo"},
    {"slug": "instagram", "label": "Instagram", "sub": "@anhtu_lazy", "icon": "instagram", "accent_key": "rose"},
]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def fetch_github_data() -> dict[str, Any]:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required for GraphQL profile queries.")
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": OWNER}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "k4z3x0r-prism-renderer",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def compute_metrics(data: dict[str, Any]) -> dict[str, Any]:
    repos_nodes = data["repositories"]["nodes"]
    repo_map = {r["name"]: r for r in repos_nodes}

    total_stars = sum(int(r.get("stargazerCount", 0)) for r in repos_nodes)
    total_forks = sum(int(r.get("forkCount", 0)) for r in repos_nodes)
    followers = int(data["followers"]["totalCount"])

    # Aggregate real language bytes across owned public repos
    lang_bytes: dict[str, int] = {}
    for r in repos_nodes:
        for edge in r.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            size = int(edge["size"])
            if name in ("Vim Snippet", "Jupyter Notebook"):
                continue
            lang_bytes[name] = lang_bytes.get(name, 0) + size

    total_lang_bytes = max(1, sum(lang_bytes.values()))
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = sorted_langs[:4]
    top_total = max(1, sum(sz for _, sz in top_langs))
    languages: list[dict[str, Any]] = []
    for name, sz in top_langs:
        languages.append({"name": name, "bytes": sz, "pct": (sz / top_total) * 100.0})

    cc = data["contributionsCollection"]
    cal = cc["contributionCalendar"]
    all_weeks = cal["weeks"]
    weeks = all_weeks[-52:] if len(all_weeks) >= 52 else all_weeks

    active_days = 0
    peak_day_count = 0
    peak_day_date = ""
    peak_week_idx = 0
    weekly_totals: list[tuple[int, str]] = []
    daily_flat: list[tuple[int, str]] = []

    for wi, wk in enumerate(weeks):
        days = wk["contributionDays"]
        wk_sum = 0
        wk_date = days[0]["date"] if days else ""
        for d in days:
            cnt = int(d["contributionCount"])
            dt = str(d["date"])
            wk_sum += cnt
            daily_flat.append((cnt, dt))
            if cnt > 0:
                active_days += 1
            if cnt > peak_day_count:
                peak_day_count = cnt
                peak_day_date = dt
                peak_week_idx = wi
        weekly_totals.append((wk_sum, wk_date))

    # Best streak in the 365-day window
    best_streak = 0
    cur_streak = 0
    for cnt, _ in daily_flat:
        if cnt > 0:
            cur_streak += 1
            if cur_streak > best_streak:
                best_streak = cur_streak
        else:
            cur_streak = 0

    return {
        "name": data.get("name") or "Nguyễn Ngọc Anh Tú",
        "login": data.get("login") or OWNER,
        "bio": (data.get("bio") or "how is the system used?").strip(),
        "location": (data.get("location") or "Vietnam (UTC+7)").strip(),
        "total_contributions": int(cal["totalContributions"]),
        "total_commits": int(cc["totalCommitContributions"]),
        "total_prs": int(cc["totalPullRequestContributions"]),
        "total_issues": int(cc["totalIssueContributions"]),
        "total_repos_created": int(cc["totalRepositoryContributions"]),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": followers,
        "active_days": active_days,
        "best_streak": best_streak,
        "peak_day_count": peak_day_count,
        "peak_day_date": peak_day_date,
        "peak_week_idx": peak_week_idx,
        "weekly_totals": weekly_totals,
        "weeks": weeks,
        "repo_map": repo_map,
        "languages": languages,
    }


def build_hero_svg(theme_name: str, m: dict[str, Any]) -> str:
    t = THEMES[theme_name]
    w, h = 920, 300
    is_dark = t["is_dark"]

    # 4 clean live stat columns under the bio
    stats = [
        (f"{m['total_contributions']:,}", "Contributions", t["cyan"]),
        (f"{m['total_stars']:,}", "GitHub stars", t["ink"]),
        (f"{m['total_forks']:,}", "Community forks", t["ink"]),
        (f"{m['followers']:,}", "Followers", t["ink"]),
    ]
    stats_svg: list[str] = []
    col_w = 114
    for idx, (val, label, color) in enumerate(stats):
        sx = 44 + idx * col_w
        if idx > 0:
            stats_svg.append(
                f'      <line x1="{sx - 18}" y1="226" x2="{sx - 18}" y2="262" stroke="{t["divider"]}" stroke-width="1"/>'
            )
        stats_svg.append(
            f'      <text x="{sx}" y="247" fill="{color}" font-family="{DISPLAY_FONT}" '
            f'font-size="22" font-weight="700" letter-spacing="-0.5">{esc(val)}</text>\n'
            f'      <text x="{sx}" y="264" fill="{t["ink_muted"]}" font-family="{SANS_FONT}" '
            f'font-size="11" font-weight="500">{esc(label)}</text>'
        )

    # Prism Optics Geometry — centered around (684, 152) on the right side of the hero
    # Exact geometric edge intersections so incoming beam & dispersed rays lock onto crystal facets.
    px, py = 684.0, 152.0
    v_top = (px - 6.0, py - 74.0)       # (678, 78)
    v_left = (px - 74.0, py + 54.0)     # (610, 206)
    v_right = (px + 72.0, py + 44.0)    # (756, 196)
    v_center = (px - 2.0, py + 12.0)    # (682, 164)

    def lerp_pt(a: tuple[float, float], b: tuple[float, float], u: float) -> tuple[float, float]:
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

    # Exact entry point on left facet (v_top -> v_left) and 4 exit points on right facet (v_top -> v_right)
    in_hit = lerp_pt(v_top, v_left, 0.52)       # exact surface entry point
    ex_1 = lerp_pt(v_top, v_right, 0.46)
    ex_2 = lerp_pt(v_top, v_right, 0.56)
    ex_3 = lerp_pt(v_top, v_right, 0.66)
    ex_4 = lerp_pt(v_top, v_right, 0.76)

    def pts(coords: list[tuple[float, float]]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)

    beam_in_op = "0.92" if is_dark else "0.85"
    ray_op = "0.55" if is_dark else "0.36"
    ray_core_op = "0.92" if is_dark else "0.80"
    facet_top_op = "0.26" if is_dark else "0.80"
    facet_left_op = "0.15" if is_dark else "0.58"
    facet_right_op = "0.10" if is_dark else "0.46"
    reticle_op = "0.18" if is_dark else "0.22"

    # Precision calibration tick marks around orbital optical ring
    ticks_svg: list[str] = []
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        r_in = 104.0 if deg % 45 == 0 else 107.5
        r_out = 112.0
        x1 = px + r_in * math.cos(rad)
        y1 = py + r_in * math.sin(rad)
        x2 = px + r_out * math.cos(rad)
        y2 = py + r_out * math.sin(rad)
        sw = "1.1" if deg % 45 == 0 else "0.7"
        ticks_svg.append(
            f'      <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{t["ink_muted"]}" stroke-width="{sw}" opacity="{reticle_op}"/>'
        )

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Nguyễn Ngọc Anh Tú (k4z3x0r) — Systems, Mobile Patching &amp; Network Tooling">
  <title>Nguyễn Ngọc Anh Tú (k4z3x0r) — GitHub Profile Hero</title>
  <defs>
    <linearGradient id="hero-bg-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['canvas_top']}"/>
      <stop offset="55%" stop-color="{t['canvas_mid']}"/>
      <stop offset="100%" stop-color="{t['canvas_bot']}"/>
    </linearGradient>

    <linearGradient id="hero-rim-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{t['cyan']}" stop-opacity="{'0.55' if is_dark else '0.45'}"/>
      <stop offset="52%" stop-color="{t['violet']}" stop-opacity="{'0.52' if is_dark else '0.38'}"/>
      <stop offset="82%" stop-color="{t['rose']}" stop-opacity="{'0.42' if is_dark else '0.30'}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>

    <radialGradient id="aurora-cyan-{theme_name}" cx="76%" cy="38%" r="36%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['bloom_op']}"/>
      <stop offset="60%" stop-color="{t['cyan']}" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="aurora-violet-{theme_name}" cx="86%" cy="68%" r="32%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{'0.17' if is_dark else '0.11'}"/>
      <stop offset="65%" stop-color="{t['rose']}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="aurora-left-{theme_name}" cx="14%" cy="18%" r="38%">
      <stop offset="0%" stop-color="{t['indigo']}" stop-opacity="{'0.08' if is_dark else '0.06'}"/>
      <stop offset="100%" stop-color="{t['indigo']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="name-grad-{theme_name}" x1="0" y1="0" x2="1" y2="0.2">
      <stop offset="0%" stop-color="{'#ffffff' if is_dark else '#0b1220'}"/>
      <stop offset="70%" stop-color="{'#e2e8f0' if is_dark else '#1e293b'}"/>
      <stop offset="100%" stop-color="{'#cbd5e1' if is_dark else '#334155'}"/>
    </linearGradient>

    <!-- Incoming coherent light ray -->
    <linearGradient id="beam-in-{theme_name}" x1="0" y1="0" x2="1" y2="0.25">
      <stop offset="0%" stop-color="{'#ffffff' if is_dark else '#0284c7'}" stop-opacity="0"/>
      <stop offset="55%" stop-color="{'#e0f2fe' if is_dark else '#38bdf8'}" stop-opacity="{'0.52' if is_dark else '0.55'}"/>
      <stop offset="100%" stop-color="{'#ffffff' if is_dark else '#0369a1'}" stop-opacity="{beam_in_op}"/>
    </linearGradient>

    <!-- Dispersed Aurora Spectral Rays -->
    <linearGradient id="ray-cyan-{theme_name}" x1="0" y1="0.5" x2="1" y2="0.2">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{ray_core_op}"/>
      <stop offset="58%" stop-color="{t['cyan']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="ray-violet-{theme_name}" x1="0" y1="0.5" x2="1" y2="0.5">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{ray_core_op}"/>
      <stop offset="62%" stop-color="{t['indigo']}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="ray-rose-{theme_name}" x1="0" y1="0.4" x2="1" y2="0.8">
      <stop offset="0%" stop-color="{t['rose']}" stop-opacity="{ray_core_op}"/>
      <stop offset="62%" stop-color="{t['rose']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t['rose']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="ray-emerald-{theme_name}" x1="0" y1="0.2" x2="1" y2="0.9">
      <stop offset="0%" stop-color="{t['emerald']}" stop-opacity="{'0.72' if is_dark else '0.58'}"/>
      <stop offset="60%" stop-color="{t['emerald']}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t['emerald']}" stop-opacity="0"/>
    </linearGradient>

    <!-- Crystalline Prism Facets -->
    <linearGradient id="facet-a-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['prism_glass_1']}" stop-opacity="{facet_top_op}"/>
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="{'0.14' if is_dark else '0.26'}"/>
    </linearGradient>
    <linearGradient id="facet-b-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['prism_glass_2']}" stop-opacity="{facet_left_op}"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="{'0.22' if is_dark else '0.24'}"/>
    </linearGradient>
    <linearGradient id="facet-c-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['prism_glass_3']}" stop-opacity="{facet_right_op}"/>
      <stop offset="100%" stop-color="{t['rose']}" stop-opacity="{'0.18' if is_dark else '0.20'}"/>
    </linearGradient>
    <linearGradient id="prism-stroke-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{'#ffffff' if is_dark else '#38bdf8'}" stop-opacity="{'0.85' if is_dark else '0.85'}"/>
      <stop offset="50%" stop-color="{t['cyan']}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0.75"/>
    </linearGradient>

    <pattern id="hero-dots-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="0.85" fill="{t['grid_dot']}" fill-opacity="{t['dot_op']}"/>
    </pattern>
    <radialGradient id="dot-mask-g-{theme_name}" cx="74%" cy="50%" r="48%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="72%" stop-color="#ffffff" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <mask id="hero-dot-mask-{theme_name}">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#dot-mask-g-{theme_name})"/>
    </mask>

    <filter id="soft-blur-{theme_name}" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>
    <filter id="prism-glow-{theme_name}" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="4"/>
    </filter>

    <clipPath id="hero-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20"/>
    </clipPath>
  </defs>

  <style>
    .pulse-dot {{ animation: dotPulse 3.2s ease-in-out infinite; }}
    .prism-float {{ animation: floatY 6.8s ease-in-out infinite; }}
    .ray-shimmer {{ animation: shimmer 5.2s ease-in-out infinite; }}
    .orbit-slow {{ transform-origin: {px:.1f}px {py:.1f}px; animation: spinSlow 48s linear infinite; }}
    @keyframes dotPulse {{
      0%, 100% {{ opacity: 0.45; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes floatY {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    @keyframes shimmer {{
      0%, 100% {{ opacity: 0.72; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes spinSlow {{
      0% {{ transform: rotate(0deg); }}
      100% {{ transform: rotate(360deg); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .pulse-dot, .prism-float, .ray-shimmer, .orbit-slow {{ animation: none; }}
    }}
  </style>

  <g clip-path="url(#hero-clip-{theme_name})">
    <!-- Base Canvas & Atmospheric Optical Blooms -->
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#hero-bg-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#aurora-left-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#aurora-cyan-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#aurora-violet-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#hero-dots-{theme_name})" mask="url(#hero-dot-mask-{theme_name})"/>

    <!-- Top Specular Prism Rim -->
    <line x1="28" y1="1.2" x2="{w - 28}" y2="1.2" stroke="url(#hero-rim-{theme_name})" stroke-width="1.4"/>

    <!-- RIGHT OPTICAL CENTERPIECE: Prism Refraction Sculpture -->
    <g>
      <!-- Concentric Optical Calibration Rings -->
      <circle cx="{px:.1f}" cy="{py:.1f}" r="112" fill="none" stroke="{t['border_hi']}" stroke-width="0.9" stroke-dasharray="3 6" opacity="0.65" class="orbit-slow"/>
      <circle cx="{px:.1f}" cy="{py:.1f}" r="88" fill="none" stroke="{t['border']}" stroke-width="0.75" opacity="0.55"/>
{chr(10).join(ticks_svg)}

      <!-- Dispersed Spectral Ribbon Fan (Emerging from Right Prism Facet) -->
      <g class="ray-shimmer">
        <!-- Soft volumetric aurora fan -->
        <polygon points="{ex_1[0]:.1f},{ex_1[1] - 4:.1f} 920,52 920,104 {ex_2[0]:.1f},{ex_2[1]:.1f}" fill="url(#ray-cyan-{theme_name})" opacity="{ray_op}"/>
        <polygon points="{ex_2[0]:.1f},{ex_2[1] - 3:.1f} 920,108 920,164 {ex_3[0]:.1f},{ex_3[1]:.1f}" fill="url(#ray-violet-{theme_name})" opacity="{ray_op}"/>
        <polygon points="{ex_3[0]:.1f},{ex_3[1] - 3:.1f} 920,168 920,224 {ex_4[0]:.1f},{ex_4[1]:.1f}" fill="url(#ray-rose-{theme_name})" opacity="{ray_op}"/>
        <polygon points="{ex_4[0]:.1f},{ex_4[1] - 3:.1f} 920,228 920,278 {ex_4[0] + 6:.1f},{ex_4[1] + 10:.1f}" fill="url(#ray-emerald-{theme_name})" opacity="{ray_op}"/>

        <!-- Crisp coherent laser-fine spectral centerlines -->
        <line x1="{ex_1[0]:.1f}" y1="{ex_1[1]:.1f}" x2="920" y2="76" stroke="url(#ray-cyan-{theme_name})" stroke-width="1.6"/>
        <line x1="{ex_2[0]:.1f}" y1="{ex_2[1]:.1f}" x2="920" y2="134" stroke="url(#ray-violet-{theme_name})" stroke-width="1.5"/>
        <line x1="{ex_3[0]:.1f}" y1="{ex_3[1]:.1f}" x2="920" y2="196" stroke="url(#ray-rose-{theme_name})" stroke-width="1.4"/>
        <line x1="{ex_4[0]:.1f}" y1="{ex_4[1]:.1f}" x2="920" y2="252" stroke="url(#ray-emerald-{theme_name})" stroke-width="1.25"/>
      </g>

      <!-- Incoming Coherent Beam from Left-Upper Angle -->
      <polygon points="496,112 {in_hit[0]:.1f},{in_hit[1] - 3.5:.1f} {in_hit[0] - 2:.1f},{in_hit[1] + 4.5:.1f} 496,123" fill="url(#beam-in-{theme_name})" opacity="0.32"/>
      <line x1="506" y1="118" x2="{in_hit[0]:.1f}" y2="{in_hit[1]:.1f}" stroke="url(#beam-in-{theme_name})" stroke-width="1.9" stroke-linecap="round"/>

      <!-- Floating Faceted Glass Prism -->
      <g class="prism-float">
        <!-- Soft luminous aura behind prism -->
        <polygon points="{pts([v_top, v_right, v_left])}" fill="{t['cyan']}" opacity="{'0.15' if is_dark else '0.10'}" filter="url(#soft-blur-{theme_name})"/>

        <!-- Internal crystal base fill -->
        <polygon points="{pts([v_top, v_right, v_left])}" fill="{'#0c1324' if is_dark else '#ffffff'}" fill-opacity="{'0.78' if is_dark else '0.88'}"/>

        <!-- 3 Sculpted Refractive Facets -->
        <polygon points="{pts([v_top, v_center, v_left])}" fill="url(#facet-a-{theme_name})"/>
        <polygon points="{pts([v_top, v_right, v_center])}" fill="url(#facet-b-{theme_name})"/>
        <polygon points="{pts([v_left, v_center, v_right])}" fill="url(#facet-c-{theme_name})"/>

        <!-- Internal refraction light bridge connecting exact entry to dispersion edge -->
        <polygon points="{in_hit[0]:.1f},{in_hit[1] - 2:.1f} {ex_1[0]:.1f},{ex_1[1] - 3:.1f} {ex_4[0]:.1f},{ex_4[1] + 3:.1f} {in_hit[0] - 1:.1f},{in_hit[1] + 3:.1f}" fill="url(#ray-cyan-{theme_name})" opacity="{'0.28' if is_dark else '0.20'}"/>

        <!-- Specular facet edges & top-left glass glint -->
        <line x1="{v_top[0]:.1f}" y1="{v_top[1]:.1f}" x2="{v_center[0]:.1f}" y2="{v_center[1]:.1f}" stroke="{t['prism_edge']}" stroke-width="0.9" stroke-opacity="0.52"/>
        <line x1="{v_left[0]:.1f}" y1="{v_left[1]:.1f}" x2="{v_center[0]:.1f}" y2="{v_center[1]:.1f}" stroke="{t['prism_edge']}" stroke-width="0.8" stroke-opacity="0.35"/>
        <line x1="{v_right[0]:.1f}" y1="{v_right[1]:.1f}" x2="{v_center[0]:.1f}" y2="{v_center[1]:.1f}" stroke="{t['prism_edge']}" stroke-width="0.8" stroke-opacity="0.42"/>
        <line x1="{v_top[0] - 1.5:.1f}" y1="{v_top[1] + 5:.1f}" x2="{in_hit[0] + 2:.1f}" y2="{in_hit[1] - 4:.1f}" stroke="#ffffff" stroke-width="1.1" stroke-opacity="{'0.55' if is_dark else '0.90'}" stroke-linecap="round"/>

        <!-- Outer precision crystal bevel -->
        <polygon points="{pts([v_top, v_right, v_left])}" fill="none" stroke="url(#prism-stroke-{theme_name})" stroke-width="1.6" stroke-linejoin="round"/>

        <!-- Contact highlight sparkle on beam entry & dispersion exit -->
        <circle cx="{in_hit[0]:.1f}" cy="{in_hit[1]:.1f}" r="5.5" fill="{'#ffffff' if is_dark else t['cyan']}" opacity="0.65" filter="url(#prism-glow-{theme_name})"/>
        <circle cx="{in_hit[0]:.1f}" cy="{in_hit[1]:.1f}" r="2.1" fill="#ffffff"/>
        <circle cx="{ex_1[0]:.1f}" cy="{ex_1[1]:.1f}" r="2.5" fill="{t['cyan']}" opacity="0.95"/>
        <circle cx="{ex_2[0]:.1f}" cy="{ex_2[1]:.1f}" r="2.3" fill="{t['violet']}" opacity="0.92"/>
        <circle cx="{ex_3[0]:.1f}" cy="{ex_3[1]:.1f}" r="2.1" fill="{t['rose']}" opacity="0.88"/>
        <circle cx="{ex_4[0]:.1f}" cy="{ex_4[1]:.1f}" r="1.9" fill="{t['emerald']}" opacity="0.82"/>

        <!-- Precision Geometric K4 Optical Core Mark (centered in crystal centroid) -->
        <g transform="translate(669, 154)" fill="none" stroke="{'#ffffff' if is_dark else '#0f172a'}" stroke-width="2.15" stroke-linecap="round" stroke-linejoin="round" opacity="0.94">
          <path d="M 0 0 L 0 18 M 9.5 0 L 1 9 L 10 18"/>
          <path d="M 22.5 18 L 22.5 0 L 14.5 12 L 26.5 12"/>
        </g>
      </g>
    </g>

    <!-- LEFT EDITORIAL IDENTITY ZONE -->
    <g>
      <!-- Live Status Pill -->
      <rect x="44" y="34" width="204" height="27" rx="13.5" fill="{t['badge_bg']}" stroke="{t['badge_stroke']}" stroke-width="1"/>
      <circle cx="59" cy="47.5" r="3.4" fill="{t['emerald']}" class="pulse-dot"/>
      <circle cx="59" cy="47.5" r="6.8" fill="{t['emerald']}" opacity="0.16" class="pulse-dot"/>
      <text x="72" y="51.2" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="11" font-weight="600">@{esc(m['login'])}</text>
      <circle cx="139" cy="47.5" r="1.5" fill="{t['ink_faint']}"/>
      <text x="148" y="51.2" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="11" font-weight="500">{esc(m['location'])}</text>

      <!-- Hero Display Name -->
      <text x="44" y="109" fill="url(#name-grad-{theme_name})" font-family="{DISPLAY_FONT}" font-size="36" font-weight="700" letter-spacing="-1.0">{esc(m['name'])}</text>

      <!-- Signature Bio Prompt -->
      <rect x="44" y="124" width="2.5" height="17" rx="1.25" fill="{t['cyan']}"/>
      <text x="56" y="137" fill="{t['cyan']}" font-family="{MONO_FONT}" font-size="13.5" font-weight="500">{esc(m['bio'])}</text>

      <!-- Tight 2-line Engineering Focus -->
      <text x="44" y="170" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="13.8" font-weight="400">Building non-root Android patch suites, iOS network filters,</text>
      <text x="44" y="191" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="13.8" font-weight="400">streaming userscripts, and resilient developer utilities.</text>

      <!-- Subtle Divider above Metrics -->
      <line x1="44" y1="212" x2="486" y2="212" stroke="{t['divider']}" stroke-width="1"/>

      <!-- 4 Live Telemetry Readouts -->
{chr(10).join(stats_svg)}
    </g>
  </g>

  <!-- Crisp Precision Outer Border -->
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def project_icon_svg(icon: str, color: str) -> str:
    if icon == "network":
        return (
            f'<circle cx="12" cy="12" r="8.5" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'<ellipse cx="12" cy="12" rx="4.0" ry="8.5" fill="none" stroke="{color}" stroke-width="1.3"/>'
            f'<line x1="3.8" y1="9.5" x2="20.2" y2="9.5" stroke="{color}" stroke-width="1.25"/>'
            f'<line x1="3.8" y1="14.5" x2="20.2" y2="14.5" stroke="{color}" stroke-width="1.25"/>'
        )
    if icon == "prism":
        return (
            f'<polygon points="12,3.2 20.5,18.2 3.5,18.2" fill="none" stroke="{color}" stroke-width="1.65" stroke-linejoin="round"/>'
            f'<path d="M 12 3.2 L 12 13.5 L 20.5 18.2 M 12 13.5 L 3.5 18.2" fill="none" stroke="{color}" stroke-width="1.2" opacity="0.72"/>'
        )
    if icon == "turbo":
        return (
            f'<path d="M 5 7.5 L 10.5 12 L 5 16.5 M 11 7.5 L 16.5 12 L 11 16.5" fill="none" stroke="{color}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="19" y1="7" x2="19" y2="17" stroke="{color}" stroke-width="1.75" stroke-linecap="round"/>'
        )
    if icon == "cinema":
        return (
            f'<rect x="3.5" y="5" width="17" height="14" rx="3.2" fill="none" stroke="{color}" stroke-width="1.6"/>'
            f'<polygon points="10,9 16,12 10,15" fill="{color}"/>'
        )
    # hypervisor cube
    return (
        f'<polygon points="12,3.5 19.8,7.8 19.8,16.2 12,20.5 4.2,16.2 4.2,7.8" fill="none" stroke="{color}" stroke-width="1.55" stroke-linejoin="round"/>'
        f'<path d="M 4.2 7.8 L 12 12 L 19.8 7.8 M 12 12 L 12 20.5" fill="none" stroke="{color}" stroke-width="1.35" stroke-linejoin="round"/>'
    )


def build_repo_card_svg(theme_name: str, spec: dict[str, str], m: dict[str, Any]) -> str:
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    accent = t[spec["accent_key"]]
    repo_info = m["repo_map"].get(spec["repo"], {})
    stars = int(repo_info.get("stargazerCount", 0))
    forks = int(repo_info.get("forkCount", 0))

    is_large = spec["size"] == "large"
    w, h = (452, 164) if is_large else (298, 146)
    rx = 16
    slug = spec["slug"]

    # Right-side decorative watermark motif for large cards
    motif_svg = ""
    if is_large:
        if spec["icon"] == "network":
            motif_svg = (
                f'    <g opacity="{"0.16" if is_dark else "0.14"}" fill="none" stroke="{accent}">\n'
                f'      <circle cx="404" cy="48" r="24" stroke-width="1"/>\n'
                f'      <circle cx="404" cy="48" r="44" stroke-width="0.9" stroke-dasharray="3 5"/>\n'
                f'      <circle cx="404" cy="48" r="64" stroke-width="0.7" opacity="0.55"/>\n'
                f'      <circle cx="404" cy="48" r="3" fill="{accent}" stroke="none"/>\n'
                f'    </g>'
            )
        else:
            motif_svg = (
                f'    <g opacity="{"0.17" if is_dark else "0.14"}" fill="none" stroke="{accent}">\n'
                f'      <polygon points="404,16 440,52 404,88 368,52" stroke-width="1"/>\n'
                f'      <polygon points="404,29 427,52 404,75 381,52" stroke-width="0.9" stroke-dasharray="3 4"/>\n'
                f'      <line x1="354" y1="52" x2="454" y2="52" stroke-width="0.7" opacity="0.55"/>\n'
                f'      <circle cx="404" cy="52" r="3" fill="{accent}" stroke="none"/>\n'
                f'    </g>'
            )

    # Compact footer meta formatting
    star_x = w - 82 if forks > 0 else w - 36
    fork_svg = ""
    if forks > 0:
        fork_svg = (
            f'    <g transform="translate({w - 50}, {h - 33.5})" fill="none" stroke="{t["ink_muted"]}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">\n'
            f'      <circle cx="3" cy="3" r="1.7"/><circle cx="9.5" cy="3" r="1.7"/><circle cx="6.25" cy="10.5" r="1.7"/>\n'
            f'      <path d="M 3 4.8 C 3 7.2 6.25 7.2 6.25 8.8 M 9.5 4.8 C 9.5 7.2 6.25 7.2 6.25 8.8"/>\n'
            f'    </g>\n'
            f'    <text x="{w - 35}" y="{h - 22.5}" fill="{t["ink_sub"]}" font-family="{MONO_FONT}" font-size="11" font-weight="600">{forks}</text>'
        )

    title_y = 42 if is_large else 38
    tag_y = 58 if is_large else 54
    desc_y1 = 92 if is_large else 82
    desc_y2 = 111 if is_large else 99
    div_y = h - 44
    icon_box_x = 22 if is_large else 18
    icon_box_y = 22 if is_large else 18
    text_x = 70 if is_large else 62
    title_fs = 16.5 if is_large else 14.2
    desc_fs = 12.6 if is_large else 11.7
    pad_x = 22 if is_large else 18

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['display_name'])} — {esc(spec['tag'])}">
  <title>{esc(spec['display_name'])} — {esc(spec['tag'])}</title>
  <defs>
    <linearGradient id="cbg-{slug}-{theme_name}" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="100%" stop-color="{t['card_bot']}"/>
    </linearGradient>
    <radialGradient id="cbloom-{slug}-{theme_name}" cx="92%" cy="14%" r="58%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{t['bloom_card_op']}"/>
      <stop offset="62%" stop-color="{accent}" stop-opacity="0.02"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="crim-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="28%" stop-color="{accent}" stop-opacity="{'0.65' if is_dark else '0.50'}"/>
      <stop offset="72%" stop-color="{t['rim']}" stop-opacity="{'0.18' if is_dark else '0.60'}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cclip-{slug}-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}"/>
    </clipPath>
  </defs>

  <g clip-path="url(#cclip-{slug}-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#cbg-{slug}-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#cbloom-{slug}-{theme_name})"/>
    <line x1="20" y1="1.2" x2="{w - 20}" y2="1.2" stroke="url(#crim-{slug}-{theme_name})" stroke-width="1.3"/>
{motif_svg}

    <!-- Frosted Accent Emblem -->
    <rect x="{icon_box_x}" y="{icon_box_y}" width="36" height="36" rx="10" fill="{accent}" fill-opacity="{'0.12' if is_dark else '0.10'}" stroke="{accent}" stroke-opacity="{'0.34' if is_dark else '0.26'}" stroke-width="1"/>
    <g transform="translate({icon_box_x + 6}, {icon_box_y + 6})">
      {project_icon_svg(spec['icon'], accent)}
    </g>

    <!-- Repo Name & Category -->
    <text x="{text_x}" y="{title_y}" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="{title_fs}" font-weight="700" letter-spacing="-0.3">{esc(spec['display_name'])}</text>
    <text x="{text_x}" y="{tag_y}" fill="{accent}" font-family="{MONO_FONT}" font-size="10.2" font-weight="600">{esc(spec['tag'])}</text>

    <!-- Crisp Open-Link Arrow Top Right -->
    <g transform="translate({w - 30}, {icon_box_y + 2})" fill="none" stroke="{t['ink_muted']}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 2 9 L 9 2 M 4 2 L 9 2 L 9 7"/>
    </g>

    <!-- Concise 2-Line Description -->
    <text x="{pad_x}" y="{desc_y1}" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="{desc_fs}" font-weight="400">{esc(spec['line1'])}</text>
    <text x="{pad_x}" y="{desc_y2}" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="{desc_fs}" font-weight="400">{esc(spec['line2'])}</text>

    <!-- Footer Telemetry Strip -->
    <line x1="{pad_x}" y1="{div_y}" x2="{w - pad_x}" y2="{div_y}" stroke="{t['divider']}" stroke-width="1"/>
    <circle cx="{pad_x + 4}" cy="{h - 26.5}" r="3.6" fill="{accent}"/>
    <text x="{pad_x + 14}" y="{h - 22.5}" fill="{t['ink_soft']}" font-family="{SANS_FONT}" font-size="11.2" font-weight="500">{esc(spec['stack'])}</text>

    <!-- Live Stars -->
    <g transform="translate({star_x - 16}, {h - 33.5})">
      <polygon points="6,0.8 7.6,4.2 11.4,4.7 8.6,7.3 9.3,11.0 6,9.2 2.7,11.0 3.4,7.3 0.6,4.7 4.4,4.2" fill="{t['amber']}"/>
    </g>
    <text x="{star_x}" y="{h - 22.5}" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="11" font-weight="700">{stars}</text>
{fork_svg}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def catmull_rom_path(pts: list[tuple[float, float]]) -> str:
    """Convert polyline points into a smooth SVG cubic Bezier spline clamped gently."""
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    cmds = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(n - 1, i + 2)]
        # Smooth tension 0.16 prevents overshoot below baseline
        c1x = p1[0] + (p2[0] - p0[0]) / 6.0
        c1y = p1[1] + (p2[1] - p0[1]) / 6.0
        c2x = p2[0] - (p3[0] - p1[0]) / 6.0
        c2y = p2[1] - (p3[1] - p1[1]) / 6.0
        # Clamp control Y inside [min(p1,p2) - 4, baseline]
        lo_y = min(p1[1], p2[1])
        hi_y = max(p1[1], p2[1])
        c1y = max(lo_y - 3.0, min(hi_y + 1.0, c1y))
        c2y = max(lo_y - 3.0, min(hi_y + 1.0, c2y))
        cmds.append(f"C {c1x:.1f} {c1y:.1f}, {c2x:.1f} {c2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}")
    return " ".join(cmds)


def build_pulse_svg(theme_name: str, m: dict[str, Any]) -> str:
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    w, h = 920, 260

    weekly = m["weekly_totals"]
    n_weeks = max(1, len(weekly))
    raw_vals = [v for v, _ in weekly]

    # Mild 3-point weighted smoothing (0.2, 0.6, 0.2) preserves peaks while keeping a liquid optical curve
    smoothed: list[float] = []
    for i, v in enumerate(raw_vals):
        prev_v = raw_vals[i - 1] if i > 0 else v
        next_v = raw_vals[i + 1] if i < n_weeks - 1 else v
        smoothed.append(0.18 * prev_v + 0.64 * v + 0.18 * next_v)

    max_wk = max(1.0, max(smoothed))

    # Chart bounding box on the left side
    cx0, cx1 = 36.0, 566.0
    cy_top, cy_bot = 82.0, 178.0
    chart_w = cx1 - cx0
    chart_h = cy_bot - cy_top

    curve_pts: list[tuple[float, float]] = []
    peak_pt = (cx1, cy_top)
    peak_val_idx = 0
    best_sm = -1.0
    for i, sv in enumerate(smoothed):
        x = cx0 + (i / max(1, n_weeks - 1)) * chart_w
        # Power scaling (0.68) gives moderate active weeks clean elevation without flattening early momentum
        norm = (sv / max_wk) ** 0.68 if sv > 0 else 0.0
        y = cy_bot - norm * chart_h
        curve_pts.append((x, y))
        if sv > best_sm:
            best_sm = sv
            peak_pt = (x, y)
            peak_val_idx = i

    spline_d = catmull_rom_path(curve_pts)
    area_d = f"{spline_d} L {cx1:.1f} {cy_bot:.1f} L {cx0:.1f} {cy_bot:.1f} Z"

    # Horizontal subtle guide lines
    guides_svg = []
    for frac in (0.0, 0.5, 1.0):
        gy = cy_bot - frac * chart_h
        dash = ' stroke-dasharray="3 5"' if frac > 0 else ""
        guides_svg.append(
            f'      <line x1="{cx0:.1f}" y1="{gy:.1f}" x2="{cx1:.1f}" y2="{gy:.1f}" '
            f'stroke="{t["grid_line"]}" stroke-width="0.9"{dash}/>'
        )

    # Month axis ticks (evenly spaced odd months)
    month_svg: list[str] = []
    seen_ym: set[tuple[int, int]] = set()
    for i, (_, dt_str) in enumerate(weekly):
        if not dt_str:
            continue
        d_obj = datetime.date.fromisoformat(dt_str)
        ym = (d_obj.year, d_obj.month)
        if d_obj.month in (1, 3, 5, 7, 9, 11) and ym not in seen_ym and 1 <= i <= n_weeks - 2:
            seen_ym.add(ym)
            mx = cx0 + (i / max(1, n_weeks - 1)) * chart_w
            month_svg.append(
                f'      <text x="{mx:.1f}" y="195" text-anchor="middle" fill="{t["ink_muted"]}" '
                f'font-family="{MONO_FONT}" font-size="9.5" font-weight="500">{d_obj.strftime("%b")}</text>'
            )

    # Peak beacon pill (clamped so it never clips outside chart bounds)
    px, py = peak_pt
    peak_date_fmt = (
        datetime.date.fromisoformat(m["peak_day_date"]).strftime("%b %d")
        if m["peak_day_date"]
        else f"Wk {peak_val_idx + 1}"
    )
    peak_label = f"Peak {m['peak_day_count']} · {peak_date_fmt}"
    pill_w = 128.0
    pill_x = max(cx0, min(cx1 - pill_w, px - pill_w / 2.0))
    pill_y = max(44.0, py - 34.0)

    # Recent 26-week micro intensity ribbon at the bottom of the left panel (26×3 clean matrix)
    recent_weeks = m["weeks"][-26:] if len(m["weeks"]) >= 26 else m["weeks"]
    heat_cells: list[str] = []
    cell_w = 14.5
    cell_gap = 6.0
    start_hx = cx0
    hy = 216.0
    max_recent_wk = max(
        1,
        max(sum(int(d["contributionCount"]) for d in wk["contributionDays"]) for wk in recent_weeks),
    )
    for idx, wk in enumerate(recent_weeks):
        wk_c = sum(int(d["contributionCount"]) for d in wk["contributionDays"])
        if wk_c <= 0:
            lvl = 0
        else:
            ratio = math.log1p(wk_c) / math.log1p(max_recent_wk)
            lvl = 4 if ratio > 0.78 else (3 if ratio > 0.54 else (2 if ratio > 0.28 else 1))
        hx = start_hx + idx * (cell_w + cell_gap)
        if hx + cell_w <= cx1 + 2:
            heat_cells.append(
                f'      <rect x="{hx:.1f}" y="{hy:.1f}" width="{cell_w:.1f}" height="8" rx="3" '
                f'fill="{t["heat"][lvl]}"/>'
            )

    # RIGHT PANEL: Language Spectrum Bar + Activity Split
    rx0 = 616.0
    rw = 268.0
    langs = m["languages"]
    lang_segs: list[str] = []
    lang_legend: list[str] = []
    cur_x = rx0
    gap = 3.0
    usable_w = rw - gap * max(0, len(langs) - 1)
    # Allocate exact segment widths that sum precisely to usable_w
    raw_ws = [max(10.0, usable_w * (lg["pct"] / 100.0)) for lg in langs]
    scale_f = usable_w / max(1.0, sum(raw_ws))
    seg_ws = [sw * scale_f for sw in raw_ws]
    for idx, lg in enumerate(langs):
        lname = lg["name"]
        lpct = lg["pct"]
        seg_w = seg_ws[idx] if idx < len(langs) - 1 else max(6.0, (rx0 + rw) - cur_x)
        lcolor = t["lang_palette"].get(lname, t["ink_muted"])
        lang_segs.append(
            f'      <rect x="{cur_x:.1f}" y="68" width="{seg_w:.1f}" height="8.5" rx="4.25" fill="{lcolor}"/>'
        )
        cur_x += seg_w + gap

        # 2x2 clean legend underneath
        col = idx % 2
        row = idx // 2
        lx = rx0 + col * 140.0
        ly = 98.0 + row * 22.0
        lang_legend.append(
            f'      <circle cx="{lx + 4:.1f}" cy="{ly - 3.5:.1f}" r="3.5" fill="{lcolor}"/>\n'
            f'      <text x="{lx + 14:.1f}" y="{ly:.1f}" fill="{t["ink_soft"]}" font-family="{SANS_FONT}" font-size="11.2" font-weight="500">{esc(lname)}</text>\n'
            f'      <text x="{lx + 126:.1f}" y="{ly:.1f}" text-anchor="end" fill="{t["ink_muted"]}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600">{lpct:.1f}%</text>'
        )

    # Activity Split Bars (Commits / PRs / Active Days)
    total_events = max(1, m["total_commits"] + m["total_prs"])
    splits = [
        ("Commits", f"{m['total_commits']:,}", m["total_commits"] / total_events, t["cyan"]),
        ("Pull requests", f"{m['total_prs']:,}", max(0.08, m["total_prs"] / total_events), t["violet"]),
        ("Active days", f"{m['active_days']} / 365", m["active_days"] / 365.0, t["emerald"]),
    ]
    split_svg: list[str] = []
    for idx, (label, val_txt, ratio, color) in enumerate(splits):
        sy = 161.0 + idx * 32.0
        fill_w = max(10.0, rw * min(1.0, ratio))
        split_svg.append(
            f'      <text x="{rx0:.1f}" y="{sy:.1f}" fill="{t["ink_sub"]}" font-family="{SANS_FONT}" font-size="11.2" font-weight="500">{esc(label)}</text>\n'
            f'      <text x="{rx0 + rw:.1f}" y="{sy:.1f}" text-anchor="end" fill="{t["ink"]}" font-family="{MONO_FONT}" font-size="11" font-weight="600">{esc(val_txt)}</text>\n'
            f'      <rect x="{rx0:.1f}" y="{sy + 7.5:.1f}" width="{rw:.1f}" height="5.5" rx="2.75" fill="{t["bar_track"]}"/>\n'
            f'      <rect x="{rx0:.1f}" y="{sy + 7.5:.1f}" width="{fill_w:.1f}" height="5.5" rx="2.75" fill="{color}"/>'
        )

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Live GitHub contribution pulse, language distribution, and activity breakdown">
  <title>K4Z3X0R — Live Activity Pulse &amp; Language Spectrum</title>
  <defs>
    <linearGradient id="pbg-{theme_name}" x1="0" y1="0" x2="0.6" y2="1">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="100%" stop-color="{t['card_bot']}"/>
    </linearGradient>

    <linearGradient id="prim-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['rim']}" stop-opacity="0"/>
      <stop offset="26%" stop-color="{t['cyan']}" stop-opacity="{'0.48' if is_dark else '0.36'}"/>
      <stop offset="68%" stop-color="{t['violet']}" stop-opacity="{'0.42' if is_dark else '0.30'}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="spline-stroke-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['indigo']}"/>
      <stop offset="52%" stop-color="{t['cyan']}"/>
      <stop offset="84%" stop-color="{t['violet']}"/>
      <stop offset="100%" stop-color="{t['rose']}"/>
    </linearGradient>

    <linearGradient id="spline-fill-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{'0.34' if is_dark else '0.24'}"/>
      <stop offset="58%" stop-color="{t['violet']}" stop-opacity="{'0.11' if is_dark else '0.08'}"/>
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0"/>
    </linearGradient>

    <radialGradient id="peak-glow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['rose']}" stop-opacity="{'0.65' if is_dark else '0.40'}"/>
      <stop offset="100%" stop-color="{t['rose']}" stop-opacity="0"/>
    </radialGradient>

    <clipPath id="pclip-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18"/>
    </clipPath>
  </defs>

  <style>
    .beacon {{ animation: beaconPulse 3.6s ease-in-out infinite; }}
    @keyframes beaconPulse {{
      0%, 100% {{ opacity: 0.48; }}
      50% {{ opacity: 1; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .beacon {{ animation: none; }}
    }}
  </style>

  <g clip-path="url(#pclip-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#pbg-{theme_name})"/>
    <line x1="24" y1="1.2" x2="{w - 24}" y2="1.2" stroke="url(#prim-{theme_name})" stroke-width="1.3"/>

    <!-- LEFT PANEL: 52-Week Contribution Velocity Spline -->
    <g>
      <text x="36" y="40" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="15.5" font-weight="700" letter-spacing="-0.2">Contribution pulse</text>
      <text x="36" y="57" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="11.2" font-weight="500">52-week velocity · best streak {m['best_streak']}d</text>

      <!-- Subtle Guide Lines -->
{chr(10).join(guides_svg)}

      <!-- Area Wash & Glowing Spectral Curve -->
      <path d="{area_d}" fill="url(#spline-fill-{theme_name})"/>
      <path d="{spline_d}" fill="none" stroke="url(#spline-stroke-{theme_name})" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>

      <!-- Peak Callout Beacon -->
      <line x1="{px:.1f}" y1="{pill_y + 22:.1f}" x2="{px:.1f}" y2="{py - 5:.1f}" stroke="{t['rose']}" stroke-width="1" opacity="0.65"/>
      <line x1="{px:.1f}" y1="{py + 5:.1f}" x2="{px:.1f}" y2="{cy_bot:.1f}" stroke="{t['rose']}" stroke-width="1" stroke-dasharray="2.5 3" opacity="0.50"/>
      <circle cx="{px:.1f}" cy="{py:.1f}" r="14" fill="url(#peak-glow-{theme_name})" class="beacon"/>
      <circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" fill="{t['card_top']}" stroke="{t['rose']}" stroke-width="2.2"/>

      <rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="22" rx="11" fill="{t['badge_bg']}" stroke="{t['rose']}" stroke-opacity="0.55" stroke-width="1"/>
      <text x="{pill_x + pill_w / 2.0:.1f}" y="{pill_y + 14.3:.1f}" text-anchor="middle" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="9.8" font-weight="600">{esc(peak_label)}</text>

      <!-- Month Ticks -->
{chr(10).join(month_svg)}

      <!-- Recent 26-Week Cadence Strip -->
{chr(10).join(heat_cells)}
      <text x="36" y="241" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="10.2" font-weight="500">Recent 26-week cadence</text>
      <text x="{cx1:.1f}" y="241" text-anchor="end" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="10.2" font-weight="600">{m['total_contributions']:,} total</text>
    </g>

    <!-- Panel Vertical Divider -->
    <line x1="592" y1="26" x2="592" y2="{h - 26}" stroke="{t['divider']}" stroke-width="1"/>

    <!-- RIGHT PANEL: Codebase Languages & Contribution Breakdown -->
    <g>
      <text x="{rx0:.1f}" y="40" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="15.5" font-weight="700" letter-spacing="-0.2">Stack &amp; output</text>
      <text x="{rx0:.1f}" y="57" fill="{t['ink_muted']}" font-family="{SANS_FONT}" font-size="11.2" font-weight="500">Live across public repositories</text>

      <!-- Segmented Language Capsule -->
{chr(10).join(lang_segs)}

      <!-- Language Legend -->
{chr(10).join(lang_legend)}

      <line x1="{rx0:.1f}" y1="136" x2="{rx0 + rw:.1f}" y2="136" stroke="{t['divider']}" stroke-width="1"/>

      <!-- Contribution Breakdown Bars -->
{chr(10).join(split_svg)}
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def link_icon_svg(icon: str, stroke: str) -> str:
    if icon == "globe":
        return (
            f'<circle cx="9" cy="9" r="6.8" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
            f'<ellipse cx="9" cy="9" rx="3.1" ry="6.8" fill="none" stroke="{stroke}" stroke-width="1.2"/>'
            f'<line x1="2.4" y1="9" x2="15.6" y2="9" stroke="{stroke}" stroke-width="1.2"/>'
        )
    if icon == "telegram":
        return (
            f'<path d="M 15.8 2.6 L 2.2 8.2 L 7.4 10.2 L 13.8 5.2 L 9.4 11.6 L 9.4 15.2 L 12 12.6 L 14.8 14.6 Z" '
            f'fill="none" stroke="{stroke}" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/>'
        )
    if icon == "facebook":
        return (
            f'<rect x="2" y="2" width="14" height="14" rx="3.6" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
            f'<path d="M 10 15.5 L 10 9.2 L 12.2 9.2 M 10 9.2 L 8 9.2 M 10 9.2 L 10 7.1 C 10 6.1 10.6 5.5 11.8 5.5 L 12.6 5.5" '
            f'fill="none" stroke="{stroke}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    return (
        f'<rect x="2" y="2" width="14" height="14" rx="4.2" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
        f'<circle cx="9" cy="9" r="3.1" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
        f'<circle cx="13" cy="5" r="0.95" fill="{stroke}"/>'
    )


def build_link_pill(theme_name: str, spec: dict[str, str]) -> str:
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    accent = t[spec["accent_key"]]
    w, h = 218, 54
    slug = spec["slug"]

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['label'])} — {esc(spec['sub'])}">
  <title>{esc(spec['label'])}</title>
  <defs>
    <linearGradient id="lbg-{slug}-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['card_top']}"/>
      <stop offset="100%" stop-color="{t['card_bot']}"/>
    </linearGradient>
    <linearGradient id="lrim-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{accent}" stop-opacity="{'0.50' if is_dark else '0.38'}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="13" fill="url(#lbg-{slug}-{theme_name})" stroke="{t['border']}" stroke-width="1"/>
  <line x1="16" y1="1.1" x2="{w - 16}" y2="1.1" stroke="url(#lrim-{slug}-{theme_name})" stroke-width="1.1"/>

  <!-- Tinted Icon Badge -->
  <rect x="11" y="11" width="32" height="32" rx="9" fill="{accent}" fill-opacity="{'0.13' if is_dark else '0.10'}" stroke="{accent}" stroke-opacity="{'0.30' if is_dark else '0.24'}" stroke-width="1"/>
  <g transform="translate(18, 18)">
    {link_icon_svg(spec['icon'], accent)}
  </g>

  <text x="53" y="25.5" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="12.8" font-weight="600">{esc(spec['label'])}</text>
  <text x="53" y="39.5" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.0" font-weight="500">{esc(spec['sub'])}</text>

  <g transform="translate({w - 22}, 22)" fill="none" stroke="{t['ink_muted']}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">
    <path d="M 1.5 7.5 L 7.5 1.5 M 3.5 1.5 L 7.5 1.5 L 7.5 5.5"/>
  </g>
</svg>
'''


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    assets = root / "assets"
    assets.mkdir(exist_ok=True)

    data = fetch_github_data()
    metrics = compute_metrics(data)

    written = 0
    for theme_name in ("dark", "light"):
        (assets / f"hero-{theme_name}.svg").write_text(
            build_hero_svg(theme_name, metrics), encoding="utf-8"
        )
        written += 1

        for repo_spec in FLAGSHIP_REPOS:
            (assets / f"card-{repo_spec['slug']}-{theme_name}.svg").write_text(
                build_repo_card_svg(theme_name, repo_spec, metrics), encoding="utf-8"
            )
            written += 1

        (assets / f"pulse-{theme_name}.svg").write_text(
            build_pulse_svg(theme_name, metrics), encoding="utf-8"
        )
        written += 1

        for link in LINKS:
            (assets / f"link-{link['slug']}-{theme_name}.svg").write_text(
                build_link_pill(theme_name, link), encoding="utf-8"
            )
            written += 1

    print(
        f"OK: Generated {written} Prism Optics dual-theme SVGs for {OWNER} "
        f"({metrics['total_contributions']:,} contribs, {metrics['total_stars']} stars, "
        f"{metrics['total_forks']} forks, {metrics['followers']} followers)."
    )


if __name__ == "__main__":
    main()
