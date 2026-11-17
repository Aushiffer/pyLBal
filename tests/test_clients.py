#!/bin/python/env

"""
    Gerador de carga: simula um conjunto de M clientes que se conectam
    ao Load Balancer e permanecem conectados enviando dados por K segundos.

    Os clientes conhecem apenas o IP e a porta do LB, nunca dos servidores.

    Uso:
        python3 tests/test_clients.py <ip_lb> <porta_lb> <m_clientes> <k_segundos> [--aleatorio]

    O parâmetro --aleatorio sorteia a duração de cada cliente entre 1 e K
    segundos, criando conexões de durações variadas para exercitar a
    política Least Connections.
"""

import argparse, logging, random, threading, time
from client.client import Client

SEND_INTERVAL = 0.5

def run_client(cid: int, host: str, port: int, duration: float):
    """
        Rotina de um cliente: conecta no LB e envia mensagens continuamente
        até a sua duração acabar.
    """
    logger = logging.getLogger(f"CLIENT-{cid}")

    try:
        client = Client(host, port)
        client.establish_connection()
        logger.info("Conectado ao LB %s:%s por %.1fs", host, port, duration)

        deadline = time.monotonic() + duration
        sent = 0

        while time.monotonic() < deadline:
            msg = f"[CLIENT {cid}] mensagem {sent}"
            client.send_msg(msg)
            client.recv_msg()
            sent += 1

            time.sleep(SEND_INTERVAL)

        logger.info("Encerrando apos %d mensagens", sent)
        client.close_socket()
    except OSError as e:
        logger.error("Falha de conexao: %s", e)

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        datefmt="%H:%M:%S"
    )

    parser = argparse.ArgumentParser(description="Gerador de carga do pyLBal")
    parser.add_argument("host", help="IP do Load Balancer")
    parser.add_argument("port", type=int, help="Porta do Load Balancer")
    parser.add_argument("m", type=int, help="Numero de clientes (M)")
    parser.add_argument("k", type=float, help="Duracao de cada cliente em segundos (K)")
    parser.add_argument("--aleatorio", action="store_true",
        help="Sorteia a duracao de cada cliente entre 1 e K segundos (para Least Connections)")

    args = parser.parse_args()

    logger = logging.getLogger("CLIENTES")

    logger.info("Iniciando %d clientes por %.1fs no LB %s:%s",
                args.m, args.k, args.host, args.port)

    threads = []

    for i in range(args.m):
        duration = random.randint(1, int(args.k)) if args.aleatorio else args.k
        thr = threading.Thread(target=run_client, args=(i, args.host, args.port, duration), daemon=True)
        thr.start()
        threads.append(thr)

    for thr in threads:
        thr.join()

    logger.info("Todos os %d clientes encerrados", args.m)
