
from decimal import Decimal
from django.db import models


class Produto(models.Model):
    nome = models.CharField(max_length=150)
    categoria = models.CharField(max_length=80)

    preco = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    custo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )

    margem_desejada = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=30,
        help_text="Margem desejada em % sobre o preço de venda.",
    )

    foto = models.ImageField(
        upload_to="produtos/",
        blank=True,
        null=True,
    )

    ativo = models.BooleanField(default=True)

    @property
    def preco_sugerido(self):
        if not 0 <= self.margem_desejada < 100:
            return None

        return (
            self.custo / (1 - self.margem_desejada / 100)
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return self.nome
    margem_desejada = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=30,
        help_text="Margem desejada em % sobre o preço de venda.",
    )
    foto = models.ImageField(
        upload_to="produtos/",
        blank=True,
        null=True,
    )
    ativo = models.BooleanField(default=True)

    @property
    def preco_sugerido(self):
        if not 0 <= self.margem_desejada < 100:
            return None

        return (
            self.custo / (1 - self.margem_desejada / 100)
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return self.nome


class Ingrediente(models.Model):
    UNIDADES = [
        ("g", "Gramas"),
        ("ml", "Mililitros"),
        ("un", "Unidade"),
    ]

    nome = models.CharField(max_length=150)

    FORMAS_COMPRA = [
    ("kg", "Quilo"),
    ("g", "Grama"),
    ("l", "Litro"),
    ("ml", "Mililitro"),
    ("un", "Unidade"),
    ("maco", "Maço"),
    ("pacote", "Pacote"),
    ("caixa", "Caixa"),
    ("fardo", "Fardo"),
    ("duzia", "Dúzia"),
]

    forma_compra = models.CharField(
    max_length=20,
    choices=FORMAS_COMPRA,
    default="un",
)

    unidade = models.CharField(max_length=2, choices=UNIDADES)

    quantidade_compra = models.DecimalField(
        max_digits=10,
        decimal_places=3,
    )

    custo_compra = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    @property
    def custo_unitario(self):
        if self.quantidade_compra <= 0:
            return Decimal("0.00")

        return (
            self.custo_compra / self.quantidade_compra
        ).quantize(Decimal("0.000001"))

    def __str__(self):
        return self.nome


class ItemFichaTecnica(models.Model):
    produto = models.ForeignKey(
        Produto,
        on_delete=models.CASCADE,
        related_name="ficha_tecnica",
    )

    ingrediente = models.ForeignKey(
        Ingrediente,
        on_delete=models.PROTECT,
    )

    quantidade = models.DecimalField(
        max_digits=10,
        decimal_places=3,
    )
    class Meta:
        unique_together = ("produto", "ingrediente")

    @property
    def custo_total(self):
        return (
            self.quantidade * self.ingrediente.custo_unitario
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return f"{self.produto.nome} - {self.ingrediente.nome}"


class ConfiguracaoLanchonete(models.Model):
    nome = models.CharField(
        max_length=150,
        default="Chimelo Lanche",
    )

    def __str__(self):
        return self.nome
class ProdutoCadastro(models.Model):
    codigo = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    nome = models.CharField(max_length=150)

    unidade = models.CharField(
        max_length=30,
        default="un"
    )

    quantidade_compra = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0
    )

    custo_unitario = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    preco_venda = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    descricao = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    @property
    def custo_total(self):
        return self.quantidade_compra * self.custo_unitario

    @property
    def margem_lucro(self):
        if self.preco_venda <= 0:
            return 0

        return (
            (self.preco_venda - self.custo_unitario)
            / self.preco_venda
        ) * 100

    def __str__(self):
        return self.nome