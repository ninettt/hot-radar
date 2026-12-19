import json
from pathlib import Path

from store import connect

HERE = Path(__file__).resolve().parent
TOPICS_FILE = HERE / "topics.json"


def load_topics():
    with open(TOPICS_FILE, encoding="utf-8") as f:
        return json.load(f)


def match_topics(rows, topics):
    """给每条标题找它属于哪些话题（关键词出现在标题或子分区名里就算）"""
    result = {}
    for t in topics:
        hits = []
        for r in rows:
            text = (r["title"] + " " + (r["tname"] or "")).lower()
            if any(k.lower() in text for k in t["keywords"]):
                hits.append(r)
        result[t["name"]] = hits
    return result


def main():
    topics = load_topics()
    with connect() as conn:
        snapshot_at = conn.execute("SELECT MAX(snapshot_at) FROM hot_items").fetchone()[0]
        rows = conn.execute(
            "SELECT platform, rank, title, tname, heat FROM hot_items WHERE snapshot_at = ? ORDER BY platform, rank",
            (snapshot_at,),
        ).fetchall()

    matches = match_topics(rows, topics)
    order = sorted(matches.items(), key=lambda kv: -len(kv[1]))

    print(f"最新快照: {snapshot_at}（{len(rows)} 条）\n")
    for name, hits in order:
        platforms = {}
        for r in hits:
            platforms[r["platform"]] = platforms.get(r["platform"], 0) + 1
        star = "★ 跨平台  " if len(platforms) >= 2 else ""
        plat_str = " ".join(f"{p}×{n}" for p, n in sorted(platforms.items())) or "—"
        print(f"== {name} ==  {len(hits)} 条 | {star}{plat_str}")
        for r in hits:
            print(f"   [{r['platform']} #{r['rank']}] {r['title']}  (热度 {r['heat']})")
        print()


if __name__ == "__main__":
    main()
