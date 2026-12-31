from django.urls import path
from . import views

urlpatterns = [
    path("", views.lista_pedidos, name="lista_pedidos"),
    path("<int:pedido_id>/", views.detalhes_pedido, name="detalhes_pedido"),
    path("cozinha/", views.cozinha, name="cozinha"),
    path("receber/", views.receber_pedido_cliente, name="receber_pedido_cliente"),
    path("consultar-taxa/", views.consultar_taxa_entrega, name="consultar_taxa_entrega"),
    path("acompanhar/", views.acompanhar_pedido, name="acompanhar_pedido"),
    path("taxas-entrega/", views.taxas_entrega, name="taxas_entrega"),
    path(
    "<int:pedido_id>/status/",
    views.atualizar_status_pedido,
    name="atualizar_status_pedido",
    
    
),
]