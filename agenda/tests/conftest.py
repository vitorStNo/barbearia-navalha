"""Preparações (fixtures) usadas por vários testes.

O pytest lê este arquivo sozinho. Um teste usa uma fixture só de colocar
o nome dela nos parâmetros, ex.: def test_algo(barbeiro, corte): ...
"""
from decimal import Decimal

import pytest

from agenda.models import Barbeiro, Servico

from .ajuda import momento


@pytest.fixture(autouse=True)
def relogio(time_machine):
    """Congela o relógio numa segunda-feira, 14/12/2026, às 8h (antes de abrir).

    autouse=True: vale para todos os testes, sem precisar pedir. Assim o
    resultado não muda conforme o dia e a hora em que o teste roda.
    Para mudar a hora dentro de um teste: relogio.move_to(momento('...'), tick=False)
    """
    time_machine.move_to(momento('14/12/2026 08:00'), tick=False)
    return time_machine


@pytest.fixture
def barbeiro(db):
    # `db` libera o acesso ao banco (um banco temporário, só de teste)
    return Barbeiro.objects.create(nome='Flavio')


@pytest.fixture
def outro_barbeiro(db):
    return Barbeiro.objects.create(nome='Marcos')


@pytest.fixture
def corte(db):
    return Servico.objects.create(nome='Corte degradê', preco=Decimal('40'), duracao_minutos=30)


@pytest.fixture
def corte_e_barba(db):
    return Servico.objects.create(nome='Corte + barba', preco=Decimal('60'), duracao_minutos=50)


@pytest.fixture
def dono(django_user_model):
    """Usuário com acesso ao painel (is_staff=True)."""
    return django_user_model.objects.create_user(
        username='dono', password='senha-de-teste', is_staff=True
    )
