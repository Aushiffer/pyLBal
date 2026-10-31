#!/bin/python/env

import socket

MAX_LEN = 2048
QUEUE_LEN = 6

class Server:
    def __init__(self, port):
        self.set_port(port)
        self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def get_port(self):
        return self.__port

    def set_port(self, port):
        if port > 49151 and port < 65536:
            self.__port = port

    def setopt_socket(self):
        self.__socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def bind_socket(self):
        self.__socket.bind(("", self.__port))

    def start_listening(self, sz_queue):
        self.__socket.listen(sz_queue)
        print(f"[SERVER - PORT {self.__port}]: Aguardando conexões...")

    def accept_connection(self):
        connfd, client_addr = self.__socket.accept()
        print(f"[SERVER - PORT {self.__port}]: Conexão com cliente {client_addr}")

        return (connfd, client_addr)

    def recv_msg(self, connfd):
        msg_recv = connfd.recv(MAX_LEN).decode()

        return msg_recv

    def send_msg(self, msg, connfd):
        connfd.send(msg.encode())

    def close_socket(self):
        self.__socket.close()