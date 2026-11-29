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

# [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------
# O ator acessa o cadastro de modelos. O sistema apresenta os campos:
# - Título
# - Corpo do contrato
# - Status

# O ator preenche os dados do modelo e inclui no corpo do contrato os campos:
# - Nome do Cooperado
# - CPF/CNPJ
# - Cotas

# O ator salva o modelo. O sistema registra o cadastro. [RN1]

# O ator acessa a consulta de modelos e abre o modelo cadastrado. O sistema
# exibe os dados conforme foram salvos.

# A partir da consulta, o ator pode editar as cláusulas do modelo [A1] ou
# solicitar sua exclusão [A2] [A3].

# [A1] - EDITAR CLÁUSULAS DO MODELO
# ---------------------------------------------------------------
# Se houver contratos gerados e salvos a partir do modelo, o ator consulta
# seus textos antes da edição.

# O ator abre o modelo, altera uma cláusula no corpo do contrato e salva.

# O sistema grava a alteração. Ao reabrir o modelo, o ator encontra a
# cláusula atualizada. Os contratos consultados mantêm o texto anterior. [RN2]

# [A2] - SOLICITAR EXCLUSÃO COM CONTRATO VINCULADO
# ---------------------------------------------------------------
# O ator abre um modelo vinculado a pelo menos um contrato gerado e solicita
# sua exclusão.

# O sistema impede a exclusão. O modelo continua disponível para consulta. [RN3]

# [A3] - SOLICITAR EXCLUSÃO SEM CONTRATO VINCULADO
# ---------------------------------------------------------------
# O ator abre um modelo sem contratos vinculados e solicita sua exclusão.
# O resultado dessa operação está pendente de esclarecimento com os stakeholders.

# [RN1] - CADASTRO DO MODELO
# ---------------------------------------------------------------
# O modelo é cadastrado com os dados e campos do corpo indicados no [FP].

# [RN2] - PRESERVAÇÃO DOS CONTRATOS GERADOS
# ---------------------------------------------------------------
# A edição do modelo preserva o texto dos contratos já gerados e salvos.

# [RN3] - EXCLUSÃO DO MODELO
# ---------------------------------------------------------------
# Basta um contrato gerado vinculado ao modelo para impedir sua exclusão.
