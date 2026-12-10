#!/usr/bin/env python3
"""Generate K4Z3X0R Tactical Infosec Dossier & Cryptanalytic Aegis SVGs (Dark & Light)."""

from __future__ import annotations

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
        "bg_top": "#0a0d13",
        "bg_mid": "#080b10",
        "bg_bot": "#06080c",
        "panel_top": "#0d1119",
        "panel_bot": "#090c12",
        "header_bg": "#0d121b",
        "console_bg": "#06080d",
        "surface": "#121824",
        "border": "#1d2534",
        "border_hi": "#2d384c",
        "bracket": "#475569",
        "divider": "#18202e",
        "rim": "#ffffff",
        "ink": "#f1f5f9",
        "ink_soft": "#cbd5e1",
        "ink_sub": "#94a3b8",
        "ink_muted": "#64748b",
        "ink_faint": "#3a4559",
        "hex_ghost": "#334155",
        "hex_ghost_op": "0.24",
        "crimson": "#ff3b5c",
        "crimson_soft": "#fb7185",
        "ice": "#38bdf8",
        "emerald": "#10b981",
        "amber": "#f59e0b",
        "violet": "#a78bfa",
        "bar_track": "#151c29",
        "tag_bg": "#111723",
        "tag_stroke": "#222d40",
        "lang_palette": {
            "Java": "#f59e0b",
            "Kotlin": "#a78bfa",
            "JavaScript": "#38bdf8",
            "Python": "#10b981",
            "HTML": "#ff3b5c",
            "Shell": "#94a3b8",
        },
        "is_dark": True,
    },
    "light": {
        "bg_top": "#ffffff",
        "bg_mid": "#fafbfd",
        "bg_bot": "#f3f6fa",
        "panel_top": "#ffffff",
        "panel_bot": "#f7f9fc",
        "header_bg": "#f4f7fb",
        "console_bg": "#f6f8fb",
        "surface": "#eef2f7",
        "border": "#d6dee9",
        "border_hi": "#bac6d8",
        "bracket": "#64748b",
        "divider": "#e2e8f0",
        "rim": "#ffffff",
        "ink": "#0b1220",
        "ink_soft": "#334155",
        "ink_sub": "#475569",
        "ink_muted": "#64748b",
        "ink_faint": "#94a3b8",
        "hex_ghost": "#94a3b8",
        "hex_ghost_op": "0.22",
        "crimson": "#dc2626",
        "crimson_soft": "#e11d48",
        "ice": "#0284c7",
        "emerald": "#059669",
        "amber": "#d97706",
        "violet": "#6d28d9",
        "bar_track": "#e2e8f0",
        "tag_bg": "#f1f5f9",
        "tag_stroke": "#cfd8e5",
        "lang_palette": {
            "Java": "#d97706",
            "Kotlin": "#6d28d9",
            "JavaScript": "#0284c7",
            "Python": "#059669",
            "HTML": "#dc2626",
            "Shell": "#475569",
        },
        "is_dark": False,
    },
}

ARSENAL_REPOS = [
    {
        "slug": "ios",
        "code": "OPS-01",
        "repo": "NguyenNgocAnhTu",
        "display_name": "NguyenNgocAnhTu",
        "domain": "NETWORK & DNS DEFENSE",
        "line1": "iOS traffic inspection, DNS filtering & adblock engine",
        "line2": "for Shadowrocket, Loon, Quantumult X, Surge & Egern.",
        "accent_key": "crimson",
        "icon": "shield_net",
        "tags": ["DNS", "MITM", "iOS"],
        "size": "large",
    },
    {
        "slug": "android",
        "code": "OPS-02",
        "repo": "kazexor-patches",
        "display_name": "kazexor-patches",
        "domain": "BINARY & BYTECODE RE",
        "line1": "408 non-root Android patches (Zalo, Locket, Netflix, Photos)",
        "line2": "with ELF64 scanner, Aurora X0R UI & SLSA-attested builds.",
        "accent_key": "ice",
        "icon": "hex_core",
        "tags": ["DEX", "ELF64", "SLSA"],
        "size": "large",
    },
    {
        "slug": "webfilm",
        "code": "OPS-03",
        "repo": "bypass-webfilm",
        "display_name": "bypass-webfilm",
        "domain": "ANTI-DETECTION",
        "line1": "Anti-adblock bypass & M3U8",
        "line2": "extraction on 68+ VN sites.",
        "accent_key": "crimson",
        "icon": "bypass",
        "tags": ["DOM", "JS"],
        "size": "compact",
    },
    {
        "slug": "gdrive",
        "code": "OPS-04",
        "repo": "GDrive_Turbo_Copy",
        "display_name": "GDrive_Turbo_Copy",
        "domain": "RESILIENT CLOUD OPS",
        "line1": "Multi-threaded Drive transfer",
        "line2": "with checkpoints & Colab.",
        "accent_key": "emerald",
        "icon": "streams",
        "tags": ["API", "Python"],
        "size": "compact",
    },
    {
        "slug": "vmware",
        "code": "OPS-05",
        "repo": "VMware-Workstation-Pro-For-broadcom",
        "display_name": "VMware Archive",
        "domain": "HYPERVISOR LAB",
        "line1": "Broadcom workstation builds",
        "line2": "with verified SHA-256 sums.",
        "accent_key": "amber",
        "icon": "vault",
        "tags": ["SHA-256", "Shell"],
        "size": "compact",
    },
]

LINKS = [
    {"slug": "portal", "label": "Portal", "sub": "duckdns.org", "icon": "globe", "accent_key": "crimson"},
    {"slug": "telegram", "label": "Telegram", "sub": "@NguyenNgocAnhTu", "icon": "telegram", "accent_key": "ice"},
    {"slug": "facebook", "label": "Facebook", "sub": "NguyenNgocAnhTu.VN", "icon": "facebook", "accent_key": "violet"},
    {"slug": "instagram", "label": "Instagram", "sub": "@anhtu_lazy", "icon": "instagram", "accent_key": "emerald"},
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
            "User-Agent": "k4z3x0r-infosec-dossier",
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

    lang_bytes: dict[str, int] = {}
    for r in repos_nodes:
        for edge in r.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            size = int(edge["size"])
            if name in ("Vim Snippet", "Jupyter Notebook"):
                continue
            lang_bytes[name] = lang_bytes.get(name, 0) + size

    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = sorted_langs[:4]
    top_total = max(1, sum(sz for _, sz in top_langs))
    languages = [
        {"name": name, "bytes": sz, "pct": (sz / top_total) * 100.0}
        for name, sz in top_langs
    ]

    cc = data["contributionsCollection"]
    cal = cc["contributionCalendar"]
    all_weeks = cal["weeks"]
    weeks = all_weeks[-52:] if len(all_weeks) >= 52 else all_weeks

    active_days = 0
    best_streak = 0
    cur_streak = 0
    for wk in weeks:
        for d in wk["contributionDays"]:
            cnt = int(d["contributionCount"])
            if cnt > 0:
                active_days += 1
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
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": followers,
        "active_days": active_days,
        "best_streak": best_streak,
        "repo_map": repo_map,
        "languages": languages,
    }


def corner_brackets(
    w: int,
    h: int,
    color: str,
    pad: float = 10.0,
    arm: float = 10.0,
    op: float = 0.55,
    top_y: float | None = None,
) -> str:
    """Machined precision L-brackets at all 4 corners (Swiss defense hardware language)."""
    x0, y0 = pad, (top_y if top_y is not None else pad)
    x1, y1 = w - pad, h - pad
    return (
        f'    <g fill="none" stroke="{color}" stroke-width="1.15" stroke-linecap="square" opacity="{op:.2f}">\n'
        f'      <path d="M {x0} {y0 + arm} L {x0} {y0} L {x0 + arm} {y0}"/>\n'
        f'      <path d="M {x1 - arm} {y0} L {x1} {y0} L {x1} {y0 + arm}"/>\n'
        f'      <path d="M {x0} {y1 - arm} L {x0} {y1} L {x0 + arm} {y1}"/>\n'
        f'      <path d="M {x1 - arm} {y1} L {x1} {y1} L {x1} {y1 - arm}"/>\n'
        f'    </g>'
    )


def build_dossier_svg(theme_name: str, m: dict[str, Any]) -> str:
    """Hero Piece 1: Tactical Information Security Dossier & Cryptanalytic Aegis Core."""
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    w, h = 920, 392

    # Radar / Aegis Scope center on right half
    cx, cy = 720.0, 214.0

    # 72 precision bezel degree ticks around outer scope ring (r=126)
    ticks_svg: list[str] = []
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        is_major = deg % 90 == 0
        is_mid = deg % 30 == 0
        r_in = 115.0 if is_major else (119.0 if is_mid else 122.0)
        r_out = 126.5
        x1 = cx + r_in * math.cos(rad)
        y1 = cy + r_in * math.sin(rad)
        x2 = cx + r_out * math.cos(rad)
        y2 = cy + r_out * math.sin(rad)
        stroke = t["crimson"] if is_major else t["ink_muted"]
        sw = "1.45" if is_major else ("0.95" if is_mid else "0.65")
        op = "0.90" if is_major else ("0.48" if is_mid else "0.24")
        ticks_svg.append(
            f'      <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'
        )

    # Armored Hexagonal Shield points centered at (cx, cy)
    def hex_pts(radius: float) -> str:
        pts_list = []
        for k in range(6):
            ang = math.radians(60 * k - 90)
            pts_list.append(f"{cx + radius * math.cos(ang):.1f},{cy + radius * math.sin(ang):.1f}")
        return " ".join(pts_list)

    # Radar sweep wedge sector (46-degree wedge starting from -90 deg)
    r_sw = 114.0
    ang1 = math.radians(-90)
    ang2 = math.radians(-42)
    wx1, wy1 = cx + r_sw * math.cos(ang1), cy + r_sw * math.sin(ang1)
    wx2, wy2 = cx + r_sw * math.cos(ang2), cy + r_sw * math.sin(ang2)
    sweep_path = f"M {cx:.1f} {cy:.1f} L {wx1:.1f} {wy1:.1f} A {r_sw:.1f} {r_sw:.1f} 0 0 1 {wx2:.1f} {wy2:.1f} Z"

    # Authentic binary magic bytes etched subtly behind the radar scope
    # 7F 45 4C 46 = ELF | 64 65 78 0A = DEX | 50 4B 03 04 = APK/ZIP | 16 03 03 = TLS
    hex_bg_rows = [
        ("0x0000", "7F 45 4C 46 02 01 01 00  00 00 00 00 00 00 00 00"),
        ("0x0010", "64 65 78 0A 30 33 39 00  A4 8F 1C 9E 4B 30 78 52"),
        ("0x0020", "16 03 03 00 F8 01 00 00  F4 03 03 4B 34 5A 33 58"),
        ("0x0030", "50 4B 03 04 14 00 08 08  08 00 92 4E C1 58 E2 19"),
        ("0x0040", "48 89 E5 48 83 EC 20 65  48 8B 04 25 28 00 00 00"),
        ("0x0050", "8D 3D 14 00 00 00 E8 C3  FF FF FF 31 C0 C9 C3 90"),
    ]
    hex_dump_svg = []
    for idx, (addr, payload) in enumerate(hex_bg_rows):
        hy = 92 + idx * 46
        hex_dump_svg.append(
            f'      <text x="536" y="{hy}" fill="{t["hex_ghost"]}" font-family="{MONO_FONT}" '
            f'font-size="8.8" letter-spacing="0.6" opacity="{t["hex_ghost_op"]}">{addr}  {payload}</text>'
        )

    # 2x2 Security Discipline Spec Grid (Left Half)
    disciplines = [
        ("0x01", "Mobile Reverse Engineering", "Android DEX · Smali · ELF64", t["crimson"]),
        ("0x02", "Network & DNS Defense", "iOS Proxy · MITM · Adblock", t["ice"]),
        ("0x03", "Web & Anti-Detection", "DOM Hardening · Anti-Adblock", t["amber"]),
        ("0x04", "Supply-Chain Integrity", "SLSA · SHA-256 · SSH Ed25519", t["emerald"]),
    ]
    disc_svg: list[str] = []
    for idx, (code, title, sub, accent) in enumerate(disciplines):
        col = idx % 2
        row = idx // 2
        dx = 40 + col * 238
        dy = 212 + row * 50
        disc_svg.append(
            f'      <rect x="{dx}" y="{dy}" width="226" height="42" rx="6" fill="{t["tag_bg"]}" stroke="{t["border"]}" stroke-width="1"/>\n'
            f'      <rect x="{dx}" y="{dy + 7}" width="2.5" height="28" rx="1.2" fill="{accent}"/>\n'
            f'      <text x="{dx + 12}" y="{dy + 17.5}" fill="{t["ink"]}" font-family="{SANS_FONT}" font-size="11.4" font-weight="600">{esc(title)}</text>\n'
            f'      <text x="{dx + 216}" y="{dy + 16.5}" text-anchor="end" fill="{accent}" font-family="{MONO_FONT}" font-size="8.8" font-weight="700">{code}</text>\n'
            f'      <text x="{dx + 12}" y="{dy + 33}" fill="{t["ink_muted"]}" font-family="{MONO_FONT}" font-size="9.4" font-weight="500">{esc(sub)}</text>'
        )

    # Bottom Live Telemetry Strip (4 crisp readouts)
    stats = [
        (f"{m['total_contributions']:,}", "Ops / 365d", t["crimson"]),
        (f"{m['total_stars']:,}", "GitHub stars", t["ink"]),
        (f"{m['total_forks']:,}", "Forks", t["ink"]),
        (f"{m['followers']:,}", "Followers", t["ink"]),
        (f"{m['best_streak']}d", "Peak streak", t["emerald"]),
    ]
    stats_svg: list[str] = []
    for idx, (val, lbl, color) in enumerate(stats):
        sx = 40 + idx * 94
        if idx > 0:
            stats_svg.append(
                f'      <line x1="{sx - 12}" y1="332" x2="{sx - 12}" y2="365" stroke="{t["divider"]}" stroke-width="1"/>'
            )
        stats_svg.append(
            f'      <text x="{sx}" y="350" fill="{color}" font-family="{MONO_FONT}" font-size="17" font-weight="700">{esc(val)}</text>\n'
            f'      <text x="{sx}" y="365" fill="{t["ink_muted"]}" font-family="{SANS_FONT}" font-size="10" font-weight="500">{esc(lbl)}</text>'
        )

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Nguyễn Ngọc Anh Tú (k4z3x0r) — Information Security, Reverse Engineering &amp; Network Defense">
  <title>Nguyễn Ngọc Anh Tú (k4z3x0r) — Information Security Dossier</title>
  <defs>
    <linearGradient id="dbg-{theme_name}" x1="0" y1="0" x2="0.8" y2="1">
      <stop offset="0%" stop-color="{t['bg_top']}"/>
      <stop offset="55%" stop-color="{t['bg_mid']}"/>
      <stop offset="100%" stop-color="{t['bg_bot']}"/>
    </linearGradient>

    <linearGradient id="drim-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['crimson']}" stop-opacity="0"/>
      <stop offset="18%" stop-color="{t['crimson']}" stop-opacity="{'0.85' if is_dark else '0.70'}"/>
      <stop offset="56%" stop-color="{t['ice']}" stop-opacity="{'0.45' if is_dark else '0.35'}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>

    <radialGradient id="scope-glow-{theme_name}" cx="78%" cy="54%" r="36%">
      <stop offset="0%" stop-color="{t['crimson']}" stop-opacity="{'0.16' if is_dark else '0.09'}"/>
      <stop offset="55%" stop-color="{t['ice']}" stop-opacity="{'0.06' if is_dark else '0.04'}"/>
      <stop offset="100%" stop-color="{t['crimson']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="sweep-grad-{theme_name}" x1="0" y1="0" x2="1" y2="0.6">
      <stop offset="0%" stop-color="{t['crimson']}" stop-opacity="{'0.34' if is_dark else '0.22'}"/>
      <stop offset="100%" stop-color="{t['crimson']}" stop-opacity="0"/>
    </linearGradient>

    <linearGradient id="shield-fill-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{'#182030' if is_dark else '#ffffff'}"/>
      <stop offset="100%" stop-color="{'#0a0e16' if is_dark else '#eef2f8'}"/>
    </linearGradient>

    <linearGradient id="shield-stroke-{theme_name}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['crimson']}"/>
      <stop offset="55%" stop-color="{'#f8fafc' if is_dark else '#475569'}" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="{t['ice']}"/>
    </linearGradient>

    <pattern id="sec-grid-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['border']}" stroke-width="0.55" opacity="{'0.42' if is_dark else '0.50'}"/>
    </pattern>

    <radialGradient id="grid-fade-{theme_name}" cx="78%" cy="54%" r="48%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="70%" stop-color="#ffffff" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <mask id="sec-grid-mask-{theme_name}">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#grid-fade-{theme_name})"/>
    </mask>

    <filter id="crimson-blur-{theme_name}" x="-35%" y="-35%" width="170%" height="170%">
      <feGaussianBlur stdDeviation="7"/>
    </filter>

    <clipPath id="dclip-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10"/>
    </clipPath>
  </defs>

  <style>
    .radar-sweep {{ transform-origin: {cx:.1f}px {cy:.1f}px; animation: radarSpin 11s linear infinite; }}
    .cipher-ccw {{ transform-origin: {cx:.1f}px {cy:.1f}px; animation: spinCCW 36s linear infinite; }}
    .pulse-live {{ animation: livePulse 2.8s ease-in-out infinite; }}
    .blink-cur {{ animation: curBlink 1.15s steps(2, start) infinite; }}
    @keyframes radarSpin {{
      0% {{ transform: rotate(0deg); }}
      100% {{ transform: rotate(360deg); }}
    }}
    @keyframes spinCCW {{
      0% {{ transform: rotate(360deg); }}
      100% {{ transform: rotate(0deg); }}
    }}
    @keyframes livePulse {{
      0%, 100% {{ opacity: 0.42; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes curBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .radar-sweep, .cipher-ccw, .pulse-live, .blink-cur {{ animation: none; }}
    }}
  </style>

  <g clip-path="url(#dclip-{theme_name})">
    <!-- Base Matte Carbon / Archival Paper Canvas -->
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#dbg-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#sec-grid-{theme_name})" mask="url(#sec-grid-mask-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#scope-glow-{theme_name})"/>

    <!-- Top Specular Tactical Rim -->
    <line x1="0" y1="1.2" x2="{w}" y2="1.2" stroke="url(#drim-{theme_name})" stroke-width="1.8"/>

    <!-- TOP MACHINED CLASSIFICATION BAR -->
    <rect x="0" y="1" width="{w}" height="40" fill="{t['header_bg']}" fill-opacity="0.88"/>
    <line x1="0" y1="41" x2="{w}" y2="41" stroke="{t['border']}" stroke-width="1"/>

    <circle cx="24" cy="21" r="3.6" fill="{t['crimson']}" class="pulse-live"/>
    <circle cx="24" cy="21" r="7.5" fill="{t['crimson']}" opacity="0.18" class="pulse-live"/>
    <text x="38" y="24.5" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="700" letter-spacing="1.6">INFOSEC // SECURITY RESEARCH</text>

    <!-- Verified Ed25519 Cryptographic Pill -->
    <rect x="304" y="10.5" width="134" height="21" rx="4" fill="{t['emerald']}" fill-opacity="{'0.11' if is_dark else '0.09'}" stroke="{t['emerald']}" stroke-opacity="0.38" stroke-width="0.9"/>
    <circle cx="316" cy="21" r="2.6" fill="{t['emerald']}"/>
    <text x="325" y="24.3" fill="{t['emerald']}" font-family="{MONO_FONT}" font-size="9.2" font-weight="700" letter-spacing="0.8">ED25519 VERIFIED</text>

    <text x="896" y="24.5" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10" font-weight="600" letter-spacing="1.2">@{esc(m['login']).upper()} · {esc(m['location']).upper()}</text>

    <!-- RIGHT ZONE: Authentic Binary Magic-Byte Watermark + CRYPTANALYTIC AEGIS RADAR CORE -->
    <g>
      <!-- Subtle ELF / DEX / TLS / APK Hex Watermark -->
{chr(10).join(hex_dump_svg)}

      <!-- Subtle Crosshair Axis Lines -->
      <line x1="{cx - 146:.1f}" y1="{cy:.1f}" x2="{cx + 146:.1f}" y2="{cy:.1f}" stroke="{t['border_hi']}" stroke-width="0.7" stroke-dasharray="3 5" opacity="0.65"/>
      <line x1="{cx:.1f}" y1="{cy - 142:.1f}" x2="{cx:.1f}" y2="{cy + 142:.1f}" stroke="{t['border_hi']}" stroke-width="0.7" stroke-dasharray="3 5" opacity="0.65"/>

      <!-- Outer Precision Telemetry Bezel -->
      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="127" fill="none" stroke="{t['border_hi']}" stroke-width="1"/>
      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="96" fill="none" stroke="{t['border']}" stroke-width="0.9"/>
      <circle cx="{cx:.1f}" cy="{cy:.1f}" r="66" fill="none" stroke="{t['border']}" stroke-width="0.8" stroke-dasharray="2 4"/>
{chr(10).join(ticks_svg)}

      <!-- Counter-Rotating Cryptographic Cipher Ring -->
      <g class="cipher-ccw">
        <circle cx="{cx:.1f}" cy="{cy:.1f}" r="106" fill="none" stroke="{t['ice']}" stroke-width="1.35" stroke-dasharray="26 16 8 22 44 18" opacity="{'0.55' if is_dark else '0.48'}"/>
        <circle cx="{cx:.1f}" cy="{cy:.1f}" r="82" fill="none" stroke="{t['crimson']}" stroke-width="1.15" stroke-dasharray="14 28 32 18" opacity="{'0.62' if is_dark else '0.50'}"/>
      </g>

      <!-- Live Tactical Threat-Scope Sweep Sector -->
      <g class="radar-sweep">
        <path d="{sweep_path}" fill="url(#sweep-grad-{theme_name})"/>
        <line x1="{cx:.1f}" y1="{cy:.1f}" x2="{wx1:.1f}" y2="{wy1:.1f}" stroke="{t['crimson']}" stroke-width="1.6" stroke-linecap="round" opacity="0.92"/>
      </g>

      <!-- Armored Hexagonal Aegis Shield Core -->
      <polygon points="{hex_pts(48)}" fill="{t['crimson']}" opacity="{'0.18' if is_dark else '0.10'}" filter="url(#crimson-blur-{theme_name})"/>
      <polygon points="{hex_pts(48)}" fill="url(#shield-fill-{theme_name})" stroke="url(#shield-stroke-{theme_name})" stroke-width="1.75" stroke-linejoin="miter"/>
      <polygon points="{hex_pts(39)}" fill="none" stroke="{t['border_hi']}" stroke-width="0.85"/>

      <!-- Precision Geometric K4 Emblem Inside Aegis Shield -->
      <g transform="translate({cx - 14.5:.1f}, {cy - 12.5:.1f})" fill="none" stroke="{t['ink']}" stroke-width="2.4" stroke-linecap="square" stroke-linejoin="miter">
        <path d="M 0 0 L 0 20 M 10 0 L 1 10 L 11 20"/>
        <path d="M 25 20 L 25 0 L 16 13 L 29 13"/>
      </g>
      <text x="{cx:.1f}" y="{cy + 24:.1f}" text-anchor="middle" fill="{t['crimson']}" font-family="{MONO_FONT}" font-size="8.2" font-weight="700" letter-spacing="2.2">AEGIS</text>

      <!-- 4 Cardinal Infosec Domain Markers Around Bezel -->
      <!-- North: ELF / DEX -->
      <rect x="{cx - 35:.1f}" y="{cy - 146:.1f}" width="70" height="17" rx="3" fill="{t['panel_top']}" stroke="{t['crimson']}" stroke-opacity="0.55" stroke-width="0.9"/>
      <text x="{cx:.1f}" y="{cy - 134.5:.1f}" text-anchor="middle" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="8.6" font-weight="700" letter-spacing="0.8">ELF · DEX</text>

      <!-- South: SLSA / SHA -->
      <rect x="{cx - 39:.1f}" y="{cy + 130:.1f}" width="78" height="17" rx="3" fill="{t['panel_top']}" stroke="{t['emerald']}" stroke-opacity="0.55" stroke-width="0.9"/>
      <text x="{cx:.1f}" y="{cy + 141.5:.1f}" text-anchor="middle" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="8.6" font-weight="700" letter-spacing="0.8">SLSA · SHA</text>

      <!-- West: EVASION -->
      <rect x="{cx - 168:.1f}" y="{cy - 8.5:.1f}" width="58" height="17" rx="3" fill="{t['panel_top']}" stroke="{t['amber']}" stroke-opacity="0.55" stroke-width="0.9"/>
      <text x="{cx - 139:.1f}" y="{cy + 3:.1f}" text-anchor="middle" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="8.4" font-weight="700" letter-spacing="0.7">EVASION</text>

      <!-- East: DNS · TLS -->
      <rect x="{cx + 110:.1f}" y="{cy - 8.5:.1f}" width="66" height="17" rx="3" fill="{t['panel_top']}" stroke="{t['ice']}" stroke-opacity="0.55" stroke-width="0.9"/>
      <text x="{cx + 143:.1f}" y="{cy + 3:.1f}" text-anchor="middle" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="8.4" font-weight="700" letter-spacing="0.7">DNS · TLS</text>
    </g>

    <!-- LEFT ZONE: SECURITY RESEARCHER CREDENTIAL -->
    <g>
      <!-- Hero Name -->
      <text x="40" y="96" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="36" font-weight="700" letter-spacing="-1.0">{esc(m['name'])}</text>

      <!-- Unmistakable Infosec Specialization Subtitle -->
      <text x="40" y="124" fill="{t['crimson']}" font-family="{SANS_FONT}" font-size="14" font-weight="600" letter-spacing="0.1">Information Security · Reverse Engineering · Network Defense</text>

      <!-- Signature Terminal Prompt Bio -->
      <rect x="40" y="142" width="464" height="32" rx="6" fill="{t['console_bg']}" stroke="{t['border']}" stroke-width="1"/>
      <text x="54" y="162.5" fill="{t['crimson']}" font-family="{MONO_FONT}" font-size="12.5" font-weight="700">$</text>
      <text x="69" y="162.5" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="12.5" font-weight="500">{esc(m['bio'])}</text>
      <rect x="245" y="152" width="7" height="13" fill="{t['crimson']}" class="blink-cur"/>
      <text x="492" y="162" text-anchor="end" fill="{t['ink_faint']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="600">UID:0xK4</text>

      <!-- Section Micro-Label -->
      <text x="40" y="201" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="9.5" font-weight="600" letter-spacing="1.4">CORE SECURITY DISCIPLINES</text>

      <!-- 2x2 Core Security Discipline Plates -->
{chr(10).join(disc_svg)}

      <!-- Bottom Divider + Live Telemetry -->
      <line x1="40" y1="322" x2="504" y2="322" stroke="{t['divider']}" stroke-width="1"/>
{chr(10).join(stats_svg)}
    </g>

    <!-- Precision Machined Corner Registration Brackets (framing main body below header bar) -->
{corner_brackets(w, h, t['bracket'], pad=11.0, arm=9.0, op=0.42, top_y=52.0)}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def arsenal_icon_svg(icon: str, color: str) -> str:
    if icon == "shield_net":
        return (
            f'<path d="M 12 2.8 L 19.5 6 L 19.5 11.8 C 19.5 16.4 16.2 19.8 12 21.2 C 7.8 19.8 4.5 16.4 4.5 11.8 L 4.5 6 Z" '
            f'fill="none" stroke="{color}" stroke-width="1.55" stroke-linejoin="round"/>'
            f'<path d="M 8.5 11.8 L 11 14.3 L 15.8 9.2" fill="none" stroke="{color}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if icon == "hex_core":
        return (
            f'<polygon points="12,2.8 19.8,7.3 19.8,16.7 12,21.2 4.2,16.7 4.2,7.3" fill="none" stroke="{color}" stroke-width="1.55" stroke-linejoin="miter"/>'
            f'<circle cx="12" cy="12" r="3.2" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<path d="M 12 2.8 L 12 8.8 M 12 15.2 L 12 21.2" stroke="{color}" stroke-width="1.2" opacity="0.7"/>'
        )
    if icon == "bypass":
        return (
            f'<path d="M 4 7 L 14 7 L 20 12 L 14 17 L 4 17 Z" fill="none" stroke="{color}" stroke-width="1.55" stroke-linejoin="round"/>'
            f'<path d="M 9 10 L 13 12 L 9 14" fill="none" stroke="{color}" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if icon == "streams":
        return (
            f'<path d="M 4.5 7.5 L 10 12 L 4.5 16.5 M 11 7.5 L 16.5 12 L 11 16.5" fill="none" stroke="{color}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="19.5" y1="6.5" x2="19.5" y2="17.5" stroke="{color}" stroke-width="1.65" stroke-linecap="round"/>'
        )
    return (
        f'<rect x="4" y="5" width="16" height="14" rx="2.5" fill="none" stroke="{color}" stroke-width="1.55"/>'
        f'<circle cx="12" cy="12" r="3" fill="none" stroke="{color}" stroke-width="1.45"/>'
        f'<line x1="12" y1="5" x2="12" y2="9" stroke="{color}" stroke-width="1.3"/>'
    )


def build_arsenal_card_svg(theme_name: str, spec: dict[str, Any], m: dict[str, Any]) -> str:
    """Machined tactical case-file repository plate (clickable in README)."""
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    accent = t[spec["accent_key"]]
    repo_info = m["repo_map"].get(spec["repo"], {})
    stars = int(repo_info.get("stargazerCount", 0))
    forks = int(repo_info.get("forkCount", 0))

    is_large = spec["size"] == "large"
    w, h = (452, 162) if is_large else (298, 144)
    rx = 8
    slug = spec["slug"]
    pad = 20 if is_large else 16

    # Micro security tags in bottom-left
    tags_svg: list[str] = []
    tx = float(pad)
    for tag in spec["tags"]:
        tw = max(32.0, len(tag) * 6.4 + 14.0)
        tags_svg.append(
            f'    <rect x="{tx:.1f}" y="{h - 36}" width="{tw:.1f}" height="20" rx="4" fill="{t["tag_bg"]}" stroke="{t["tag_stroke"]}" stroke-width="0.9"/>\n'
            f'    <text x="{tx + tw / 2.0:.1f}" y="{h - 22.8}" text-anchor="middle" fill="{t["ink_soft"]}" font-family="{MONO_FONT}" font-size="9.2" font-weight="600">{esc(tag)}</text>'
        )
        tx += tw + 6.0

    # Subtle schematic blueprint overlay on right side of large cards
    blueprint_svg = ""
    if is_large:
        if spec["icon"] == "shield_net":
            blueprint_svg = (
                f'    <g opacity="{"0.16" if is_dark else "0.14"}" fill="none" stroke="{accent}">\n'
                f'      <path d="M 380 28 L 424 28 L 434 38 L 434 78 L 380 78 Z" stroke-width="0.9" stroke-dasharray="3 3"/>\n'
                f'      <circle cx="407" cy="53" r="14" stroke-width="1"/>\n'
                f'      <line x1="370" y1="53" x2="444" y2="53" stroke-width="0.7"/>\n'
                f'      <line x1="407" y1="20" x2="407" y2="86" stroke-width="0.7"/>\n'
                f'    </g>'
            )
        else:
            blueprint_svg = (
                f'    <g opacity="{"0.16" if is_dark else "0.14"}" fill="none" stroke="{accent}">\n'
                f'      <polygon points="407,22 433,37 433,67 407,82 381,67 381,37" stroke-width="1"/>\n'
                f'      <polygon points="407,33 423,42 423,62 407,71 391,62 391,42" stroke-width="0.85" stroke-dasharray="2 3"/>\n'
                f'      <circle cx="407" cy="52" r="3" fill="{accent}" stroke="none"/>\n'
                f'    </g>'
            )

    star_x = w - 76 if forks > 0 else w - 34
    fork_svg = ""
    if forks > 0:
        fork_svg = (
            f'    <g transform="translate({w - 46}, {h - 32.5})" fill="none" stroke="{t["ink_muted"]}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">\n'
            f'      <circle cx="3" cy="3" r="1.7"/><circle cx="9.5" cy="3" r="1.7"/><circle cx="6.25" cy="10.5" r="1.7"/>\n'
            f'      <path d="M 3 4.8 C 3 7.2 6.25 7.2 6.25 8.8 M 9.5 4.8 C 9.5 7.2 6.25 7.2 6.25 8.8"/>\n'
            f'    </g>\n'
            f'    <text x="{w - 31}" y="{h - 21.5}" fill="{t["ink_sub"]}" font-family="{MONO_FONT}" font-size="10.8" font-weight="600">{forks}</text>'
        )

    title_fs = 16.2 if is_large else 13.8
    desc_fs = 12.2 if is_large else 11.4
    text_x = pad + 44
    title_y = 40 if is_large else 36
    domain_y = 55 if is_large else 51
    d1_y = 89 if is_large else 79
    d2_y = 107 if is_large else 96

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['code'])} {esc(spec['display_name'])} — {esc(spec['domain'])}">
  <title>{esc(spec['code'])} · {esc(spec['display_name'])} — {esc(spec['domain'])}</title>
  <defs>
    <linearGradient id="abg-{slug}-{theme_name}" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="{t['panel_top']}"/>
      <stop offset="100%" stop-color="{t['panel_bot']}"/>
    </linearGradient>
    <radialGradient id="aglow-{slug}-{theme_name}" cx="95%" cy="10%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{'0.14' if is_dark else '0.09'}"/>
      <stop offset="65%" stop-color="{accent}" stop-opacity="0.02"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="aclip-{slug}-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}"/>
    </clipPath>
  </defs>

  <g clip-path="url(#aclip-{slug}-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#abg-{slug}-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#aglow-{slug}-{theme_name})"/>

    <!-- Machined Left Accent Rail -->
    <rect x="0" y="0" width="3.2" height="{h}" fill="{accent}"/>
{blueprint_svg}

    <!-- Tactical Icon Box -->
    <rect x="{pad}" y="{19 if is_large else 16}" width="34" height="34" rx="6" fill="{accent}" fill-opacity="{'0.11' if is_dark else '0.09'}" stroke="{accent}" stroke-opacity="0.34" stroke-width="1"/>
    <g transform="translate({pad + 5}, {24 if is_large else 21})">
      {arsenal_icon_svg(spec['icon'], accent)}
    </g>

    <!-- Case Code + Repo Title + Domain -->
    <text x="{text_x}" y="{title_y}" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="{title_fs}" font-weight="700" letter-spacing="-0.25">{esc(spec['display_name'])}</text>
    <text x="{text_x}" y="{domain_y}" fill="{accent}" font-family="{MONO_FONT}" font-size="9.4" font-weight="700" letter-spacing="0.9">{esc(spec['code'])} // {esc(spec['domain'])}</text>

    <!-- Open-Link Tactical Chevron -->
    <g transform="translate({w - 26}, {20 if is_large else 17})" fill="none" stroke="{t['ink_muted']}" stroke-width="1.4" stroke-linecap="square" stroke-linejoin="miter">
      <path d="M 2 9 L 9 2 M 3.5 2 L 9 2 L 9 7.5"/>
    </g>

    <!-- Description -->
    <text x="{pad}" y="{d1_y}" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="{desc_fs}" font-weight="400">{esc(spec['line1'])}</text>
    <text x="{pad}" y="{d2_y}" fill="{t['ink_sub']}" font-family="{SANS_FONT}" font-size="{desc_fs}" font-weight="400">{esc(spec['line2'])}</text>

    <!-- Footer Divider + Tags + Live Stars/Forks -->
    <line x1="{pad}" y1="{h - 44}" x2="{w - pad}" y2="{h - 44}" stroke="{t['divider']}" stroke-width="1"/>
{chr(10).join(tags_svg)}

    <g transform="translate({star_x - 15}, {h - 32.5})">
      <polygon points="6,0.8 7.6,4.2 11.4,4.7 8.6,7.3 9.3,11.0 6,9.2 2.7,11.0 3.4,7.3 0.6,4.7 4.4,4.2" fill="{t['amber']}"/>
    </g>
    <text x="{star_x}" y="{h - 21.5}" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="10.8" font-weight="700">{stars}</text>
{fork_svg}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def build_secops_console_svg(theme_name: str, m: dict[str, Any]) -> str:
    """Piece 3: Authentic Infosec Verification Terminal & Posture Matrix (ZERO generic charts!)."""
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    w, h = 920, 248

    # Right panel: Segmented LED-style Security Posture Bars (16 discrete tactical segments per row)
    rx0 = 588.0
    rw = 296.0
    posture_rows = [
        ("Binary & Bytecode RE", "ELF64 · DEX", 15, t["crimson"]),
        ("Network & DNS Defense", "MITM · Proxy", 15, t["ice"]),
        ("Client & Web Evasion", "DOM · Streams", 14, t["amber"]),
        ("Supply-Chain Security", "SLSA · Ed25519", 16, t["emerald"]),
    ]
    posture_svg: list[str] = []
    n_segs = 16
    seg_gap = 3.0
    seg_w = (rw - seg_gap * (n_segs - 1)) / n_segs
    for idx, (label, spec_txt, filled, color) in enumerate(posture_rows):
        py = 68.0 + idx * 32.0
        posture_svg.append(
            f'      <text x="{rx0:.1f}" y="{py:.1f}" fill="{t["ink_soft"]}" font-family="{SANS_FONT}" font-size="11" font-weight="600">{esc(label)}</text>\n'
            f'      <text x="{rx0 + rw:.1f}" y="{py:.1f}" text-anchor="end" fill="{t["ink_muted"]}" font-family="{MONO_FONT}" font-size="9.5" font-weight="600">{esc(spec_txt)}</text>'
        )
        for s in range(n_segs):
            sx = rx0 + s * (seg_w + seg_gap)
            is_lit = s < filled
            fill_c = color if is_lit else t["bar_track"]
            fill_op = ("0.90" if s >= filled - 2 else "0.72") if is_lit else "1.0"
            posture_svg.append(
                f'      <rect x="{sx:.1f}" y="{py + 6.5:.1f}" width="{seg_w:.1f}" height="5.5" rx="1.2" fill="{fill_c}" fill-opacity="{fill_op}"/>'
            )

    # Compact live language spectrum strip at bottom of right panel
    langs = m["languages"]
    lang_segs: list[str] = []
    lang_inline: list[str] = []
    cur_x = rx0
    lg_gap = 2.5
    usable_w = rw - lg_gap * max(0, len(langs) - 1)
    raw_ws = [max(10.0, usable_w * (lg["pct"] / 100.0)) for lg in langs]
    scale_f = usable_w / max(1.0, sum(raw_ws))
    seg_ws = [sw * scale_f for sw in raw_ws]
    for idx, lg in enumerate(langs):
        lname = lg["name"]
        lpct = lg["pct"]
        sw = seg_ws[idx] if idx < len(langs) - 1 else max(6.0, (rx0 + rw) - cur_x)
        lcolor = t["lang_palette"].get(lname, t["ink_muted"])
        lang_segs.append(
            f'      <rect x="{cur_x:.1f}" y="206" width="{sw:.1f}" height="5.5" rx="2.5" fill="{lcolor}"/>'
        )
        cur_x += sw + lg_gap

        short_name = "JS" if lname == "JavaScript" else lname
        inline_xs = [588.0, 661.0, 748.0, 813.0]
        ix = inline_xs[idx] if idx < len(inline_xs) else rx0 + idx * 74.0
        lang_inline.append(
            f'      <circle cx="{ix + 3.5:.1f}" cy="224" r="3" fill="{lcolor}"/>\n'
            f'      <text x="{ix + 11:.1f}" y="227.5" fill="{t["ink_muted"]}" font-family="{MONO_FONT}" font-size="9.4" font-weight="600">{esc(short_name)} {lpct:.0f}%</text>'
        )

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="K4Z3X0R Security Attestation Console &amp; Defensive Capability Matrix">
  <title>K4Z3X0R — Cryptographic Attestation Console &amp; Capability Matrix</title>
  <defs>
    <linearGradient id="sbg-{theme_name}" x1="0" y1="0" x2="0.6" y2="1">
      <stop offset="0%" stop-color="{t['panel_top']}"/>
      <stop offset="100%" stop-color="{t['panel_bot']}"/>
    </linearGradient>
    <linearGradient id="srim-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['crimson']}" stop-opacity="0"/>
      <stop offset="30%" stop-color="{t['ice']}" stop-opacity="{'0.55' if is_dark else '0.45'}"/>
      <stop offset="72%" stop-color="{t['emerald']}" stop-opacity="{'0.50' if is_dark else '0.38'}"/>
      <stop offset="100%" stop-color="{t['rim']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="sclip-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10"/>
    </clipPath>
  </defs>

  <style>
    .term-cur {{ animation: curFade 1.15s steps(2, start) infinite; }}
    @keyframes curFade {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .term-cur {{ animation: none; }}
    }}
  </style>

  <g clip-path="url(#sclip-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#sbg-{theme_name})"/>
    <line x1="0" y1="1.2" x2="{w}" y2="1.2" stroke="url(#srim-{theme_name})" stroke-width="1.5"/>

    <!-- LEFT PANEL: LIVE SECURITY VERIFICATION CONSOLE -->
    <rect x="0" y="1" width="562" height="{h - 2}" fill="{t['console_bg']}"/>
    <rect x="0" y="1" width="562" height="34" fill="{t['header_bg']}"/>
    <line x1="0" y1="35" x2="562" y2="35" stroke="{t['border']}" stroke-width="1"/>

    <!-- Minimal Hardware Window Status Indicators -->
    <circle cx="20" cy="18" r="3.2" fill="{t['crimson']}"/>
    <circle cx="33" cy="18" r="3.2" fill="{t['amber']}"/>
    <circle cx="46" cy="18" r="3.2" fill="{t['emerald']}"/>
    <text x="64" y="21.5" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10" font-weight="600">k4z3x0r@sec-lab:~ — attestation &amp; telemetry</text>
    <text x="544" y="21.5" text-anchor="end" fill="{t['emerald']}" font-family="{MONO_FONT}" font-size="9.2" font-weight="700">VERIFIED</text>

    <!-- Terminal Command 1: Cryptographic Attestation -->
    <text x="20" y="59" fill="{t['crimson']}" font-family="{MONO_FONT}" font-size="11" font-weight="700">$</text>
    <text x="33" y="59" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="11" font-weight="600">ssh-keygen -Y verify -n git k4z3x0r.sig</text>

    <text x="20" y="79" fill="{t['emerald']}" font-family="{MONO_FONT}" font-size="10.6" font-weight="700">[PASS]</text>
    <text x="68" y="79" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="10.6">Good "git" signature · Ed25519 hardware-bound key</text>

    <text x="20" y="97" fill="{t['emerald']}" font-family="{MONO_FONT}" font-size="10.6" font-weight="700">[PASS]</text>
    <text x="68" y="97" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="10.6">SLSA Build Provenance &amp; SHA-256 checksum artifacts</text>

    <!-- Terminal Command 2: Live Profile Inspection -->
    <text x="20" y="124" fill="{t['crimson']}" font-family="{MONO_FONT}" font-size="11" font-weight="700">$</text>
    <text x="33" y="124" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="11" font-weight="600">readelf -h --profile /usr/bin/k4z3x0r</text>

    <text x="28" y="145" fill="{t['ice']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600">FOCUS</text>
    <text x="98" y="145" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5">:</text>
    <text x="110" y="145" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="10.5">InfoSec · Android DEX/ELF64 · iOS DNS/Proxy</text>

    <text x="28" y="163" fill="{t['ice']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600">HARDENING</text>
    <text x="98" y="163" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5">:</text>
    <text x="110" y="163" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="10.5">Non-root Patching · Zero-PII · Anti-Adblock</text>

    <text x="28" y="181" fill="{t['ice']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600">ACTIVITY</text>
    <text x="98" y="181" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5">:</text>
    <text x="110" y="181" fill="{t['ink']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600">{m['total_commits']:,} commits · {m['total_prs']:,} PRs · {m['active_days']}/365 active days</text>

    <text x="28" y="199" fill="{t['ice']}" font-family="{MONO_FONT}" font-size="10.5" font-weight="600">IMPACT</text>
    <text x="98" y="199" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.5">:</text>
    <text x="110" y="199" fill="{t['ink_soft']}" font-family="{MONO_FONT}" font-size="10.5">{m['total_stars']:,} stars · {m['total_forks']:,} forks · {m['followers']:,} followers · streak {m['best_streak']}d</text>

    <!-- Active Prompt Cursor -->
    <text x="20" y="227" fill="{t['crimson']}" font-family="{MONO_FONT}" font-size="11" font-weight="700">$</text>
    <text x="33" y="227" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="10.6">awaiting next target...</text>
    <rect x="176" y="217" width="6.5" height="12.5" fill="{t['crimson']}" class="term-cur"/>

    <!-- Vertical Hardware Seam -->
    <line x1="562" y1="0" x2="562" y2="{h}" stroke="{t['border']}" stroke-width="1"/>

    <!-- RIGHT PANEL: CAPABILITY MATRIX & LIVE CODEBASE -->
    <g>
      <text x="{rx0:.1f}" y="31" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="14.2" font-weight="700" letter-spacing="-0.2">Security capability matrix</text>
      <text x="{rx0 + rw:.1f}" y="31" text-anchor="end" fill="{t['crimson']}" font-family="{MONO_FONT}" font-size="9.4" font-weight="700">ACTIVE</text>
      <line x1="{rx0:.1f}" y1="43" x2="{rx0 + rw:.1f}" y2="43" stroke="{t['divider']}" stroke-width="1"/>

{chr(10).join(posture_svg)}

      <!-- Live Codebase Language Spectrum -->
      <line x1="{rx0:.1f}" y1="192" x2="{rx0 + rw:.1f}" y2="192" stroke="{t['divider']}" stroke-width="1"/>
{chr(10).join(lang_segs)}
{chr(10).join(lang_inline)}
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{t['border']}" stroke-width="1"/>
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
            f'<rect x="2" y="2" width="14" height="14" rx="3.2" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
            f'<path d="M 10 15.5 L 10 9.2 L 12.2 9.2 M 10 9.2 L 8 9.2 M 10 9.2 L 10 7.1 C 10 6.1 10.6 5.5 11.8 5.5 L 12.6 5.5" '
            f'fill="none" stroke="{stroke}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    return (
        f'<rect x="2" y="2" width="14" height="14" rx="3.8" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
        f'<circle cx="9" cy="9" r="3.1" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
        f'<circle cx="13" cy="5" r="0.95" fill="{stroke}"/>'
    )


def build_link_pill(theme_name: str, spec: dict[str, str]) -> str:
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    accent = t[spec["accent_key"]]
    w, h = 218, 52
    slug = spec["slug"]

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['label'])} — {esc(spec['sub'])}">
  <title>{esc(spec['label'])}</title>
  <defs>
    <linearGradient id="lbg-{slug}-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['panel_top']}"/>
      <stop offset="100%" stop-color="{t['panel_bot']}"/>
    </linearGradient>
    <clipPath id="lclip-{slug}-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8"/>
    </clipPath>
  </defs>

  <g clip-path="url(#lclip-{slug}-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#lbg-{slug}-{theme_name})"/>
    <rect x="0" y="0" width="2.8" height="{h}" fill="{accent}"/>

    <rect x="12" y="10" width="32" height="32" rx="6" fill="{accent}" fill-opacity="{'0.11' if is_dark else '0.09'}" stroke="{accent}" stroke-opacity="0.30" stroke-width="0.9"/>
    <g transform="translate(19, 17)">
      {link_icon_svg(spec['icon'], accent)}
    </g>

    <text x="54" y="24.5" fill="{t['ink']}" font-family="{DISPLAY_FONT}" font-size="12.6" font-weight="700">{esc(spec['label'])}</text>
    <text x="54" y="38.5" fill="{t['ink_muted']}" font-family="{MONO_FONT}" font-size="8.9" font-weight="500">{esc(spec['sub'])}</text>

    <g transform="translate({w - 21}, 21)" fill="none" stroke="{t['ink_muted']}" stroke-width="1.35" stroke-linecap="square">
      <path d="M 1.5 7.5 L 7.5 1.5 M 3.5 1.5 L 7.5 1.5 L 7.5 5.5"/>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{t['border']}" stroke-width="1"/>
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
        (assets / f"dossier-{theme_name}.svg").write_text(
            build_dossier_svg(theme_name, metrics), encoding="utf-8"
        )
        written += 1

        for repo_spec in ARSENAL_REPOS:
            (assets / f"card-{repo_spec['slug']}-{theme_name}.svg").write_text(
                build_arsenal_card_svg(theme_name, repo_spec, metrics), encoding="utf-8"
            )
            written += 1

        (assets / f"secops-{theme_name}.svg").write_text(
            build_secops_console_svg(theme_name, metrics), encoding="utf-8"
        )
        written += 1

        for link in LINKS:
            (assets / f"link-{link['slug']}-{theme_name}.svg").write_text(
                build_link_pill(theme_name, link), encoding="utf-8"
            )
            written += 1

    print(
        f"OK: Generated {written} Tactical Infosec Dossier SVGs for {OWNER} "
        f"({metrics['total_contributions']:,} ops, {metrics['total_stars']} stars, "
        f"{metrics['total_forks']} forks, {metrics['followers']} followers)."
    )


if __name__ == "__main__":
    main()
