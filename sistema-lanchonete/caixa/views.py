from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from .models import Caixa


@staff_member_required
def painel_caixa(request):
    caixa = Caixa.objects.filter(status="aberto").first()

    return render(request, "caixa.html", {
        "caixa": caixa,
    })


@staff_member_required
def abrir_caixa(request):
    if request.method == "POST":
        caixa_aberto = Caixa.objects.filter(status="aberto").exists()

        if caixa_aberto:
            messages.error(request, "Já existe um caixa aberto.")
            return redirect("painel_caixa")

        valor = request.POST.get("valor_abertura") or "0"

        Caixa.objects.create(
            valor_abertura=valor,
            status="aberto",
        )

        messages.success(request, "Caixa aberto com sucesso!")
        return redirect("painel_caixa")

    return redirect("painel_caixa")


@staff_member_required
def fechar_caixa(request):
    if request.method == "POST":
        caixa = Caixa.objects.filter(status="aberto").first()

        if caixa:
            caixa.valor_fechamento = request.POST.get("valor_fechamento") or "0"
            caixa.fechado_em = timezone.now()
            caixa.status = "fechado"
            caixa.save()

            messages.success(request, "Caixa fechado com sucesso!")

    return redirect("painel_caixa")