🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-06 Project and global scopes

# 📌 REQ-T05-06 Project and global scopes

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every AI coding tool adapter must declare the scopes it supports, project and global, the root of each, and for each kind of file whether it may go to the global scope, and the engine must install, upgrade and uninstall only in the scope it is given.

## 💭 Why

[D24](../../../06-decisions/product/d24-project-or-global-scope.md): a team chooses to install the harness in the repository, shared with the team, or in the user's own configuration, serving every project of that user. What only makes sense in one repository must never be written globally, and the project must win over the global when both define a file of the same name.

## ☑️ Acceptance criteria

1. Given an adapter, when it is asked for its scopes, then it returns each scope it supports, the root of each, and the kinds of file that may go there.
2. Given a scope the adapter does not declare, when `ai-tools[].scope` asks for it, then `harness.yaml` is refused with the scope and the supported scopes named ([E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)).
3. Given `global` scope, when the harness is installed, then no kind marked repository-only (the specifications, the rule index and `enforcement.json`, the hooks that call repository scripts, the CI files) is written outside the project ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
4. Given the same file name at both scopes, when the adapter writes the files, then the project file is the one in force and `hscaffold doctor` lists each name present in both ([BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
5. Given a temporary home folder, when the global scope is installed on Windows, macOS and Linux, then the root resolves to the user's profile folder of the system and every file stays inside it.
6. Given `hscaffold upgrade --scope global` or `hscaffold uninstall --scope project`, when the command runs, then it reads and changes only that scope's manifest and files ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).

## 📊 Measure

Files written outside the root of the scope asked for: 0. Repository-only files at global scope: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

Contract tests of every adapter for the scopes, the kinds and the roots, with a temporary project and a temporary home folder, on Windows, macOS and Linux. A test sets both scopes with a file of the same name and checks the one in force.

## ❓ Open questions

None.

---

⬅️ [REQ-T05-05 Cursor](req-t05-05-cursor.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
