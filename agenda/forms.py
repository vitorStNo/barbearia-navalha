"""Formulários da tela de agendamento e do painel do dono."""
import re
from datetime import date, datetime

from django import forms
from django.utils import timezone

from .horarios import ABERTURA, FECHAMENTO, dias_disponiveis
from .models import Barbeiro, Servico

DIAS_SEMANA = ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom']


class EscolhaForm(forms.Form):
    """Etapa 1: o cliente escolhe serviço, barbeiro e dia (enviado por GET)."""

    servico = forms.ModelChoiceField(
        queryset=Servico.objects.order_by('preco'),
        label='Serviço',
        empty_label='Escolha o serviço',
    )
    barbeiro = forms.ModelChoiceField(
        queryset=Barbeiro.objects.filter(ativo=True).order_by('nome'),
        label='Barbeiro',
        empty_label='Escolha o barbeiro',
    )
    dia = forms.ChoiceField(label='Dia')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Os dias mudam a cada dia, por isso são montados aqui e não na classe.
        # O valor enviado é a data em texto (2026-12-02); o rótulo é "Qua 02/12".
        self.fields['dia'].choices = [('', 'Escolha o dia')] + [
            (dia.isoformat(), f'{DIAS_SEMANA[dia.weekday()]} {dia:%d/%m}')
            for dia in dias_disponiveis()
        ]

    def clean_dia(self):
        """Transforma o texto '2026-12-02' em um objeto date."""
        return date.fromisoformat(self.cleaned_data['dia'])


class ConfirmacaoForm(forms.Form):
    """Etapa 2: horário, nome e WhatsApp (enviado por POST)."""

    horario = forms.ChoiceField(
        label='Horário',
        widget=forms.RadioSelect,
        error_messages={
            'invalid_choice': 'Esse horário não está mais disponível. Escolha outro.',
        },
    )
    cliente_nome = forms.CharField(label='Seu nome', max_length=100)
    cliente_whatsapp = forms.CharField(
        label='WhatsApp com DDD',
        max_length=20,
        widget=forms.TextInput(attrs={'placeholder': '(11) 91234-5678', 'inputmode': 'tel'}),
    )

    def __init__(self, *args, horarios=(), **kwargs):
        """`horarios` é a lista de datetimes livres que vem de horarios_livres()."""
        super().__init__(*args, **kwargs)
        self._horarios = {h.isoformat(): h for h in horarios}
        self.fields['horario'].choices = [
            (valor, f'{timezone.localtime(h):%H:%M}')
            for valor, h in self._horarios.items()
        ]

    def clean_horario(self):
        """Devolve o datetime escolhido, e não o texto."""
        return self._horarios[self.cleaned_data['horario']]

    def clean_cliente_nome(self):
        return self.cleaned_data['cliente_nome'].strip()

    def clean_cliente_whatsapp(self):
        """Aceita qualquer formato e guarda só os números: DDD + número."""
        numeros = re.sub(r'\D', '', self.cleaned_data['cliente_whatsapp'])
        if numeros.startswith('55') and len(numeros) in (12, 13):
            numeros = numeros[2:]   # tira o código do Brasil (+55)
        if len(numeros) not in (10, 11):
            raise forms.ValidationError('Digite o número com DDD, ex.: (11) 91234-5678.')
        return numeros


class BalcaoForm(ConfirmacaoForm):
    """Agendamento feito pelo dono no painel (cliente que ligou ou chegou sem marcar).

    Igual ao do cliente, mas o WhatsApp é opcional.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cliente_nome'].label = 'Nome do cliente'
        self.fields['cliente_whatsapp'].required = False
        self.fields['cliente_whatsapp'].label = 'WhatsApp (opcional)'

    def clean_cliente_whatsapp(self):
        if not self.cleaned_data['cliente_whatsapp'].strip():
            return ''   # sem número: tudo bem no balcão
        return super().clean_cliente_whatsapp()


class PausaForm(forms.Form):
    """Pausa de um barbeiro (almoço, médico...), registrada pelo painel.

    Vira um Bloqueio: os horários que cruzam a pausa somem para os clientes.
    """

    barbeiro = forms.ModelChoiceField(
        queryset=Barbeiro.objects.filter(ativo=True).order_by('nome'),
        empty_label='Escolha o barbeiro',
    )
    # type="date" e type="time": o navegador mostra o calendário e o relógio prontos
    dia = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    inicio = forms.TimeField(label='Das', widget=forms.TimeInput(attrs={'type': 'time'}))
    fim = forms.TimeField(label='Até', widget=forms.TimeInput(attrs={'type': 'time'}))
    motivo = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Almoço'}),
    )

    def clean(self):
        """Confere o horário e junta dia + hora em datetimes (inicio_em e fim_em)."""
        dados = super().clean()
        dia, inicio, fim = dados.get('dia'), dados.get('inicio'), dados.get('fim')
        if not (dia and inicio and fim):
            return dados   # algum campo já tem erro próprio
        if fim <= inicio:
            raise forms.ValidationError('O fim da pausa precisa ser depois do início.')
        if inicio < ABERTURA or fim > FECHAMENTO:
            raise forms.ValidationError(
                f'A pausa precisa ficar dentro do horário da casa '
                f'({ABERTURA:%H:%M} às {FECHAMENTO:%H:%M}).'
            )
        dados['inicio_em'] = timezone.make_aware(datetime.combine(dia, inicio))
        dados['fim_em'] = timezone.make_aware(datetime.combine(dia, fim))
        return dados
