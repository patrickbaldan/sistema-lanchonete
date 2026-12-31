from django.contrib import admin
from .models import Caixa


@admin.register(Caixa)
class CaixaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "aberto_em",
        "fechado_em",
        "valor_abertura",
        "valor_fechamento",
        "status",
    )

    list_filter = ("status",)