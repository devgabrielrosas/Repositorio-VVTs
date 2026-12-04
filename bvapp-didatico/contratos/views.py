import re
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.conf import settings
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_safe

from . import storage
from .forms import AntecedenciaForm, AssinaturaForm, EditarContratoForm, GerarContratoForm, ModeloForm
from .prazos import ALERTA_ATIVO, ALERTA_ENCERRADO, STATUS_ASSINADO, STATUS_PENDENTE


CAMPOS_COOPERADO = {
    "{{nome_cooperado}}": ("nome", "Nome do Cooperado"),
    "{{cpf_cnpj}}": ("cpf_cnpj", "CPF/CNPJ"),
    "{{cotas}}": ("cotas", "Cotas"),
}
MARCADORES_MODELO = re.compile("|".join(re.escape(marcador) for marcador in CAMPOS_COOPERADO))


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


def _preencher_modelo(corpo, cooperado):
    valores = {}
    ausentes = []
    for marcador, (campo, rotulo) in CAMPOS_COOPERADO.items():
        if marcador not in corpo:
            continue
        valor = cooperado.get(campo)
        if valor is None or not str(valor).strip():
            ausentes.append(rotulo)
        else:
            valores[marcador] = str(valor)

    if ausentes:
        return None, ausentes
    return MARCADORES_MODELO.sub(lambda marcador: valores[marcador.group()], corpo), []


@require_safe
def listar_contratos(request):
    busca = request.GET.get("busca", "")
    cooperados = {cooperado["id"]: cooperado for cooperado in storage.ler("cooperados")}
    contratos = []
    for contrato in storage.ler("contratos"):
        cooperado = cooperados.get(contrato["cooperado_id"], {})
        nome = cooperado.get("nome") or ""
        if busca and busca not in (nome, cooperado.get("cpf_cnpj")):
            continue
        contratos.append({
            "id": contrato["id"],
            "nome_cooperado": nome,
            "data_geracao": date.fromisoformat(contrato["data_geracao"]),
            "status": contrato["status"],
        })

    return render(request, "contratos/contratos.html", {"contratos": contratos, "busca": busca})


@require_http_methods(["GET", "HEAD", "POST"])
def gerar_contrato(request):
    cooperados = {cooperado["id"]: cooperado for cooperado in storage.ler("cooperados")}
    modelos = {
        modelo["id"]: modelo
        for modelo in storage.ler("modelos")
        if modelo["status"] == "Ativo"
    }
    dados = request.POST if request.method == "POST" else None
    form = GerarContratoForm(dados, auto_id="%s")
    form.fields["cooperado"].choices = [("", "Selecione o cooperado")] + [
        (cooperado["id"], cooperado.get("nome") or "") for cooperado in cooperados.values()
    ]
    form.fields["modelo"].choices = [("", "Selecione o modelo")] + [
        (modelo["id"], modelo["titulo"]) for modelo in modelos.values()
    ]

    if request.method == "POST":
        if form.is_valid():
            cooperado = cooperados[form.cleaned_data["cooperado"]]
            modelo = modelos[form.cleaned_data["modelo"]]
            texto, ausentes = _preencher_modelo(modelo["corpo"], cooperado)
            if ausentes:
                messages.error(request, f"Dados exigidos em branco ({', '.join(ausentes)}).")
            else:
                data_limite = form.cleaned_data["data_limite"]
                with storage.editar_lista("contratos") as contratos:
                    contrato_id = max((item["id"] for item in contratos), default=0) + 1
                    contratos.append({
                        "id": contrato_id,
                        "cooperado_id": cooperado["id"],
                        "modelo_id": modelo["id"],
                        "texto": texto,
                        "status": STATUS_PENDENTE,
                        "data_geracao": timezone.localdate().isoformat(),
                        "data_limite": data_limite.isoformat() if data_limite else None,
                        "versao": 1,
                        "arquivo": None,
                    })
                messages.success(request, "Contrato gerado.")
                return redirect("contrato", contrato_id=contrato_id)
        else:
            messages.error(request, "Confira os dados para gerar o contrato.")

    return render(request, "contratos/gerar_contrato.html", {"form": form})


def _registrar_assinatura(contrato_id, arquivo):
    uploads = Path(settings.BVAPP_DATA_DIR) / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)
    destino = NamedTemporaryFile(
        mode="wb", dir=uploads, prefix=f"contrato-{contrato_id}-",
        suffix=Path(arquivo.name).suffix.lower(), delete=False,
    )
    caminho = Path(destino.name)
    try:
        with destino:
            for parte in arquivo.chunks():
                destino.write(parte)
        with storage.editar("contratos", "alertas") as dados:
            contrato = _registro_por_id(dados["contratos"], contrato_id)
            contrato["status"] = STATUS_ASSINADO
            contrato["arquivo"] = f"uploads/{caminho.name}"
            for alerta in dados["alertas"]:
                if alerta["contrato_id"] == contrato_id and alerta["status"] == ALERTA_ATIVO:
                    alerta["status"] = ALERTA_ENCERRADO
    except BaseException:
        caminho.unlink(missing_ok=True)
        raise


@require_http_methods(["GET", "HEAD", "POST"])
def detalhar_contrato(request, contrato_id):
    contrato = _registro_por_id(storage.ler("contratos"), contrato_id)
    dados = request.POST if request.method == "POST" else None
    receber_assinatura = request.POST.get("acao") == "assinar"
    form = EditarContratoForm(None if receber_assinatura else dados, initial={"texto": contrato["texto"]})
    form_assinatura = AssinaturaForm(
        dados if receber_assinatura else None,
        request.FILES if receber_assinatura else None,
    )

    if form_assinatura.is_bound:
        if form_assinatura.is_valid():
            try:
                _registrar_assinatura(contrato_id, form_assinatura.cleaned_data["arquivo"])
            except OSError:
                messages.error(request, "Não foi possível gravar o contrato assinado.")
            else:
                messages.success(request, "Contrato assinado recebido.")
                return redirect("contrato", contrato_id=contrato_id)
        else:
            messages.error(request, "Confira o arquivo do contrato assinado.")

    if form.is_bound:
        if form.is_valid():
            with storage.editar_lista("contratos") as contratos:
                registro = _registro_por_id(contratos, contrato_id)
                registro["texto"] = form.cleaned_data["texto"]
                registro["versao"] += 1
            messages.success(request, "Nova versão do contrato salva.")
            return redirect("contrato", contrato_id=contrato_id)
        messages.error(request, "Confira o texto do contrato.")

    limite = contrato.get("data_limite")
    return render(request, "contratos/contrato.html", {
        "contrato": contrato,
        "data_limite": date.fromisoformat(limite) if limite else None,
        "form": form,
        "form_assinatura": form_assinatura,
    })


@require_http_methods(["GET", "HEAD", "POST"])
def configuracoes(request):
    dados = request.POST if request.method == "POST" else None
    form = AntecedenciaForm(dados, initial=storage.ler("config"), auto_id="%s")
    if form.is_bound:
        if form.is_valid():
            with storage.editar("config") as registros:
                registros["config"].update(form.cleaned_data)
            messages.success(request, "Antecedência salva.")
            return redirect("configuracoes")
        messages.error(request, "Confira a antecedência em dias.")

    return render(request, "contratos/configuracoes.html", {"form": form})


@require_safe
def listar_alertas(request):
    cooperado_id = request.GET.get("cooperado")
    alertas = [
        alerta for alerta in storage.ler("alertas")
        if str(alerta["cooperado_id"]) == cooperado_id
    ]
    return render(request, "contratos/alertas.html", {"alertas": alertas})
