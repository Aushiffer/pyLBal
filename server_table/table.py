#!/bin/python/env

import threading, logging
from server.server import Server

logger = logging.getLogger(__name__)
logging.basicConfig(filename="./logs/table.log", encoding="utf-8", level=logging.DEBUG)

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
            logging.info(f"Status do servidor na porta {port} atualizado de {self.__status[port]} para {status}")
            self.__status[port] = status
        else:
            logging.error(f"ValueError, servidor com status inválido [{status}]")
            raise ValueError("Valor de status inválido. Use UP/DOWN")

    def register_opening(self, port):
        """
            Registra uma nova conexão ativa no servidor da porta dada

            Entrada: Porta do servidor
        """
        with self.__lock:
            self.__number_conns_servers[port] += 1
            logging.info(f"+1 conexão aberta para o servidor na porta {port}")

    def register_closure(self, port):
        """
            Registra o encerramento de uma conexão no servidor da porta dada

            Entrada: Porta do servidor
        """
        with self.__lock:
            num_conns_in_port = self.__number_conns_servers[port]

            if num_conns_in_port > 0:
                self.__number_conns_servers[port] -= 1
                logging.info(f"+1 conexão encerrada para o servidor na porta {port}")

    def insert(self, server: Server):
        port = server.get_port()
        self.__servers[port] = server.get_host()
        self.__number_conns_servers[port] = 0
        self.__status[port] = "DOWN"
        logging.info(f"Servidor de host {self.__servers[port]} escutando na porta {port} inserido na tabela")

    def show_table(self):
        print("\nTabela de servidores:\n\n")
        print(f"ip:porta | status | num_conexoes")

        for port, ip in list(self.__servers.items()):
            print(f"{ip}:{port} | {self.__status[port]} | {self.__number_conns_servers[port]}")

        print(f"\nConexões ativas no LB: {self.get_number_conns_lbal()}")