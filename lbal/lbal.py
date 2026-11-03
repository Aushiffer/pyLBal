#!/bin/python/env

# Lembrando: Precisamos de ambas as políticas de Round-Robin e Least Connections à disposição

from server.server import Server
from server_table.table import ServerTable

BASE_PORT = 50000
QUEUE_MAXLEN = 6

class LoadBalancer:
    def __init__(self, num_srvs, table: ServerTable):
        self.__server_list: list[Server] = []
        self.__round_robin_idx = 0

        for i in range(num_srvs):
            srv = Server(BASE_PORT + i)

            self.__server_list.append(srv)
            table.insert(srv)

    def setup_foreach_server(self):
        for srv in self.__server_list:
            srv.bind_socket()

    def estabilish_connection_foreach_server(self):
        for srv in self.__server_list:
            srv.estabilish_connection(QUEUE_MAXLEN)