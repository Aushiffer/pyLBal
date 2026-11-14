#!/bin/python/env

import sys, threading, time, logging
from server.server import Server
from server_table.table import ServerTable
from lbal.lbal import LoadBalancer
from monitor.monitor import Monitor

SERVER_BASE_PORT = 60000
MONITOR_INTERVAL = 3
SHOW_TABLE_INTERVAL = 2

if len(sys.argv) != 3:
    print(f"Uso: python3 {sys.argv[0]} <roundrobin | leastconns> <num_servidores>")
    sys.exit(1)

bal_policy = sys.argv[1]
num_servers = int(sys.argv[2])

logger = logging.getLogger(__name__)
logging.basicConfig(filename="./logs/main.log", encoding="utf-8", level=logging.DEBUG)

if num_servers < 0:
    logging.error("ValueError de número de servidores")
    raise ValueError("Número inválido de servidores")

table = ServerTable()

for i in range(num_servers):
    table.insert(Server(SERVER_BASE_PORT + i))

logger.info("Iniciando monitor")
monitor = Monitor(table, MONITOR_INTERVAL)

logger.info("Iniciando monitoramento da tabela")
monitor.start_monitor_thread()

def show_table_in_thread():
    while True:
        table.show_table()
        print("\n")
        time.sleep(SHOW_TABLE_INTERVAL)

threading.Thread(target=show_table_in_thread, daemon=True).start()

logger.info("Iniciando balanceador")
lbal = LoadBalancer(table)

try:
    logger.info(f"Executando balanceador com política {bal_policy}")
    lbal.execute(bal_policy)
except KeyboardInterrupt:
    logger.warning("Execução interrompida pelo usuário")
    pass
finally:
    logger.info("Parando monitoramento e encerrando o programa")
    monitor.stop()