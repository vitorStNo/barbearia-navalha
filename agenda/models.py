from django.db import models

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
    cliente_whatsapp = models.CharField(max_length=20)
    data_hora = models.DateTimeField()
    concluido = models.BooleanField(default=False)
    cancelado = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.cliente_nome} - {self.data_hora:%d/%m %H:%M}"