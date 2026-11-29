# Requisitos e rastreabilidade

Projeto BVapp, Submódulo 01 — Gestão de Contratos de Adesão. Os requisitos estão em `contexto_requisitos.md`.

| Requisito | Comportamento | Cobertura |
|---|---|---|
| RF06001 | Cadastrar e consultar modelos. | CT001, FP |
| RF06001 | Impedir a exclusão quando houver contrato vinculado. | CT001, A2 |
| RF06002 | Gerar contrato com modelo ativo e dados do cooperado cadastrado. | CT002, FP e A2 |
| RF06002 | Bloquear a geração e identificar os dados exigidos que estiverem em branco. | CT002, A1 |
| RF06003 | Listar e buscar contratos por cooperado. | CT003, FP e A1 |
| RF06003 | Editar as cláusulas do modelo e preservar o texto dos contratos já salvos. | CT001, A1 e CT003, A2 |
| RF06003 | Registrar uma nova versão ao salvar a edição de um contrato. | CT003, FP |
| RF06004 | Definir a data limite, verificar os pendentes diariamente e alertar o cooperado na antecedência configurada. | CT004, FP e A1 |
| RF06004 | Receber o arquivo assinado, mudar o contrato para Assinado e encerrar o alerta. | CT004, FP e RN2–RN3 |

O resultado da exclusão sem vínculo, descrita no CT001 (A3), está nas [dúvidas para os stakeholders](duvidas_stakeholders.md).
