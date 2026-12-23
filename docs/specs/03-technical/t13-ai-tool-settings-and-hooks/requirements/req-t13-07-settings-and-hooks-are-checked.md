🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-07 Settings and hooks are checked

# 📌 REQ-T13-07 Settings and hooks are checked

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must check the installed settings in CI and in `hscaffold doctor`: the file parses, every hook command is a hook of the catalogue, every hook of a module that is on is present, no allow entry is wider than the read-only list, and every deny entry of [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) is present.

## 💭 Why

A hook removed by hand, or an allow entry that lets an agent push, silently turns an enforced rule into advice. SimpleERP keeps a test of its settings (`tests/harness/wiring/test_harness_settings.py`) for each hook and for the allow list and the worktree base; the engine makes that check part of every project.

## ☑️ Acceptance criteria

1. Given a hook removed by hand, when the check runs, then it fails and names the hook and its module.
2. Given an allow entry that lets an agent push or merge, when the check runs, then it fails and names the entry.
3. Given a hook command that is not in the catalogue, when the check runs, then it fails and names it.
4. Given `hscaffold doctor`, when it runs, then its report has one line per settings file and scope ([S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)).
5. Given a clean installation, when the check runs, then it prints nothing and exits 0.

## 📊 Measure

Broken settings found by the check in the test fixtures: 100 %. False alarms on a clean installation: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

One fixture per failure above, for each adapter whose tool has a settings file; the check run in the generated CI pipeline.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-06 The status line](req-t13-06-the-status-line.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-08 The whole AI tool folder is set up by the engine](req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
