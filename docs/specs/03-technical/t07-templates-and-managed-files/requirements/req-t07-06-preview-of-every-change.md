🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-06 Preview of every change

# 📌 REQ-T07-06 Preview of every change

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every command that writes managed files must show the person the changes it would make before it writes, and the preview must be built from the same plan as the write.

## 💭 Why

Nothing is written without the person's approval ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)): the built `upgrade` already writes nothing when no terminal can confirm (`src/hscaffold/module/lifecycle/upgrade/upgrade.py`), and the fourth criterion states what it does. Files the tool owns can change a team's agents and rules ([BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)). The preview is the mitigation of the P1 risk table, and it is the only place where a drifted file ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)), a lack of a tool ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) or an orphan override is shown before it matters. [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) is the screen.

## ☑️ Acceptance criteria

1. Given a change in a template or in `harness.yaml`, when `hscaffold upgrade` runs, then the preview lists the files to create, to change (with their differences), to remove, the drifted and missing files, the orphan overrides, and the number of unchanged files.
2. Given the preview is shown, when the person confirms, then exactly the listed files are written, and when the person declines, nothing is written and the exit code is `0`.
3. Given `--dry-run`, when the command runs, then it prints the preview, asks nothing, writes nothing and changes no manifest.
4. Given `--yes`, when the command runs, then the preview is printed and the files are written without a question, and a drifted file is skipped, named, and the exit code is `1` ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)). Given no terminal and no `--yes`, when the command runs, then the preview is printed naming `--yes`, nothing is written and the exit code is `1` ([BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md), [D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
5. Given nothing changed, when the command runs, then it prints "Already up to date." and writes nothing.
6. Given the preview and the write, when they are compared in a test, then the files written are the files listed, with the same content: both come from one change set ([I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)).
7. Given a person confirms a drifted file, when it is replaced, then a backup copy is saved first (Proposed: `.hscaffold/backups/<timestamp>/`).

## 📊 Measure

Files written that were not in the preview: 0. Commands that write with no preview: 0. Writes with no terminal and no `--yes`: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md).

## 🧪 Tests

A test compares the change set printed and the tree written for each case above, in interactive, `--yes`, `--dry-run` and no-terminal modes ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)), on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-05 Line endings and encodings right on every platform](req-t07-05-line-endings-and-encodings-right-on-every-platform.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-07 Three-way merge of an overridden managed file](req-t07-07-three-way-merge-of-an-overridden-managed-file.md)
