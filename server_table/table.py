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

    def get_number_conns_servers(self):
        return self.__number_conns_servers

    def get_servers(self):
        return self.__servers

    def get_status(self):
        return self.__status

    def insert(self, server: Server):
        port = server.get_port()
        self.__servers[port] = server.get_host()
        self.__number_conns_servers[port] = 0
        self.__status[port] = "UP"

    def remove(self, port):
        self.__number_conns_servers.pop(port)
        self.__status.pop(port)
        
        return self.__servers.pop(port)

    def show_table(self):
        print(self.__servers)