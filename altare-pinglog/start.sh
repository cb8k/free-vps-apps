#!/bin/bash
# start.sh — Altare 沙箱恢复脚本（无 systemd，进程挂了不会自动重启）。
# 用法：把 Startup 启动命令设为 `bash start.sh`。
# 作用：跑 app.py，崩了就等 5 秒再拉起来，一直循环。
cd "$(dirname "$0")"
while true; do
  echo "[start.sh] starting pinglog at $(date -u +%FT%TZ)" >&2
  python3 app.py
  echo "[start.sh] pinglog exited, restarting in 5s..." >&2
  sleep 5
done
