from datetime import date

from . import storage


STATUS_PENDENTE = "Pendente de Assinatura"
STATUS_ASSINADO = "Assinado"
ALERTA_ATIVO = "Ativo"
ALERTA_ENCERRADO = "Encerrado"


def verificar_prazos(hoje):
    criados = 0
    with storage.editar("config", "contratos", "alertas") as dados:
        antecedencia = dados["config"].get("antecedencia_dias")
        if antecedencia is None:
            return criados

        alertas = dados["alertas"]
        contratos_com_alerta = {alerta["contrato_id"] for alerta in alertas}
        for contrato in dados["contratos"]:
            if contrato["status"] != STATUS_PENDENTE or contrato["id"] in contratos_com_alerta:
                continue
            limite = contrato.get("data_limite")
            if not limite or (date.fromisoformat(limite) - hoje).days != antecedencia:
                continue
            alertas.append({
                "contrato_id": contrato["id"],
                "cooperado_id": contrato["cooperado_id"],
                "status": ALERTA_ATIVO,
            })
            contratos_com_alerta.add(contrato["id"])
            criados += 1
    return criados
