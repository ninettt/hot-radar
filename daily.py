import subprocess
import sys
from datetime import datetime
from pathlib import Path

from hot import fetch_bilibili, fetch_anime, fetch_ai
from store import init_db, save_items, count_items

HERE = Path(__file__).resolve().parent
LOG_DIR = HERE / "logs"
LOG_DIR.mkdir(exist_ok=True)

FETCHERS = [fetch_bilibili, fetch_anime, fetch_ai]
COUNT = 30


def publish_site(log, snapshot_at):
    """导出 docs/ 静态站，并推到 GitHub Pages（没变化就不提交）"""
    r = subprocess.run(
        [sys.executable, str(HERE / "publish.py")],
        cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode != 0:
        log(f"!! publish 失败: {(r.stderr or r.stdout).strip()[:300]}")
        return
    log((r.stdout.strip().splitlines() or ["publish 完成"])[0])

    status = subprocess.run(
        ["git", "status", "--porcelain", "docs"],
        cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if not (status.stdout or "").strip():
        log("docs 无变化，不提交")
        return

    steps = [
        ["git", "add", "docs"],
        ["git", "commit", "-m", f"data: update snapshot {snapshot_at}"],
        ["git", "push", "origin", "main"],
    ]
    for args in steps:
        r = subprocess.run(
            args, cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if r.returncode != 0:
            log(f"!! git {' '.join(args[:2])} 失败: {(r.stderr or r.stdout).strip()[:300]}")
            return
    log("已推送 GitHub Pages")


def main():
    now = datetime.now()
    log_path = LOG_DIR / f"{now:%Y-%m-%d}.log"
    snapshot_at = now.strftime("%Y-%m-%d %H:00")

    def log(msg):
        line = f"[{datetime.now():%H:%M:%S}] {msg}"
        try:
            print(line)
        except Exception:
            pass
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    log(f"=== 热点雷达开始 | 快照 {snapshot_at} ===")
    init_db()
    failed = []
    total_items = 0
    total_added = 0

    for fetch in FETCHERS:
        try:
            items = fetch(COUNT)
            added = save_items(items, snapshot_at)
        except Exception as e:
            failed.append(fetch.__name__)
            log(f"!! {fetch.__name__} 失败: {e}")
            continue
        total_items += len(items)
        total_added += added
        log(f"{fetch.__name__:16}: 抓取 {len(items)} 条, 新增 {added} 条")

    log(
        f"快照 {snapshot_at}: 抓取 {total_items} 条, 新增 {total_added} 条, "
        f"跳过 {total_items - total_added} 条 | 库里共 {count_items()} 条"
    )

    if failed:
        log(f"!! 失败平台: {', '.join(failed)} -> 退出码 1")
        sys.exit(1)

    publish_site(log, snapshot_at)
    log("OK -> 退出码 0")


if __name__ == "__main__":
    main()
