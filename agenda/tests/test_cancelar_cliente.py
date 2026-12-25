"""Testes do cancelamento pelo próprio cliente, pelo link secreto.

Relógio congelado: segunda, 14/12/2026, às 8h (conftest.py).
Regra: dá para cancelar pelo site até 1h antes do horário.
"""
import uuid

import pytest
from django.urls import reverse

from agenda.horarios import horarios_livres
from agenda.models import Agendamento

from .ajuda import momento


@pytest.fixture
def agendamento(barbeiro, corte):
    return Agendamento.objects.create(
        barbeiro=barbeiro, servico=corte, cliente_nome='João',
        cliente_whatsapp='11912345678', data_hora=momento('14/12/2026 10:00'),
    )


def _link(agendamento):
    return reverse('agenda:cancelar_cliente', args=[agendamento.codigo])


def test_cada_agendamento_tem_um_codigo_diferente(agendamento, barbeiro, corte):
    outro = Agendamento.objects.create(
        barbeiro=barbeiro, servico=corte, cliente_nome='Pedro',
        cliente_whatsapp='11988887777', data_hora=momento('14/12/2026 11:00'),
    )
    assert agendamento.codigo != outro.codigo


def test_link_mostra_o_agendamento_e_o_botao(client, agendamento):
    resposta = client.get(_link(agendamento))

    assert resposta.status_code == 200
    assert resposta.context['pode_cancelar'] is True
    assert 'Sim, cancelar meu horário' in resposta.content.decode()


def test_cliente_cancela_e_o_horario_volta_a_ficar_livre(client, agendamento, barbeiro, corte):
    resposta = client.post(_link(agendamento))

    assert resposta.status_code == 302   # volta para a mesma página por GET
    agendamento.refresh_from_db()
    assert agendamento.cancelado is True
    dia = momento('14/12/2026 10:00').date()
    assert momento('14/12/2026 10:00') in horarios_livres(barbeiro, corte, dia)


def test_com_menos_de_1h_nao_cancela_pelo_site(client, agendamento, relogio):
    relogio.move_to(momento('14/12/2026 09:10'), tick=False)   # faltam 50 min

    resposta = client.post(_link(agendamento))

    assert resposta.status_code == 200
    assert 'Chamar no WhatsApp' in resposta.content.decode()
    agendamento.refresh_from_db()
    assert agendamento.cancelado is False


def test_concluido_nao_pode_ser_cancelado(client, agendamento):
    agendamento.concluido = True
    agendamento.save()

    client.post(_link(agendamento))

    agendamento.refresh_from_db()
    assert agendamento.cancelado is False


def test_codigo_que_nao_existe_da_404(client, db):
    resposta = client.get(reverse('agenda:cancelar_cliente', args=[uuid.uuid4()]))

    assert resposta.status_code == 404


def test_confirmacao_mostra_o_link_de_cancelar(client, agendamento):
    # A confirmação lê o id na sessão (como depois de agendar)
    sessao = client.session
    sessao['agendamento_id'] = agendamento.pk
    sessao.save()

    html = client.get(reverse('agenda:confirmacao')).content.decode()

    assert f'http://testserver{_link(agendamento)}' in html
