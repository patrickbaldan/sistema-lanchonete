from django import forms
from django.forms import inlineformset_factory

from .models import Fornecedor, Cliente, Compra, ItemCompra



class FornecedorForm(forms.ModelForm):
    class Meta:
        model = Fornecedor
        fields = [
            "nome",
            "nome_fantasia",
            "documento",
            "inscricao_estadual",
            "telefone",
            "whatsapp",
            "email",
            "cep",
            "endereco",
            "numero",
            "bairro",
            "cidade",
            "estado",
            "observacoes",
            "ativo",
        ]
class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = [
            "nome",
            "documento",
            "telefone",
            "whatsapp",
            "email",
            "cep",
            "endereco",
            "numero",
            "bairro",
            "cidade",
            "estado",
            "observacoes",
            "ativo",
            "inscricao_estadual",
        ]

def clean_documento(self):
    documento = (self.cleaned_data.get("documento") or "").strip()

    if documento:
        clientes = Cliente.objects.filter(documento=documento)

        if self.instance.pk:
            clientes = clientes.exclude(pk=self.instance.pk)

        if clientes.exists():
            raise forms.ValidationError(
                "Este CPF/CNPJ já está cadastrado!"
            )

        return documento


def clean_nome(self):
    nome = self.cleaned_data.get("nome", "").strip()

    clientes = Cliente.objects.filter(nome__iexact=nome)

    if self.instance.pk:
        clientes = clientes.exclude(pk=self.instance.pk)

    if clientes.exists():
        raise forms.ValidationError(
            "Já existe um cliente com este nome. Confira antes de cadastrar."
        )

    return nome
    return documento
class CompraForm(forms.ModelForm):
    class Meta:
        model = Compra
        fields = [
            "fornecedor",
            "data",
            "tem_nota",
            "numero_nota",
            "desconto",
            "frete",
            "imposto",
            "seguro",
            "outras_despesas",
        ]

        widgets = {
            "data": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
            "numero_nota": forms.TextInput(
                attrs={"placeholder": "Número da nota fiscal"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for campo in self.fields.values():
            if isinstance(campo, forms.ModelChoiceField):
                campo.empty_label = ""
            elif isinstance(campo, forms.ChoiceField):
                campo.choices = [
                    (valor, nome)
                    for valor, nome in campo.choices
                    if valor != ""
                ]


class ItemCompraForm(forms.ModelForm):
    class Meta:
        model = ItemCompra
        fields = [
            "ingrediente",
            "quantidade",
            "custo_unitario",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["ingrediente"].empty_label = ""


ItemCompraFormSet = inlineformset_factory(
    Compra,
    ItemCompra,
    form=ItemCompraForm,
    extra=1,
    can_delete=True,
)