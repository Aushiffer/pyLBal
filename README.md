# pyLBal

O objetivo é construir um sistema completo de balanceamento de cargas usando apenas sockets TCP puros, sem bibliotecas de rede adicionais. Entre M clientes que geram carga e N servidores que a recebem existe um Load Balancer (LB) concorrente: a cada nova conexão ele consulta a tabela de servidores e escolhe um destino usando a política configurada na inicialização, sendo Round Robin (distribuição sequencial circular) ou Least Connections (o servidor com menos conexões abertas no momento).

Como servidores estão sujeitos a falhas, um sistema de monitoramento faz checagens periódicas e atualiza a tabela com o status UP ou DOWN de cada servidor. O LB só escolhe servidores ativos, e a recuperação de um servidor que voltou deve reintegrálo à rodização. O cliente conhece apenas IP e porta do LB, a concorrência é obrigatória no LB e nos servidores, e a quantidade de servidores e a política podem variar porque são escolhidas na inicialização.
