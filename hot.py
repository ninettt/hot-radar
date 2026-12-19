import html
import json
import re
from pathlib import Path

import requests

UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    )
}

# B 站登录凭据（搜索接口要用；这是之前抓评论时存的，放在用户目录下，不进仓库）
CRED_FILE = Path.home() / ".dsh" / "bili-duty" / "bili_credential.json"


def _bili_cookies():
    try:
        cred = json.loads(CRED_FILE.read_text(encoding="utf-8"))
        return {
            "SESSDATA": cred["sessdata"],
            "bili_jct": cred["bili_jct"],
            "buvid3": cred["buvid3"],
            "DedeUserID": cred["dedeuserid"],
        }
    except Exception:
        return None


def _get_json(url, params=None, referer=None, cookies=None):
    headers = dict(UA)
    if referer:
        headers["Referer"] = referer
    resp = requests.get(url, params=params, headers=headers, cookies=cookies, timeout=10)
    if resp.status_code != 200:
        raise RuntimeError(f"接口返回 {resp.status_code}: {url}")
    data = resp.json()
    if data.get("code", 0) != 0:
        raise RuntimeError(f"接口返回错误 {data.get('code')}: {data.get('message')}")
    return data


def _clean_title(title):
    """搜索结果的标题里有 <em class="keyword"> 高亮标签，去掉"""
    return html.unescape(re.sub(r"<[^>]+>", "", title))


AI_KEYWORDS = [
    "AI", "人工智能", "大模型", "LLM", "GPT", "Agent", "智能体", "机器学习", "深度学习",
    "OpenAI", "Claude", "DeepSeek", "Gemini", "豆包", "通义", "文心", "Copilot", "Cursor",
    "Codex", "AIGC", "生成式", "提示词", "Skill",
]


def fetch_bilibili(count=30):
    """B站综合热门（全站）"""
    data = _get_json(
        "https://api.bilibili.com/x/web-interface/popular",
        params={"pn": 1, "ps": count},
    )
    out = []
    for i, item in enumerate(data["data"]["list"][:count], 1):
        out.append({
            "platform": "bilibili",
            "key": item["bvid"],
            "title": item["title"],
            "author": item["owner"]["name"],
            "rank": i,
            "heat": item["stat"]["view"],
            "like_count": item["stat"]["like"],
            "favorite": item["stat"]["favorite"],
            "danmaku": item["stat"]["danmaku"],
            "tname": item["tname"],
            "pubdate": item["pubdate"],
        })
    return out


def fetch_anime(count=30):
    """二次元：B站动画区排行榜（rid=1）"""
    data = _get_json(
        "https://api.bilibili.com/x/web-interface/ranking/v2",
        params={"rid": 1, "type": "all"},
        referer="https://www.bilibili.com/",
    )
    out = []
    for i, item in enumerate((data["data"].get("list") or [])[:count], 1):
        out.append({
            "platform": "anime",
            "key": item["bvid"],
            "title": item["title"],
            "author": item["owner"]["name"],
            "rank": i,
            "heat": item["stat"]["view"],
            "like_count": item["stat"]["like"],
            "favorite": item["stat"]["favorite"],
            "danmaku": item["stat"]["danmaku"],
            "tname": item.get("tname"),
            "pubdate": item.get("pubdate"),
        })
    return out


def fetch_ai(count=30):
    """AI：B站没有官方 AI 分区 → 用搜索接口搜「AI」，综合排序取前 count 条"""
    data = _get_json(
        "https://api.bilibili.com/x/web-interface/search/type",
        params={
            "search_type": "video",
            "keyword": "AI",
            "order": "totalrank",
            "page": 1,
            "page_size": 50,
        },
        referer="https://search.bilibili.com/",
        cookies=_bili_cookies(),
    )
    items = []
    for it in (data["data"].get("result") or []):
        if not it.get("bvid"):
            continue
        title = _clean_title(it["title"])
        # 搜索也会把「描述/标签里带 AI」的搜出来，只留标题里真的带 AI 关键词的
        if not any(k.lower() in title.lower() for k in AI_KEYWORDS):
            continue
        items.append((it, title))
        if len(items) >= count:
            break
    out = []
    for i, (item, title) in enumerate(items, 1):
        out.append({
            "platform": "ai",
            "key": item["bvid"],
            "title": title,
            "author": item.get("author"),
            "rank": i,
            "heat": item.get("play"),
            "like_count": item.get("like"),
            "favorite": item.get("favorites"),
            "danmaku": item.get("video_review"),
            "tname": item.get("typename"),
            "pubdate": item.get("pubdate"),
        })
    return out


if __name__ == "__main__":
    for fetch in (fetch_bilibili, fetch_anime, fetch_ai):
        items = fetch(3)
        print(f"== {items[0]['platform']} ({len(items)} 条) ==")
        for it in items:
            print(f"  #{it['rank']} {it['title']}  (热度 {it['heat']})")
