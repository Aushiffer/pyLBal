#!/bin/python/env

import sys, threading, time
from server.server import Server
from server_table.table import ServerTable
from lbal.lbal import LoadBalancer
from monitor.monitor import Monitor

SERVER_BASE_PORT = 60000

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

table.show_table()

monitor = Monitor(table)
monitor.update_server_table()
monitor.start_monitor_thread()

lbal = LoadBalancer(table)
lbal.execute(bal_policy)