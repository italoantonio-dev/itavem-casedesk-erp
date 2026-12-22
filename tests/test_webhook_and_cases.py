from conftest import webhook_payload


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["llm_provider"] == "disabled"
    assert body["outbound_sending"] == "simulated_only"


def test_webhook_creates_classified_case_with_masking(client):
    response = client.post(
        "/webhooks/easychat",
        json=webhook_payload(text="não emite nota pro CPF 123.456.789-09, valor R$ 500,00"),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["duplicate"] is False
    assert body["case_created"] is True
    case = body["case"]
    assert case["category"] == "fiscal"
    assert case["status"] == "aguardando_aprovacao"
    assert case["hypotheses"] and case["checklist"] and case["draft_reply"]
    stored_text = case["messages"][0]["masked_text"]
    assert "123.456.789-09" not in stored_text
    assert "500,00" not in stored_text


def test_webhook_is_idempotent_by_message_id(client):
    first = client.post("/webhooks/easychat", json=webhook_payload()).json()
    second = client.post("/webhooks/easychat", json=webhook_payload()).json()
    assert second["duplicate"] is True
    assert second["case"]["id"] == first["case"]["id"]
    assert client.get("/cases").json()["total"] == 1


def test_messages_from_same_conversation_group_into_one_case(client):
    client.post("/webhooks/easychat", json=webhook_payload(message_id="msg-1"))
    response = client.post(
        "/webhooks/easychat",
        json=webhook_payload(message_id="msg-2", text="é urgente, cliente esperando"),
    )
    body = response.json()
    assert body["case_created"] is False
    assert len(body["case"]["messages"]) == 2
    assert client.get("/cases").json()["total"] == 1


def test_different_conversations_create_different_cases(client):
    client.post("/webhooks/easychat", json=webhook_payload())
    client.post(
        "/webhooks/easychat",
        json=webhook_payload(message_id="msg-9", conversation_id="conv-2",
                             text="o boleto venceu"),
    )
    assert client.get("/cases").json()["total"] == 2


def test_approve_registers_and_queues_simulated_reply_without_sending(client):
    case = client.post("/webhooks/easychat", json=webhook_payload()).json()["case"]
    response = client.post(
        f"/cases/{case['id']}/approve",
        json={"approved_by": "analista-sintetico", "draft_reply": "Resposta revisada."},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["sent"] is False
    assert body["case"]["status"] == "aprovado"
    assert body["case"]["draft_reply"] == "Resposta revisada."
    assert body["outbox"]["status"] == "queued_simulated"
    assert body["outbox"]["body"] == "Resposta revisada."
    # Aprovar de novo não duplica envio simulado.
    again = client.post(f"/cases/{case['id']}/approve",
                        json={"approved_by": "analista-sintetico"}).json()
    assert again["already_approved"] is True
    assert again["sent"] is False


def test_get_missing_case_is_404(client):
    assert client.get("/cases/9999").status_code == 404


def test_metrics_reports_synthetic_evaluation(client):
    body = client.get("/metrics").json()
    evaluation = body["classifier_evaluation"]
    assert evaluation["total"] == 30
    assert evaluation["correct"] + len(evaluation["errors"]) == 30
    assert 0.8 <= evaluation["accuracy"] <= 1.0
    assert set(evaluation["per_category"]) == {
        "fiscal", "financeiro", "estoque", "cadastro_acesso", "integracao"
    }
