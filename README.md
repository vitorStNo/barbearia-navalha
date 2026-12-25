# Barbearia Navalha

Sistema de agendamento online para uma barbearia de bairro, feito com Django.
O cliente marca o horário pelo celular em menos de um minuto; o dono acompanha
a agenda do dia, marca clientes de balcão e registra as pausas dos barbeiros.

> Projeto de portfólio: a barbearia é fictícia, os depoimentos são inventados e
> as fotos são imagens de exemplo em domínio público (CC0).

![Página inicial](docs/prints/inicio.png)

| Agendamento | No celular | Página 404 |
|---|---|---|
| ![Tela de agendamento com os horários livres](docs/prints/agendar.png) | ![Página inicial no celular](docs/prints/celular.png) | ![Página 404 personalizada](docs/prints/erro-404.png) |

## Funcionalidades

**Para o cliente**
- Vê os serviços e preços, os barbeiros e o próximo horário livre de cada um
- Agenda em duas etapas: serviço, barbeiro e dia; depois horário, nome e WhatsApp
- Só aparecem horários realmente livres (veja as regras abaixo)
- Recebe um link secreto para cancelar sozinho, até 1 hora antes
- Botão de WhatsApp com a mensagem pronta para remarcar

**Para o dono** (`/painel/`, com login)
- Agenda do dia com total de atendimentos e faturamento previsto
- Concluir ou cancelar atendimentos
- Agendamento de balcão (cliente que ligou ou chegou sem marcar), com WhatsApp opcional
- Pausas dos barbeiros (almoço, médico...) direto pelo painel, com aviso se já houver cliente no período

## Regras de horário

- Segunda a sábado, das 9h às 19h; domingo fechado
- Horários de 10 em 10 minutos
- Cada atendimento ocupa a duração do serviço + 10 minutos de folga
- O serviço precisa terminar até as 19h
- O cliente agenda de hoje até 5 dias à frente; horários que já passaram não aparecem
- Toda a lógica fica em `agenda/horarios.py`, coberta por testes

## Tecnologias

- Python 3.15 e Django 6.1
- SQLite
- HTML, CSS e JavaScript puro (sem frameworks): animações de rolagem, galeria com `<dialog>`, `@property` no CSS
- pytest, pytest-django e time-machine (relógio congelado nos testes)
- Docker, gunicorn e WhiteNoise para produção

## Como rodar no seu computador

1. Clone o repositório e entre na pasta
2. Crie e ative o ambiente virtual
3. `pip install -r requirements-dev.txt`
4. Copie o `.env.exemplo` para `.env` e gere uma chave secreta (o comando está no próprio arquivo)
5. `python manage.py migrate`
6. `python manage.py createsuperuser` (o login do dono)
7. `python manage.py runserver` e abra http://127.0.0.1:8000

Os barbeiros e serviços são cadastrados pelo admin (`/admin/`).

## Como rodar com Docker

Com o `.env` criado (passo 4 acima):

```
docker compose up --build
```

Abra http://localhost:8000. O container roda em **modo produção** (DEBUG desligado,
gunicorn e WhiteNoise), igual ao site no ar. O banco fica no volume `dados`, então
recriar o container não apaga os agendamentos. Para criar o login do dono:

```
docker compose exec web python manage.py createsuperuser
```

## Testes

```
pytest
```

São mais de 60 testes, em `agenda/tests/`: regras de horário, agendamento do cliente,
cancelamento pelo link, painel do dono (balcão e pausas), página 404 e prévia de link.
O relógio fica congelado numa segunda-feira às 8h, então o resultado não depende do
dia em que os testes rodam.

## Decisões técnicas

- **Segredos fora do código:** configurações sensíveis vêm de variáveis de ambiente
  (`.env`). Sem configuração, o site sobe no modo seguro (DEBUG desligado).
- **Horários recalculados no envio:** se dois clientes escolhem o mesmo horário, o
  segundo recebe "esse horário não está mais disponível".
- **Link de cancelamento com UUID:** impossível de adivinhar, ao contrário de um id
  sequencial (1, 2, 3...).
- **Ações que mudam dados só por POST:** concluir, cancelar e sair nunca são links simples.
- **Acessibilidade:** todas as animações respeitam a opção "reduzir movimento" do sistema.

## Próximos passos

- Lembrete automático no WhatsApp na véspera do horário
- Relatório mensal de faturamento por barbeiro
- Banco PostgreSQL quando houver mais de uma barbearia

## Créditos

Fotos e gravuras: veja `agenda/static/agenda/img/CREDITOS.md`.
