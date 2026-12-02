"""Formulários da tela de agendamento."""
import re
from datetime import date

from django import forms
from django.utils import timezone

from .horarios import dias_disponiveis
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
