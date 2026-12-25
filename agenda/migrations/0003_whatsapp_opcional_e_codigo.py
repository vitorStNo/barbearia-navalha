"""WhatsApp opcional (balcão) e código secreto para o link de cancelamento.

Escrita à mão: o makemigrations sozinho calcularia UM uuid4() e colocaria o
mesmo código em todos os agendamentos que já existem, e o unique=True
quebraria. Por isso são 3 passos: cria o campo vazio (null), gera um código
para cada linha, e só então liga o unique.
"""
import uuid

from django.db import migrations, models


def gerar_codigos(apps, schema_editor):
    # apps.get_model: o model "do jeito que ele era" neste ponto das migrations
    Agendamento = apps.get_model('agenda', 'Agendamento')
    for agendamento in Agendamento.objects.all():
        agendamento.codigo = uuid.uuid4()
        agendamento.save(update_fields=['codigo'])


class Migration(migrations.Migration):

    dependencies = [
        ('agenda', '0002_bloqueio'),
    ]

    operations = [
        migrations.AlterField(
            model_name='agendamento',
            name='cliente_whatsapp',
            field=models.CharField(blank=True, max_length=20),
        ),
        # 1. Campo novo, aceitando vazio
        migrations.AddField(
            model_name='agendamento',
            name='codigo',
            field=models.UUIDField(editable=False, null=True),
        ),
        # 2. Um código diferente para cada agendamento que já existe
        #    (noop: ao desfazer a migration, não precisa fazer nada aqui)
        migrations.RunPython(gerar_codigos, migrations.RunPython.noop),
        # 3. Agora sim: obrigatório, único e com valor automático nos próximos
        migrations.AlterField(
            model_name='agendamento',
            name='codigo',
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
        ),
    ]
