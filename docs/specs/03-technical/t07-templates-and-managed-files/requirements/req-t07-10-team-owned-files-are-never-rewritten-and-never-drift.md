🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-10 Team-owned files are never rewritten and never drift

# 📌 REQ-T07-10 Team-owned files are never rewritten and never drift

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The manifest must hold a third category of file beside the managed files and the exceptions, **team-owned**: a file of an AI coding tool's folder that the team wrote and the engine does not generate, listed in the manifest with `owner: team` (Proposed), which no generation, upgrade or uninstall ever writes or removes, which the drift check never reports as drift, and which is scanned like a pack's skills and hooks before it is first listed and whenever it changes ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md), [D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

[REQ-T13-08](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) makes every file of the tool's folder that is neither managed nor an exception fail the drift check, and keeps the team's change only as an override. [E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md) refuses an override whose target is not a managed file, and [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) calls such a file "the team's own". So a team's own skill, agent, command or hook script under `.claude/` has no valid place, and an adopted project with skills of its own fails its drift check in CI with nothing it can do about it. Team-owned files resolve the contradiction and keep the drift check meaningful: every file of the folder is still accounted for.

## ☑️ Acceptance criteria

1. Given the manifest ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)), when it is read, then each entry has an `owner`, `engine` (the default, today's managed files) or `team`; a team-owned entry has `tool: team`, `template: none` and the hash of the file when it was last scanned.
2. Given a team-owned file, when `hscaffold upgrade` runs, then the file's bytes are unchanged and the preview lists it as kept; when `hscaffold uninstall` runs, then it stays ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).
3. Given a team-owned file the team edits, when the drift check runs, then it does not fail; the file is scanned again for the commands it runs, the network it reaches and the secrets it holds ([REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)), each finding is asked about at the next `upgrade` or `doctor` in a terminal and listed by the check in CI, and the new hash is recorded only once the findings are answered.
4. Given a file added by hand to a tool's folder and listed nowhere, when the drift check runs, then it fails and names the file and the two ways out: mark it team-owned with `hscaffold own add <path>` (Proposed name), or move it into the overrides folder when it changes a managed file ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
5. Given `hscaffold own add <path>`, when it runs, then it scans the file, shows the findings and the manifest change, and writes nothing until the person confirms ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)); `hscaffold own remove <path>` takes the entry out of the manifest and leaves the file, which then fails the drift check until it is removed or marked again.
6. Given a path the engine generates (a managed file, an exception, a personal settings file of [REQ-T13-04](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)), when it is marked team-owned, then the command refuses it and names the override as the way to change it.
7. Given a team-owned file whose path a newer template starts to generate, when `hscaffold upgrade` runs, then nothing is written for that path and the preview asks the same question as a name clash at adoption ([BR-F2-07](../../../02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)).
8. Given an override whose target is a team-owned file, when the overrides are read, then it is refused with a message that the team edits its own file directly.
9. Given a manifest written before this requirement, when it is read, then every entry is read as `owner: engine` and the project behaves as before ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
10. Given team-owned files, when the byte budget of what every session loads is checked ([BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)), then those a tool loads at every start count towards it.

## 📊 Measure

Team-owned files changed or removed by an engine command: 0. Files of a tool's folder that are neither managed, team-owned nor an exception, after `adopt` then `upgrade`: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md).

## 🧪 Tests

A sample project with a team skill, a team agent and a team hook script under `.claude/`: marked, upgraded twice and uninstalled, each file's bytes checked; a planted unlisted file fails the drift check and names both ways out; a team-owned file edited to call the network is scanned and its finding asked about; an override of a team-owned file refused; an old manifest read unchanged. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-09 Every generated document takes its icons from one list](req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-11 Every MCP file is merged key by key, TOML included](req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)
