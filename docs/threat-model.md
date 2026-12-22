# Threat model (resumo)

Escopo: scaffold local com dados sintéticos. Este documento registra as
ameaças consideradas desde o desenho, para as fases seguintes não herdarem
buracos silenciosos.

| Ameaça | Mitigação no desenho | Estado |
|---|---|---|
| Vazamento de dado pessoal/fiscal do cliente | Mascaramento (CPF, CNPJ, chave de acesso, valores, e-mail, telefone) antes de persistir ou chamar modelo | Implementado + testado |
| Webhook forjado injetando casos | Assinatura HMAC opcional por segredo via env; segredo fora do Git | Implementado (opt-in no dev) |
| Duplicação por retry do canal | Idempotência por `message_id` | Implementado + testado |
| IA respondendo errado ao cliente | Humano aprova; saída simulada até o piloto; confiança declarada | Implementado |
| IA escrevendo no ERP / SQL livre | Somente leitura, catálogo fixo de checagens, sem SQL arbitrário | Desenho; sem integração ERP ainda |
| Prompt injection via texto do chamado | Texto tratado como dado; classificador por regras; LLM futuro com saída estruturada validada e sem ferramentas de escrita | Parcial (regras); revisar na fase LLM |
| Custo de LLM descontrolado | Provedor desligado por padrão; teto por caso previsto no roadmap | Desenho |
| Segredo no repositório | `.env` ignorado, `.env.example` sem valores, nenhuma chave no código | Implementado |
| Anexo malicioso / mídia externa | Só metadados guardados; nada é baixado/executado | Implementado |
| Dado real em demo/showcase | Dataset 100% sintético; proibido dado de empresa/empregador | Regra do projeto |

Fora de escopo neste scaffold: autenticação de analistas, multi-tenant,
LGPD formal (base legal, retenção, DPO), criptografia em repouso e backup —
itens obrigatórios antes de qualquer piloto com dado real.
