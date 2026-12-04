# Primeira Rodada de Testes:
Ran 21 tests in 16.177s

FAILED (failures=16, errors=7, skipped=4)
Destroying test database for alias 'default'...

# Segunda Rodada de Testes:

Ran 21 tests in 10.792s

FAILED (failures=14, errors=6, skipped=4)
Destroying test database for alias 'default'...

## CT001 — Vermelho

Ran 4 tests in 7.232s

FAILED (failures=2, errors=1, skipped=1)
Destroying test database for alias 'default'...

As páginas de cadastro e detalhe de modelo e de detalhe de contrato não existem.

## CT001 — Verde

Ran 4 tests in 3.173s

OK (skipped=1)
Destroying test database for alias 'default'...

Os três testes ativos passaram. A exclusão sem contrato vinculado segue marcada como pendência.


# Terceira Rodada de Testes:

Ran 21 tests in 18.300s

FAILED (failures=3, errors=10, skipped=4)
Destroying test database for alias 'default'...

## CT002 — Vermelho

Ran 4 tests in 2.318s

FAILED (failures=7)
Destroying test database for alias 'default'...

A tela de geração ainda não estava disponível. A contagem de falhas inclui os subtestes.

## CT002 — Verde

Ran 4 tests in 4.990s

OK
Destroying test database for alias 'default'...

# Quarta Rodada de Testes:

Ran 21 tests in 23.807s

FAILED (failures=1, errors=7, skipped=4)
Destroying test database for alias 'default'...

## CT003 — Vermelho

Ran 6 tests in 2.758s

FAILED (failures=2, errors=3, skipped=2)
Destroying test database for alias 'default'...

A listagem ainda não exibe nome do cooperado, data de geração e status, e o campo de busca está ausente.

## CT003 — Verde

Ran 6 tests in 5.157s

OK (skipped=2)
Destroying test database for alias 'default'...

Os quatro testes ativos passaram na reexecução. Na primeira execução após a implementação, o Selenium perdeu a referência a uma linha durante a navegação da busca por CPF/CNPJ.

## Pendências

- CT001 (A3) — O resultado da exclusão de modelo sem contrato vinculado aguarda [esclarecimento dos stakeholders](duvidas_stakeholders.md#rf06001--modelos).
- CT003 (A1) — A busca parcial, a busca por documento sem máscara e a apresentação dos resultados vazios aguardam [esclarecimento dos stakeholders](duvidas_stakeholders.md#rf06003--consulta-e-edição).
- CT003 — A relação entre contratos ativos e inativos e os status do contrato aguarda [esclarecimento dos stakeholders](duvidas_stakeholders.md#rf06003--consulta-e-edição).
