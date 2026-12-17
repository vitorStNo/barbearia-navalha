"""Testes das páginas do cliente: início, agendar e confirmação.

`client` é um navegador de mentira do pytest-django: faz GET e POST nas
páginas e devolve a resposta para a gente conferir.
Relógio congelado: segunda, 14/12/2026, às 8h (conftest.py).
"""
import pytest
from django.urls import reverse

from agenda.forms import ConfirmacaoForm
from agenda.models import Agendamento

from .ajuda import momento


def url_agendar(barbeiro, servico, dia='2026-12-14'):
    """Endereço da etapa 2: serviço, barbeiro e dia já escolhidos."""
    return f"{reverse('agenda:agendar')}?servico={servico.pk}&barbeiro={barbeiro.pk}&dia={dia}"


def dados_cliente(horario='14/12/2026 09:00', **mudancas):
    """O que o cliente preenche na etapa 2."""
    dados = {
        'horario': momento(horario).isoformat(),
        'cliente_nome': 'João da Silva',
        'cliente_whatsapp': '(11) 91234-5678',
    }
    dados.update(mudancas)
    return dados


def test_pagina_inicial_mostra_servicos_e_barbeiros(client, barbeiro, corte):
    resposta = client.get(reverse('agenda:inicio'))

    assert resposta.status_code == 200
    assert 'Corte degradê' in resposta.content.decode()
    assert 'Flavio' in resposta.content.decode()


def test_etapa_1_mostra_os_horarios_livres(client, barbeiro, corte):
    resposta = client.get(url_agendar(barbeiro, corte))

    assert resposta.status_code == 200
    horarios = resposta.context['confirmacao'].fields['horario'].choices
    assert horarios[0] == (momento('14/12/2026 09:00').isoformat(), '09:00')


def test_agendar_grava_e_vai_para_a_confirmacao(client, barbeiro, corte):
    resposta = client.post(url_agendar(barbeiro, corte), dados_cliente())

    # Redireciona para /agendado/ (assim o F5 não grava duas vezes)
    assert resposta.status_code == 302
    assert resposta.url == reverse('agenda:confirmacao')

    agendamento = Agendamento.objects.get()
    assert agendamento.barbeiro == barbeiro
    assert agendamento.servico == corte
    assert agendamento.data_hora == momento('14/12/2026 09:00')
    assert agendamento.cliente_nome == 'João da Silva'
    assert agendamento.cliente_whatsapp == '11912345678'  # só os números

    confirmacao = client.get(resposta.url)
    assert confirmacao.status_code == 200
    assert 'João da Silva' in confirmacao.content.decode()


def test_nao_deixa_agendar_horario_que_acabou_de_ser_ocupado(client, barbeiro, corte):
    # Outro cliente pegou as 9h enquanto este preenchia o formulário
    Agendamento.objects.create(
        barbeiro=barbeiro, servico=corte, cliente_nome='Rápido',
        cliente_whatsapp='11999999999', data_hora=momento('14/12/2026 09:00'),
    )

    resposta = client.post(url_agendar(barbeiro, corte), dados_cliente())

    assert resposta.status_code == 200  # volta para a tela, sem gravar
    assert Agendamento.objects.count() == 1
    erros = resposta.context['confirmacao'].errors['horario']
    assert 'não está mais disponível' in erros[0]


def test_confirmacao_sem_ter_agendado_volta_para_o_inicio(client, db):
    resposta = client.get(reverse('agenda:confirmacao'))

    assert resposta.status_code == 302
    assert resposta.url == reverse('agenda:inicio')


# ---------- WhatsApp do cliente ----------
# parametrize roda o mesmo teste várias vezes, uma para cada par da lista.

@pytest.mark.parametrize('digitado, guardado', [
    ('(11) 91234-5678', '11912345678'),
    ('11 91234 5678', '11912345678'),
    ('+55 11 91234-5678', '11912345678'),   # tira o +55
    ('(11) 3234-5678', '1132345678'),       # fixo, com 10 números
])
def test_whatsapp_aceita_varios_formatos(digitado, guardado):
    horario = momento('14/12/2026 09:00')
    form = ConfirmacaoForm(
        dados_cliente(cliente_whatsapp=digitado), horarios=[horario]
    )

    assert form.is_valid(), form.errors
    assert form.cleaned_data['cliente_whatsapp'] == guardado


@pytest.mark.parametrize('digitado', ['91234-5678', '123', 'meu número'])
def test_whatsapp_sem_ddd_e_recusado(digitado):
    horario = momento('14/12/2026 09:00')
    form = ConfirmacaoForm(
        dados_cliente(cliente_whatsapp=digitado), horarios=[horario]
    )

    assert not form.is_valid()
    assert 'cliente_whatsapp' in form.errors
