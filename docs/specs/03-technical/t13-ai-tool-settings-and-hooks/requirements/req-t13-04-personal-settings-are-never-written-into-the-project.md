🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-04 Personal settings are never written into the project

# 📌 REQ-T13-04 Personal settings are never written into the project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must never write a person's local settings file at project scope (`.claude/settings.local.json`, and its equivalent in each other tool), must list it in `.gitignore`, and at global scope must write only its own keys into the user's settings and remove only them on uninstall ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)).

## 💭 Why

A person's local settings hold their own permissions and preferences, and sometimes a path or a token of their machine. Writing or committing them would spread one person's choices to the team, or leak them ([BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)). The user's global settings are shared by all their projects, so the harness may only add its own keys there.

## ☑️ Acceptance criteria

1. Given `hscaffold upgrade` at project scope, when it runs, then the local settings file keeps its hash, and `.gitignore` lists it.
2. Given global scope and a user's settings with their own keys, when the harness is installed, then its keys are added and the user's are kept; when `hscaffold uninstall --scope global` runs, then only the harness's keys are removed.
3. Given global scope, when the harness is installed, then no hook that calls the repository's own state (`guard-ownership`, `check-touched`, `sync-branches`) is written there ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
4. Given a person's colours, icons or machine limits, when they are set, then they go to their personal settings ([E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)), never to the tool's project settings.

## 📊 Measure

Local settings files written or committed by the harness: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F9 Team collaboration](../../../02-functional/f09-team-collaboration/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

A temporary project and a temporary home folder with a local settings file and user keys, installed, upgraded and uninstalled at both scopes; `git status` shows no local settings file.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-03 The settings file is managed key by key](req-t13-03-the-settings-file-is-managed-key-by-key.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-05 Settings of the agents in CI](req-t13-05-settings-of-the-agents-in-ci.md)
