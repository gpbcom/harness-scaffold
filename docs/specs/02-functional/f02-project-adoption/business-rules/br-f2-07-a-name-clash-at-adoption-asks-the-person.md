🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-07 A name clash at adoption asks the person

# 📏 BR-F2-07 A name clash at adoption asks the person

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

When a file the team already has carries the name of a file the harness would write (a skill named `board`, an agent named `planner`), adoption never decides alone: the preview asks the person to keep the team's file as an override of the harness's, to rename it and keep it team-owned beside the harness's, or to replace it after its backup.

## 💭 Why

By [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) A5, a team file that matches a managed file in name becomes an override in `replace` mode: the team's version wins and the harness's skill is gone, with only the preview to tell. The team then loses a harness command without knowing it, or the harness overwrites a file the team relies on. Both are what [BR-F2-01](br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) and [D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) exist to prevent.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The team's `.claude/skills/board/SKILL.md` and the harness's `board` skill | Asked: rename (recommended, first), keep as override, or replace |
| The person picks "rename" | The team's skill moves to `.claude/skills/board-team/` (Proposed suffix), is listed team-owned ([BR-F2-08](br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md)), and the harness's `board` is written |
| The person picks "keep as override" | The team's file goes to `.hscaffold/overrides/` at the same path and wins over the harness's, as UC-F2-07 A5 does today, and the report names the harness command it hides |
| The person picks "replace" | The team's file is backed up, its hash checked, then the harness's is written ([BR-F2-01](br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)) |
| A renamed name is taken too | A number is added (`board-team-2`), and the preview shows the final name |
| `--yes` with no terminal | The recommended choice, rename, is applied, and the report lists each clash and its choice |
| No terminal and no `--yes` | Nothing is written; the preview lists each clash ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)) |
| A team file whose content is byte for byte the harness's | No clash: it becomes the managed file, with no question |

## 📍 Applies to

[UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), [E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md). The same question is asked when an upgrade starts to generate the path of a team-owned file ([REQ-T07-10](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)).

## 🚧 Exceptions

The tool's personal settings files ([REQ-T13-04](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)) never clash: the harness never writes them. A key-managed file is merged key by key, not asked about as a whole ([REQ-T07-11](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)).

## 🎛️ Configurable

The rename suffix can be changed under `adoption.rename-suffix` (Proposed). The question cannot be turned off.

## ❓ Open questions

None.

---

⬅️ [BR-F2-06 The inference agent only reads the code](br-f2-06-the-inference-agent-only-reads-the-code.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-08 Adoption marks the team's own files team-owned](br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md)
