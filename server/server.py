#!/bin/python/env

import socket

MAX_LEN = 2048
QUEUE_LEN = 6

""" 
    Classe que representa um servidor

    Lembre-se sempre de usar o método close_socket()
    após alguma instanciação dessa classe, a fim de
    evitar futuras ambiguidades com números de porta
"""
class Server:
    """
        Construtor do servidor

        Entrada: Uma porta pela qual o servidor irá receber requisições
    """
    def __init__(self, port):
        self.set_port(port)
        self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    """
        Getter da porta do servidor

        Saída: Porta reservada ao servidor instanciado
    """
    def get_port(self):
        return self.__port

    """
        Setter da porta do servidor

        Atribui uma porta válida ao servidor instanciado
        Se a porta for inválida, devolve ValueError
    """
    def set_port(self, port):
        if port <= 49151 or port >= 65536:
            raise ValueError(f"{port} não é uma porta válida. Utilize portas em (49152-65535)")

        self.__port = port

    """
        Devolve o IPv4 do servidor instanciado. É um wrapper de _map_ip() (abaixo)

        Saída: IPv4 do servidor
    """
    def get_host(self):
        return self._map_ip()

    """
        Método estático usado pelo getter do host do servidor

        Saída: IPv4 do servidor. Devolve endereço de loopback em caso de erro
    """
    @staticmethod
    def _map_ip():
        # Usa um socket UDP temporário só para descobrir o IP local da máquina
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        try:
            # Conexão qualquer
            sock.connect(("8.8.8.8", 80))

            # Método devolve (ip, porta), pega apenas o IP
            return sock.getsockname()[0]
        except OSError:
            # Loopback como endereço de fallback
            return "127.0.0.1"
        finally:
            sock.close()

    def setopt_socket(self):
        self.__socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    """
        Associa o socket do servidor a sua respectiva porta
    """
    def bind_socket(self):
        self.__socket.bind(("", self.__port))

    """
        Aguarda requisições pelo socket, em uma fila de no máximo sz_queue
    """
    def start_listening(self, sz_queue):
        self.__socket.listen(sz_queue)
        print(f"[SERVER - PORT {self.__port}]: Aguardando conexões...")

    """
        Estabelece uma conexão via TCP

        Saída: Descritor da conexão estabelecida e endereço do host conectado
    """
    def accept_connection(self):
        connfd, client_addr = self.__socket.accept()
        print(f"[SERVER - PORT {self.__port}]: Conexão com cliente {client_addr}")

        return (connfd, client_addr)

    """
        Recebe uma mensagem pela conexão estabelecida e a devolve

        Saída: Mensagem recebida pelo socket
    """
    def recv_msg(self, connfd):
        msg_recv = connfd.recv(MAX_LEN).decode()

        return msg_recv

    """
        Envia uma mensagem pela conexão estabelecida
    """
    def send_msg(self, msg, connfd):
        connfd.send(msg.encode())

    """
        Fecha o socket, terminando a conexão e liberando a porta associada    
    """
    def close_socket(self):
        self.__socket.close()