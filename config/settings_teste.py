"""Configurações usadas só pelos testes (pytest.ini aponta para cá).

Os testes precisam rodar em qualquer lugar: no seu PC, num computador novo
ou dentro do Docker, mesmo sem o arquivo .env. Por isso a chave de teste
entra aqui, antes de carregar o settings.py de verdade.
"""
import os

# setdefault: só usa este valor se a variável ainda não existir
os.environ.setdefault('DJANGO_SECRET_KEY', 'chave-so-para-os-testes')

from .settings import *  # noqa: E402,F403  (traz todas as configurações normais)

# Nos testes não rodamos o collectstatic, então o armazenamento com
# "código no nome" do WhiteNoise não teria o manifesto. Usa o simples.
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}

# Sem collectstatic também não existe a pasta staticfiles/. No modo "autorefresh"
# o WhiteNoise procura os arquivos na hora, em vez de reclamar da pasta vazia.
WHITENOISE_AUTOREFRESH = True
