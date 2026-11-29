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

# [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------
# Durante a geração de um contrato, o ator informa o campo:
# - Data Limite para Assinatura

# O sistema registra a data limite no contrato gerado.

# A antecedência do alerta é configurada em dias. [RN1]

# Na rotina diária em segundo plano, o sistema verifica todos os contratos
# com status Pendente de Assinatura. Quando os dias restantes até a data
# limite coincidem com a antecedência configurada, o sistema envia um alerta
# ao cooperado vinculado ao contrato. [RN1] [A1]

# O ator abre a página de detalhes do contrato e envia o arquivo assinado
# em um dos formatos aceitos. [RN2]

# Após o envio bem-sucedido, o sistema muda o status do contrato para
# Assinado e encerra o alerta desse contrato assim que o status muda. [RN3]

# [A1] - ANTECEDÊNCIA DO ALERTA AINDA NÃO ATINGIDA
# ---------------------------------------------------------------
# Na verificação diária, faltam mais dias para a data limite de um contrato
# pendente do que a antecedência configurada.

# O sistema não envia o alerta para esse contrato nessa execução. [RN1]

# [RN1] - ANTECEDÊNCIA DO ALERTA
# ---------------------------------------------------------------
# A quantidade de dias de antecedência do alerta é configurável. O alerta
# é enviado quando faltam exatamente os dias configurados para a data limite
# de um contrato que continua com status Pendente de Assinatura.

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
