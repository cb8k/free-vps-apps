# pinglog — tiny ping/uptime logger for the Altare Always Free sandbox.
# Python stdlib only, no third-party dependencies.
# Routes:
#   GET /        dashboard page (uptime, ping count, recent pings, ping form)
#   GET /ping    record a ping (optional ?from=label), returns JSON
#   GET /health  {"status": "ok", ...}
#   GET /log     recent pings as JSON
# Pings are appended to pings.jsonl next to this file (survives restarts,
# lost only if the server disk is wiped).
# Listens on 0.0.0.0:$PORT (Altare allocates the port; default 8080).
import json
import os
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", "8080"))
HOST = "0.0.0.0"
STARTED_AT = time.time()
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pings.jsonl")
MAX_SHOWN = 50


def read_pings(limit=MAX_SHOWN):
    if not os.path.exists(LOG_FILE):
        return []
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.read().strip().splitlines()
    except OSError:
        return []
    out = []
    for line in lines[-limit:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return list(reversed(out))


def record_ping(source):
    entry = {
        "time": datetime.now(timezone.utc).isoformat(),
        "from": source or "anonymous",
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


PAGE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="only light">
<title>pinglog · Altare 沙箱</title>
<style>
  * { box-sizing: border-box; }
  html, body { background: #fdf6ec; color: #2b2118; }
  body { font-family: system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; margin: 0; padding: 24px 16px 48px; }
  .wrap { max-width: 640px; margin: 0 auto; }
  h1 { font-size: 24px; margin: 0 0 4px; }
  .sub { color: #7a6a58; font-size: 14px; margin: 0 0 20px; }
  .card { background: #fffdf8; border: 1px solid #e8dcc8; border-radius: 14px; padding: 16px 18px; margin: 12px 0; }
  .card p { margin: 4px 0; font-size: 14px; line-height: 1.7; color: #4a3d2f; }
  .big { font-size: 34px; font-weight: 800; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  td { padding: 5px 4px; border-bottom: 1px solid #f0e6d2; color: #4a3d2f; }
  .foot { margin-top: 24px; font-size: 12px; color: #9a8a76; }
  a { color: #145e8a; }
  input, button { font-size: 14px; padding: 7px 10px; border-radius: 8px; border: 1px solid #d8cbb2; }
  button { background: #145e8a; color: #fff; border: none; cursor: pointer; }
</style>
</head>
<body>
<div class="wrap">
  <h1>📡 pinglog</h1>
  <p class="sub">Altare Always Free 沙箱上的小工具：记录每一次 ping，顺带看服务活了多久。Python 标准库，无任何第三方依赖。</p>
  <div class="card">
    <p>已运行 <span class="big">{uptime}</span></p>
    <p>累计 ping：<b>{count}</b> 次 · 最近一次：{last}</p>
    <form action="/ping" method="get">
      <input name="from" placeholder="来源，比如 cloady-keepalive" size="28">
      <button type="submit">Ping 一下</button>
    </form>
  </div>
  <div class="card">
    <p><b>最近的 ping</b></p>
    {rows}
  </div>
  <p class="foot">接口：<a href="/health">/health</a> · <a href="/ping">/ping</a> · <a href="/log">/log</a> · 数据存在 pings.jsonl，重启不丢；磁盘清空才丢。</p>
</div>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._json(200, {
                "status": "ok",
                "service": "pinglog",
                "uptime_seconds": int(time.time() - STARTED_AT),
                "time": datetime.now(timezone.utc).isoformat(),
            })
        elif parsed.path == "/ping":
            source = parse_qs(parsed.query).get("from", [""])[0][:80]
            entry = record_ping(source)
            self._json(200, {"status": "ok", "recorded": entry, "total": len(read_pings(100000))})
        elif parsed.path == "/log":
            self._json(200, {"pings": read_pings()})
        elif parsed.path in ("/", "/index.html"):
            pings = read_pings()
            uptime = int(time.time() - STARTED_AT)
            h, rem = divmod(uptime, 3600)
            m, s = divmod(rem, 60)
            if pings:
                rows = "<table>" + "".join(
                    f"<tr><td>{p['time']}</td><td>{p['from']}</td></tr>" for p in pings
                ) + "</table>"
                last = pings[0]["time"]
            else:
                rows = "<p>还没有 ping，点上面按钮试一次。</p>"
                last = "—"
            html = (PAGE.replace("{uptime}", f"{h}小时 {m}分 {s}秒")
                        .replace("{count}", str(len(read_pings(100000))))
                        .replace("{last}", last)
                        .replace("{rows}", rows))
            self._send(200, html, "text/html; charset=utf-8")
        else:
            self._json(404, {"status": "error", "error": "not found"})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"pinglog listening on {HOST}:{PORT}", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
