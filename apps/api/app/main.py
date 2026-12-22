"""ITAVEM CaseDesk ERP — API (scaffold).

Fluxo: webhook do canal (EasyChat/WhatsApp, via adapter genérico) → mascaramento
→ classificação por regras (LLM opcional, desligado) → caso investigável →
aprovação humana → resposta enfileirada (simulada neste scaffold, nada é enviado).

Nenhuma integração real, nenhuma chave, nenhum dado real: só sintético.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, Field

from .classifier import classify
from .evaluation import evaluate
from .investigation import investigation_for
from .llm import get_llm_provider
from .masking import mask_text
from .store import Store


class Attachment(BaseModel):
    type: str = "file"
    name: str | None = None
    # URL de mídia do canal NÃO é baixada neste scaffold; só o metadado fica.
    url: str | None = None


class Sender(BaseModel):
    id: str = ""
    name: str | None = None


class WebhookPayload(BaseModel):
    """Payload canônico do adapter. O formato real do EasyChat ainda precisa
    ser confirmado com a documentação/conta — ver docs/easychat-adapter.md."""

    event: str = "message.received"
    message_id: str = Field(..., min_length=1)
    conversation_id: str = Field(..., min_length=1)
    channel: str = "easychat"
    sender: Sender = Sender()
    text: str = ""
    attachments: list[Attachment] = []
    timestamp: str | None = None


class ApprovePayload(BaseModel):
    approved_by: str = Field(..., min_length=1)
    draft_reply: str | None = None  # se o analista editou o rascunho


def _summary(masked_text: str, category: str, confidence: float) -> str:
    first = " ".join(masked_text.split())[:240]
    return f"[{category} · confiança {confidence:.0%}] {first}"


def _apply_classification(store: Store, case_id: int) -> dict:
    """(Re)classifica o caso a partir de todas as mensagens mascaradas."""
    text = store.case_masked_text(case_id)
    result = classify(text)
    llm = get_llm_provider()
    if llm.enabled:  # nunca neste scaffold; interface pronta para a fase de IA
        llm.refine_classification(text, {"category": result.category})
    template = investigation_for(result.category)
    return store.update_case_classification(
        case_id,
        status="aguardando_aprovacao",
        category=result.category,
        confidence=result.confidence,
        priority=result.priority,
        rationale=result.rationale,
        needs_more_info=int(result.needs_more_info),
        summary=_summary(text, result.category, result.confidence),
        draft_reply=template["draft"],
        missing_question=template["missing_question"],
        hypotheses_json=json.dumps(template["hypotheses"], ensure_ascii=False),
        checklist_json=json.dumps(template["checklist"], ensure_ascii=False),
    )


def create_app(db_path: str | Path | None = None) -> FastAPI:
    app = FastAPI(
        title="ITAVEM CaseDesk ERP",
        version="0.1.0",
        description="Investigação de casos para suporte ERP. Scaffold com dados sintéticos; "
                    "sem integração real, sem LLM conectado, sem envio de mensagens.",
    )
    store = Store(db_path or os.environ.get("CASEDESK_DB_PATH", "casedesk.db"))
    app.state.store = store

    @app.get("/health")
    def health() -> dict:
        return {
            "status": "ok",
            "service": "itavem-casedesk-erp",
            "version": "0.1.0",
            "llm_provider": get_llm_provider().name,
            "webhook_signature_required": bool(os.environ.get("CASEDESK_WEBHOOK_SECRET")),
            "outbound_sending": "simulated_only",
        }

    @app.post("/webhooks/easychat")
    async def easychat_webhook(
        request: Request,
        x_casedesk_signature: str | None = Header(default=None),
    ) -> dict:
        raw = await request.body()
        secret = os.environ.get("CASEDESK_WEBHOOK_SECRET", "")
        if secret:
            expected = "sha256=" + hmac.new(
                secret.encode(), raw, hashlib.sha256
            ).hexdigest()
            if not x_casedesk_signature or not hmac.compare_digest(
                expected, x_casedesk_signature
            ):
                raise HTTPException(status_code=401, detail="assinatura inválida")
        try:
            payload = WebhookPayload.model_validate_json(raw)
        except Exception as exc:  # payload fora do formato canônico do adapter
            raise HTTPException(status_code=422, detail=f"payload inválido: {exc}") from exc

        # Idempotência: mesma mensagem nunca cria caso/mensagem duplicados.
        existing_case_id = store.message_exists(payload.message_id)
        if existing_case_id is not None:
            return {"duplicate": True, "case": store.get_case(existing_case_id)}

        masked_text, mask_counts = mask_text(payload.text)
        attachments = [a.model_dump() for a in payload.attachments]

        # Agrupamento: mensagens da mesma conversa caem no mesmo caso aberto.
        case = store.find_open_case(payload.conversation_id)
        created = False
        if case is None:
            case = store.create_case(
                conversation_id=payload.conversation_id,
                channel=payload.channel,
                status="novo",
                category="fiscal",  # provisório até classificar abaixo
                confidence=0.0,
                priority="baixa",
                rationale="",
                needs_more_info=1,
                summary="",
                draft_reply="",
                missing_question="",
                hypotheses_json="[]",
                checklist_json="[]",
            )
            created = True

        store.add_message(
            case_id=case["id"],
            message_id=payload.message_id,
            sender_id=payload.sender.id,
            masked_text=masked_text,
            mask_counts=mask_counts,
            attachments=attachments,
        )
        case = _apply_classification(store, case["id"])
        store.audit(case["id"], "message_received", "webhook",
                    {"message_id": payload.message_id, "mask_counts": mask_counts,
                     "case_created": created})
        return {"duplicate": False, "case_created": created, "case": case}

    @app.get("/cases")
    def list_cases(status: str | None = None, category: str | None = None) -> dict:
        cases = store.list_cases(status=status, category=category)
        return {"total": len(cases), "cases": cases}

    @app.get("/cases/{case_id}")
    def get_case(case_id: int) -> dict:
        case = store.get_case(case_id)
        if case is None:
            raise HTTPException(status_code=404, detail="caso não encontrado")
        return case

    @app.post("/cases/{case_id}/approve")
    def approve_case(case_id: int, payload: ApprovePayload) -> dict:
        """Registra a aprovação humana e enfileira a resposta como SIMULADA.

        Nada é enviado ao canal neste scaffold — o envio real só entra na fase
        de piloto, atrás do adapter e com autorização explícita.
        """
        case = store.get_case(case_id)
        if case is None:
            raise HTTPException(status_code=404, detail="caso não encontrado")
        if case["status"] == "aprovado":
            return {"case": case, "sent": False, "already_approved": True}
        body = payload.draft_reply if payload.draft_reply is not None else case["draft_reply"]
        if payload.draft_reply is not None:
            store.update_case_classification(case_id, draft_reply=body)
        case = store.update_case_classification(case_id, status="aprovado")
        outbox = store.queue_outbox(case_id, case["channel"], case["conversation_id"], body)
        store.audit(case_id, "approved", payload.approved_by,
                    {"outbox_id": outbox["id"], "outbox_status": outbox["status"]})
        return {"case": case, "sent": False, "outbox": outbox}

    @app.get("/metrics")
    def metrics() -> dict:
        return {"cases": store.counts(), "classifier_evaluation": evaluate()}

    return app


app = create_app()
