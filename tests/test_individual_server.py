#!/bin/python/env

import sys, threading
from server.server import Server

if len(sys.argv) != 2:
    print(f"Uso: python3 -m tests.test_individual_server <porta> (Use apenas portas não-conflitantes dentro do LB)")
    sys.exit(1)

def attend_client(server: Server, connfd):
    """
        Atende um cliente (descrito por connfd) usando um servidor

        Entrada: Servidor e um descritor da conexão com o cliente
    """
    try:
        while True:
            msg = server.recv_msg(connfd)

            if not msg:
                break

            print(msg)
            server.send_msg(f"[SERVER, PORT {server.get_port()}] Pong", connfd)
    except OSError as os_err:
        print(f"[SERVER, PORT {server.get_port()}, ERRO] {os_err}")
    finally:
        connfd.close()

server = Server(int(sys.argv[1]))
server.bind_socket()
server.start_listening()

try:
    while True:
        connfd, addr = server.accept_connection()

        # Uma thread por cliente
        threading.Thread(target=attend_client, args=(server, connfd), daemon=True).start()
except KeyboardInterrupt:
    pass
finally:
    server.close_socket()