// ============================================================
// 6-C Okul Günü — Çok Oyunculu Sunucu
// ------------------------------------------------------------
// Ayni linkten giren oyuncular ayni 3D okulda birbirini gorur,
// birlikte dolasir ve canli sohbet eder.
//
// Calistirma:  node multiplayer-server.js   (varsayilan port 8080)
// Arkadaslarin oyunu acmak icin ayni baglantiyi (linki) kullanmali.
// Bagimlilik yok: sadece Node.js yerlesik modulleri kullanilir.
// ============================================================
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PORT = process.env.PORT || 8080;
const ROOT = __dirname;
const GAME_FILE = 'sinif-6a-3d-okul-gunu.html';
const STALE_MS = 30000; // 30 sn sinyal gondermeyen oyuncu dusmus sayilir

const players = new Map(); // id -> {id,name,x,z,yaw,phase,updated}
const messages = [];       // {mid, id, name, text, ts}
let midSeq = 0;

const rooms = new Map(); // room -> { startedAt } (lobide "Hep Birlikte Basla" zamani)
function sanitizeRoom(v) {
  return String(v || '6c').toLowerCase().replace(/[^a-z0-9]/g, '').slice(0, 10) || '6c';
}
function cleanName(v) {
  return String(v || 'Oyuncu').replace(/[<>]/g, '').trim().slice(0, 24) || 'Oyuncu';
}
function cleanText(v) {
  return String(v || '').replace(/[<>]/g, '').trim().slice(0, 200);
}
function prune(now) {
  for (const [id, p] of players) if (now - p.updated > STALE_MS) players.delete(id);
  for (const room of [...rooms.keys()]) {
    if (![...players.values()].some((p) => p.room === room)) rooms.delete(room);
  }
  while (messages.length > 60) messages.shift();
}
function publicPlayers(room) {
  return [...players.values()]
    .filter((p) => !room || p.room === room)
    .map((p) => ({ id: p.id, name: p.name, x: p.x, z: p.z, yaw: p.yaw, phase: p.phase }));
}
function roomStartedAt(room) {
  const r = rooms.get(room);
  return r && r.startedAt ? r.startedAt : 0;
}
function sendJson(res, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(body);
}
function readBody(req, cb) {
  let data = '';
  req.on('data', (c) => { data += c; if (data.length > 65536) req.destroy(); });
  req.on('end', () => {
    try { cb(data ? JSON.parse(data) : {}); } catch (_) { cb({}); }
  });
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  const now = Date.now();
  prune(now);

  // ---- Cok oyunculu API ----
  if (url.pathname === '/api/state' && req.method === 'POST') {
    readBody(req, (b) => {
      let id = typeof b.id === 'string' && b.id ? b.id : crypto.randomUUID();
      const room = sanitizeRoom(b.room);
      const isNewPlayer = !players.has(id);
      const chatText = cleanText(b.chat);
      players.set(id, {
        id,
        room,
        name: cleanName(b.name),
        x: Number.isFinite(+b.x) ? +b.x : 0,
        z: Number.isFinite(+b.z) ? +b.z : 0,
        yaw: Number.isFinite(+b.yaw) ? +b.yaw : 0,
        phase: String(b.phase || '').slice(0, 24),
        updated: now,
      });
      if (isNewPlayer) console.log('[katildi] ' + players.get(id).name + ' (oda ' + room + ') — toplam oyuncu: ' + players.size);
      if (b.hostStart) {
        const r = rooms.get(room) || { startedAt: 0 };
        if (!r.startedAt) { r.startedAt = now; console.log('[baslat] oda ' + room + ' baslatildi'); }
        rooms.set(room, r);
      }
      if (b.resetStart) { rooms.set(room, { startedAt: 0 }); console.log('[lobisifirla] oda ' + room); }
      if (chatText) {
        console.log('[sohbet] ' + players.get(id).name + ' (oda ' + room + '): ' + chatText);
        messages.push({ mid: ++midSeq, id, room, name: players.get(id).name, text: chatText, ts: now });
        while (messages.length > 60) messages.shift();
      }
      const since = Number.isFinite(+b.since) ? +b.since : 0;
      sendJson(res, {
        id,
        room,
        roomStartedAt: roomStartedAt(room),
        players: publicPlayers(room),
        messages: messages.filter((m) => m.room === room && m.mid > since),
        serverTime: now,
      });
    });
    return;
  }
  if (url.pathname === '/api/players' && req.method === 'GET') {
    const room = sanitizeRoom(url.searchParams.get('room'));
    const since = Number.isFinite(+url.searchParams.get('since')) ? +url.searchParams.get('since') : 0;
    sendJson(res, { room, roomStartedAt: roomStartedAt(room), players: publicPlayers(room), messages: messages.filter((m) => m.room === room && m.mid > since), serverTime: now });
    return;
  }

  // ---- Statik dosyalar (oyun) ----
  let reqPath = decodeURIComponent(url.pathname);
  if (reqPath === '/' || reqPath === '/index.html') reqPath = '/' + GAME_FILE;
  const rel = reqPath.replace(/^\/+/, '');
  const base = path.basename(rel);
  if (base.startsWith('.') || base === 'multiplayer-server.js' || rel.includes('..')) {
    res.writeHead(404); res.end('Not found'); return;
  }
  const filePath = path.join(ROOT, rel);
  if (!filePath.startsWith(ROOT)) { res.writeHead(403); res.end('Forbidden'); return; }
  const ext = path.extname(filePath).toLowerCase();
  const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.json': 'application/json' };
  fs.readFile(filePath, (err, data) => {
    if (err) { res.writeHead(404); res.end('Not found'); return; }
    res.writeHead(200, { 'Content-Type': types[ext] || 'application/octet-stream', 'Cache-Control': ext === '.html' ? 'no-store' : 'public, max-age=300' });
    res.end(data);
  });
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`6-C Okul Gunu cok oyunculu sunucu calisiyor: http://0.0.0.0:${PORT}/`);
  console.log('Arkadaslarin ayni linkten oyuna girmeli.');
});
