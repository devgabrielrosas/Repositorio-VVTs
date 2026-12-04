from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from . import storage
from .forms import ModeloForm


def _registro_por_id(registros, registro_id):
    for registro in registros:
        if registro["id"] == registro_id:
            return registro
    raise Http404("Registro não encontrado.")


@require_safe
def listar_modelos(request):
    return render(request, "contratos/modelos.html", {"modelos": storage.ler("modelos")})


@require_http_methods(["GET", "HEAD", "POST"])
def formulario_modelo(request, modelo_id=None):
    modelo = None
    if modelo_id is not None:
        modelo = _registro_por_id(storage.ler("modelos"), modelo_id)

    dados = request.POST if request.method == "POST" else None
    form = ModeloForm(dados, initial=modelo, auto_id="%s")
    if request.method == "POST":
        if form.is_valid():
            with storage.editar_lista("modelos") as modelos:
                if modelo_id is None:
                    modelo_id = max((item["id"] for item in modelos), default=0) + 1
                    modelos.append({"id": modelo_id, **form.cleaned_data})
                else:
                    _registro_por_id(modelos, modelo_id).update(form.cleaned_data)
            messages.success(request, "Modelo salvo.")
            return redirect("modelo", modelo_id=modelo_id)
        messages.error(request, "Confira os dados do modelo.")

    return render(request, "contratos/formulario_modelo.html", {"form": form, "modelo": modelo})


@require_http_methods(["GET", "HEAD", "POST"])
def detalhar_modelo(request, modelo_id):
    modelo = _registro_por_id(storage.ler("modelos"), modelo_id)
    if request.method == "POST":
        contratos = storage.ler("contratos")
        if any(contrato["modelo_id"] == modelo_id for contrato in contratos):
            messages.warning(request, "A exclusão foi impedida: há contrato vinculado a este modelo.")
        else:
            messages.info(request, "A exclusão sem contrato vinculado aguarda definição.")
        return redirect("modelo", modelo_id=modelo_id)

    return render(request, "contratos/modelo.html", {"modelo": modelo})


@require_safe
def detalhar_contrato(request, contrato_id):
    contrato = _registro_por_id(storage.ler("contratos"), contrato_id)
    return render(request, "contratos/contrato.html", {"contrato": contrato})
