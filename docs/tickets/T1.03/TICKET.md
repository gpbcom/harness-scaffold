# 🎫 T1.03: Overrides folder merged at generation

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.03](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04), no fixed dates (sprints are ordering groups, D33): Managed files and the adapter interface
- **Epic:** [E1.1 Managed files](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): Template rendering, the manifest, the overrides folder and the drift check

## 🔭 What it delivers

- The override of E-F3-02 and its folder, merged into the render at every generation, in `src/hscaffold/managed/` with its tests in `tests/managed/`, as [I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) (`merge_override(generated, override)`, an override at the same relative path as its target).
- A file added to the overrides folder replaces the generated one, or extends it when the override asks for it, as [REQ-T07-03](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md).
- Generating again keeps the override, and a generation never overwrites a file of the overrides folder, as [BR-F3-02](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md).

## 📚 Features, use cases and business rules

- [📌 REQ-T07-03 Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📏 BR-F3-02 An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📝 UC-F3-02 Customise a managed file through an override](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)
- [🗃️ E-F3-02 Override](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [📜 D15 Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)

## 🏗️ Technical pages it builds on

- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md): the capability whose overrides requirement the ticket builds, in `src/hscaffold/managed/`.
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md): the layout of the overrides folder, `merge_override` and `SEOverrideInvalid`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the merge of overrides in the engine; the preview that shows them is S-F3-01 of T1.10.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file and the same input gives the same bytes (NFR-REL-01, NFR-REL-02); override files changed by a generation: 0 (REQ-T07-03).

## ☑️ Acceptance criteria

1. **Given** a file at the same relative path in the overrides folder as a generated file, **when** the file is generated, **then** the override replaces the generated content, or extends it when the override asks for it. ([📏 BR-F3-02](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md), [📝 UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))
2. **Given** an override, **when** the generation runs again or a newer template is installed, **then** the merged file is rewritten and the override file is byte-identical. ([📏 BR-F3-02](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md), [📝 UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))
3. **Given** an override whose path leaves the overrides folder, whose encoding is not valid UTF-8 or whose merged result is not valid for a structured target, **when** it is read, **then** that file's render is skipped and the error names the file and the problem. ([📏 BR-F3-02](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md), [📝 UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))
4. **Given** an override whose target is no longer generated, **when** the generation runs, **then** it is kept and listed as an orphan, never deleted. ([📏 BR-F3-02](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md), [📝 UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))
5. **Given** the override file is deleted, **when** the generation runs, **then** the target file is the plain template again. ([📏 BR-F3-02](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md), [📝 UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))

## 🚫 Out of scope

- Template rendering, see [T1.01](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The manifest and the entry that records an override's path and the hash of the merged content, see [T1.02](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- The drift check, which tells an override from a hand edit, see [T1.04](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s04).
- `hscaffold upgrade`, the preview, `uninstall` and `doctor` (orphan listing, purge option), see [T1.10](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).

## 🧐 Assumptions

- The names and syntax marked Proposed in the specifications (`.hscaffold/overrides/`, the `extend` mode and its header, `project.overrides-dir`, `hscaffold override add`) are taken as written in I-T07-01 and E-F3-02 and are not final until the owner confirms them.
- The global-scope overrides folder (`~/.hscaffold/overrides/`) and the "needs review" state of an `extend` whose anchor is gone are Proposed, so they are left out of the acceptance criteria.
- The roadmap row names no budget, so the one budget linked is the repeatability page, which names T7 and F3 among the capabilities it serves.
- `docs/technical/` holds no design page yet (written in P9), so the technical pages are those of T7.
- The roadmap has no per-ticket anchor and no epic anchor, so the sprint anchor `#s04` and the `#epics` table are linked.
