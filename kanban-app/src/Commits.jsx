import { useState } from 'react';
import { COMMIT_RULES, COMMIT_RULES_EXTRA } from './commits-data.js';
import './pages.css';

const COLOR_MAP = {
  green: 'var(--green)', red: 'var(--red)', orange: 'var(--u3)', blue: 'var(--blue)',
  violet: '#c39dff', teal: '#2dd4bf', amber: 'var(--amber)', gray: '#8792ab',
};

const TITLES = {
  feat: 'Nova funcionalidade', fix: 'Correção de erro', update: 'Melhoria contínua',
  docs: 'Documentação', struct: 'Organização estrutural', impl: 'Implementação inicial',
  test: 'Testes', chore: 'Manutenção',
};

function CommitSymbols() {
  return (
    <svg className="cm-symbol-defs" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
      <symbol id="cm-sparkle" viewBox="0 0 24 24"><path d="M12 3.5 14 10l6.5 2-6.5 2L12 20.5 10 14l-6.5-2 6.5-2 2-6.5Z" /><path d="m19 3 .65 2.1L22 6l-2.35.9L19 9l-.65-2.1L16 6l2.35-.9L19 3Z" /></symbol>
      <symbol id="cm-bug" viewBox="0 0 24 24"><path d="M9 8.5h6a3 3 0 0 1 3 3v4a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5v-4a3 3 0 0 1 3-3Z" /><path d="M9 8.5a3 3 0 0 1 6 0M4 12h3m10 0h3M5 17h3m8 0h3M12 12v5M9 5 7.5 3.5M15 5l1.5-1.5" /></symbol>
      <symbol id="cm-refresh" viewBox="0 0 24 24"><path d="M19 8V4l-2 2a8 8 0 1 0 2.1 9" /><path d="M19 4v5h-5" /></symbol>
      <symbol id="cm-book" viewBox="0 0 24 24"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21V5.5Z" /><path d="M4 18.5A2.5 2.5 0 0 1 6.5 16H20M8 7h8m-8 4h6" /></symbol>
      <symbol id="cm-folder" viewBox="0 0 24 24"><path d="M3 6.5A1.5 1.5 0 0 1 4.5 5H10l2 2h7.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5v-11Z" /><path d="M3.5 10h17" /></symbol>
      <symbol id="cm-wrench" viewBox="0 0 24 24"><path d="M14.5 6.2a5.2 5.2 0 0 0-6.7 6.7L3.5 17.2a2.3 2.3 0 0 0 3.3 3.3l4.3-4.3a5.2 5.2 0 0 0 6.7-6.7l-3.1 3.1-3.3-3.3 3.1-3.1Z" /></symbol>
      <symbol id="cm-flask" viewBox="0 0 24 24"><path d="M9 3h6m-5 0v6l-5.5 9.2A2 2 0 0 0 9.2 21h5.6a2 2 0 0 0 1.7-2.8L11 9V3" /><path d="M7.5 16h9" /></symbol>
      <symbol id="cm-gear" viewBox="0 0 24 24"><path d="m10 3-.5 2.1a7 7 0 0 0-1.7 1L5.7 5.5 4 8.5l1.7 1.4a7 7 0 0 0 0 2.1L4 13.5l1.7 3 2.1-.6a7 7 0 0 0 1.7 1L10 19h4l.5-2.1a7 7 0 0 0 1.7-1l2.1.6 1.7-3-1.7-1.5a7 7 0 0 0 0-2.1L20 8.5l-1.7-3-2.1.6a7 7 0 0 0-1.7-1L14 3h-4Z" /><circle cx="12" cy="11.5" r="2.5" /></symbol>
    </svg>
  );
}

function CopyIcon({ copied }) {
  return copied
    ? <svg className="fa cm-copy-icon" aria-hidden="true"><use href="#i-check" /></svg>
    : <svg className="fa cm-copy-icon" aria-hidden="true"><use href="#i-clipboard" /></svg>;
}

function RuleCard({ rule, index }) {
  const [copied, setCopied] = useState(false);
  const accent = COLOR_MAP[rule.color] || COLOR_MAP.gray;

  async function copyExample() {
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(rule.example);
      } else {
        const field = document.createElement('textarea');
        field.value = rule.example;
        field.setAttribute('readonly', '');
        field.style.position = 'fixed';
        field.style.opacity = '0';
        document.body.appendChild(field);
        field.select();
        document.execCommand('copy');
        field.remove();
      }
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    } catch {
      setCopied(false);
    }
  }

  return (
    <article className="cm-rule-card" style={{ '--cm-accent': accent, '--cm-index': index }}>
      <div className="cm-card-top">
        <span className="cm-rule-icon"><svg className="fa cm-ico" aria-hidden="true"><use href={`#cm-${rule.icon}`} /></svg></span>
        <span className="cm-type" data-type={rule.type}>{rule.type}</span>
      </div>
      <h2>{TITLES[rule.type] || rule.type}</h2>
      <p className="cm-use">{rule.use}</p>
      <div className="cm-example">
        <div className="cm-example-label"><span>EXEMPLO</span>
          <button className={copied ? 'cm-copy copied' : 'cm-copy'} type="button" onClick={copyExample} aria-label={copied ? 'Exemplo copiado' : 'Copiar exemplo'}>
            <CopyIcon copied={copied} /><span>{copied ? 'Copiado' : 'Copiar'}</span>
          </button>
        </div>
        <code>{rule.example}</code>
      </div>
    </article>
  );
}

export default function CommitsPage() {
  return (
    <main className="cm-page">
      <CommitSymbols />
      <header className="cm-hero">
        <div className="cm-hero-copy">
          <span className="cm-eyebrow"><span className="cm-eyebrow-dot" /> GUIA DE CONTRIBUIÇÃO</span>
          <h1>Padrão de <em>commits</em></h1>
          <p>Conventional Commits adaptado pelo grupo no repositório pyLBal</p>
        </div>
        <div className="cm-hero-stamp"><span>py</span>LBal<small>CONTRIBUIÇÃO</small></div>
      </header>

      <section className="cm-rules" aria-label="Tipos de commit">
        <div className="cm-section-intro"><div><span className="cm-section-kicker">VOCABULÁRIO DO REPOSITÓRIO</span><h2>Escolha o tipo certo</h2></div>
          <span className="cm-count">{String(COMMIT_RULES.length).padStart(2, '0')} TIPOS</span></div>
        <div className="cm-grid">
          {COMMIT_RULES.map((rule, index) => <RuleCard key={rule.type} rule={rule} index={index} />)}
        </div>
      </section>

      <aside className="cm-practices">
        <div className="cm-practices-head"><span className="cm-practices-icon"><svg className="fa cm-ico" aria-hidden="true"><use href="#i-branch" /></svg></span>
          <div><span className="cm-section-kicker">UM HISTÓRICO MAIS CLARO</span><h2>Boas práticas</h2></div></div>
        <ul>{COMMIT_RULES_EXTRA.map((tip, index) => <li key={index}>{tip}</li>)}</ul>
      </aside>
    </main>
  );
}
