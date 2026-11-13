#!/bin/python/env

import sys, threading, time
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

if num_servers < 0:
    raise ValueError("Número inválido de servidores")

table = ServerTable()

for i in range(num_servers):
    table.insert(Server(SERVER_BASE_PORT + i))

monitor = Monitor(table, MONITOR_INTERVAL)
monitor.update_server_table()
monitor.start_monitor_thread()

def show_table_in_thread():
    while True:
        table.show_table()
        print("\n")
        time.sleep(SHOW_TABLE_INTERVAL)

threading.Thread(target=show_table_in_thread, daemon=True).start()

lbal = LoadBalancer(table)

try:
    lbal.execute(bal_policy)
except KeyboardInterrupt:
    pass
finally:
    monitor.stop()