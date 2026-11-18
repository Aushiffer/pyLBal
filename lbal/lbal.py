#!/bin/python/env

import threading, select, socket, logging
from client.client import Client
from server.server import Server
from server_table.table import ServerTable

LBAL_PORT = 65000

logger = logging.getLogger(__name__)

class LoadBalancer:
    """
        Classe que representa um LB. Conta com uma lista de servidores ativos (UP),
        um índice de Round-Robin para selecionar servidores, uma tabela de servidores e
        um objeto da classe Server feito para ser o "ouvidor" do cliente
    """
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
        logger.info("Inicializando lista de servidores ativos local")
        self.update_server_list()

    def update_server_list(self):
        """
            Atualiza a lista de servidores do LB. Na lista, só ficam servidores
            cujos status são UP na tabela
        """
        servers = self.__table.get_servers()

        self.__server_list = [
            (servers[port], port)
            for port in list(servers.keys())
            if self.__table.get_status()[port] == "UP"
        ]

    def do_round_robin(self):
        """
            Devolve o próximo servidor da lista do LB em ordem sequencial na tabela
        """
        server = self.__server_list[self.__round_robin % len(self.__server_list)]
        self.__round_robin += 1

        return server

    def do_least_conns(self):
        """
            Devolve o servidor da lista do LB com menos conexões ativas na tabela
        """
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

    def start_client_thread(self, client: socket.socket, server: tuple[str, int]):
        """
            Inicia uma thread para um servidor atender um cliente, registrando a abertura da conexão
            na tabela

            Entrada: Socket que descreve o cliente (não foi possível implementar direto
                com a classe Client pq Server.accept_connection() devolve (fd, addr). Todo
                parâmetro da forma client: socket.socket foi propagada por essa particularidade) e uma
                tupla que representa um servidor
        """
        server_port = server[1]
        self.__table.register_opening(server_port)

        thr = threading.Thread(target=self.connect_client, args=(client, server), daemon=True)
        thr.start()

    def connect_client(self, client: socket.socket, server: tuple[str, int]):
        """
            Estabelece uma ponte através do LB para conectar cliente e servidor

            Entrada: Socket que descreve o cliente e uma tupla que representa um servidor
        """
        server_host = server[0]
        server_port = server[1]
        lb = None
        
        try:
            # LB vai fingir que é um cliente para o servidor
            lb = Client(server_host, server_port)
            lb.establish_connection()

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
        """
            Faz encaminhamento, pelo LB, de msgs. bidirecionais entre cliente e servidor

            Entrada: Socket que descreve o cliente um objeto Client que representa o LB
            (se fingindo de cliente para o servidor)
        """
        while True:
            # Espera [client, lb] ficarem prontos pra leitura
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
        """
            Método principal de execução do LB.

            Entrada: Política de balanceamento (roundrobin ou leastconns)
        """
        if policy != "roundrobin" and policy != "leastconns":
            logger.error("ValueError na política de balanceamento")
            raise ValueError("Política de balanceamento inválida, escolha entre 'roundrobin' ou 'leastconns'")

        try:
            while True:
                # Esse loop só acaba quando alguma exceção é disparada (idealmente Ctrl+C em pyLBal.py com KeyboardInterrupt)
                client, client_addr = self.__client_listener.accept_connection()
                self.update_server_list()

                if not self.__server_list:
                    self.__client_listener.send_msg("[LBAL] Não existem servidores disponíveis", client)
                    client.close()

                    logger.info("Lista de servidores do LB vazia")
                    continue
                
                server = self.do_round_robin() if policy == "roundrobin" else self.do_least_conns()
                
                logger.info(f"Ponte feita, cliente {client_addr} conectado com servidor {server}")
                logger.info("Iniciando thread do cliente")
                
                self.start_client_thread(client, server)
        finally:
            # Se KeyboardInterrupt for disparada, cai nesse finally
            logger.info("Encerrando ponte entre cliente e servidor")
            self.__client_listener.close_socket()