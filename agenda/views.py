from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.views.decorators.http import require_POST

from .barbearia import link_whatsapp
from .forms import BalcaoForm, ConfirmacaoForm, EscolhaForm, PausaForm
from .galeria import FOTOS
from .horarios import (
    CANCELAR_ATE, DIAS_A_FRENTE, horarios_livres, pode_cancelar, proximo_horario_livre,
)
from .models import Agendamento, Barbeiro, Bloqueio, Servico

# Atalho: as views do dono exigem login de staff e mandam para a tela de entrar
so_dono = staff_member_required(login_url='agenda:entrar')


def _rotulo_dia(dia):
    """'Hoje', 'Amanhã' ou 'Quinta-feira, 17/12'."""
    hoje = timezone.localdate()
    if dia == hoje:
        return 'Hoje'
    if dia == hoje + timedelta(days=1):
        return 'Amanhã'
    return date_format(dia, 'l, d/m')


def inicio(request):
    servicos = Servico.objects.order_by('preco')

    # O "próximo horário livre" depende da duração do serviço. Usamos o serviço
    # mais pedido (no empate, o mais barato), e a página diz qual é.
    servico_padrao = (
        Servico.objects.annotate(pedidos=Count('agendamento'))
        .order_by('-pedidos', 'preco')
        .first()
    )
    barbeiros = []
    for barbeiro in Barbeiro.objects.filter(ativo=True).order_by('nome'):
        proximo = proximo_horario_livre(barbeiro, servico_padrao) if servico_padrao else None
        if proximo:
            proximo = timezone.localtime(proximo)
        barbeiros.append({
            'barbeiro': barbeiro,
            'proximo': proximo,
            'rotulo_dia': _rotulo_dia(proximo.date()) if proximo else '',
        })

    return render(request, 'agenda/inicio.html', {
        'servicos': servicos,
        'fotos': FOTOS,
        'barbeiros': barbeiros,
        'servico_padrao': servico_padrao,
        'dias_a_frente': DIAS_A_FRENTE,
    })


def agendar(request):
    """Tela de agendamento em duas etapas.

    Etapa 1 (GET): serviço, barbeiro e dia vêm na URL.
    Etapa 2 (POST): horário, nome e WhatsApp; grava o agendamento.
    """
    # Só valida a etapa 1 quando os três campos vieram. Se veio só o serviço
    # (ex.: botão "Agendar" da página inicial), ele apenas já aparece marcado.
    if all(request.GET.get(campo) for campo in ('servico', 'barbeiro', 'dia')):
        escolha = EscolhaForm(request.GET)
    else:
        escolha = EscolhaForm(initial=request.GET.dict())

    confirmacao = None
    if escolha.is_bound and escolha.is_valid():
        servico = escolha.cleaned_data['servico']
        barbeiro = escolha.cleaned_data['barbeiro']
        dia = escolha.cleaned_data['dia']
        # Calculado de novo a cada pedido: se alguém pegou um horário
        # enquanto o cliente preenchia, ele some da lista e o form recusa.
        horarios = horarios_livres(barbeiro, servico, dia)

        if request.method == 'POST':
            confirmacao = ConfirmacaoForm(request.POST, horarios=horarios)
            if confirmacao.is_valid():
                agendamento = Agendamento.objects.create(
                    servico=servico,
                    barbeiro=barbeiro,
                    data_hora=confirmacao.cleaned_data['horario'],
                    cliente_nome=confirmacao.cleaned_data['cliente_nome'],
                    cliente_whatsapp=confirmacao.cleaned_data['cliente_whatsapp'],
                )
                # Guarda na sessão para só este cliente ver a confirmação.
                request.session['agendamento_id'] = agendamento.pk
                # Redireciona para o F5 não gravar o agendamento duas vezes.
                return redirect('agenda:confirmacao')
        else:
            confirmacao = ConfirmacaoForm(horarios=horarios)

    return render(request, 'agenda/agendar.html', {
        'escolha': escolha,
        'confirmacao': confirmacao,
    })


def _link_remarcar(agendamento):
    """Link de WhatsApp com a mensagem "preciso cancelar ou remarcar" pronta."""
    # Ex.: "quarta-feira, 02/12 às 09:00" (o Django traduz o dia da semana).
    quando = date_format(timezone.localtime(agendamento.data_hora), r'l, d/m \à\s H:i')
    mensagem = (
        f'Olá! Sou {agendamento.cliente_nome}, tenho {agendamento.servico} '
        f'com {agendamento.barbeiro} na {quando.lower()} '
        'e preciso cancelar ou remarcar.'
    )
    return link_whatsapp(mensagem)


def confirmacao(request):
    """Mostra o agendamento que acabou de ser feito."""
    agendamento_id = request.session.get('agendamento_id')
    if agendamento_id is None:
        return redirect('agenda:inicio')
    agendamento = get_object_or_404(
        Agendamento.objects.select_related('servico', 'barbeiro'),
        pk=agendamento_id,
    )
    return render(request, 'agenda/confirmacao.html', {
        'agendamento': agendamento,
        'link_remarcar': _link_remarcar(agendamento),
        # Endereço completo (https://...): o cliente pode guardar ou mandar para si mesmo
        'link_cancelar': request.build_absolute_uri(
            reverse('agenda:cancelar_cliente', args=[agendamento.codigo])
        ),
        'horas_cancelar': int(CANCELAR_ATE.total_seconds() // 3600),
    })


def cancelar_cliente(request, codigo):
    """O cliente cancela o próprio horário pelo link secreto (sem login).

    GET mostra o agendamento e o botão; POST cancela (se ainda dá tempo).
    """
    agendamento = get_object_or_404(
        Agendamento.objects.select_related('servico', 'barbeiro'), codigo=codigo,
    )
    pode = pode_cancelar(agendamento)

    if request.method == 'POST' and pode:
        # Cancelado libera o horário: horarios_livres() ignora os cancelados.
        agendamento.cancelado = True
        agendamento.save(update_fields=['cancelado'])
        messages.success(request, 'Pronto, seu horário foi cancelado. Esperamos você outro dia!')
        # Volta para a mesma página por GET: o F5 não tenta cancelar de novo
        return redirect('agenda:cancelar_cliente', codigo=codigo)

    return render(request, 'agenda/cancelar.html', {
        'agendamento': agendamento,
        'pode_cancelar': pode,
        'link_remarcar': _link_remarcar(agendamento),
        'horas_cancelar': int(CANCELAR_ATE.total_seconds() // 3600),
    })


def _dia_da_url(request):
    """O dia vem da URL (?dia=2026-12-02); sem ele (ou inválido), hoje."""
    try:
        return date.fromisoformat(request.GET.get('dia', ''))
    except ValueError:
        return timezone.localdate()


def _render_painel(request, dia, pausa_form=None):
    """Monta a tela do painel. A view nova_pausa também usa, para mostrar erros."""
    hoje = timezone.localdate()
    agendamentos = (
        Agendamento.objects
        .filter(data_hora__date=dia)
        .select_related('servico', 'barbeiro')
        .order_by('data_hora', 'barbeiro__nome')
    )
    ativos = [ag for ag in agendamentos if not ag.cancelado]

    # Pausas que encostam no dia (uma folga pode começar num dia e acabar no outro)
    comeco = timezone.make_aware(datetime.combine(dia, time.min))
    fim = comeco + timedelta(days=1)
    pausas = (
        Bloqueio.objects
        .filter(inicio__lt=fim, fim__gt=comeco)
        .select_related('barbeiro')
        .order_by('inicio', 'barbeiro__nome')
    )

    return render(request, 'agenda/painel.html', {
        'dia': dia,
        'hoje': hoje,
        'dia_anterior': dia - timedelta(days=1),
        'proximo_dia': dia + timedelta(days=1),
        'agendamentos': agendamentos,
        'total_ativos': len(ativos),
        'faturamento': sum((ag.servico.preco for ag in ativos), Decimal('0')),
        'pausas': pausas,
        'pausa_form': pausa_form or PausaForm(initial={'dia': dia}),
        # Com erro, o formulário de pausa já abre (o <details> fica aberto)
        'pausa_aberta': bool(pausa_form and pausa_form.errors),
    })


@so_dono
def painel(request):
    """Agenda do dia para o dono."""
    return _render_painel(request, _dia_da_url(request))


@so_dono
def novo_agendamento(request):
    """Agendamento de balcão: o dono marca para quem ligou ou chegou sem marcar.

    Mesmas duas etapas da tela do cliente, e as mesmas regras de horário livre
    (o dono não consegue encaixar ninguém por cima de outro cliente).
    """
    if all(request.GET.get(campo) for campo in ('servico', 'barbeiro', 'dia')):
        escolha = EscolhaForm(request.GET)
    else:
        escolha = EscolhaForm(initial=request.GET.dict())

    confirmacao = None
    if escolha.is_bound and escolha.is_valid():
        servico = escolha.cleaned_data['servico']
        barbeiro = escolha.cleaned_data['barbeiro']
        dia = escolha.cleaned_data['dia']
        horarios = horarios_livres(barbeiro, servico, dia)

        if request.method == 'POST':
            confirmacao = BalcaoForm(request.POST, horarios=horarios)
            if confirmacao.is_valid():
                agendamento = Agendamento.objects.create(
                    servico=servico,
                    barbeiro=barbeiro,
                    data_hora=confirmacao.cleaned_data['horario'],
                    cliente_nome=confirmacao.cleaned_data['cliente_nome'],
                    cliente_whatsapp=confirmacao.cleaned_data['cliente_whatsapp'],
                )
                hora = timezone.localtime(agendamento.data_hora)
                messages.success(
                    request,
                    f'{agendamento.cliente_nome} marcado com {barbeiro} às {hora:%H:%M}.',
                )
                return _voltar_para_o_dia(agendamento)
        else:
            confirmacao = BalcaoForm(horarios=horarios)

    return render(request, 'agenda/novo_agendamento.html', {
        'escolha': escolha,
        'confirmacao': confirmacao,
    })


@so_dono
@require_POST
def nova_pausa(request):
    """Registra uma pausa (vira um Bloqueio) e volta para o painel no dia dela."""
    form = PausaForm(request.POST)
    if not form.is_valid():
        # Mostra o painel de novo, com os erros e o que foi digitado
        dia = form.cleaned_data.get('dia') or _dia_da_url(request)
        return _render_painel(request, dia, pausa_form=form)

    dados = form.cleaned_data
    pausa = Bloqueio.objects.create(
        barbeiro=dados['barbeiro'],
        inicio=dados['inicio_em'],
        fim=dados['fim_em'],
        motivo=dados['motivo'],
    )
    # A pausa não apaga quem já estava marcado: só avisa, e o dono decide
    # (chamar o cliente no WhatsApp, cancelar...).
    em_conflito = [
        ag for ag in Agendamento.objects.filter(
            barbeiro=pausa.barbeiro, cancelado=False,
            data_hora__lt=pausa.fim, data_hora__date=dados['dia'],
        ).select_related('servico')
        if ag.fim > pausa.inicio
    ]
    if em_conflito:
        nomes = ', '.join(ag.cliente_nome for ag in em_conflito)
        messages.warning(request, f'Pausa registrada, mas já tem cliente marcado nesse período: {nomes}.')
    else:
        messages.success(request, f'Pausa de {pausa.barbeiro} registrada.')
    return redirect(f"{reverse('agenda:painel')}?dia={dados['dia'].isoformat()}")


@so_dono
@require_POST
def remover_pausa(request, pk):
    pausa = get_object_or_404(Bloqueio, pk=pk)
    dia = timezone.localtime(pausa.inicio).date()
    pausa.delete()
    messages.success(request, f'Pausa de {pausa.barbeiro} removida. Os horários voltaram a aparecer.')
    return redirect(f"{reverse('agenda:painel')}?dia={dia.isoformat()}")


def _voltar_para_o_dia(agendamento):
    """Redireciona para o painel no dia do agendamento."""
    dia = timezone.localtime(agendamento.data_hora).date()
    return redirect(f"{reverse('agenda:painel')}?dia={dia.isoformat()}")


@so_dono
@require_POST
def concluir(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    if agendamento.cancelado or agendamento.concluido:
        messages.warning(request, f'O agendamento de {agendamento.cliente_nome} já foi encerrado.')
    else:
        agendamento.concluido = True
        agendamento.save(update_fields=['concluido'])
        messages.success(request, f'Agendamento de {agendamento.cliente_nome} marcado como concluído.')
    return _voltar_para_o_dia(agendamento)


@so_dono
@require_POST
def cancelar(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    if agendamento.cancelado or agendamento.concluido:
        messages.warning(request, f'O agendamento de {agendamento.cliente_nome} já foi encerrado.')
    else:
        # Cancelado libera o horário: horarios_livres() ignora os cancelados.
        agendamento.cancelado = True
        agendamento.save(update_fields=['cancelado'])
        messages.success(request, f'Agendamento de {agendamento.cliente_nome} cancelado.')
    return _voltar_para_o_dia(agendamento)
