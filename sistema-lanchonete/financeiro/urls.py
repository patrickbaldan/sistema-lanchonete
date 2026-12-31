from django.urls import path
from . import views

urlpatterns = [
    path("compras/", views.compras, name="compras"),
    path("fornecedores/", views.fornecedores, name="fornecedores"),
    path("clientes/", views.clientes, name="clientes"),
]