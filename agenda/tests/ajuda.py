"""Funções pequenas que ajudam a escrever os testes."""
from datetime import datetime
from zoneinfo import ZoneInfo

FUSO = ZoneInfo('America/Sao_Paulo')


def momento(texto):
    """'14/12/2026 10:00' -> datetime com o fuso de São Paulo."""
    return datetime.strptime(texto, '%d/%m/%Y %H:%M').replace(tzinfo=FUSO)
