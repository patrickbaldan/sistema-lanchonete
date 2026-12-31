from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.shortcuts import render, redirect
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q

from .models import Fornecedor, Cliente, Compra
from .forms import (
    FornecedorForm,
    ClienteForm,
    CompraForm,
    ItemCompraFormSet,
)

@staff_member_required
def compras(request):
    if request.method == "POST":
        form = CompraForm(request.POST)
        compra = Compra()

        formset = ItemCompraFormSet(
            request.POST,
            instance=compra,
        )

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                compra = form.save()
                formset.instance = compra
                formset.save()

            return redirect("compras")

    else:
        form = CompraForm()
        formset = ItemCompraFormSet(instance=Compra())

    lista_compras = Compra.objects.select_related(
        "fornecedor"
    ).order_by("-data", "-id")

    return render(request, "financeiro/compras.html", {
        "form": form,
        "formset": formset,
        "compras": lista_compras,
    })



@staff_member_required
def fornecedores(request):
    fornecedor_editar = None
    busca = request.GET.get("busca", "").strip()

    if request.method == "POST":
        fornecedor_id = request.POST.get("fornecedor_id")

        if fornecedor_id:
            fornecedor_editar = get_object_or_404(
                Fornecedor,
                id=fornecedor_id
            )

        if request.POST.get("acao") == "excluir":
            if fornecedor_editar:
                fornecedor_editar.delete()
            return redirect("fornecedores")

        form = FornecedorForm(
            request.POST,
            instance=fornecedor_editar
        )
        print("ID:", fornecedor_editar.id if fornecedor_editar else None)
        print("DADOS:", request.POST)

        if form.is_valid():
            documento = form.cleaned_data.get("documento")

            if documento:
                documento_limpo = "".join(
                    c for c in documento if c.isdigit()
                )

                duplicado = Fornecedor.objects.filter(
                    documento__regex=r"\D*".join(documento_limpo)
                ).exclude(
                    id=fornecedor_editar.id if fornecedor_editar else None
                ).exists()

                if duplicado:
                    form.add_error(
                        "documento",
                        "Este fornecedor já está cadastrado."
                    )
                else:
                    form.save()
                    return redirect("fornecedores")
            else:
                form.save()
                return redirect("fornecedores")

    else:
        editar_id = request.GET.get("editar")

        if editar_id:
            fornecedor_editar = get_object_or_404(
                Fornecedor,
                id=editar_id
            )

        form = FornecedorForm(instance=fornecedor_editar)
    lista_fornecedores = Fornecedor.objects.order_by("nome")

    if busca:
        lista_fornecedores = lista_fornecedores.filter(
            Q(nome__icontains=busca) |
            Q(nome_fantasia__icontains=busca) |
            Q(documento__icontains=busca) |
            Q(telefone__icontains=busca) |
            Q(whatsapp__icontains=busca) |
            Q(email__icontains=busca) |
            Q(cidade__icontains=busca)
        )

    return render(request, "financeiro/fornecedores.html", {
        "form": form,
        "fornecedores": lista_fornecedores,
        "fornecedor_editar": fornecedor_editar,
        "busca": busca,
    })
@staff_member_required
def clientes(request):
    cliente_editar = None
    busca = request.GET.get("busca", "").strip()

    if request.method == "POST":
        cliente_id = request.POST.get("cliente_id")

        if cliente_id:
            cliente_editar = get_object_or_404(
                Cliente,
                id=cliente_id
            )

        if request.POST.get("acao") == "excluir":
            if cliente_editar:
                cliente_editar.delete()
            return redirect("clientes")

        form = ClienteForm(
            request.POST,
            instance=cliente_editar
        )

        if form.is_valid():
            form.save()
        return redirect("clientes")

    else:
        editar_id = request.GET.get("editar")

        if editar_id:
            cliente_editar = get_object_or_404(
                Cliente,
                id=editar_id
            )

        form = ClienteForm(instance=cliente_editar)

    lista_clientes = Cliente.objects.order_by("nome")

    if busca:
        lista_clientes = lista_clientes.filter(
            Q(nome__icontains=busca) |
            Q(documento__icontains=busca) |
            Q(telefone__icontains=busca) |
            Q(whatsapp__icontains=busca) |
            Q(email__icontains=busca) |
            Q(cidade__icontains=busca)
        )

    return render(request, "financeiro/clientes.html", {
        "form": form,
        "clientes": lista_clientes,
        "cliente_editar": cliente_editar,
        "busca": busca,
    })
