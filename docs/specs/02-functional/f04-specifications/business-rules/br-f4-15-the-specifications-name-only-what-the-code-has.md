🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-15 The specifications name only what the code has

# 📏 BR-F4-15 The specifications name only what the code has

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

A specification page names only the files, folders, commands and configuration keys that the project's tree has, or
that an open ticket of the roadmap plans. A ticket whose tree lacks a name that a page gives fails its done check until
its own change fixes the page; a ticket that moves or renames a file, a folder or a command has every page that names it
rewritten in the same change; and a ticket's merge brings the statuses it makes true
([D68](../../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)).

## 💭 Why

The owner's decision of 2027-01-01. Pages are written first, but the code moves on after them: on that day the pages of
this repository named 68 paths and 26 command names that its tree no longer had, each left behind by a ticket that
moved or renamed it. A page that names what is gone sends the next reader, person or agent, to the wrong place, and
every ticket states only what the pages state
([BR-F4-04](br-f4-04-nothing-is-invented.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A page names `src/app/api/` and the ticket's tree has it | Passes |
| A ticket moves `src/app/api/` to `src/app/http/`, and three pages name the old folder | The three pages are rewritten in the ticket's change and shown in the person's code review; the check passes |
| A page names `hscaffold spec lint`, which no command of the tree serves, and no rename of the ticket explains it | The done check fails and names the page, its line and `spec lint` |
| A page names `specs.sync.check`, a key of the `harness.yaml` schema | Passes |
| A page names a key that the schema no longer has | The done check fails and names the page, its line and the key |
| A page names a path inside a fenced block of sample output | Not judged |
| A page names a folder that the Where of an open ticket plans | Not judged while the ticket is open: a planned name (Proposed) |
| A page names a command of a kind no language pack can list | Not judged, and the verdict counts it as not judged |
| A ticket merges and its tests prove the last requirement an exit criterion cites | The criterion is ticked in the ticket's change, and reaches the base branch with its merge |
| `specs.sync.check: false` | The check does not run, as today |

## 📍 Applies to

[UC-F4-06](../use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [UC-F4-10](../use-cases/uc-f4-10-list-what-a-change-touches.md), [UC-F5-05](../../f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-08](../../f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md), [E-F4-01](../data/e-f4-01-specification-page.md), [REQ-T06-36](../../../03-technical/t06-orchestrator/requirements/req-t06-36-the-done-check-fails-on-a-page-that-names-what-the-ticket-s-tree-lacks.md), [REQ-T06-37](../../../03-technical/t06-orchestrator/requirements/req-t06-37-a-ticket-that-moves-a-name-rewrites-every-page-that-names-it.md), [REQ-T06-38](../../../03-technical/t06-orchestrator/requirements/req-t06-38-a-merged-ticket-updates-the-statuses-of-the-specifications.md).

## 🚧 Exceptions

- A project with no specifications folder, or with the `specs` module off, is not judged.
- Fenced blocks (examples and sample output), the ticket folders and every file outside the specifications folder are
  not judged and never rewritten (Proposed).
- A planned name, one that an open ticket of the roadmap names, is not judged until that ticket is done (Proposed).
- The refusal is an exception to rule 2 of [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
  decided by the owner, as [D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)
  was. A delta proposal is still merged by the person
  ([BR-F4-11](br-f4-11-in-place-editing-stays-the-default.md)).

## 🎛️ Configurable

Yes, by part (Proposed): `specs.sync.check` (the drift check), `specs.sync.rewrite` (the moved names) and
`specs.sync.statuses` (the statuses), each `true` by default, since the owner asked the engine to do it by itself and no
published version of the engine meets the change on upgrade
([D65](../../../06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)). The
language packs say which commands and configuration keys a project has. What counts as a name the tree has is not
configurable.

## ❓ Open questions

None.

---

⬅️ [BR-F4-14 Two pages never describe one persona or one entity](br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md) · ⬆️ [Up](README.md)
