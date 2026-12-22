"""Interface de provedor LLM — desligada por padrão.

O scaffold NÃO chama nenhum modelo externo e não lê chave alguma. Quando a
fase de IA real chegar (ver docs/roadmap.md), um provedor concreto entra aqui
atrás desta interface, sempre recebendo texto já mascarado, com teto de custo
por caso e saída estruturada validada. Até lá, só o classificador por regras.
"""

from __future__ import annotations

import os
from typing import Protocol


class LLMProvider(Protocol):
    name: str
    enabled: bool

    def refine_classification(self, masked_text: str, rule_result: dict) -> dict | None:
        """Retorna refinamento opcional ou None. Nunca deve enviar dado sem máscara."""
        ...


class DisabledLLMProvider:
    name = "disabled"
    enabled = False

    def refine_classification(self, masked_text: str, rule_result: dict) -> dict | None:
        return None


def get_llm_provider() -> LLMProvider:
    # Qualquer valor diferente de "disabled" ainda não tem implementação neste
    # scaffold: cai para desligado em vez de tentar rede/chave silenciosamente.
    _ = os.environ.get("CASEDESK_LLM_PROVIDER", "disabled")
    return DisabledLLMProvider()
