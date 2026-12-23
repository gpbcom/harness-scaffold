🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F3-01 Upgrade preview

# 🖥️ S-F3-01 Upgrade preview

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🧭 Purpose

Lets the person see every change an upgrade would make to the managed files, and decide before anything is written ([BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)): files added, changed, removed or skipped, the overrides applied and the files edited by hand.

## 📍 Entry points

- `hscaffold upgrade`, after the render and before the write.
- `hscaffold upgrade --dry-run`, which stops after the screen.
- `hscaffold add` and `hscaffold remove` (Proposed), which show the same preview.

## 🖼️ Mock-up

```text
♻️ hscaffold upgrade  ·  project scope  ·  engine 0.3.0 -> 0.4.0

  Changes to 6 managed files (3 unchanged)

  ~ changed   .claude/agents/planner.md              template planner@0.3.0 -> 0.4.0
  ~ changed   .claude/agents/reviewer.md             override applied
  + added     .claude/skills/retro-spec/SKILL.md     module specs
  - removed   .claude/skills/old-skill/SKILL.md      no longer generated
  ⚠️ drifted  .claude/CLAUDE.md                      edited by hand, skipped
  ℹ️ orphan   .hscaffold/overrides/.claude/x.md      no managed file

  Overrides kept: 2     Scope: project     Manifest: .hscaffold/manifest.json

  ⚠️ 1 file needs your decision: .claude/CLAUDE.md (edited by hand).
  Replace it? A backup is saved to .hscaffold/backups/. [y/N]
  Write the changes? [y/N]
```

When packs or catalogues change, a block of their own follows the files ([UC-F3-08](../use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)), and an overridden file whose template changed shows the three-way merge, with its overlaps asked about ([BR-F3-10](../business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)):

```text
  Packs and catalogues
  ~ pack      workflow default 1.0.0 -> 1.1.0   steps: 1 added   turn limit: 40 -> 50
  ~ catalogue anthropic 2026.11 -> 2026.12      prices: 2 changed   models: 1 changed

  Merged three ways
  ~ merged    .claude/agents/reviewer.md         your line 3 and the engine's line 20 both kept
  ? overlap   .claude/agents/planner.md          line 12: keep your text (recommended), take the engine's, or edit
```

The wording and the backup folder are Proposed. The columns shown are the change, the path and the reason.

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Change marker (`+` `~` `-` `!` `?`) with its word | Output | | The word always accompanies the symbol |
| Path | Output | | Relative to the scope's root |
| Reason | Output | | Template version change, override applied, no longer generated, edited by hand |
| Replace this drifted file | Confirm, per file | No | Only for a drifted file; a backup is saved first (Proposed) |
| Merge the engine's changes into an overridden file | Confirm, per file | No | [BR-F3-10](../business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): without a yes, the file stays as it is today |
| Write the changes | Confirm | No | [BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) |

## 🕹️ Actions

- `y` confirms the question, `n`, Enter or Ctrl-C declines it: nothing is written.
- `--yes` answers the write question with yes, and every drifted-file question with no.
- `--dry-run` prints the screen and exits.

## ♻️ States

- **Loading:** a progress bar "Rendering templates" with the count of files ([REQ-T09-01](../../../03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)).
- **Nothing to change:** `Already up to date. 9 managed files, 2 overrides.`
- **Partial:** the list above, with the drifted files in a separate block, as shown.
- **Error:** `Error: harness.yaml, field ai-tools[0].scope: "local" is not a scope. Expected project or global.` followed by the command to run ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)); nothing is written.
- **Done:** `Written: 4 files. Removed: 1. Skipped: 1. Manifest updated.`

## ⌨️ Non-interactive mode

With `--yes`, the screen is printed as plain text, no question is asked, drifted files are skipped, and the exit code is `1` when a file was skipped ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)). With no TTY and no `--yes`, the screen is printed with a last line naming `--yes` (or the CI way to confirm), nothing is written and the exit code is `1` (Proposed). The `harness.yaml` key that replaces the question is not needed: the options are on the command line.

## 📟 Narrow terminals and plain output

Under 80 columns the path and the reason go on separate lines, the reason indented. With `NO_COLOR`, or with no TTY, there is no colour and no progress bar, only lines ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Every marker is a symbol and a word (`~ changed`, `! drifted`), never colour alone. Drifted files are in their own block. The output reads line by line for a screen reader, with no cursor movement when output is not a TTY.

## 🔗 Shown in

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) (its list is laid out alike), [FL-F3-01](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-01-upgrade-a-project.md), [FL-F3-02](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-02-install-the-harness-at-global-scope.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [S-F3-02 Doctor report](s-f3-02-doctor-report.md)
