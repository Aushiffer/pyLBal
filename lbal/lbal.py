#!/bin/python/env

import threading, select, socket
from client.client import Client
from server.server import Server
from server_table.table import ServerTable

LBAL_PORT = 65000

class LoadBalancer:
    def __init__(self, table: ServerTable):
        self.__server_list: list[tuple[str, int]] = []
        self.__round_robin = 0
        self.__table = table

        # Socket Cliente <-> LB
        self.__client_listener = Server(LBAL_PORT)
        self.__client_listener.bind_socket()
        self.__client_listener.start_listening()
        
        # Primeira inicialização da lista de servidores ativos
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

        return lc_candidate

    def start_client_thread(self, client: socket.socket, policy: str):
        thr = threading.Thread(target=self.connect_client, args=(client, policy), daemon=True)
        thr.start()

    def connect_client(self, client: socket.socket, policy: str):
        """
            Estabelece a conexão cliente -> LB -> servidor.

            Tenta conectar ao servidor escolhido pela política; se a conexão
            falhar, marca o servidor como DOWN na tabela e tenta o próximo
            servidor ativo. O cliente só é recusado com uma mensagem de erro
            quando nenhum servidor está de pé.
        """
        while True:
            # Reavalia a lista de servidores a cada tentativa: servidores
            # marcados como DOWN (pelo monitor ou por falha de conexão)
            # são pulados, e um servidor recuperado volta ao rodízio.
            self.update_server_list()

            if not self.__server_list:
                self.reject_client(client, "Nenhum servidor disponível no momento")
                return

            server = self.do_round_robin() if policy == "roundrobin" else self.do_least_conns()
            server_host, server_port = server
            lb = Client(server_host, server_port) # Client -> LB -> Server

            try:
                lb.establish_connection()
            except OSError:
                lb.close_socket()

                # Marca a falha imediatamente para não reescolher o mesmo
                # servidor; o monitor confirma o DOWN e reintegra quando
                # o servidor voltar.
                self.__table.set_status(server_port, "DOWN")
                print(f"[LBAL]: Falha ao conectar ao servidor {server}, tentando o próximo")
                continue

            print(f"[LBAL]: Cliente {client.getpeername()} conectado com servidor {server}")
            self.__table.register_opening(server_port)

            try:
                self.forward(client, lb)
            except OSError:
                pass
            finally:
                lb.close_socket()
                client.close()
                self.__table.register_closure(server_port)

            return

    def reject_client(self, client: socket.socket, reason: str):
        """
            Envia uma mensagem de erro ao cliente e encerra a conexão,
            usado quando nenhum servidor está disponível.
        """
        try:
            self.__client_listener.send_msg(f"[LBAL] Conexão recusada: {reason}", client)
        except OSError:
            pass
        finally:
            client.close()

    def forward(self, client: socket.socket, lb: Client):
        while True:
            # Espera apenas por leitura, no primeiro iterável
            selected, _, _ = select.select([client, lb], [], [])

            for selection in selected:
                if selection is client:
                    msg = self.__client_listener.recv_msg(client)

                    if not msg:
                        return

                    lb.send_msg(msg)
                else:
                    msg = lb.recv_msg()

                    if not msg:
                        return

                    self.__client_listener.send_msg(msg, client)

    def execute(self, policy):
        if policy != "roundrobin" and policy != "leastconns":
            raise ValueError("Política de balanceamento inválida, escolha entre 'roundrobin' ou 'leastconns'")

        try:
            while True:
                client, _ = self.__client_listener.accept_connection()
                self.start_client_thread(client, policy)
        finally:
            self.__client_listener.close_socket()