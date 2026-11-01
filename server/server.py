#!/bin/python/env

import socket

class Server:
    """ 
        Classe que representa um servidor

        Lembre-se sempre de usar o método close_socket()
        após alguma instanciação dessa classe, a fim de
        evitar futuras ambiguidades com números de porta
    """
    def __init__(self, port):
        """
            Construtor do servidor
        
            Entrada: Uma porta pela qual o servidor irá receber requisições
        """
        self.set_port(port)
        # Socket TCP IPv4
        self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def get_port(self):
        """
            Getter da porta do servidor
        
            Saída: Porta reservada ao servidor instanciado
        """
        return self.__port
    
    def set_port(self, port):
        """
            Setter da porta do servidor
        
            Atribui uma porta válida ao servidor instanciado
            Se a porta for inválida, devolve ValueError
        """
        if port <= 49151 or port >= 65536:
            raise ValueError(f"{port} não é uma porta válida. Utilize portas em (49152-65535)")

        self.__port = port

    def get_host(self):
        """
            Devolve o IPv4 do servidor instanciado. É um wrapper de _map_ip() (abaixo)
        
            Saída: IPv4 do servidor
        """
        return self._map_ip()

    @staticmethod
    def _map_ip():
        """
            Método estático usado pelo getter do host do servidor
        
            Saída: IPv4 do servidor. Devolve endereço de loopback em caso de erro
        """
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

    def bind_socket(self):
        """
            Associa o socket do servidor a sua respectiva porta
        """
        self.__socket.bind(("", self.__port))

    def start_listening(self, queue_maxlen):
        """
            Aguarda requisições pelo socket, em uma fila de no máximo sz_queue

            Entrda: Tamanho
        """
        self.__socket.listen(queue_maxlen)
        print(f"[SERVER - PORT {self.__port}]: Aguardando conexões...")

    def accept_connection(self):
        """
            Estabelece uma conexão
        
            Saída: Descritor da conexão estabelecida e endereço do host conectado
        """
        connfd, client_addr = self.__socket.accept()
        print(f"[SERVER - PORT {self.__port}]: Conexão com cliente {client_addr}")

        return (connfd, client_addr)

    def recv_msg(self, connfd, msg_maxlen):
        """
            Recebe uma mensagem pela conexão estabelecida e a devolve

            Entrada: Descritor da conexão estabelecida e tamanho máximo da fila de requisições
            Saída: Mensagem recebida pelo socket
        """
        return connfd.recv(msg_maxlen).decode()

    def send_msg(self, msg, connfd):
        """
            Envia uma mensagem pela conexão estabelecida
        """
        connfd.send(msg.encode())

    def close_socket(self):
        """
            Fecha o socket, terminando a conexão e liberando a porta associada    
        """
        self.__socket.close()