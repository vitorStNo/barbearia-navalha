# Imagem do site da Barbearia Navalha.
# Construir e rodar: docker compose up --build   (veja o README)

# Linux enxuto com Python (a mesma versão usada no desenvolvimento)
FROM python:3.15-slim

# Python sem arquivos .pyc e com o log aparecendo na hora (sem ficar guardado)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primeiro só o requirements.txt: enquanto ele não muda, o Docker reaproveita
# esta camada já pronta e não baixa os pacotes de novo a cada build.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Depois o resto do projeto (o .dockerignore deixa de fora .venv, .env, banco...)
COPY . .

# Junta CSS, JS e imagens em staticfiles/ para o WhiteNoise servir.
# A chave aqui é descartável: só existe durante o build, nunca no site no ar.
RUN DJANGO_SECRET_KEY=chave-so-do-build python manage.py collectstatic --noinput

# Usuário sem poderes de administrador: se alguém invadir o site, não manda no container.
# A pasta dados/ guarda o banco (o docker-compose monta um volume nela).
RUN useradd --create-home navalha \
    && mkdir -p /app/dados \
    && chown -R navalha /app/dados \
    && chmod +x docker-entrypoint.sh
USER navalha

ENV DJANGO_DB_PATH=/app/dados/db.sqlite3

EXPOSE 8000

ENTRYPOINT ["./docker-entrypoint.sh"]
