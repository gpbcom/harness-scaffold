# 🎫 T3.29: Three-way merge of an overridden managed file at upgrade

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.29](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.6 Packs, upgrades and approvals](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): packs from a Git repository, the generic language pack, the three-way merge of an overridden managed file, and every write approved by the person

## 🔭 What it delivers

- The three-way merge of an overridden managed file at upgrade, in `src/hscaffold/managed/three/way/merge/`, from the engine's previous render, its new render and the team's override, as [REQ-T07-07](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md#statement) states: both changes survive when they do not overlap.
- An overlap asked about and never resolved silently, the file being left as it was, as [BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md#statement) states.
- The merge shown in the preview of the upgrade, each merged file with its merged and its overlapping hunks, in `src/hscaffold/module/lifecycle/preview/`.
- The upgrade using the merge, in `src/hscaffold/module/lifecycle/upgrade/`, a file with no override upgrading as before.
- The tests in `tests/managed/three/way/merge/`, `tests/lifecycle/preview/` and `tests/lifecycle/upgrade/`.

## 📚 Features, use cases and business rules

- [📏 BR-F3-10 An overridden managed file is merged three ways](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)
- [📌 REQ-T07-07 Three-way merge of an overridden managed file](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)
- [📏 BR-F3-02 An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📝 UC-F3-01 Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
- [📝 UC-F3-02 Customise a managed file through an override](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F3-02 Override](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)
- [📌 REQ-T07-03 Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📌 REQ-T07-06 Preview of every change](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T07-07 Three-way merge of an overridden managed file](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md): the statement, the six criteria and the measure of the ticket, with its tests.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `managed/` holds the templates, rendering, manifest, overrides and drift, and a folder never repeats its parent's name.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the three-way merge engine in `managed/`, not a screen.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): overrides changed by a merge: 0, and overlaps resolved without the person's answer: 0 (REQ-T07-07, "Measure").
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems (REQ-T07-07, "Tests").

## ☑️ Acceptance criteria

1. **Given** an override that opts in to the merge, **when** `hscaffold upgrade` runs, **then** the file is rendered from the previous template, the new template and the override, and the result holds both changes where they do not overlap. ([📏 BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
2. **Given** a change of the engine and a change of the team on the same lines, **when** the merge runs, **then** it is not resolved: the overlap is shown with both sides and the recommended one first as a question, and the file is left as it was until the person answers. ([📏 BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
3. **Given** the preview, **when** it is shown, **then** it lists each merged file with its merged and its overlapping hunks. ([📏 BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
4. **Given** `--yes` and an overlap, **when** the command runs, **then** the file keeps the team's text, is named, and the exit code is `1` as for a drifted file. ([📏 BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
5. **Given** the override file, **when** the merge is done, whatever the answer, **then** the override file is byte-identical. ([📏 BR-F3-02](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md), [📝 UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))
6. **Given** the person declines the merge, or no terminal and no `--yes`, **when** the upgrade runs, **then** the managed file stays the override, the engine's unmerged changes are listed, and nothing is written. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))
7. **Given** a file with no override, or an override that does not opt in, **when** `upgrade` runs, **then** it behaves as before and the existing tests pass unchanged. ([📏 BR-F3-10](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), [📝 UC-F3-01](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md))

## 🚫 Out of scope

- Packs from a Git repository, see [T3.27](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- Every write approved by the person and never into the engine's own repository, see [T3.30](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The clarification question as a shared mechanism, see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Changes a project needs coming as one previewed change set, see [REQ-T07-08](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md).

## 🧐 Assumptions

- The override's opt-in key (`merge: three-way`) is Proposed in REQ-T07-07, while BR-F3-10 offers the merge for any overridden file in the preview; this ticket takes the opt-in as written in REQ-T07-07, to be confirmed by the owner.
- The roadmap row names the folders `src/hscaffold/managed/three/way/merge/`, `src/hscaffold/module/lifecycle/preview/` and `src/hscaffold/module/lifecycle/upgrade/`, while REQ-T07-07 names `tests/managed/merge/`; the roadmap's paths are taken.
- Where the two pages differ on `--yes` with an overlap, BR-F3-10 (team's text kept, listed, exit `1`) is taken, as the most conservative option.
- The preview's layout is that of S-F3-01, whose page does not detail merged hunks; the display of merged and overlapping hunks is taken from REQ-T07-07 criterion 3.
- The merge is not built on the clarification mechanism of T3.32; the overlap question is the minimum REQ-T07-07 criterion 2 states.
