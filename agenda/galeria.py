"""Fotos da galeria da página inicial.

Todas do Wikimedia Commons, em CC0 (domínio público): sem direitos autorais,
podem ser usadas sem pedir licença nem dar crédito. Mesmo assim guardamos o
autor e o link de origem, por educação, e o modal mostra embaixo da foto.
São imagens de exemplo: não mostram a barbearia nem os barbeiros do site.
"""

LICENCAS = {
    'CC0': 'https://creativecommons.org/publicdomain/zero/1.0/deed.pt-br',
}

FOTOS = [
    {
        'arquivo': 'galeria-1.webp',
        'legenda': 'Pontas acertadas na tesoura',
        'autor': 'Mostafameraji',
        'licenca': 'CC0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barbershop_In_Iran_-_Barber,_Hairdresser_10.jpg',
    },
    {
        'arquivo': 'galeria-2.webp',
        'legenda': 'Acerto da barba na máquina',
        'autor': 'Mostafameraji',
        'licenca': 'CC0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barber,_Hairdresser.jpg',
    },
    {
        'arquivo': 'galeria-3.webp',
        'legenda': 'Corte na máquina com pente',
        'autor': 'Mostafameraji',
        'licenca': 'CC0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barbershop_In_Iran_-_Barber,_Hairdresser_11.jpg',
    },
    {
        'arquivo': 'galeria-4.webp',
        'legenda': 'Corte na tesoura',
        'autor': 'Mostafameraji',
        'licenca': 'CC0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barbershop_In_Iran_-_Barber,_Hairdresser_09.jpg',
    },
    {
        'arquivo': 'galeria-5.webp',
        'legenda': 'Finalização no secador',
        'autor': 'Mostafameraji',
        'licenca': 'CC0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barbershop_In_Iran_-_Barber,_Hairdresser_14.jpg',
    },
    {
        'arquivo': 'galeria-6.webp',
        'legenda': 'Acabamento com tesoura e pente',
        'autor': 'Mostafameraji',
        'licenca': 'CC0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barbershop_In_Iran_-_Barber,_Hairdresser_12.jpg',
    },
]

# Junta o link da licença em cada foto, para o template não precisar procurar.
for foto in FOTOS:
    foto['licenca_link'] = LICENCAS[foto['licenca']]
