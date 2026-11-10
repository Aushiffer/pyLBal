#!/bin/python/env

import threading, select
from client.client import Client
from server.server import Server
from server_table.table import ServerTable

LBAL_PORT = 65000
QUEUE_MAXLEN = 6
MSG_MAXLEN = 2048

class LoadBalancer:
    def __init__(self, table: ServerTable):
        self.__server_list: list[tuple[str, int]] = []
        self.__round_robin = 0
        self.__table = table

        # Socket Cliente <-> LB
        self.__client_listener = Server(LBAL_PORT)
        self.__client_listener.bind_socket()
        self.__client_listener.start_listening(QUEUE_MAXLEN)
        
        # Primeira inicialização da lista de servidores ativos
        self.update_server_list()

    def update_server_list(self):
        # LB só mexe em servidores ativos

        servers = self.__table.get_servers()

        self.__server_list = [
            (servers[port], port)
            for port in list(servers.keys())
            if self.__table.get_status()[port] == "UP"
        ]

    def do_round_robin(self):
        server = self.__server_list[self.__round_robin % len(self.__server_list)]
        self.__round_robin += 1

        return server

    def do_least_conns(self):
        num_conns = self.__table.get_number_conns_servers()
        lc_candidate = self.__server_list[0]
        lc_candidate_port = lc_candidate[1]
        least_conns = num_conns.get(lc_candidate_port, 0)

        for (ip, port) in self.__server_list:
            num_conns_current = num_conns.get(port, 0)

            if num_conns_current < least_conns:
                least_conns = num_conns_current
                lc_candidate = (ip, port)

        return lc_candidate

    def start_client_thread(self, client: Client, server: Server):
        self.__table.register_opening(server.get_port())

        thr = threading.Thread(target=self.connect_client, args=(client, server),daemon=True)
        thr.start()

    def connect_client(self, client: Client, server: Server):
        pass