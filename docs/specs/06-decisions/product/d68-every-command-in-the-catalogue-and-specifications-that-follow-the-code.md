🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D68 Every command in the catalogue, and specifications that follow the code

# 📜 D68 Every command in the catalogue, and specifications that follow the code

**Status:** ✅ decided by the owner on 2027-01-01

**Built:** ⬜ not yet: `specs.sync`.

## 🗺️ Context

Two gaps were found on the development branch on 2027-01-01, one between the commands and their skills, the other
between the specifications and the code.

- **Commands a person runs with no skill.** Every command of `hscaffold` that a person runs is a skill of each chosen AI
  coding tool ([D40](d40-every-harness-command-is-a-skill.md),
  [REQ-T13-10](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)),
  but its check judges only the commands the catalogue lists (criterion 4), so a command left out of the catalogue
  passes unnoticed. The catalogue `harness-commands` of `src/hscaffold/conf/app.yaml` holds 23 entries, 17 of the kind
  `person` and 6 of the kind `terminal`, while the engine registers 101 commands and groups. 62 commands are in neither,
  among them `ticket fixup`, `ticket diff`, `ticket review`, `ticket status`, `board sync`, `credentials set`,
  `pack add`, `rule check`, the 18 `spec` commands, `workflow new`, `qa doctor`, `doctor`, `upgrade` and `whoami`. A few
  are plumbing that a tool or CI runs, never a person: `hook <name>`, `git-hook <name>`, `status-line` and `mcp serve`.
- **Specifications that drift from the code.** Nothing checks that a page names what the code has. On the same day the
  pages of this repository named 68 paths and 26 command names that its tree no longer had, left behind when tickets
  moved or renamed them. A delta proposal is merged by the person
  ([UC-F4-11](../../02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md)), and the
  statuses of the roadmap and of the capabilities are written by hand after each merge.

## ⚖️ Options

| Question | Option | Trade-off |
|---|---|---|
| Which commands the catalogue lists | **Every command a person runs, and a test that every registered command is in the catalogue or on a short, named list of plumbing commands** | One skill per command a person runs, and a command added without its entry fails a test. The catalogue grows from 23 entries to about 80 |
| | The catalogue as it is | Nothing to add, but a person is sent to a terminal for most commands, against D40, and the gap grows with each new command |
| | Every registered command a skill, plumbing included | No list to keep, but skills for hooks, the status line and the MCP server that no person ever runs |
| What keeps the specifications in step with the code | **A drift check in the done check of every ticket**: a page that names a file, folder, command or configuration key the ticket's tree does not have fails the check, and the ticket fixes the page in its own change | The pages stay true at every merge. A ticket may have to fix pages it did not otherwise touch |
| | **Moved names rewritten**: when a ticket moves or renames a file, folder or command, the engine rewrites every page that names it, in the same ticket, and the person sees the rewrite in the code review | The common cause of drift is fixed with no agent and no extra work. The ticket's change holds more pages |
| | **Statuses on merge**: when a ticket merges, the engine updates the ticket's roadmap row, the phase exit criteria its tests prove and the Built column of each capability | The statuses stop depending on a person's memory. The rule that says when a criterion is proved must be written down |
| | A delta proposal merged by itself when its ticket finishes (`specs.change-format: delta`) | Rejected by the owner: the person's merge of a proposal stays, and [UC-F4-11](../../02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md) and [BR-F4-11](../../02-functional/f04-specifications/business-rules/br-f4-11-in-place-editing-stays-the-default.md) stay as they are |
| | Nothing automatic, as today | Nothing changes, and the drift measured above keeps growing |
| Where the work goes | **Two tickets in P9, before the publication of 1.0.0** | 1.0.0 comes with them. Two more tickets before T9.70 |

## 🔑 Choice

**Every command a person runs is in the catalogue, and the engine keeps a project's specifications in step with its
code by itself, in each ticket's own change.**

| Part | What the engine does | Page |
|---|---|---|
| The catalogue | Every registered command is in the catalogue, of the kind `person` or `terminal`, or on a short, named list of plumbing commands, and a test fails on any other | [📌 REQ-T13-16](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-16-every-registered-command-is-in-the-catalogue-or-on-the-list-of-plumbing-commands.md) |
| The rule | A specification page names only what the code has, or what an open ticket plans | [📏 BR-F4-15](../../02-functional/f04-specifications/business-rules/br-f4-15-the-specifications-name-only-what-the-code-has.md) |
| The drift check | The done check fails on a page that names what the ticket's tree lacks | [📌 REQ-T06-36](../../03-technical/t06-orchestrator/requirements/req-t06-36-the-done-check-fails-on-a-page-that-names-what-the-ticket-s-tree-lacks.md) |
| Moved names | The pages that name a moved file, folder or command are rewritten in the ticket's change, before the code review | [📌 REQ-T06-37](../../03-technical/t06-orchestrator/requirements/req-t06-37-a-ticket-that-moves-a-name-rewrites-every-page-that-names-it.md) |
| Statuses | The ticket's roadmap row, the exit criteria its merge proves and the Built column are written in its change, and reach the base branch with its merge | [📌 REQ-T06-38](../../03-technical/t06-orchestrator/requirements/req-t06-38-a-merged-ticket-updates-the-statuses-of-the-specifications.md) |

No human control changes: the person still reviews every page the engine rewrote, with the code, before the push
([BR-F5-07](../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)), and
nothing is written outside the ticket's own change
([BR-F3-08](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md),
[D49](d49-nothing-written-without-the-person-s-approval.md)).

## 🖋️ Decided by

The owner, on 2027-01-01: the catalogue with its test and its list of plumbing commands, and three parts of the
automatic update of the specifications, the fourth, the automatic merge of a delta proposal, rejected. The split of the
`spec` commands, the key names, their defaults, what counts as a planned name, a renamed command or a proved exit
criterion, and the moment the statuses are written are proposed by Claude and marked (Proposed) in the pages, each the
most conservative option where the specifications say nothing.

## 🌱 Consequences

- The work is the epic E9.11 of [🛣️ P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), the
  tickets T9.77 and T9.78, after T9.71 and T9.72 to T9.76, and T9.70 waits for them
  ([D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).
- The drift check refuses a ticket, a deliberate exception to rule 2 of
  [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), the third after
  [D44](d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) and
  [D58](d58-an-unclear-persona-or-entity-refuses-the-change.md). (Proposed) Its key, `specs.sync`, is on by default: the
  owner asked the engine to do it by itself, no version of the engine was ever published, so no project meets a change
  on upgrade ([D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)), and a project may
  switch each part off, as it may switch off the retro-spec gate
  ([BR-F4-05](../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)).
- The rewrite and the statuses are written by a script of the engine, never by an agent, in the ticket's own files
  ([BR-F5-05](../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).
- [📌 REQ-T13-10](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
  gains the test of REQ-T13-16 beside its criterion 4, and the use cases
  [UC-F5-05](../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and
  [UC-F5-08](../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
  say where the check, the rewrite and the statuses run.
- It rules out merging a delta proposal by itself, a page rewritten or a status written outside a ticket's change, and
  a status written after the merge in a commit of its own.

## 🔗 Related

[D40 Every harness command is a skill called from the chat](d40-every-harness-command-is-a-skill.md),
[D47 V2 keeps today's behaviour and asks when in doubt](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md),
[D49 Nothing is written without the person's approval, nor into the engine's own repository](d49-nothing-written-without-the-person-s-approval.md),
[D67 Faster tickets with the same gates](../technical/d67-faster-tickets-with-the-same-gates.md),
[UC-F4-06 Gate the code a change adds](../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md),
[UC-F4-10 List what a change touches](../../02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md),
[REQ-T06-12 The done check writes one verdict file](../../03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md),
[REQ-T06-32 The push run reuses the passing verdict of the ticket's own tree](../../03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md),
[F4 Specifications](../../02-functional/f04-specifications/README.md),
[T6 Orchestrator](../../03-technical/t06-orchestrator/README.md),
[T13 AI tool settings and hooks](../../03-technical/t13-ai-tool-settings-and-hooks/README.md)

---

⬅️ [D62 Optional releases defined in the roadmap](d62-optional-releases-defined-in-the-roadmap.md) · ⬆️ [Up](README.md) · ➡️ [D69 A seamless move of the source project onto the engine](d69-a-seamless-move-of-simpleerp-onto-the-engine.md)
