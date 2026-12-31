from django.contrib import admin
from .models import Pedido, ItemPedido, FaixaCEP


admin.site.register(Pedido)
admin.site.register(ItemPedido)


@admin.register(FaixaCEP)
class FaixaCEPAdmin(admin.ModelAdmin):
    list_display = (
        "cep_inicial",
        "cep_final",
        "taxa",
        "ativo",
    )

    list_editable = ("taxa", "ativo")

    search_fields = (
        "cep_inicial",
        "cep_final",
    )

    list_filter = ("ativo",)