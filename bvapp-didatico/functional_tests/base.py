'''
Base comum dos testes funcionais — Submódulo 01 (Gestão de Contratos de Adesão).

Reúne o que é compartilhado pelos CT001–CT004: navegador, dados de preparação,
rotas, localizadores e pequenos auxiliares. Os testes ficam nos arquivos
test_ctNNN_*.py, junto dos cenários que verificam.

CONVENÇÕES DE IMPLEMENTAÇÃO (propostas pelos testes; não vêm dos requisitos)
---------------------------------------------------------------------------
Os requisitos não definem rotas, nomes de campo nem armazenamento. Os testes
adotam as convenções abaixo e a aplicação deve segui-las (ou os localizadores
de LOCATORS/ROUTES devem ser adaptados, sem alterar as expectativas).

1. Persistência em JSON, em settings.BVAPP_DATA_DIR, lido a cada requisição:
   cooperados.json, modelos.json, contratos.json, alertas.json, config.json.
   Os testes preparam os dados gravando esses arquivos em uma pasta temporária.
   - cooperado: {id, nome, cpf_cnpj, cotas}
   - modelo:    {id, titulo, corpo, status}      status: "Ativo" | "Inativo"
   - contrato:  {id, cooperado_id, modelo_id, texto, status, data_geracao,
                 data_limite, versao, arquivo}   datas em ISO (AAAA-MM-DD)
   - alerta:    {contrato_id, cooperado_id, status}  "Ativo" | "Encerrado"
   - config:    {antecedencia_dias}
2. Campos do cooperado no corpo do modelo: {{nome_cooperado}}, {{cpf_cnpj}}
   e {{cotas}}.
3. Rotas: ver ROUTES. Elementos: ver LOCATORS (id/name iguais ao nome do campo).
4. <option value="..."> das listas de cooperado e modelo = id do registro.
5. Toda gravação/bloqueio exibe texto em #mensagem; gerar contrato com sucesso
   abre a página de detalhes do contrato.
6. Rotina diária: comando Django `verificar_prazos --hoje AAAA-MM-DD`.
7. Alertas do cooperado: /alertas/?cooperado=<id>, uma linha tr.alerta por
   alerta (data-contrato-id) com o status em .status-alerta.
8. Detalhes do contrato exibem a versão atual (somente o número) em #versao.

Convenções 5, 7 e 8 dependem de dúvidas ainda abertas com os stakeholders
(docs/duvidas_stakeholders.md) e são provisórias.

Execução: python manage.py test functional_tests
(BVAPP_HEADLESS=1 executa o Chrome sem janela.)

Responsável: Gabriel Rosas.
'''

import json
import os
import shutil
import tempfile
from base64 import b64decode
from datetime import date
from pathlib import Path

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.core.management import call_command
from django.test import override_settings
from faker import Faker
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

# "Hoje" fixo para a rotina diária: o teste não depende do relógio do sistema.
HOJE = date(2026, 12, 10)

STATUS_PENDENTE = "Pendente de Assinatura"
STATUS_ASSINADO = "Assinado"
STATUS_DISTRATADO = "Distratado"

MODELO_ATIVO = "Ativo"
MODELO_INATIVO = "Inativo"
ALERTA_ATIVO = "Ativo"
ALERTA_ENCERRADO = "Encerrado"

CLAUSULA = "Cláusula 1: este contrato rege a adesão do cooperado."
CORPO_PADRAO = (
    "CONTRATO DE ADESÃO\n"
    "Cooperado: {{nome_cooperado}}\n"
    "CPF/CNPJ: {{cpf_cnpj}}\n"
    "Cotas: {{cotas}}\n"
    + CLAUSULA
)

# marcador do corpo -> (campo do cooperado, rótulo exibido ao usuário)
CAMPOS = {
    "{{nome_cooperado}}": ("nome", "Nome do Cooperado"),
    "{{cpf_cnpj}}": ("cpf_cnpj", "CPF/CNPJ"),
    "{{cotas}}": ("cotas", "Cotas"),
}

ROUTES = {
    "modelos": "/modelos/",
    "modelo_novo": "/modelos/novo/",
    "modelo": "/modelos/{id}/",
    "modelo_editar": "/modelos/{id}/editar/",
    "contratos": "/contratos/",
    "contrato_novo": "/contratos/novo/",
    "contrato": "/contratos/{id}/",
    "alertas": "/alertas/?cooperado={id}",
    "configuracoes": "/configuracoes/",
}

LOCATORS = {
    # formulário de modelo e de contrato
    "modelo.titulo": (By.NAME, "titulo"),
    "modelo.corpo": (By.NAME, "corpo"),
    "modelo.status": (By.NAME, "status"),
    "contrato.texto_edicao": (By.NAME, "texto"),
    "salvar": (By.ID, "salvar"),
    "mensagem": (By.ID, "mensagem"),
    # detalhes
    "detalhe.titulo": (By.ID, "titulo"),
    "detalhe.corpo": (By.ID, "corpo"),
    "detalhe.status": (By.ID, "status"),
    "contrato.texto_exibido": (By.ID, "texto"),
    "contrato.versao": (By.ID, "versao"),
    "contrato.data_limite": (By.ID, "data-limite"),
    "editar": (By.ID, "editar"),
    "excluir": (By.ID, "excluir"),
    # geração
    "gerar.cooperado": (By.NAME, "cooperado"),
    "gerar.modelo": (By.NAME, "modelo"),
    "gerar.data_limite": (By.NAME, "data_limite"),
    "gerar.botao": (By.ID, "gerar"),
    # listagem e busca
    "lista.tabela_contratos": (By.ID, "lista-contratos"),
    "lista.contratos": (By.CSS_SELECTOR, "#lista-contratos tbody tr.contrato"),
    "busca.campo": (By.NAME, "busca"),
    "busca.botao": (By.ID, "buscar"),
    # assinatura e alertas
    "upload.arquivo": (By.NAME, "arquivo"),
    "upload.botao": (By.ID, "enviar-arquivo"),
    "config.antecedencia": (By.NAME, "antecedencia_dias"),
    "lista.tabela_alertas": (By.ID, "lista-alertas"),
}

_PNG = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
_JPG = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAABAAEDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwD3+iiigD//2Q=="
)
ARQUIVOS = {
    "pdf": b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n",
    "png": b64decode(_PNG),
    "jpg": b64decode(_JPG),
}


def renderizar(corpo, cooperado):
    '''Corpo do modelo com os campos substituídos pelos dados do cooperado.'''
    for marcador, (campo, _) in CAMPOS.items():
        corpo = corpo.replace(marcador, str(cooperado[campo]))
    return corpo


class BvappTestCase(StaticLiveServerTestCase):
    '''Navegador, dados de preparação e auxiliares usados por todos os CTs.'''

    def setUp(self):
        # Dados isolados por teste: pasta temporária + semente fixa do Faker.
        self.data_dir = Path(tempfile.mkdtemp(prefix="bvapp_"))
        self.addCleanup(shutil.rmtree, self.data_dir, ignore_errors=True)
        sobrescrita = override_settings(BVAPP_DATA_DIR=str(self.data_dir))
        sobrescrita.enable()
        self.addCleanup(sobrescrita.disable)

        self.fake = Faker("pt_BR")
        self.fake.seed_instance(2026)
        self.dados = {
            "cooperados": [], "modelos": [], "contratos": [], "alertas": [],
            "config": {"antecedencia_dias": 3},
        }
        self._gravar()

        opcoes = webdriver.ChromeOptions()
        if os.environ.get("BVAPP_HEADLESS"):
            opcoes.add_argument("--headless=new")
        self.browser = webdriver.Chrome(options=opcoes)
        self.addCleanup(self.browser.quit)
        self.espera = WebDriverWait(
            self.browser, 5,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    # ---------------------------------------------------------- preparação
    def _gravar(self):
        for nome, conteudo in self.dados.items():
            caminho = self.data_dir / f"{nome}.json"
            caminho.write_text(json.dumps(conteudo, ensure_ascii=False), encoding="utf-8")

    def criar_cooperado(self, nome=None, cpf_cnpj=None, cotas=None):
        '''Cria um cooperado; "" mantém o dado em branco, None gera com Faker.'''
        cooperado = {
            "id": len(self.dados["cooperados"]) + 1,
            "nome": self.fake.name() if nome is None else nome,
            "cpf_cnpj": self.fake.cpf() if cpf_cnpj is None else cpf_cnpj,
            "cotas": self.fake.random_int(1, 100) if cotas is None else cotas,
        }
        self.dados["cooperados"].append(cooperado)
        self._gravar()
        return cooperado

    def criar_modelo(self, titulo="Modelo de Adesão", corpo=CORPO_PADRAO, status=MODELO_ATIVO):
        modelo = {
            "id": len(self.dados["modelos"]) + 1,
            "titulo": titulo, "corpo": corpo, "status": status,
        }
        self.dados["modelos"].append(modelo)
        self._gravar()
        return modelo

    def criar_contrato(self, cooperado, modelo, status=STATUS_PENDENTE, texto=None,
                       data_limite=None, data_geracao="2026-11-20"):
        contrato = {
            "id": len(self.dados["contratos"]) + 1,
            "cooperado_id": cooperado["id"], "modelo_id": modelo["id"],
            "texto": renderizar(modelo["corpo"], cooperado) if texto is None else texto,
            "status": status, "data_geracao": data_geracao,
            "data_limite": data_limite, "versao": 1, "arquivo": None,
        }
        self.dados["contratos"].append(contrato)
        self._gravar()
        return contrato

    def definir_antecedencia(self, dias):
        self.dados["config"]["antecedencia_dias"] = dias
        self._gravar()

    def executar_rotina_diaria(self, hoje=HOJE):
        call_command("verificar_prazos", hoje=hoje.isoformat())

    def criar_arquivo(self, extensao):
        '''Arquivo de exemplo (pdf, jpg ou png) para o envio do contrato assinado.'''
        pasta = self.data_dir / "origem_envios"
        pasta.mkdir(exist_ok=True)
        caminho = pasta / f"contrato_assinado.{extensao}"
        caminho.write_bytes(ARQUIVOS[extensao])
        return str(caminho)

    # ---------------------------------------------------------- navegador
    def abrir(self, rota, **params):
        self.browser.get(self.live_server_url + ROUTES[rota].format(**params))

    def achar_todos(self, chave):
        return self.browser.find_elements(*LOCATORS[chave])

    def achar(self, chave):
        '''Exatamente um elemento; senão, falha com a mensagem do localizador.'''
        encontrados = self.achar_todos(chave)
        self.assertEqual(
            len(encontrados), 1,
            f"Localizador '{chave}' {LOCATORS[chave]}: esperado 1 elemento, "
            f"encontrado {len(encontrados)}.",
        )
        return encontrados[0]

    def esperar_elemento(self, chave):
        self.espera.until(lambda d: d.find_elements(*LOCATORS[chave]))
        return self.achar(chave)

    def esperar_mensagem(self):
        def texto(d):
            el = d.find_elements(*LOCATORS["mensagem"])
            return el[0].text.strip() if el and el[0].text.strip() else False
        return self.espera.until(texto)

    def esperar_texto(self, chave, esperado):
        def confere(d):
            el = d.find_elements(*LOCATORS[chave])
            return bool(el) and el[0].text.strip() == esperado
        self.espera.until(confere)

    def preencher(self, elemento, texto):
        elemento.clear()
        elemento.send_keys(texto)

    def preencher_data(self, elemento, iso):
        '''Define um campo de data via DOM (send_keys depende da localidade).'''
        self.browser.execute_script(
            "arguments[0].value = arguments[1];"
            "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));"
            "arguments[0].dispatchEvent(new Event('change', {bubbles: true}));",
            elemento, iso,
        )

    def selecionar_valor(self, chave, valor):
        lista = Select(self.achar(chave))
        valores = [o.get_dom_attribute("value") for o in lista.options]
        self.assertIn(str(valor), valores, f"Opção de valor {valor} ausente em '{chave}'.")
        lista.select_by_value(str(valor))

    def opcoes_habilitadas(self, chave):
        return [o.text.strip() for o in Select(self.achar(chave)).options if o.is_enabled()]

    # ---------------------------------------------------------- fluxos reutilizados
    def solicitar_geracao(self, cooperado_id, modelo_id, data_limite="2026-12-31"):
        self.abrir("contrato_novo")
        self.selecionar_valor("gerar.cooperado", cooperado_id)
        self.selecionar_valor("gerar.modelo", modelo_id)
        self.preencher_data(self.achar("gerar.data_limite"), data_limite)
        self.achar("gerar.botao").click()

    def editar_modelo(self, modelo_id, novo_corpo):
        self.abrir("modelo_editar", id=modelo_id)
        self.preencher(self.achar("modelo.corpo"), novo_corpo)
        self.achar("salvar").click()
        self.esperar_mensagem()

    def linhas_contratos(self):
        self.achar("lista.tabela_contratos")
        css = By.CSS_SELECTOR
        return [
            {
                "linha": linha,
                "nome": linha.find_element(css, ".nome-cooperado").text.strip(),
                "data": linha.find_element(css, ".data-geracao").text.strip(),
                "status": linha.find_element(css, ".status").text.strip(),
            }
            for linha in self.achar_todos("lista.contratos")
        ]

    def abrir_contrato_pela_lista(self, nome_cooperado):
        self.abrir("contratos")
        for item in self.linhas_contratos():
            if item["nome"] == nome_cooperado:
                item["linha"].find_element(By.CSS_SELECTOR, "a.abrir").click()
                return self.esperar_elemento("contrato.texto_exibido")
        self.fail(f"Contrato de '{nome_cooperado}' ausente na listagem.")

    def esperar_listagem(self, nomes_esperados):
        '''Aguarda a listagem refletir a busca e compara os nomes exibidos.'''
        def confere(d):
            return sorted(i["nome"] for i in self.linhas_contratos()) == sorted(nomes_esperados)
        try:
            self.espera.until(confere)
        except TimeoutException:
            pass
        self.assertCountEqual([i["nome"] for i in self.linhas_contratos()], nomes_esperados)

    def status_alertas(self, cooperado_id, contrato_id):
        '''Status de cada alerta do contrato na página de alertas do cooperado.'''
        self.abrir("alertas", id=cooperado_id)
        self.achar("lista.tabela_alertas")
        css = f'#lista-alertas tr.alerta[data-contrato-id="{contrato_id}"] .status-alerta'
        return [e.text.strip() for e in self.browser.find_elements(By.CSS_SELECTOR, css)]
