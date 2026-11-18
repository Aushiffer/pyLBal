#!/bin/python/env

import sys, threading, time
from client.client import Client

LBAL_PORT = 65000
SEND_AND_REPLY_INTERVAL = 2

if len(sys.argv) != 3:
    print(f"Uso: python3 -m tests.test_clients <num_clientes> <tempo_exec>")
    sys.exit(1)

num_clients = int(sys.argv[1])
time_foreach_client = int(sys.argv[2])

def make_request(req):
    client = None

    try:
        # Pelo que foi dito em sala, vai ser tudo na mesma máquina,
        # então todo cliente usa endereço de loopback
        client = Client("127.0.0.1", LBAL_PORT)
        client.establish_connection()

        # time.monotonic() cria um relógio monotônico (nunca decresce)
        # então o limite vai ser o instante da instrução somado
        # com o tempo dado pelo arg. da linha de comando pq a diferença
        # faz o tempo desejado
        time_limit = time.monotonic() + time_foreach_client

        while time.monotonic() < time_limit:
            client.send_msg(f"[CLIENT {req}, PORT {client.get_port()}] Ping")
            reply = client.recv_msg()

            if not reply:
                # Assumimos aqui que resposta vazia implica em encerramento
                print(f"[CLIENT {req}] Conexão encerrada")
                break

            print(reply)
            time.sleep(SEND_AND_REPLY_INTERVAL)
        
        client.close_socket()
    except OSError as os_err:
        print(f"[CLIENT {req}, ERRO] {os_err}")
    finally:
        if client is not None:
            client.close_socket()

threads = []

for i in range(num_clients):
    thr = threading.Thread(target=make_request, args=(i,), daemon=True)
    thr.start()

    # Precisa pro join() logo ali embaixo
    threads.append(thr)

for thr in threads:
    # Garantia de que o programa não encerra antes das threads terminarem de rodar
    thr.join()