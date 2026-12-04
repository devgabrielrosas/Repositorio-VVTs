'''
CT003 - Consultar, listar e editar contratos

Objetivo: permitir que o usuário consulte e busque contratos gerados, edite
contratos individuais com registro de versão e atualize as cláusulas do modelo base.

Requisitos:
- RF06003

Ator:
- Usuário do sistema

Responsável: Gabriel Rosas.
'''

from unittest import skip

from .base import (
    BvappTestCase, CLAUSULA, CORPO_PADRAO, STATUS_ASSINADO, STATUS_DISTRATADO,
    STATUS_PENDENTE,
)


class CT003ConsultarEditarContratosTest(BvappTestCase):

    def test_fp_listar_contratos_gerados(self):
        # [FP] - FLUXO PRINCIPAL
        # ---------------------------------------------------------------
        modelo = self.criar_modelo()
        esperado = {}
        for status, data in (
            (STATUS_PENDENTE, "2026-11-18"),
            (STATUS_ASSINADO, "2026-11-19"),
            (STATUS_DISTRATADO, "2026-11-20"),
        ):
            cooperado = self.criar_cooperado()
            self.criar_contrato(cooperado, modelo, status=status, data_geracao=data)
            esperado[cooperado["nome"]] = status

        # O ator acessa a listagem de contratos gerados. O sistema exibe, para cada
        # contrato, os campos: [RN1]
        # - Nome do cooperado
        # - Data de geração
        # - Status do contrato
        self.abrir("contratos")
        linhas = self.linhas_contratos()
        self.assertEqual(len(linhas), 3)
        for item in linhas:
            self.assertIn(item["nome"], esperado)
            self.assertEqual(item["status"], esperado[item["nome"]], f"RN1: status de {item['nome']}.")
            self.assertIn("2026", item["data"], "RF06003: data de geração ausente.")

    def test_fp_editar_contrato_registra_nova_versao(self):
        # [FP] - FLUXO PRINCIPAL (edição individual)
        # ---------------------------------------------------------------
        cooperado = self.criar_cooperado()
        modelo = self.criar_modelo()
        self.criar_contrato(cooperado, modelo)

        # O ator localiza um contrato diretamente na listagem ou usa a busca. [A1]
        # (aqui, diretamente na listagem)
        self.abrir_contrato_pela_lista(cooperado["nome"])
        versao = int(self.achar("contrato.versao").text)
        texto_original = self.achar("contrato.texto_exibido").text

        for n in (1, 2):
            # Para editar um contrato individual, o ator abre o contrato, altera seu
            # texto manualmente e salva.
            self.achar("editar").click()
            marcador = f"Edição manual {n}"
            self.preencher(self.achar("contrato.texto_edicao"), f"{texto_original}\n{marcador}")
            self.achar("salvar").click()

            # O sistema registra a alteração em uma nova versão do contrato. [RN2]
            self.esperar_mensagem()

            # Ao abrir novamente o contrato editado, o ator encontra o texto atualizado.
            self.abrir_contrato_pela_lista(cooperado["nome"])
            self.assertIn(marcador, self.achar("contrato.texto_exibido").text)
            self.assertEqual(
                int(self.achar("contrato.versao").text), versao + n,
                f"RN2: edição {n} não registrou nova versão.",
            )

        # Para editar as cláusulas do modelo base, o ator segue [A2].
        # (verificado em test_a2_editar_clausulas_do_modelo_preserva_contratos)

    def test_a1_buscar_contratos_por_nome_ou_cpf_cnpj(self):
        # [A1] - BUSCAR CONTRATOS POR COOPERADO
        # ---------------------------------------------------------------
        modelo = self.criar_modelo()
        alvo = self.criar_cooperado()
        outro = self.criar_cooperado()
        self.criar_contrato(alvo, modelo)
        self.criar_contrato(outro, modelo)
        self.assertNotEqual(alvo["nome"], outro["nome"])

        # Na listagem, o ator informa um dos critérios de busca:
        # - Nome do cooperado
        # - CPF/CNPJ do cooperado
        for criterio in ("nome", "cpf_cnpj"):
            with self.subTest(criterio=criterio):
                self.abrir("contratos")
                self.preencher(self.achar("busca.campo"), alvo[criterio])
                self.achar("busca.botao").click()

                # O sistema exibe os contratos vinculados aos cooperados que correspondem
                # ao critério informado.
                self.esperar_listagem([alvo["nome"]])

    def test_a2_editar_clausulas_do_modelo_preserva_contratos(self):
        # [A2] - EDITAR CLÁUSULAS DO MODELO BASE
        # ---------------------------------------------------------------
        cooperado = self.criar_cooperado()
        modelo = self.criar_modelo()
        contrato = self.criar_contrato(cooperado, modelo)
        self.abrir("contrato", id=contrato["id"])
        texto_antes = self.achar("contrato.texto_exibido").text

        # Para alterar as cláusulas do modelo, o ator executa o fluxo [A1] do CT001.
        clausula_nova = "Cláusula 1: texto revisado pela cooperativa."
        self.editar_modelo(modelo["id"], CORPO_PADRAO.replace(CLAUSULA, clausula_nova))

        # O sistema grava a alteração no modelo e preserva o texto dos contratos
        # gerados e salvos antes da edição. [RN3]
        self.abrir("modelo", id=modelo["id"])
        self.assertIn(clausula_nova, self.esperar_elemento("detalhe.corpo").text)
        self.abrir_contrato_pela_lista(cooperado["nome"])
        self.assertEqual(
            self.achar("contrato.texto_exibido").text, texto_antes,
            "RN3: a edição do modelo alterou um contrato já gerado.",
        )

    @skip("Pendente: busca parcial, sem máscara e resultado vazio não definidos (docs/duvidas_stakeholders.md).")
    def test_a1_busca_parcial_sem_mascara_e_resultado_vazio(self):
        raise NotImplementedError("Falta o resultado esperado (oráculo).")

    @skip("Pendente: relação entre contratos ativos/inativos e os status não definida (docs/duvidas_stakeholders.md).")
    def test_distincao_entre_contratos_ativos_e_inativos(self):
        raise NotImplementedError("Falta o resultado esperado (oráculo).")


# [RN1] - STATUS DO CONTRATO
# ---------------------------------------------------------------
# O status exibido para cada contrato é um dos seguintes:
# - Pendente de Assinatura
# - Assinado
# - Distratado

# [RN2] - VERSIONAMENTO
# ---------------------------------------------------------------
# Cada edição manual salva de um contrato individual registra uma nova versão.

# [RN3] - EDIÇÃO DO MODELO BASE
# ---------------------------------------------------------------
# A edição do modelo preserva o texto dos contratos já gerados e salvos.
