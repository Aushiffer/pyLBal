#!/bin/python/env

from server.server import Server
from server_table.table import ServerTable

LBAL_PORT = 65000
QUEUE_MAXLEN = 6
MSG_MAXLEN = 2048

class LoadBalancer:
    def __init__(self, table: ServerTable):
        self.__server_list: list[Server] = []
        self.__round_robin = 0

        # Socket Cliente <-> LB
        self.__client_listener = Server(LBAL_PORT)
        self.__client_listener.bind_socket()
        self.__client_listener.start_listening(QUEUE_MAXLEN)
        
        # Primeira inicialização da lista de servidores ativos
        self.update_server_list(table)

    def update_server_list(self, table: ServerTable):
        # LB só mexe em servidores ativos
        self.__server_list = [
            srv for srv in self.__server_list
            if table.get_status()[srv.get_port()] == "UP"
        ]