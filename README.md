# pyLBal: Trabalho Prático da disciplina de Redes de Computadores 2 (BCC - UFPR)

Sistema completo de balanceamento de cargas usando apenas sockets TCP puros, sem bibliotecas de rede adicionais. Entre M clientes que geram carga e N servidores que a recebem existe um Load Balancer (LB) concorrente: a cada nova conexão ele consulta a tabela de servidores e escolhe um destino usando a política configurada na inicialização, sendo Round Robin (distribuição sequencial circular) ou Least Connections (o servidor com menos conexões abertas no momento).

Como servidores estão sujeitos a falhas, um sistema de monitoramento faz checagens periódicas e atualiza a tabela com o status UP ou DOWN de cada servidor. O LB só escolhe servidores ativos, e a recuperação de um servidor deve reintegrá-lo ao rodízio. O cliente conhece apenas IP e porta do LB, a concorrência é obrigatória no LB e nos servidores, e a quantidade de servidores e a política podem variar porque são escolhidas na inicialização.

## Arquitetura

```
  cliente 1..M ──dados──▶ ┌─────────────┐ ──dados──▶ servidor 1 (60000)
                          │ Load        │              ▲
  cliente 1..M ──dados──▶ │ Balancer    │ ──dados──▶ servidor 2 (60001)
                          │ (65000)     │              ▲
                          └──────┬──────┘ ──dados──▶ servidor N (60000+N-1)
                                 │ lê status   ▲
                          ┌──────▼──────┐       │ atualiza UP/DOWN
                          │ Tabela de   ├───────┘
                          │ servidores  │
                          └──────▲──────┘
                                 │ checagem periódica
                          ┌──────┴──────┐
                          │ Monitor     │
                          └─────────────┘
```

Componentes (todos em Python 3, biblioteca padrão):

| Componente | Arquivo | Papel |
|---|---|---|
| Programa principal | `pyLBal.py` | Sobe tabela + monitor + LB em um único processo |
| Load Balancer | `lbal/lbal.py` | Aceita clientes (thread por conexão), escolhe servidor pela política e repassa os dados com `select` |
| Servidor | `server/server.py` + `tests/test_servers.py` | Socket TCP em escuta; atende múltiplos clientes em paralelo (thread por conexão) e responde `Pong` |
| Monitor | `monitor/monitor.py` | A cada `MONITOR_INTERVAL` (3s) verifica se cada servidor está em escuta e atualiza a tabela |
| Tabela | `server_table/table.py` | Estado compartilhado protegido por `threading.Lock` |
| Gerador de carga | `tests/test_clients.py` | M clientes em paralelo, cada um conectado por K segundos |

## Como executar

Pré-requisito: Python 3.6+. Os comandos abaixo assumem que você está na raiz do repositório. Os scripts dentro de `tests/` importam módulos do projeto, então precisam de `PYTHONPATH=.`.

**1. Suba o LB (com monitor e tabela):**

```bash
python3 pyLBal.py <roundrobin | leastconns> <num_servidores>
# exemplo: python3 pyLBal.py leastconns 3
```

O LB escuta na porta 65000 e registra os N servidores nas portas `60000, 60001, ..., 60000+N-1` da máquina onde o `pyLBal.py` roda.

**2. Suba cada servidor (um processo por servidor, em outra aba ou máquina):**

```bash
PYTHONPATH=. python3 tests/test_servers.py <porta>
# exemplo: PYTHONPATH=. python3 tests/test_servers.py 60000
```

Até ~3 segundos depois de cada servidor abrir, o monitor o marca como `UP` e ele entra no rodízio.

**3. Gere carga (M clientes por K segundos):**

```bash
PYTHONPATH=. python3 tests/test_clients.py <ip_lb> <porta_lb> <m> <k> [--aleatorio]
# exemplo: PYTHONPATH=. python3 tests/test_clients.py 127.0.0.1 65000 20 10
```

Com `--aleatorio`, cada cliente recebe uma duração sorteada entre 1 e K segundos — cenário recomendado para demonstrar a política Least Connections.

O gerador de carga pode rodar em outra máquina: basta passar o IP da máquina onde o `pyLBal.py` está. O cliente **só** conhece IP e porta do LB (requisito do enunciado).

## Políticas de escolha

- **Round Robin** (`roundrobin`): a cada nova conexão o próximo servidor ativo da lista é escolhido, de forma circular. A lista só contém servidores `UP`, então servidores caídos são pulados automaticamente.
- **Least Connections** (`leastconns`): entre os servidores `UP`, escolhe o que tem menos conexões abertas registradas na tabela no momento.

Apenas uma política fica ativa por vez, definida na inicialização do LB.

## Tabela de servidores

A tabela (`server_table/table.py`) guarda, por servidor: endereço IP, porta, quantidade de conexões ativas e status (`UP`/`DOWN`), além do número total de conexões mantidas pelo LB. Todas as escritas concorrentes passam por um `threading.Lock`. Ela é impressa no terminal do `pyLBal.py` a cada 2 segundos:

```
Tabela de servidores:

ip:porta | status | num_conexoes
10.132.122.52:60000 | UP | 0
10.132.122.52:60001 | DOWN | 0

Conexões ativas no LB: 0
```

## Monitoramento

O monitor não abre conexões de dados: verifica, a cada 3 segundos, se existe um socket em estado `LISTEN` em cada porta registrada, lendo `/proc/net/tcp` (`Server.queue_size`). Porta sem socket em escuta → `DOWN`; porta em escuta → `UP`. A decisão de usar `/proc/net/tcp` evita tráfego de controle extra e evita o monitor competir com a fila de `accept()` dos servidores.

## Tratamento de falhas e recuperação

- **Detecção:** o monitor marca `DOWN` em no máximo um intervalo de checagem (3s) após uma queda abrupta (ex.: `kill` no processo do servidor).
- **No despacho:** o LB só escolhe entre servidores `UP`. Se o `connect` para o servidor escolhido falhar mesmo assim, ele marca o servidor como `DOWN` imediatamente (antecipando o monitor) e tenta o próximo servidor ativo.
- **Recusa:** se nenhum servidor estiver de pé, o cliente recebe `[LBAL] Conexão recusada: Nenhum servidor disponível no momento` e a conexão é encerrada.
- **Reintegração:** basta reiniciar o servidor na mesma porta; o monitor o marca `UP` no intervalo seguinte e ele volta ao rodízio das duas políticas.

## Protocolo de dados

As mensagens são texto simples (UTF-8) com até 2048 bytes (`MSG_MAXLEN`), enviadas em um único `send()`. O servidor responde `[SERVER PORT - <porta>] Pong`; o LB repassa a resposta de volta ao cliente. O LB faz o repasse bidirecional com `select`, atendendo cada cliente em uma thread dedicada.

## Exemplo de execução

LB com `leastconns`, 2 servidores e 10 clientes com durações sorteadas:

```
# terminal 1
$ python3 pyLBal.py leastconns 2

# terminal 2 e 3
$ PYTHONPATH=. python3 tests/test_servers.py 60000
$ PYTHONPATH=. python3 tests/test_servers.py 60001

# terminal 4
$ PYTHONPATH=. python3 tests/test_clients.py 127.0.0.1 65000 10 4 --aleatorio
18:08:32 [CLIENTES] INFO: Iniciando 20 clientes por 6.0s no LB 127.0.0.1:65000
18:08:32 [CLIENT-1] INFO: Conectado ao LB 127.0.0.1:65000 por 2.0s
18:08:32 [CLIENT-0] INFO: Conectado ao LB 127.0.0.1:65000 por 6.0s
18:08:32 [CLIENT-2] INFO: Conectado ao LB 127.0.0.1:65000 por 3.0s
18:08:43 [CLIENT-19] INFO: Encerrando apos 2 mensagens
18:08:43 [CLIENTES] INFO: Todos os 20 clientes encerrados
```

No terminal do LB, cada despacho é registrado:

```
[LBAL]: Cliente ('127.0.0.1', 35634) conectado com servidor ('10.132.122.52', 60000)
[LBAL]: Cliente ('127.0.0.1', 35644) conectado com servidor ('10.132.122.52', 60001)
```

## Cenários de teste para a defesa

1. **Round Robin:** 2 servidores UP + carga constante de M clientes → despachos alternados entre as portas no log do LB.
2. **Least Connections:** carga com `--aleatorio` (durações variadas) → novas conexões vão para o servidor com menos conexões abertas.
3. **Falha:** derrubar um servidor (`kill`) → tabela marca `DOWN` em ≤3s, novas conexões vão para os restantes; com todos DOWN, o cliente recebe a mensagem de recusa.
4. **Recuperação:** reiniciar o servidor na mesma porta → `UP` em ≤3s e volta ao rodízio.

## Divisão de trabalho

<!-- TODO (equipe): completar a parte da Maria conforme a divisão combinada -->

- **Caio (Kaio):** base TCP e classe `Client`/`Server`, tabela de servidores com acesso protegido, políticas de escolha, esqueleto concorrente do LB, monitor via `/proc/net/tcp`, sistema de logs.
- **Gustavo:** tratamento de falhas no LB (retry no próximo servidor ativo e recusa com mensagem), gerador de carga M×K com durações sorteadas, README.
- **Maria:** TODO

## Checklist do enunciado

- [x] Quantidade N de servidores configurável na inicialização (`pyLBal.py <politica> <N>`)
- [x] Política do LB configurável na inicialização (`roundrobin` | `leastconns`)
- [x] Cliente conhece somente IP e porta do LB
- [x] LB concorrente (thread por conexão) e servidor concorrente (thread por conexão)
- [x] Monitoramento periódico com atualização da tabela (UP/DOWN)
- [x] Tratamento de falhas com recuperação e reintegração ao rodízio
- [x] Tabela com total de conexões, conexões por servidor, IP/porta e status
- [x] Apenas sockets TCP da biblioteca padrão (sem bibliotecas de rede extras)
- [x] Gerador de carga com M clientes por K segundos
- [x] Executável nos servidores do DInf (Python 3 da biblioteca padrão, `PYTHONPATH=.` nos scripts de `tests/`)
