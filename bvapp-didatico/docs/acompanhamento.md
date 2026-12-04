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

## Pendências

- CT001 (A3) — O resultado da exclusão de modelo sem contrato vinculado aguarda [esclarecimento dos stakeholders](duvidas_stakeholders.md#rf06001--modelos).
