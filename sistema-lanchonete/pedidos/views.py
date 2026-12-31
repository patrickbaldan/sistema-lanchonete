from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import views as auth_views
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from cardapio.models import Produto
from .forms import PedidoForm
from .models import Pedido, ItemPedido, FaixaCEP, BairroEntrega

from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm


def login_admin(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            usuario = form.get_user()

            if usuario.is_staff:
                login(request, usuario)
                return redirect("painel")

            form.add_error(None, "Acesso permitido somente ao administrador.")
    else:
        form = AuthenticationForm()

    return render(request, "login_admin.html", {"form": form})

@staff_member_required(login_url="login_admin")
def novo_pedido(request):
    if request.method == "POST":
        form = PedidoForm(request.POST)

        if form.is_valid():
            produto = form.cleaned_data["produto"]
            quantidade = form.cleaned_data["quantidade"]

            with transaction.atomic():
                pedido = form.save(commit=False)
                pedido.total = produto.preco * quantidade
                pedido.save()

                ItemPedido.objects.create(
                    pedido=pedido,
                    produto=produto,
                    quantidade=quantidade,
                    preco_unitario=produto.preco,
                )

            return redirect("novo_pedido")
    else:
        form = PedidoForm()

    return render(request, "novo_pedido.html", {
        "form": form,
    })
@staff_member_required(login_url="login_admin")
def painel(request):
    from django.db.models import Sum
    from django.utils import timezone

    pedidos = Pedido.objects.order_by("-criado_em")[:10]

    vendas_hoje = Pedido.objects.filter(
        criado_em__date=timezone.localdate(),
        status="finalizado",
    ).aggregate(total=Sum("total"))["total"] or 0

    return render(request, "painel.html", {
        "pedidos": pedidos,
        "vendas_hoje": vendas_hoje,
    })

from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404


@staff_member_required(login_url="login_admin")
@require_POST
def finalizar_pedido(request, pedido_id):
    pedido = get_object_or_404(Pedido, id=pedido_id)
    pedido.status = "finalizado"
    pedido.save(update_fields=["status"])
    return redirect("painel")

@staff_member_required(login_url="login_admin")
def lista_pedidos(request):
    pedidos = Pedido.objects.order_by("-criado_em")

    return render(request, "lista_pedidos.html", {
        "pedidos": pedidos,
    })

@staff_member_required(login_url="login_admin")
def detalhes_pedido(request, pedido_id):
    pedido = get_object_or_404(
        Pedido.objects.prefetch_related("itens__produto"),
        id=pedido_id,
    )

    return render(request, "detalhes_pedido.html", {
        "pedido": pedido,
    })

@staff_member_required(login_url="login_admin")
def atualizar_status_pedido(request, pedido_id):
    if request.method == "POST":
        pedido = get_object_or_404(Pedido, id=pedido_id)

        novo_status = request.POST.get("status")

        status_validos = dict(Pedido.STATUS)

        if novo_status in status_validos:
            pedido.status = novo_status
            pedido.save(update_fields=["status"])

        return redirect("detalhes_pedido", pedido_id=pedido.id)

    return redirect("lista_pedidos")

@staff_member_required(login_url="login_admin")
def cozinha(request):
    pedidos = Pedido.objects.filter(
        status__in=["pendente", "preparo"]
    ).prefetch_related("itens__produto").order_by("criado_em")

    return render(request, "cozinha.html", {
        "pedidos": pedidos,
    })

@csrf_exempt
@require_POST
def receber_pedido_cliente(request):
    import json
    from decimal import Decimal
    from urllib.request import urlopen
    try:
        dados = json.loads(request.body)

        nome = dados.get("nome", "").strip()
        telefone = dados.get("telefone", "").strip()
        endereco = dados.get("endereco", "").strip()
        pagamento = dados.get("pagamento", "").strip()
        itens = dados.get("itens", [])
        cep = "".join(
        filtro for filtro in dados.get("cep", "")
        if filtro.isdigit()
    )

        if not nome or not telefone or not endereco or not pagamento or not itens:
            return JsonResponse({"erro": "Preencha todos os dados do pedido."}, status=400)
        if len(cep) != 8:
          return JsonResponse({
        "erro": "Digite um CEP válido."
    }, status=400)

        
        with urlopen(
            f"https://viacep.com.br/ws/{cep}/json/",
            timeout=10
        ) as resposta:
            endereco_cep = json.loads(
                resposta.read().decode("utf-8")
            )

        if endereco_cep.get("erro"):
            return JsonResponse({
                "erro": "CEP não encontrado."
            }, status=400)

        if (
            endereco_cep.get("localidade", "").casefold()
            != "fernandópolis".casefold()
            or endereco_cep.get("uf") != "SP"
        ):
            return JsonResponse({
                "erro": "Cidade fora da área automática. Entre em contato para consultar a entrega."
            }, status=400)

        bairro = endereco_cep.get("bairro", "")

        regiao = BairroEntrega.objects.filter(
            bairro__iexact=bairro,
            ativo=True
        ).first()

        if not regiao:
            return JsonResponse({
                "erro": "Bairro não cadastrado para entrega. Entre em contato."
            }, status=400)

        taxa_entrega = regiao.taxa

        with transaction.atomic():
            pedido = Pedido.objects.create(
                tipo="delivery",
                status="pendente",
                identificacao=f"{nome} - {telefone} - {endereco} - Pagamento: {pagamento}",
                cep=cep,
                taxa_entrega=taxa_entrega,
            )

            total = Decimal("0.00")

            for item in itens:
                produto = Produto.objects.get(
                    id=item["id"],
                    ativo=True
                )

                quantidade = int(item["quantidade"])

                if quantidade <= 0:
                    raise ValueError("Quantidade inválida.")

                subtotal = produto.preco * quantidade
                total += subtotal

                ItemPedido.objects.create(
                    pedido=pedido,
                    produto=produto,
                    quantidade=quantidade,
                    preco_unitario=produto.preco,
                )

            pedido.total = total + taxa_entrega
            pedido.save()

        return JsonResponse({
            "sucesso": True,
            "pedido_id": pedido.id,
            "mensagem": "Pedido recebido com sucesso!"
        })

    except Exception as erro:
        return JsonResponse({"erro": str(erro)}, status=400)

@csrf_exempt
@require_POST
def consultar_taxa_entrega(request):
    import json
    from urllib.request import urlopen

    cep = "".join(
        filtro for filtro in request.POST.get("cep", "")
        if filtro.isdigit()
    )

    if len(cep) != 8:
        return JsonResponse({
            "erro": "Digite um CEP válido."
        }, status=400)

    try:
        with urlopen(
            f"https://viacep.com.br/ws/{cep}/json/",
            timeout=10
        ) as resposta:
            endereco = json.loads(resposta.read().decode("utf-8"))

    except Exception:
        return JsonResponse({
            "erro": "Não foi possível consultar o CEP. Tente novamente."
        }, status=400)

    if endereco.get("erro"):
        return JsonResponse({
            "erro": "CEP não encontrado."
        }, status=404)

    cidade = endereco.get("localidade", "")
    estado = endereco.get("uf", "")
    bairro = endereco.get("bairro", "")

    if cidade.casefold() != "fernandópolis".casefold() or estado != "SP":
        return JsonResponse({
            "erro": "Cidade fora da área automática. Entre em contato para consultar a entrega."
        }, status=404)

    if not bairro:
        return JsonResponse({
            "erro": "Não identificamos o bairro. Entre em contato para consultar a entrega."
        }, status=404)

    regiao = BairroEntrega.objects.filter(
        bairro__iexact=bairro,
        ativo=True
    ).first()

    if not regiao:
        return JsonResponse({
            "erro": f"O bairro {bairro} ainda não está cadastrado. Entre em contato para consultar a entrega."
        }, status=404)

    return JsonResponse({
        "sucesso": True,
        "taxa": str(regiao.taxa),
        "bairro": regiao.bairro
    })

@staff_member_required(login_url="login_admin")
def taxas_entrega(request):
    if request.method == "POST":
        acao = request.POST.get("acao")

        if acao == "excluir":
            bairro = get_object_or_404(
                BairroEntrega,
                id=request.POST.get("bairro_id")
            )
            bairro.delete()
            return redirect("taxas_entrega")

        bairro_id = request.POST.get("bairro_id")
        nome = request.POST.get("bairro", "").strip()
        taxa = request.POST.get("taxa", "").strip()

        if nome and taxa:
            if bairro_id:
                bairro = get_object_or_404(
                    BairroEntrega,
                    id=bairro_id
                )
                bairro.bairro = nome
                bairro.taxa = taxa
                bairro.ativo = True
                bairro.save()
            else:
                BairroEntrega.objects.create(
                    bairro=nome,
                    taxa=taxa,
                    ativo=True,
                )

        return redirect("taxas_entrega")

    bairros = BairroEntrega.objects.order_by("bairro")

    editar_id = request.GET.get("editar")
    bairro_edicao = None

    if editar_id:
        bairro_edicao = get_object_or_404(
            BairroEntrega,
            id=editar_id
        )

    return render(request, "taxas_entrega.html", {
        "bairros": bairros,
        "bairro_edicao": bairro_edicao,
    })
def acompanhar_pedido(request):
    pedido_id = request.GET.get("pedido")

    pedido = None

    if pedido_id:
        pedido = Pedido.objects.filter(
            id=pedido_id,
            tipo="delivery"
        ).first()

    return render(request, "acompanhar_pedido.html", {
        "pedido": pedido
    })