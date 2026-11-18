#!/bin/python/env

import sys, threading, time
from server.server import Server

SERVER_BASE_PORT = 60000

if len(sys.argv) != 2:
    print(f"Uso: python3 -m tests.test_servers <num_servidores>")
    sys.exit(1)

def attend_client(server: Server, connfd):
    """
        Atende um cliente usando um servidor, recebendo uma msg. pela conexão estabelecida
        e enviando uma msg. de confirmação como resposta

        Entrada: Servidor e um descritor da conexão estabelecida
    """
    try:
        while True:
            msg = server.recv_msg(connfd)

            if not msg:
                break

            print(msg)
            server.send_msg(f"[SERVER, PORT {server.get_port()}] Pong", connfd)
    except OSError:
        pass
    finally:
        connfd.close()

def attend_foreach_server(server: Server):
    """
        Aceita conexões e atende clientes em uma nova thread. O método será usado em cada
        um dos servidores, com uma thread para cada.
    """
    while True:
        try:
            connfd, _ = server.accept_connection()
        except OSError:
            return
        
        threading.Thread(target=attend_client, args=(server, connfd), daemon=True).start()

num_servers = int(sys.argv[1])
servers: list[Server] = []

for i in range(num_servers):
    server = Server(SERVER_BASE_PORT + i)
    server.bind_socket()
    server.start_listening()
    servers.append(server)

    # Cria uma thread para cada servidor atender seus clientes
    threading.Thread(target=attend_foreach_server, args=(server,), daemon=True).start()

try:
    while True:
        # Pequeno intervalo para não ocorrer broken pipe e melhorar
        # visualização dos testes
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    for server in servers:
        server.close_socket()