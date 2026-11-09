#!/bin/python/env

from server.server import Server
from server_table.table import ServerTable

LBAL_PORT = 49152
QUEUE_MAXLEN = 6
MSG_MAXLEN = 2048

class LoadBalancer:
    def __init__(self, table: ServerTable):
        self.__server_list: list[tuple[str, int]] = []
        self.__table = table
        self.__round_robin = 0

        # Socket Cliente <-> LB
        self.__client_listener = Server(LBAL_PORT)
        self.__client_listener.bind_socket()
        self.__client_listener.start_listening(QUEUE_MAXLEN)
        
        # Primeira inicialização da lista de servidores ativos
        self.update_server_list(table)

    def update_server_list(self, table: ServerTable):
        # LB só mexe em servidores ativos

        servers = self.__table.get_servers()
        status = self.__table.get_status()

        self.__server_list = [
            (servers[port], port)
            for port in list(servers)
            if status[port] == "UP"
        ]

    def do_round_robin(self):
        srv = self.__server_list[self.__round_robin % len(self.__server_list)]
        self.__round_robin += 1

        return srv

    def do_least_conns(self):
        conns = self.__table.get_number_conns_servers()
        srv_least = self.__server_list
        least_conns = conns.get(srv_least[1])

        for (ip, port) in self.__server_list:
            num_conns_current = conns.get(port, 0)

            if num_conns_current < least_conns:
                least_conns = num_conns_current
                srv_least = (ip, port)

        return srv_least