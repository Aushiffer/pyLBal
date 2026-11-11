#!/bin/python/env

import threading
from server_table.table import ServerTable
from server.server import Server

class Monitor:
    def __init__(self, table: ServerTable, interval=5):
        self.__table = table
        self.__interval = interval
        self.__stop = threading.Event()

        self.update_server_table()

    @staticmethod
    def is_up(port):
        return Server.queue_size(port) is not None

    def update_server_table(self):
        for port in list(self.__table.get_servers().keys()):
            up = self.is_up(port)
            self.__table.set_status(port, "UP" if up else "DOWN")

    def start_monitoring(self):
        while not self.__stop.is_set():
            try:
                self.update_server_table()
            except Exception as e:
                print(f"[MONITOR]: Erro de atualização - {e}")
            
            self.__stop.wait(self.__interval)

    def start_monitor_thread(self):
        thr = threading.Thread(target=self.start_monitoring, daemon=True)
        thr.start()

    def stop(self):
        self.__stop.set()