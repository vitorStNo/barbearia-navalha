# Barbearia Navalha

Sistema de agendamento online para uma barbearia, feito com Django.

## Funcionalidades (em desenvolvimento)

- Cliente vê serviços e preços
- Cliente escolhe barbeiro, dia e horário livre
- Dono acessa a agenda do dia com login

## Tecnologias

- Python
- Django
- SQLite

## Como rodar

1. Clone o repositório
2. Crie e ative o ambiente virtual
3. Rode `pip install -r requirements.txt`
4. Rode `python manage.py migrate`
5. Rode `python manage.py runserver`

## Testes

Os testes usam pytest e ficam em `agenda/tests/`. Eles cobrem as regras de horário, o agendamento do cliente e o painel do dono.

1. Rode `pip install -r requirements-dev.txt`
2. Rode `pytest`    