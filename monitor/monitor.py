#!/bin/python/env

import threading, logging
from server_table.table import ServerTable
from server.server import Server

logger = logging.getLogger(__name__)

class Monitor:
    """
        Classe que representa um Monitor
        Conta com uma tabela de servidores, um intervalo de tempo para
        atualização da tabela e uma flag para indicar continuidade
        do monitoramento da tabela
    """
    def __init__(self, table: ServerTable, interval):
        self.__table = table
        self.__interval = interval
        self.__stop = threading.Event()

        logger.info("Inicializando tabela")
        self.update_server_table()

    @staticmethod
    def is_up(port):
        """
            Devolve um booleano que indica se há sockets
            escutando na porta dada

            Entrada: Uma porta
            Saída: True se existe um socket escutando na porta
            e False caso contrário
        """
        return Server.queue_size(port) is not None

    def update_server_table(self):
        """
            Atualiza o status de um servidor na tabela
            conforme o resultado de is_up() para sua respectiva
            porta
        """
        for port in list(self.__table.get_servers().keys()):
            up = self.is_up(port)
            self.__table.set_status(port, "UP" if up else "DOWN")

    def start_monitoring(self):
        """
            Método de monitoramento da tabela, que atualiza seus
            status de disponibilidade periodicamente e para
            o monitoramento quando __stop é ativada por alguma thread,
            idealmente a que está no programa principal
        """
        while not self.__stop.is_set():
            try:
                self.update_server_table()
            except Exception as e:
                logger.error(f"Exceção {e} capturada")
            
            self.__stop.wait(self.__interval)

    def start_monitor_thread(self):
        """
            Monitora e atualiza a tabela de servidores em uma nova thread
        """
        logger.info("Criando thread de monitoramento")
        thr = threading.Thread(target=self.start_monitoring, daemon=True)
        thr.start()

    def stop(self):
        """
            Ativa __stop, parando o monitoramento independentemente da thread que chamou este método
        """
        logger.info("Flag __stop ativada, parando monitoramento")
        self.__stop.set()