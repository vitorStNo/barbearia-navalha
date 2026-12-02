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

Quando o Vitor disser **"boa noite"** (encerrar o dia):
1. Fazer commit do que estiver pendente e push para o GitHub.
2. Atualizar a seção "Onde paramos" abaixo (o que foi feito, o que falta, próximo passo) e incluir no commit.
3. Parar o servidor, se a Alita tiver subido um.
4. Responder com um resumo curto do dia.

Quando o Vitor disser **"bom dia"** (começar o dia):
1. `git pull` e `git status`, para conferir se está tudo em dia.
2. Aplicar migrations pendentes (`migrate`).
3. Subir o servidor em segundo plano com `.venv\Scripts\python.exe manage.py runserver` e conferir se responde.
4. Ler "Onde paramos" e explicar o contexto: onde estamos na lista de tarefas, o que foi feito por último e qual o próximo passo.

## Onde paramos

- Fase 1 concluída. Tarefa 5 (página inicial) concluída.
- Tarefa 6 em andamento: regras definidas (ver "Regras da barbearia"), model Bloqueio criado e lógica de horários livres pronta e testada em agenda/horarios.py.
- Próximo passo: a tela de agendamento, onde o cliente escolhe serviço, barbeiro e dia, vê os horários livres e preenche nome e WhatsApp.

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
6. [ ] Tela de agendamento com horários livres (a parte mais difícil)
7. [ ] Página de confirmação
8. [ ] Botão de WhatsApp e endereço

Fase 3: o dono gerencia
9. [ ] Login do dono
10. [ ] Agenda do dia, com cancelar e concluir

Fase 4: acabamento
11. [ ] Testes com pytest
12. [ ] Docker
13. [ ] Colocar no ar
14. [ ] Visual final (tema escuro com dourado, fontes Oswald e Inter) e prints para o portfólio
