# Roadmap

Cada fase só começa com a anterior medida e com autorização explícita do dono
para qualquer gasto, conta externa ou dado real.

## Fase 0 — Scaffold local (esta entrega)
- API FastAPI, webhook simulado, mascaramento, regras, casos, aprovação
  simulada, métricas sobre dataset sintético, testes.
- Sem GitHub público ainda, sem EasyChat real, sem LLM, sem custo.

## Fase 1 — Webhook simulado de ponta a ponta
- Tela mínima da fila/caso consumindo esta API (reaproveitar o protótipo demo).
- Mais casos sintéticos rotulados; meta de acurácia e erros analisados.
- Publicação do repositório showcase (decisão e conta do dono).

## Fase 2 — EasyChat sandbox
- Identificar qual EasyChat, ler a documentação oficial e mapear o payload
  real para o contrato canônico (`docs/easychat-adapter.md`).
- Conta/sandbox de teste, assinatura real do webhook, envio de resposta
  apenas para número de teste do próprio dono.

## Fase 3 — IA real com teto de custo
- Provedor LLM atrás da interface existente: texto mascarado, saída JSON
  validada, confiança, custo registrado por caso, teto mensal duro.
- Comparar regras × regras+LLM no dataset antes de ligar em conversa real.

## Fase 4 — Piloto controlado
- Um cliente/operação, com contrato, LGPD, retenção e aprovação humana.
- Métricas de verdade: tempo de triagem, idas e vindas evitadas, retrabalho.

## Fase 5 — Canal próprio de chamados
- Substituir/complementar o EasyChat com intake próprio (WhatsApp direto ou
  portal), mantendo o núcleo e o contrato do adapter.
