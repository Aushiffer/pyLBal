#!/bin/python/env

import threading, select, socket, logging
from client.client import Client
from server.server import Server
from server_table.table import ServerTable

LBAL_PORT = 65000

logger = logging.getLogger(__name__)

class LoadBalancer:
    def __init__(self, table: ServerTable):
        self.__server_list: list[tuple[str, int]] = []
        self.__round_robin = 0
        self.__table = table

        # Socket Cliente <-> LB
        logger.info("Inicializando canal de comunicação com o cliente")
        self.__client_listener = Server(LBAL_PORT)
        self.__client_listener.bind_socket()
        self.__client_listener.start_listening()
        
        # Primeira inicialização da lista de servidores ativos
        logger.info("Inicializando lista de servidores local")
        self.update_server_list()

    def update_server_list(self):
        servers = self.__table.get_servers()

        self.__server_list = [
            (servers[port], port)
            for port in list(servers.keys())
            if self.__table.get_status()[port] == "UP"
        ]

    def do_round_robin(self):
        server = self.__server_list[self.__round_robin % len(self.__server_list)]
        self.__round_robin += 1

        logger.info(f"Servidor escolhido por roundrobin: {server}; __round_robin atual: {self.__round_robin}")
        return server

    def do_least_conns(self):
        num_conns = self.__table.get_number_conns_servers()
        lc_candidate = self.__server_list[0]
        lc_candidate_port = lc_candidate[1]
        least_conns = num_conns.get(lc_candidate_port, 0)

        for (ip, port) in self.__server_list:
            num_conns_current = num_conns.get(port, 0)

            if num_conns_current < least_conns:
                least_conns = num_conns_current
                lc_candidate = (ip, port)

        logger.info(f"Servidor escolhido por leastconns: {lc_candidate}")
        return lc_candidate

    def start_client_thread(self, client: socket.socket, server: tuple[str, int]):
        server_port = server[1]

        logger.info(f"Registrando abertura de nova conexão na porta {server_port}")
        self.__table.register_opening(server_port)

        thr = threading.Thread(target=self.connect_client, args=(client, server), daemon=True)
        thr.start()

    def connect_client(self, client: socket.socket, server: tuple[str, int]):
        server_host = server[0]
        server_port = server[1]
        lb = None
        
        try:
            lb = Client(server_host, server_port) # Client -> LB -> Server

            logger.info("Fazendo ponte entre cliente e LB")
            lb.establish_connection()

            logger.info("Encaminhando mensagem")
            self.forward(client, lb)
        except OSError:
            pass
        finally:
            if lb is not None:
                lb.close_socket()

            client.close()

            logger.info(f"Registrando encerramento de conexão na porta {server_port}")
            self.__table.register_closure(server_port)

    def forward(self, client: socket.socket, lb: Client):
        while True:
            # Espera apenas por leitura, no primeiro iterável
            selected, _, _ = select.select([client, lb], [], [])

            for selection in selected:
                if selection is client:
                    msg = self.__client_listener.recv_msg(client)

                    if not msg:
                        logger.warning("Nada do cliente ao LB, terminando forwarding")
                        return

                    lb.send_msg(msg)
                else:
                    msg = lb.recv_msg()

                    if not msg:
                        logger.warning("Nada do servidor ao LB, terminando forwarding")
                        return

                    self.__client_listener.send_msg(msg, client)

    def execute(self, policy):
        if policy != "roundrobin" and policy != "leastconns":
            logger.error("ValueError na política de balanceamento")
            raise ValueError("Política de balanceamento inválida, escolha entre 'roundrobin' ou 'leastconns'")

        try:
            while True:
                client, client_addr = self.__client_listener.accept_connection()
                self.update_server_list()

                if not self.__server_list:
                    self.__client_listener.send_msg("[LBAL] Não existem servidores disponíveis", client)
                    client.close()
                    continue

                server = self.do_round_robin() if policy == "roundrobin" else self.do_least_conns()
                logger.info(f"Ponte feita, cliente {client_addr} conectado com servidor {server}")
                self.start_client_thread(client, server)
        finally:
            logger.info("Encerrando ponte entre cliente e servidor")
            self.__client_listener.close_socket()