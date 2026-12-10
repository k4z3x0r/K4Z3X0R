#!/usr/bin/env python3
"""Generate K4Z3X0R Real-Time Photorealistic 3D Infosec Cinema GIFs, Live Terminal GIFs & README."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import os
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "k4z3x0r")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPO_ROOT = Path(__file__).resolve().parents[2]
FONTS_DIR = REPO_ROOT / ".github" / "fonts"
STUDIO_DIR = REPO_ROOT / ".github" / "studio"
STATE_FILE = REPO_ROOT / ".github" / "telemetry_state.json"

ICT_TZ = datetime.timezone(datetime.timedelta(hours=7))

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

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "canvas_hex": "#0d1117",
        "bg_deep": "#05070b",
        "glass_fill": (8, 11, 18, 208),
        "term_bg": "#080b11",
        "term_hdr": "#0d121c",
        "border": "#1e2738",
        "border_soft": (255, 255, 255, 28),
        "divider": "#1a2232",
        "ink": "#f8fafc",
        "ink_soft": "#cbd5e1",
        "ink_sub": "#94a3b8",
        "ink_muted": "#64748b",
        "crimson": "#ff3358",
        "crimson_hi": "#ff6b86",
        "ice": "#38bdf8",
        "emerald": "#10b981",
        "amber": "#f59e0b",
        "is_dark": True,
    },
    "light": {
        "canvas_hex": "#ffffff",
        "bg_deep": "#f4f6fa",
        "glass_fill": (255, 255, 255, 214),
        "term_bg": "#f8fafd",
        "term_hdr": "#eef2f8",
        "border": "#d5dde9",
        "border_soft": (15, 23, 42, 26),
        "divider": "#dfe6f0",
        "ink": "#0b1220",
        "ink_soft": "#334155",
        "ink_sub": "#475569",
        "ink_muted": "#64748b",
        "crimson": "#dc2626",
        "crimson_hi": "#ef4444",
        "ice": "#0284c7",
        "emerald": "#059669",
        "amber": "#d97706",
        "is_dark": False,
    },
}

ARSENAL_SPECS = [
    {
        "repo": "NguyenNgocAnhTu",
        "domain": "Network & DNS Defense",
        "summary": "iOS traffic inspection, DNS filtering & adblock suite for Shadowrocket, Loon, Quantumult X, Surge & Egern.",
        "stack": "`JS` `DNS` `MITM`",
    },
    {
        "repo": "kazexor-patches",
        "domain": "Binary & Bytecode RE",
        "summary": "408 non-root Android patches (Zalo, Locket, Netflix, Photos) with ELF64 scanner, Aurora X0R UI & SLSA builds.",
        "stack": "`Java` `Kotlin` `ELF64`",
    },
    {
        "repo": "bypass-webfilm",
        "domain": "Web Anti-Detection",
        "summary": "Cinema Pro v5 — ad removal, anti-adblock bypass & M3U8 handoff across 68+ Vietnamese streaming platforms.",
        "stack": "`JS` `DOM` `M3U8`",
    },
    {
        "repo": "GDrive_Turbo_Copy",
        "domain": "Resilient Cloud Ops",
        "summary": "Multi-threaded server-side Google Drive transfer engine with resumable checkpoints, CLI, Web UI & Colab.",
        "stack": "`Python` `Drive API`",
    },
    {
        "repo": "VMware-Workstation-Pro-For-broadcom",
        "domain": "Hypervisor Lab",
        "summary": "Curated Broadcom Workstation & Fusion Pro installer archive (Windows, Linux, macOS) with SHA-256 checksums.",
        "stack": "`Shell` `SHA-256`",
    },
]


def hex_rgba(hex_str: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def load_font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONTS_DIR / filename
    if path.is_file():
        return ImageFont.truetype(str(path), size)
    for fallback in (
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(fallback).is_file():
            return ImageFont.truetype(fallback, size)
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
            "User-Agent": "k4z3x0r-cinema-engine",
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
    for spec in ARSENAL_SPECS:
        rn = spec["repo"]
        info = repo_map.get(rn, {})
        repo_summary[rn] = {
            "stars": int(info.get("stargazerCount", 0)),
            "forks": int(info.get("forkCount", 0)),
            "release": (info.get("latestRelease") or {}).get("tagName") or "",
            "sha": ((info.get("defaultBranchRef") or {}).get("target") or {}).get("abbreviatedOid") or "",
            "url": info.get("url") or f"https://github.com/{OWNER}/{rn}",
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


def save_cinema_gif(
    frames_rgb: list[Image.Image],
    out_path: Path,
    duration_ms: int,
    colors: int = 256,
    dither: Image.Dither = Image.Dither.NONE,
    disposal: int = 1,
) -> int:
    """Build a flicker-free global shared palette across keyframes & save delta-optimized GIF89a."""
    n = len(frames_rgb)
    sample_idx = sorted({0, n // 4, n // 2, (3 * n) // 4})
    w, h = frames_rgb[0].size
    strip = Image.new("RGB", (w, h * len(sample_idx)))
    for i, idx in enumerate(sample_idx):
        strip.paste(frames_rgb[idx], (0, i * h))
    palette_img = strip.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    quantized = [f.quantize(palette=palette_img, dither=dither) for f in frames_rgb]
    quantized[0].save(
        out_path,
        save_all=True,
        append_images=quantized[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=disposal,
    )
    return out_path.stat().st_size


def render_cinema_hero_gif(theme_name: str, m: dict[str, Any], out_path: Path) -> int:
    """Composite photorealistic 3D studio key visual with volumetric core breathing,
    laser scan plane, traveling optical beam pulses, bokeh particles & crisp typography."""
    t = THEMES[theme_name]
    is_dark = t["is_dark"]

    W, H = 900, 456
    N_FRAMES = 32  # Smooth 16 FPS · 2.0s seamless loop (delta-compressed < 3.4MB for instant Camo load!)

    studio_path = STUDIO_DIR / f"studio-{theme_name}.jpg"
    if not studio_path.is_file():
        raise FileNotFoundError(f"Missing 3D studio render: {studio_path}")

    # Load & aspect-fill 3D studio render cleanly at exact 1x resolution (preserves brushed titanium micro-grain!)
    raw_studio = Image.open(studio_path).convert("RGB")
    src_ar = raw_studio.width / raw_studio.height
    dst_ar = W / H
    if src_ar > dst_ar:
        new_h = H
        new_w = int(round(H * src_ar))
    else:
        new_w = W
        new_h = int(round(W / src_ar))
    studio_hi = raw_studio.resize((new_w, new_h), Image.Resampling.LANCZOS)
    crop_x = max(0, (new_w - W) // 2)
    crop_y = max(0, (new_h - H) // 2)
    studio_base = studio_hi.crop((crop_x, crop_y, crop_x + W, crop_y + H)).convert("RGBA")

    # Pre-render 2x supersampled crisp foreground typography layer (ZERO clutter, ZERO boxes!)
    S = 2
    SW, SH = W * S, H * S
    fg = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg, "RGBA")

    f_name = load_font("BeVietnamPro-Bold.ttf", 41 * S)
    f_sub = load_font("BeVietnamPro-Medium.ttf", 14 * S)
    f_item_t = load_font("BeVietnamPro-Bold.ttf", 12 * S)
    f_item_s = load_font("JetBrainsMono-Regular.ttf", 10 * S)
    f_mono_b = load_font("JetBrainsMono-Bold.ttf", 11 * S)
    f_mono_prompt = load_font("JetBrainsMono-Bold.ttf", 14 * S)
    f_mono_sm = load_font("JetBrainsMono-Bold.ttf", 10 * S)
    f_mono_xs = load_font("JetBrainsMono-Bold.ttf", 9 * S)

    cr = hex_rgba(t["crimson"])[:3]
    ic = hex_rgba(t["ice"])[:3]
    em = hex_rgba(t["emerald"])[:3]
    ink = hex_rgba(t["ink"])[:3]
    ink_soft = hex_rgba(t["ink_soft"])[:3]
    ink_sub = hex_rgba(t["ink_sub"])[:3]
    ink_muted = hex_rgba(t["ink_muted"])[:3]

    # Subtle left atmospheric gradient veil so typography contrast is WCAG AAA razor-sharp
    veil = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil, "RGBA")
    veil_rgb = hex_rgba(t["bg_deep"])[:3]
    for x in range(0, int(SW * 0.56), 4):
        frac = x / (SW * 0.56)
        a = int(((1.0 - frac) ** 1.45) * (175 if is_dark else 160))
        vd.line([(x, 0), (x, SH)], fill=(*veil_rgb, a), width=4)
    fg = Image.alpha_composite(fg, veil)
    fd = ImageDraw.Draw(fg, "RGBA")

    # Top-left clean whisper-sharp classification tag
    fd.text((58 * S, 31 * S), "INFORMATION SECURITY", font=f_mono_sm, fill=(*ink_soft, 235))
    fd.ellipse((202 * S, 36 * S, 206 * S, 40 * S), fill=(*ink_muted, 180))
    fd.ellipse((216 * S, 35 * S, 222 * S, 41 * S), fill=(*em, 255))
    fd.text((228 * S, 31 * S), "ED25519 VERIFIED", font=f_mono_sm, fill=(*em, 255))

    # Giant confident display name
    fd.text((44 * S, 76 * S), m["name"], font=f_name, fill=(*ink, 255))

    # Unmistakable Infosec specialization line
    fd.text(
        (44 * S, 134 * S),
        "Reverse Engineering · Network Defense · Security Research",
        font=f_sub,
        fill=(*cr, 255),
    )

    # Bare minimalist terminal prompt
    fd.text((44 * S, 174 * S), ">", font=f_mono_prompt, fill=(*cr, 255))
    fd.text((62 * S, 174 * S), m["bio"], font=f_mono_prompt, fill=(*ink_soft, 245))
    bio_end_x = 62 * S + fd.textlength(m["bio"], font=f_mono_prompt)

    # 4 Breathable Hairline Spec Lines (ZERO boxy rectangles!)
    specs = [
        ("01", "Mobile Bytecode & Binary RE", "Android DEX · Smali · ELF64", cr),
        ("02", "Network & DNS Defense", "iOS Proxy · MITM · Adblock", ic),
        ("03", "Web & Stream Hardening", "Anti-Adblock · DOM · M3U8", cr),
        ("04", "Cryptographic Integrity", "SLSA · SHA-256 · SSH Ed25519", em),
    ]
    fd.line([(44 * S, 214 * S), (44 * S, 360 * S)], fill=(*ink_muted, 75), width=S)
    for idx, (num, title, desc, acc) in enumerate(specs):
        sy = (220 + idx * 36) * S
        fd.line([(44 * S, sy + 2 * S), (44 * S, sy + 24 * S)], fill=(*acc, 230), width=int(2.4 * S))
        fd.text((56 * S, sy), num, font=f_mono_xs, fill=(*acc, 235))
        fd.text((80 * S, sy - 1 * S), title, font=f_item_t, fill=(*ink, 248))
        fd.text((80 * S, sy + 15 * S), desc, font=f_item_s, fill=(*ink_sub, 225))

    # Bottom frosted glass telemetry bar
    bar_y0, bar_y1 = 398 * S, 444 * S
    fd.rounded_rectangle(
        (24 * S, bar_y0, SW - 24 * S, bar_y1),
        radius=8 * S,
        fill=t["glass_fill"],
        outline=t["border_soft"],
        width=S,
    )

    rel_suffix = f" · {m['latest_rel_tag']}" if m["latest_rel_tag"] else ""
    live_repo_str = f"{m['latest_repo']}@{m['latest_sha']}{rel_suffix}"
    if len(live_repo_str) > 34:
        live_repo_str = f"{m['latest_repo']}@{m['latest_sha']}"
    fd.text((134 * S, 411 * S), live_repo_str, font=f_mono_sm, fill=(*ink, 245))
    fd.text((134 * S, 427 * S), f"LIVE SYNC · {m['latest_push_ict']} · UTC+7", font=f_mono_xs, fill=(*ink_muted, 230))

    # Right-side centered tabular columns inside glass ribbon (optically balanced!)
    stat_items = [
        (f"{m['total_contributions']:,}", "ops"),
        (f"{m['total_stars']:,}", "stars"),
        (f"{m['total_forks']:,}", "forks"),
        (f"{m['followers']:,}", "followers"),
        (f"{m['best_streak']}d", "streak"),
    ]
    col_widths = [54 * S, 44 * S, 44 * S, 62 * S, 46 * S]
    col_gap = 14 * S
    total_sw = sum(col_widths) + col_gap * (len(col_widths) - 1)
    sx_col = SW - 36 * S - total_sw
    for idx, ((val, lbl), cw) in enumerate(zip(stat_items, col_widths)):
        if idx > 0:
            fd.line([(sx_col - col_gap / 2.0, 409 * S), (sx_col - col_gap / 2.0, 434 * S)], fill=(*ink_muted, 65), width=S)
        vw = fd.textlength(val, font=f_mono_b)
        lw = fd.textlength(lbl, font=f_mono_xs)
        v_col = (*cr, 255) if lbl == "ops" else ((*em, 255) if lbl == "streak" else (*ink, 250))
        fd.text((sx_col + (cw - vw) / 2.0, 408 * S), val, font=f_mono_b, fill=v_col)
        fd.text((sx_col + (cw - lw) / 2.0, 426 * S), lbl, font=f_mono_xs, fill=(*ink_muted, 230))
        sx_col += cw + col_gap

    fg_1x = fg.resize((W, H), Image.Resampling.LANCZOS)

    # Rounded card clip mask at 1x resolution
    mask_1x = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_1x).rounded_rectangle((0, 0, W - 1, H - 1), radius=14, fill=255)
    canvas_rgb = hex_rgba(t["canvas_hex"])[:3]

    # Pre-build crisp static base (left half + typography stays bit-exact static -> massive GIF compression win!)
    core_x, core_y = 635.0, 222.0

    # Deterministic cinematic depth-of-field bokeh particles around monolith volume
    particles = []
    for k in range(24):
        ang = (k * 137.508) % 360.0
        px0 = 510.0 + ((k * 73) % 345)
        py0 = 38.0 + ((k * 59) % 335)
        speed_y = 26.0 + (k % 4) * 14.0
        drift_x = math.sin(math.radians(ang)) * 9.0
        radius = 1.1 + (k % 4) * 0.65
        is_bokeh = (k % 4 == 0)
        pcol = cr if (k % 2 == 0) else ic
        particles.append((px0, py0, speed_y, drift_x, radius, is_bokeh, pcol, k * 0.41))

    # Exact optical trajectories matching the 4 ray-traced laser beams in studio-dark/light.jpg
    beams = [
        ((576.0, 188.0), (446.0, 114.0), cr, 0.00),
        ((576.0, 250.0), (446.0, 330.0), ic, 0.25),
        ((718.0, 186.0), (858.0, 108.0), ic, 0.50),
        ((718.0, 258.0), (858.0, 338.0), cr, 0.75),
    ]
    black_bg = Image.new("RGBA", (W, H), (0, 0, 0, 255))

    frames_rgb: list[Image.Image] = []
    for fi in range(N_FRAMES):
        u = fi / N_FRAMES
        theta = u * 2.0 * math.pi

        vfx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd_f = ImageDraw.Draw(vfx, "RGBA")
        gd_f = ImageDraw.Draw(glow, "RGBA")

        core_pulse = 0.5 + 0.5 * math.sin(theta * 2.0)

        # True premultiplied optical breathing inside the silicon die (keeps micro-circuitry razor sharp!)
        g_r = 34 + 12 * core_pulse
        gd_f.ellipse(
            (core_x - g_r, core_y - g_r * 1.4, core_x + g_r, core_y + g_r * 1.4),
            fill=(*cr, int((28 + 38 * core_pulse) if is_dark else (14 + 18 * core_pulse))),
        )
        gd_f.ellipse(
            (core_x - g_r * 0.55, core_y - g_r * 0.85, core_x + g_r * 0.65, core_y + g_r * 0.85),
            fill=(*ic, int((22 + 30 * (1.0 - core_pulse)) if is_dark else (12 + 16 * (1.0 - core_pulse)))),
        )

        # Horizontal volumetric laser scan plane sweeping smoothly down the crystal vault
        scan_phase = u
        scan_y = 56.0 + scan_phase * 316.0
        scan_env = math.sin(scan_phase * math.pi)
        scan_a = int(scan_env * (155 if is_dark else 110))
        if scan_a > 6:
            gd_f.rectangle((560, scan_y - 7, 742, scan_y + 7), fill=(*cr, int(scan_a * 0.55)))
            vd_f.line([(564, scan_y), (738, scan_y)], fill=(*cr, scan_a), width=2)
            vd_f.line([(594, scan_y), (684, scan_y)], fill=(255, 255, 255, int(scan_a * 0.85)), width=1)

        # Traveling optical photon pulses locked onto the exact 4 rendered laser beam vectors
        for (bx0, by0), (bx1, by1), bcol, phase_off in beams:
            t_p = (u + phase_off) % 1.0
            px_h = bx0 + (bx1 - bx0) * t_p
            py_h = by0 + (by1 - by0) * t_p
            t_tail = max(0.0, t_p - 0.24)
            px_t = bx0 + (bx1 - bx0) * t_tail
            py_t = by0 + (by1 - by0) * t_tail
            env = math.sin(t_p * math.pi)
            pa = int(env * (220 if is_dark else 155))
            if pa > 8:
                gd_f.line([(px_t, py_t), (px_h, py_h)], fill=(*bcol, int(pa * 0.85)), width=4)
                vd_f.line([(px_t, py_t), (px_h, py_h)], fill=(255, 255, 255, int(pa * 0.90)), width=2)
                gd_f.ellipse((px_h - 5, py_h - 5, px_h + 5, py_h + 5), fill=(*bcol, pa))

        # Cinematic Depth-of-Field Floating Bokeh Motes
        for px0, py0, sp_y, dr_x, rad, is_bk, pcol, ph in particles:
            span = 345.0
            py = 34.0 + ((py0 - 34.0 - u * span * (1.0 if sp_y < 42 else 2.0)) % span)
            px = px0 + dr_x * math.sin(theta + ph)
            twinkle = 0.45 + 0.55 * math.sin(theta * 2.0 + ph)
            edge_fade = min(1.0, (py - 34.0) / 36.0, (379.0 - py) / 36.0)
            pa = int(twinkle * edge_fade * ((135 if not is_bk else 95) if is_dark else (85 if not is_bk else 60)))
            if pa > 6:
                if is_bk:
                    gd_f.ellipse((px - rad * 2.2, py - rad * 2.2, px + rad * 2.2, py + rad * 2.2), fill=(*pcol, pa))
                else:
                    vd_f.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(*pcol, pa))

        # Premultiply glow onto pure black BEFORE optical Screen blend (eliminates flat alpha-drop blobs!)
        glow_blurred = glow.filter(ImageFilter.GaussianBlur(radius=9.0))
        if is_dark:
            glow_premul = Image.alpha_composite(black_bg, glow_blurred).convert("RGB")
            scene_rgb = ImageChops.screen(studio_base.convert("RGB"), glow_premul).convert("RGBA")
        else:
            scene_rgb = Image.alpha_composite(studio_base, glow_blurred)
        scene_rgb = Image.alpha_composite(scene_rgb, vfx)

        # Composite razor-sharp static editorial foreground
        frame = Image.alpha_composite(scene_rgb, fg_1x)
        fd_live = ImageDraw.Draw(frame, "RGBA")

        # Refined top-left crimson live beacon
        p_a = int(135 + 120 * core_pulse)
        fd_live.ellipse((42, 32, 52, 42), fill=(*cr, int(42 + 52 * core_pulse)))
        fd_live.ellipse((44.5, 34.5, 49.5, 39.5), fill=(*cr, p_a))

        # Blinking crimson cursor on `> how is the system used?`
        if math.sin(theta * 2.0) >= -0.15:
            cx_cur = bio_end_x / S + 5
            fd_live.rectangle((cx_cur, 175, cx_cur + 7, 190), fill=(*cr, 240))

        # Animated Live Dual-Harmonic Oscilloscope inside bottom glass strip
        ox0, ox1 = 38, 108
        omid = 421
        pts_a, pts_b = [], []
        for ox in range(ox0, ox1 + 1, 2):
            p = (ox - ox0) / (ox1 - ox0)
            env = math.sin(p * math.pi)
            ya = omid + math.sin(p * 4.0 * math.pi - theta * 2.0) * 8.0 * env
            yb = omid + math.cos(p * 6.0 * math.pi + theta * 2.0) * 5.0 * env
            pts_a.append((ox, ya))
            pts_b.append((ox, yb))
        fd_live.line(pts_b, fill=(*ic, 175), width=1)
        fd_live.line(pts_a, fill=(*cr, 245), width=2)
        em_p = int(135 + 120 * (0.5 + 0.5 * math.cos(theta * 2.0)))
        fd_live.ellipse((118, 418, 124, 424), fill=(*em, em_p))

        # Rounded clip over GitHub background
        final = Image.new("RGBA", (W, H), (*canvas_rgb, 255))
        final.paste(frame, (0, 0), mask_1x)
        ImageDraw.Draw(final, "RGBA").rounded_rectangle(
            (0, 0, W - 1, H - 1),
            radius=14,
            outline=hex_rgba(t["border"], 255),
            width=1,
        )
        frames_rgb.append(final.convert("RGB"))

    return save_cinema_gif(
        frames_rgb,
        out_path,
        duration_ms=62,
        colors=256,
        dither=Image.Dither.FLOYDSTEINBERG,
        disposal=1,
    )


def render_terminal_gif(theme_name: str, m: dict[str, Any], out_path: Path) -> int:
    """Render an ultra-clean full-width Ghostty/Black-Ops live animated attestation terminal GIF."""
    t = THEMES[theme_name]
    is_dark = t["is_dark"]

    W, H = 900, 224
    S = 2
    SW, SH = W * S, H * S
    N_FRAMES = 40  # 2.5s seamless loop @ 16 FPS

    f_mono_b = load_font("JetBrainsMono-Bold.ttf", 12 * S)
    f_mono_r = load_font("JetBrainsMono-Regular.ttf", 11 * S)
    f_mono_sm = load_font("JetBrainsMono-Bold.ttf", 10 * S)

    cr = hex_rgba(t["crimson"])[:3]
    ic = hex_rgba(t["ice"])[:3]
    em = hex_rgba(t["emerald"])[:3]
    am = hex_rgba(t["amber"])[:3]
    ink = hex_rgba(t["ink"])[:3]
    ink_soft = hex_rgba(t["ink_soft"])[:3]
    ink_muted = hex_rgba(t["ink_muted"])[:3]

    base = Image.new("RGBA", (SW, SH), hex_rgba(t["term_bg"], 255))
    bd = ImageDraw.Draw(base, "RGBA")

    # Sleek minimalist window chrome
    bd.rectangle((0, 0, SW, 36 * S), fill=hex_rgba(t["term_hdr"], 255))
    bd.line([(0, 36 * S), (SW, 36 * S)], fill=hex_rgba(t["border"], 255), width=S)
    bd.ellipse((20 * S, 14 * S, 28 * S, 22 * S), fill=(*cr, 255))
    bd.ellipse((35 * S, 14 * S, 43 * S, 22 * S), fill=(*am, 255))
    bd.ellipse((50 * S, 14 * S, 58 * S, 22 * S), fill=(*em, 255))
    bd.text(
        (76 * S, 11.5 * S),
        "k4z3x0r@sec-lab ~ — cryptographic attestation & real-time telemetry",
        font=f_mono_sm,
        fill=(*ink_muted, 240),
    )

    # Crisp full-width real-time terminal readout
    bd.text((26 * S, 50 * S), "k4z3x0r@sec-lab", font=f_mono_b, fill=(*cr, 255))
    bd.text((146 * S, 50 * S), "~ $ ./kaze-verify --live --all", font=f_mono_b, fill=(*ink, 255))

    lang_str = " · ".join(f"{lg['name']} {lg['pct']:.0f}%" for lg in m["languages"])
    rel_part = f" ({m['latest_rel_tag']})" if m["latest_rel_tag"] else ""
    lines = [
        ("identity", f"SSH-ED25519 verified · {m['location']} · SLSA build provenance"),
        ("latest_ship", f"{m['latest_repo']} @ {m['latest_sha']}{rel_part} · {m['latest_push_ict']}"),
        ("security", "Android DEX/ELF64 · iOS DNS/MITM · Anti-Adblock · SHA-256"),
        ("telemetry", f"{m['total_contributions']:,} ops/yr · {m['total_commits']:,} commits · {m['total_prs']:,} PRs · {m['active_days']}/365 days · {m['best_streak']}d streak"),
        ("codebase", f"{lang_str} · {m['total_stars']:,} stars · {m['total_forks']:,} forks · {m['followers']:,} followers"),
    ]
    for idx, (key, val) in enumerate(lines):
        ly = (76 + idx * 22) * S
        bd.text((26 * S, ly), "[OK]", font=f_mono_b, fill=(*em, 255))
        bd.text((66 * S, ly), key, font=f_mono_b, fill=(*ic, 255))
        bd.text((148 * S, ly), ":", font=f_mono_r, fill=(*ink_muted, 230))
        bd.text((160 * S, ly), val, font=f_mono_r, fill=(*ink_soft, 245))

    mask_round = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(mask_round).rounded_rectangle((0, 0, SW - 1, SH - 1), radius=12 * S, fill=255)
    canvas_rgb = hex_rgba(t["canvas_hex"])[:3]

    cmd = f"watch -n 900 ./kaze-audit --target {m['latest_repo']} --verify-signatures"
    spinner = ["|", "/", "-", "\\"]

    frames_rgb: list[Image.Image] = []
    for fi in range(N_FRAMES):
        u = fi / N_FRAMES
        theta = u * 2.0 * math.pi
        frame = base.copy()
        od = ImageDraw.Draw(frame, "RGBA")

        # Top-right animated real-time sync heartbeat
        sp = spinner[(fi // 2) % len(spinner)]
        sync_txt = f"[{sp}] AUTO-SYNC 15M"
        sw = od.textlength(sync_txt, font=f_mono_sm)
        od.text((SW - 22 * S - sw, 11.5 * S), sync_txt, font=f_mono_sm, fill=(*em, 255))

        # Bottom live typing command
        if fi < 24:
            nc = int(((fi + 1) / 24.0) * len(cmd))
        elif fi < 36:
            nc = len(cmd)
        else:
            nc = max(0, int(((40 - fi) / 4.0) * len(cmd)))
        typed = cmd[:nc]
        od.text((26 * S, 192 * S), "k4z3x0r@sec-lab", font=f_mono_b, fill=(*cr, 255))
        od.text((146 * S, 192 * S), f"~ $ {typed}", font=f_mono_r, fill=(*ink, 245))
        cur_x = 146 * S + od.textlength(f"~ $ {typed}", font=f_mono_r) + 4 * S
        if math.sin(theta * 3.0) >= -0.2 or fi < 24:
            od.rectangle((cur_x, 193 * S, cur_x + 7 * S, 206 * S), fill=(*cr, 240))

        out = Image.new("RGBA", (SW, SH), (*canvas_rgb, 255))
        out.paste(frame, (0, 0), mask_round)
        ImageDraw.Draw(out, "RGBA").rounded_rectangle(
            (0, 0, SW - 1, SH - 1),
            radius=12 * S,
            outline=hex_rgba(t["border"], 255),
            width=S,
        )
        frames_rgb.append(out.convert("RGB").resize((W, H), Image.Resampling.LANCZOS))

    return save_cinema_gif(
        frames_rgb,
        out_path,
        duration_ms=65,
        colors=96,
        dither=Image.Dither.NONE,
    )


def build_readme_markdown(m: dict[str, Any]) -> str:
    """Generate clean, breathable, auto-updated GitHub README wrapping the 3D Cinema & Terminal GIFs."""
    rows: list[str] = []
    for spec in ARSENAL_SPECS:
        rn = spec["repo"]
        info = m["repo_summary"].get(rn, {})
        stars = info.get("stars", 0)
        forks = info.get("forks", 0)
        rel = info.get("release") or ""
        url = info.get("url") or f"https://github.com/{OWNER}/{rn}"
        rel_badge = f" `{rel}`" if rel else ""
        metrics_txt = f"**★ {stars}** · ⑂ {forks}" if forks > 0 else f"**★ {stars}**"
        rows.append(
            f"| [**{rn}**]({url}){rel_badge}<br><sub>{spec['domain']}</sub> "
            f"| {spec['summary']} "
            f"| {spec['stack']} "
            f"| {metrics_txt} |"
        )

    table_block = "\n".join(rows)
    return f"""<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/cinema-dark.gif" />
    <source media="(prefers-color-scheme: light)" srcset="assets/cinema-light.gif" />
    <img src="assets/cinema-dark.gif" width="100%" alt="Nguyễn Ngọc Anh Tú (k4z3x0r) — Information Security, Reverse Engineering & Network Defense" />
  </picture>
</div>

<br/>

### Selected Security Work

| Project | Scope | Stack | Live |
| :--- | :--- | :--- | :---: |
{table_block}

<br/>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/terminal-dark.gif" />
    <source media="(prefers-color-scheme: light)" srcset="assets/terminal-light.gif" />
    <img src="assets/terminal-dark.gif" width="100%" alt="k4z3x0r — Real-Time Cryptographic Attestation & Security Telemetry Terminal" />
  </picture>
</div>

<br/>

<p align="center">
  <a href="https://nguyenngocanhtu.duckdns.org/"><strong>Portal</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://t.me/NguyenNgocAnhTu"><strong>Telegram</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://www.facebook.com/NguyenNgocAnhTu.VN"><strong>Facebook</strong></a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://www.instagram.com/anhtu_lazy"><strong>Instagram</strong></a>
  <br/>
  <sub>Auto-synced every 15 minutes from live GitHub telemetry · Latest: <code>{m['latest_repo']}@{m['latest_sha']}</code> ({m['latest_push_ict']})</sub>
</p>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Render K4Z3X0R photorealistic 3D Cinema GIFs & live README.")
    parser.add_argument("--force", action="store_true", help="Always rebuild even if telemetry hash is unchanged.")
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

    required = [
        assets / "cinema-dark.gif",
        assets / "cinema-light.gif",
        assets / "terminal-dark.gif",
        assets / "terminal-light.gif",
    ]
    if not args.force and prev_hash == metrics["state_hash"] and all(p.is_file() for p in required):
        print(f"UNCHANGED: Live telemetry hash {metrics['state_hash']} matches; skipping rebuild.")
        return

    sizes: dict[str, int] = {}
    for theme_name in ("dark", "light"):
        c_path = assets / f"cinema-{theme_name}.gif"
        sizes[c_path.name] = render_cinema_hero_gif(theme_name, metrics, c_path)

        t_path = assets / f"terminal-{theme_name}.gif"
        sizes[t_path.name] = render_terminal_gif(theme_name, metrics, t_path)

    (REPO_ROOT / "README.md").write_text(build_readme_markdown(metrics), encoding="utf-8")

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
        f"OK: Generated 4 photorealistic Cinema/Terminal GIFs ({gif_report}) & live README for {OWNER} "
        f"[hash={metrics['state_hash']} · latest={metrics['latest_repo']}@{metrics['latest_sha']}]."
    )


if __name__ == "__main__":
    main()
