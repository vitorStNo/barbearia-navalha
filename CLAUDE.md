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
- Tarefa 10 concluída e testada pelo Vitor: /painel/ mostra a agenda do dia (?dia=AAAA-MM-DD, setas de dia anterior/próximo), resumo com total e faturamento previsto, link de WhatsApp do cliente, botões Concluir/Cancelar (POST em /painel/agendamento/<id>/concluir|cancelar/, cancelar pede confirmação) e avisos com messages. Concluído/cancelado esconde os botões (de propósito).
- Fase 3 concluída.
- 14/12/2026: adiantada boa parte da tarefa 14 (visual vintage, galeria com modal, animações e novidades na página inicial; detalhes na própria tarefa 14). Imagens só com licença livre, créditos em agenda/static/agenda/img/CREDITOS.md e agenda/galeria.py.
- Lição do dia: models.py importa barbearia.py, e horarios.py importa models.py. Por isso barbearia.py importa horarios dentro da função contexto() (senão dá importação circular).
- 16/12/2026: tarefa 11 concluída. 39 testes em agenda/tests/ (test_horarios, test_agendar, test_painel), rodar com `pytest`. O conftest.py congela o relógio na segunda 14/12/2026 às 8h (time-machine), e ajuda.py tem momento('14/12/2026 10:00'). Criados pytest.ini, requirements.txt e requirements-dev.txt. O agenda/tests.py vazio foi apagado.
- 16/12/2026: página inicial no estilo Awwwards (escolha do Vitor: JS puro, sem bibliotecas). A gravura antiga saiu a pedido dele. Detalhes na tarefa 14. Depoimentos são fictícios, com aviso de "projeto de portfólio" embaixo.
- Lição do dia: rolagem.js e cinema.js carregam com type="module", senão os dois `const reduzir` brigam no mesmo escopo global.
- Lição do dia: ao acrescentar linha num arquivo sem quebra de linha no fim, ela gruda na anterior (aconteceu no .gitignore: virou "db.sqlite3.pytest_cache/" e o banco deixou de ser ignorado; já corrigido).
- Próximo passo: o Vitor revisar a página inicial no navegador (abertura, porta "A cadeira é sua", vitrine, cursor) e depois seguir para a tarefa 12 (Docker), usando o requirements.txt.

## O que o sistema faz (versão 1)

- Cliente vê serviços e preços, escolhe barbeiro, dia e horário livre, e agenda com nome e WhatsApp.
- Dono entra com login e vê a agenda do dia, podendo cancelar ou marcar como concluído.
- Dono marca clientes de balcão (/painel/novo/, WhatsApp opcional) e registra pausas pelo painel.
- Cliente cancela sozinho pelo link secreto da confirmação (/cancelar/<codigo>/).
- Fora do escopo por enquanto: pagamento, lembretes.

## Regras da barbearia

- Funciona de segunda a sábado, das 9h às 19h. Domingo fechado.
- Horários oferecidos ao cliente andam de 10 em 10 minutos.
- Cada atendimento ocupa a duração do serviço + 10 minutos de folga.
- O serviço precisa terminar até as 19h (a folga do último cliente não conta).
- O cliente agenda de hoje até 5 dias à frente; horários que já passaram não aparecem.
- Almoço não é fixo: cada barbeiro registra pausas no model Bloqueio, pelo painel (ou pelo admin). A pausa fica entre 9h e 19h; se já houver cliente no período, registra e avisa.
- O cliente cancela pelo site até 1h antes (horarios.CANCELAR_ATE e pode_cancelar).
- A lógica fica em agenda/horarios.py.

## Estrutura atual

- Projeto Django em config/, app agenda/, banco SQLite.
- Models em agenda/models.py:
  - Barbeiro: nome, ativo
  - Servico: nome, preco (Decimal), duracao_minutos
  - Agendamento: barbeiro (FK), servico (FK), cliente_nome, cliente_whatsapp (pode ser vazio: balcão), data_hora, concluido, cancelado, criado_em, codigo (UUID do link de cancelamento; migration 0003 escrita à mão)
  - Bloqueio: barbeiro (FK), inicio, fim, motivo (almoço, folga etc.)
- Os quatro models estão registrados no admin. Superusuário "vitor" já criado.
- Configuração por variáveis de ambiente: .env (fora do Git) com DJANGO_DEBUG=1 e DJANGO_SECRET_KEY; modelo em .env.exemplo. Sem .env, DEBUG fica desligado e a chave é obrigatória. Testes usam config/settings_teste.py (funcionam sem .env).
- Produção: WhiteNoise (estáticos), gunicorn, Dockerfile + docker-compose.yml (modo produção, banco no volume "dados"), docker-entrypoint.sh (migrate + gunicorn). .gitattributes força LF nos .sh. Docker não está instalado no PC do Vitor (só no trabalho).
- Páginas de erro em agenda/templates/404.html e 500.html. Favicon, apple-touch-icon e previa-link.jpg (Open Graph) em agenda/static/agenda/img/.
- Prints do README em docs/prints/.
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
10. [x] Agenda do dia, com cancelar e concluir

Fase 4: acabamento
11. [x] Testes com pytest
12. [x] Docker (arquivos prontos e modo produção testado; falta o Vitor rodar `docker compose up --build` numa máquina com Docker)
13. [ ] Colocar no ar
14. [ ] Visual final e prints para o portfólio. Visual vintage já aplicado (escolha do Vitor): papel envelhecido, tinta preta e mostarda, gravuras antigas em agenda/static/agenda/img/ (créditos em CREDITOS.md e no rodapé), fontes Oswald, Playfair Display itálico e Inter. CSS em agenda/static/agenda/estilo.css. Página inicial com galeria de fotos (lista e créditos em agenda/galeria.py, JS em agenda/static/agenda/galeria.js, modal com <dialog>). Rolagem e cinema (16/12): agenda/static/agenda/rolagem.js (mede cada seção e guarda o progresso em --p, de 0 a 1; o CSS desenha) e cinema.js (abertura, títulos letra por letra, cursor próprio, botões magnéticos); CSS nas seções 16 e 17 do estilo.css. Seções na ordem: abertura (1ª visita da sessão), destaque com parallax, mergulho "A cadeira é sua" (porta de vidro com letreiro dourado que abre e vira a foto em tela cheia; foto em alta galeria-4-grande.webp), passos, "À moda antiga" (navalha que gira + texto que pega tinta), ritual com coluna grudada, números que contam, vitrine horizontal "Os cortes da casa", barbeiros, preços, depoimentos, dúvidas e chamada final com letreiro. Barra de progresso de poste no topo e transição entre páginas (@view-transition). Tudo respeita "reduzir movimento". Animações (entrada do destaque, aparecer ao rolar em agenda/static/agenda/efeitos.js, faixa rolante, poste de barbeiro, selo giratório), status "Aberto agora" (horarios.status_funcionamento, via context processor), seção "Nossos barbeiros" com próximo horário livre (horarios.proximo_horario_livre), dúvidas frequentes e botão flutuante de WhatsApp. Faltam os prints.
