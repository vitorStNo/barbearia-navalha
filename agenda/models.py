import uuid
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .barbearia import formatar_telefone, link_whatsapp

class Barbeiro(models.Model):
    nome = models.CharField(max_length=100)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome

    
class Servico(models.Model):
    nome = models.CharField(max_length=100)
    preco = models.DecimalField(max_digits=6, decimal_places=2)
    duracao_minutos = models.PositiveIntegerField(default=30)

    def __str__(self):
        return self.nome

class Agendamento(models.Model):
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.PROTECT)
    servico = models.ForeignKey(Servico, on_delete=models.PROTECT)
    cliente_nome = models.CharField(max_length=100)
    # Pode ficar vazio: cliente de balcão (marcado pelo dono) às vezes não passa o número.
    # Pelo site, o formulário continua exigindo.
    cliente_whatsapp = models.CharField(max_length=20, blank=True)
    data_hora = models.DateTimeField()
    concluido = models.BooleanField(default=False)
    cancelado = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)
    # Código secreto do link de cancelamento (/cancelar/<codigo>/). UUID = 32 letras e
    # números aleatórios: impossível de adivinhar, ao contrário do id (1, 2, 3...).
    codigo = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    def __str__(self):
        return f"{self.cliente_nome} - {timezone.localtime(self.data_hora):%d/%m %H:%M}"

    @property
    def fim(self):
        """Horário em que o serviço termina (sem contar a folga)."""
        return self.data_hora + timedelta(minutes=self.servico.duracao_minutos)

    @property
    def whatsapp_formatado(self):
        """11912345678 -> (11) 91234-5678."""
        return formatar_telefone(self.cliente_whatsapp)

    @property
    def whatsapp_link(self):
        """Link para o dono chamar o cliente no WhatsApp ('' se não tem número).

        Sem o if, link_whatsapp() cairia no número da própria barbearia.
        """
        if not self.cliente_whatsapp:
            return ''
        return link_whatsapp(numero=self.cliente_whatsapp)


class Bloqueio(models.Model):
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.CASCADE)
    inicio = models.DateTimeField()
    fim = models.DateTimeField()
    motivo = models.CharField(max_length=100, blank=True)

    def clean(self):
        if self.inicio and self.fim and self.fim <= self.inicio:
            raise ValidationError('O fim precisa ser depois do início.')

    def __str__(self):
        inicio = timezone.localtime(self.inicio)
        fim = timezone.localtime(self.fim)
        return f"{self.barbeiro} - {inicio:%d/%m %H:%M} até {fim:%H:%M}"