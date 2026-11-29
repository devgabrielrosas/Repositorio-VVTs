'''
CT003 - Consultar, listar e editar contratos

Objetivo: permitir que o usuário consulte e busque contratos gerados, edite
contratos individuais com registro de versão e atualize as cláusulas do modelo base.

Requisitos:
- RF06003

Ator:
- Usuário do sistema

Responsável: Gabriel Rosas.
'''

# [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------
# O ator acessa a listagem de contratos gerados. O sistema exibe, para cada
# contrato, os campos: [RN1]
# - Nome do cooperado
# - Data de geração
# - Status do contrato

# O ator localiza um contrato diretamente na listagem ou usa a busca. [A1]

# Para editar um contrato individual, o ator abre o contrato, altera seu
# texto manualmente e salva.
# O sistema registra a alteração em uma nova versão do contrato. [RN2]

# Ao abrir novamente o contrato editado, o ator encontra o texto atualizado.

# Para editar as cláusulas do modelo base, o ator segue [A2].

# [A1] - BUSCAR CONTRATOS POR COOPERADO
# ---------------------------------------------------------------
# Na listagem, o ator informa um dos critérios de busca:
# - Nome do cooperado
# - CPF/CNPJ do cooperado

# O sistema exibe os contratos vinculados aos cooperados que correspondem
# ao critério informado.

# [A2] - EDITAR CLÁUSULAS DO MODELO BASE
# ---------------------------------------------------------------
# Para alterar as cláusulas do modelo, o ator executa o fluxo [A1] do CT001.
# O sistema grava a alteração no modelo e preserva o texto dos contratos
# gerados e salvos antes da edição. [RN3]

# [RN1] - STATUS DO CONTRATO
# ---------------------------------------------------------------
# O status exibido para cada contrato é um dos seguintes:
# - Pendente de Assinatura
# - Assinado
# - Distratado

# [RN2] - VERSIONAMENTO
# ---------------------------------------------------------------
# Cada edição manual salva de um contrato individual registra uma nova versão.

# [RN3] - EDIÇÃO DO MODELO BASE
# ---------------------------------------------------------------
# A edição do modelo preserva o texto dos contratos já gerados e salvos.
