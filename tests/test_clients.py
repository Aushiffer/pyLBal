#!/bin/python/env

import sys, threading, time
from client.client import Client

LBAL_PORT = 65000
START_THREAD_INTERVAL = 5
CLIENT_TIME = 10

if len(sys.argv) != 2:
    print(f"Uso: python3 {sys.argv[0]} <num_clientes>")
    sys.exit(1)

num_clients = int(sys.argv[1])

def make_request(req):
    try:
        client = Client("127.0.0.1", LBAL_PORT)
        client.establish_connection()
        client.send_msg(f"[CLIENT {req}, PORT - {client.get_host()}] Ping")
        
        reply = client.recv_msg()
        time.sleep(CLIENT_TIME)
        client.close_socket()
    
        if reply:
            print(reply)
        else:
            print(f"[CLIENT {req}] Conexão encerrada")
    except OSError as os_err:
        print(f"[CLIENT {req}, ERRO] {os_err}")


for i in range(num_clients):
    threading.Thread(target=make_request, args=(i,), daemon=True).start()
    time.sleep(START_THREAD_INTERVAL)