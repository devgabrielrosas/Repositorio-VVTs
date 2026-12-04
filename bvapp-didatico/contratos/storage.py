import json
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.conf import settings
from django.core.files import locks


def _ler(pasta, nome):
    try:
        with (pasta / f"{nome}.json").open(encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except FileNotFoundError:
        return {} if nome == "config" else []


def _gravar(caminho, dados):
    temporario = NamedTemporaryFile(mode="w", encoding="utf-8", dir=caminho.parent, delete=False)
    caminho_temporario = Path(temporario.name)
    try:
        with temporario:
            json.dump(dados, temporario, ensure_ascii=False, indent=2)
        caminho_temporario.replace(caminho)
    finally:
        caminho_temporario.unlink(missing_ok=True)


def _reverter_transacao(pendencia):
    try:
        with pendencia.open(encoding="utf-8") as arquivo:
            originais = json.load(arquivo)
    except FileNotFoundError:
        return
    for nome, dados in originais.items():
        _gravar(pendencia.parent / f"{nome}.json", dados)
    pendencia.unlink()


@contextmanager
def _acessar_dados():
    pasta = Path(settings.BVAPP_DATA_DIR)
    pasta.mkdir(parents=True, exist_ok=True)

    # A mesma trava protege as leituras e as gravações de vários arquivos.
    with (pasta / ".dados.lock").open("a+b") as trava:
        if not locks.lock(trava, locks.LOCK_EX):
            raise OSError("Não foi possível obter acesso exclusivo aos dados")
        _reverter_transacao(pasta / ".transacao-pendente.json")
        yield pasta


def ler(nome):
    with _acessar_dados() as pasta:
        return _ler(pasta, nome)


@contextmanager
def editar(*nomes):
    with _acessar_dados() as pasta:
        originais = {nome: _ler(pasta, nome) for nome in nomes}
        dados = deepcopy(originais)
        yield dados

        alterados = [nome for nome in nomes if dados[nome] != originais[nome]]
        pendencia = pasta / ".transacao-pendente.json"
        if len(alterados) > 1:
            # Guarda os originais para recuperar uma gravação interrompida.
            _gravar(pendencia, {nome: originais[nome] for nome in alterados})
        try:
            for nome in alterados:
                _gravar(pasta / f"{nome}.json", dados[nome])
            if len(alterados) > 1:
                pendencia.unlink()
        except BaseException:
            _reverter_transacao(pendencia)
            raise


@contextmanager
def editar_lista(nome):
    with editar(nome) as dados:
        yield dados[nome]
