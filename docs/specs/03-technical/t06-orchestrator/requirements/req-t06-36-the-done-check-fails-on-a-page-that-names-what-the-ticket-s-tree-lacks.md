🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-36 The done check fails on a page that names what the ticket's tree lacks

# 📌 REQ-T06-36 The done check fails on a page that names what the ticket's tree lacks

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The done check must check, on the ticket's clean tree, that every file, folder, command and configuration key a
specification page names is in that tree, and must fail, naming each page, line and name, when one is not, so that the
ticket fixes the pages in its own change before it can finish.

## 💭 Why

[BR-F4-15](../../../02-functional/f04-specifications/business-rules/br-f4-15-the-specifications-name-only-what-the-code-has.md)
and the owner's decision of 2027-01-01
([D68](../../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)):
nothing checked that the pages matched the code, and 68 paths and 26 command names of this repository's pages had drifted.
The done check is where a ticket's change is judged on its merge with the base branch
([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)), so a drift is caught by the
ticket that makes it.

## ☑️ Acceptance criteria

1. Given a clean tree whose pages name only what it has, when the done check runs, then its check `specification names` passes, and the verdict ([REQ-T06-12](req-t06-12-the-done-check-writes-one-verdict-file.md)) counts the names judged, the planned names and the names not judged.
2. Given a page that names a file or a folder the clean tree does not have, when the done check runs, then the check fails and names the page, the line and the name, and the failure is routed to the task that owns the page, or to the ticket when none does ([REQ-T06-10](req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)).
3. Given a page that names a command, written as the engine's command name or a console script of the project followed by its words, when no registered command has those words, then the check fails and names it. (Proposed) The engine's commands are read from its own command line; a project's from the console scripts its language packs list (`[project.scripts]` of `pyproject.toml` for Python, `bin` of `package.json` for TypeScript), with their sub-commands where the pack can list them, and the script name alone otherwise.
4. Given a page that names a dotted configuration key whose first word is a top-level key of `harness.yaml` ([I-T01-02](../../t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)), when the schema has no such key, then the check fails and names it. (Proposed) A key of another configuration file of the project is judged only where a language pack lists the keys of that file.
5. Given what a page holds, when the names are read, then (Proposed) only its inline code spans and its link targets are read, never a fenced block; a name holding a placeholder (`<ID>`, `{name}`, `*`) matches any one word or one path segment in its place; a path is read from the project's root, and a link target from the page's folder.
6. Given a name that an open ticket of the roadmap names in its Where, Delivers or Done when, or that a page cited by an open ticket's Delivers names, when the check runs, then (Proposed) it passes as a planned name; once that ticket is done, the name is judged.
7. Given `specs.sync.check: false` (Proposed key, default `true`), or a project with no specifications folder, when the done check runs, then the check does not run and the verdict says why, as it does for the retro-spec gate ([BR-F4-05](../../../02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)).
8. Given a push run that reuses a passing verdict ([REQ-T06-32](req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md)), when it checks the merge, then the names check runs again on the merged tree, with the documents and the conventions, since another ticket's merge can remove a name.
9. Given the same tree, when the check runs twice, then it gives the same verdict ([REQ-T01-03](../../t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)); it is a fixed command of the engine and never an agent's reading ([REQ-T06-03](req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).

## 📊 Measure

Names on the base branch, after a ticket's merge, that its tree does not have and that no open ticket plans: 0. Names
judged by an agent: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md)

## 🧪 Tests

A sample project whose pages name a moved file, a removed folder, a removed command, a removed key, a planned folder of
an open ticket, a placeholder and a path inside a fenced example; the check run with the key on and off, and in a push
run after the base branch removed a name. On Windows, macOS and Linux
([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.78).

## ❓ Open questions

A project that adopts the engine with pages that already drifted sees its first ticket fail on names it did not touch.
(Proposed) That ticket fixes them in its own change, as the owner decided, and the verdict lists them page by page so
that the fix is one step.

---

⬅️ [REQ-T06-35 A plan owns every file its tasks need](req-t06-35-a-plan-owns-every-file-its-tasks-need.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-37 A ticket that moves a name rewrites every page that names it](req-t06-37-a-ticket-that-moves-a-name-rewrites-every-page-that-names-it.md)
