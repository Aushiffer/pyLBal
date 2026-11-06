import React, { useState, useEffect, useRef, useCallback } from 'react';
import { createRoot } from 'react-dom/client';
import { USERS, COLS, COL_LABEL, PRIO_LABEL, seed } from './cards.js';
import EnunciadoPage from './Enunciado.jsx';
import CommitsPage from './Commits.jsx';
import './styles.css';

/* ============================================================
   API (client server próprio: mesma origem do servidor Node)
============================================================ */
const token = () => localStorage.getItem('kanban-token') || '';
const authHeaders = () => ({ 'Content-Type': 'application/json', Authorization: 'Bearer ' + token() });
const UCLASS = { gustavo: 'u1', caio: 'u2', maria: 'u3' };
const uclass = (id) => UCLASS[id] || '';

const clearAuth = () => {
  localStorage.removeItem('kanban-token');
  localStorage.removeItem('kanban-user');
};

async function apiGet(path) {
  const r = await fetch(path, { headers: authHeaders() });
  if (r.status === 401) { clearAuth(); throw new Error('unauth'); }
  return r.json();
}
async function apiPost(path, body) {
  const r = await fetch(path, { method: 'POST', headers: authHeaders(), body: JSON.stringify(body) });
  if (r.status === 401) { clearAuth(); throw new Error('unauth'); }
  return { ok: r.ok, data: await r.json() };
}

/* ============================================================
   PONTO DE ENTRADA
============================================================ */
function App() {
  const [me, setMe] = useState(() => (localStorage.getItem('kanban-user') || null));
  const [state, setState] = useState(null);
  const [view, setView] = useState('planejamento');
  const [theme, setTheme] = useState(() => localStorage.getItem('pylbal-theme') ||
    (window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'));
  const [toast, setToast] = useState(null);
  const toastTimer = useRef();
  const boardRef = useRef(null); // espelho síncrono do estado atual do quadro
  const dirty = useRef(false);
  const liveAt = useRef(0); // updated do último estado sincronizado do servidor

  useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem('pylbal-theme', theme); }, [theme]);

  const showToast = useCallback((msg, kind) => {
    setToast({ msg, kind: kind || '' });
    clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), 3200);
  }, []);

  /*--------- login / logout ---------*/
  const doLogin = async (user, pass) => {
    const r = await fetch('/api/login', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user, pass }),
    });
    const data = await r.json();
    if (!r.ok) return data.error || 'Falha no login';
    localStorage.setItem('kanban-token', data.token);
    localStorage.setItem('kanban-user', data.user);
    setMe(data.user);
    return null;
  };
  const doLogout = () => {
    clearAuth();
    setMe(null);
    setState(null);
    boardRef.current = null;
  };

  /*--------- sincronização ---------*/
  const pull = useCallback(async () => {
    try {
      const j = await apiGet('/api/state');
      if (dirty.current) return;
      if (j.updated === liveAt.current) return;
      liveAt.current = j.updated;
      if (j.state && Object.keys(j.state).length) {
        boardRef.current = j.state;
        setState(j.state);
      }
    } catch (e) {
      if (e.message === 'unauth') { clearAuth(); setMe(null); setState(null); }
    }
  }, []);

  const push = useCallback(() => {
    dirty.current = true;
    clearTimeout(push._t);
    push._t = setTimeout(async () => {
      if (!boardRef.current) { dirty.current = false; return; }
      try {
        // snapshot síncrono do estado atual: o servidor sobrescreve meta com o autor real
        const snapshot = JSON.parse(JSON.stringify(boardRef.current));
        const r = await apiPost('/api/state', { state: snapshot });
        if (!r.ok) throw new Error('post');
        dirty.current = false;
        const p = await apiGet('/api/state');
        liveAt.current = p.updated;
        if (!dirty.current && p.state && Object.keys(p.state).length) {
          boardRef.current = p.state;
          setState(p.state);
        }
      } catch (e) {
        dirty.current = false;
        if (e.message === 'unauth') { clearAuth(); setMe(null); setState(null); return; }
        showToast('Falha ao sincronizar com o servidor', 'err');
      }
    }, 900);
  }, [showToast]);

  const setBoard = useCallback((next) => {
    boardRef.current = next;
    setState(next);
    push();
  }, [push]);

  // mantém o ref espelhando qualquer atualização vinda do setState/pull
  useEffect(() => { boardRef.current = state; }, [state]);

  // carrega o quadro ao autenticar
  useEffect(() => {
    if (!me) return;
    (async () => {
      try {
        const j = await apiGet('/api/state');
        liveAt.current = j.updated;
        const initial = j.state && Object.keys(j.state).length ? j.state : seed();
        boardRef.current = initial;
        setState(initial);
        // não envia POST aqui: o seed só sobe ao servidor na primeira mudança do usuário
      } catch (e) {
        if (e.message === 'unauth') { clearAuth(); return setMe(null); }
        const initial = seed();
        boardRef.current = initial;
        setState(initial);
      }
    })();
  }, [me]);

  // polling cada 5 segundos
  useEffect(() => {
    if (!me) return;
    const id = setInterval(pull, 5000);
    return () => clearInterval(id);
  }, [me, pull]);

  if (!me) return <Login onLogin={doLogin} theme={theme} setTheme={setTheme} />;

  if (!state) return <div className="loading"><span className="spin" />Carregando o quadro...</div>;

  const change = (fn) => {
    const next = { ...state };
    fn(next);
    setBoard(next);
  };

  return (
    <>
      <Header state={state} me={me} theme={theme} setTheme={setTheme} onLogout={doLogout}
        view={view} setView={setView} />
      {view === 'planejamento' && (
        <>
          <About />
          <Board state={state} me={me} change={change} />
          <p className="hint">Arraste os cards entre colunas e clique para abrir os detalhes. O quadro é do servidor, todos veem o mesmo estado.</p>
        </>
      )}
      {view === 'enunciado' && <EnunciadoPage />}
      {view === 'commits' && <CommitsPage />}
      {toast && <Toast msg={toast.msg} kind={toast.kind} />}
    </>
  );
}

/* ============================================================
   LOGIN
============================================================ */
function Login({ onLogin, theme, setTheme }) {
  const [user, setUser] = useState('');
  const [pass, setPass] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    if (!user) return setErr('Escolha quem está logando');
    setBusy(true);
    const error = await onLogin(user, pass);
    setBusy(false);
    if (error) setErr(error);
  };

  return (
    <div className="login-wrap">
      <button className="themebtn corner" onClick={() => setTheme(theme === 'light' ? 'dark' : 'light')}>
        <FaSvg id={theme === 'light' ? '#i-sun' : '#i-moon'} />
      </button>
      <form className="login-card" onSubmit={submit}>
        <h1><FaSvg id="#i-layers" cls="logo" />py<span>LBal</span></h1>
        <p className="lsub">Kanban do Trabalho Prático de Redes II, entre com a sua conta</p>
        <div className="userpick">
          {Object.entries(USERS).map(([id, u]) => (
            <button type="button" key={id}
              className={'upick ' + uclass(id) + (user === id ? ' sel' : '')}
              onClick={() => { setUser(id); setErr(''); }}>
              <span className="av">{u.name[0]}</span>{u.name}
            </button>
          ))}
        </div>
        <input type="password" placeholder="Senha da equipe" value={pass}
          onChange={(e) => { setPass(e.target.value); setErr(''); }} autoFocus />
        {err && <div className="lerr"><FaSvg id="#i-shield" />{err}</div>}
        <button className="lbtn" disabled={busy}>
          {busy ? 'Entrando...' : <>Entrar <FaSvg id="#i-check" /></>}
        </button>
        <p className="lfoot">A senha é a mesma para os três. Seus dados ficam no servidor do quadro.</p>
      </form>
    </div>
  );
}

function FaSvg({ id, cls }) {
  return <svg className={'fa ' + (cls || '')}><use href={id} /></svg>;
}
function Toast({ msg, kind }) {
  return <div id="toast" className={'show ' + kind}>
    <FaSvg id="#i-check" /><span>{msg}</span>
  </div>;
}

/* ============================================================
   HEADER
============================================================ */
function Header({ state, me, theme, setTheme, onLogout, view, setView }) {
  let total = 0, done = 0;
  for (const id in state) {
    if (id === 'meta') continue;
    total++;
    if (state[id].col === 'done') done++;
  }

  return (
    <header className="app-header">
      <div className="app-header-top">
        <div className="brand">
          <h1><FaSvg id="#i-layers" cls="title-ico" />py<span>LBal</span> Planejamento da Equipe</h1>
          <small>Trabalho Prático de Redes II CI1061, prof. Giovanni Venâncio, semestre 2026/2</small>
        </div>
        <div className="toolbar">
        <a className="ghlink" href="https://github.com/Aushiffer/pyLBal" target="_blank" rel="noopener">
          <FaSvg id="#i-github" /><span>Aushiffer/pyLBal</span><FaSvg id="#i-branch" cls="ext" />
        </a>
        <button className="themebtn" aria-label="Alternar tema" onClick={() => setTheme(theme === 'light' ? 'dark' : 'light')}>
          <svg id="th-sun" className="fa thico"><use href="#i-sun" /></svg>
          <svg id="th-moon" className="fa thico"><use href="#i-moon" /></svg>
        </button>
        <UserBadge me={me} onLogout={onLogout} />
        </div>
      </div>
      <div className="app-header-sub">
        <nav className="tabs" aria-label="Seções do projeto">
          {[
            ['planejamento', 'Planejamento', '#i-layers'],
            ['enunciado', 'Enunciado', '#i-book'],
            ['commits', 'Padrão de Commits', '#i-branch'],
          ].map(([id, label, ico]) => (
            <button key={id} className={'tab' + (view === id ? ' on' : '')} onClick={() => setView(id)}>
              <FaSvg id={ico} />{label}
            </button>
          ))}
        </nav>
        <div className="header-status">
          <Clock />
        <div className="progress-wrap">
          <span className="progress-text"><b>{done}</b> de <span>{total}</span> concluídas</span>
          <div className="progress-track"><div className="progress-fill" style={{ width: total ? (done / total * 100).toFixed(0) + '%' : '0%' }} /></div>
        </div>
        </div>
      </div>
    </header>
  );
}

function UserBadge({ me, onLogout }) {
  const u = USERS[name2id(me)] || { name: me };
  return (
    <div className="identity">
      <FaSvg id="#i-user" cls="ico" />
      <span className="lbl">Logado como</span>
      <span className={'who mebadge ' + uclass(name2id(me))}>{u.name[0]}</span>
      <b className="mename">{u.name}</b>
      <button className="btn-mini-ghost" onClick={onLogout}><FaSvg id="#i-upload" cls="mini" />Sair</button>
    </div>
  );
}
function name2id(name) {
  return Object.entries(USERS).find(([, u]) => u.name === name)?.[0] || 'gustavo';
}

/* ============================================================
   CRONÔMETRO
============================================================ */
function Clock() {
  const [t, setT] = useState(null);
  useEffect(() => {
    const tick = () => {
      const diff = new Date(2026, 10, 26, 23, 59, 0) - Date.now();
      if (diff <= 0) return setT({ over: true });
      setT({
        d: Math.floor(diff / 864e5),
        h: String(Math.floor(diff % 864e5 / 36e5)).padStart(2, '0'),
        m: String(Math.floor(diff % 36e5 / 6e4)).padStart(2, '0'),
        s: String(Math.floor(diff % 6e4 / 1e3)).padStart(2, '0'),
        final: diff <= 3 * 864e5 ? 'crit' : diff <= 7 * 864e5 ? 'warn' : '',
      });
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);
  return t && (
    <div className={'deadline ' + (t.over ? 'over' : t.final)}>
      <span className="label">{t.over ? 'Prazo estourado, entrega imediata!' :
        <><FaSvg id="#i-clock" cls="tico" />Entrega quinta 26 de novembro de 2026, 23:59</>}</span>
      <span className="clock">
        {t.over ? <span className="unit"><span className="val">--</span></span> : <ClockUnits t={t} />}
      </span>
    </div>
  );
}
function ClockUnits({ t }) {
  return <>
    <span className="unit"><span className="val">{t.d}</span><span className="cap">dias</span></span>
    <span className="sep">:</span>
    <span className="unit"><span className="val">{t.h}</span><span className="cap">hrs</span></span>
    <span className="sep">:</span>
    <span className="unit"><span className="val">{t.m}</span><span className="cap">min</span></span>
    <span className="sep">:</span>
    <span className="unit"><span className="val">{t.s}</span><span className="cap">seg</span></span>
  </>;
}

/* ============================================================
   SOBRE
============================================================ */
function About() {
  return (
    <div className="about">
      <div className="about-card">
        <div className="about-grid">
          <div>
            <h2 style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <FaSvg id="#i-book" cls="tico" />Sobre este trabalho</h2>
            <p>
              O objetivo é construir um <b>sistema completo de balanceamento de cargas</b> usando apenas
              <b> sockets TCP</b> puros, sem bibliotecas de rede adicionais. Entre <b>M clientes</b> que geram
              carga e <b>N servidores</b> que a recebem existe um <b>Load Balancer</b> (LB) concorrente: a cada
              nova conexão ele consulta a <b>tabela de servidores</b> e escolhe um destino usando a política
              configurada na inicialização, sendo <b>Round Robin</b> (distribuição sequencial circular)
              ou <b>Least Connections</b> (o servidor com menos conexões abertas no momento).
            </p>
            <p>
              Como servidores estão sujeitos a falhas, um <b>sistema de monitoramento</b> faz checagens
              periódicas e atualiza a tabela com o status <b>UP</b> ou <b>DOWN</b> de cada servidor. O LB só
              escolhe servidores ativos, e a <b>recuperação</b> de um servidor que voltou deve reintegrálo
              à rodização. As regras de ouro do enunciado: o cliente conhece apenas IP e porta do LB,
              a concorrência é obrigatória no LB e nos servidores, e a quantidade de servidores e a política
              podem variar porque são escolhidas na inicialização.
            </p>
            <span className="formula">clientes → LB → [ tabela de servidores ] → N servidores ← monitor</span>
          </div>
          <div className="diagram">
            <h2 style={{ color: 'var(--u1)', display: 'flex', alignItems: 'center', gap: 8 }}>
              <FaSvg id="#i-server" cls="tico" />Arquitetura</h2>
            <div className="flow">
              <div className="node hot"><h5><FaSvg id="#i-users" /> Clientes</h5><small>M processos geradores de carga<br />conhecem somente o LB</small></div>
              <svg className="arr"><use href="#i-arrow" /></svg>
              <div className="node core"><h5><FaSvg id="#i-activity" /> Load Balancer</h5><small>concorrente, escolhe servidor<br />por política RR ou LC</small></div>
              <svg className="arr"><use href="#i-arrow" /></svg>
              <div className="node grn"><h5><FaSvg id="#i-server" /> Servidores</h5><small>N instâncias, podem falhar<br />e ser recuperadas</small></div>
            </div>
            <div className="flow" style={{ marginTop: 6 }}>
              <div className="node orng"><h5><FaSvg id="#i-activity" /> Monitoramento</h5><small>checagem periódica<br />de cada servidor</small></div>
              <svg className="arr"><use href="#i-arrows" /></svg>
              <div className="node"><h5><FaSvg id="#i-table" /> Tabela de Servidores</h5><small>conexões por servidor,<br />status UP ou DOWN, IP e porta</small></div>
              <svg className="arr"><use href="#i-arrows" /></svg>
              <div className="node core"><h5><FaSvg id="#i-activity" /> LB consulta</h5><small>só roteia para<br />servidores ativos</small></div>
            </div>
            <p className="diag-note">Linhas de dados fluem cliente, LB, servidor; a tabela é o ponto de encontro entre LB e monitor</p>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ============================================================
   BOARD
============================================================ */
function Board({ state, me, change }) {
  const meId = name2id(me);
  const [dragId, setDragId] = useState(null);

  return (
    <div className="board">
      {COLS.map((col) => (
        <Column key={col} col={col} state={state} me={meId} change={change}
          dragId={dragId} setDragId={setDragId} />
      ))}
    </div>
  );
}

function Column({ col, state, me, change, dragId, setDragId }) {
  const [over, setOver] = useState(false);
  const cards = Object.keys(state).filter((id) => id !== 'meta' && state[id].col === col);

  const drop = (e) => {
    e.preventDefault();
    setOver(false);
    if (dragId) change((s) => { s[dragId].col = col; });
    setDragId(null);
  };

  return (
    <section data-col={col} className={'column' + (over ? ' dragover' : '')}
      onDragOver={(e) => { e.preventDefault(); setOver(true); }}
      onDragLeave={() => setOver(false)}
      onDrop={drop}>
      <div className="col-head">
        <h2><FaSvg id={colIcon(col)} />{COL_LABEL[col]}</h2><span className="count">{cards.length}</span>
      </div>
      <div className="col-body">
        {cards.length === 0 && <div className="col-empty">Nenhum card nesta fase no momento</div>}
        {cards.map((id) => (
          <Card key={id} id={id} t={state[id]} me={me}
            onDragStart={() => setDragId(id)} onDragEnd={() => setDragId(null)} change={change} />
        ))}
      </div>
    </section>
  );
}

function colIcon(col) {
  return { backlog: '#i-clipboard', doing: '#i-gear', review: '#i-flask', done: '#i-check' }[col];
}

function Card({ id, t, me, change, onDragStart, onDragEnd }) {
  const [modalOpen, setModalOpen] = useState(false);
  const num = id.replace('c', '');
  const who = t.user ? USERS[t.user] : null;

  return (
    <article className="card" draggable data-u={uclass(t.user)}
      onDragStart={(e) => { e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', id); e.currentTarget.classList.add('dragging'); onDragStart(id); }}
      onDragEnd={(e) => { e.currentTarget.classList.remove('dragging'); onDragEnd(); }}
      onClick={() => setModalOpen(true)}>
      <div className="accent" data-u={uclass(t.user)}></div>
      <div className="top">
        <h3><span className="num">T{num}</span>{t.title}</h3>
        {who
          ? <span className={'who ' + uclass(t.user)} title={who.name}>{who.name[0]}</span>
          : <span className="who free">livre</span>}
      </div>
      <div className="desc">{plain(t.desc)}</div>
      <div className="tags">{libTags(t)}
        {who ? <span className={'tag ' + uclass(t.user)}>{who.name}</span> : <span className="tag free">card livre</span>}
      </div>
      <div className="card-footer">
        <span className="prio-label">{PRIO_LABEL[t.prio]}</span>
        <span className="actions">
          <button className="btn-claim" onClick={(e) => { e.stopPropagation(); change((s) => { s[id].user = t.user === me ? null : me; }); }}>
            <FaSvg id="#i-user" />{t.user === me ? 'Liberar' : 'Assumir'}
          </button>
          <button className="btn-open" onClick={(e) => { e.stopPropagation(); setModalOpen(true); }}>
            <FaSvg id="#i-target" />Detalhes
          </button>
        </span>
      </div>
      {modalOpen && <TaskModal id={id} t={t} me={me} change={change} onClose={() => setModalOpen(false)} />}
    </article>
  );
}
// drag and drop: o Board mantém dragId em estado e a Column lê esse id no drop.

function plain(html) {
  const div = document.createElement('div');
  div.innerHTML = html;
  const txt = div.textContent.trim().replace(/\s+/g, ' ');
  return txt.length > 118 ? txt.slice(0, 118).trim() + '...' : txt;
}
function libTags(t) {
  const div = document.createElement('div');
  div.innerHTML = t.libs || '';
  const found = [];
  (div.textContent.match(/[a-z_]+\.[a-zA-Z_0-9]+/g) || []).forEach((s) => {
    s = s.split('.')[0];
    if (!found.includes(s) && found.length < 3) found.push(s);
  });
  return found.map((l) => <span key={l} className="tag lib">{l}</span>);
}

/* ============================================================
   MODAL DE DETALHES
============================================================ */
function TaskModal({ id, t, me, change, onClose }) {
  const num = id.replace('c', '');
  useEffect(() => {
    const esc = (e) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', esc);
    return () => window.removeEventListener('keydown', esc);
  }, [onClose]);

  return (
    <div className="backdrop show" onClick={(e) => { if (e.target.classList.contains('backdrop')) onClose(); }}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-head">
          <h2><span className="mnum">T{num}</span>{t.title}</h2>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>
        <div className="modal-meta">
          <span className="tag">{PRIO_LABEL[t.prio]}</span>
          <span className="tag">{COL_LABEL[t.col]}</span>
          <span className="assign-row">
            <span className="lbl">Responsável:</span>
            <select className="assign" value={t.user || ''} onChange={(e) => { change((s) => { s[id].user = e.target.value || null; }); onClose(); }}>
              <option value="">Card livre</option>
              {Object.entries(USERS).map(([uid, u]) => <option key={uid} value={uid}>{u.name}</option>)}
            </select>
          </span>
        </div>
        <div className="modal-body" dangerouslySetInnerHTML={{ __html:
          `<div class="sec"><h4 class="goal"><svg class="fa"><use href="#i-target"/></svg>O que deve ser feito</h4>${t.desc}</div>
           <div class="sec"><h4 class="how"><svg class="fa"><use href="#i-wrench"/></svg>Como fazer</h4>${t.how}</div>
           <div class="sec"><div class="solve-box"><h4 class="solve"><svg class="fa"><use href="#i-bulb"/></svg>Como esta task resolve o trabalho</h4><p>${t.solve}</p></div></div>
           <div class="sec"><h4 class="lib"><svg class="fa"><use href="#i-code"/></svg>Bibliotecas e contexto técnico</h4><p>${t.libs}</p></div>
           <div class="sec"><h4 class="accept"><svg class="fa"><use href="#i-shield"/></svg>Critérios de aceite</h4><ul>${t.accept.map((a) => `<li>${a}</li>`).join('')}</ul></div>` }} />
      </div>
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);
