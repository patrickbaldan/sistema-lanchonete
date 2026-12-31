from decimal import Decimal
from django.db import models
from cardapio.models import Ingrediente



class Fornecedor(models.Model):
    nome = models.CharField(max_length=150)
    nome_fantasia = models.CharField(max_length=150, blank=True)
    documento = models.CharField(max_length=30, blank=True, null=True)
    inscricao_estadual = models.CharField(max_length=30, blank=True)
    telefone = models.CharField(max_length=30, blank=True)
    whatsapp = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    cep = models.CharField(max_length=10, blank=True)
    endereco = models.CharField(max_length=150, blank=True)
    numero = models.CharField(max_length=20, blank=True)
    bairro = models.CharField(max_length=100, blank=True)
    cidade = models.CharField(max_length=100, blank=True)
    estado = models.CharField(max_length=2, blank=True)
    observacoes = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome

class Cliente(models.Model):
    nome = models.CharField(max_length=150)
    documento = models.CharField(max_length=30, blank=True, null=True)
    inscricao_estadual = models.CharField(max_length=30, blank=True)
    telefone = models.CharField(max_length=30, blank=True)
    whatsapp = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)

    cep = models.CharField(max_length=10, blank=True)
    endereco = models.CharField(max_length=150, blank=True)
    numero = models.CharField(max_length=20, blank=True)
    bairro = models.CharField(max_length=100, blank=True)
    cidade = models.CharField(max_length=100, blank=True)
    estado = models.CharField(max_length=2, blank=True)

    observacoes = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class Compra(models.Model):

    TEM_NOTA = [
        ("sim", "Com nota fiscal"),
        ("nao", "Sem nota fiscal"),
    ]

    fornecedor = models.ForeignKey(
        Fornecedor,
        on_delete=models.PROTECT,
        related_name="compras",
    )

    data = models.DateField()

    tem_nota = models.CharField(
        max_length=3,
        choices=TEM_NOTA,
        default="sim",
    )

    numero_nota = models.CharField(
        max_length=50,
        blank=True,
    )

    desconto = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    frete = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    imposto = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    seguro = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    outras_despesas = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    observacao = models.TextField(blank=True)

    criada_em = models.DateTimeField(auto_now_add=True)

    @property
    def valor_produtos(self):
        return sum(
            (item.subtotal for item in self.itens.all()),
            Decimal("0.00"),
        )

    @property
    def total(self):
        return (
            self.valor_produtos
            - self.desconto
            + self.frete
            + self.imposto
            + self.seguro
            + self.outras_despesas
        )

    def __str__(self):
        return f"Compra #{self.id} - {self.fornecedor.nome}"

class ItemCompra(models.Model):

    compra = models.ForeignKey(
        Compra,
        on_delete=models.CASCADE,
        related_name="itens",
    )

    ingrediente = models.ForeignKey(
        Ingrediente,
        on_delete=models.PROTECT,
    )

    quantidade = models.DecimalField(
        max_digits=10,
        decimal_places=3,
    )

    custo_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )
    

    @property
    def subtotal(self):
        return self.quantidade * self.custo_unitario

    def __str__(self):
        return self.ingrediente.nome
class ContaPagar(models.Model):

    STATUS = [
        ("pendente", "Pendente"),
        ("pago", "Pago"),
        ("cancelado", "Cancelado"),
    ]

    compra = models.OneToOneField(
        Compra,
        on_delete=models.PROTECT,
        related_name="conta_pagar",
    )

    fornecedor = models.ForeignKey(
        Fornecedor,
        on_delete=models.PROTECT,
        related_name="contas_pagar",
    )

    valor = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    data_emissao = models.DateField()
    data_vencimento = models.DateField()

    data_pagamento = models.DateField(
        null=True,
        blank=True,
    )

    forma_pagamento = models.CharField(
        max_length=50,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="pendente",
    )

    observacao = models.TextField(blank=True)

    criada_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Conta #{self.id} - {self.fornecedor.nome}"
    