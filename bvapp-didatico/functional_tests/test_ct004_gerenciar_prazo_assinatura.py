'''
CT004 - Gerenciar prazo de assinatura e receber contrato assinado

Objetivo: permitir que o usuário defina a data limite de assinatura e envie
o contrato assinado. O cooperado recebe um alerta antes do vencimento.

Requisitos:
- RF06004
- RF06002 (geração do contrato)

Atores:
- Usuário do sistema
- Cooperado vinculado ao contrato

Responsável: Gabriel Rosas.
'''

from datetime import timedelta
from unittest import skip

from .base import (
    ALERTA_ATIVO, ALERTA_ENCERRADO, BvappTestCase, HOJE, STATUS_ASSINADO,
    STATUS_PENDENTE,
)

ANTECEDENCIA = 5


class CT004GerenciarPrazoAssinaturaTest(BvappTestCase):

    def setUp(self):
        super().setUp()
        self.modelo = self.criar_modelo()

    def preparar_contrato(self, dias_para_limite=ANTECEDENCIA, status=STATUS_PENDENTE):
        # Cooperado vinculado + contrato com data limite daqui a N dias (a partir de HOJE).
        cooperado = self.criar_cooperado()
        limite = (HOJE + timedelta(days=dias_para_limite)).isoformat()
        contrato = self.criar_contrato(cooperado, self.modelo, status=status, data_limite=limite)
        return cooperado, contrato

    def test_fp_data_limite_registrada_na_geracao(self):
        # [FP] - FLUXO PRINCIPAL
        # ---------------------------------------------------------------
        cooperado = self.criar_cooperado()

        # Durante a geração de um contrato, o ator informa o campo:
        # - Data Limite para Assinatura
        self.abrir("contrato_novo")
        self.selecionar_valor("gerar.cooperado", cooperado["id"])
        self.selecionar_valor("gerar.modelo", self.modelo["id"])
        data_limite = self.achar("gerar.data_limite")
        self.assertTrue(data_limite.is_displayed())
        self.preencher_data(data_limite, "2026-12-31")
        self.achar("gerar.botao").click()

        # O sistema registra a data limite no contrato gerado.
        exibida = self.esperar_elemento("contrato.data_limite").text
        for parte in ("31", "12", "2026"):
            self.assertIn(parte, exibida, "RF06004: data limite não registrada no contrato.")

    def test_fp_antecedencia_do_alerta_e_configuravel(self):
        # A antecedência do alerta é configurada em dias. [RN1]
        self.abrir("configuracoes")
        campo = self.achar("config.antecedencia")
        self.assertEqual(campo.get_property("type"), "number")
        self.preencher(campo, str(ANTECEDENCIA))
        self.achar("salvar").click()
        self.esperar_mensagem()
        self.abrir("configuracoes")
        self.assertEqual(self.achar("config.antecedencia").get_property("value"), str(ANTECEDENCIA))

    def test_fp_rotina_diaria_alerta_cooperado_vinculado(self):
        cooperado, contrato = self.preparar_contrato()
        outro_cooperado = self.criar_cooperado()
        self.definir_antecedencia(ANTECEDENCIA)

        # Na rotina diária em segundo plano, o sistema verifica todos os contratos
        # com status Pendente de Assinatura. Quando os dias restantes até a data
        # limite coincidem com a antecedência configurada, o sistema envia um alerta
        # ao cooperado vinculado ao contrato. [RN1] [A1]
        self.executar_rotina_diaria()
        self.assertEqual(
            self.status_alertas(cooperado["id"], contrato["id"]), [ALERTA_ATIVO],
            "RF06004: cooperado vinculado não recebeu o alerta.",
        )
        self.assertEqual(
            self.status_alertas(outro_cooperado["id"], contrato["id"]), [],
            "RF06004: alerta enviado a cooperado não vinculado ao contrato.",
        )

    def test_fp_envio_do_arquivo_assinado_muda_status_e_encerra_alerta(self):
        self.definir_antecedencia(ANTECEDENCIA)
        for extensao in ("pdf", "jpg", "png"):
            with self.subTest(formato=extensao):
                cooperado, contrato = self.preparar_contrato()
                self.executar_rotina_diaria()
                self.assertEqual(self.status_alertas(cooperado["id"], contrato["id"]), [ALERTA_ATIVO])

                # O ator abre a página de detalhes do contrato e envia o arquivo assinado
                # em um dos formatos aceitos. [RN2]
                self.abrir("contrato", id=contrato["id"])
                campo = self.esperar_elemento("upload.arquivo")
                self.assertTrue(campo.is_displayed())
                campo.send_keys(self.criar_arquivo(extensao))
                self.achar("upload.botao").click()

                # Após o envio bem-sucedido, o sistema muda o status do contrato para
                # Assinado e encerra o alerta desse contrato assim que o status muda. [RN3]
                self.esperar_texto("detalhe.status", STATUS_ASSINADO)
                self.assertEqual(
                    self.status_alertas(cooperado["id"], contrato["id"]), [ALERTA_ENCERRADO],
                    "RN3: alerta não encerrado após o status mudar para Assinado.",
                )

    def test_a1_antecedencia_ainda_nao_atingida(self):
        # [A1] - ANTECEDÊNCIA DO ALERTA AINDA NÃO ATINGIDA
        # ---------------------------------------------------------------
        self.definir_antecedencia(ANTECEDENCIA)

        # Na verificação diária, faltam mais dias para a data limite de um contrato
        # pendente do que a antecedência configurada.
        cooperado, contrato = self.preparar_contrato(dias_para_limite=ANTECEDENCIA + 1)

        # O sistema não envia o alerta para esse contrato nessa execução. [RN1]
        self.executar_rotina_diaria()
        self.assertEqual(
            self.status_alertas(cooperado["id"], contrato["id"]), [],
            "A1: alerta enviado antes da antecedência configurada.",
        )

    def test_rn1_contrato_assinado_nao_recebe_alerta(self):
        # [RN1] - ANTECEDÊNCIA DO ALERTA
        # ---------------------------------------------------------------
        # A quantidade de dias de antecedência do alerta é configurável. O alerta
        # é enviado quando faltam exatamente os dias configurados para a data limite
        # de um contrato que continua com status Pendente de Assinatura.
        self.definir_antecedencia(ANTECEDENCIA)
        cooperado, contrato = self.preparar_contrato(status=STATUS_ASSINADO)
        self.executar_rotina_diaria()
        self.assertEqual(
            self.status_alertas(cooperado["id"], contrato["id"]), [],
            "RN1: contrato que não está pendente recebeu alerta.",
        )

    @skip("Pendente: comportamento em falha de envio ou formato não aceito não definido (docs/duvidas_stakeholders.md).")
    def test_rn2_envio_com_falha_ou_formato_nao_aceito(self):
        raise NotImplementedError("Falta o resultado esperado (oráculo).")


# [RN2] - FORMATOS DO CONTRATO ASSINADO
# ---------------------------------------------------------------
# O envio aceita os seguintes formatos:
# - PDF
# - JPG
# - PNG

# [RN3] - ENCERRAMENTO DO ALERTA
# ---------------------------------------------------------------
# O sistema encerra o alerta do contrato no momento em que seu status muda
# para Assinado, inclusive quando a mudança decorre do envio do arquivo.
