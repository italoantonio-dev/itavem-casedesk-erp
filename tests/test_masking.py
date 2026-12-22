from app.masking import mask_text


def test_masks_cpf_cnpj_email_phone_value_and_access_key():
    text = (
        "meu CPF 123.456.789-09, CNPJ 12.345.678/0001-90, email a@b.com.br, "
        "telefone (34) 99999-0000, valor R$ 1.234,56 e chave "
        "1234 5678 9012 3456 7890 1234 5678 9012 3456 7890 1234"
    )
    masked, counts = mask_text(text)
    for raw in ("123.456.789-09", "12.345.678/0001-90", "a@b.com.br",
                "99999-0000", "1.234,56", "1234 5678"):
        assert raw not in masked
    assert counts["cpf"] == 1
    assert counts["cnpj"] == 1
    assert counts["email"] == 1
    assert counts["telefone"] == 1
    assert counts["valor"] == 1
    assert counts["chave_acesso"] == 1


def test_masking_keeps_normal_text():
    masked, counts = mask_text("não emite nota, dá rejeição")
    assert masked == "não emite nota, dá rejeição"
    assert counts == {}
