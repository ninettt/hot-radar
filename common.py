from collections import defaultdict

import jieba

from store import connect

STOP = set("的了在是我有和就不人都一一个上也很到说要去你会着没看这那。！？，：、“”《》【】·…—|/\\-+ *")
STOP |= set("一个 什么 就是 我们 你们 他们 知道 完整版 小时 第一季 经历 视频 角色 首发 VS vs 一下 这个 那个 可以 怎么 为什么 如何 时候 今天 自己 开始 全部 真的 东西 地方 感觉 一起 出来 这里 那里 这样 那样 哈哈".split())


def find_cross_words(rows):
    """找出出现在 >=2 个分区的字面共词（同一件事的线索）"""
    words = defaultdict(set)
    for r in rows:
        for w in jieba.cut(r["title"]):
            w = w.strip()
            if len(w) < 2 or w in STOP or w.isdigit():
                continue
            words[w].add(r["platform"])

    result = []
    for w, plats in sorted(words.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(plats) < 2:
            continue
        hits = [dict(r) for r in rows if w in r["title"]]
        result.append({"word": w, "platforms": sorted(plats), "hits": hits})
    return result


def main():
    with connect() as conn:
        snapshot_at = conn.execute("SELECT MAX(snapshot_at) FROM hot_items").fetchone()[0]
        rows = conn.execute(
            "SELECT platform, rank, title FROM hot_items WHERE snapshot_at = ?",
            (snapshot_at,),
        ).fetchall()

    print(f"最新快照: {snapshot_at}  |  自动发现的跨分区共词（≥2 个分区）\n")
    for c in find_cross_words(rows):
        print(f"{c['word']}  ({' / '.join(c['platforms'])})")
        for r in c["hits"]:
            print(f"    [{r['platform']}#{r['rank']}] {r['title']}")
        print()


if __name__ == "__main__":
    main()
