# Segurança

Este é um scaffold de protótipo com dados sintéticos. Ainda assim, as regras
abaixo valem desde já:

- **Nenhum segredo no Git.** Chaves e segredos vivem em `.env` local ou cofre;
  `.env.example` só mostra nomes de variáveis.
- **Nenhum dado real** de cliente, empresa ou empregador neste repositório —
  nem "sanitizado" sem aprovação formal. Dataset é 100% sintético.
- **Mascaramento antes de persistir/modelo**: CPF, CNPJ, chave de acesso,
  valores, e-mail e telefone são mascarados no intake.
- **Humano aprova** qualquer resposta; neste scaffold o envio é simulado.
- **Somente leitura** em qualquer integração futura com ERP; sem SQL livre.

## Reportar vulnerabilidade

Abra uma issue privada/security advisory no repositório (quando publicado) ou
contate o mantenedor diretamente. Não inclua dado real de terceiros no relato.
