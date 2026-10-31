#!/bin/python/env

# Talvez seja interessante criar uma classe server

import socket, sys

MAX_LEN = 2048
QUEUE_LEN = 6

if len(sys.argv) != 2:
    print(f"Uso: {sys.argv[0]} <porta>")
    sys.exit(1)

port = int(sys.argv[1])
sockfd = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

sockfd.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sockfd.bind(("", port))
sockfd.listen(QUEUE_LEN)
print("[SERVER]: Aguardando conexões...")

while True:
    connfd, client_addr = sockfd.accept()
    print(f"[SERVER] Conexão com cliente: {client_addr}")

    msg = connfd.recv(MAX_LEN).decode()
    print(f"[SERVER] msg: {msg}")

    reply = f"msg accpt - \"{msg}\""
    connfd.send(reply.encode())

    connfd.close()
    print("[SERVER] Conexão encerrada\n")