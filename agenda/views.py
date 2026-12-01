from django.shortcuts import render

from .models import Servico


def inicio(request):
    servicos = Servico.objects.order_by('preco')
    return render(request, 'agenda/inicio.html', {'servicos': servicos})
