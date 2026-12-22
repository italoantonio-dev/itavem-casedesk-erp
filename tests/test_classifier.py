import pytest

from app.classifier import classify


@pytest.mark.parametrize(
    "text,expected",
    [
        ("não emite nota, dá rejeição da SEFAZ", "fiscal"),
        ("o boleto venceu e não consigo baixar o título", "financeiro"),
        ("saldo do produto no estoque não bate", "estoque"),
        ("usuário sem acesso, dá acesso negado na tela", "cadastro_acesso"),
        ("pedidos do ecommerce pararam de sincronizar, integração caiu", "integracao"),
    ],
)
def test_classifies_five_categories(text, expected):
    result = classify(text)
    assert result.category == expected
    assert 0 < result.confidence <= 0.97
    assert result.matched_terms


def test_unknown_text_asks_for_more_info():
    result = classify("oi, tudo bem?")
    assert result.needs_more_info is True
    assert result.confidence < 0.60


def test_urgency_raises_priority():
    result = classify("urgente, está tudo parado, ninguém consegue emitir nota")
    assert result.priority in ("alta", "critica")
