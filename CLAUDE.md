# Barbearia Navalha

Projeto pessoal de portfólio do Vitor: sistema de agendamento online para uma barbearia fictícia, feito com Django.

## Sobre o Vitor

- Estagiário de desenvolvimento de sistemas, usa Django, Docker e Git no trabalho.
- Está aprendendo: explique cada passo de forma simples, em português, antes de fazer.
- O assistente (Claude) se chama Alita; o usuário é o Vitor.
- Comandos de terminal sempre em blocos separados, um por bloco, prontos para copiar.
- Ambiente: Windows, PowerShell no terminal do VS Code, projeto em D:\projetos\barbearia-navalha.
- Ativar o ambiente virtual: .venv\Scripts\Activate.ps1

## Rotina de início e fim do dia

Quando o Vitor disser **"encerrar o dia"**:
1. Fazer commit do que estiver pendente e push para o GitHub.
2. Atualizar a seção "Onde paramos" abaixo (o que foi feito, o que falta, próximo passo) e incluir no commit.
3. Parar o servidor, se a Alita tiver subido um.
4. Responder com um resumo curto do dia.

Quando o Vitor disser **"e ai alita"** (começar o dia):
1. `git pull` e `git status`, para conferir se está tudo em dia.
2. Aplicar migrations pendentes (`migrate`).
3. Subir o servidor em segundo plano com `.venv\Scripts\python.exe manage.py runserver` e conferir se responde.
4. Ler "Onde paramos" e explicar o contexto: onde estamos na lista de tarefas, o que foi feito por último e qual o próximo passo.

## Onde paramos

- Fase 1 concluída. Tarefa 5 (página inicial) concluída.
- Tarefa 6 concluída: tela /agendar/ em duas etapas (GET: serviço, barbeiro e dia; POST: horário, nome e WhatsApp), forms em agenda/forms.py, botão "Agendar" na página inicial. O id do agendamento fica na sessão para a confirmação.
- Tarefa 7 concluída: /agendado/ mostra dia da semana, horário de início e fim (propriedade Agendamento.fim) e WhatsApp formatado (Agendamento.whatsapp_formatado).
- Tarefa 8 concluída: dados da barbearia em settings.py (BARBEARIA_WHATSAPP, BARBEARIA_ENDERECO, BARBEARIA_HORARIO), context processor em agenda/barbearia.py, rodapé com Maps e WhatsApp, botão "cancelar ou remarcar" com mensagem pronta na confirmação. O WhatsApp é o número real do Vitor (escolha dele).
- Fase 2 concluída.
- Tarefa 9 concluída: login com as views prontas do Django em /painel/entrar/ e /painel/sair/ (logout só por POST). /painel/ protegido com @staff_member_required. Link "Área do dono" no rodapé.
- Tarefa 10 implementada e testada pela Alita, falta o Vitor testar no navegador e marcar [x]: /painel/ mostra a agenda do dia (?dia=AAAA-MM-DD, setas de dia anterior/próximo), resumo com total e faturamento previsto, link de WhatsApp do cliente, botões Concluir/Cancelar (POST em /painel/agendamento/<id>/concluir|cancelar/, cancelar pede confirmação) e avisos com messages.
- Há um agendamento real de teste do Vitor ("Vitor Hugo", 02/12 às 18:10 com Flavio) para testar Concluir/Cancelar.
- Próximo passo: Vitor testa a tarefa 10 no navegador; depois Fase 4, começando pela tarefa 11 (testes com pytest).

## O que o sistema faz (versão 1)

- Cliente vê serviços e preços, escolhe barbeiro, dia e horário livre, e agenda com nome e WhatsApp.
- Dono entra com login e vê a agenda do dia, podendo cancelar ou marcar como concluído.
- Fora do escopo por enquanto: pagamento, lembretes.

## Regras da barbearia

- Funciona de segunda a sábado, das 9h às 19h. Domingo fechado.
- Horários oferecidos ao cliente andam de 10 em 10 minutos.
- Cada atendimento ocupa a duração do serviço + 10 minutos de folga.
- O serviço precisa terminar até as 19h (a folga do último cliente não conta).
- O cliente agenda de hoje até 5 dias à frente; horários que já passaram não aparecem.
- Almoço não é fixo: cada barbeiro registra pausas no model Bloqueio, pelo admin.
- A lógica fica em agenda/horarios.py.

## Estrutura atual

- Projeto Django em config/, app agenda/, banco SQLite.
- Models em agenda/models.py:
  - Barbeiro: nome, ativo
  - Servico: nome, preco (Decimal), duracao_minutos
  - Agendamento: barbeiro (FK), servico (FK), cliente_nome, cliente_whatsapp, data_hora, concluido, cancelado, criado_em
  - Bloqueio: barbeiro (FK), inicio, fim, motivo (almoço, folga etc.)
- Os quatro models estão registrados no admin. Superusuário "vitor" já criado.
- Repositório: github.com/vitorStNo/barbearia-navalha

## Lista de tarefas

Fase 1: base
1. [x] Criar o projeto Django e o repositório no GitHub
2. [x] README
3. [x] Models Barbeiro, Servico e Agendamento
4. [x] Cadastrar barbeiros (Flavio, Marcos) e serviços (Corte degradê R$40/30min, Barba completa R$30/20min, Corte + barba R$60/50min, Sobrancelha R$15/10min) pelo admin

Fase 2: o cliente agenda
5. [x] Página inicial com serviços e preços
6. [x] Tela de agendamento com horários livres (a parte mais difícil)
7. [x] Página de confirmação
8. [x] Botão de WhatsApp e endereço

Fase 3: o dono gerencia
9. [x] Login do dono
10. [ ] Agenda do dia, com cancelar e concluir

Fase 4: acabamento
11. [ ] Testes com pytest
12. [ ] Docker
13. [ ] Colocar no ar
14. [ ] Visual final (tema escuro com dourado, fontes Oswald e Inter) e prints para o portfólio
