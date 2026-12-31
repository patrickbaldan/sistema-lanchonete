from django.db import models
from django.utils import timezone


class Caixa(models.Model):
    STATUS = [
        ("aberto", "Aberto"),
        ("fechado", "Fechado"),
    ]

    aberto_em = models.DateTimeField(default=timezone.now)
    fechado_em = models.DateTimeField(null=True, blank=True)

    valor_abertura = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    valor_fechamento = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS,
        default="aberto"
    )

    observacao = models.TextField(blank=True)

    def __str__(self):
        return f"Caixa #{self.id} - {self.get_status_display()}"