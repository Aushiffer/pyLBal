// Padrão de commits adotado pelo grupo no repo pyLBal.
// Conventional Commits + os prefixos que o repo já usa ([struct], [impl]).
export const COMMIT_RULES = [
  { type: 'feat', icon: 'sparkle', color: 'green', use: 'Nova funcionalidade pro sistema (LB, monitor, tabela, clientes).', example: 'feat: implementa política Least Connections no LB' },
  { type: 'fix', icon: 'bug', color: 'red', use: 'Correção de bug. Algo que compila, mas não funciona como devia.', example: 'fix: corrige contagem de conexões após cliente desconectar' },
  { type: 'update', icon: 'refresh', color: 'orange', use: 'Melhoria ou refino em algo que já existe (sem mudar comportamento externo).', example: 'update: melhora logs do monitor com timestamp por servidor' },
  { type: 'docs', icon: 'book', color: 'blue', use: 'Somente documentação: README, comentários, relatório LaTeX.', example: 'docs: adiciona comandos de execução ao README' },
  { type: 'struct', icon: 'folder', color: 'violet', use: 'Estrutura: cria/renomeia/reorganiza diretórios e arquivos sem lógica nova. Prefixo que o repositório já usa.', example: 'struct: adiciona diretório para sistema de monitoramento' },
  { type: 'impl', icon: 'wrench', color: 'teal', use: 'Implementação inicial ou migração de código (predominante no histórico atual do repo). Mantemos por continuidade, preferindo feat em commits novos.', example: 'impl: realiza implementação inicial do cliente e do servidor' },
  { type: 'test', icon: 'flask', color: 'amber', use: 'Scripts e cenários de teste da defesa (gerador de carga, casos de falha).', example: 'test: adiciona cenário de falha abrupta de servidor' },
  { type: 'chore', icon: 'gear', color: 'gray', use: 'Manutenção que não entra no produto: .gitignore, configs, permissões.', example: 'chore: atualiza gitignore para state.json' },
];

export const COMMIT_RULES_EXTRA = [
  'Título no imperativo e no presente: implementa, corrige, adiciona (nunca adicionado nem corrigido).',
  'Sem ponto final e sem maiúscula depois do dois pontos.',
  'Limite prático: até 72 caracteres no título; o resto vai no corpo do commit.',
  'Escopo entre parênteses quando útil: feat(lb):, fix(monitor):, update(table):.',
  'Antes de abrir PR, confira que o commit não mistura tipos: gerador de carga vai como test, mudança de comportamento vai como feat ou fix.',
];
