#!/bin/python/env

import server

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

    def insert(self, ip, port):
        self.__servers.update({port, ip})

    def remove(self, port):
        self.__servers.pop(port)

    def show_table(self):
        print(self.__servers)