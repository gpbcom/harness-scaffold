🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-08 Adoption marks the team's own files team-owned

# 📏 BR-F2-08 Adoption marks the team's own files team-owned

**Status:** ✅ specified

## 🗣️ Statement

Every file already in a chosen AI coding tool's folder that the harness does not generate, is not an exception and does not clash with a harness file is kept as it is and listed in the manifest as team-owned, once scanned and confirmed in the adoption's preview.

## 💭 Why

An adopted project with skills, agents, commands or hook scripts of its own would otherwise fail its drift check in CI the day after adoption, with no valid way out ([REQ-T07-10](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)). Adoption is where those files are found, and the person who adopts is the one who knows them ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| The team's `.claude/skills/deploy/SKILL.md`, no harness skill of that name | Listed "kept, team-owned" in the preview; after confirmation, in the manifest with `owner: team` |
| The team's `.claude/hooks/lint.py` | Kept, team-owned, scanned: its commands and network use shown and asked about ([REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)) |
| The team's `.codex/agents/dba.toml` with Codex chosen | Kept, team-owned |
| The team's `.claude/skills/board/` | A clash: asked by [BR-F2-07](br-f2-07-a-name-clash-at-adoption-asks-the-person.md), not marked here |
| `.claude/settings.local.json` | Not listed: the person's own file ([REQ-T13-04](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)) |
| The team's `.claude/rules/style.md`, whose rules were all adopted as harness rules | Kept, team-owned; the preview offers to remove it after its backup, "keep" first |
| A file in the folder of a tool the project did not choose | Not touched and not listed |
| Adoption run again | Files already team-owned are unchanged; a new file is offered the same way |

## 📍 Applies to

[UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).

## 🚧 Exceptions

A file the person chooses to remove in the preview is backed up first ([BR-F2-01](br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)). Files at global scope are not marked: adoption backs them up as [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) A4 says, and nothing more.

## 🎛️ Configurable

No. A file can later be unmarked with `hscaffold own remove <path>` (Proposed name).

## ❓ Open questions

None.

---

⬅️ [BR-F2-07 A name clash at adoption asks the person](br-f2-07-a-name-clash-at-adoption-asks-the-person.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-09 Moving onto the engine never restarts a ticket](br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)
