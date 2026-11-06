import { ENUNCIADO } from './enunciado-data.js';
import './pages.css';

const Icon = ({ name, className = 'fa en-ico', ...props }) => (
  <svg className={className} aria-hidden="true" focusable="false" {...props}>
    <use href={`#i-${name}`} />
  </svg>
);

const visibleText = (text) => text.replaceAll('-', ' ').replaceAll('• ', '');

function renderBlock(block, sectionId, index) {
  if (block.sub) {
    return (
      <div className="en-subblock" key={`${sectionId}-sub-${index}`}>
        <h3>{visibleText(block.sub)}</h3>
        {block.paras?.map((text, paragraphIndex) => <p key={paragraphIndex}>{visibleText(text)}</p>)}
      </div>
    );
  }

  if (block.paras) {
    return <div className="en-prose" key={`${sectionId}-para-${index}`}>
      {block.paras.map((text, paragraphIndex) => <p key={paragraphIndex}>{visibleText(text)}</p>)}
    </div>;
  }

  if (block.bullets) {
    return <ul className="en-bullets" key={`${sectionId}-bullets-${index}`}>
      {block.bullets.map((text, bulletIndex) => <li key={bulletIndex}>{visibleText(text)}</li>)}
    </ul>;
  }

  if (block.list) {
    return <ol className="en-list" key={`${sectionId}-list-${index}`}>
      {block.list.map(([title, text], itemIndex) => (
        <li className="en-list-card" key={itemIndex}>
          <span className="en-list-number" aria-hidden="true">{String(itemIndex + 1).padStart(2, '0')}</span>
          <div><h4>{visibleText(title)}</h4><p>{visibleText(text)}</p></div>
        </li>
      ))}
    </ol>;
  }

  if (block.figure) {
    return <figure className="en-figure" key={`${sectionId}-figure-${index}`}>
      <div className="en-figure-label"><span>Figura 1</span><span className="en-figure-rule" /></div>
      <div className="en-image-frame"><img src={block.figure} alt="Diagrama do sistema de balanceamento de cargas" /></div>
      <figcaption>{visibleText(block.caption)}</figcaption>
    </figure>;
  }

  if (block.warn) {
    return <aside className="en-warning" key={`${sectionId}-warn-${index}`}>
      <Icon name="shield" />
      <p>{visibleText(block.warn)}</p>
    </aside>;
  }

  return null;
}

export default function EnunciadoPage() {
  return (
    <main className="en-page">
      <header className="en-hero">
        <div className="en-hero-copy">
          <span className="en-eyebrow"><span className="en-eyebrow-dot" /> DOCUMENTO DO PROJETO</span>
          <h1>Enunciado <em>oficial</em></h1>
          <p>Requisitos, funcionalidades e critérios do trabalho de balanceamento de cargas.</p>
        </div>
        <a className="en-pdf-link" href="enunciado.pdf" target="_blank" rel="noreferrer">
          <span className="en-pdf-icon"><Icon name="download" /></span>
          <span><strong>Baixar PDF original do trabalho</strong><small>Consulta ao documento completo</small></span>
          <Icon name="arrow" className="fa en-ico en-pdf-arrow" />
        </a>
        <div className="en-hero-index" aria-hidden="true">01<span>/</span>06</div>
      </header>

      <div className="en-layout">
        <aside className="en-contents" aria-label="Índice do documento">
          <span className="en-contents-label">NESTA PÁGINA</span>
          {ENUNCIADO.map((section, index) => (
            <a href={`#${section.id}`} key={section.id}><span>{String(index + 1).padStart(2, '0')}</span>{visibleText(section.heading)}</a>
          ))}
          <a href="#en-entrega"><span>+</span>Entrega resumida</a>
        </aside>

        <article className="en-document">
          {ENUNCIADO.map((section, index) => (
            <section className="en-section" id={section.id} key={section.id}>
              <div className="en-section-heading">
                <span className="en-section-mark"><Icon name="book" /></span>
                <div><span className="en-section-kicker">SEÇÃO {String(index + 1).padStart(2, '0')}</span><h2>{visibleText(section.heading)}</h2></div>
              </div>
              <div className="en-blocks">
                {section.blocks.map((block, blockIndex) => renderBlock(block, section.id, blockIndex))}
              </div>
            </section>
          ))}

          <section className="en-delivery" id="en-entrega">
            <div className="en-delivery-heading"><span className="en-section-mark"><Icon name="clipboard" /></span>
              <div><span className="en-section-kicker">PARA NÃO ESQUECER</span><h2>Entrega resumida</h2></div>
            </div>
            <div className="en-delivery-grid">
              <div className="en-delivery-chip"><Icon name="layers" /><span><strong>Arquivo .tgz</strong><small>Pacote final do projeto</small></span></div>
              <div className="en-delivery-chip"><Icon name="book" /><span><strong>Relatório LaTeX</strong><small>Máximo de 4 páginas</small></span></div>
              <div className="en-delivery-chip"><Icon name="upload" /><span><strong>Envio via Moodle</strong><small>Por um único integrante</small></span></div>
              <div className="en-delivery-chip"><Icon name="users" /><span><strong>Defesa individual</strong><small>Obrigatória</small></span></div>
            </div>
          </section>
        </article>
      </div>
    </main>
  );
}
