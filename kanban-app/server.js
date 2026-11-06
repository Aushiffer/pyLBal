#!/usr/bin/env node
/**
 * Servidor do quadro Kanban pyLBal (client server próprio, roda na VPS).
 * Sem dependências: usa apenas módulos nativos do Node.
 *
 *   node server.js            (porta 8787 por padrão)
 *   PORT=8080 node server.js
 *
 * API:
 *   POST /api/login   {user, pass}  -> {token, user}
 *   GET  /api/state   Authorization -> estado do quadro
 *   POST /api/state   Authorization {state} -> novo estado
 *   GET  /api/ping                    -> {ok}
 */
'use strict';

const http = require('http');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const PORT = process.env.PORT || 8787;
const PUBLIC_DIR = path.join(__dirname, 'public');
const STATE_FILE = path.join(__dirname, 'state.json');
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.ico': 'image/x-icon',
  '.json': 'application/json; charset=utf-8',
  '.pdf': 'application/pdf',
};

// Senhas nunca ficam em plaintext: só o hash sha256 fica aqui.
const sha256 = (s) => crypto.createHash('sha256').update(s).digest('hex');
const USERS = {
  gustavo: { name: 'Gustavo' },
  caio: { name: 'Caio' },
  maria: { name: 'Maria' },
};
const PASS_HASH = sha256('charliekirk123'); // mesma senha para os três por opção do grupo

// Estado do quadro + sessões
let stateAge = { updated: 0, by: '' };
let state = loadState();
const sessions = new Map(); // token -> user

function saveStateFile() {
  try {
    fs.writeFileSync(STATE_FILE, JSON.stringify(state, null, 1));
  } catch (e) {
    console.error('[server] falha ao salvar state.json', e.message);
  }
  stateAge.updated = (state.meta && state.meta.updated) || Date.now();
  stateAge.by = (state.meta && state.meta.by) || '';
}
function loadState() {
  try {
    return JSON.parse(fs.readFileSync(STATE_FILE, 'utf8'));
  } catch {
    return null;
  }
}

function json(res, code, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(code, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'Content-Length': Buffer.byteLength(body),
  });
  res.end(body);
}
function readBody(req) {
  return new Promise((resolve) => {
    let data = '';
    req.on('data', (c) => { data += c; if (data.length > 1e6) req.destroy(); });
    req.on('end', () => { try { resolve(JSON.parse(data || '{}')); } catch { resolve({}); } });
  });
}
function userFromAuth(req) {
  const h = req.headers.authorization || '';
  const tok = h.startsWith('Bearer ') ? h.slice(7) : '';
  return sessions.get(tok) || null;
}

// ---------- HTTP ----------
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  if (url.pathname.startsWith('/api/')) return api(req, res, url);
  return staticFile(req, res, url);
});

async function api(req, res, url) {
  // login
  if (req.method === 'POST' && url.pathname === '/api/login') {
    const { user, pass } = await readBody(req);
    const u = USERS[String(user || '').toLowerCase()];
    if (!u || sha256(String(pass)) !== PASS_HASH) {
      return json(res, 401, { error: 'Usuário ou senha inválidos' });
    }
    const token = crypto.randomBytes(24).toString('hex');
    sessions.set(token, u);
    console.log(`[login] ${u.name}`);
    return json(res, 200, { token, user: u.name, serverTime: Date.now() });
  }

  // estado do quadro
  if (url.pathname === '/api/state') {
    const who = userFromAuth(req);
    if (!who) return json(res, 401, { error: 'Sessão encerrada, faça login de novo' });

    if (req.method === 'GET') {
      return json(res, 200, { state, updated: stateAge.updated, by: stateAge.by });
    }
    if (req.method === 'POST') {
      const body = await readBody(req);
      if (!body.state || typeof body.state !== 'object') {
        return json(res, 400, { error: 'state ausente' });
      }
      state = body.state;
      state.meta = { updated: Date.now(), by: who.name };
      saveStateFile();
      console.log(`[state] atualizado por ${who.name}`);
      return json(res, 200, { ok: true, updated: state.meta.updated });
    }
  }

  if (req.method === 'GET' && url.pathname === '/api/ping') {
    return json(res, 200, { ok: true, updated: stateAge.updated });
  }

  return json(res, 404, { error: 'rota inexistente' });
}

function staticFile(req, res, url) {
  let p = url.pathname === '/' ? '/index.html' : url.pathname;
  p = path.normalize(p).replace(/^(\.\.[/\\])+/, '');
  const file = path.join(PUBLIC_DIR, p);
  if (!file.startsWith(PUBLIC_DIR)) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404, { 'Content-Type': 'text/plain' }); return res.end('404'); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  });
}

server.listen(PORT, () => {
  console.log(`[pyLBal kanban] rodando em http://0.0.0.0:${PORT}`);
});
