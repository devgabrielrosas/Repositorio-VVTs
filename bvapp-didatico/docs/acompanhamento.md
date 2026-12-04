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

# Quinta Rodada de Testes:

Ran 21 tests in 17.835s

FAILED (errors=2, skipped=4)
Destroying test database for alias 'default'...

O Selenium perdeu a referência a elementos durante a busca do CT003 por CPF/CNPJ e durante a leitura do status após o envio de PDF no CT004.

## Reexecução da suíte completa

Ran 21 tests in 18.107s

OK (skipped=4)
Destroying test database for alias 'default'...

## CT004 — Vermelho

Ran 7 tests in 7.971s

FAILED (failures=1, errors=7, skipped=1)
Destroying test database for alias 'default'...

A tela de configuração e o comando `verificar_prazos` ainda não existem, e o detalhe do contrato não exibe a data limite.

## CT004 — Verde

Ran 7 tests in 6.024s

OK (skipped=1)
Destroying test database for alias 'default'...

Os seis testes ativos passaram, incluindo o envio de PDF, JPG e PNG.

# Sexta Rodada de Testes:

Ran 21 tests in 16.776s

FAILED (errors=1, skipped=4)
Destroying test database for alias 'default'...

Ocorreu `StaleElementReferenceException` na busca por CPF/CNPJ do CT003.

## Segunda execução da suíte

Ran 21 tests in 18.648s

FAILED (errors=1, skipped=4)
Destroying test database for alias 'default'...

Ocorreu `StaleElementReferenceException` na leitura do status após o envio de JPG no CT004.

## Terceira execução da suíte

Ran 21 tests in 18.631s

OK (skipped=4)
Destroying test database for alias 'default'...

Os 17 testes ativos passaram. O roteiro do README também foi executado em um servidor local, do cadastro do modelo ao encerramento do alerta após o envio do contrato assinado.

## Pendências

| Cenário | Pendência | Dúvida para os stakeholders |
|---|---|---|
| CT001 (A3) | Resultado da exclusão de modelo sem contrato vinculado. | [RF06001 — Modelos](duvidas_stakeholders.md#rf06001--modelos) |
| CT003 (A1) | Busca parcial, busca por documento sem máscara e apresentação dos resultados vazios. | [RF06003 — Consulta e edição](duvidas_stakeholders.md#rf06003--consulta-e-edição) |
| CT003 | Relação entre contratos ativos e inativos e os status do contrato. | [RF06003 — Consulta e edição](duvidas_stakeholders.md#rf06003--consulta-e-edição) |
| CT004 (RN2) | Comportamento esperado se o envio falhar ou o arquivo tiver formato não aceito. | [RF06004 — Assinatura](duvidas_stakeholders.md#rf06004--assinatura) |
