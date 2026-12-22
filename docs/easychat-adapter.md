# Adapter de canal (EasyChat) — contrato genérico

> ⚠️ **A confirmar:** ainda não foi identificado qual EasyChat será usado nem
> lida a documentação dele. Este documento define o payload **canônico interno**
> do CaseDesk. Quando a conta/documentação real estiver disponível, o adapter
> traduz o formato do EasyChat para este contrato — o núcleo não muda.

## Entrada: `POST /webhooks/easychat`

```json
{
  "event": "message.received",
  "message_id": "id-unico-da-mensagem-no-canal",
  "conversation_id": "id-da-conversa-no-canal",
  "channel": "easychat",
  "sender": { "id": "id-do-remetente", "name": "Nome (opcional)" },
  "text": "não emite nota, dá rejeição",
  "attachments": [{ "type": "image", "name": "print.png", "url": "https://…" }],
  "timestamp": "2026-12-22T12:00:00Z"
}
```

Regras do intake:

- **Idempotência** por `message_id`: reenvio do webhook não duplica caso.
- **Agrupamento** por `conversation_id`: mensagens da mesma conversa caem no
  mesmo caso aberto e reclassificam o conjunto.
- **Mascaramento** do texto antes de persistir/classificar.
- **Anexos**: só metadados são guardados; mídia não é baixada neste scaffold.
- **Assinatura**: se `CASEDESK_WEBHOOK_SECRET` estiver definido, exige header
  `X-CaseDesk-Signature: sha256=<HMAC-SHA256 do corpo cru>`. O esquema real do
  EasyChat (se houver) entra no adapter.

## Saída (fase piloto, não implementada)

A aprovação humana enfileira a resposta na outbox como `queued_simulated`.
O envio real pela API do canal só entra depois de: documentação confirmada,
conta/sandbox autorizados, teto de custo e aprovação explícita do dono.
