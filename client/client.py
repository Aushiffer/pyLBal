#!/bin/python/env

import socket

MAX_LEN = 2048

class Client:
    def __init__(self, host, port):
        self.set_host(host)
        self.set_port(port)
        self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def get_host(self):
        return self.__host

    def get_port(self):
        return self.__port

    def fileno(self):
        return self.__socket.fileno()

    def set_host(self, host):
        self.__host = host

    def set_port(self, port):
        if port <= 49151 or port >= 65536:
            raise ValueError(f"set_port(): {port} não é uma porta válida. Utilize portas em (49152-65535)")
    
        self.__port = port

    def establish_connection(self):
        self.__socket.connect((self.__host, self.__port))

    def send_msg(self, msg):
        self.__socket.send(msg.encode())

    def recv_msg(self):
        reply = self.__socket.recv(MAX_LEN).decode()

        return reply

    def close_socket(self):
        self.__socket.close()