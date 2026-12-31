from django import forms
from cardapio.models import Produto
from .models import Pedido


class PedidoForm(forms.ModelForm):
    produto = forms.ModelChoiceField(
        queryset=Produto.objects.filter(ativo=True).order_by("nome"),
        label="Produto",
        empty_label="Selecione um produto",
    )

    quantidade = forms.IntegerField(
        min_value=1,
        initial=1,
        label="Quantidade",
    )

    class Meta:
        model = Pedido
        fields = ["tipo", "identificacao"]
        labels = {
            "tipo": "Tipo de atendimento",
            "identificacao": "Mesa ou nome do cliente",
        }
        widgets = {
            "identificacao": forms.TextInput(
                attrs={"placeholder": "Ex.: Mesa 03"}
            ),
        }