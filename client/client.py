#!/bin/python/env

# Talvez seja interessante criar uma classe client

import socket, sys

MAX_LEN = 2048

if len(sys.argv) != 3:
    print(f"Uso: {sys.argv[0]} <host> <porta>")
    sys.exit(1)

host = sys.argv[1]
port = int(sys.argv[2])

# Socket TCP com IPv4
sockfd = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sockfd.connect((host, port))

msg = input("[CLIENT] msg: ")
sockfd.send(msg.encode())

reply = sockfd.recv(MAX_LEN).decode()
print(f"[CLIENT] reply: {reply}")

sockfd.close()