from django.contrib import admin

from .models import Agendamento, Barbeiro, Bloqueio, Servico

admin.site.register(Barbeiro)
admin.site.register(Servico)
admin.site.register(Agendamento)
admin.site.register(Bloqueio)
