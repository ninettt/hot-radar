from store import connect

with connect() as conn:
    latest = conn.execute("SELECT MAX(snapshot_at) FROM hot_items").fetchone()[0]
    rows = conn.execute(
        """
        SELECT platform, rank, title, heat
        FROM hot_items
        WHERE snapshot_at = ?
        ORDER BY platform, rank
        """,
        (latest,),
    ).fetchall()

print(f"最新快照: {latest}（共 {len(rows)} 条）")
current = None
for r in rows:
    if r["platform"] != current:
        current = r["platform"]
        print(f"\n== {current} ==")
    if r["rank"] <= 5:
        print(f"  #{r['rank']} {r['title']}  (热度 {r['heat']})")
