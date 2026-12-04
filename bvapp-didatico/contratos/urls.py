from django.urls import path

from . import views

urlpatterns = [
    path("modelos/", views.listar_modelos, name="modelos"),
    path("modelos/novo/", views.formulario_modelo, name="modelo_novo"),
    path("modelos/<int:modelo_id>/", views.detalhar_modelo, name="modelo"),
    path("modelos/<int:modelo_id>/editar/", views.formulario_modelo, name="modelo_editar"),
    path("contratos/", views.listar_contratos, name="contratos"),
    path("contratos/novo/", views.gerar_contrato, name="contrato_novo"),
    path("contratos/<int:contrato_id>/", views.detalhar_contrato, name="contrato"),
    path("alertas/", views.listar_alertas, name="alertas"),
    path("configuracoes/", views.configuracoes, name="configuracoes"),
]
