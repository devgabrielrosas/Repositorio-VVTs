'''
CT001 - Manter modelos de contratos

Objetivo: permitir que o usuário cadastre, consulte, edite e solicite a
exclusão de modelos de contratos.

Requisitos:
- RF06001
- RF06003 (edição das cláusulas do modelo)

Ator:
- Usuário do sistema

Responsável: Gabriel Rosas.
'''

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from unittest import skip

from .base import (
    BvappTestCase, CLAUSULA, CORPO_PADRAO, MODELO_ATIVO,
)


class CT001ManterModelosTest(BvappTestCase):

    def test_fp_cadastrar_e_consultar_modelo(self):
        # [FP] - FLUXO PRINCIPAL
        # ---------------------------------------------------------------
        # O ator acessa o cadastro de modelos. O sistema apresenta os campos:
        # - Título
        # - Corpo do contrato
        # - Status
        self.abrir("modelo_novo")
        titulo = self.achar("modelo.titulo")
        corpo = self.achar("modelo.corpo")
        status = self.achar("modelo.status")
        self.assertEqual(titulo.tag_name, "input")
        self.assertEqual(corpo.tag_name, "textarea")
        self.assertEqual(status.tag_name, "select")
        for campo in (titulo, corpo, status):
            self.assertTrue(campo.is_displayed())

        # O ator preenche os dados do modelo e inclui no corpo do contrato os campos:
        # - Nome do Cooperado
        # - CPF/CNPJ
        # - Cotas
        titulo_modelo = "Contrato de Adesão - Cooperativa"
        self.preencher(titulo, titulo_modelo)
        self.preencher(corpo, CORPO_PADRAO)
        Select(status).select_by_visible_text(MODELO_ATIVO)

        # O ator salva o modelo. O sistema registra o cadastro. [RN1]
        self.achar("salvar").click()
        self.esperar_mensagem()

        # O ator acessa a consulta de modelos e abre o modelo cadastrado. O sistema
        # exibe os dados conforme foram salvos.
        self.abrir("modelos")
        links = self.browser.find_elements(By.LINK_TEXT, titulo_modelo)
        self.assertEqual(len(links), 1, "RF06001: modelo cadastrado ausente na consulta.")
        links[0].click()
        self.esperar_elemento("detalhe.titulo")
        self.assertEqual(self.achar("detalhe.titulo").text.strip(), titulo_modelo)
        self.assertEqual(self.achar("detalhe.status").text.strip(), MODELO_ATIVO)
        corpo_exibido = self.achar("detalhe.corpo").text
        for marcador in ("{{nome_cooperado}}", "{{cpf_cnpj}}", "{{cotas}}"):
            self.assertIn(marcador, corpo_exibido, f"RN1: corpo sem o campo {marcador}.")

        # A partir da consulta, o ator pode editar as cláusulas do modelo [A1] ou
        # solicitar sua exclusão [A2] [A3].
        self.assertTrue(self.achar("editar").is_displayed())
        self.assertTrue(self.achar("excluir").is_displayed())

    def test_a1_editar_clausulas_preserva_contratos_gerados(self):
        # [A1] - EDITAR CLÁUSULAS DO MODELO
        # ---------------------------------------------------------------
        cooperado = self.criar_cooperado()
        modelo = self.criar_modelo()
        contrato = self.criar_contrato(cooperado, modelo)

        # Se houver contratos gerados e salvos a partir do modelo, o ator consulta
        # seus textos antes da edição.
        self.abrir("contrato", id=contrato["id"])
        texto_antes = self.achar("contrato.texto_exibido").text

        # O ator abre o modelo, altera uma cláusula no corpo do contrato e salva.
        clausula_nova = "Cláusula 1: texto revisado pela cooperativa."
        self.editar_modelo(modelo["id"], CORPO_PADRAO.replace(CLAUSULA, clausula_nova))

        # O sistema grava a alteração. Ao reabrir o modelo, o ator encontra a
        # cláusula atualizada. Os contratos consultados mantêm o texto anterior. [RN2]
        self.abrir("modelo", id=modelo["id"])
        corpo_exibido = self.esperar_elemento("detalhe.corpo").text
        self.assertIn(clausula_nova, corpo_exibido)
        self.assertNotIn(CLAUSULA, corpo_exibido)
        self.abrir("contrato", id=contrato["id"])
        self.assertEqual(
            self.achar("contrato.texto_exibido").text, texto_antes,
            "RN2: a edição do modelo alterou um contrato já gerado.",
        )

    def test_a2_exclusao_com_contrato_vinculado_e_impedida(self):
        # [A2] - SOLICITAR EXCLUSÃO COM CONTRATO VINCULADO
        # ---------------------------------------------------------------
        cooperado = self.criar_cooperado()
        modelo = self.criar_modelo(titulo="Modelo com contrato")
        self.criar_contrato(cooperado, modelo)

        # O ator abre um modelo vinculado a pelo menos um contrato gerado e solicita
        # sua exclusão.
        self.abrir("modelo", id=modelo["id"])
        self.esperar_elemento("detalhe.titulo")
        self.achar("excluir").click()

        # O sistema impede a exclusão. O modelo continua disponível para consulta. [RN3]
        self.esperar_mensagem()
        self.abrir("modelo", id=modelo["id"])
        self.esperar_elemento("detalhe.titulo")
        self.assertEqual(
            self.achar("detalhe.titulo").text.strip(), "Modelo com contrato",
            "RN3: modelo vinculado a contrato foi excluído.",
        )

    @skip("Pendente: resultado da exclusão sem contrato vinculado não definido (docs/duvidas_stakeholders.md).")
    def test_a3_exclusao_sem_contrato_vinculado(self):
        # [A3] - SOLICITAR EXCLUSÃO SEM CONTRATO VINCULADO
        # ---------------------------------------------------------------
        # O ator abre um modelo sem contratos vinculados e solicita sua exclusão.
        # O resultado dessa operação está pendente de esclarecimento com os stakeholders.
        raise NotImplementedError("Falta o resultado esperado (oráculo).")


# [RN1] - CADASTRO DO MODELO
# ---------------------------------------------------------------
# O modelo é cadastrado com os dados e campos do corpo indicados no [FP].

# [RN2] - PRESERVAÇÃO DOS CONTRATOS GERADOS
# ---------------------------------------------------------------
# A edição do modelo preserva o texto dos contratos já gerados e salvos.

# [RN3] - EXCLUSÃO DO MODELO
# ---------------------------------------------------------------
# Basta um contrato gerado vinculado ao modelo para impedir sua exclusão.
