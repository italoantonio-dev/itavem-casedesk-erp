"""Mascaramento de dados sensíveis antes de persistir ou classificar.

Roda na borda (intake): nenhum texto de chamado é gravado ou enviado a um
modelo sem passar por aqui. Retorna o texto mascarado e a contagem por tipo
(nunca os valores originais).
"""

from __future__ import annotations

import re
from collections import Counter

# Ordem importa: padrões mais específicos/longos primeiro.
_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    # Chave de acesso NF-e/CT-e: 44 dígitos, com ou sem espaços a cada 4.
    ("chave_acesso", re.compile(r"\b(?:\d{4}[ ]?){10}\d{4}\b"), "[CHAVE_ACESSO]"),
    ("cnpj", re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"), "[CNPJ]"),
    ("cpf", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), "[CPF]"),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"), "[EMAIL]"),
    # Telefone BR: (34) 99999-0000, 34 99999-0000, +55 34 99999-0000.
    (
        "telefone",
        re.compile(r"(?:\+55[ ]?)?(?:\(\d{2}\)[ ]?|\b\d{2}[ ])?9\d{4}-\d{4}\b"),
        "[TELEFONE]",
    ),
    # Valores monetários: R$ 1.234,56
    ("valor", re.compile(r"R\$\s?\d{1,3}(?:\.\d{3})*(?:,\d{2})?"), "[VALOR]"),
    # CPF/CNPJ só dígitos (11 ou 14), sem formatação.
    ("documento", re.compile(r"\b\d{14}\b|\b\d{11}\b"), "[DOCUMENTO]"),
]


def mask_text(text: str) -> tuple[str, dict[str, int]]:
    """Mascara dados sensíveis. Retorna (texto_mascarado, contagem_por_tipo)."""
    counts: Counter[str] = Counter()
    masked = text or ""
    for kind, pattern, placeholder in _PATTERNS:
        masked, n = pattern.subn(placeholder, masked)
        if n:
            counts[kind] += n
    return masked, dict(counts)
