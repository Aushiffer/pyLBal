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
            self.__number_conns_servers[port] += 1

    def register_closure(self, port):
        """
            Registra o encerramento de uma conexão no servidor da porta dada

            Entrada: Porta do servidor
        """
        with self.__lock:
            num_conns_in_port = self.__number_conns_servers[port]

            if num_conns_in_port > 0:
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
        print("\n\nTabela de servidores:\n\n")
        print(f"ip:porta | status | num_conexoes")

        for port, ip in list(self.__servers.items()):
            print(f"{ip}:{port} | {self.__status[port]} |{self.__number_conns_servers[port]}")

        print(f"\nConexões ativas no LB: {self.get_number_conns_lbal()}")