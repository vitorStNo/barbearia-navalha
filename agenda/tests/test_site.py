"""Testes do "acabamento" do site: página 404, favicon e prévia de link.

Nos testes o DEBUG fica desligado (o Django faz isso sozinho), então a
404 personalizada aparece igual aparece no ar.
"""
import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_pagina_inexistente_mostra_a_404_da_casa(client):
    resposta = client.get('/essa-pagina-nao-existe/')

    assert resposta.status_code == 404
    assert 'Essa cadeira não existe' in resposta.content.decode()


@pytest.mark.django_db
def test_favicon_ico_redireciona_para_o_arquivo(client):
    resposta = client.get('/favicon.ico')

    assert resposta.status_code == 302
    assert resposta.url.endswith('agenda/img/favicon.ico')


@pytest.mark.django_db
def test_pagina_inicial_tem_previa_de_link_com_endereco_completo(client):
    html = client.get(reverse('agenda:inicio')).content.decode()

    # WhatsApp e LinkedIn só aceitam a imagem com o endereço inteiro (http://...)
    assert '<meta property="og:image" content="http://testserver/static/agenda/img/previa-link.jpg">' in html
    assert 'property="og:title"' in html
    assert 'rel="icon"' in html
