'''
CT002 - Gerar contrato a partir de modelo

Objetivo: permitir que o usuário gere um contrato a partir de um modelo ativo,
com o preenchimento automático dos dados do cooperado selecionado.

Requisitos:
- RF06002
- RF06001 (campos do modelo)

Ator:
- Usuário do sistema

Responsável: Gabriel Rosas.
'''

from .base import (
    BvappTestCase, CAMPOS, MODELO_INATIVO, STATUS_PENDENTE,
)


class CT002GerarContratoTest(BvappTestCase):

    def test_fp_gerar_contrato_com_dados_do_cooperado(self):
        # [FP] - FLUXO PRINCIPAL
        # ---------------------------------------------------------------
        cooperado = self.criar_cooperado()
        modelo = self.criar_modelo(titulo="Modelo ativo")

        # O ator acessa a geração de contratos e seleciona: [RN1] [A2]
        # - Cooperado cadastrado
        # - Modelo de contrato ativo
        self.abrir("contrato_novo")
        self.assertIn(cooperado["nome"], self.opcoes_habilitadas("gerar.cooperado"))
        self.assertIn("Modelo ativo", self.opcoes_habilitadas("gerar.modelo"))
        self.selecionar_valor("gerar.cooperado", cooperado["id"])
        self.selecionar_valor("gerar.modelo", modelo["id"])
        self.preencher_data(self.achar("gerar.data_limite"), "2026-12-31")

        # O ator solicita a geração do contrato. O sistema verifica se o cadastro do
        # cooperado contém os dados exigidos pelo modelo. [A1]
        self.achar("gerar.botao").click()

        # O sistema gera o contrato e preenche com os dados do cooperado selecionado
        # os seguintes campos do modelo:
        # - Nome do Cooperado
        # - CPF/CNPJ
        # - Cotas

        # Ao abrir o contrato gerado, o ator encontra os dados do cadastro nos campos
        # correspondentes do texto.
        texto = self.esperar_elemento("contrato.texto_exibido").text
        self.assertIn(str(cooperado["nome"]), texto)
        self.assertIn(str(cooperado["cpf_cnpj"]), texto)
        self.assertIn(str(cooperado["cotas"]), texto)
        for marcador in CAMPOS:
            self.assertNotIn(marcador, texto, f"RF06002: campo {marcador} não foi preenchido.")
        self.assertEqual(self.achar("detalhe.status").text.strip(), STATUS_PENDENTE)

    def test_a1_dados_exigidos_em_branco_bloqueiam_a_geracao(self):
        # [A1] - DADOS EXIGIDOS EM BRANCO
        # ---------------------------------------------------------------
        modelo = self.criar_modelo()
        casos = [["cpf_cnpj"], ["cotas"], ["nome"], ["cpf_cnpj", "cotas"]]
        for em_branco in casos:
            with self.subTest(em_branco=em_branco):
                # O ator solicita a geração com um cooperado que tem um ou mais dados
                # exigidos pelo modelo em branco no cadastro.
                cooperado = self.criar_cooperado(**{campo: "" for campo in em_branco})
                self.solicitar_geracao(cooperado["id"], modelo["id"])

                # O sistema bloqueia a geração e exibe um alerta que identifica cada dado
                # exigido que está em branco. [RN2]
                alerta = self.esperar_mensagem().lower()
                for campo, rotulo in CAMPOS.values():
                    if campo in em_branco:
                        self.assertIn(rotulo.lower(), alerta, f"RN2: alerta não identifica '{rotulo}'.")
                    else:
                        self.assertNotIn(rotulo.lower(), alerta, f"RN2: alerta cita '{rotulo}', que está preenchido.")
                self.abrir("contratos")
                self.assertEqual(self.linhas_contratos(), [], "A1: contrato gerado apesar de dado em branco.")

    def test_a2_modelo_fora_do_status_ativo_nao_pode_ser_usado(self):
        # [A2] - MODELO FORA DO STATUS ATIVO
        # ---------------------------------------------------------------
        self.criar_cooperado()
        self.criar_modelo(titulo="Modelo ativo")
        self.criar_modelo(titulo="Modelo inativo", status=MODELO_INATIVO)

        # Ao iniciar a geração, o ator procura um modelo fora do status ativo.
        # O sistema impede o uso desse modelo para gerar o contrato. [RN1]
        self.abrir("contrato_novo")
        opcoes = self.opcoes_habilitadas("gerar.modelo")
        self.assertIn("Modelo ativo", opcoes)
        self.assertNotIn("Modelo inativo", opcoes, "RN1: modelo inativo disponível para geração.")

    def test_rn1_geracao_exige_cooperado_e_modelo(self):
        # [RN1] - SELEÇÃO DO COOPERADO E DO MODELO
        # ---------------------------------------------------------------
        # A geração exige um cooperado cadastrado e um modelo ativo.
        self.criar_cooperado()
        self.criar_modelo()
        self.abrir("contrato_novo")
        self.achar("gerar.botao").click()
        self.abrir("contratos")
        self.assertEqual(self.linhas_contratos(), [], "RN1: contrato gerado sem seleção.")


# [RN2] - DADOS EXIGIDOS PELO MODELO
# ---------------------------------------------------------------
# O sistema usa os dados salvos no cadastro do cooperado. Se faltar algum
# dado exigido, bloqueia a geração e identifica os dados ausentes no alerta.
