# Issue tracker: GitHub

Issues e specs deste repo vivem como GitHub Issues. Use a CLI `gh` para todas as operações.

## Conventions

- **Criar uma issue**: `gh issue create --title "..." --body "..."`. Use um heredoc para corpos com várias linhas.
- **Ler uma issue**: `gh issue view <number> --comments`, filtrando comentários com `jq` e também buscando labels.
- **Listar issues**: `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` com os filtros `--label` e `--state` apropriados.
- **Comentar uma issue**: `gh issue comment <number> --body "..."`
- **Aplicar / remover labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Fechar**: `gh issue close <number> --comment "..."`

Inferir o repo a partir de `git remote -v`; o `gh` faz isso automaticamente quando executado dentro de um clone.

## Pull requests como superfície de triage

**PRs como superfície de requisição: não.** _(Defina como `sim` se este repo tratar PRs externos como pedidos de feature; `/triage` lê esta flag.)_

Quando definido como `sim`, os PRs passam pelos mesmo labels e estados que as issues, usando os equivalentes de `gh pr`:

- **Ler um PR**: `gh pr view <number> --comments` e `gh pr diff <number>` para o diff.
- **Listar PRs externos para triage**: `gh pr list --state open --json number,title,body,labels,author,authorAssociation,comments` e manter apenas `authorAssociation` de `CONTRIBUTOR`, `FIRST_TIME_CONTRIBUTOR` ou `NONE` (remover `OWNER`/`MEMBER`/`COLLABORATOR`).
- **Comentar / rotular / fechar**: `gh pr comment`, `gh pr edit --add-label`/`--remove-label`, `gh pr close`.

GitHub compartilha um único espaço de números entre issues e PRs, então um `#42` puro pode ser qualquer um: resolva com `gh pr view 42` e, se falhar, use `gh issue view 42`.

## Quando uma skill disser "publicar no issue tracker"

Crie uma GitHub Issue.

## Quando uma skill disser "buscar o ticket relevante"

Execute `gh issue view <number> --comments`.

## Operações de wayfinding

Usado por `/wayfinder`. O **mapa** é uma única issue com **issues filhas** como tickets.

- **Mapa**: uma única issue rotulada `wayfinder:map`, guardando o corpo Notas / Decisões-até-agora / Névoa. `gh issue create --label wayfinder:map`.
- **Ticket filho**: uma issue vinculada ao mapa como sub-issue do GitHub (`gh api` no endpoint de sub-issues). Onde sub-issues não estiverem habilitadas, adicione a filha a uma lista de tarefas no corpo do mapa e coloque `Part of #<map>` no topo do corpo da filha. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`). Uma vez reivindicado, o ticket é atribuído ao dev responsável.
- **Bloqueio**: as **dependências nativas de issues** do GitHub, a representação canônica e visível na UI. Adicione uma aresta com `gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, onde `<blocker-db-id>` é o **id de banco** numérico do bloqueador (`gh api repos/<owner>/<repo>/issues/<n> --jq .id`, e _não_ o `#number` ou `node_id`). GitHub reporta `issue_dependencies_summary.blocked_by` (apenas block`s abertos, o portão ativo). Onde dependências não estiverem disponíveis, use como fallback uma linha `Blocked by: #<n>, #<n>` no topo do corpo da filha. Um ticket está desbloqueado quando todo bloqueador está fechado.
- **Consulta de fronteira**: liste as filhas abertas do mapa (`gh issue list --state open`, restrito às sub-issues / lista de tarefas do mapa), remova qualquer uma com bloqueador aberto (`issue_dependencies_summary.blocked_by > 0`, ou uma issue aberta na linha `Blocked by`) ou com assignee; a primeira em ordem do mapa vence.
- **Reivindicar**: `gh issue edit <n> --add-assignee @me`, a primeira escrita da sessão.
- **Resolver**: `gh issue comment <n> --body "<resposta>"`, depois `gh issue close <n>`, depois acrescente um ponteiro de contexto (gist + link) em Decisões-até-agora do mapa.
