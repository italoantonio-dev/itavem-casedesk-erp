# Arquitetura — ITAVEM CaseDesk ERP

Camada de investigação de casos sobre o canal que já existe. O chamado entra
pelo EasyChat/WhatsApp, é mascarado e classificado, vira um caso investigável
e só volta ao cliente depois de aprovação humana.

```mermaid
flowchart LR
    U[Usuário no WhatsApp] --> EC[EasyChat<br/>canal externo]
    EC -->|webhook| AD[Adapter de canal<br/>payload canônico]
    AD --> API[CaseDesk API<br/>FastAPI]
    API --> MASK[Mascaramento<br/>CPF/CNPJ/chave/valores]
    MASK --> CLS[Classificador por regras<br/>+ LLM opcional desligado]
    CLS --> DB[(SQLite dev<br/>PostgreSQL futuro)]
    DB --> QUEUE[Fila de casos<br/>hipóteses · checklist · rascunho]
    QUEUE --> HUMAN[Analista aprova/edita]
    HUMAN --> OUT[Outbox<br/>simulada neste scaffold]
    OUT -.->|fase piloto| AD
    API --> AUD[Auditoria<br/>eventos por caso]
```

## Componentes

| Componente | Estado neste scaffold |
|---|---|
| Adapter EasyChat | Payload canônico genérico documentado em `docs/easychat-adapter.md`. **Formato real a confirmar** com a documentação/conta do EasyChat usado. |
| Mascaramento | Implementado e testado. Roda antes de persistir/classificar. |
| Classificador | Regras determinísticas, 5 categorias, confiança + justificativa. |
| LLM | Interface pronta, provedor `disabled`. Sem chave, sem rede. |
| Casos | SQLite, agrupamento por conversa, idempotência por `message_id`. |
| Investigação | Hipóteses/checklist/pergunta/rascunho genéricos por categoria. |
| Aprovação | Registra e enfileira resposta **simulada** (`queued_simulated`). Nada é enviado. |
| Auditoria | Eventos de recebimento e aprovação por caso. |
| Métricas | Acurácia das regras sobre dataset sintético + contagens de casos. |

## Decisões

- **Regras antes de LLM**: classificação barata, auditável e mensurável; LLM
  entra depois como refinamento com texto mascarado, saída estruturada e teto
  de custo por caso.
- **Humano aprova tudo que sai**: nenhuma resposta automática ao cliente.
- **Somente leitura no ERP**: testes sugeridos são de um catálogo fixo de
  checagens; sem SQL livre, sem escrita.
- **Canal substituível**: EasyChat hoje, sistema próprio de chamados depois —
  o núcleo só conhece o payload canônico do adapter.
- **SQLite no dev**: zero infraestrutura para rodar local; a camada `store.py`
  isola a troca futura por PostgreSQL.
