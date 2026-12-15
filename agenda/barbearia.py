"""Dados de contato da barbearia (WhatsApp, endereço) e links prontos."""
from urllib.parse import quote

from django.conf import settings


def formatar_telefone(numero):
    """11932830215 -> (11) 93283-0215; 1132345678 -> (11) 3234-5678."""
    if len(numero) not in (10, 11):
        return numero   # formato inesperado: mostra como está
    return f'({numero[:2]}) {numero[2:-4]}-{numero[-4:]}'


def link_whatsapp(mensagem='', numero=None):
    """Link que abre a conversa no WhatsApp, já com a mensagem digitada.

    Sem `numero`, abre a conversa com a barbearia.
    """
    numero = numero or settings.BARBEARIA_WHATSAPP
    link = f'https://wa.me/55{numero}'
    if mensagem:
        link += f'?text={quote(mensagem)}'
    return link


def contexto(request):
    """Context processor: deixa `barbearia` disponível em todos os templates."""
    # Import aqui dentro: models.py importa este arquivo, e horarios.py importa
    # models.py. No topo, um esperaria o outro (importação circular).
    from .horarios import status_funcionamento

    return {
        'barbearia': {
            'whatsapp': formatar_telefone(settings.BARBEARIA_WHATSAPP),
            'whatsapp_link': link_whatsapp('Olá! Vim pelo site da Barbearia Navalha.'),
            'endereco': settings.BARBEARIA_ENDERECO,
            'mapa_link': (
                'https://www.google.com/maps/search/?api=1&query='
                + quote(settings.BARBEARIA_ENDERECO)
            ),
            'horario': settings.BARBEARIA_HORARIO,
            'status': status_funcionamento(),   # aberto agora? (cabeçalho e rodapé)
        }
    }
