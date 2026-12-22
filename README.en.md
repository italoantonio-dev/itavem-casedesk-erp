# ITAVEM CaseDesk ERP

> Case investigation for ERP support: a messy WhatsApp ticket comes in and
> leaves organized for the analyst — classified, masked, with hypotheses, a
> read-only checklist and a reply draft awaiting human approval.

[Versão em português](README.md)

## Honest status

Prototype/scaffold, **100% synthetic data**:

- ✅ Local FastAPI service: simulated channel webhook, PII masking,
  rule-based classification (5 categories), conversation grouping,
  idempotency, human approval with a **simulated** outbound reply (nothing
  is sent), metrics and automated tests.
- ❌ No real EasyChat/WhatsApp integration yet (generic adapter; the real
  payload format still needs to be confirmed against the account's docs).
- ❌ No LLM connected (provider interface ready, disabled by default, no key).
- ❌ No auth, multi-tenancy or real data — required before any pilot.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
cd apps/api && ../../.venv/bin/uvicorn app.main:app --reload
```

See [docs/architecture.md](docs/architecture.md),
[docs/threat-model.md](docs/threat-model.md) and
[docs/roadmap.md](docs/roadmap.md). MIT license.
