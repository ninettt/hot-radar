from datetime import datetime

from hot import fetch_bilibili, fetch_anime, fetch_ai
from store import init_db, save_items, count_items

FETCHERS = [fetch_bilibili, fetch_anime, fetch_ai]
COUNT = 30

snapshot_at = datetime.now().strftime("%Y-%m-%d %H:00")
init_db()

total_items = 0
total_added = 0
for fetch in FETCHERS:
    try:
        items = fetch(COUNT)
        added = save_items(items, snapshot_at)
    except Exception as e:
        print(f"!! {fetch.__name__} 失败: {e}")
        continue
    total_items += len(items)
    total_added += added
    print(f"{fetch.__name__:16}: 抓取 {len(items)} 条，新增 {added} 条")

print(f"\n快照 {snapshot_at}：共 {total_items} 条，新增 {total_added} 条，跳过 {total_items - total_added} 条")
print(f"库里共有 {count_items()} 条")
