#!/usr/bin/env python3
"""Generate K4Z3X0R Real-Time 3D Threat Globe Cinema GIFs, Live SecOps GIFs & Animated Glass SVGs."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import html
import json
import os
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "k4z3x0r")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / ".github" / "scripts"
SCENES_DIR = SCRIPTS_DIR / "scenes"
CAPTURE_SCRIPT = SCRIPTS_DIR / "capture_cinema.mjs"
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
        url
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

SVG_THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "panel_top": "#0f1523",
        "panel_bot": "#090d16",
        "border": "#1e293b",
        "divider": "#182234",
        "ink": "#f8fafc",
        "ink_soft": "#cbd5e1",
        "ink_sub": "#94a3b8",
        "ink_muted": "#64748b",
        "crimson": "#ff2e58",
        "cyan": "#00e5ff",
        "emerald": "#10b981",
        "amber": "#f59e0b",
        "violet": "#a78bfa",
        "tag_bg": "#11192a",
        "tag_stroke": "#243248",
        "sheen": "#ffffff",
        "sheen_op": "0.065",
        "is_dark": True,
    },
    "light": {
        "panel_top": "#ffffff",
        "panel_bot": "#f6f9fd",
        "border": "#d6dfec",
        "divider": "#e3eaf3",
        "ink": "#09111f",
        "ink_soft": "#334155",
        "ink_sub": "#475569",
        "ink_muted": "#64748b",
        "crimson": "#e11d48",
        "cyan": "#0284c7",
        "emerald": "#059669",
        "amber": "#d97706",
        "violet": "#6d28d9",
        "tag_bg": "#f1f5f9",
        "tag_stroke": "#cfd9e6",
        "sheen": "#0284c7",
        "sheen_op": "0.045",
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
        "line1": "iOS traffic inspection, DNS filtering & adblock suite",
        "line2": "for Shadowrocket, Loon, Quantumult X, Surge & Egern.",
        "accent_key": "crimson",
        "icon": "shield_net",
        "tags": ["DNS", "MITM"],
        "size": "large",
        "delay": "0s",
    },
    {
        "slug": "android",
        "code": "OPS-02",
        "repo": "kazexor-patches",
        "display_name": "kazexor-patches",
        "domain": "BINARY & BYTECODE RE",
        "line1": "408 non-root Android patches (Zalo, Locket, Netflix, Photos)",
        "line2": "with ELF64 scanner, Aurora X0R UI & SLSA-attested builds.",
        "accent_key": "cyan",
        "icon": "hex_core",
        "tags": ["DEX", "ELF64"],
        "size": "large",
        "delay": "1.6s",
    },
    {
        "slug": "webfilm",
        "code": "OPS-03",
        "repo": "bypass-webfilm",
        "display_name": "bypass-webfilm",
        "domain": "WEB ANTI-DETECTION",
        "line1": "Anti-adblock bypass & M3U8",
        "line2": "handoff on 68+ VN platforms.",
        "accent_key": "crimson",
        "icon": "bypass",
        "tags": ["DOM", "JS"],
        "size": "compact",
        "delay": "0.8s",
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
        "delay": "2.4s",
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
        "delay": "4.0s",
    },
]

LINKS = [
    {"slug": "portal", "label": "Portal", "sub": "duckdns.org", "icon": "globe", "accent_key": "crimson", "delay": "0s"},
    {"slug": "telegram", "label": "Telegram", "sub": "@NguyenNgocAnhTu", "icon": "telegram", "accent_key": "cyan", "delay": "0.8s"},
    {"slug": "facebook", "label": "Facebook", "sub": "NguyenNgocAnhTu.VN", "icon": "facebook", "accent_key": "violet", "delay": "1.6s"},
    {"slug": "instagram", "label": "Instagram", "sub": "@k4z3x0r", "icon": "instagram", "accent_key": "crimson", "delay": "2.4s"},
    {"slug": "tiktok", "label": "TikTok", "sub": "@k4z3or", "icon": "tiktok", "accent_key": "cyan", "delay": "3.2s"},
    {"slug": "spotify", "label": "Spotify", "sub": "Playlist", "icon": "spotify", "accent_key": "emerald", "delay": "4.0s"},
]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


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
            "User-Agent": "k4z3x0r-chromium-cinema",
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
        "repo_summary": repo_summary,
        "languages": languages,
        "fingerprint_obj": fingerprint_obj,
        "state_hash": state_hash,
    }


def encode_frames_to_gif(
    frames_dir: Path,
    out_path: Path,
    duration_ms: int,
    colors: int = 255,
    dither: Image.Dither = Image.Dither.NONE,
    corner_radius: int = 16,
) -> int:
    pngs = sorted(frames_dir.glob("frame_*.png"))
    if not pngs:
        raise RuntimeError(f"No frames found in {frames_dir}")

    imgs = [Image.open(p).convert("RGB") for p in pngs]
    n = len(imgs)
    sample_idx = sorted({0, n // 4, n // 2, (3 * n) // 4})
    w, h = imgs[0].size
    strip = Image.new("RGB", (w, h * len(sample_idx)))
    for i, idx in enumerate(sample_idx):
        strip.paste(imgs[idx], (0, i * h))

    # Reserve palette index 255 for transparent rounded corners (blends cleanly on ANY GitHub theme!)
    n_colors = min(255, colors)
    palette_img = strip.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)

    # Rounded rectangle mask (255 inside card, 0 outside corners)
    from PIL import ImageDraw
    corner_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(corner_mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=corner_radius, fill=255)
    inv_mask = corner_mask.point(lambda v: 255 if v == 0 else 0)

    quantized = []
    for im in imgs:
        q = im.quantize(palette=palette_img, dither=dither)
        q.paste(255, mask=inv_mask)
        quantized.append(q)

    quantized[0].save(
        out_path,
        save_all=True,
        append_images=quantized[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=1,
        transparency=255,
    )
    return out_path.stat().st_size


def capture_scene_gif(
    scene_file: str,
    theme_name: str,
    metrics: dict[str, Any],
    width: int,
    height: int,
    n_frames: int,
    duration_ms: int,
    out_path: Path,
    colors: int = 256,
    dither: Image.Dither = Image.Dither.NONE,
) -> int:
    tmp_dir = Path(tempfile.mkdtemp(prefix=f"k4-{scene_file}-{theme_name}-"))
    try:
        metrics_json = tmp_dir / "metrics.json"
        metrics_json.write_text(json.dumps(metrics, ensure_ascii=False), encoding="utf-8")
        frames_dir = tmp_dir / "frames"
        cmd = [
            "node",
            str(CAPTURE_SCRIPT),
            "--html", str(SCENES_DIR / scene_file),
            "--out", str(frames_dir),
            "--width", str(width),
            "--height", str(height),
            "--frames", str(n_frames),
            "--theme", theme_name,
            "--metrics", str(metrics_json),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            raise RuntimeError(f"Chromium capture failed ({scene_file} {theme_name}): {res.stderr or res.stdout}")
        return encode_frames_to_gif(frames_dir, out_path, duration_ms=duration_ms, colors=colors, dither=dither)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ══════════════════════════════════════════════════════════════════════════════
# ANIMATED GLASS BENTO ARSENAL CARDS & CONNECT DOCK (SVG WITH LIVE CSS SHIMMER)
# ══════════════════════════════════════════════════════════════════════════════

def arsenal_icon_svg(icon: str, color: str) -> str:
    if icon == "shield_net":
        return (
            f'<path d="M 12 2.8 L 19.5 6 L 19.5 11.8 C 19.5 16.4 16.2 19.8 12 21.2 C 7.8 19.8 4.5 16.4 4.5 11.8 L 4.5 6 Z" '
            f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M 8.5 11.8 L 11 14.3 L 15.8 9.2" fill="none" stroke="{color}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if icon == "hex_core":
        return (
            f'<polygon points="12,2.8 19.8,7.3 19.8,16.7 12,21.2 4.2,16.7 4.2,7.3" fill="none" stroke="{color}" stroke-width="1.6" stroke-linejoin="miter"/>'
            f'<circle cx="12" cy="12" r="3.2" fill="none" stroke="{color}" stroke-width="1.5"/>'
            f'<path d="M 12 2.8 L 12 8.8 M 12 15.2 L 12 21.2" stroke="{color}" stroke-width="1.2" opacity="0.7"/>'
        )
    if icon == "bypass":
        return (
            f'<path d="M 4 7 L 14 7 L 20 12 L 14 17 L 4 17 Z" fill="none" stroke="{color}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M 9 10 L 13 12 L 9 14" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if icon == "streams":
        return (
            f'<path d="M 4.5 7.5 L 10 12 L 4.5 16.5 M 11 7.5 L 16.5 12 L 11 16.5" fill="none" stroke="{color}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="19.5" y1="6.5" x2="19.5" y2="17.5" stroke="{color}" stroke-width="1.65" stroke-linecap="round"/>'
        )
    return (
        f'<rect x="4" y="5" width="16" height="14" rx="2.5" fill="none" stroke="{color}" stroke-width="1.6"/>'
        f'<circle cx="12" cy="12" r="3" fill="none" stroke="{color}" stroke-width="1.45"/>'
        f'<line x1="12" y1="5" x2="12" y2="9" stroke="{color}" stroke-width="1.3"/>'
    )


def build_arsenal_card_svg(theme_name: str, spec: dict[str, Any], m: dict[str, Any]) -> str:
    t = SVG_THEMES[theme_name]
    is_dark = t["is_dark"]
    accent = t[spec["accent_key"]]
    info = m["repo_summary"].get(spec["repo"], {})
    stars = int(info.get("stars", 0))
    forks = int(info.get("forks", 0))
    rel_tag = str(info.get("release") or "")

    is_large = spec["size"] == "large"
    w, h = (474, 166) if is_large else (312, 148)
    rx = 13
    slug = spec["slug"]
    pad = 22 if is_large else 18

    tags_svg: list[str] = []
    tx = float(pad)
    display_tags = ([rel_tag] + list(spec["tags"])) if (rel_tag and is_large) else (
        ([rel_tag] + spec["tags"][:1]) if rel_tag else list(spec["tags"])
    )
    for idx, tag in enumerate(display_tags):
        tw = max(34.0, len(tag) * 6.3 + 14.0)
        is_rel = (idx == 0 and bool(rel_tag))
        stroke_c = accent if is_rel else t["tag_stroke"]
        ink_c = accent if is_rel else t["ink_soft"]
        tags_svg.append(
            f'    <rect x="{tx:.1f}" y="{h - 37}" width="{tw:.1f}" height="21" rx="5" fill="{t["tag_bg"]}" stroke="{stroke_c}" stroke-opacity="{"0.65" if is_rel else "1"}" stroke-width="0.9"/>\n'
            f'    <text x="{tx + tw / 2.0:.1f}" y="{h - 23.3}" text-anchor="middle" fill="{ink_c}" font-family="{MONO_FONT_SVG}" font-size="9.3" font-weight="600">{esc(tag)}</text>'
        )
        tx += tw + 6.0

    star_x = w - 80 if forks > 0 else w - 36
    fork_svg = ""
    if forks > 0:
        fork_svg = (
            f'    <g transform="translate({w - 48}, {h - 33})" fill="none" stroke="{t["ink_muted"]}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">\n'
            f'      <circle cx="3" cy="3" r="1.7"/><circle cx="9.5" cy="3" r="1.7"/><circle cx="6.25" cy="10.5" r="1.7"/>\n'
            f'      <path d="M 3 4.8 C 3 7.2 6.25 7.2 6.25 8.8 M 9.5 4.8 C 9.5 7.2 6.25 7.2 6.25 8.8"/>\n'
            f'    </g>\n'
            f'    <text x="{w - 33}" y="{h - 22}" fill="{t["ink_sub"]}" font-family="{MONO_FONT_SVG}" font-size="11" font-weight="600">{forks}</text>'
        )

    title_fs = 17.0 if is_large else 14.4
    desc_fs = 12.6 if is_large else 11.6
    text_x = pad + 46
    title_y = 42 if is_large else 38
    domain_y = 57 if is_large else 53
    d1_y = 92 if is_large else 82
    d2_y = 111 if is_large else 99

    # Animated live vector schematics inside flagship cards (runs at native 60 FPS on GitHub!)
    schematic_svg = ""
    if is_large:
        if spec["icon"] == "shield_net":
            schematic_svg = (
                f'    <g opacity="{"0.26" if is_dark else "0.20"}" fill="none" stroke="{accent}">\n'
                f'      <circle cx="422" cy="54" r="14" stroke-width="1" class="ring-pulse"/>\n'
                f'      <circle cx="422" cy="54" r="28" stroke-width="0.9" stroke-dasharray="6 5" class="spin-cw"/>\n'
                f'      <circle cx="422" cy="54" r="42" stroke-width="0.7" stroke-dasharray="3 7" class="spin-ccw"/>\n'
                f'      <line x1="374" y1="54" x2="470" y2="54" stroke-width="0.65" opacity="0.5"/>\n'
                f'      <line x1="422" y1="12" x2="422" y2="96" stroke-width="0.65" opacity="0.5"/>\n'
                f'      <circle cx="422" cy="54" r="2.8" fill="{accent}" stroke="none" class="led"/>\n'
                f'    </g>'
            )
        else:
            schematic_svg = (
                f'    <g opacity="{"0.28" if is_dark else "0.20"}" fill="none" stroke="{accent}">\n'
                f'      <g class="spin-cw">\n'
                f'        <polygon points="422,20 451,37 451,71 422,88 393,71 393,37" stroke-width="1"/>\n'
                f'      </g>\n'
                f'      <g class="spin-ccw">\n'
                f'        <polygon points="422,31 442,42 442,66 422,77 402,66 402,42" stroke-width="0.9" stroke-dasharray="4 4"/>\n'
                f'      </g>\n'
                f'      <circle cx="422" cy="54" r="9" stroke-width="0.9" class="ring-pulse"/>\n'
                f'      <circle cx="422" cy="54" r="2.8" fill="{accent}" stroke="none" class="led"/>\n'
                f'    </g>'
            )

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['code'])} {esc(spec['display_name'])} — {esc(spec['domain'])}">
  <title>{esc(spec['code'])} · {esc(spec['display_name'])} — {esc(spec['domain'])}</title>
  <defs>
    <linearGradient id="cbg-{slug}-{theme_name}" x1="0" y1="0" x2="0.4" y2="1">
      <stop offset="0%" stop-color="{t['panel_top']}"/>
      <stop offset="100%" stop-color="{t['panel_bot']}"/>
    </linearGradient>
    <radialGradient id="cglow-{slug}-{theme_name}" cx="92%" cy="10%" r="62%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="{'0.22' if is_dark else '0.12'}"/>
      <stop offset="60%" stop-color="{accent}" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="crim-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="32%" stop-color="{accent}" stop-opacity="{'0.85' if is_dark else '0.68'}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="csheen-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['sheen']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['sheen']}" stop-opacity="{'0.085' if is_dark else '0.06'}"/>
      <stop offset="100%" stop-color="{t['sheen']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cclip-{slug}-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}"/>
    </clipPath>
  </defs>

  <style>
    .led {{ animation: ledBlink 2.2s ease-in-out infinite; }}
    .sheen {{ animation: sheenSlide 6.4s ease-in-out infinite; animation-delay: {spec['delay']}; }}
    .border-run {{ stroke-dasharray: 20 80; animation: borderTrace 5.2s linear infinite; animation-delay: {spec['delay']}; }}
    .spin-cw {{ transform-origin: 422px 54px; animation: rotCW 14s linear infinite; }}
    .spin-ccw {{ transform-origin: 422px 54px; animation: rotCCW 10s linear infinite; }}
    .ring-pulse {{ transform-origin: 422px 54px; animation: rPulse 2.8s ease-in-out infinite; }}
    .eq1 {{ animation: eqBounce 1.1s ease-in-out infinite; transform-origin: center bottom; }}
    .eq2 {{ animation: eqBounce 1.1s ease-in-out infinite 0.25s; transform-origin: center bottom; }}
    .eq3 {{ animation: eqBounce 1.1s ease-in-out infinite 0.50s; transform-origin: center bottom; }}
    @keyframes ledBlink {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes sheenSlide {{
      0%, 42% {{ transform: translateX(-180px) skewX(-22deg); }}
      82%, 100% {{ transform: translateX({w + 180}px) skewX(-22deg); }}
    }}
    @keyframes borderTrace {{
      0% {{ stroke-dashoffset: 100; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    @keyframes rotCW {{ 0% {{ transform: rotate(0deg); }} 100% {{ transform: rotate(360deg); }} }}
    @keyframes rotCCW {{ 0% {{ transform: rotate(360deg); }} 100% {{ transform: rotate(0deg); }} }}
    @keyframes rPulse {{ 0%, 100% {{ opacity: 0.35; transform: scale(0.82); }} 50% {{ opacity: 1; transform: scale(1.22); }} }}
    @keyframes eqBounce {{ 0%, 100% {{ transform: scaleY(0.35); }} 50% {{ transform: scaleY(1); }} }}
    @media (prefers-reduced-motion: reduce) {{ .led, .sheen, .border-run, .spin-cw, .spin-ccw, .ring-pulse, .eq1, .eq2, .eq3 {{ animation: none; }} }}
  </style>

  <g clip-path="url(#cclip-{slug}-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#cbg-{slug}-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#cglow-{slug}-{theme_name})"/>
    <line x1="18" y1="1.2" x2="{w - 18}" y2="1.2" stroke="url(#crim-{slug}-{theme_name})" stroke-width="1.5"/>
{schematic_svg}

    <!-- Animated glass specular sheen -->
    <rect x="0" y="-20" width="130" height="{h + 40}" fill="url(#csheen-{slug}-{theme_name})" class="sheen"/>

    <rect x="{pad}" y="{20 if is_large else 17}" width="36" height="36" rx="9" fill="{accent}" fill-opacity="{'0.14' if is_dark else '0.10'}" stroke="{accent}" stroke-opacity="0.42" stroke-width="1"/>
    <g transform="translate({pad + 6}, {26 if is_large else 23})">
      {arsenal_icon_svg(spec['icon'], accent)}
    </g>

    <text x="{text_x}" y="{title_y}" fill="{t['ink']}" font-family="{DISPLAY_FONT_SVG}" font-size="{title_fs}" font-weight="700" letter-spacing="-0.3">{esc(spec['display_name'])}</text>
    <circle cx="{text_x + 3.5}" cy="{domain_y - 3.2}" r="2.5" fill="{accent}" class="led"/>
    <text x="{text_x + 11}" y="{domain_y}" fill="{accent}" font-family="{MONO_FONT_SVG}" font-size="9.5" font-weight="700" letter-spacing="0.85">{esc(spec['code'])} // {esc(spec['domain'])}</text>

    <g transform="translate({w - 28}, {21 if is_large else 18})" fill="none" stroke="{t['ink_muted']}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 2 9 L 9 2 M 3.5 2 L 9 2 L 9 7.5"/>
    </g>

    <text x="{pad}" y="{d1_y}" fill="{t['ink_sub']}" font-family="{SANS_FONT_SVG}" font-size="{desc_fs}">{esc(spec['line1'])}</text>
    <text x="{pad}" y="{d2_y}" fill="{t['ink_sub']}" font-family="{SANS_FONT_SVG}" font-size="{desc_fs}">{esc(spec['line2'])}</text>

    <line x1="{pad}" y1="{h - 46}" x2="{w - pad}" y2="{h - 46}" stroke="{t['divider']}" stroke-width="1"/>
{chr(10).join(tags_svg)}

    <!-- Live 3-bar activity micro-equalizer -->
    <g transform="translate({star_x - 35}, {h - 33})">
      <rect x="0" y="1" width="2.2" height="10" rx="1" fill="{accent}" class="eq1"/>
      <rect x="4" y="1" width="2.2" height="10" rx="1" fill="{accent}" class="eq2"/>
      <rect x="8" y="1" width="2.2" height="10" rx="1" fill="{accent}" class="eq3"/>
    </g>

    <g transform="translate({star_x - 16}, {h - 33})">
      <polygon points="6,0.8 7.6,4.2 11.4,4.7 8.6,7.3 9.3,11.0 6,9.2 2.7,11.0 3.4,7.3 0.6,4.7 4.4,4.2" fill="{t['amber']}"/>
    </g>
    <text x="{star_x}" y="{h - 22}" fill="{t['ink']}" font-family="{MONO_FONT_SVG}" font-size="11" font-weight="700">{stars}</text>
{fork_svg}
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{t['border']}" stroke-width="1"/>
  <!-- 60 FPS Glowing Perimeter Laser Runner -->
  <rect x="0.8" y="0.8" width="{w - 1.6}" height="{h - 1.6}" rx="{rx}" pathLength="100" fill="none" stroke="{accent}" stroke-width="1.35" stroke-opacity="{'0.85' if is_dark else '0.68'}" stroke-linecap="round" class="border-run"/>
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
    if icon == "tiktok":
        return (
            f'<path d="M 11.4 2.4 L 11.4 11.6 A 3.2 3.2 0 1 1 8.8 8.5 M 11.4 2.4 C 12.1 4.4 13.7 5.7 15.6 5.9" '
            f'fill="none" stroke="{stroke}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if icon == "spotify":
        return (
            f'<circle cx="9" cy="9" r="7.2" fill="none" stroke="{stroke}" stroke-width="1.4"/>'
            f'<path d="M 5.4 7.3 C 7.9 6.5 10.6 6.7 12.8 7.8" fill="none" stroke="{stroke}" stroke-width="1.35" stroke-linecap="round"/>'
            f'<path d="M 5.9 9.7 C 8.0 9.1 10.2 9.3 12.1 10.2" fill="none" stroke="{stroke}" stroke-width="1.25" stroke-linecap="round"/>'
            f'<path d="M 6.5 11.9 C 8.2 11.5 9.9 11.7 11.3 12.4" fill="none" stroke="{stroke}" stroke-width="1.15" stroke-linecap="round"/>'
        )
    return (
        f'<rect x="2" y="2" width="14" height="14" rx="3.8" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
        f'<circle cx="9" cy="9" r="3.1" fill="none" stroke="{stroke}" stroke-width="1.45"/>'
        f'<circle cx="13" cy="5" r="0.95" fill="{stroke}"/>'
    )


def build_link_pill(theme_name: str, spec: dict[str, str]) -> str:
    t = SVG_THEMES[theme_name]
    is_dark = t["is_dark"]
    accent = t[spec["accent_key"]]
    w, h = 312, 54
    slug = spec["slug"]
    delay = spec.get("delay", "0s")

    return f'''<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(spec['label'])} — {esc(spec['sub'])}">
  <title>{esc(spec['label'])}</title>
  <defs>
    <linearGradient id="lbg-{slug}-{theme_name}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['panel_top']}"/>
      <stop offset="100%" stop-color="{t['panel_bot']}"/>
    </linearGradient>
    <linearGradient id="lrim-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{accent}" stop-opacity="{'0.72' if is_dark else '0.55'}"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="lsheen-{slug}-{theme_name}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['sheen']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['sheen']}" stop-opacity="{'0.08' if is_dark else '0.055'}"/>
      <stop offset="100%" stop-color="{t['sheen']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="lclip-{slug}-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="11"/>
    </clipPath>
  </defs>

  <style>
    .lsheen {{ animation: lSheen 5.6s ease-in-out infinite; animation-delay: {delay}; }}
    .ltrace {{ stroke-dasharray: 18 82; animation: lTrace 4.8s linear infinite; animation-delay: {delay}; }}
    @keyframes lSheen {{
      0%, 40% {{ transform: translateX(-120px) skewX(-22deg); }}
      82%, 100% {{ transform: translateX({w + 120}px) skewX(-22deg); }}
    }}
    @keyframes lTrace {{ 0% {{ stroke-dashoffset: 100; }} 100% {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .lsheen, .ltrace {{ animation: none; }} }}
  </style>

  <g clip-path="url(#lclip-{slug}-{theme_name})">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#lbg-{slug}-{theme_name})"/>
    <line x1="16" y1="1.1" x2="{w - 16}" y2="1.1" stroke="url(#lrim-{slug}-{theme_name})" stroke-width="1.2"/>
    <rect x="0" y="-10" width="90" height="{h + 20}" fill="url(#lsheen-{slug}-{theme_name})" class="lsheen"/>

    <rect x="12" y="11" width="32" height="32" rx="8" fill="{accent}" fill-opacity="{'0.14' if is_dark else '0.10'}" stroke="{accent}" stroke-opacity="0.38" stroke-width="0.9"/>
    <g transform="translate(19, 18)">
      {link_icon_svg(spec['icon'], accent)}
    </g>

    <text x="54" y="25.5" fill="{t['ink']}" font-family="{DISPLAY_FONT_SVG}" font-size="12.8" font-weight="700">{esc(spec['label'])}</text>
    <text x="54" y="39.5" fill="{t['ink_muted']}" font-family="{MONO_FONT_SVG}" font-size="9.0" font-weight="500">{esc(spec['sub'])}</text>

    <g transform="translate({w - 22}, 22)" fill="none" stroke="{t['ink_muted']}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 1.5 7.5 L 7.5 1.5 M 3.5 1.5 L 7.5 1.5 L 7.5 5.5"/>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="11" fill="none" stroke="{t['border']}" stroke-width="1"/>
  <rect x="0.8" y="0.8" width="{w - 1.6}" height="{h - 1.6}" rx="11" pathLength="100" fill="none" stroke="{accent}" stroke-width="1.2" stroke-opacity="{'0.78' if is_dark else '0.62'}" stroke-linecap="round" class="ltrace"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Render K4Z3X0R Chromium 3D Threat Globe Cinema GIFs & Glass SVGs.")
    parser.add_argument("--force", action="store_true", help="Force rebuild even if telemetry hash is unchanged.")
    parser.add_argument("--svg-only", action="store_true", help="Regenerate SVG cards & link pills without re-capturing GIFs.")
    args = parser.parse_args()

    assets = REPO_ROOT / "assets"
    assets.mkdir(exist_ok=True)

    data = fetch_github_data()
    metrics = compute_metrics(data)

    prev_hash = ""
    if STATE_FILE.is_file():
        try:
            prev_hash = json.loads(STATE_FILE.read_text(encoding="utf-8")).get("state_hash", "")
        except Exception:
            prev_hash = ""

    required_gifs = [
        assets / "hero-dark.gif",
        assets / "secops-dark.gif",
    ]
    required_links = [
        assets / f"link-{link['slug']}-dark.svg"
        for link in LINKS
    ]
    gifs_ready = all(p.is_file() for p in required_gifs)
    links_ready = all(p.is_file() for p in required_links)

    if not args.force and not args.svg_only and prev_hash == metrics["state_hash"] and gifs_ready and links_ready:
        print(f"UNCHANGED: Live telemetry hash {metrics['state_hash']} matches; skipping rebuild.")
        return

    sizes: dict[str, int] = {}
    svg_count = 0
    for theme_name in ("dark",):
        if not args.svg_only:
            h_path = assets / f"hero-{theme_name}.gif"
            sizes[h_path.name] = capture_scene_gif(
                scene_file="hero.html",
                theme_name=theme_name,
                metrics=metrics,
                width=960,
                height=468,
                n_frames=64,
                duration_ms=42,
                out_path=h_path,
                colors=255,
                dither=Image.Dither.NONE,
            )

            s_path = assets / f"secops-{theme_name}.gif"
            sizes[s_path.name] = capture_scene_gif(
                scene_file="secops.html",
                theme_name=theme_name,
                metrics=metrics,
                width=960,
                height=292,
                n_frames=56,
                duration_ms=42,
                out_path=s_path,
                colors=192,
                dither=Image.Dither.NONE,
            )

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
        f"OK: Generated 4 Chromium Cinema GIFs ({gif_report}) & {svg_count} animated glass SVGs for {OWNER} "
        f"[hash={metrics['state_hash']} · latest={metrics['latest_repo']}@{metrics['latest_sha']}]."
    )


if __name__ == "__main__":
    main()
