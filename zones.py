"""按分区调 B 站数据 —— zones.py
用法:
  python zones.py                # 看分区表
  python zones.py 游戏            # 该分区排行榜 Top 10
  python zones.py 4               # 用编号也行
  python zones.py 番剧            # 番剧等自动走 PGC 榜
  python zones.py 资讯 --latest   # 分区最新投稿
"""
import sys

import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": "https://www.bilibili.com/",
}

# 主分区：编号 → 名字
ZONES = {
    0: "全站", 1: "动画", 3: "音乐", 4: "游戏", 5: "娱乐", 11: "电视剧",
    13: "番剧", 23: "电影", 36: "知识", 71: "综艺", 119: "鬼畜", 129: "舞蹈",
    155: "时尚", 160: "生活", 167: "国创", 177: "纪录片", 181: "影视",
    188: "科技", 202: "资讯", 211: "美食", 217: "动物圈", 223: "汽车", 234: "运动",
}
NAME_TO_RID = {name: rid for rid, name in ZONES.items()}

# 这 6 个分区走 PGC 榜（season_type: 1番剧 2电影 3纪录片 4国创 5电视剧 7综艺）
PGC_SEASON = {13: 1, 23: 2, 177: 3, 167: 4, 11: 5, 71: 7}

RANK_URL = "https://api.bilibili.com/x/web-interface/ranking/v2"
PGC_URL = "https://api.bilibili.com/pgc/season/rank/list"
NEW_URL = "https://api.bilibili.com/x/web-interface/newlist"


def _get(url, params):
    resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"接口出错: {data.get('code')} {data.get('message')}")
    return data["data"]


def rank(rid, n=10):
    """分区排行榜 Top n —— 返回 [{'title','sub','heat','url'}]"""
    if rid in PGC_SEASON:
        data = _get(PGC_URL, {"season_type": PGC_SEASON[rid], "day": 3})
        return [{
            "title": it["title"],
            "sub": it.get("desc", ""),
            "heat": (it.get("stat") or {}).get("view", 0),
            "url": it.get("url", ""),
        } for it in data["list"][:n]]
    data = _get(RANK_URL, {"rid": rid, "type": "all"})
    return [{
        "title": it["title"],
        "sub": it["owner"]["name"],
        "heat": it["stat"]["view"],
        "url": f"https://www.bilibili.com/video/{it['bvid']}",
    } for it in data["list"][:n]]


def latest(rid, n=10):
    """分区最新投稿 Top n —— 返回 [{'title','sub','heat','url'}]"""
    data = _get(NEW_URL, {"rid": rid, "pn": 1, "ps": n, "type": 0})
    return [{
        "title": it["title"],
        "sub": it["owner"]["name"],
        "heat": it["stat"]["view"],
        "url": f"https://www.bilibili.com/video/{it['bvid']}",
    } for it in data["archives"][:n]]


def fmt_heat(n):
    if n >= 100_000_000:
        return f"{n / 100_000_000:.1f}亿"
    if n >= 10_000:
        return f"{n / 10_000:.1f}万"
    return str(n)


def show(rows):
    for i, r in enumerate(rows, 1):
        print(f"{i:>2}. {r['title']}  —— {r['sub']} · {fmt_heat(r['heat'])}")


def main():
    args = sys.argv[1:]
    if not args:
        for rid, name in ZONES.items():
            print(f"{rid:>3}  {name}")
        return

    latest_mode = "--latest" in args
    args = [a for a in args if a != "--latest"]

    for arg in args:
        rid = int(arg) if arg.isdigit() else NAME_TO_RID.get(arg)
        if rid is None:
            print(f"不认识的分区: {arg}")
            continue
        name = ZONES[rid]
        try:
            rows = latest(rid) if latest_mode else rank(rid)
        except RuntimeError as e:
            print(f"=== {name} === {e}")
            continue
        print(f"=== {name} {'（最新投稿）' if latest_mode else '排行榜'} Top {len(rows)} ===")
        show(rows)
        print()


if __name__ == "__main__":
    main()
