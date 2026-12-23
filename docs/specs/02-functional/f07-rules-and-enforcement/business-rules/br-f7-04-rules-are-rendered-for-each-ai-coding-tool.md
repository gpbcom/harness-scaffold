🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-04 Rules are rendered for each AI coding tool

# 📏 BR-F7-04 Rules are rendered for each AI coding tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The same rules are rendered into the instruction file of each chosen AI coding tool, by its adapter, as managed files listed in the manifest, and what a tool cannot load is degraded and reported, never silently dropped.

## 💭 Why

A team uses several AI coding tools ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)), and a rule written for one only would leave the others without it. Each tool reads its instructions from a different file, with different limits ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), [REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)), so each adapter owns its layout and the engine owns the rules. The rendered files are managed files ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)), so a hand edit is found by the drift check ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).

## 🔎 Examples

| Tool | Rendered into (Proposed) | Note |
| --- | --- | --- |
| Claude Code | `CLAUDE.md` and `.claude/rules/` | Project or global scope ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)) |
| Codex | `AGENTS.md` | |
| Gemini CLI | `GEMINI.md` | Project or global scope |
| Cursor | `.cursor/rules/` | Always-applied rules count toward the budget |
| A tool with a size limit lower than the index | A shortened render and a report naming what was cut | Never a silent cut |
| A tool not chosen | Nothing rendered | |

## 📍 Applies to

[UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) (the hooks are installed beside the instruction files).

## 🚧 Exceptions

A file the team keeps by hand in the overrides folder ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)) is merged in at each render, never overwritten.

## 🎛️ Configurable

Which tools: the `ai-tools` key. The scope of the files for a tool that supports both: `ai-tools.<tool>.scope` (Proposed key, [D24](../../../06-decisions/product/d24-project-or-global-scope.md)).

## ❓ Open questions

None.

---

⬅️ [BR-F7-03 A hook never fails on a missing tool](br-f7-03-a-hook-never-fails-on-a-missing-tool.md) · ⬆️ [Up](README.md) · ➡️ [BR-F7-05 Language rules come from the language packs](br-f7-05-language-rules-come-from-the-language-packs.md)
