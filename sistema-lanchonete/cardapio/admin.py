from django.contrib import admin
from .models import Produto, Ingrediente, ItemFichaTecnica


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome",
        "categoria",
        "preco",
        "ativo",
    )

    list_filter = ("categoria", "ativo")
    search_fields = ("nome", "categoria")


@admin.register(Ingrediente)
class IngredienteAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nome",
        "unidade",
        "quantidade_compra",
        "custo_compra",
    )

    search_fields = ("nome",)


@admin.register(ItemFichaTecnica)
class ItemFichaTecnicaAdmin(admin.ModelAdmin):
    list_display = (
        "produto",
        "ingrediente",
        "quantidade",
        "custo_total",
    )

    list_filter = ("produto", "ingrediente")
    search_fields = ("produto__nome", "ingrediente__nome")