🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-07 An upgrade shows its changes before it writes

# 📏 BR-F3-07 An upgrade shows its changes before it writes

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

`hscaffold upgrade` shows every change it would make before it writes anything, and writes only after the person confirms, or with `--yes` (or the CI way to confirm). With no terminal and no `--yes`, it prints the preview, writes nothing and exits with `1` (Proposed).

## 💭 Why

Files the tool owns can change a team's agents and rules. The preview is the mitigation named in the P1 risk table, and [REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) requires the preview of every change.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `hscaffold upgrade` in a terminal | Preview, then a question |
| `hscaffold upgrade --dry-run` | Preview, no question, no write |
| `hscaffold upgrade --yes` | Preview printed, then written without a question ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)) |
| No terminal and no `--yes` (Proposed) | Preview printed, naming `--yes`, nothing written, exit `1` |
| Nothing changed | "Already up to date.", nothing written |
| The person declines | Nothing written, exit `0` |

The rule is stated for every command that writes in [BR-F3-08](br-f3-08-nothing-is-written-without-the-person-s-approval.md), the owner's decision of 2026-12-11 ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)), which keeps this page's wording and the built behaviour of `upgrade`.

## 📍 Applies to

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md).

## 🚧 Exceptions

None. The first generation of a project by `init` is a creation, and shows its summary before it runs (F1).

## 🎛️ Configurable

Whether to ask: `--yes` (Proposed spelling) on the command line. The preview itself cannot be turned off.

## ❓ Open questions

None.

---

⬅️ [BR-F3-06 Uninstall removes only the files of the manifest](br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-08 Nothing is written without the person's approval](br-f3-08-nothing-is-written-without-the-person-s-approval.md)
