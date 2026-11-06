# Deploy: kanban pyLBal em redes2.ripka.win

Cliente: https://redes2.ripka.win (via Cloudflare Tunnel em HTTPS para o túnel)
Server: servidor Node (server.js) na porta 8787 local do VPS, sem porta exposta na internet.

## 1. Sincronizar (da sua máquina)

```bash
cd /home/gustavo/Documentos/Redes 2
npm --prefix kanban-app run build          # gera public/app.js + public/app.css
rsync -av --delete --exclude node_modules --exclude .git \
  kanban-app/ usuario@SEU_VPS:~/pyLBal/kanban-app/
```

## 2. VPS: serviço

```bash
# node 22 se precisar:
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo bash - && sudo apt install -y nodejs

sudo tee /etc/systemd/system/kanban.service > /dev/null <<'EOF'
[Unit]
Description=pyLBal Kanban
After=network.target

[Service]
User=SEU_USUARIO
WorkingDirectory=/home/SEU_USUARIO/pyLBal/kanban-app
ExecStart=/usr/bin/node server.js
Environment=PORT=8787
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload && sudo systemctl enable --now kanban
```

Mudanças futuras: `rsync` do passo 1 + `sudo systemctl restart kanban`.
Estado do quadro persiste em `~/pyLBal/kanban-app/state.json` (backup com cp antes de atualizar).

## 3. Cloudflare Tunnel (redes2.ripka.win)

No Zero Trust dashboard (Networks > Tunnels), criar o túnel cloudflared, instalar
o conector no VPS e adicionar o Public Hostname:

| Campo            | Valor                |
|-----------------|-----------------------|
| Subdomain       | `redes2`              |
| Domain          | `ripka.win`           |
| Service Type    | `HTTP`                |
| URL             | `localhost:8787`      |

ou, no modo CLI local, `config.yml`:

```yaml
tunnel: <ID_DO_TUNEL>
credentials-file: /etc/cloudflared/<ID_DO_TUNEL>.json
ingress:
  - hostname: redes2.ripka.win
    service: http://localhost:8787
  - service: http_status:404
```

DNS: Cloudflare cria o CNAME apontando o hostname para o conector do túnel.

## 4. Hardening (opcional)

O túnel é *outbound*, então dá para fechar a porta no ingress no firewall
(mantenha SSH aberto):

```bash
sudo ufw allow OpenSSH && sudo ufw deny 8787/tcp && sudo ufw enable
```

## 5. Verificação

```bash
curl https://redes2.ripka.win/api/ping                          # {"ok":true...}
curl -o /dev/null -w '%{http_code}\n' https://redes2.ripka.win/ # 200
```

Depois: login com gustavo/caio/maria, senha charliekirk123.
Todas as chamadas do app são relativas (/api/...), nada de CORS ou localhost.
