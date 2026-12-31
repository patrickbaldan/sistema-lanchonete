from django.urls import path
from . import views

urlpatterns = [
    path("", views.painel_caixa, name="painel_caixa"),
    path("abrir/", views.abrir_caixa, name="abrir_caixa"),
    path("fechar/", views.fechar_caixa, name="fechar_caixa"),
]