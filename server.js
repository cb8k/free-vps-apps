// vps-status — tiny status board, Node stdlib only, zero dependencies.
// Serves a static dashboard + JSON health/status endpoints.
// Listens on 0.0.0.0:$PORT (Cloady defaults to 3000).
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const PORT = Number(process.env.PORT || 3000);
const HOST = '0.0.0.0';
const STARTED_AT = new Date();
const INDEX = fs.readFileSync(path.join(__dirname, 'public', 'index.html'));

// Status snapshot, verified 2026-12-22 during claiming. Update this object
// (and the HTML) when the keepalive patrol reports a change.
const STATUS = {
  updated: '2026-12-22',
  services: [
    {
      name: 'Weeny',
      state: '排队中',
      detail: '账号已建 (kinggoer@gmail.com)。无卡免费服务器目前不可用，排队位置 #3490，等待重新开放。',
    },
    {
      name: 'Cloady（本服务）',
      state: '运行中',
      detail: 'Free 套餐，工作区 workspace-j4hqag，区域 JPN1。0.5 vCPU / 1 GB 内存 / 5 GB 磁盘 / 每月 10 GB 流量。7 天无访问会暂停。',
    },
    {
      name: 'Altare',
      state: '已开通',
      detail: 'Always Free，Default team。4 GiB 内存 / 125% CPU / 15 GiB 磁盘 / 1 个服务器槽位。无卡、无 Discord 绑定。',
    },
  ],
  watch: [
    { item: 'Qoder×Flova 200 积分', due: '2026-12-22 23:59 到期' },
    { item: 'Inception 100M tokens', due: '2026-12-28 关停' },
    { item: 'Twilio 参赛 promo 码安全线', due: '2026-12-22' },
    { item: '免费 VPS 保活巡查', due: '每 6 天一次，下次 2026-12-28' },
  ],
};

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  if (url.pathname === '/health') {
    res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({
      status: 'ok',
      service: 'vps-status',
      uptime_seconds: Math.floor((Date.now() - STARTED_AT.getTime()) / 1000),
      time: new Date().toISOString(),
    }));
    return;
  }
  if (url.pathname === '/api/status') {
    res.writeHead(200, { 'content-type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify(STATUS));
    return;
  }
  res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
  res.end(INDEX);
});

server.listen(PORT, HOST, () => {
  console.log(`vps-status listening on ${HOST}:${PORT}`);
});
