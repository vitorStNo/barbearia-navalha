# Barbearia Navalha

Projeto pessoal de portfólio do Vitor: sistema de agendamento online para uma barbearia fictícia, feito com Django.

## Sobre o Vitor

- Estagiário de desenvolvimento de sistemas, usa Django, Docker e Git no trabalho.
- Está aprendendo: explique cada passo de forma simples, em português, antes de fazer.
- O assistente (Claude) se chama Alita; o usuário é o Vitor.
- Comandos de terminal sempre em blocos separados, um por bloco, prontos para copiar.
- Ambiente: Windows, PowerShell no terminal do VS Code, projeto em D:\projetos\barbearia-navalha.
- Ativar o ambiente virtual: .venv\Scripts\Activate.ps1

## O que o sistema faz (versão 1)

- Cliente vê serviços e preços, escolhe barbeiro, dia e horário livre, e agenda com nome e WhatsApp.
- Dono entra com login e vê a agenda do dia, podendo cancelar ou marcar como concluído.
- Fora do escopo por enquanto: pagamento, lembretes.

## Estrutura atual

- Projeto Django em config/, app agenda/, banco SQLite.
- Models em agenda/models.py:
  - Barbeiro: nome, ativo
  - Servico: nome, preco (Decimal), duracao_minutos
  - Agendamento: barbeiro (FK), servico (FK), cliente_nome, cliente_whatsapp, data_hora, concluido, cancelado, criado_em
- Os três models estão registrados no admin. Superusuário "vitor" já criado.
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
