"""Testes das regras de horário (agenda/horarios.py).

Lembrete: o relógio está congelado na segunda, 14/12/2026, às 8h (conftest.py).
"""
from datetime import date

from agenda.horarios import (
    dias_disponiveis,
    horarios_livres,
    proximo_horario_livre,
    status_funcionamento,
)
from agenda.models import Agendamento, Bloqueio

from .ajuda import momento

SEGUNDA = date(2026, 12, 14)


def agendar(barbeiro, servico, quando, **extras):
    """Cria um agendamento direto no banco, para ocupar um horário."""
    return Agendamento.objects.create(
        barbeiro=barbeiro,
        servico=servico,
        cliente_nome='Cliente Teste',
        cliente_whatsapp='11912345678',
        data_hora=momento(quando),
        **extras,
    )


# ---------- dias_disponiveis ----------

def test_dias_vao_de_hoje_ate_5_dias_sem_domingo(relogio):
    # Quinta 17/12: os próximos 5 dias passam pelo domingo 20/12
    relogio.move_to(momento('17/12/2026 08:00'), tick=False)

    assert dias_disponiveis() == [
        date(2026, 12, 17),  # quinta (hoje)
        date(2026, 12, 18),  # sexta
        date(2026, 12, 19),  # sábado
        # domingo 20/12 fica de fora
        date(2026, 12, 21),  # segunda
        date(2026, 12, 22),  # terça (5 dias à frente)
    ]


# ---------- horarios_livres ----------

def test_dia_vazio_vai_das_9h_ate_o_ultimo_horario_que_termina_as_19h(barbeiro, corte):
    livres = horarios_livres(barbeiro, corte, SEGUNDA)

    assert livres[0] == momento('14/12/2026 09:00')
    assert livres[1] == momento('14/12/2026 09:10')  # de 10 em 10 minutos
    # Corte de 30 min: o último começa 18h30 e termina 19h em ponto
    assert livres[-1] == momento('14/12/2026 18:30')


def test_servico_mais_longo_tem_ultimo_horario_mais_cedo(barbeiro, corte_e_barba):
    livres = horarios_livres(barbeiro, corte_e_barba, SEGUNDA)

    # 50 minutos: 18h10 + 50 min = 19h
    assert livres[-1] == momento('14/12/2026 18:10')


def test_domingo_nao_tem_horario(barbeiro, corte):
    assert horarios_livres(barbeiro, corte, date(2026, 12, 20)) == []


def test_dia_passado_ou_longe_demais_nao_tem_horario(barbeiro, corte):
    assert horarios_livres(barbeiro, corte, date(2026, 12, 12)) == []  # sábado passado
    assert horarios_livres(barbeiro, corte, date(2026, 12, 21)) == []  # 7 dias à frente


def test_horario_que_ja_passou_nao_aparece(relogio, barbeiro, corte):
    relogio.move_to(momento('14/12/2026 10:05'), tick=False)

    livres = horarios_livres(barbeiro, corte, SEGUNDA)

    assert livres[0] == momento('14/12/2026 10:10')


def test_agendamento_ocupa_duracao_mais_folga(barbeiro, corte):
    # Corte às 10h: ocupa de 10h00 até 10h40 (30 min + 10 de folga)
    agendar(barbeiro, corte, '14/12/2026 10:00')

    livres = horarios_livres(barbeiro, corte, SEGUNDA)

    # Antes: 9h20 ainda cabe (termina 9h50, folga até 10h00)
    assert momento('14/12/2026 09:20') in livres
    # 9h30 não cabe: a folga dele invadiria o cliente das 10h
    assert momento('14/12/2026 09:30') not in livres
    assert momento('14/12/2026 10:00') not in livres
    assert momento('14/12/2026 10:30') not in livres
    # Depois: 10h40 já está livre
    assert momento('14/12/2026 10:40') in livres


def test_agendamento_cancelado_libera_o_horario(barbeiro, corte):
    agendar(barbeiro, corte, '14/12/2026 10:00', cancelado=True)

    assert momento('14/12/2026 10:00') in horarios_livres(barbeiro, corte, SEGUNDA)


def test_agendamento_de_outro_barbeiro_nao_atrapalha(barbeiro, outro_barbeiro, corte):
    agendar(outro_barbeiro, corte, '14/12/2026 10:00')

    assert momento('14/12/2026 10:00') in horarios_livres(barbeiro, corte, SEGUNDA)


def test_bloqueio_do_barbeiro_tira_os_horarios(barbeiro, corte):
    Bloqueio.objects.create(
        barbeiro=barbeiro,
        inicio=momento('14/12/2026 12:00'),
        fim=momento('14/12/2026 13:00'),
        motivo='Almoço',
    )

    livres = horarios_livres(barbeiro, corte, SEGUNDA)

    # 11h30 termina 12h em ponto: pode (a folga não conta antes de bloqueio)
    assert momento('14/12/2026 11:30') in livres
    assert momento('14/12/2026 11:40') not in livres
    assert momento('14/12/2026 12:50') not in livres
    assert momento('14/12/2026 13:00') in livres


# ---------- proximo_horario_livre ----------

def test_proximo_horario_livre_e_hoje_as_9h(barbeiro, corte):
    assert proximo_horario_livre(barbeiro, corte) == momento('14/12/2026 09:00')


def test_proximo_horario_livre_pula_o_domingo(relogio, barbeiro, corte):
    # Sábado 18h50: o último corte do dia (18h30) já passou
    relogio.move_to(momento('19/12/2026 18:50'), tick=False)

    assert proximo_horario_livre(barbeiro, corte) == momento('21/12/2026 09:00')


def test_sem_nenhum_horario_livre_devolve_none(barbeiro, corte):
    # Barbeiro de folga a semana toda
    Bloqueio.objects.create(
        barbeiro=barbeiro,
        inicio=momento('14/12/2026 00:00'),
        fim=momento('20/12/2026 00:00'),
        motivo='Férias',
    )

    assert proximo_horario_livre(barbeiro, corte) is None


# ---------- status_funcionamento ----------
# Aqui não precisa do relógio: a função aceita o "agora" como parâmetro.

def test_aberto_durante_o_expediente():
    status = status_funcionamento(momento('14/12/2026 10:00'))

    assert status['aberto'] is True
    assert status['texto'] == 'Aberto agora · fecha às 19h'


def test_antes_das_9h_abre_hoje():
    status = status_funcionamento(momento('14/12/2026 08:00'))

    assert status['aberto'] is False
    assert status['texto'] == 'Fechado · abre hoje às 9h'


def test_as_19h_ja_fechou_e_abre_amanha():
    status = status_funcionamento(momento('14/12/2026 19:00'))

    assert status['aberto'] is False
    assert status['texto'] == 'Fechado · abre amanhã às 9h'


def test_sabado_a_noite_abre_segunda():
    status = status_funcionamento(momento('19/12/2026 20:00'))

    assert status['texto'] == 'Fechado · abre segunda às 9h'


def test_domingo_fechado_o_dia_todo():
    status = status_funcionamento(momento('20/12/2026 10:00'))

    assert status['aberto'] is False
    assert status['texto'] == 'Fechado · abre amanhã às 9h'
