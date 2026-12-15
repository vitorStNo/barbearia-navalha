from datetime import date, timedelta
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
from .forms import ConfirmacaoForm, EscolhaForm
from .galeria import FOTOS
from .horarios import DIAS_A_FRENTE, horarios_livres, proximo_horario_livre
from .models import Agendamento, Barbeiro, Servico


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


def confirmacao(request):
    """Mostra o agendamento que acabou de ser feito (versão simples, tarefa 7)."""
    agendamento_id = request.session.get('agendamento_id')
    if agendamento_id is None:
        return redirect('agenda:inicio')
    agendamento = get_object_or_404(
        Agendamento.objects.select_related('servico', 'barbeiro'),
        pk=agendamento_id,
    )
    # Ex.: "quarta-feira, 02/12 às 09:00" (o Django traduz o dia da semana).
    quando = date_format(timezone.localtime(agendamento.data_hora), r'l, d/m \à\s H:i')
    mensagem = (
        f'Olá! Sou {agendamento.cliente_nome}, tenho {agendamento.servico} '
        f'com {agendamento.barbeiro} na {quando.lower()} '
        'e preciso cancelar ou remarcar.'
    )
    return render(request, 'agenda/confirmacao.html', {
        'agendamento': agendamento,
        'link_remarcar': link_whatsapp(mensagem),
    })


@staff_member_required(login_url='agenda:entrar')
def painel(request):
    """Agenda do dia para o dono. O dia vem da URL (?dia=2026-12-02); sem ele, hoje."""
    hoje = timezone.localdate()
    try:
        dia = date.fromisoformat(request.GET.get('dia', ''))
    except ValueError:
        dia = hoje

    agendamentos = (
        Agendamento.objects
        .filter(data_hora__date=dia)
        .select_related('servico', 'barbeiro')
        .order_by('data_hora', 'barbeiro__nome')
    )
    ativos = [ag for ag in agendamentos if not ag.cancelado]

    return render(request, 'agenda/painel.html', {
        'dia': dia,
        'hoje': hoje,
        'dia_anterior': dia - timedelta(days=1),
        'proximo_dia': dia + timedelta(days=1),
        'agendamentos': agendamentos,
        'total_ativos': len(ativos),
        'faturamento': sum((ag.servico.preco for ag in ativos), Decimal('0')),
    })


def _voltar_para_o_dia(agendamento):
    """Redireciona para o painel no dia do agendamento."""
    dia = timezone.localtime(agendamento.data_hora).date()
    return redirect(f"{reverse('agenda:painel')}?dia={dia.isoformat()}")


@staff_member_required(login_url='agenda:entrar')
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


@staff_member_required(login_url='agenda:entrar')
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
