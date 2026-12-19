"""把看板导出成静态网站（docs/），可以直接丢给 GitHub Pages / 任何静态托管
用法: python publish.py
生成: docs/index.html  docs/data.json
"""
import json
from pathlib import Path

from web import build_payload

HERE = Path(__file__).resolve().parent
DIST = HERE / "docs"
KEEP = ("snapshot_at", "total", "platform_counts", "items")


def main():
    DIST.mkdir(exist_ok=True)

    # 跟 /api/board 一样的结构，只是砍掉页面已经不用的话题/共词
    payload = build_payload()
    data = {k: payload[k] for k in KEEP}

    text = json.dumps(data, ensure_ascii=False)
    (DIST / "data.json").write_text(text, encoding="utf-8")

    # 页面里 fetch("/api/board") 改成 fetch("data.json")，就不再需要 web.py 了
    html = (HERE / "index.html").read_text(encoding="utf-8")
    html = html.replace('fetch("/api/board")', 'fetch("data.json")')
    (DIST / "index.html").write_text(html, encoding="utf-8")

    print(f"已导出 docs/：快照 {data['snapshot_at']}，共 {data['total']} 条")
    print(f"  docs/index.html（{len(html)} 字）")
    print(f"  docs/data.json（{len(text)} 字）")


if __name__ == "__main__":
    main()
