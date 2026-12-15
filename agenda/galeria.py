"""Fotos da galeria da página inicial.

Todas do Wikimedia Commons, com licença livre. As licenças CC BY e CC BY-SA
pedem o nome do autor e o link da licença: por isso cada foto guarda os dois,
e o modal mostra o crédito embaixo da foto.
"""

LICENCAS = {
    'CC0': 'https://creativecommons.org/publicdomain/zero/1.0/deed.pt-br',
    'CC BY 2.0': 'https://creativecommons.org/licenses/by/2.0/deed.pt-br',
    'CC BY-SA 4.0': 'https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br',
}

FOTOS = [
    {
        'arquivo': 'galeria-1.webp',
        'legenda': 'Barba feita na navalha',
        'autor': 'Shixart1985',
        'licenca': 'CC BY 2.0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barber_brings_a_haircut_and_beard_to_his_client.jpg',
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
        'autor': 'Nenad Stojkovic',
        'licenca': 'CC BY 2.0',
        'origem': 'https://commons.wikimedia.org/wiki/File:Barber_cutting_hair_with_comb._Back_view_of_man_in_barber_shop.jpg',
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
        'legenda': 'Barba desenhada na tesoura',
        'autor': 'Gkbediako',
        'licenca': 'CC BY-SA 4.0',
        'origem': 'https://commons.wikimedia.org/wiki/File:A_Ghanaian_Barber_trims_a_beard.jpg',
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
