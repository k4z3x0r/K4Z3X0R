"""Tổng hợp số liệu công khai. Chỉ ghi khi đã đọc đủ sáu kho."""
import android
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / ".github/dashboard/history.json"
REPOS = {
    "kazexor-patches": "Android",
    "NguyenNgocAnhTu": "iOS",
    "GDrive_Turbo_Copy": "GDrive",
    "VMware-Workstation-Pro-For-broadcom": "VMware",
    "bypass-webfilm": "WebFilm",
    "K4Z3X0R": "Hồ sơ",
}
START = "<!-- dashboard:start -->"
END = "<!-- dashboard:end -->"
TZ = timezone(timedelta(hours=7))


def api(path):
    for attempt in range(3):
        result = subprocess.run(["gh", "api", path], capture_output=True, timeout=90)
        if not result.returncode:
            return json.loads(result.stdout)
        if attempt < 2:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"Không đọc được {path}: {result.stderr.decode(errors='replace')[:200]}")


def pages(path):
    for page in range(1, 101):
        items = api(f"{path}?per_page=100&page={page}")
        yield from items
        if len(items) < 100:
            return
    raise ValueError("Vượt giới hạn phân trang")


def releases(items):
    stable = preview = None
    downloads = 0
    public = (x for x in items if not x["draft"] and x["published_at"])
    for item in sorted(public, key=lambda x: x["published_at"], reverse=True):
        if item["prerelease"]:
            if stable is None:
                preview = preview or item["tag_name"]
        else:
            stable = stable or item["tag_name"]
        downloads += sum(asset["download_count"] for asset in item["assets"])
    return stable, preview, downloads


def failed_jobs(runs):
    seen = set()
    for job in runs:
        if job["workflow_id"] in seen or job["conclusion"] in (None, "skipped", "cancelled"):
            continue
        seen.add(job["workflow_id"])
        if job["conclusion"] in ("failure", "timed_out", "action_required"):
            yield job


def pr_codeql(base, name, number):
    # Lấy SHA trực tiếp từ PR để tránh dùng kết quả của lần đẩy trước.
    pr = api(f"{base}/pulls/{number}")
    sha = pr["head"]["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("SHA của PR không hợp lệ")
    checks = api(f"{base}/commits/{sha}/check-runs?check_name=CodeQL&per_page=100")["check_runs"]
    candidates = [c for c in checks if c["name"] == "CodeQL" and
                  (c.get("app") or {}).get("slug") == "github-advanced-security"]
    matched = [c for c in candidates if any(p["number"] == number for p in c.get("pull_requests") or [])]
    eligible = matched or [c for c in candidates if not c.get("pull_requests")]
    check = max(eligible, key=lambda row: row["id"], default=None)
    if check is None or check.get("conclusion") == "skipped":
        # Hai kho có CodeQL chạy cho PR. Commit xuất bản tự động có thể bỏ qua CI.
        if name not in {"kazexor-patches", "GDrive_Turbo_Copy"}:
            return None
        url = f"https://github.com/k4z3x0r/{name}/pull/{number}/checks"
        return f"[{REPOS[name]} · PR #{number} · CodeQL chưa có kết quả · {sha[:8]}]({url})"
    state = check.get("conclusion")
    if state == "success":
        return None
    count = check["output"].get("annotations_count", 0)
    if state == "failure":
        label = f"{count} cảnh báo" if count else "không đạt"
    elif state in ("cancelled", "timed_out", "action_required"):
        label = "chưa hoàn tất"
    elif not state or state == "neutral":
        label = "chưa có kết luận"
    else:
        label = "cần xem lại"
    url = f"https://github.com/k4z3x0r/{name}/runs/{check['id']}"
    return f"[{REPOS[name]} · PR #{number} · CodeQL {label} · {sha[:8]}]({url})"


def get_repo(name):
    base = f"repos/k4z3x0r/{name}"
    info = api(base)
    branch = info["default_branch"]
    workflow = "validate-profile.yml" if name == "K4Z3X0R" else "ci.yml"
    checks = api(f"{base}/actions/workflows/{workflow}/runs?branch={branch}&per_page=1")["workflow_runs"]
    run = checks[0] if checks else {}
    published = [item for item in pages(base + "/releases") if not item["draft"] and item["published_at"]]
    stable, preview, downloads = releases(published)
    latest = sorted(((item["published_at"], item["tag_name"], item["prerelease"]) for item in published),
                    reverse=True)[:3]
    alerts = []
    pulls = issues = bugs = 0
    for item in pages(base + "/issues"):
        if "pull_request" in item:
            pulls += 1
            number = int(item["number"])
            try:
                alert = pr_codeql(base, name, number)
            except (RuntimeError, KeyError, ValueError, subprocess.TimeoutExpired):
                alert = f"[{REPOS[name]} · PR #{number} · không đọc được CodeQL]({info['html_url']}/pull/{number}/checks)"
            if alert:
                alerts.append(alert)
        else:
            issues += 1
            bugs += any(label["name"].casefold() == "bug" for label in item.get("labels", []))
    failures = 0
    branches = [branch, "dev"] if name == "kazexor-patches" else [branch]
    for ref in branches:
        recent = api(f"{base}/actions/runs?branch={ref}&per_page=100")["workflow_runs"]
        for job in failed_jobs(recent):
            failures += 1
            alerts.append(f"[{REPOS[name]} · {ref} · {job['name']}]({job['html_url']})")
    if name == "kazexor-patches":
        for ref, tag in ((branch, stable), ("dev", preview)):
            if ref == "dev" and not tag:
                continue
            try:
                android.verify(api, ref, tag)
            except (ValueError, RuntimeError, KeyError, IndexError, OSError, subprocess.SubprocessError) as exc:
                print(f"::warning::Chưa xác minh được gói {ref}: {exc}")
                alerts.append(f"[Android · chưa xác minh được gói {ref}]({info['html_url']}/actions/workflows/release.yml)")
    return dict(name=name, url=info["html_url"], issues=issues, pulls=pulls, bugs=bugs,
                failures=failures, latest=latest,
                stable=stable, preview=preview, stars=info["stargazers_count"], downloads=downloads,
                date=info["pushed_at"], status=run.get("conclusion") or run.get("status"),
                ci=run.get("html_url", info["html_url"] + "/actions"), alerts=alerts)


def tag_link(url, tag):
    if not tag:
        return "—"
    label = re.sub(r"[^a-zA-Z0-9_.+-]", "", tag)
    return f"[{label}]({url}/releases/tag/{quote(tag, safe='')})"


def sparkline(values):
    if len(values) < 2:
        return ""
    low, high = min(values), max(values)
    if high == low:
        return "▄" * len(values)
    return "".join("▁▂▃▄▅▆▇█"[round(7 * (value - low) / (high - low))] for value in values)


def trends(rows, history, stamp):
    names = {row["name"] for row in rows}
    days = sorted(day for day, snapshot in history.items() if day <= stamp and names <= snapshot.keys())[-14:]
    if len(days) < 2:
        return []
    result = ["", f"**Tăng trưởng qua {len(days)} lần ghi nhận từ {days[0]} đến {days[-1]}**", ""]
    for i, title in enumerate(("Sao", "Lượt tải")):
        values = [sum(history[day][name][i] for name in names) for day in days]
        result.append(f"- {title} `{sparkline(values)}` {values[0]:,} → {values[-1]:,} ({values[-1]-values[0]:+,})")
    return result


def section(rows, history, now):
    stamp = now.strftime("%Y-%m-%d")
    previous = max((key for key in history if key < stamp), default=None)
    history[stamp] = {row["name"]: [row["stars"], row["downloads"], row["issues"], row["pulls"],
                                      row.get("bugs", 0), row.get("failures", 0)] for row in rows}
    stars = sum(row["stars"] for row in rows)
    downloads = sum(row["downloads"] for row in rows)
    lines = [START, "## Tình trạng dự án", "",
             f"Cập nhật lúc {now:%H:%M ngày %d/%m/%Y} (UTC+7) · [Lịch sử kiểm tra](https://github.com/k4z3x0r/K4Z3X0R/actions/workflows/dashboard.yml)", "",
             f"**{stars:,} sao** · **{downloads:,} lượt tải** trên {len(rows)} kho", "",
             "| Dự án | CI | Ổn định | Thử nghiệm | Vấn đề | PR | Sao | Lượt tải | Đẩy mã |",
             "| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |"]
    alerts = []
    for row in rows:
        name, url = row["name"], row["url"]
        status = {"success": "✅ Đạt", "failure": "❌ Lỗi", "in_progress": "⏳ Đang chạy",
                  "queued": "Chờ", "cancelled": "Đã hủy", "timed_out": "Quá hạn"}.get(row["status"], "Kiểm tra")
        metrics = []
        for index, field in enumerate(("stars", "downloads")):
            value = row[field]
            old = history.get(previous, {}).get(name)
            change = value - old[index] if old else 0
            metrics.append(f"{value:,}" + (f" ({change:+,})" if change else ""))
        pushed = datetime.fromisoformat(row["date"].replace("Z", "+00:00")).astimezone(TZ)
        lines.append(f"| [{REPOS[name]}]({url}) | [{status}]({row['ci']}) | {tag_link(url, row['stable'])} "
                     f"| {tag_link(url, row['preview'])} | [{row['issues']}]({url}/issues) "
                     f"| [{row['pulls']}]({url}/pulls) | {metrics[0]} | {metrics[1]} | {pushed:%d/%m} |")
        alerts.extend(row["alerts"])
    lines += ["", "CI hiển thị lần chạy gần nhất trên nhánh chính. Chỉ hiện bản thử nghiệm phát hành sau bản ổn định. Lượt tải tính theo tệp đính kèm các bản phát hành công khai."]
    if previous:
        lines.append(f"Số trong ngoặc là thay đổi so với {previous}.")
    else:
        lines.append("Thay đổi về sao và lượt tải sẽ hiển thị từ lần ghi nhận ngày kế tiếp.")
    bugs = sum(row.get("bugs", 0) for row in rows)
    failures = sum(row.get("failures", 0) for row in rows)
    lines += ["", f"**{bugs} vấn đề đang mở có nhãn `bug`** · {sum(row['pulls'] for row in rows)} PR đang mở · "
              f"{failures} lượt kiểm tra thất bại ở lần có kết luận gần nhất theo quy trình và nhánh."]
    lines += trends(rows, history, stamp)
    recent = sorted(((date, row["name"], tag, preview, row["url"]) for row in rows
                     for date, tag, preview in row.get("latest", [])), reverse=True)[:6]
    if recent:
        lines += ["", "**Các bản phát hành gần đây**", ""]
        for date, name, tag, preview, url in recent:
            local = datetime.fromisoformat(date.replace("Z", "+00:00")).astimezone(TZ)
            channel = "thử nghiệm" if preview else "ổn định"
            lines.append(f"- {local:%d/%m/%Y} · {REPOS[name]} · {tag_link(url, tag)} · {channel}")
    if alerts:
        lines += ["", "**Cần kiểm tra**", ""] + ["- " + alert for alert in alerts]
    return "\n".join(lines + [END])


def replace_block(text, block):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(END) < text.index(START):
        raise ValueError("Thiếu hoặc trùng mốc bảng trong STATUS.md")
    return text.split(START)[0] + block + text.split(END)[1]


SUMMARY_START = "<!-- featured:start -->"
SUMMARY_END = "<!-- featured:end -->"
WORKFLOW = "https://github.com/k4z3x0r/K4Z3X0R/actions/workflows/dashboard.yml"


def featured(rows, now):
    by_name = {row["name"]: row for row in rows}
    if set(by_name) != set(REPOS) or len(rows) != len(REPOS):
        raise ValueError("Thiếu hoặc trùng dữ liệu kho công khai")
    android_row = by_name["kazexor-patches"]
    ios_row = by_name["NguyenNgocAnhTu"]
    lines = [
        SUMMARY_START,
        f"**Android** · Ổn định {tag_link(android_row['url'], android_row['stable'])}"
        + (f" · Thử nghiệm {tag_link(android_row['url'], android_row['preview'])}"
           if android_row["preview"] else ""),
        "",
        f"**iOS** · Ổn định {tag_link(ios_row['url'], ios_row['stable'])}"
        + (f" · Thử nghiệm {tag_link(ios_row['url'], ios_row['preview'])}"
           if ios_row["preview"] else ""),
        "",
        f"Đồng bộ lúc **{now:%H:%M · %d/%m/%Y}** (UTC+7) · [Lịch sử tự cập nhật]({WORKFLOW})",
        SUMMARY_END,
    ]
    return "\n".join(lines)


def update_documents(readme, status, rows, history, now):
    for text, start, end in ((readme, SUMMARY_START, SUMMARY_END), (status, START, END)):
        if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
            raise ValueError("Thiếu, trùng hoặc đảo thứ tự mốc cập nhật")
    if START in readme or END in readme or SUMMARY_START in status or SUMMARY_END in status:
        raise ValueError("Mốc tự cập nhật nằm sai tệp")
    summary = featured(rows, now)
    updated = readme.split(SUMMARY_START)[0] + summary + readme.split(SUMMARY_END)[1]
    return updated, replace_block(status, section(rows, history, now))


def same_snapshot(before, after):
    # Lịch chạy vẫn có trong Actions. Không ghi commit chỉ để đổi giờ.
    def without_clock(text):
        return re.sub(r"(?m)^(Đồng bộ lúc [*][*]|Cập nhật lúc )\d{2}:\d{2}", r"\1", text)
    return without_clock(before) == without_clock(after)


def main():
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(get_repo, REPOS))
    readme = ROOT / "README.md"
    history = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    status = ROOT / "STATUS.md"
    original = readme.read_text(encoding="utf-8")
    report = status.read_text(encoding="utf-8")
    text, updated = update_documents(original, report, rows, history, datetime.now(TZ))
    if (os.environ.get("GITHUB_EVENT_NAME") == "schedule" and
            same_snapshot(original, text) and same_snapshot(report, updated)):
        text, updated = original, report
    history = {key: history[key] for key in sorted(history)[-91:]}
    STATE.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8", newline="\n")
    readme.write_text(text, encoding="utf-8", newline="\n")
    status.write_text(updated, encoding="utf-8", newline="\n")
    print(text.split(SUMMARY_START)[1].split(SUMMARY_END)[0])


if __name__ == "__main__":
    main()
