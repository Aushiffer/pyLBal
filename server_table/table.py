#!/bin/python/env

class ServerTable:
    def __init__(self):
        self.__number_conns_lbal = 0
        self.__number_conns_servers = []
        self.__servers = {}
        self.__server_status = {}