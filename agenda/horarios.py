"""Regras de horário da barbearia e cálculo dos horários livres."""
from datetime import datetime, time, timedelta

from django.utils import timezone

from .models import Agendamento, Bloqueio

ABERTURA = time(9, 0)
FECHAMENTO = time(19, 0)
PASSO = timedelta(minutes=10)   # horários oferecidos andam de 10 em 10 min
FOLGA = timedelta(minutes=10)   # intervalo depois de cada atendimento
DIAS_A_FRENTE = 5
DOMINGO = 6                     # em Python, segunda = 0 ... domingo = 6


def dias_disponiveis():
    """Dias em que o cliente pode agendar: hoje até 5 dias à frente, sem domingo."""
    hoje = timezone.localdate()
    dias = []
    for i in range(DIAS_A_FRENTE + 1):
        dia = hoje + timedelta(days=i)
        if dia.weekday() != DOMINGO:
            dias.append(dia)
    return dias


def _sobrepoe(inicio_a, fim_a, inicio_b, fim_b):
    """True se os intervalos [inicio_a, fim_a) e [inicio_b, fim_b) se cruzam."""
    return inicio_a < fim_b and inicio_b < fim_a


def horarios_livres(barbeiro, servico, dia):
    """Lista de horários (datetime) em que o barbeiro pode fazer o serviço no dia."""
    if dia not in dias_disponiveis():
        return []

    duracao = timedelta(minutes=servico.duracao_minutos)
    abertura = timezone.make_aware(datetime.combine(dia, ABERTURA))
    fechamento = timezone.make_aware(datetime.combine(dia, FECHAMENTO))
    agora = timezone.now()

    # Cada agendamento ocupa: duração do serviço + folga.
    agendamentos = (
        Agendamento.objects
        .filter(barbeiro=barbeiro, cancelado=False, data_hora__date=dia)
        .select_related('servico')
    )
    ocupados = []
    for ag in agendamentos:
        fim = ag.data_hora + timedelta(minutes=ag.servico.duracao_minutos) + FOLGA
        ocupados.append((ag.data_hora, fim))

    bloqueios = Bloqueio.objects.filter(
        barbeiro=barbeiro, inicio__lt=fechamento, fim__gt=abertura
    )

    livres = []
    inicio = abertura
    while inicio + duracao <= fechamento:   # o serviço tem que terminar até as 19h
        fim = inicio + duracao
        fim_com_folga = fim + FOLGA

        livre = inicio > agora
        # Contra agendamentos: o novo também precisa da folga antes do próximo cliente.
        if livre and any(_sobrepoe(inicio, fim_com_folga, a, b) for a, b in ocupados):
            livre = False
        # Contra bloqueios: basta o serviço terminar antes da pausa começar.
        if livre and any(_sobrepoe(inicio, fim, b.inicio, b.fim) for b in bloqueios):
            livre = False

        if livre:
            livres.append(inicio)
        inicio += PASSO

    return livres
