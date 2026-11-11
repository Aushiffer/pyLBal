import sys, threading, time
from client.client import Client
from server_table.table import ServerTable
from lbal.lbal import LoadBalancer
from monitor.monitor import Monitor

if len(sys.argv) != 2:
    print(f"Uso: {sys.argv[0]} <roundrobin | leastconns>")
    sys.exit(1)

bal_policy = sys.argv[1]

if bal_policy != "roundrobin" and bal_policy != "leastconns":
    raise ValueError("Política de balanceamento do LB inválida. Use 'roundrobin' ou 'leastconns'")

table = ServerTable()
# ...

monitor = Monitor(table)
# ...

lbal = LoadBalancer(table)
# ...