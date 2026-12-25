#!/bin/sh
# Roda toda vez que o container liga.
# set -e: se um comando falhar, para tudo (não sobe o site com o banco errado).
set -e

# Cria ou atualiza as tabelas do banco
python manage.py migrate --noinput

# Sobe o gunicorn, o servidor de produção (o runserver é só para desenvolvimento).
# exec: o gunicorn toma o lugar deste script e recebe direto o aviso de "desligar".
# --workers 2: dois processos atendendo ao mesmo tempo (suficiente para o SQLite).
# PORT: alguns serviços de hospedagem escolhem a porta; sem ela, usa a 8000.
exec gunicorn config.wsgi:application \
    --bind "0.0.0.0:${PORT:-8000}" \
    --workers 2 \
    --access-logfile -
