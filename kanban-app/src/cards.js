// Textos das tasks do trabalho (bruno pyLBal, carga exata do planejamento já revisto)
export const USERS = {
  gustavo: { name: 'Gustavo' },
  caio: { name: 'Caio' },
  maria: { name: 'Maria' },
};
export const COLS = ['backlog', 'doing', 'review', 'done'];
export const COL_LABEL = { backlog: 'Backlog', doing: 'Em progresso', review: 'Em teste', done: 'Concluído' };
export const PRIO_LABEL = { hi: 'Prioridade alta', md: 'Prioridade média', lo: 'Base do enunciado' };

export function seed() {
  return {
    c01: { col: 'backlog', user: null, prio: 'lo',
      title: 'Revisar a base TCP herdada do exemplo de aula',
      desc: 'Revisar <span class="code">client/client.py</span> e <span class="code">server/server.py</span>, que já vêm no repositório, garantindo que a conversa direta entre cliente e servidor funciona, e documentar o formato das mensagens que o LB vai repassar (texto simples encerrado por quebra de linha).',
      how: 'Execute <span class="code">python3 server/server.py 9001</span> em um terminal e <span class="code">python3 client/client.py 127.0.0.1 9001</span> em outro. Confirme o eco da mensagem e ajuste detalhes como o tamanho fixo de <span class="code">MAX_LEN</span>. O resultado deste card é o tijolo que todos os componentes novos vão reutilizar.',
      solve: 'Todo o sistema do trabalho roda sobre TCP puro entre cliente, LB e servidor. Este card valida a camada de transporte mínima herdada dos exemplos do Moodle antes de qualquer um dos componentes do enunciado ser construído sobre ela.',
      libs: 'Somente <span class="code">socket</span> e <span class="code">sys</span> da biblioteca padrão, que são as únicas permitidas pelo enunciado.',
      accept: ['A conversa direta entre cliente e servidor de exemplo funciona', 'O formato do protocolo de dados está descrito no README', 'Existe um commit descritivo no repositório'] },

    c02: { col: 'backlog', user: null, prio: 'hi',
      title: 'Construir a tabela de servidores com acesso protegido',
      desc: 'Implementar <span class="code">server_table/table.py</span> como uma classe que guarda o número total de conexões do LB, a quantidade de conexões por servidor, o IP e porta de cada servidor e o status UP ou DOWN. Ela será escrita pelo monitor e lida pelo LB, então precisa ser segura para acesso concorrente.',
      how: 'Crie a classe <span class="code">ServerTable</span> com um <span class="code">threading.Lock</span> protegendo um dicionário interno no formato servidor com conexões, status, ip e porta. Métodos mínimos: <span class="code">add</span>, <span class="code">set_status</span>, <span class="code">incr_conn</span>, <span class="code">decr_conn</span>, <span class="code">up_servers</span> e <span class="code">snapshot</span>. LB e monitor importam essa classe no mesmo processo.',
      solve: 'A tabela é o ponto de encontro entre monitor e LB exigido pelo enunciado: é por ela que a informação de quais servidores estão de pé chega a quem roteia. Sem este card, nem a política Least Connections nem o tratamento de falhas têm base de dados para funcionar.',
      libs: '<span class="code">threading</span> com Lock ou RLock e <span class="code">dataclasses</span> opcional. Nada de banco de dados e nada de rede aqui.',
      accept: ['Um teste concorrente mostra que o lock evita condição de corrida', 'O LB consegue pedir a lista de servidores somente com status UP', 'As docstrings explicam por que o acesso é seguro'] },

    c03: { col: 'backlog', user: null, prio: 'hi',
      title: 'Erguer o esqueleto concorrente do Load Balancer',
      desc: 'Implementar em <span class="code">lbal/lbal.py</span> o loop principal: bind na porta do LB, listen e, para cada nova conexão, disparar uma thread dedicada que repassa os dados ao servidor escolhido. A concorrência é requisito explícito do enunciado.',
      how: 'Baseie o loop no exemplo de servidor da aula: <span class="code">setsockopt(SO_REUSEADDR)</span>, aceitação em loop infinito e <span class="code">threading.Thread(target=handle_client, daemon=True)</span> por conexão. A função <span class="code">handle_client</span> chama a política escolhida, abre socket com o servidor selecionado e faz o repasse bidirecional dos dados até alguém encerrar. Política e lista de servidores entram por argumentos na inicialização.',
      solve: 'O LB é a entidade central que o enunciado define como intermediária entre clientes e servidores. A natureza concorrente, feita com threads, é o que permite atender várias requisições sem bloquear, pré requisito para gerar carga real e demonstrar as políticas.',
      libs: '<span class="code">socket</span>, <span class="code">threading</span> e <span class="code">argparse</code> para receber a política e os servidores na própria linha de comando.',
      accept: ['Diversos clientes simultâneos conectam sem bloqueio', 'A mensagem do cliente chega ao servidor e a resposta volta ao cliente', 'O log registra cada conexão aceita e cada despacho'] },

    c04: { col: 'backlog', user: null, prio: 'hi',
      title: 'Implementar as políticas Round Robin e Least Connections',
      desc: 'Implementar as duas políticas de escolha exigidas, ativadas uma por vez na inicialização do LB. Round Robin distribui conexões de forma sequencial e circular; Least Connections escolhe o servidor ativo com menos conexões abertas no momento.',
      how: 'Defina uma base <span class="code">Policy</span> com o método <span class="code">pick(tabela)</span> e uma classe por política. Round Robin usa um contador circular protegido por lock ou <span class="code">itertools.cycle</span>. Least Connections consulta a tabela do card de tabela e devolve entre os servidores com status UP aquele de menor contagem. Se nenhum servidor estiver de pé, rejeite a conexão com mensagem de erro.',
      solve: 'Atende literalmente o núcleo funcional do enunciado, que manda distribuir conexões para evitar sobrecarga de um único servidor pelas duas políticas, com apenas uma ativa por vez, definida na inicialização.',
      libs: '<span class="code">itertools</span> ou contador manual com lock para o Round Robin, além da tabela de servidores já construída.',
      accept: ['Com carga constante o Round Robin dividiu as conexões igualmente', 'Com durações variadas o Least Connections concentrou no servidor menos ocupado', 'Servidor com status DOWN nunca é escolhido'] },

    c05: { col: 'backlog', user: null, prio: 'md',
      title: 'Concorrência e derrubada controlada nos servidores',
      desc: 'Garantir que <span class="code">server/server.py</span> atenda vários clientes ao mesmo tempo com uma thread por conexão e ganhar um mecanismo para derrubar um servidor de forma abrupta, o que permite exercitar o monitoramento e a recuperação.',
      how: 'Adicione <span class="code">threading.Thread</span> por conexão no loop de aceitação e mantenha um contador de conexões ativas, que alimenta a política Least Connections. Para simular a falha, é possível encerrar o processo com força, por exemplo com <span class="code">sys.exit</span> ou <span class="code">kill</span>, sem fechar os sockets de forma ordenada, deixando a queda perceptível pelo monitor.',
      solve: 'Os servidores são o destino final do tráfego e o enunciado avisa que estão sujeitos a falhas. Este card constrói o lado que aceita carga concorrente e produz as falhas reais que fecham o ciclo de monitoramento e recuperação.',
      libs: '<span class="code">socket</span>, <span class="code">threading</span>, <span class="code">argparse</span> e <span class="code">os</code> para a queda abrupta.',
      accept: ['O servidor responde a vários clientes em paralelo', 'A queda abrupta fica detectável pelo monitor na rede', 'A contagem de conexões cai corretamente quando clientes saem'] },

    c06: { col: 'backlog', user: null, prio: 'hi',
      title: 'Monitor de saúde com checagem periódica dos servidores',
      desc: 'Implementar <span class="code">monitor/monitor.py</span>: um looping infinito que, a cada intervalo curto, tenta conectar TCP a cada servidor conhecido com timeout de poucos segundos e atualiza a tabela com UP quando responde e DOWN quando a conexão falha.',
      how: 'Use <span class="code">socket.create_connection((ip, porta), timeout=2)</span> a cada varredura, espaçada por <span class="code">time.sleep</code>. Conexão estabelecida e resposta recebida marcam UP; exceções como <span class="code">ConnectionRefusedError</span> e <span class="code">timeout</code> marcam DOWN. Como o monitor roda em processo separado do LB, combinem a forma de compartilhar a tabela, por exemplo gravando em arquivo JSON que a tabela lê, e documentem a escolha.',
      solve: 'O enunciado exige um sistema que verifique periodicamente quem está funcionando e atualize a tabela. Este card é a fonte da verdade sobre o status dos servidores e é o que impede o LB de mandar tráfego para servidores que caíram.',
      libs: '<span class="code">socket</span> com <span class="code">timeout</span>, <span class="code">time</span>, <span class="code">threading</span> para varrer servidores em paralelo e <span class="code">json</span> se o compartilhamento usar arquivo.',
      accept: ['Derrubar um servidor muda o status na tabela em no máximo um intervalo de checagem', 'O servidor que volta assume status UP automaticamente', 'Cada varredura fica registrada com marca de tempo'] },

    c07: { col: 'backlog', user: null, prio: 'md',
      title: 'Recuperação de falhas e recondução do tráfego',
      desc: 'Quando o monitor marca um servidor DOWN, o LB precisa parar de escolher esse destino e redistribuir as conexões entre os ativos. Quando o servidor volta, ele deve ser reintegrado. A estratégia exata é livre, desde que esteja documentada.',
      how: 'Least Connections já ignora servidores fora do ar porque consulta só status UP na tabela. Para Round Robin, ao dar a volta da lista, pule servidores marcados como DOWN. Envolva o <span class="code">connect</span> para o servidor em try e except: se a conexão falhar, tente o próximo servidor ativo e só retorne erro ao cliente se ninguém estiver de pé.',
      solve: 'Fecha o requisito de tratamento de falhas e recuperação do enunciado. É este card que torna o sistema resistente a ponto único de falha, uma das vantagens de um balanceador listadas na introdução do PDF.',
      libs: 'Somente a tabela e as políticas já implementadas, mais tratamento de <span class="code">OSError</span> no LB.',
      accept: ['Ao derrubar o servidor concentrador, as novas conexões vão para os demais', 'O LB não quebra quando tenta falar com um servidor caído', 'O README descreve a estratégia de recuperação escolhida'] },

    c08: { col: 'backlog', user: null, prio: 'hi',
      title: 'Gerador de carga com M clientes por K segundos',
      desc: 'Transformar <span class="code">client/client.py</span> em um gerador de carga: M clientes executam em paralelo, cada um mantém conexão com o LB por K segundos enviando dados continuamente. Por regra do enunciado, o cliente conecta somente ao LB, nunca direto aos servidores.',
      how: 'Argumentos <span class="code">m</span> e <span class="code">k</span> na linha de comando. Cada cliente é uma <span class="code">threading.Thread</span> que conecta no LB e fica enviando mensagens com pequenas pausas de <span class="code">time.sleep</span> até o tempo acabar. Para exercitar Least Connections, um parâmetro opcional sorteia a duração de cada cliente com <span class="code">random.randint</span>, criando conexões de durações variadas.',
      solve: 'O enunciado pede um script que simule um conjunto de clientes gerando carga suficiente para que as políticas de escolha apareçam. Sem este card não existe carga real e as duas políticas ficam impossíveis de demonstrar na defesa.',
      libs: '<span class="code">socket</span>, <span class="code">threading</span>, <span class="code">argparse</span>, <span class="code">time</span> e <span class="code">random</span>.',
      accept: ['Vinte clientes por dez segundos rodam sem travar', 'Os dados trafegam de verdade e aparecem nos logs', 'No código o cliente só conhece IP e porta do LB'] },

    c09: { col: 'backlog', user: null, prio: 'md',
      title: 'Logs com marca de tempo para sustentar a defesa',
      desc: 'Adicionar log com marca de tempo em todos os componentes, LB, monitor, servidores e clientes, registrando quem conectou, qual servidor recebia a conexão, quanto tempo durou e quanto tráfego passou. É a prova documental da defesa.',
      how: 'Use o módulo <span class="code">logging</span> com <span class="code">basicConfig</span> no nível INFO e um nome distinto por processo, como LB, MON e SRV com número. Configure o parâmetro <span class="code">format</span> com <span class="code">asctime</span> e <span class="code">name</span>. Se quiser, adicione <span class="code">FileHandler</span> para gravar em arquivo e manter o terminal limpo.',
      solve: 'A dica final do enunciado pede um log para depuração e análise durante a defesa. Com ele dá para mostrar à banca quantas conexões cada servidor atendeu e reconstruir incidentes de falha e recuperação.',
      libs: '<span class="code">logging</span> da biblioteca padrão, nenhuma dependência externa.',
      accept: ['Cada escolha de política registra o servidor selecionado', 'Os logs permitem contar conexões por servidor', 'Falhas e recuperações aparecem com marca de tempo'] },

    c10: { col: 'backlog', user: null, prio: 'lo',
      title: 'README completo e checklist final do enunciado',
      desc: 'Completar o <span class="code">README.md</span>, hoje com apenas duas linhas: arquitetura, comandos exatos para subir cada componente, exemplos de execução com trechos de log, as duas políticas testadas e a divisão de trabalho do grupo. Revisar o PDF item por item.',
      how: 'Escreva na raiz do repositório e teste os comandos copiando e colando, como a banca fará. Percorra o checklist: quantidade de servidores configurável, política configurável na inicialização, cliente conectando só ao LB, sockets TCP puros, execução nos servidores do DInf.',
      solve: 'Consolida a entrega: um README que qualquer pessoa da banca consegue seguir torna o trabalho executável e revível, e o checklist final garante que nenhum requisito do enunciado ficou de fora no apressar da última semana.',
      libs: 'Somente Markdown, sem dependências.',
      accept: ['O README é seguidável de ponta a ponta', 'Todos os requisitos do PDF conferidos por checklist', 'Commit final com tag de versão no repositório'] },
  };
}
