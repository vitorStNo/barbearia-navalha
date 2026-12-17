"""Testes do painel do dono: login obrigatório, agenda do dia, concluir e cancelar.

Relógio congelado: segunda, 14/12/2026, às 8h (conftest.py).
"""
from decimal import Decimal

import pytest
from django.urls import reverse

from agenda.horarios import horarios_livres
from agenda.models import Agendamento

from .ajuda import momento


@pytest.fixture
def agendamento(barbeiro, corte):
    return Agendamento.objects.create(
        barbeiro=barbeiro, servico=corte, cliente_nome='João da Silva',
        cliente_whatsapp='11912345678', data_hora=momento('14/12/2026 10:00'),
    )


@pytest.fixture
def logado(client, dono):
    """O `client` já com o dono logado."""
    client.force_login(dono)
    return client


# ---------- login obrigatório ----------

def test_painel_sem_login_manda_para_a_tela_de_entrar(client, db):
    resposta = client.get(reverse('agenda:painel'))

    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse('agenda:entrar'))


def test_usuario_comum_nao_entra_no_painel(client, django_user_model):
    # Tem login, mas não é staff (não é o dono)
    cliente = django_user_model.objects.create_user(username='curioso', password='x')
    client.force_login(cliente)

    resposta = client.get(reverse('agenda:painel'))

    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse('agenda:entrar'))


def test_sem_login_nao_consegue_cancelar(client, agendamento):
    client.post(reverse('agenda:cancelar', args=[agendamento.pk]))

    agendamento.refresh_from_db()   # relê do banco
    assert agendamento.cancelado is False


# ---------- agenda do dia ----------

def test_painel_mostra_a_agenda_e_o_faturamento_do_dia(logado, agendamento, outro_barbeiro, corte_e_barba):
    Agendamento.objects.create(
        barbeiro=outro_barbeiro, servico=corte_e_barba, cliente_nome='Pedro',
        cliente_whatsapp='11988887777', data_hora=momento('14/12/2026 11:00'),
    )
    # Cancelado aparece na lista, mas não entra no total nem no faturamento
    Agendamento.objects.create(
        barbeiro=outro_barbeiro, servico=corte_e_barba, cliente_nome='Desistiu',
        cliente_whatsapp='11977776666', data_hora=momento('14/12/2026 15:00'),
        cancelado=True,
    )

    resposta = logado.get(reverse('agenda:painel'))

    assert resposta.status_code == 200
    assert 'João da Silva' in resposta.content.decode()
    assert resposta.context['total_ativos'] == 2
    assert resposta.context['faturamento'] == Decimal('100')  # 40 + 60


def test_painel_de_outro_dia_nao_mostra_os_de_hoje(logado, agendamento):
    resposta = logado.get(reverse('agenda:painel'), {'dia': '2026-12-15'})

    assert list(resposta.context['agendamentos']) == []


# ---------- concluir e cancelar ----------

def test_concluir_marca_e_volta_para_o_dia(logado, agendamento):
    resposta = logado.post(reverse('agenda:concluir', args=[agendamento.pk]))

    assert resposta.status_code == 302
    assert resposta.url == f"{reverse('agenda:painel')}?dia=2026-12-14"
    agendamento.refresh_from_db()
    assert agendamento.concluido is True


def test_cancelar_marca_e_libera_o_horario(logado, agendamento, barbeiro, corte):
    logado.post(reverse('agenda:cancelar', args=[agendamento.pk]))

    agendamento.refresh_from_db()
    assert agendamento.cancelado is True
    # O horário das 10h volta a aparecer para os clientes
    dia = momento('14/12/2026 10:00').date()
    assert momento('14/12/2026 10:00') in horarios_livres(barbeiro, corte, dia)


def test_concluir_e_cancelar_so_aceitam_post(logado, agendamento):
    # Um link (GET) não pode cancelar nada: 405 = método não permitido
    assert logado.get(reverse('agenda:concluir', args=[agendamento.pk])).status_code == 405
    assert logado.get(reverse('agenda:cancelar', args=[agendamento.pk])).status_code == 405


def test_agendamento_cancelado_nao_pode_ser_concluido(logado, agendamento):
    agendamento.cancelado = True
    agendamento.save()

    logado.post(reverse('agenda:concluir', args=[agendamento.pk]))

    agendamento.refresh_from_db()
    assert agendamento.concluido is False
