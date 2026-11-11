import sys, threading, time

from server.server import Server

QUEUE_MAXLEN = 6
MSG_MAXLEN = 2048
INTERVAL = 5

def attend_client(server, connfd):
    """
        Atende um cliente na thread atual, num intervalo definido por INTERVAL

        Entrada: Servidor e descritor da conexão aceita
    """
    with connfd:
        msg = server.recv_msg(connfd, MSG_MAXLEN)
        time.sleep(INTERVAL) # recebe um cliente a cada 2s
        server.send_msg(f"[{server.get_port()}] {msg}", connfd)

server = Server(int(sys.argv[1]))
server.bind_socket()
server.start_listening(QUEUE_MAXLEN)

try:
    while True:
        connfd, addr = server.accept_connection()
        threading.Thread(target=attend_client, args=(server, connfd), daemon=True).start()
except KeyboardInterrupt:
    pass
finally:
    server.close_socket()