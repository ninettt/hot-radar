import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from common import find_cross_words
from store import connect
from topics import load_topics, match_topics

HERE = Path(__file__).resolve().parent
INDEX = HERE / "index.html"
PORT = 8770


def build_payload():
    with connect() as conn:
        snapshot_at = conn.execute("SELECT MAX(snapshot_at) FROM hot_items").fetchone()[0]
        rows = conn.execute(
            "SELECT platform, rank, title, author, tname, heat FROM hot_items WHERE snapshot_at = ? ORDER BY platform, rank",
            (snapshot_at,),
        ).fetchall()

    items = [dict(r) for r in rows]

    topics = []
    for name, hits in match_topics(rows, load_topics()).items():
        hit_dicts = [dict(h) for h in hits]
        platforms = {}
        for h in hit_dicts:
            platforms[h["platform"]] = platforms.get(h["platform"], 0) + 1
        topics.append({
            "name": name,
            "count": len(hit_dicts),
            "cross": len(platforms) >= 2,
            "platforms": platforms,
            "hits": hit_dicts,
        })
    topics.sort(key=lambda t: (-t["count"], t["name"]))

    platform_counts = {}
    for it in items:
        platform_counts[it["platform"]] = platform_counts.get(it["platform"], 0) + 1

    return {
        "snapshot_at": snapshot_at,
        "total": len(items),
        "platform_counts": platform_counts,
        "topics": topics,
        "cross_words": find_cross_words(rows),
        "items": items,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, INDEX.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/board":
            body = json.dumps(build_payload(), ensure_ascii=False).encode("utf-8")
            self._send(200, body, "application/json; charset=utf-8")
        else:
            self.send_error(404)

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"热点雷达看板: http://127.0.0.1:{PORT}")
    print("Ctrl+C 停止")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
        server.server_close()


if __name__ == "__main__":
    main()
