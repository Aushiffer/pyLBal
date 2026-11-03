#!/bin/python/env

# Lembrando: Precisamos de ambas as políticas de Round-Robin e Least Connections à disposição

from server.server import Server
from server_table.table import ServerTable

BASE_PORT = 50000

class LoadBalancer:
    def __init__(self, num_srvs, table: ServerTable):
        self.__server_list = []

        for i in range(num_srvs):
            srv = Server(BASE_PORT + i)

            self.__server_list.append(srv)
            table.insert(srv)

    def get_servers(self):
        return self.__server_list