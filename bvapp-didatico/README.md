# BVapp — Gestão de Contratos de Adesão

## Apresentação

Este projeto didático da N3 implementa o Submódulo 01 — Gestão de Contratos de Adesão do BVapp. A aplicação usa Python, Django e HTML, com dados do domínio em JSON. Os cenários foram automatizados com Selenium, unittest e Faker.

## Autoria

Responsável: Gabriel Rosas.

## Execução

Use Python 3.10 ou superior e `uv`. Os testes funcionais precisam do Google Chrome.

Na raiz do repositório, execute os comandos abaixo e abra `/modelos/` ou `/contratos/` em `http://127.0.0.1:8000`.

```bash
cd bvapp-didatico
uv sync --locked
uv run python manage.py runserver
```

## Demonstração

Para ter um cooperado disponível na geração, crie `data/cooperados.json` dentro de `bvapp-didatico` com um registro fictício como este.

```json
[
  {
    "id": 1,
    "nome": "Cooperado de Demonstração",
    "cpf_cnpj": "000.000.000-00",
    "cotas": 10
  }
]
```

1. Em `/modelos/novo/`, cadastre um modelo **Ativo** com os campos `{{nome_cooperado}}`, `{{cpf_cnpj}}` e `{{cotas}}` no corpo.
2. Em `/contratos/novo/`, selecione o cooperado e o modelo, informe `15/12/2026` como data limite e gere o contrato. Na listagem, busque pelo nome do cooperado e abra o contrato para editar o texto e conferir a versão.
3. Em `/configuracoes/`, salve 5 dias de antecedência. Com o servidor em execução, rode `uv run python manage.py verificar_prazos --hoje 2026-12-10` em outro terminal, dentro de `bvapp-didatico`.
4. No detalhe do contrato, abra o link dos alertas do cooperado e confirme o status **Ativo**. Volte ao detalhe e envie um PDF, JPG ou PNG. O contrato fica **Assinado** e o alerta fica **Encerrado**.

O comando `verificar_prazos` usa a data atual quando executado sem `--hoje`.

## Testes funcionais

Execute em `bvapp-didatico`. Os testes preparam os próprios dados em uma pasta temporária.

```bash
uv run python manage.py test functional_tests
```

Para rodar com o Chrome sem janela, use o modo headless.

```bash
BVAPP_HEADLESS=1 uv run python manage.py test functional_tests
```

## Cenários

| Cenário | Requisito principal | Arquivo |
|---|---|---|
| CT001 — Manter modelos de contratos | RF06001 | [test_ct001_manter_modelos.py](functional_tests/test_ct001_manter_modelos.py) |
| CT002 — Gerar contrato a partir de modelo | RF06002 | [test_ct002_gerar_contrato.py](functional_tests/test_ct002_gerar_contrato.py) |
| CT003 — Consultar, listar e editar contratos | RF06003 | [test_ct003_consultar_editar_contratos.py](functional_tests/test_ct003_consultar_editar_contratos.py) |
| CT004 — Gerenciar prazo de assinatura e receber contrato assinado | RF06004 | [test_ct004_gerenciar_prazo_assinatura.py](functional_tests/test_ct004_gerenciar_prazo_assinatura.py) |

## Acompanhamento

Consulte o [histórico das rodadas de testes](docs/acompanhamento.md) e a [tabela de pendências](docs/acompanhamento.md#pendências).
