from django.contrib.admin.views.decorators import staff_member_required
from django.forms import modelform_factory
from django.shortcuts import render, redirect, get_object_or_404
from django import forms
from decimal import Decimal
from django.contrib import messages
from django.db.models.deletion import ProtectedError
from .models import Produto, Ingrediente, ItemFichaTecnica, ProdutoCadastro, ConfiguracaoLanchonete

ProdutoForm = modelform_factory(
    Produto,
    fields=["nome", "categoria", "preco", "custo", "margem_desejada", "foto", "ativo"],
    widgets={
        "foto": forms.ClearableFileInput(attrs={
            "accept": "image/*,.jfif,.jpeg,.jpg,.png,.webp"
        }),
    },
)
IngredienteForm = modelform_factory(
    Ingrediente,
    fields=[
        "nome",
        "forma_compra",
        "unidade",
        "quantidade_compra",
        "custo_compra",
    ],
)

ProdutoCadastroForm = modelform_factory(
    ProdutoCadastro,
    fields=[
        "codigo",
        "nome",
        "unidade",
        "quantidade_compra",
        "custo_unitario",
        "preco_venda",
        "descricao",
        "ativo",
    ],
    widgets={
        "nome": forms.TextInput(attrs={
            "placeholder": "Nome do produto"
        }),
        "descricao": forms.Textarea(attrs={
            "placeholder": "Descrição do produto",
            "rows": 3
        }),
    }
)


@staff_member_required
def cardapio(request):
    if request.method == "POST":
        form = ProdutoForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect("cardapio")
    else:
        form = ProdutoForm()

    produtos = Produto.objects.order_by("categoria", "nome")

    return render(request, "cardapio.html", {
        "form": form,
        "produtos": produtos,
    })

    
@staff_member_required
def editar_produto(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)

    if request.method == "POST":
        form = ProdutoForm(request.POST, request.FILES, instance=produto)
        if form.is_valid():
            form.save()
            return redirect("cardapio")
    else:
        form = ProdutoForm(instance=produto)

    return render(request, "editar_produto.html", {
        "form": form,
        "produto": produto,
    })


def cardapio_cliente(request):
    from .models import ConfiguracaoLanchonete

    produtos = Produto.objects.filter(
        ativo=True
    ).order_by("categoria", "nome")

    config, _ = ConfiguracaoLanchonete.objects.get_or_create(
        pk=1,
        defaults={"nome": "Chimelo Lanche"},
    )

    return render(request, "cardapio_cliente.html", {
        "produtos": produtos,
        "config": config,
    })
@staff_member_required
def ingredientes(request):
    if request.method == "POST":
        acao = request.POST.get("acao")

        if acao == "adicionar":
            form = IngredienteForm(request.POST)

            if form.is_valid():
                form.save()
                messages.success(
                    request,
                    "Ingrediente cadastrado com sucesso."
                )

        elif acao == "editar":
            ingrediente = get_object_or_404(
                Ingrediente,
                id=request.POST.get("ingrediente_id")
            )

            form = IngredienteForm(
                request.POST,
                instance=ingrediente
            )

            if form.is_valid():
                form.save()
                messages.success(
                    request,
                    "Ingrediente atualizado com sucesso."
                )

        elif acao == "excluir":
            ingrediente = get_object_or_404(
                Ingrediente,
                id=request.POST.get("ingrediente_id")
            )

            uso = ItemFichaTecnica.objects.filter(
                ingrediente=ingrediente
            ).select_related("produto").first()

            if uso:
                messages.error(
                    request,
                    f"Não é possível excluir {ingrediente.nome}. "
                    f"Ele está sendo utilizado no lanche "
                    f"{uso.produto.nome}. Remova primeiro da ficha técnica."
                )
            else:
                ingrediente.delete()
                messages.success(
                    request,
                    "Ingrediente excluído com sucesso."
                )

        return redirect("ingredientes")

    ingredientes_lista = Ingrediente.objects.order_by("nome")

    ingrediente_editar = None
    form = IngredienteForm()

    if request.GET.get("editar"):
        ingrediente_editar = get_object_or_404(
            Ingrediente,
            id=request.GET.get("editar")
        )
        form = IngredienteForm(instance=ingrediente_editar)

    return render(request, "ingredientes.html", {
        "ingredientes": ingredientes_lista,
        "form": form,
        "ingrediente_editar": ingrediente_editar,
    })

@staff_member_required
def cadastro_produtos(request):
    if request.method == "POST":
        acao = request.POST.get("acao")

        if acao == "adicionar":
            form = ProdutoCadastroForm(request.POST)

            if form.is_valid():
                form.save()
                messages.success(
                    request,
                    "Produto cadastrado com sucesso."
                )

        elif acao == "editar":
            produto = get_object_or_404(
                ProdutoCadastro,
                id=request.POST.get("produto_id")
            )

            form = ProdutoCadastroForm(
                request.POST,
                instance=produto
            )

            if form.is_valid():
                form.save()
                messages.success(
                    request,
                    "Produto atualizado com sucesso."
                )

        elif acao == "excluir":
            produto = get_object_or_404(
                ProdutoCadastro,
                id=request.POST.get("produto_id")
            )

            produto.delete()
            messages.success(
                request,
                "Produto excluído com sucesso."
            )

        return redirect("cadastro_produtos")

    termo_pesquisa = request.GET.get("q", "").strip()

    produtos = ProdutoCadastro.objects.order_by("nome")

    if termo_pesquisa:
        produtos = produtos.filter(nome__icontains=termo_pesquisa)

    produto_editar = None
    form = ProdutoCadastroForm()

    if request.GET.get("editar"):
        produto_editar = get_object_or_404(
            ProdutoCadastro,
            id=request.GET.get("editar")
        )
        form = ProdutoCadastroForm(instance=produto_editar)

    return render(request, "cadastro_produtos.html", {
        "produtos": produtos,
        "form": form,
        "produto_editar": produto_editar,
        "termo_pesquisa": termo_pesquisa,
    })
        # SALVAR VÁRIOS INGREDIENTES NA RECEITA
            # EDITAR QUANTIDADE NA RECEITA
def recalcular_custo_produto(produto):
    itens = ItemFichaTecnica.objects.filter(
        produto=produto
    ).select_related("ingrediente")

    custo_total = sum(
        (item.custo_total for item in itens),
        Decimal("0.00")
    )

    produto.custo = custo_total
    produto.save(update_fields=["custo"])


@staff_member_required
def ficha_tecnica(request):
    produtos = Produto.objects.order_by("nome")
    ingredientes_lista = Ingrediente.objects.order_by("nome")

    produto_selecionado = None
    itens = []
    form_ingrediente = IngredienteForm()

    if request.method == "POST":
        acao = request.POST.get("acao")
        produto_id = request.POST.get("produto_id")

        if acao == "editar_item":
            produto = get_object_or_404(
                Produto,
                id=produto_id
            )

            item = get_object_or_404(
                ItemFichaTecnica,
                id=request.POST.get("item_id"),
                produto=produto
            )

            try:
                quantidade = Decimal(
                    request.POST.get("quantidade")
                )

                if quantidade > 0:
                    item.quantidade = quantidade
                    item.save()
                    recalcular_custo_produto(produto)

            except (ValueError, TypeError):
                pass

            return redirect(
                f"/ficha-tecnica/?produto={produto.id}"
            )

        elif acao == "excluir_item":
            produto = get_object_or_404(
                Produto,
                id=produto_id
            )

            item = get_object_or_404(
                ItemFichaTecnica,
                id=request.POST.get("item_id"),
                produto=produto
            )

            item.delete()
            recalcular_custo_produto(produto)

            return redirect(
                f"/ficha-tecnica/?produto={produto.id}"
            )

        elif acao == "salvar_ficha":
            produto = get_object_or_404(
                Produto,
                id=produto_id
            )

            ingredientes_ids = request.POST.getlist("ingrediente")
            quantidades = request.POST.getlist("quantidade")

            for ingrediente_id, quantidade in zip(
                ingredientes_ids,
                quantidades
            ):
                if not ingrediente_id or not quantidade:
                    continue

                try:
                    quantidade_decimal = Decimal(quantidade)

                    if quantidade_decimal <= 0:
                        continue

                    ingrediente = get_object_or_404(
                        Ingrediente,
                        id=ingrediente_id
                    )

                    ItemFichaTecnica.objects.update_or_create(
                        produto=produto,
                        ingrediente=ingrediente,
                        defaults={
                            "quantidade": quantidade_decimal,
                        },
                    )

                except (ValueError, TypeError):
                    continue

            recalcular_custo_produto(produto)

            return redirect(
                f"/ficha-tecnica/?produto={produto.id}"
            )

    produto_id = request.GET.get("produto")

    if produto_id:
        produto_selecionado = get_object_or_404(
            Produto,
            id=produto_id
        )

        itens = ItemFichaTecnica.objects.filter(
            produto=produto_selecionado
        ).select_related("ingrediente")

    return render(request, "ficha_tecnica.html", {
        "produtos": produtos,
        "ingredientes": ingredientes_lista,
        "produto_selecionado": produto_selecionado,
        "itens": itens,
        "form_ingrediente": form_ingrediente,
    })

@staff_member_required
def configuracao_lanchonete(request):
    config, _ = ConfiguracaoLanchonete.objects.get_or_create(
        pk=1,
        defaults={"nome": "Chimelo Lanches"},
    )

    if request.method == "POST":
        nome = request.POST.get("nome", "").strip()

        if nome:
            config.nome = nome
            config.save()

        return redirect("configuracao_lanchonete")

    return render(request, "configuracao_lanchonete.html", {
        "config": config,
    })
def nome_lanchonete(request):
    config, _ = ConfiguracaoLanchonete.objects.get_or_create(
        pk=1,
        defaults={"nome": "Chimelo Lanches"},
    )
    return {"config": config}