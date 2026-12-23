🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D52 Tickets that share only mergeable files run at once

# 📜 D52 Tickets that share only mergeable files run at once

**Status:** ✅ decided by the owner on 2026-12-15

## 🗺️ Context

The start rule ([BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)) keeps apart two tickets that change one file. The project-management adapters of [P4](../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md) share no code, yet each adds its own line to `pyproject.toml`, its own line to a README and redraws a code graph. So they ran one after the other, against [D33](d33-as-many-tickets-at-once-as-allowed.md): as many tickets at once as allowed. The owner asked, on 2026-12-15, for them to run in parallel, then for the engine to have the same rule as the bootstrap harness.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **A ticket that shares only mergeable files with a ticket not merged yet starts at once, in its own worktree, on its own branch** | Independent tickets run together, and each keeps its own commit and pull request. The second to merge is rebuilt on the first, so the engine must know how each such file merges |
| Let two tickets change a mergeable file in the one checkout | No second worktree, but one working file then holds the lines of two tickets, and no commit can tell them apart |
| Keep the lock on every shared file | Simple and safe, but one line of a manifest holds back tickets that need nothing of each other |

## 🔑 Choice

A ticket whose plan shares **only mergeable files** with a ticket not merged yet starts straight away, in a worktree and on a branch of its own. Any other shared file, and any shared area, still makes it wait.

- **Each language pack declares its mergeable files** ([I-T02-01](../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)), since the engine knows no language: the Python pack names `pyproject.toml`, `uv.lock` and `mkdocs.yml`, the TypeScript pack `package.json` and `pnpm-lock.yaml` (Proposed). A pack that declares none keeps the lock on its manifest.
- **Two kinds are mergeable in every project**, whatever its packs: a `README.md`, and a file the engine generates, such as a code graph.
- **A list keeps the lines of both sides.** Where both tickets only added lines to a manifest or a README, both sets stay, those of the development branch first. Where one of them changed or removed a line the other touched, it is a conflict, resolved as any other.
- **A generated file is never merged by hand.** A lock file takes the development branch's version, then its command writes it again. A code graph is no longer written by a ticket at all: the engine draws every code graph once, when a phase is done ([D57](d57-code-graphs-are-drawn-only-when-a-phase-ends.md)).
- **A ticket keeps its own commit and its own pull request**, with only its own files ([BR-F5-05](../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)). The done check runs on the merged result.

## 🖋️ Decided by

The owner, on 2026-12-15, accepting the recommended option.

## 🌱 Consequences

- [📏 BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [BR-F9-04](../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [UC-F5-09](../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md) and [UC-F9-04](../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md) tell a mergeable file from any other.
- The language pack interface gets one optional operation, `mergeable_files()` (Proposed name), with an empty default, so its version and the packs already written do not change.
- T5.11 of [P5](../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) builds it in the engine. The bootstrap harness ([D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md)) has it now, with a fixed list, in its rule TKT-16.
- It rules out a lock on a file where two tickets only add their own lines, and one working file holding the lines of two tickets.

## 🔗 Related

[D33 As many tickets at once as allowed, the cap set by the team](d33-as-many-tickets-at-once-as-allowed.md), [D48 Each ticket names its real prerequisites](d48-each-ticket-names-its-real-prerequisites.md), [D3 Language packs](d3-language-packs.md), [D57 Code graphs are drawn only when a phase ends](d57-code-graphs-are-drawn-only-when-a-phase-ends.md), [F5 Tickets](../../02-functional/f05-tickets/README.md)

---

⬅️ [D50 Telemetry, opt-in and off by default](d50-telemetry-opt-in-and-off-by-default.md) · ⬆️ [Up](README.md) · ➡️ [D53 One rich icon list for every specification and ticket document](d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)
