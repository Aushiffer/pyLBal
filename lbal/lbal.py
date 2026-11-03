#!/bin/python/env

from server.server import Server
from server_table.table import ServerTable

LBAL_PORT = 65000
QUEUE_MAXLEN = 6

class LoadBalancer:
    def __init__(self, table: ServerTable):
        self.__server_list: list[Server] = []
        self.__round_robin = 0

        # Socket Cliente <-> LB
        self.__client_listener = Server(LBAL_PORT)
        self.__client_listener.bind_socket()
        self.__client_listener.estabilish_connection(QUEUE_MAXLEN)

        status = table.get_status()

        for port in status.keys():
            if status[port] == "UP":
                self.__server_list.append(Server(port))

    def bind_foreach_server(self):
        for srv in self.__server_list:
            srv.bind_socket()

    def update_server_list(self, table: ServerTable):
        self.__server_list = [
            srv for srv in self.__server_list
            if table.get_status()[srv.get_port()] == "UP"
        ]