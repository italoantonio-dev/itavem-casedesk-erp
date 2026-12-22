# ITAVEM CaseDesk ERP

> Investigação de casos para suporte ERP: o chamado chega bagunçado pelo
> WhatsApp e sai organizado para o analista — classificado, mascarado, com
> hipóteses, checklist e rascunho de resposta para aprovação humana.

[English version](README.en.md)

## O problema

Quem faz suporte ERP perde a primeira meia hora de cada chamado coletando
contexto: qual empresa, qual tela, qual erro, tem print, já aconteceu antes,
é fiscal, financeiro, estoque, cadastro ou integração? O usuário manda
"não tá emitindo" e o analista vira detetive de informação faltante antes de
virar detetive do problema.

## O que é / o que não é

**É** uma camada de investigação sobre o canal que já existe (EasyChat/WhatsApp
por fora, sistema próprio de chamados depois): intake → mascaramento →
classificação com confiança → hipóteses e checklist somente leitura →
rascunho → **aprovação humana** → resposta.

**Não é** chatbot que responde sozinho, não substitui o helpdesk nem o ERP,
não escreve no ERP, não executa SQL livre e não promete "resolver tudo".

## Estado honesto

Protótipo/scaffold em construção, **dados 100% sintéticos**:

- ✅ API FastAPI local: webhook simulado, mascaramento, classificação por
  regras (5 categorias), agrupamento por conversa, idempotência, aprovação
  com resposta **simulada** (nada é enviado), métricas e testes automatizados.
- ❌ Sem integração real com EasyChat/WhatsApp (adapter genérico, formato a
  confirmar com a documentação da conta).
- ❌ Sem LLM conectado (interface pronta, provedor desligado, sem chave).
- ❌ Sem autenticação, multi-tenant ou dado real — obrigatórios antes de piloto.

## Arquitetura

Ver [docs/architecture.md](docs/architecture.md) (diagrama Mermaid),
[docs/easychat-adapter.md](docs/easychat-adapter.md),
[docs/threat-model.md](docs/threat-model.md) e
[docs/roadmap.md](docs/roadmap.md).

## Como rodar

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt

# testes
.venv/bin/python -m pytest

# avaliação do classificador no dataset sintético
.venv/bin/python apps/api/scripts/evaluate.py

# API local (http://127.0.0.1:8000/docs)
cd apps/api && ../../.venv/bin/uvicorn app.main:app --reload
```

Ou com Docker: `docker compose up --build` (API em `http://127.0.0.1:8000`).

### Exemplo: chamado entrando pelo webhook simulado

```bash
curl -X POST http://127.0.0.1:8000/webhooks/easychat \
  -H 'Content-Type: application/json' \
  -d '{
    "message_id": "msg-1",
    "conversation_id": "conv-1",
    "sender": {"id": "user-sintetico-1"},
    "text": "não emite nota, dá rejeição. meu CPF é 123.456.789-09"
  }'
```

O caso nasce classificado como `fiscal`, com o CPF mascarado antes de
persistir, hipóteses/checklist da categoria e rascunho aguardando aprovação:

```bash
curl http://127.0.0.1:8000/cases
curl -X POST http://127.0.0.1:8000/cases/1/approve \
  -H 'Content-Type: application/json' \
  -d '{"approved_by": "analista"}'   # enfileira resposta SIMULADA; nada é enviado
curl http://127.0.0.1:8000/metrics    # acurácia das regras no dataset sintético
```

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | Estado do serviço e dos guardrails |
| POST | `/webhooks/easychat` | Intake do canal (adapter genérico) |
| GET | `/cases` | Fila de casos (filtros `status`, `category`) |
| GET | `/cases/{id}` | Caso completo com mensagens mascaradas |
| POST | `/cases/{id}/approve` | Aprovação humana; resposta simulada |
| GET | `/metrics` | Contagens + avaliação no dataset sintético |

## Evidências e limites

- Dataset sintético rotulado com 30 chamados (6 por categoria) em
  `apps/api/data/synthetic_cases.json`. Resultado atual das regras:
  **27/30 (90%)**; os 3 erros são textos ambíguos de usuário ("cliente pagou
  mas continua em aberto") que caem em confiança baixa (30%) e pedem mais
  informação em vez de chutar. `GET /metrics` mostra acurácia e erros, sem
  maquiagem. Acurácia em texto sintético **não** é desempenho em produção.
- Testes cobrem mascaramento, as 5 categorias, idempotência, agrupamento por
  conversa, aprovação sem envio externo e métricas.
- Hipóteses/checklists atuais são modelos genéricos por categoria — ponto de
  partida para o analista, não diagnóstico.

## Segurança

Ver [SECURITY.md](SECURITY.md) e [docs/threat-model.md](docs/threat-model.md).
Resumo: nenhum segredo no Git, nenhum dado real, mascaramento no intake,
humano aprova, somente leitura em integração futura.

## Licença

MIT — ver [LICENSE](LICENSE).
