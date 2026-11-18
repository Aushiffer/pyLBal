#!/bin/python/env

import os, sys, threading, time, logging
from server.server import Server
from server_table.table import ServerTable
from lbal.lbal import LoadBalancer
from monitor.monitor import Monitor

SERVER_BASE_PORT = 60000
MONITOR_INTERVAL = 2
SHOW_TABLE_INTERVAL = 2

def config_logger(name, filename):
    """
        Liga o logger de um pacote e seus módulos a um arquivo de saída

        Entrada: Caminho do arquivo de log de saída
    """
    # Detalhe: delay=True faz o log ser criado apenas quando houver necessidade de escrita, mas se for False funciona mesmo assim
    handler = logging.FileHandler(filename, encoding="utf-8", delay=True)
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%d-%m-%Y %H:%M:%S"))

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)

    # Não propagar para os filhos do logger na hierarquia, a fim de evitar duplicação de logs nos arquivos
    logger.propagate = False

if len(sys.argv) != 3:
    print(f"Uso: python3 {sys.argv[0]} <roundrobin | leastconns> <num_servidores>")
    sys.exit(1)

bal_policy = sys.argv[1]
num_servers = int(sys.argv[2])

os.makedirs("./logs", exist_ok=True)

for (module, file) in [
    ("__main__", "./logs/main.log"),
    ("server_table", "./logs/table.log"),
    ("lbal", "./logs/lbal.log"),
    ("monitor", "./logs/monitor.log")
]:
    config_logger(module, file)

logger = logging.getLogger(__name__)

if num_servers < 1:
    logging.error("ValueError de número de servidores")
    raise ValueError("Número inválido de servidores")

table = ServerTable()

for i in range(num_servers):
    table.insert(Server(SERVER_BASE_PORT + i))

logger.info("Iniciando monitor")
monitor = Monitor(table, MONITOR_INTERVAL)
monitor.start_monitor_thread()

def show_table_in_thread():
    while True:
        table.show_table()
        time.sleep(SHOW_TABLE_INTERVAL)

# O programa precisa continuar enquanto exibe a tabela
threading.Thread(target=show_table_in_thread, daemon=True).start()

logger.info("Iniciando balanceador")
lbal = LoadBalancer(table)

try:
    logger.info(f"Acionando política {bal_policy}")
    lbal.execute(bal_policy)
except KeyboardInterrupt:
    logger.warning("Execução interrompida pelo usuário")
    pass
finally:
    # Faz monitoramento parar na thread dele
    monitor.stop()