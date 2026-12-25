from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = 'agenda'

urlpatterns = [
    # Cliente
    path('', views.inicio, name='inicio'),
    path('agendar/', views.agendar, name='agendar'),
    path('agendado/', views.confirmacao, name='confirmacao'),
    # <uuid:codigo> só aceita um UUID válido; qualquer outra coisa já dá 404
    path('cancelar/<uuid:codigo>/', views.cancelar_cliente, name='cancelar_cliente'),

    # Dono (login e logout são views prontas do Django)
    path('painel/', views.painel, name='painel'),
    path('painel/novo/', views.novo_agendamento, name='novo_agendamento'),
    path('painel/agendamento/<int:pk>/concluir/', views.concluir, name='concluir'),
    path('painel/agendamento/<int:pk>/cancelar/', views.cancelar, name='cancelar'),
    path('painel/pausa/nova/', views.nova_pausa, name='nova_pausa'),
    path('painel/pausa/<int:pk>/remover/', views.remover_pausa, name='remover_pausa'),
    path(
        'painel/entrar/',
        auth_views.LoginView.as_view(template_name='agenda/entrar.html'),
        name='entrar',
    ),
    path('painel/sair/', auth_views.LogoutView.as_view(), name='sair'),
]
