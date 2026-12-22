"""Hipóteses, checklist, pergunta faltante e rascunho genéricos por categoria.

São modelos de partida para o analista — não diagnóstico. Todo teste sugerido
é somente leitura (catálogo fixo), nunca escrita no ERP.
"""

from __future__ import annotations

TEMPLATES: dict[str, dict] = {
    "fiscal": {
        "hypotheses": [
            {"title": "Divergência de cadastro fiscal do destinatário/produto",
             "test_readonly": "Conferir campos fiscais do cadastro envolvido (somente leitura)."},
            {"title": "Parametrização da operação (regra fiscal/TOP)",
             "test_readonly": "Revisar a regra da operação usada na emissão (somente leitura)."},
            {"title": "Rejeição da SEFAZ por dado do documento",
             "test_readonly": "Ler o código/motivo de rejeição retornado e o XML (somente leitura)."},
        ],
        "checklist": [
            "Confirmar código e motivo da rejeição/erro",
            "Conferir cadastro fiscal dos envolvidos",
            "Conferir parametrização da operação",
            "Verificar se ocorre com todos os documentos ou só neste",
        ],
        "missing_question": "Acontece com todas as notas ou só com esta? Consegue mandar o print do erro e o XML?",
        "draft": "Recebido. Já estou verificando a emissão e o retorno da SEFAZ. "
                 "Para adiantar: acontece com todas as notas ou só com esta?",
    },
    "financeiro": {
        "hypotheses": [
            {"title": "Título com dado divergente (valor/vencimento) entre sistemas",
             "test_readonly": "Comparar título no financeiro com o documento de origem (somente leitura)."},
            {"title": "Baixa/conciliação pendente ou duplicada",
             "test_readonly": "Consultar histórico de baixas do título (somente leitura)."},
            {"title": "Parametrização de conta/forma de pagamento",
             "test_readonly": "Revisar conta e forma de pagamento do lançamento (somente leitura)."},
        ],
        "checklist": [
            "Identificar o título/lançamento exato",
            "Comparar valor e vencimento com a origem",
            "Verificar baixas e conciliações existentes",
            "Não alterar vencimento sem validar a origem",
        ],
        "missing_question": "Qual o número do título e o valor/vencimento que aparece aí?",
        "draft": "Recebido. Vou conferir o título no financeiro. "
                 "Me confirma o número do título e o valor que aparece para você?",
    },
    "estoque": {
        "hypotheses": [
            {"title": "Movimentação não lançada ou lançada em local errado",
             "test_readonly": "Consultar extrato de movimentações do produto (somente leitura)."},
            {"title": "Saldo reservado/bloqueado por outro processo",
             "test_readonly": "Verificar reservas e bloqueios do item (somente leitura)."},
            {"title": "Divergência de unidade/lote no cadastro do produto",
             "test_readonly": "Conferir unidade e controle de lote do produto (somente leitura)."},
        ],
        "checklist": [
            "Identificar produto, local e lote",
            "Consultar extrato de movimentações",
            "Verificar reservas/bloqueios",
            "Comparar saldo físico informado x saldo do sistema",
        ],
        "missing_question": "Qual o produto (código), o local de estoque e o saldo que você esperava?",
        "draft": "Recebido. Vou olhar o extrato de movimentações desse produto. "
                 "Me passa o código do produto e o local de estoque?",
    },
    "cadastro_acesso": {
        "hypotheses": [
            {"title": "Perfil/permissão sem a função necessária",
             "test_readonly": "Consultar permissões do perfil do usuário (somente leitura)."},
            {"title": "Cadastro incompleto ou dado inválido",
             "test_readonly": "Revisar campos obrigatórios do cadastro (somente leitura)."},
            {"title": "Usuário bloqueado/inativo",
             "test_readonly": "Verificar situação do usuário (somente leitura)."},
        ],
        "checklist": [
            "Identificar usuário e tela/função desejada",
            "Consultar perfil e permissões atuais",
            "Verificar situação do usuário/cadastro",
            "Registrar quem autorizou a liberação, se houver",
        ],
        "missing_question": "Qual o usuário, a tela que ele precisa acessar e a mensagem exata que aparece?",
        "draft": "Recebido. Vou verificar o acesso desse usuário. "
                 "Me confirma o login, a tela e a mensagem que aparece?",
    },
    "integracao": {
        "hypotheses": [
            {"title": "Falha na fila/sincronização entre sistemas",
             "test_readonly": "Consultar fila e último erro de integração (somente leitura)."},
            {"title": "Dado rejeitado pelo sistema de destino",
             "test_readonly": "Ler a resposta de erro do destino (somente leitura)."},
            {"title": "Credencial/endpoint expirado ou alterado",
             "test_readonly": "Verificar validade da credencial e endpoint configurado (sem expor segredo)."},
        ],
        "checklist": [
            "Identificar o fluxo e o registro que falhou",
            "Ler o erro retornado pelo destino",
            "Verificar fila e reprocessamentos",
            "Confirmar desde quando parou de sincronizar",
        ],
        "missing_question": "Desde quando parou? Qual registro (pedido/produto) você esperava ver do outro lado?",
        "draft": "Recebido. Vou verificar a fila de integração e o último erro. "
                 "Desde quando você notou que parou de sincronizar?",
    },
}

_FALLBACK = {
    "hypotheses": [{"title": "Contexto insuficiente para hipótese",
                    "test_readonly": "Coletar tela, erro exato e desde quando ocorre."}],
    "checklist": ["Coletar tela e mensagem de erro exata", "Confirmar impacto e urgência"],
    "missing_question": "Consegue mandar um print do erro e dizer em qual tela acontece?",
    "draft": "Recebido. Para eu investigar certo: consegue mandar um print do erro "
             "e dizer em qual tela acontece?",
}


def investigation_for(category: str) -> dict:
    return TEMPLATES.get(category, _FALLBACK)
