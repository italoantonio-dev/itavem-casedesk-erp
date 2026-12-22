# Deploy de teste real (VPS pessoal)

Objetivo: receber chamado de verdade pelo EasyChat/WhatsApp de teste,
sem expor a API inteira e sem tocar em ambiente de empresa.

## Pré-requisitos

1. DNS: registro A `casedesk` → IP público da VPS (painel do domínio).
2. Caddy já rodando na VPS com os outros subdomínios.
3. Conta EasyChat identificada, com webhook configurável e número de teste.

## Passos na VPS

```bash
git clone https://github.com/italoantonio-dev/itavem-casedesk-erp.git
cd itavem-casedesk-erp/deploy
# segredo gerado NA VPS, nunca no chat nem no Git:
echo "CASEDESK_WEBHOOK_SECRET=$(openssl rand -hex 32)" > .env
chmod 600 .env
docker compose -f docker-compose.prod.yml up -d --build
curl -s http://127.0.0.1:18080/health
```

Depois: colar `Caddyfile.snippet` no Caddyfile existente, validar com
`caddy validate` e recarregar o Caddy. Conferir de fora:

```bash
curl -s https://casedesk.italoantonio.com.br/health
curl -s -o /dev/null -w '%{http_code}\n' https://casedesk.italoantonio.com.br/cases   # esperado: 404
```

## Teste de vida real

1. Apontar o webhook do EasyChat (número de teste) para
   `https://casedesk.italoantonio.com.br/webhooks/easychat`,
   com o segredo do `.env` se o provedor suportar assinatura.
2. Mandar 5 mensagens do celular simulando usuário de ERP:
   texto bagunçado, print, áudio transcrito pelo canal, mensagem
   repetida (idempotência) e duas mensagens da mesma conversa
   (agrupamento).
3. Conferir os casos criados via tailnet/SSH (`GET /cases` local),
   classificação, mascaramento e pergunta faltante.
4. Aprovar um caso e confirmar que a resposta fica só enfileirada
   (`queued_simulated`) até o envio real ser implementado.

## Limites honestos

- Sem autenticação de analista ainda: por isso só o webhook é público.
- Sem LLM: classificação por regras, medida em 27/30 nos sintéticos.
- Adapter EasyChat ainda genérico: mapear o payload real do provedor
  antes de considerar o teste válido.
