#!/bin/python/env

import socket

QUEUE_MAXLEN = 6
MSG_MAXLEN = 2048

class Server:
    """ 
        Classe que representa um servidor
    """
    def __init__(self, port):
        """
            Construtor do servidor
        
            Entrada: Porta de escuta do servidor (cuidado com conflitos de porta)
        """
        self.set_port(port)

        # Socket TCP IPv4
        self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.__socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def get_port(self):
        """
            Getter da porta do servidor
        
            Saída: Porta vinculada ao servidor
        """
        return self.__port
    
    def set_port(self, port):
        """
            Setter da porta do servidor
        
            Vincula uma porta válida ao servidor instanciado
            Se a porta for inválida, dispara ValueError
        """
        if port <= 49151 or port >= 65536:
            raise ValueError(f"{port} não é uma porta válida. Utilize portas em (49152-65535)")

        self.__port = port

    def get_host(self):
        """
            Getter do host do servidor que devolve o IPv4 do servidor instanciado. 
            É um wrapper de map_ip() só por padronização
        
            Saída: IPv4 do servidor
        """
        return self.map_ip()

    @staticmethod
    def map_ip():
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
            return "127.0.0.1"
        finally:
            sock.close()

    @staticmethod
    def queue_size(port):
        """
            Devolve o estado da fila de conexões esperando accept() de um servidor em escuta na porta dada
            A consulta é feita fazendo parse no arquivo de sockets TCP IPv4 do Linux (/proc/net/tcp)

            Entrada: Porta para a qual se quer consultar a fila de conexões
            Saída: Número de conexões aguardando accept(), ou None
                   se não houver socket escutando nessa porta
        """
        with open("/proc/net/tcp") as tcp_sockets:
            next(tcp_sockets)

            for line in tcp_sockets:
                fields = line.split()
                local_port = int(fields[1].split(":")[1], 16)
                state = fields[3]

                if local_port == port and state == "0A":
                    rx_queue = fields[4].split(":")[1]

                    return int(rx_queue, 16)

        return None

    def bind_socket(self):
        """
            Associa o socket do servidor a sua respectiva porta
        """
        self.__socket.bind(("", self.__port))

    def start_listening(self):
        """
            Coloca o socket em escuta, aguardando requisições

            Entrada: Tamanho máximo da fila de requisições TCP
        """
        self.__socket.listen(QUEUE_MAXLEN)

    def accept_connection(self):
        """
            Aceita uma conexão esperando accept() na fila e devolve o descritor desta
            e o host do cliente

            Saída: Descritor da conexão estabelecida e endereço do cliente
        """
        connfd, client_addr = self.__socket.accept()
        print(f"[SERVER - PORT {self.__port}]: Conexão com cliente {client_addr}")
        
        return (connfd, client_addr)

    def recv_msg(self, connfd):
        """
            Recebe uma mensagem pela conexão estabelecida e a devolve

            Entrada: Descritor da conexão estabelecida e tamanho máximo do buffer da mensagem
            Saída: Mensagem recebida pelo socket
        """
        return connfd.recv(MSG_MAXLEN).decode()

    def send_msg(self, msg, connfd):
        """
            Envia uma mensagem pela conexão estabelecida

            Entrada: Msg. e descritor da conexão estabelecida
        """
        connfd.send(msg.encode())

    def close_socket(self):
        """
            Encerra a conexão por parte do servidor
        """
        self.__socket.close()