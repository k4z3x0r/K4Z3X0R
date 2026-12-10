#!/usr/bin/env python3
"""Generate K4Z3X0R Real-Time Cinematic 3D Infosec GIFs & Dual-Theme SVGs."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import html
import json
import math
import os
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "k4z3x0r")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPO_ROOT = Path(__file__).resolve().parents[2]
FONTS_DIR = REPO_ROOT / ".github" / "fonts"
STATE_FILE = REPO_ROOT / ".github" / "telemetry_state.json"

ICT_TZ = datetime.timezone(datetime.timedelta(hours=7))

DISPLAY_FONT_SVG = (
    "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI Variable Display',"
    "'Inter','Segoe UI',Helvetica,Arial,sans-serif"
)
SANS_FONT_SVG = (
    "-apple-system,BlinkMacSystemFont,'SF Pro Text','Segoe UI Variable Text',"
    "'Inter','Segoe UI',Helvetica,Arial,sans-serif"
)
MONO_FONT_SVG = (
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
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        forkCount
        pushedAt
        latestRelease {
          tagName
          publishedAt
        }
        defaultBranchRef {
          name
          target {
            ... on Commit {
              abbreviatedOid
              committedDate
              messageHeadline
            }
          }
        }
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
        "bg_top": "#090c12",
        "bg_mid": "#070a0f",
        "bg_bot": "#05070b",
        "panel_top": "#0d111a",
        "panel_bot": "#090c13",
        "header_bg": "#0c111b",
        "console_bg": "#06080d",
        "surface": "#111724",
        "border": "#1d2636",
        "border_hi": "#2d3a50",
        "bracket": "#475569",
        "divider": "#182130",
        "ink": "#f1f5f9",
        "ink_soft": "#cbd5e1",
        "ink_sub": "#94a3b8",
        "ink_muted": "#64748b",
        "ink_faint": "#3b475d",
        "crimson": "#ff3b5c",
        "crimson_hi": "#ff6b84",
        "ice": "#38bdf8",
        "ice_hi": "#7dd3fc",
        "emerald": "#10b981",
        "amber": "#f59e0b",
        "violet": "#a78bfa",
        "bar_track": "#151d2b",
        "tag_bg": "#101623",
        "tag_stroke": "#222e42",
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
        "bg_mid": "#f9fbfe",
        "bg_bot": "#f2f5fa",
        "panel_top": "#ffffff",
        "panel_bot": "#f7f9fc",
        "header_bg": "#f3f6fb",
        "console_bg": "#f6f8fb",
        "surface": "#edf2f7",
        "border": "#d5dde9",
        "border_hi": "#b8c4d6",
        "bracket": "#64748b",
        "divider": "#e2e8f0",
        "ink": "#0b1220",
        "ink_soft": "#334155",
        "ink_sub": "#475569",
        "ink_muted": "#64748b",
        "ink_faint": "#94a3b8",
        "crimson": "#dc2626",
        "crimson_hi": "#ef4444",
        "ice": "#0284c7",
        "ice_hi": "#0ea5e9",
        "emerald": "#059669",
        "amber": "#d97706",
        "violet": "#6d28d9",
        "bar_track": "#e2e8f0",
        "tag_bg": "#f1f5f9",
        "tag_stroke": "#ced8e6",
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


def hex_rgba(hex_str: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def lerp_rgb(c1: tuple[int, int, int], c2: tuple[int, int, int], u: float) -> tuple[int, int, int]:
    u = max(0.0, min(1.0, u))
    return (
        int(c1[0] + (c2[0] - c1[0]) * u),
        int(c1[1] + (c2[1] - c1[1]) * u),
        int(c1[2] + (c2[2] - c1[2]) * u),
    )


def load_font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONTS_DIR / filename
    if path.is_file():
        return ImageFont.truetype(str(path), size)
    # Fallback to system fonts if bundled fonts are missing
    for candidate in (
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def format_ict(iso_ts: str | None) -> str:
    if not iso_ts:
        return "LIVE ICT"
    dt = datetime.datetime.fromisoformat(iso_ts.replace("Z", "+00:00")).astimezone(ICT_TZ)
    return dt.strftime("%d %b %H:%M ICT")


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
            "User-Agent": "k4z3x0r-realtime-cinema",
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

    # Latest active non-profile repository (excludes self profile repo to prevent refresh loops)
    latest_repo_node = None
    for r in repos_nodes:
        if r["name"].lower() != OWNER.lower():
            latest_repo_node = r
            break
    if latest_repo_node is None and repos_nodes:
        latest_repo_node = repos_nodes[0]

    latest_repo_name = latest_repo_node["name"] if latest_repo_node else "kazexor-patches"
    latest_target = (
        (latest_repo_node.get("defaultBranchRef") or {}).get("target") or {}
        if latest_repo_node
        else {}
    )
    latest_sha = str(latest_target.get("abbreviatedOid") or "HEAD")
    latest_push_iso = str(
        latest_target.get("committedDate")
        or (latest_repo_node.get("pushedAt") if latest_repo_node else "")
        or ""
    )
    latest_push_ict = format_ict(latest_push_iso)
    latest_rel_tag = (
        (latest_repo_node.get("latestRelease") or {}).get("tagName") or ""
        if latest_repo_node
        else ""
    )

    # Language bytes across public owned repos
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
        {"name": name, "bytes": sz, "pct": round((sz / top_total) * 100.0, 1)}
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

    # Per-repo telemetry map for deterministic real-time state hashing
    repo_summary = {}
    for spec in ARSENAL_REPOS:
        rn = spec["repo"]
        info = repo_map.get(rn, {})
        repo_summary[rn] = {
            "stars": int(info.get("stargazerCount", 0)),
            "forks": int(info.get("forkCount", 0)),
            "release": (info.get("latestRelease") or {}).get("tagName") or "",
            "sha": ((info.get("defaultBranchRef") or {}).get("target") or {}).get("abbreviatedOid") or "",
        }

    fingerprint_obj = {
        "total_contributions": int(cal["totalContributions"]),
        "total_commits": int(cc["totalCommitContributions"]),
        "total_prs": int(cc["totalPullRequestContributions"]),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": followers,
        "active_days": active_days,
        "best_streak": best_streak,
        "latest_repo": latest_repo_name,
        "latest_sha": latest_sha,
        "latest_push_iso": latest_push_iso,
        "latest_rel_tag": latest_rel_tag,
        "repos": repo_summary,
        "languages": [(lg["name"], lg["pct"]) for lg in languages],
    }
    state_hash = hashlib.sha256(
        json.dumps(fingerprint_obj, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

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
        "latest_repo": latest_repo_name,
        "latest_sha": latest_sha,
        "latest_push_ict": latest_push_ict,
        "latest_rel_tag": latest_rel_tag,
        "repo_map": repo_map,
        "repo_summary": repo_summary,
        "languages": languages,
        "fingerprint_obj": fingerprint_obj,
        "state_hash": state_hash,
    }


# ══════════════════════════════════════════════════════════════════════════════
# 3D ICOSAHEDRON MATH & REAL-TIME CINEMATIC GIF RENDERING ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def build_icosahedron() -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]], list[tuple[int, int]]]:
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw_verts = [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
    ]
    verts = []
    for x, y, z in raw_verts:
        ln = math.sqrt(x * x + y * y + z * z)
        verts.append((x / ln, y / ln, z / ln))

    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]
    edge_set: set[tuple[int, int]] = set()
    for a, b, c in faces:
        for u, v in ((a, b), (b, c), (c, a)):
            edge_set.add((min(u, v), max(u, v)))
    return verts, faces, sorted(edge_set)


ICO_VERTS, ICO_FACES, ICO_EDGES = build_icosahedron()


def rot_3d(x: float, y: float, z: float, ax: float, ay: float, az: float) -> tuple[float, float, float]:
    # Rotate around Y
    cy, sy = math.cos(ay), math.sin(ay)
    x1 = x * cy + z * sy
    z1 = -x * sy + z * cy
    y1 = y
    # Rotate around X
    cx, sx = math.cos(ax), math.sin(ax)
    y2 = y1 * cx - z1 * sx
    z2 = y1 * sx + z1 * cx
    x2 = x1
    # Rotate around Z
    cz, sz = math.cos(az), math.sin(az)
    x3 = x2 * cz - y2 * sz
    y3 = x2 * sz + y2 * cz
    return (x3, y3, z2)


def draw_rounded_rect_aa(
    draw: ImageDraw.ImageDraw,
    box: tuple[float, float, float, float],
    radius: float,
    fill: tuple[int, int, int, int] | None = None,
    outline: tuple[int, int, int, int] | None = None,
    width: int = 1,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def build_shared_palette(frames_rgb: list[Image.Image], max_colors: int = 256) -> Image.Image:
    """Create a flicker-free global adaptive palette sampled across representative keyframes."""
    n = len(frames_rgb)
    sample_indices = sorted({0, n // 4, n // 2, (3 * n) // 4})
    w, h = frames_rgb[0].size
    strip = Image.new("RGB", (w, h * len(sample_indices)))
    for i, idx in enumerate(sample_indices):
        strip.paste(frames_rgb[idx], (0, i * h))
    return strip.quantize(colors=max_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)


def save_optimized_gif(frames_rgb: list[Image.Image], out_path: Path, duration_ms: int, colors: int = 256) -> int:
    palette_img = build_shared_palette(frames_rgb, max_colors=colors)
    quantized = [
        f.quantize(palette=palette_img, dither=Image.Dither.NONE)
        for f in frames_rgb
    ]
    quantized[0].save(
        out_path,
        save_all=True,
        append_images=quantized[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=2,
    )
    return out_path.stat().st_size


def render_cinema_gif(theme_name: str, m: dict[str, Any], out_path: Path) -> int:
    """Render a 48-frame 20 FPS true-3D Cinematic Infosec Hero GIF (2x supersampled)."""
    t = THEMES[theme_name]
    is_dark = t["is_dark"]

    W, H = 920, 412
    S = 2  # 2x supersampling for razor-sharp typography & anti-aliased 3D geometry
    SW, SH = W * S, H * S
    N_FRAMES = 48  # 2.4s seamless loop @ 20 FPS

    # Load 2x scaled designer fonts (full Vietnamese coverage)
    f_display = load_font("BeVietnamPro-Bold.ttf", 35 * S)
    f_role = load_font("BeVietnamPro-Medium.ttf", 14 * S)
    f_sans_sb = load_font("BeVietnamPro-Bold.ttf", 11 * S)
    f_sans_sm = load_font("BeVietnamPro-Medium.ttf", 10 * S)
    f_mono_b = load_font("JetBrainsMono-Bold.ttf", 11 * S)
    f_mono_md = load_font("JetBrainsMono-Bold.ttf", 12 * S)
    f_mono_stat = load_font("JetBrainsMono-Bold.ttf", 17 * S)
    f_mono_sm = load_font("JetBrainsMono-Bold.ttf", 9 * S)
    f_mono_xs = load_font("JetBrainsMono-Regular.ttf", 9 * S)
    f_mono_hex = load_font("JetBrainsMono-Regular.ttf", 8 * S)

    # Pre-render static anodized backdrop at 2x resolution
    base = Image.new("RGBA", (SW, SH), hex_rgba(t["bg_mid"], 255))
    bd = ImageDraw.Draw(base, "RGBA")

    # Smooth vertical matte carbon / archival paper gradient
    c_top = hex_rgba(t["bg_top"])[:3]
    c_bot = hex_rgba(t["bg_bot"])[:3]
    for y in range(0, SH, 2):
        col = lerp_rgb(c_top, c_bot, y / SH)
        bd.line([(0, y), (SW, y)], fill=(*col, 255), width=2)

    # Subtle radial volumetric spotlight behind 3D Aegis core
    spot = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spot, "RGBA")
    cx, cy = 724.0 * S, 220.0 * S
    cr_col = hex_rgba(t["crimson"])[:3]
    ic_col = hex_rgba(t["ice"])[:3]
    em_col = hex_rgba(t["emerald"])[:3]
    am_col = hex_rgba(t["amber"])[:3]
    sd.ellipse(
        (cx - 210 * S, cy - 170 * S, cx + 210 * S, cy + 170 * S),
        fill=(*cr_col, 32 if is_dark else 16),
    )
    sd.ellipse(
        (cx - 120 * S, cy - 110 * S, cx + 190 * S, cy + 150 * S),
        fill=(*ic_col, 20 if is_dark else 12),
    )
    spot = spot.filter(ImageFilter.GaussianBlur(radius=48 * S))
    base = Image.alpha_composite(base, spot)
    bd = ImageDraw.Draw(base, "RGBA")

    # Precision blueprint grid faded around right scope
    grid_layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid_layer, "RGBA")
    grid_c = hex_rgba(t["border"], 54 if is_dark else 65)
    step = 24 * S
    for gx in range(470 * S, SW, step):
        gd.line([(gx, 42 * S), (gx, SH - 12 * S)], fill=grid_c, width=1)
    for gy in range(42 * S, SH, step):
        gd.line([(470 * S, gy), (SW - 10 * S, gy)], fill=grid_c, width=1)
    base = Image.alpha_composite(base, grid_layer)
    bd = ImageDraw.Draw(base, "RGBA")

    # Top machined classification bar
    bd.rectangle((0, 0, SW, 40 * S), fill=hex_rgba(t["header_bg"], 242))
    bd.line([(0, 40 * S), (SW, 40 * S)], fill=hex_rgba(t["border"], 255), width=S)

    # Specular crimson-to-ice top edge rim
    for x in range(0, SW, 4):
        u = x / SW
        if u < 0.25:
            a = int((u / 0.25) * (215 if is_dark else 175))
            c = cr_col
        elif u < 0.65:
            mix = (u - 0.25) / 0.40
            c = lerp_rgb(cr_col, ic_col, mix)
            a = int((1.0 - mix * 0.45) * (215 if is_dark else 175))
        else:
            a = int(max(0.0, (1.0 - (u - 0.65) / 0.35)) * (120 if is_dark else 90))
            c = ic_col
        bd.line([(x, S), (x + 4, S)], fill=(*c, a), width=2 * S)

    # Header titles & crisp Ed25519 Verified pill (explicit opaque tint for zero alpha bleed)
    bd.text((38 * S, 13 * S), "INFOSEC // SECURITY RESEARCH", font=f_mono_b, fill=hex_rgba(t["ink"], 255))
    pill_fill = (12, 34, 29, 255) if is_dark else (232, 248, 242, 255)
    pill_stroke = (16, 185, 129, 130) if is_dark else (5, 150, 105, 115)
    draw_rounded_rect_aa(
        bd,
        (308 * S, 10 * S, 448 * S, 30 * S),
        radius=4 * S,
        fill=pill_fill,
        outline=pill_stroke,
        width=S,
    )
    bd.ellipse((318 * S, 17 * S, 324 * S, 23 * S), fill=(*em_col, 255))
    bd.text((330 * S, 14 * S), "ED25519 VERIFIED", font=f_mono_sm, fill=(*em_col, 255))

    right_hdr = f"@{m['login'].upper()} · {m['location'].upper()}"
    rh_w = bd.textlength(right_hdr, font=f_mono_sm)
    bd.text((SW - 24 * S - rh_w, 14 * S), right_hdr, font=f_mono_sm, fill=hex_rgba(t["ink_muted"], 255))

    # LEFT EDITORIAL CREDENTIAL
    bd.text((38 * S, 58 * S), m["name"], font=f_display, fill=hex_rgba(t["ink"], 255))
    bd.text(
        (38 * S, 106 * S),
        "Information Security · Reverse Engineering · Network Defense",
        font=f_role,
        fill=hex_rgba(t["crimson"], 255),
    )

    # Signature terminal prompt container
    draw_rounded_rect_aa(
        bd,
        (38 * S, 136 * S, 502 * S, 168 * S),
        radius=6 * S,
        fill=hex_rgba(t["console_bg"], 255),
        outline=hex_rgba(t["border"], 255),
        width=S,
    )
    bd.text((52 * S, 144 * S), "$", font=f_mono_md, fill=hex_rgba(t["crimson"], 255))
    bd.text((68 * S, 144 * S), m["bio"], font=f_mono_md, fill=hex_rgba(t["ink_soft"], 255))
    bio_end_x = 68 * S + bd.textlength(m["bio"], font=f_mono_md)
    uid_w = bd.textlength("UID:0xK4", font=f_mono_sm)
    bd.text((490 * S - uid_w, 146.5 * S), "UID:0xK4", font=f_mono_sm, fill=hex_rgba(t["ink_faint"], 255))

    # Core Security Disciplines (2x2 static plates)
    bd.text((38 * S, 182 * S), "CORE SECURITY DISCIPLINES", font=f_mono_sm, fill=hex_rgba(t["ink_muted"], 255))
    disciplines = [
        ("0x01", "Mobile Reverse Engineering", "Android DEX · Smali · ELF64", cr_col),
        ("0x02", "Network & DNS Defense", "iOS Proxy · MITM · Adblock", ic_col),
        ("0x03", "Web & Anti-Detection", "DOM Hardening · Anti-Adblock", am_col),
        ("0x04", "Supply-Chain Integrity", "SLSA · SHA-256 · SSH Ed25519", em_col),
    ]
    disc_boxes: list[tuple[float, float, float, float, tuple[int, int, int]]] = []
    for idx, (code, title, sub, acc) in enumerate(disciplines):
        col = idx % 2
        row = idx // 2
        dx0 = (38 + col * 236) * S
        dy0 = (200 + row * 48) * S
        dx1 = dx0 + 226 * S
        dy1 = dy0 + 40 * S
        disc_boxes.append((dx0, dy0, dx1, dy1, acc))
        draw_rounded_rect_aa(
            bd,
            (dx0, dy0, dx1, dy1),
            radius=6 * S,
            fill=hex_rgba(t["tag_bg"], 255),
            outline=hex_rgba(t["border"], 255),
            width=S,
        )
        bd.rounded_rectangle((dx0, dy0 + 6 * S, dx0 + 2.5 * S, dy1 - 6 * S), radius=S, fill=(*acc, 255))
        bd.text((dx0 + 11 * S, dy0 + 6 * S), title, font=f_sans_sb, fill=hex_rgba(t["ink"], 255))
        cw = bd.textlength(code, font=f_mono_sm)
        bd.text((dx1 - 10 * S - cw, dy0 + 7 * S), code, font=f_mono_sm, fill=(*acc, 255))
        bd.text((dx0 + 11 * S, dy0 + 22 * S), sub, font=f_mono_xs, fill=hex_rgba(t["ink_muted"], 255))

    # Divider + 5 Live Telemetry Readouts
    bd.line([(38 * S, 304 * S), (502 * S, 304 * S)], fill=hex_rgba(t["divider"], 255), width=S)
    stats = [
        (f"{m['total_contributions']:,}", "Ops / 365d", hex_rgba(t["crimson"], 255)),
        (f"{m['total_stars']:,}", "GitHub stars", hex_rgba(t["ink"], 255)),
        (f"{m['total_forks']:,}", "Forks", hex_rgba(t["ink"], 255)),
        (f"{m['followers']:,}", "Followers", hex_rgba(t["ink"], 255)),
        (f"{m['best_streak']}d", "Peak streak", hex_rgba(t["emerald"], 255)),
    ]
    for idx, (val, lbl, col) in enumerate(stats):
        sx = (38 + idx * 94) * S
        if idx > 0:
            bd.line([(sx - 12 * S, 314 * S), (sx - 12 * S, 348 * S)], fill=hex_rgba(t["divider"], 255), width=S)
        bd.text((sx, 313 * S), val, font=f_mono_stat, fill=col)
        bd.text((sx, 336 * S), lbl, font=f_sans_sm, fill=hex_rgba(t["ink_muted"], 255))

    # Bottom-left live oscilloscope & real-time push strip frame
    draw_rounded_rect_aa(
        bd,
        (38 * S, 362 * S, 502 * S, 394 * S),
        radius=6 * S,
        fill=hex_rgba(t["console_bg"], 255),
        outline=hex_rgba(t["border"], 255),
        width=S,
    )
    rel_suffix = f" · {m['latest_rel_tag']}" if m["latest_rel_tag"] else ""
    left_live = f"{m['latest_repo']}@{m['latest_sha']}{rel_suffix}"
    if len(left_live) > 34:
        left_live = f"{m['latest_repo']}@{m['latest_sha']}"
    bd.text((158 * S, 372 * S), left_live, font=f_mono_sm, fill=hex_rgba(t["ink_soft"], 255))
    ts_w = bd.textlength(m["latest_push_ict"], font=f_mono_sm)
    bd.text((490 * S - ts_w, 372 * S), m["latest_push_ict"], font=f_mono_sm, fill=hex_rgba(t["ink_muted"], 255))

    # RIGHT SCOPE STATIC BEZEL RINGS & 72 TICKS
    r_outer = 128 * S
    bd.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), outline=hex_rgba(t["border_hi"], 220), width=S)
    bd.ellipse((cx - 96 * S, cy - 96 * S, cx + 96 * S, cy + 96 * S), outline=hex_rgba(t["border"], 190), width=S)
    bd.line([(cx - 146 * S, cy), (cx + 146 * S, cy)], fill=hex_rgba(t["border_hi"], 100), width=S)
    bd.line([(cx, cy - 142 * S), (cx, cy + 142 * S)], fill=hex_rgba(t["border_hi"], 100), width=S)

    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        is_major = deg % 90 == 0
        is_mid = deg % 30 == 0
        r_in = (116 if is_major else (120 if is_mid else 123)) * S
        r_out = 128 * S
        x1, y1 = cx + r_in * math.cos(rad), cy + r_in * math.sin(rad)
        x2, y2 = cx + r_out * math.cos(rad), cy + r_out * math.sin(rad)
        col = (*cr_col, 230) if is_major else hex_rgba(t["ink_muted"], 140 if is_mid else 75)
        bd.line([(x1, y1), (x2, y2)], fill=col, width=(2 * S if is_major else S))

    # Machined Corner Registration L-Brackets (framing body below header bar)
    br_c = hex_rgba(t["bracket"], 135)
    pad, arm, ty0 = 10 * S, 10 * S, 50 * S
    bd.line([(pad, ty0 + arm), (pad, ty0), (pad + arm, ty0)], fill=br_c, width=S)
    bd.line([(SW - pad - arm, ty0), (SW - pad, ty0), (SW - pad, ty0 + arm)], fill=br_c, width=S)
    bd.line([(pad, SH - pad - arm), (pad, SH - pad), (pad + arm, SH - pad)], fill=br_c, width=S)
    bd.line([(SW - pad - arm, SH - pad), (SW - pad, SH - pad), (SW - pad, SH - pad - arm)], fill=br_c, width=S)

    # Outer precision border (composited last onto each frame after clipping)
    mask_round = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(mask_round).rounded_rectangle((0, 0, SW - 1, SH - 1), radius=10 * S, fill=255)

    # Precompute scrolling authentic binary hex lines (ELF, DEX, TLS, APK, x86-64 prologue)
    hex_lines = [
        "0x0000  7F 45 4C 46 02 01 01 00  00 00 00 00 00 00 00 00",
        "0x0010  64 65 78 0A 30 33 39 00  A4 8F 1C 9E 4B 30 78 52",
        "0x0020  16 03 03 00 F8 01 00 00  F4 03 03 4B 34 5A 33 58",
        "0x0030  50 4B 03 04 14 00 08 08  08 00 92 4E C1 58 E2 19",
        "0x0040  48 89 E5 48 83 EC 20 65  48 8B 04 25 28 00 00 00",
        "0x0050  8D 3D 14 00 00 00 E8 C3  FF FF FF 31 C0 C9 C3 90",
        "0x0060  0F 05 48 89 C7 B8 3C 00  00 00 0F 05 CC 90 90 90",
        "0x0070  CA FE BA BE 00 00 00 3D  00 1F 0A 00 04 00 11 08",
    ]

    # 4 Radar Target Blips (angle_deg, radius_px, accent_rgb)
    blips = [
        (38.0, 82.0 * S, cr_col),
        (132.0, 90.0 * S, ic_col),
        (225.0, 78.0 * S, em_col),
        (312.0, 88.0 * S, am_col),
    ]

    # 4 Cardinal Domain Badges (label, box_cx, box_cy, bw, angle_deg, accent_rgb)
    cardinals = [
        ("ELF · DEX", cx, cy - 146 * S, 70 * S, 270.0, cr_col),
        ("DNS · TLS", cx + 144 * S, cy, 66 * S, 0.0, ic_col),
        ("SLSA · SHA", cx, cy + 146 * S, 78 * S, 90.0, em_col),
        ("EVASION", cx - 140 * S, cy, 60 * S, 180.0, am_col),
    ]

    # 20 Orbital 3D Packet Particles on 2 tilted rings
    orbit_particles = []
    for k in range(20):
        ring = k % 2
        phase0 = (k / 20.0) * 2.0 * math.pi
        tilt = 0.56 if ring == 0 else -0.62
        rad = (86.0 if ring == 0 else 102.0) * S
        col = cr_col if ring == 0 else ic_col
        orbit_particles.append((phase0, tilt, rad, col))

    # Render all 48 seamless frames!
    frames_rgb: list[Image.Image] = []
    bg_canvas_rgb = hex_rgba("#0d1117" if is_dark else "#ffffff")[:3]
    hex_pitch = 42 * S

    for fi in range(N_FRAMES):
        u = fi / N_FRAMES  # 0.0 .. <1.0 seamless periodic phase
        theta = u * 2.0 * math.pi

        frame = base.copy()
        ov = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        glow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov, "RGBA")
        gl = ImageDraw.Draw(glow, "RGBA")

        # 1. Live pulsing status dot in top-left header
        pulse = 0.5 + 0.5 * math.sin(theta * 2.0)
        p_alpha = int(125 + 130 * pulse)
        gl.ellipse((16 * S, 12 * S, 32 * S, 28 * S), fill=(*cr_col, int(90 + 110 * pulse)))
        od.ellipse((20 * S, 16 * S, 28 * S, 24 * S), fill=(*cr_col, p_alpha))

        # 2. Blinking cursor in `$ how is the system used?`
        cur_on = math.sin(theta * 2.0) >= -0.15
        if cur_on:
            od.rectangle(
                (bio_end_x + 6 * S, 145 * S, bio_end_x + 13 * S, 159 * S),
                fill=(*cr_col, 240),
            )

        # 3. Sequential luminous discipline scan highlight (glides smoothly 0x01..0x04)
        active_disc = int(u * 4.0) % 4
        dx0, dy0, dx1, dy1, d_acc = disc_boxes[active_disc]
        local_u = (u * 4.0) % 1.0
        d_alpha = int(math.sin(local_u * math.pi) * (160 if is_dark else 130))
        if d_alpha > 12:
            draw_rounded_rect_aa(
                od,
                (dx0, dy0, dx1, dy1),
                radius=6 * S,
                outline=(*d_acc, d_alpha),
                width=int(1.5 * S),
            )

        # 4. Live Scrolling Binary Hex Stream behind Right Scope
        scroll_y = u * hex_pitch * 2.0  # scrolls exactly 2 rows -> seamless!
        hex_c = hex_rgba(t["ink_faint"])[:3]
        for idx in range(-2, len(hex_lines) + 2):
            line_txt = hex_lines[idx % len(hex_lines)]
            hy = 62 * S + idx * hex_pitch - scroll_y
            if 48 * S < hy < SH - 18 * S:
                dist_norm = abs(hy - cy) / (175 * S)
                ha = int(max(0.0, (1.0 - dist_norm * 0.78)) * (68 if is_dark else 58))
                if ha > 8:
                    od.text((532 * S, hy), line_txt, font=f_mono_hex, fill=(*hex_c, ha))

        # 5. Live 360-degree Crimson Radar Sweep Sector (smooth multi-slice cone)
        sweep_deg = (u * 360.0 - 90.0) % 360.0
        n_slices = 14
        cone_deg = 52.0
        r_sw = 116 * S
        for sl in range(n_slices):
            frac = sl / n_slices  # 0 = leading edge, 1 = trailing edge
            a0 = sweep_deg - frac * cone_deg
            a1 = sweep_deg - (frac + 1.0 / n_slices) * cone_deg
            sl_alpha = int(((1.0 - frac) ** 1.8) * (78 if is_dark else 46))
            if sl_alpha > 2:
                od.pieslice(
                    (cx - r_sw, cy - r_sw, cx + r_sw, cy + r_sw),
                    start=a1,
                    end=a0,
                    fill=(*cr_col, sl_alpha),
                )
        # Razor-sharp leading laser sweep ray
        lead_rad = math.radians(sweep_deg)
        lx2, ly2 = cx + r_sw * math.cos(lead_rad), cy + r_sw * math.sin(lead_rad)
        gl.line([(cx, cy), (lx2, ly2)], fill=(*cr_col, 175 if is_dark else 110), width=4 * S)
        od.line([(cx, cy), (lx2, ly2)], fill=(*cr_col, 240 if is_dark else 210), width=int(1.6 * S))

        # 6. Counter-Rotating Segmented Cipher Arcs
        rot_ccw = (-u * 360.0) % 360.0
        for start_a, span_a in ((0, 42), (76, 26), (140, 58), (235, 34), (305, 32)):
            od.arc(
                (cx - 108 * S, cy - 108 * S, cx + 108 * S, cy + 108 * S),
                start=rot_ccw + start_a,
                end=rot_ccw + start_a + span_a,
                fill=(*ic_col, 140 if is_dark else 120),
                width=int(1.4 * S),
            )
        for start_a, span_a in ((20, 36), (128, 48), (242, 42)):
            od.arc(
                (cx - 84 * S, cy - 84 * S, cx + 84 * S, cy + 84 * S),
                start=-rot_ccw * 0.5 + start_a,
                end=-rot_ccw * 0.5 + start_a + span_a,
                fill=(*cr_col, 150 if is_dark else 115),
                width=int(1.2 * S),
            )

        # 7. Target Blip Pings (flash bright when radar sweep passes!)
        for b_deg, b_rad, b_col in blips:
            ang_diff = (sweep_deg - b_deg) % 360.0
            bx = cx + b_rad * math.cos(math.radians(b_deg))
            by = cy + b_rad * math.sin(math.radians(b_deg))
            decay = max(0.0, 1.0 - ang_diff / 115.0) ** 2.1
            base_r = 2.6 * S
            if decay > 0.05:
                ring_r = (3.5 + (1.0 - decay) * 14.0) * S
                od.ellipse(
                    (bx - ring_r, by - ring_r, bx + ring_r, by + ring_r),
                    outline=(*b_col, int(decay * 210)),
                    width=S,
                )
                gl.ellipse(
                    (bx - 7 * S, by - 7 * S, bx + 7 * S, by + 7 * S),
                    fill=(*b_col, int(decay * 200)),
                )
            dot_a = int(75 + 180 * decay)
            od.ellipse((bx - base_r, by - base_r, bx + base_r, by + base_r), fill=(*b_col, dot_a))

        # 8. 3D Orbital Packet Particles (back hemisphere first, front after crystal)
        back_pts = []
        front_pts = []
        for phase0, tilt, rad, pcol in orbit_particles:
            ang = phase0 + theta
            ox = rad * math.cos(ang)
            oz = rad * math.sin(ang)
            oy = oz * math.sin(tilt)
            oz_t = oz * math.cos(tilt)
            scale = 340.0 * S / (340.0 * S - oz_t)
            px_2d = cx + ox * scale
            py_2d = cy + oy * scale
            item = (oz_t, px_2d, py_2d, scale, pcol)
            if oz_t < 0:
                back_pts.append(item)
            else:
                front_pts.append(item)

        for _, px_2d, py_2d, sc, pcol in back_pts:
            pr = max(1.2 * S, 1.8 * S * sc)
            od.ellipse((px_2d - pr, py_2d - pr, px_2d + pr, py_2d + pr), fill=(*pcol, 85))

        # 9. TRUE 3D ROTATING CRYPTOGRAPHIC ICOSAHEDRON AEGIS CORE
        ico_scale = 54.0 * S
        ax = 0.42 + 0.22 * math.sin(theta)
        ay = theta  # exact 2pi revolution over 48 frames -> seamless!
        az = 0.16 * math.cos(theta)
        fov = 290.0 * S

        rot_vs = [rot_3d(vx, vy, vz, ax, ay, az) for vx, vy, vz in ICO_VERTS]
        proj_vs = []
        for vx, vy, vz in rot_vs:
            z_cam = vz * ico_scale
            persp = fov / (fov - z_cam)
            proj_vs.append((cx + vx * ico_scale * persp, cy + vy * ico_scale * persp, vz))

        # Depth-sort crystal faces back-to-front
        face_list = []
        light_dir = (-0.42, -0.58, 0.70)
        for i0, i1, i2 in ICO_FACES:
            v0, v1, v2 = rot_vs[i0], rot_vs[i1], rot_vs[i2]
            avg_z = (v0[2] + v1[2] + v2[2]) / 3.0
            # Face normal
            e1 = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
            e2 = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])
            nx = e1[1] * e2[2] - e1[2] * e2[1]
            ny = e1[2] * e2[0] - e1[0] * e2[2]
            nz = e1[0] * e2[1] - e1[1] * e2[0]
            nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nx, ny, nz = nx / nlen, ny / nlen, nz / nlen
            ndotl = max(0.0, nx * light_dir[0] + ny * light_dir[1] + nz * light_dir[2])
            face_list.append((avg_z, i0, i1, i2, nz, ndotl))

        face_list.sort(key=lambda item: item[0])

        # Draw translucent 3D faceted crystal faces
        for avg_z, i0, i1, i2, nz, ndotl in face_list:
            if nz < -0.05:
                continue  # back-face cull solid fill, keep wireframe visible!
            p0 = proj_vs[i0][:2]
            p1 = proj_vs[i1][:2]
            p2 = proj_vs[i2][:2]
            if is_dark:
                base_fc = lerp_rgb((15, 22, 36), cr_col, 0.18 + 0.44 * ndotl)
                base_fc = lerp_rgb(base_fc, ic_col, 0.20 * max(0.0, -avg_z + 0.5))
                fa = int(68 + 82 * ndotl)
            else:
                base_fc = lerp_rgb((238, 243, 250), cr_col, 0.10 + 0.25 * ndotl)
                base_fc = lerp_rgb(base_fc, ic_col, 0.16 * max(0.0, 0.6 - ndotl))
                fa = int(95 + 65 * ndotl)
            od.polygon([p0, p1, p2], fill=(*base_fc, fa))

        # Draw crisp depth-cued 3D wireframe edges + volumetric glow
        for e0, e1 in ICO_EDGES:
            p0 = proj_vs[e0]
            p1 = proj_vs[e1]
            ez = (p0[2] + p1[2]) * 0.5  # -1..+1
            front_u = max(0.0, min(1.0, (ez + 1.0) * 0.5))
            ec = lerp_rgb(ic_col, cr_col, front_u)
            ea = int(42 + 205 * (front_u ** 1.3))
            ew = int((1.0 + 0.9 * front_u) * S)
            od.line([(p0[0], p0[1]), (p1[0], p1[1])], fill=(*ec, ea), width=ew)
            if front_u > 0.62:
                gl.line([(p0[0], p0[1]), (p1[0], p1[1])], fill=(*ec, int(front_u * (135 if is_dark else 85))), width=int(3.2 * S))

        # Luminous vertex nodes on front hemisphere
        for px_v, py_v, vz in proj_vs:
            if vz > 0.22:
                vr = (1.6 + vz * 1.3) * S
                od.ellipse((px_v - vr, py_v - vr, px_v + vr, py_v + vr), fill=(255, 255, 255, int(180 + 75 * vz)))

        # Front orbital particles
        for _, px_2d, py_2d, sc, pcol in front_pts:
            pr = max(1.6 * S, 2.5 * S * sc)
            gl.ellipse((px_2d - pr * 2.2, py_2d - pr * 2.2, px_2d + pr * 2.2, py_2d + pr * 2.2), fill=(*pcol, 125))
            od.ellipse((px_2d - pr, py_2d - pr, px_2d + pr, py_2d + pr), fill=(*pcol, 235))

        # Centered Armored K4 Optical Sigil hovering inside the 3D crystal
        sig_bg = (8, 11, 18, 195) if is_dark else (255, 255, 255, 220)
        hex_r = 25 * S
        h_pts = [
            (cx + hex_r * math.cos(math.radians(60 * k - 90)), cy + hex_r * math.sin(math.radians(60 * k - 90)))
            for k in range(6)
        ]
        od.polygon(h_pts, fill=sig_bg, outline=(*cr_col, 220), width=int(1.4 * S))
        # Crisp geometric K4
        k4_c = hex_rgba(t["ink"], 250)
        kx0, ky0 = cx - 10.5 * S, cy - 8.5 * S
        kw = int(2.2 * S)
        od.line([(kx0, ky0), (kx0, ky0 + 16 * S)], fill=k4_c, width=kw)
        od.line([(kx0 + 8.5 * S, ky0), (kx0 + 1 * S, ky0 + 8 * S), (kx0 + 9.2 * S, ky0 + 16 * S)], fill=k4_c, width=kw)
        od.line([(kx0 + 20 * S, ky0 + 16 * S), (kx0 + 20 * S, ky0), (kx0 + 12.5 * S, ky0 + 10.5 * S), (kx0 + 23.2 * S, ky0 + 10.5 * S)], fill=k4_c, width=kw)

        # 10. 4 Cardinal Badges (glow when sweep passes!)
        for label, bcx, bcy, bw, c_deg, c_acc in cardinals:
            diff = (sweep_deg - c_deg) % 360.0
            lit = max(0.0, 1.0 - diff / 75.0) ** 2.0
            bh = 18 * S
            bx0, by0 = bcx - bw / 2.0, bcy - bh / 2.0
            stroke_a = int(120 + 135 * lit)
            fill_c = hex_rgba(t["panel_top"], 245)
            draw_rounded_rect_aa(
                od,
                (bx0, by0, bx0 + bw, by0 + bh),
                radius=3.5 * S,
                fill=fill_c,
                outline=(*c_acc, stroke_a),
                width=int((1.0 + 0.6 * lit) * S),
            )
            if lit > 0.15:
                gl.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=3.5 * S, outline=(*c_acc, int(lit * 165)), width=2 * S)
            tw = od.textlength(label, font=f_mono_sm)
            od.text((bcx - tw / 2.0, bcy - 5.5 * S), label, font=f_mono_sm, fill=hex_rgba(t["ink"], 255))

        # 11. Live Animated Dual-Harmonic Oscilloscope (Bottom-Left Live Feed Strip)
        osc_x0, osc_x1 = 50 * S, 134 * S
        osc_mid = 378 * S
        osc_amp = 8.5 * S
        pts_a = []
        pts_b = []
        for ox in range(int(osc_x0), int(osc_x1) + 1, 2 * S):
            p = (ox - osc_x0) / (osc_x1 - osc_x0)
            env = math.sin(p * math.pi)
            ya = osc_mid + math.sin(p * 4.0 * math.pi - theta * 2.0) * osc_amp * env
            yb = osc_mid + math.cos(p * 6.0 * math.pi + theta * 2.0) * (osc_amp * 0.62) * env
            pts_a.append((ox, ya))
            pts_b.append((ox, yb))
        od.line(pts_b, fill=(*ic_col, 165), width=int(1.2 * S))
        od.line(pts_a, fill=(*cr_col, 235), width=int(1.6 * S))
        gl.line(pts_a, fill=(*cr_col, 120), width=int(3.0 * S))
        # Live green heartbeat dot beside latest commit string
        em_pulse = int(140 + 115 * (0.5 + 0.5 * math.cos(theta * 2.0)))
        od.ellipse((145 * S, 375 * S, 151 * S, 381 * S), fill=(*em_col, em_pulse))

        # Composite bloom + sharp overlay onto frame
        glow_blur = glow.filter(ImageFilter.GaussianBlur(radius=6.5 * S))
        frame = Image.alpha_composite(frame, glow_blur)
        frame = Image.alpha_composite(frame, ov)

        # Clip cleanly to rounded 10px card border over GitHub canvas bg
        out_rgba = Image.new("RGBA", (SW, SH), (*bg_canvas_rgb, 255))
        out_rgba.paste(frame, (0, 0), mask_round)
        ImageDraw.Draw(out_rgba).rounded_rectangle(
            (0, 0, SW - 1, SH - 1),
            radius=10 * S,
            outline=hex_rgba(t["border"], 255),
            width=S,
        )

        # Downsample 2x -> 1x crisp LANCZOS
        down = out_rgba.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        frames_rgb.append(down)

    return save_optimized_gif(frames_rgb, out_path, duration_ms=50, colors=256)


def render_console_gif(theme_name: str, m: dict[str, Any], out_path: Path) -> int:
    """Render a 48-frame 16 FPS Animated Security Attestation Console & Live LED Analyzer GIF."""
    t = THEMES[theme_name]
    is_dark = t["is_dark"]

    W, H = 920, 256
    S = 2
    SW, SH = W * S, H * S
    N_FRAMES = 48  # 3.0s seamless loop @ 16 FPS

    f_title = load_font("BeVietnamPro-Bold.ttf", 14 * S)
    f_sans_sb = load_font("BeVietnamPro-Bold.ttf", 11 * S)
    f_mono_b = load_font("JetBrainsMono-Bold.ttf", 11 * S)
    f_mono_r = load_font("JetBrainsMono-Regular.ttf", 10 * S)
    f_mono_sm = load_font("JetBrainsMono-Bold.ttf", 9 * S)

    cr_col = hex_rgba(t["crimson"])[:3]
    ic_col = hex_rgba(t["ice"])[:3]
    em_col = hex_rgba(t["emerald"])[:3]
    am_col = hex_rgba(t["amber"])[:3]

    # Static Console + Right Capability Frame
    base = Image.new("RGBA", (SW, SH), hex_rgba(t["panel_bot"], 255))
    bd = ImageDraw.Draw(base, "RGBA")

    # Vertical gradient on right panel
    pt = hex_rgba(t["panel_top"])[:3]
    pb = hex_rgba(t["panel_bot"])[:3]
    for y in range(0, SH, 2):
        col = lerp_rgb(pt, pb, y / SH)
        bd.line([(562 * S, y), (SW, y)], fill=(*col, 255), width=2)

    # Left terminal pane background + titlebar
    bd.rectangle((0, 0, 562 * S, SH), fill=hex_rgba(t["console_bg"], 255))
    bd.rectangle((0, 0, 562 * S, 35 * S), fill=hex_rgba(t["header_bg"], 255))
    bd.line([(0, 35 * S), (562 * S, 35 * S)], fill=hex_rgba(t["border"], 255), width=S)
    bd.line([(562 * S, 0), (562 * S, SH)], fill=hex_rgba(t["border"], 255), width=S)

    # Specular top rim
    for x in range(0, SW, 4):
        u = x / SW
        c = lerp_rgb(ic_col, em_col, u)
        a = int(math.sin(u * math.pi) * (155 if is_dark else 120))
        bd.line([(x, S), (x + 4, S)], fill=(*c, a), width=2 * S)

    # Minimal hardware dots & terminal title
    bd.ellipse((17 * S, 14 * S, 24 * S, 21 * S), fill=(*cr_col, 255))
    bd.ellipse((30 * S, 14 * S, 37 * S, 21 * S), fill=(*am_col, 255))
    bd.ellipse((43 * S, 14 * S, 50 * S, 21 * S), fill=(*em_col, 255))
    bd.text((64 * S, 11.5 * S), "k4z3x0r@sec-lab:~ — real-time attestation", font=f_mono_sm, fill=hex_rgba(t["ink_muted"], 255))

    # Static crisp terminal output lines (always readable from frame 0!)
    bd.text((20 * S, 48 * S), "$", font=f_mono_b, fill=(*cr_col, 255))
    bd.text((34 * S, 48 * S), "ssh-keygen -Y verify -n git k4z3x0r.sig", font=f_mono_b, fill=hex_rgba(t["ink"], 255))

    bd.text((20 * S, 68 * S), "[PASS]", font=f_mono_b, fill=(*em_col, 255))
    bd.text((70 * S, 68 * S), 'Good "git" signature · Ed25519 hardware-bound key', font=f_mono_r, fill=hex_rgba(t["ink_soft"], 255))

    rel_display = m["latest_rel_tag"] or "SLSA-v1"
    bd.text((20 * S, 86 * S), "[PASS]", font=f_mono_b, fill=(*em_col, 255))
    bd.text((70 * S, 86 * S), f"SLSA Build Provenance · latest release {rel_display}", font=f_mono_r, fill=hex_rgba(t["ink_soft"], 255))

    bd.text((20 * S, 113 * S), "$", font=f_mono_b, fill=(*cr_col, 255))
    bd.text((34 * S, 113 * S), "readelf -h --live /usr/bin/k4z3x0r", font=f_mono_b, fill=hex_rgba(t["ink"], 255))

    latest_str = f"{m['latest_repo']} @ {m['latest_sha']} · {m['latest_push_ict']}"
    rows = [
        ("LATEST", latest_str, hex_rgba(t["ink"], 255)),
        ("DOMAINS", "Android DEX/ELF64 · iOS DNS/Proxy · Anti-Adblock", hex_rgba(t["ink_soft"], 255)),
        ("ACTIVITY", f"{m['total_commits']:,} commits · {m['total_prs']:,} PRs · {m['active_days']}/365 days", hex_rgba(t["ink"], 255)),
        ("IMPACT", f"{m['total_stars']:,} stars · {m['total_forks']:,} forks · {m['followers']:,} followers · {m['best_streak']}d", hex_rgba(t["ink_soft"], 255)),
    ]
    for idx, (k, v, vcol) in enumerate(rows):
        ry = (134 + idx * 19) * S
        bd.text((28 * S, ry), k, font=f_mono_b, fill=(*ic_col, 255))
        bd.text((100 * S, ry), ":", font=f_mono_r, fill=hex_rgba(t["ink_muted"], 255))
        bd.text((112 * S, ry), v, font=f_mono_r, fill=vcol)

    # Right panel headers & labels
    rx0, rw = 588.0 * S, 296.0 * S
    bd.text((rx0, 16 * S), "Security capability matrix", font=f_title, fill=hex_rgba(t["ink"], 255))
    bd.line([(rx0, 42 * S), (rx0 + rw, 42 * S)], fill=hex_rgba(t["divider"], 255), width=S)

    posture_rows = [
        ("Binary & Bytecode RE", "ELF64 · DEX", 14, cr_col),
        ("Network & DNS Defense", "MITM · Proxy", 14, ic_col),
        ("Client & Web Evasion", "DOM · Streams", 13, am_col),
        ("Supply-Chain Security", "SLSA · Ed25519", 15, em_col),
    ]
    for idx, (label, spec_txt, _, _) in enumerate(posture_rows):
        py = (54 + idx * 33) * S
        bd.text((rx0, py), label, font=f_sans_sb, fill=hex_rgba(t["ink_soft"], 255))
        sw = bd.textlength(spec_txt, font=f_mono_sm)
        bd.text((rx0 + rw - sw, py + 1 * S), spec_txt, font=f_mono_sm, fill=hex_rgba(t["ink_muted"], 255))

    # Bottom right live language capsule + legend
    bd.line([(rx0, 192 * S), (rx0 + rw, 192 * S)], fill=hex_rgba(t["divider"], 255), width=S)
    langs = m["languages"]
    cur_x = rx0
    lg_gap = 3.0 * S
    usable_w = rw - lg_gap * max(0, len(langs) - 1)
    raw_ws = [max(12.0 * S, usable_w * (lg["pct"] / 100.0)) for lg in langs]
    scale_f = usable_w / max(1.0, sum(raw_ws))
    seg_ws = [sw * scale_f for sw in raw_ws]
    inline_xs = [588.0 * S, 661.0 * S, 748.0 * S, 813.0 * S]
    for idx, lg in enumerate(langs):
        lname = lg["name"]
        lpct = lg["pct"]
        sw = seg_ws[idx] if idx < len(langs) - 1 else max(6.0 * S, (rx0 + rw) - cur_x)
        lcol = hex_rgba(t["lang_palette"].get(lname, t["ink_muted"]), 255)
        bd.rounded_rectangle((cur_x, 204 * S, cur_x + sw, 210.5 * S), radius=3 * S, fill=lcol)
        cur_x += sw + lg_gap

        short_n = "JS" if lname == "JavaScript" else lname
        ix = inline_xs[idx] if idx < len(inline_xs) else rx0 + idx * 74 * S
        bd.ellipse((ix, 224 * S, ix + 6 * S, 230 * S), fill=lcol)
        bd.text((ix + 10 * S, 221.5 * S), f"{short_n} {lpct:.0f}%", font=f_mono_sm, fill=hex_rgba(t["ink_muted"], 255))

    mask_round = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(mask_round).rounded_rectangle((0, 0, SW - 1, SH - 1), radius=10 * S, fill=255)

    # Animated live command string typed cleanly across frames
    live_cmd = f"watch -n 900 ./kaze-audit --target {m['latest_repo']} --verify"
    spinner = ["|", "/", "-", "\\"]
    n_segs = 16
    seg_gap = 3.0 * S
    seg_w = (rw - seg_gap * (n_segs - 1)) / n_segs
    track_rgba = hex_rgba(t["bar_track"], 255)
    bg_canvas_rgb = hex_rgba("#0d1117" if is_dark else "#ffffff")[:3]

    frames_rgb: list[Image.Image] = []
    for fi in range(N_FRAMES):
        u = fi / N_FRAMES
        theta = u * 2.0 * math.pi
        frame = base.copy()
        od = ImageDraw.Draw(frame, "RGBA")

        # Animated top-right LIVE SYNC badge in terminal header
        spin_ch = spinner[(fi // 3) % len(spinner)]
        sync_lbl = f"[{spin_ch}] LIVE 15M"
        sl_w = od.textlength(sync_lbl, font=f_mono_sm)
        od.text((546 * S - sl_w, 12 * S), sync_lbl, font=f_mono_sm, fill=(*em_col, 255))

        # Animated top-right ACTIVE pulse on capability matrix
        act_a = int(155 + 100 * (0.5 + 0.5 * math.sin(theta * 2.0)))
        aw = od.textlength("LIVE TELEMETRY", font=f_mono_sm)
        od.text((rx0 + rw - aw, 20 * S), "LIVE TELEMETRY", font=f_mono_sm, fill=(*cr_col, act_a))

        # Animated live-typing command on bottom prompt (types fast, holds readable, loops smoothly)
        if fi < 28:
            n_chars = int(((fi + 1) / 28.0) * len(live_cmd))
        elif fi < 44:
            n_chars = len(live_cmd)
        else:
            # Smooth clear fade before loop restart
            n_chars = max(0, int(((48 - fi) / 4.0) * len(live_cmd)))
        typed = live_cmd[:n_chars]
        od.text((20 * S, 222 * S), "$", font=f_mono_b, fill=(*cr_col, 255))
        od.text((34 * S, 222 * S), typed, font=f_mono_r, fill=hex_rgba(t["ink_soft"], 255))
        cur_x_t = 34 * S + od.textlength(typed, font=f_mono_r) + 4 * S
        if math.sin(theta * 3.0) >= -0.2 or fi < 28:
            od.rectangle((cur_x_t, 223 * S, cur_x_t + 6.5 * S, 236 * S), fill=(*cr_col, 240))

        # Animated 16-segment Hardware LED Spectrum Bars (live subtle modulation on top segments)
        for idx, (_, _, base_filled, col) in enumerate(posture_rows):
            py = (54 + idx * 33) * S
            wave = math.sin(theta * 2.0 + idx * 1.45)
            mod = 1 if wave > 0.35 else (-1 if wave < -0.55 else 0)
            filled = max(11, min(n_segs, base_filled + mod))
            for s in range(n_segs):
                sx = rx0 + s * (seg_w + seg_gap)
                if s < filled:
                    alpha = 245 if s >= filled - 2 else 185
                    od.rounded_rectangle((sx, py + 17 * S, sx + seg_w, py + 23 * S), radius=1.5 * S, fill=(*col, alpha))
                else:
                    od.rounded_rectangle((sx, py + 17 * S, sx + seg_w, py + 23 * S), radius=1.5 * S, fill=track_rgba)

        out_rgba = Image.new("RGBA", (SW, SH), (*bg_canvas_rgb, 255))
        out_rgba.paste(frame, (0, 0), mask_round)
        ImageDraw.Draw(out_rgba).rounded_rectangle(
            (0, 0, SW - 1, SH - 1),
            radius=10 * S,
            outline=hex_rgba(t["border"], 255),
            width=S,
        )
        down = out_rgba.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        frames_rgb.append(down)

    return save_optimized_gif(frames_rgb, out_path, duration_ms=62, colors=128)


# ══════════════════════════════════════════════════════════════════════════════
# CLICKABLE DUAL-THEME SVG ARSENAL CASE-FILES & CONNECT DOCK
# ══════════════════════════════════════════════════════════════════════════════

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
    t = THEMES[theme_name]
    is_dark = t["is_dark"]
    accent = t[spec["accent_key"]]
    info = m["repo_summary"].get(spec["repo"], {})
    stars = int(info.get("stars", 0))
    forks = int(info.get("forks", 0))
    rel_tag = str(info.get("release") or "")

    is_large = spec["size"] == "large"
    w, h = (452, 162) if is_large else (298, 144)
    rx = 8
    slug = spec["slug"]
    pad = 20 if is_large else 16

    tags_svg: list[str] = []
    tx = float(pad)
    display_tags = list(spec["tags"])
    if rel_tag and is_large:
        display_tags = [rel_tag] + display_tags[:2]
    for i_t, tag in enumerate(display_tags):
        tw = max(32.0, len(tag) * 6.3 + 14.0)
        is_rel = (i_t == 0 and rel_tag and is_large)
        stroke_c = accent if is_rel else t["tag_stroke"]
        ink_c = accent if is_rel else t["ink_soft"]
        tags_svg.append(
            f'    <rect x="{tx:.1f}" y="{h - 36}" width="{tw:.1f}" height="20" rx="4" fill="{t["tag_bg"]}" stroke="{stroke_c}" stroke-opacity="{"0.60" if is_rel else "1"}" stroke-width="0.9"/>\n'
            f'    <text x="{tx + tw / 2.0:.1f}" y="{h - 22.8}" text-anchor="middle" fill="{ink_c}" font-family="{MONO_FONT_SVG}" font-size="9.2" font-weight="600">{esc(tag)}</text>'
        )
        tx += tw + 6.0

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
            f'    <text x="{w - 31}" y="{h - 21.5}" fill="{t["ink_sub"]}" font-family="{MONO_FONT_SVG}" font-size="10.8" font-weight="600">{forks}</text>'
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

  <style>
    .led-live {{ animation: ledPulse 3s ease-in-out infinite; }}
    @keyframes ledPulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ .led-live {{ animation: none; }} }}
  </style>

  <g clip-path="url(#aclip-{slug}-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#abg-{slug}-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#aglow-{slug}-{theme_name})"/>
    <rect x="0" y="0" width="3.2" height="{h}" fill="{accent}"/>
{blueprint_svg}

    <rect x="{pad}" y="{19 if is_large else 16}" width="34" height="34" rx="6" fill="{accent}" fill-opacity="{'0.11' if is_dark else '0.09'}" stroke="{accent}" stroke-opacity="0.34" stroke-width="1"/>
    <g transform="translate({pad + 5}, {24 if is_large else 21})">
      {arsenal_icon_svg(spec['icon'], accent)}
    </g>

    <text x="{text_x}" y="{title_y}" fill="{t['ink']}" font-family="{DISPLAY_FONT_SVG}" font-size="{title_fs}" font-weight="700" letter-spacing="-0.25">{esc(spec['display_name'])}</text>
    <circle cx="{text_x + 3}" cy="{domain_y - 3.2}" r="2.3" fill="{accent}" class="led-live"/>
    <text x="{text_x + 10}" y="{domain_y}" fill="{accent}" font-family="{MONO_FONT_SVG}" font-size="9.4" font-weight="700" letter-spacing="0.85">{esc(spec['code'])} // {esc(spec['domain'])}</text>

    <g transform="translate({w - 26}, {20 if is_large else 17})" fill="none" stroke="{t['ink_muted']}" stroke-width="1.4" stroke-linecap="square">
      <path d="M 2 9 L 9 2 M 3.5 2 L 9 2 L 9 7.5"/>
    </g>

    <text x="{pad}" y="{d1_y}" fill="{t['ink_sub']}" font-family="{SANS_FONT_SVG}" font-size="{desc_fs}">{esc(spec['line1'])}</text>
    <text x="{pad}" y="{d2_y}" fill="{t['ink_sub']}" font-family="{SANS_FONT_SVG}" font-size="{desc_fs}">{esc(spec['line2'])}</text>

    <line x1="{pad}" y1="{h - 44}" x2="{w - pad}" y2="{h - 44}" stroke="{t['divider']}" stroke-width="1"/>
{chr(10).join(tags_svg)}

    <g transform="translate({star_x - 15}, {h - 32.5})">
      <polygon points="6,0.8 7.6,4.2 11.4,4.7 8.6,7.3 9.3,11.0 6,9.2 2.7,11.0 3.4,7.3 0.6,4.7 4.4,4.2" fill="{t['amber']}"/>
    </g>
    <text x="{star_x}" y="{h - 21.5}" fill="{t['ink']}" font-family="{MONO_FONT_SVG}" font-size="10.8" font-weight="700">{stars}</text>
{fork_svg}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{t['border']}" stroke-width="1"/>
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

    <text x="54" y="24.5" fill="{t['ink']}" font-family="{DISPLAY_FONT_SVG}" font-size="12.6" font-weight="700">{esc(spec['label'])}</text>
    <text x="54" y="38.5" fill="{t['ink_muted']}" font-family="{MONO_FONT_SVG}" font-size="8.9" font-weight="500">{esc(spec['sub'])}</text>

    <g transform="translate({w - 21}, 21)" fill="none" stroke="{t['ink_muted']}" stroke-width="1.35" stroke-linecap="square">
      <path d="M 1.5 7.5 L 7.5 1.5 M 3.5 1.5 L 7.5 1.5 L 7.5 5.5"/>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{t['border']}" stroke-width="1"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Render K4Z3X0R real-time cinema GIFs & SVGs.")
    parser.add_argument("--force", action="store_true", help="Always rebuild even if telemetry hash is unchanged.")
    args = parser.parse_args()

    assets = REPO_ROOT / "assets"
    assets.mkdir(exist_ok=True)

    data = fetch_github_data()
    metrics = compute_metrics(data)

    # Smart zero-spam real-time diff check
    prev_hash = ""
    if STATE_FILE.is_file():
        try:
            prev_hash = json.loads(STATE_FILE.read_text(encoding="utf-8")).get("state_hash", "")
        except Exception:
            prev_hash = ""

    required_gifs = [
        assets / "cinema-dark.gif",
        assets / "cinema-light.gif",
        assets / "console-dark.gif",
        assets / "console-light.gif",
    ]
    all_exist = all(p.is_file() for p in required_gifs)

    if not args.force and prev_hash == metrics["state_hash"] and all_exist:
        print(f"UNCHANGED: Live telemetry hash {metrics['state_hash']} matches; skipping rebuild.")
        return

    sizes: dict[str, int] = {}
    svg_count = 0
    for theme_name in ("dark", "light"):
        c_path = assets / f"cinema-{theme_name}.gif"
        sizes[c_path.name] = render_cinema_gif(theme_name, metrics, c_path)

        t_path = assets / f"console-{theme_name}.gif"
        sizes[t_path.name] = render_console_gif(theme_name, metrics, t_path)

        for repo_spec in ARSENAL_REPOS:
            (assets / f"card-{repo_spec['slug']}-{theme_name}.svg").write_text(
                build_arsenal_card_svg(theme_name, repo_spec, metrics), encoding="utf-8"
            )
            svg_count += 1

        for link in LINKS:
            (assets / f"link-{link['slug']}-{theme_name}.svg").write_text(
                build_link_pill(theme_name, link), encoding="utf-8"
            )
            svg_count += 1

    STATE_FILE.write_text(
        json.dumps(
            {
                "state_hash": metrics["state_hash"],
                "metrics": metrics["fingerprint_obj"],
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    gif_report = ", ".join(f"{k}={v / 1024:.0f}KB" for k, v in sizes.items())
    print(
        f"OK: Generated 4 animated GIFs ({gif_report}) & {svg_count} SVGs for {OWNER} "
        f"[hash={metrics['state_hash']} · latest={metrics['latest_repo']}@{metrics['latest_sha']}]."
    )


if __name__ == "__main__":
    main()
