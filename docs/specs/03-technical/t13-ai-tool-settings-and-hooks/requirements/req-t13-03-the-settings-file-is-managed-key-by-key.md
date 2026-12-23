🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-03 The settings file is managed key by key

# 📌 REQ-T13-03 The settings file is managed key by key

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The adapter must write the harness's part of the tool's settings (the hooks, the permissions' allow and deny lists, the environment, the worktree base and the status line) and merge it key by key with the team's own keys, so that the team's settings survive every upgrade and only the harness's keys are managed ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).

## 💭 Why

A tool has one settings file per scope, and the team writes its own entries in it too. Rewritten whole, it would lose them; left alone, the harness could not upgrade its hooks. SimpleERP's `.claude/settings.json` holds, beside the hooks: an allow list of three read-only harness commands (the board, the open tickets, the start rule), the shell time limit raised to two hours for long checks, the worktree base, and the status line.

## ☑️ Acceptance criteria

1. Given a project settings file with a team's own allow entry and a team's own hook, when `hscaffold upgrade` runs twice, then both stay, the harness's keys are added once, and the second run changes nothing.
2. Given the manifest, when it is read, then it lists the settings file with the harness's keys and their hash, not the whole file ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)).
3. Given a harness key changed by hand (a deny entry removed, a hook pointed elsewhere), when the drift check runs, then it fails and names the key ([REQ-T07-04](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md), [BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)); the team's change is kept only through the overrides folder ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
4. Given the generated allow list, when it is read, then it holds only read-only commands of the harness; given the generated deny list, then it holds the actions of [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).
5. Given `hscaffold uninstall`, when it runs, then it removes only the harness's keys and keeps the file when the team's keys remain ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).

## 📊 Measure

Team keys lost by an upgrade: 0. Settings keys written by the harness that are not in the manifest: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

A temporary project with a settings file holding team keys, upgraded twice, edited by hand, then uninstalled; the same for each adapter whose tool has a settings file.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-02 One hook contract for every AI coding tool](req-t13-02-one-hook-contract-for-every-ai-coding-tool.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-04 Personal settings are never written into the project](req-t13-04-personal-settings-are-never-written-into-the-project.md)
