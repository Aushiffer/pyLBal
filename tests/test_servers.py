#!/bin/python/env

import sys, threading, time

from server.server import Server

QUEUE_MAXLEN = 6
MSG_MAXLEN = 2048
LOAD_TIME = 4

def attend_client(server: Server, connfd):
    with connfd:
        msg = server.recv_msg(connfd, MSG_MAXLEN)
        print(msg)
        
        server.send_msg(f"[SERVER PORT - {server.get_port()}] Pong", connfd)
        time.sleep(LOAD_TIME)


server = Server(int(sys.argv[1]))
server.bind_socket()
server.start_listening(QUEUE_MAXLEN)

try:
    while True:
        connfd, addr = server.accept_connection()
        threading.Thread(target=attend_client, args=(server, connfd), daemon=True).start()
except KeyboardInterrupt:
    pass
finally:
    server.close_socket()