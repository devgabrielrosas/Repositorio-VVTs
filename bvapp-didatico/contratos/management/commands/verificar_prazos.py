from datetime import date

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from ...prazos import verificar_prazos


class Command(BaseCommand):
    help = "Cria alertas para os contratos na antecedência configurada."

    def add_arguments(self, parser):
        parser.add_argument("--hoje", metavar="AAAA-MM-DD", help="Data usada para calcular o prazo.")

    def handle(self, *args, **options):
        data_informada = options["hoje"]
        if data_informada is None:
            hoje = timezone.localdate()
        else:
            try:
                hoje = date.fromisoformat(data_informada)
            except ValueError as erro:
                raise CommandError("Informe --hoje no formato AAAA-MM-DD.") from erro
            if hoje.isoformat() != data_informada:
                raise CommandError("Informe --hoje no formato AAAA-MM-DD.")

        criados = verificar_prazos(hoje)
        self.stdout.write(f"{criados} alerta(s) criado(s).")
