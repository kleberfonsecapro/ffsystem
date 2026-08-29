# Domain Docs

Como as engineering skills devem consumir a documentação de domínio deste repo ao explorar o código.

## Antes de explorar, leia estes

- **`CONTEXT.md`** na raiz do repo, ou
- **`CONTEXT-MAP.md`** na raiz do repo se existir: aponta para um `CONTEXT.md` por contexto. Leia cada um relevante para o tópico.
- **`docs/adr/`**: leia os ADRs que tocam a área em que você está prestes a trabalhar. Em repos multi-context, verifique também `src/<contexto>/docs/adr/` para decisões específicas de contexto.

Se algum desses arquivos não existir, **prossiga em silêncio**. Não sinalize a ausência; não sugira criá-los de antemão. A skill `/domain-modeling` (alcançada via `/grill-with-docs` e `/improve-codebase-architecture`) os cria de forma preguiçosa quando termos ou decisões realmente se resolvem.

## Estrutura de arquivos

Repo single-context (a maioria dos repos):

```
/
├── CONTEXT.md
├── docs/adr/
│   ├── 0001-orders-event-sourced.md
│   └── 0002-postgres-para-write-model.md
└── src/
```

Repo multi-context (presença de `CONTEXT-MAP.md` na raiz):

```
/
├── CONTEXT-MAP.md
├── docs/adr/                          ← decisões de todo o sistema
└── src/
    ├── ordering/
    │   ├── CONTEXT.md
    │   └── docs/adr/                  ← decisões específicas de contexto
    └── billing/
        ├── CONTEXT.md
        └── docs/adr/
```

## Use o vocabulário do glossário

Quando sua saída nomear um conceito de domínio (em um título de issue, uma proposta de refactor, uma hipótese, um nome de teste), use o termo como definido em `CONTEXT.md`. Não desvie para sinônimos que o glossário evita explicitamente.

Se o conceito de que você precisa ainda não estiver no glossário, isso é um sinal: ou você está inventando linguagem que o projeto não usa (reconsidere) ou há uma lacuna real (anote-a para `/domain-modeling`).

## Sinalizar conflitos de ADR

Se sua saída contradisser um ADR existente, traga isso à tona explicitamente em vez de sobrescrever em silêncio:

> _Contradiz ADR-0007 (orders event-sourced), mas vale reabrir porque…_
