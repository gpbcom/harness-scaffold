🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-08 The start rule

# 📏 BR-F5-08 The start rule

**Status:** ✅ specified

## 🗣️ Statement

A ticket starts only when every prerequisite is done, no open ticket and no live run is on the same areas or files, and the ticket is not done or finished. A file that merges line by line holds no one: a ticket that shares only **mergeable files** with a ticket not merged yet starts straight away, in a worktree and on a branch of its own ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)). It also wants a verified assignee who is the person starting ([BR-F5-11](br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)). A prerequisite is a ticket that builds what this one uses, as the ticket graph lists, not the whole previous sprint ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)). Done is defined once.

## 💭 Why

Tickets share the main checkout, each with its own files. Two tickets on one file would overwrite each other, and a ticket on a prerequisite that is not merged would build on air. A manifest is different: two adapters each add their own line to it and need nothing of each other, so waiting would cost time and protect nothing. Its own worktree keeps each ticket's lines apart until they merge.

## 🔎 Examples

| Case | Result |
|---|---|
| A prerequisite merged on the development branch or finished with its pull request open | Done |
| A ticket whose plan shares `src/hscaffold/extension/adapter/pm/tool.py` with an open ticket | Held by the file lock |
| A ticket whose plan shares only `pyproject.toml` and a README with an open ticket | Starts in its own worktree, on its own branch |
| A ticket whose plan shares `pyproject.toml` and a source file with an open ticket | Held by the source file |
| A ticket that shares a mergeable file, with a prerequisite finished but not merged yet | Held until the prerequisite is merged, since its own worktree starts from the development branch |
| Two tickets each added a line to `pyproject.toml` at the same place | Both lines are kept, those already on the development branch first |
| One ticket changed the line of `pyproject.toml` that another removed | A conflict, resolved at the rebuild before the commit |
| `uv.lock` changed by two tickets | The development branch's version, then written again by its command |
| A code graph | Never written by a ticket: the engine draws every code graph once, when the phase is done ([D57](../../../06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)) |
| A manifest and its lock file, within one ticket | One owner for both |
| A ticket whose run is live but not yet recorded | Counts as running |
| A group of five tickets, two on one file | Never both running |
| A ticket whose own prerequisites are merged, while another ticket of the previous sprint is not | Starts: a sprint groups tickets for reading only |
| A ticket with no verified assignee, or assigned to someone else | Held until the person confirms the claim or the ticket is reassigned |
| `--force` | Starts on the person's word and logs the problems, but never skips the assignee |
| A ticket whose area names a file at the repository root (`mkdocs.yml`) | Locks that file only, never the folders of the area's other paths ([BR-F5-16](br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)) |

## 📍 Applies to

- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)
- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📏 BR-F5-11](br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)

## 🚧 Exceptions

`--force` on the person's decision, never for a ticket done or finished, and never for the verified assignee. A ticket whose acceptance needs an external item waits for it.

## 🎛️ Configurable

The areas come from the language packs and the layout of the project. So do the mergeable files: each pack declares its own ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)), and a `README.md` and the files the engine generates are mergeable in every project. The rule is not configurable, but how many tickets it lets run at once is: as many as it allows by default, capped by `tickets.max-running` (Proposed) if the team sets it ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Across machines see [BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md).

## ❓ Open questions

None.

---

⬅️ [BR-F5-07 A person reviews the code before the push](br-f5-07-a-person-reviews-the-code-before-the-push.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-09 The machine is never saturated](br-f5-09-the-machine-is-never-saturated.md)
