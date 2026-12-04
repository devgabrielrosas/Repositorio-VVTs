import json
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.conf import settings
from django.core.files import locks


def ler(nome):
    caminho = Path(settings.BVAPP_DATA_DIR) / f"{nome}.json"
    try:
        with caminho.open(encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except FileNotFoundError:
        return []


@contextmanager
def editar_lista(nome):
    pasta = Path(settings.BVAPP_DATA_DIR)
    pasta.mkdir(parents=True, exist_ok=True)

    # A trava fica em um arquivo separado, pois o JSON é substituído ao gravar.
    with (pasta / f".{nome}.lock").open("a+b") as trava:
        if not locks.lock(trava, locks.LOCK_EX):
            raise OSError(f"Não foi possível obter acesso exclusivo a {nome}.json")

        registros = ler(nome)
        yield registros

        temporario = NamedTemporaryFile(mode="w", encoding="utf-8", dir=pasta, delete=False)
        caminho_temporario = Path(temporario.name)
        try:
            with temporario:
                json.dump(registros, temporario, ensure_ascii=False, indent=2)
            caminho_temporario.replace(pasta / f"{nome}.json")
        finally:
            caminho_temporario.unlink(missing_ok=True)
