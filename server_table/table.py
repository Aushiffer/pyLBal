#!/bin/python/env

import threading
from server.server import Server

class ServerTable:
    def __init__(self):
        self.__number_conns_servers = {}
        self.__servers = {}
        self.__status = {}
        self.__lock = threading.Lock()

    def get_number_conns_lbal(self):
        return sum(list(self.__number_conns_servers.values()))

    def get_number_conns_servers(self):
        return self.__number_conns_servers

    def set_number_conns_servers(self, port, num_conns):
        if port in self.__number_conns_servers and num_conns >= 0:
            self.__number_conns_servers[port] = num_conns

    def get_servers(self):
        return self.__servers

    def get_status(self):
        return self.__status

    def set_status(self, port, status):
        if status == "UP" or status == "DOWN":
            self.__status[port] = status
        else:
            raise ValueError("Valor de status inválido. Use UP/DOWN")

    def register_opening(self, port):
        """
            Registra uma nova conexão ativa no servidor da porta dada

            Entrada: Porta do servidor
        """
        with self.__lock:
            self.__number_conns_servers[port] = self.__number_conns_servers.get(port, 0) + 1

    def register_closure(self, port):
        """
            Registra o encerramento de uma conexão no servidor da porta dada

            Entrada: Porta do servidor
        """
        with self.__lock:
            if self.__number_conns_servers.get(port, 0) > 0:
                self.__number_conns_servers[port] -= 1

    def insert(self, server: Server):
        port = server.get_port()
        self.__servers[port] = server.get_host()
        self.__number_conns_servers[port] = 0
        self.__status[port] = "DOWN"

    def update_status(self, port, status):
        if status == "UP" or status == "DOWN":
            self.__status[port] = status
        else:
            raise ValueError("Status inválido, use UP/DOWN")

    def show_table(self):
        print("Tabela de servidores: \n")

        for ip, port in self.__servers.items():
            print(f"{ip}:{port} {self.__status[port]} num_conexoes: {self.__number_conns_servers[port]}")

        print(f"Número de conexões ativas no LB: {self.get_number_conns_lbal()}")