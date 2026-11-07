#!/bin/python/env

from server.server import Server

class ServerTable:
    def __init__(self):
        self.__number_conns_lbal = 0
        self.__number_conns_servers = {}
        self.__servers = {}
        self.__status = {}

    def get_number_conns_lbal(self):
        return self.__number_conns_lbal

    def set_number_conns_lbal(self, num_conns):
        if num_conns >= 0:
            self.__number_conns_lbal = num_conns

    def get_number_conns_servers(self):
        return self.__number_conns_servers

    def set_number_conns_servers(self, num_conns):
        if num_conns >= 0:
            self.__number_conns_servers = num_conns

    def get_servers(self):
        return self.__servers

    def get_status(self):
        return self.__status

    def set_status(self, port, status):
        if status == "UP" or status == "DOWN":
            self.__status[port] = status
        else:
            raise ValueError("Valor de status inválido. Use UP/DOWN")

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
        print(self.__servers)