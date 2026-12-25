"""Testes do painel: agendamento de balcão e pausas dos barbeiros.

Relógio congelado: segunda, 14/12/2026, às 8h (conftest.py).
"""
import pytest
from django.urls import reverse

from agenda.horarios import horarios_livres
from agenda.models import Agendamento, Bloqueio

from .ajuda import momento

DIA = '2026-12-14'


@pytest.fixture
def logado(client, dono):
    client.force_login(dono)
    return client


def _url_balcao(barbeiro, servico, dia=DIA):
    return f"{reverse('agenda:novo_agendamento')}?servico={servico.pk}&barbeiro={barbeiro.pk}&dia={dia}"


# ---------- balcão ----------

def test_balcao_exige_login_de_dono(client, db):
    resposta = client.get(reverse('agenda:novo_agendamento'))

    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse('agenda:entrar'))


def test_balcao_abre_com_o_dia_do_painel_ja_escolhido(logado, barbeiro, corte):
    resposta = logado.get(reverse('agenda:novo_agendamento'), {'dia': DIA})

    assert resposta.status_code == 200
    assert resposta.context['escolha'].initial['dia'] == DIA


def test_balcao_marca_sem_whatsapp_e_volta_para_o_painel(logado, barbeiro, corte):
    resposta = logado.post(_url_balcao(barbeiro, corte), {
        'horario': momento('14/12/2026 10:00').isoformat(),
        'cliente_nome': 'Seu Zé',
        'cliente_whatsapp': '',
    })

    assert resposta.status_code == 302
    assert resposta.url == f"{reverse('agenda:painel')}?dia={DIA}"
    agendamento = Agendamento.objects.get()
    assert agendamento.cliente_nome == 'Seu Zé'
    assert agendamento.cliente_whatsapp == ''
    assert agendamento.whatsapp_link == ''   # não cai no número da barbearia


def test_balcao_com_whatsapp_valida_o_numero(logado, barbeiro, corte):
    resposta = logado.post(_url_balcao(barbeiro, corte), {
        'horario': momento('14/12/2026 10:00').isoformat(),
        'cliente_nome': 'Seu Zé',
        'cliente_whatsapp': '123',
    })

    assert resposta.status_code == 200   # voltou com erro
    assert 'Digite o número com DDD' in resposta.content.decode()
    assert not Agendamento.objects.exists()


def test_balcao_nao_encaixa_por_cima_de_outro_cliente(logado, barbeiro, corte):
    Agendamento.objects.create(
        barbeiro=barbeiro, servico=corte, cliente_nome='Primeiro',
        cliente_whatsapp='11912345678', data_hora=momento('14/12/2026 10:00'),
    )

    resposta = logado.post(_url_balcao(barbeiro, corte), {
        'horario': momento('14/12/2026 10:00').isoformat(),
        'cliente_nome': 'Segundo',
    })

    assert resposta.status_code == 200
    assert Agendamento.objects.count() == 1


def test_painel_mostra_traco_para_cliente_sem_whatsapp(logado, barbeiro, corte):
    Agendamento.objects.create(
        barbeiro=barbeiro, servico=corte, cliente_nome='Seu Zé',
        cliente_whatsapp='', data_hora=momento('14/12/2026 10:00'),
    )

    html = logado.get(reverse('agenda:painel')).content.decode()

    assert 'Seu Zé' in html
    assert 'wa.me/55\"' not in html   # nenhum link de WhatsApp vazio


# ---------- pausas ----------

def _pausa(barbeiro, inicio='12:00', fim='13:00', dia=DIA, motivo='Almoço'):
    return {'barbeiro': barbeiro.pk, 'dia': dia, 'inicio': inicio, 'fim': fim, 'motivo': motivo}


def test_pausa_pelo_painel_esconde_os_horarios(logado, barbeiro, corte):
    resposta = logado.post(reverse('agenda:nova_pausa'), _pausa(barbeiro))

    assert resposta.status_code == 302
    assert resposta.url == f"{reverse('agenda:painel')}?dia={DIA}"
    pausa = Bloqueio.objects.get()
    assert pausa.motivo == 'Almoço'
    livres = horarios_livres(barbeiro, corte, momento('14/12/2026 12:00').date())
    assert momento('14/12/2026 12:00') not in livres
    # 11:30 + 30 min termina exatamente quando a pausa começa: pode
    assert momento('14/12/2026 11:30') in livres


def test_pausa_com_fim_antes_do_inicio_volta_com_erro(logado, barbeiro):
    resposta = logado.post(reverse('agenda:nova_pausa'), _pausa(barbeiro, '13:00', '12:00'))

    assert resposta.status_code == 200
    assert 'precisa ser depois do início' in resposta.content.decode()
    assert resposta.context['pausa_aberta'] is True   # o formulário já abre
    assert not Bloqueio.objects.exists()


def test_pausa_fora_do_horario_da_casa_e_recusada(logado, barbeiro):
    resposta = logado.post(reverse('agenda:nova_pausa'), _pausa(barbeiro, '18:30', '19:30'))

    assert resposta.status_code == 200
    assert not Bloqueio.objects.exists()


def test_pausa_por_cima_de_cliente_avisa_o_dono(logado, barbeiro, corte):
    Agendamento.objects.create(
        barbeiro=barbeiro, servico=corte, cliente_nome='João',
        cliente_whatsapp='11912345678', data_hora=momento('14/12/2026 11:50'),
    )

    resposta = logado.post(reverse('agenda:nova_pausa'), _pausa(barbeiro), follow=True)

    assert Bloqueio.objects.count() == 1   # registra mesmo assim
    assert 'já tem cliente marcado nesse período: João' in resposta.content.decode()


def test_remover_pausa_devolve_os_horarios(logado, barbeiro, corte):
    pausa = Bloqueio.objects.create(
        barbeiro=barbeiro, inicio=momento('14/12/2026 12:00'), fim=momento('14/12/2026 13:00'),
    )

    resposta = logado.post(reverse('agenda:remover_pausa', args=[pausa.pk]))

    assert resposta.status_code == 302
    assert not Bloqueio.objects.exists()
    livres = horarios_livres(barbeiro, corte, momento('14/12/2026 12:00').date())
    assert momento('14/12/2026 12:00') in livres


def test_pausas_so_por_post_e_com_login(client, logado, barbeiro):
    pausa = Bloqueio.objects.create(
        barbeiro=barbeiro, inicio=momento('14/12/2026 12:00'), fim=momento('14/12/2026 13:00'),
    )
    assert logado.get(reverse('agenda:remover_pausa', args=[pausa.pk])).status_code == 405

    logado.logout()
    client.post(reverse('agenda:remover_pausa', args=[pausa.pk]))
    assert Bloqueio.objects.exists()
