from django.db import models


class Pedido(models.Model):
    TIPOS = [
        ("balcao", "Balcão"),
        ("mesa", "Mesa"),
        ("delivery", "Delivery"),
        ("retirada", "Retirada"),
    ]

    STATUS = [
        ("pendente", "Pendente"),
        ("preparo", "Em preparo"),
        ("pronto", "Pronto"),
        ("finalizado", "Finalizado"),
        ("cancelado", "Cancelado"),
        ("saiu_entrega", "Saiu para entrega"),
    ]

    tipo = models.CharField(
        max_length=20,
        choices=TIPOS,
        default="balcao",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="pendente",
    )

    identificacao = models.CharField(
        max_length=100,
        blank=True,
    )

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    cep = models.CharField(
        max_length=8,
        blank=True,
    )

    taxa_entrega = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pedido #{self.pk}"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="itens",
    )

    produto = models.ForeignKey(
        "cardapio.Produto",
        on_delete=models.PROTECT,
    )

    quantidade = models.PositiveIntegerField(default=1)

    preco_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario


class FaixaCEP(models.Model):
    cep_inicial = models.CharField(max_length=8)
    cep_final = models.CharField(max_length=8)

    taxa = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.cep_inicial} até {self.cep_final} - R$ {self.taxa}"
class BairroEntrega(models.Model):
    bairro = models.CharField(
        max_length=100,
        unique=True,
    )

    taxa = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.bairro} - R$ {self.taxa}"