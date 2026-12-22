"""Classificador determinístico por regras (sem LLM, sem rede).

Cinco categorias de suporte ERP. Cada regra tem peso; a confiança deriva da
margem entre a melhor categoria e a segunda, e da quantidade de evidência.
Confiança baixa não chuta: o caso nasce pedindo o dado que falta.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

CATEGORIES = ("fiscal", "financeiro", "estoque", "cadastro_acesso", "integracao")

# termo normalizado (sem acento, minúsculo) -> peso
RULES: dict[str, dict[str, int]] = {
    "fiscal": {
        "nota fiscal": 3, "nfe": 3, "nf-e": 3, "cte": 3, "emite nota": 3,
        "emitir nota": 3, "rejeicao": 3, "sefaz": 3, "danfe": 3, "icms": 2,
        "cfop": 2, "tribut": 2, "imposto": 2, "fiscal": 2, "xml da nota": 2,
        "cancelar nota": 3, "inutiliz": 2, "sped": 2, "mdfe": 3,
    },
    "financeiro": {
        "boleto": 3, "contas a pagar": 3, "contas a receber": 3, "fluxo de caixa": 3,
        "conciliacao": 3, "baixa do titulo": 3, "titulo vencido": 2, "pagamento": 2,
        "recebimento": 2, "banco": 1, "dda": 3, "remessa": 2, "retorno bancario": 3,
        "juros": 1, "desconto financeiro": 2, "caixa": 1, "financeiro": 2,
    },
    "estoque": {
        "estoque": 3, "saldo do produto": 3, "inventario": 3, "entrada de mercadoria": 2,
        "saida de mercadoria": 2, "almoxarifado": 3, "custo medio": 3, "lote": 2,
        "validade do produto": 2, "produto sem saldo": 3, "movimentacao de estoque": 3,
        "reserva de estoque": 2, "enderecamento": 2,
    },
    "cadastro_acesso": {
        "cadastro": 2, "cadastrar": 2, "permissao": 3, "acesso negado": 3,
        "sem acesso": 3, "senha": 2, "usuario": 1, "login": 2, "perfil de acesso": 3,
        "liberar acesso": 3, "novo funcionario": 2, "dados do cliente": 1,
        "alterar cadastro": 3, "bloqueado": 1,
    },
    "integracao": {
        "integracao": 3, "api": 2, "webhook": 3, "sincroniz": 3, "importacao": 2,
        "exportacao": 2, "arquivo de retorno": 2, "sistema externo": 2,
        "ecommerce": 3, "marketplace": 3, "nao integrou": 3, "fila de integracao": 3,
        "json": 1, "endpoint": 2,
    },
}

URGENCY_TERMS = {
    "urgente": 3, "parado": 3, "ninguem consegue": 3, "todos parados": 3,
    "hoje": 1, "agora": 1, "cliente esperando": 2, "fechamento": 2,
}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", (text or "").lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text)


@dataclass
class Classification:
    category: str
    confidence: float  # 0..1
    priority: str  # baixa | media | alta | critica
    matched_terms: list[str] = field(default_factory=list)
    scores: dict[str, int] = field(default_factory=dict)
    needs_more_info: bool = False

    @property
    def rationale(self) -> str:
        if not self.matched_terms:
            return "Nenhum termo conhecido encontrado; classificação provisória."
        return "Termos detectados: " + ", ".join(self.matched_terms) + "."


def classify(text: str) -> Classification:
    normalized = normalize(text)
    scores: dict[str, int] = {}
    matched: dict[str, list[str]] = {}
    for category, terms in RULES.items():
        score = 0
        hits: list[str] = []
        for term, weight in terms.items():
            if term in normalized:
                score += weight
                hits.append(term)
        scores[category] = score
        matched[category] = hits

    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    best_category, best_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0

    if best_score == 0:
        confidence = 0.30
        needs_more_info = True
    else:
        margin = (best_score - second_score) / best_score
        evidence = min(best_score / 6.0, 1.0)
        confidence = round(0.45 + 0.35 * margin + 0.20 * evidence, 2)
        confidence = min(confidence, 0.97)
        needs_more_info = confidence < 0.60

    urgency = sum(w for term, w in URGENCY_TERMS.items() if term in normalized)
    if urgency >= 5:
        priority = "critica"
    elif urgency >= 3:
        priority = "alta"
    elif urgency >= 1:
        priority = "media"
    else:
        priority = "baixa"

    return Classification(
        category=best_category,
        confidence=confidence,
        priority=priority,
        matched_terms=matched[best_category],
        scores=scores,
        needs_more_info=needs_more_info,
    )
