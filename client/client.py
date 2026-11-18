#!/bin/python/env

import socket

MSG_MAXLEN = 2048

class Client:
    """
        Classe que representa um cliente
    """
    def __init__(self, host, port):
        """
            Construtor do cliente

            Entrada: Host e porta do cliente (cuidado com conflitos de porta)
        """
        self.set_host(host)
        self.set_port(port)
        self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def get_host(self):
        """
            Getter do host do cliente

            Saída: Host do cliente
        """
        return self.__host

    def get_port(self):
        """
            Getter do host do cliente
        
            Saída: Porta vinculada ao cliente
        """
        return self.__port

    def fileno(self):
        """
            Devolve o descritor do socket do cliente. Só existe para facilitar
            o forwarding no LB

            Saída: Descritor do socket do cliente
        """
        return self.__socket.fileno()

    def set_host(self, host):
        """
            Setter do host do cliente

            Entrada: Host a ser atribuído ao cliente
        """
        self.__host = host

    def set_port(self, port):
        """
            Vincula (mas não no sentido de "bind") uma porta válida ao cliente.
            Dispara ValueError se a porta for inválida
        """
        if port <= 49151 or port >= 65536:
            raise ValueError(f"{port} não é uma porta válida. Utilize portas em (49152-65535)")
    
        self.__port = port

    def establish_connection(self):
        """
            Usa connect() para aguardar um accept() de um servidor e estabelecer uma conexão com ele
        """
        self.__socket.connect((self.__host, self.__port))

    def send_msg(self, msg):
        """
            Envia uma msg. pela conexão estabelecida em establish_connection()

            Entrada: Mensagem a ser enviada
        """
        self.__socket.send(msg.encode())

    def recv_msg(self):
        """
            Recebe uma msg. pela conexão estabelecida em establish_connection() e a devolve

            Saída: Mensagem recebida
        """
        reply = self.__socket.recv(MSG_MAXLEN).decode()

        return reply

    def close_socket(self):
        """
            Encerra a conexão por parte do cliente
        """
        self.__socket.close()