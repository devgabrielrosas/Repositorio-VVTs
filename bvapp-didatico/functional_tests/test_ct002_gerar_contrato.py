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

# [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------
# O ator acessa a geração de contratos e seleciona: [RN1] [A2]
# - Cooperado cadastrado
# - Modelo de contrato ativo

# O ator solicita a geração do contrato. O sistema verifica se o cadastro do
# cooperado contém os dados exigidos pelo modelo. [A1]

# O sistema gera o contrato e preenche com os dados do cooperado selecionado
# os seguintes campos do modelo:
# - Nome do Cooperado
# - CPF/CNPJ
# - Cotas

# Ao abrir o contrato gerado, o ator encontra os dados do cadastro nos campos
# correspondentes do texto.

# [A1] - DADOS EXIGIDOS EM BRANCO
# ---------------------------------------------------------------
# O ator solicita a geração com um cooperado que tem um ou mais dados
# exigidos pelo modelo em branco no cadastro.

# O sistema bloqueia a geração e exibe um alerta que identifica cada dado
# exigido que está em branco. [RN2]

# [A2] - MODELO FORA DO STATUS ATIVO
# ---------------------------------------------------------------
# Ao iniciar a geração, o ator procura um modelo fora do status ativo.
# O sistema impede o uso desse modelo para gerar o contrato. [RN1]

# [RN1] - SELEÇÃO DO COOPERADO E DO MODELO
# ---------------------------------------------------------------
# A geração exige um cooperado cadastrado e um modelo ativo.

# [RN2] - DADOS EXIGIDOS PELO MODELO
# ---------------------------------------------------------------
# O sistema usa os dados salvos no cadastro do cooperado. Se faltar algum
# dado exigido, bloqueia a geração e identifica os dados ausentes no alerta.
