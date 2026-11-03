#!/bin/python/env

from server.server import Server
from server_table.table import ServerTable

BASE_PORT = 50000
QUEUE_MAXLEN = 6

class LoadBalancer:
    def __init__(self, num_srvs, table: ServerTable):
        self.__server_list: list[Server] = []
        self.__round_robin = 0

    def bind_foreach_server(self):
        for srv in self.__server_list:
            srv.bind_socket()

    def estabilish_connection_foreach_server(self):
        for srv in self.__server_list:
            srv.estabilish_connection(QUEUE_MAXLEN)