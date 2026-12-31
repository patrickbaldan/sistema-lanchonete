from django.contrib import admin
from django.urls import path, include
from pedidos.views import painel, login_admin
from cardapio.views import cardapio, editar_produto, ingredientes, ficha_tecnica, cadastro_produtos
from pedidos.views import novo_pedido, finalizar_pedido
from django.conf import settings
from django.conf.urls.static import static
from cardapio.views import cardapio_cliente
from cardapio.views import configuracao_lanchonete


urlpatterns = [
    path("login/", login_admin, name="login_admin"),
    path("admin/", admin.site.urls),
    path("cardapio/", cardapio, name="cardapio"),
    path("ingredientes/", ingredientes, name="ingredientes"),
    path("cardapio/editar/<int:produto_id>/", editar_produto, name="editar_produto"),
    path("caixa/", include("caixa.urls")),
    path("pedidos/novo/", novo_pedido, name="novo_pedido"),
    path("pedidos/<int:pedido_id>/finalizar/", finalizar_pedido, name="finalizar_pedido"),
    path("", login_admin, name="inicio"),
    path("painel/", painel, name="painel"),
    path("pedidos/", include("pedidos.urls")),
    path("loja/", cardapio_cliente, name="cardapio_cliente"),
    path("ficha-tecnica/", ficha_tecnica, name="ficha_tecnica"),
    path("configuracao-lanchonete/", configuracao_lanchonete, name="configuracao_lanchonete"),
    path("financeiro/", include("financeiro.urls")),
    path("cadastro-produtos/", cadastro_produtos, name="cadastro_produtos"),
    
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)