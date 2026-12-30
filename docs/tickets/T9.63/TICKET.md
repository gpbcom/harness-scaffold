# 🎫 T9.63: Lessons and document checks

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.63](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates: the first ticket of every new epic.
- **Epic:** [E9.7](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements the bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist.

## 🔭 What it delivers

- The lessons page of a project, written only by its command, each lesson with an ID that never changes and closed only with its fix, a test that exists and a rule whose enforcers list that test, as [📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) requires.
- The `hscaffold rule lesson` commands (`add`, `update` and `list --open`) and the check of the page in `hscaffold rule check` (command names Proposed), as [📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) says.
- The icons check of [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md), one of the features [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) lists as already required and not yet built.
- The parity checklist rows of this area (`.claude/scripts/reports/lessons.py` and `.claude/scripts/docs/icons.py`) turned from `failing` to `carried`, their `xfail` marks removed, as [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) say.

## 📚 Features, use cases and business rules

- [📌 REQ-T07-12: The lessons page is written only by its command](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): "Every gap the harness of a project causes or lets through must be recorded the day it is met as one lesson of one generated page".
- [📌 REQ-T07-09: Every generated document takes its icons from one list](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md): each document takes its icons from "a single list in which an icon has one meaning and a meaning has one icon".
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): a parity checklist, "each item proved by a test".
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "Every gap met is a lesson of one page that only its command writes".
- [📝 UC-F7-05: Close a harness gap](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md): a gap is closed with "the fix, a test that fails without it, and the rule (new or changed) with its enforcers in the registry".
- [📏 BR-F7-01: Every rule has an enforcer that is not only an agent's reading](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md): the rule that lists a lesson's test is held by such an enforcer.
- [🗃️ E-F7-02: Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md): the registry entry, in `rules.registry-path`, where a closed lesson's test must be listed.

## 🏗️ Technical pages it builds on

- [🏗️ Parity checklist](../../technical/parity.md): the two rows of this area, both `failing`, and the rule that a row moves to `carried` with its `xfail` mark removed.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers, the entity folders and the templates in `conf/templates/<owner>/`.
- [🏗️ REQ-T07-12: The lessons page](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): the page `docs/tickets/LESSONS.md` and the setting `rules.lessons-file` (both Proposed).

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and neither the roadmap row nor the requirements give it a screen to build.

## 📊 Budgets touched

- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the lessons page is the same bytes and the checks give the same result on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a title, what was seen, what happened and its cause, **when** `hscaffold rule lesson add` runs, **then** the lessons page gets one lesson with the next free `L-<n>`, the day's date and the status open, in its summary table and its section. ([📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), [📝 UC-F7-05](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md))
2. **Given** a lesson with no test, a test that does not exist or a test that no rule lists among its enforcers, **when** `hscaffold rule lesson update <ID> --status closed` runs with a fix, **then** it exits 1 and changes nothing. ([📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), [📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-05](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md))
3. **Given** a lesson handled by a habit and no test, or one that records expected behaviour, **when** it is updated, **then** the first is "worked around", never closed, and the second is "by design". ([📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md))
4. **Given** a page edited by hand into another shape, a lesson that lacks a part (its proof included), an ID used twice, or a rule, skill or agent that cites an `L-<n>` the page does not hold, **when** `hscaffold rule check` runs, **then** it fails and names each problem. ([📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), [📝 UC-F7-05](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md))
5. **Given** lessons of several statuses, **when** `hscaffold rule lesson list --open` runs, **then** it prints the lessons not closed. ([📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md))
6. **Given** the same input, **when** the command that writes the page runs twice, **then** it writes the same bytes, and the page takes its icons from the one list. ([📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
7. **Given** a project with no lesson, **when** the harness is installed, **then** no lessons page is written until the first lesson. ([📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md))
8. **Given** a page whose heading lacks its icon, **when** the icons check runs, **then** it reports the heading. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
9. **Given** a page written before the icons, or by hand without them, **when** `hscaffold spec check` runs, **then** each heading is matched by its words, the page passes as it did and no page is rewritten. ([📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md))
10. **Given** the lessons and icons features built, **when** the parity suite runs, **then** the two rows of this area are `carried`, their tests passing with no `xfail` mark. ([📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md))

## 🚫 Out of scope

- The efficiency report that ranks the open lessons ([📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)) and its start gate, the gate being part of [T9.57](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The Git hooks and agent hooks, see [T9.62](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- Rewriting pages already written to give them icons: [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) says an upgrade never does.
- Removing the bootstrap harness, a step of its own outside [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- [📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) is proposed, waiting for the owner's confirmation of its "(Proposed)" items (the command name, the page path and `rules.lessons-file`): they are built as written.
- The specifications do not say which command runs the icons check nor which pages it reads. The parity test of the row expects `hscaffold spec check` to fail on a heading without its icon, while criterion 9 of [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) says such a page passes it. The most conservative option is to keep the verdict of `spec check` as today, to report missing icons from a check of its own, and to point the parity test at that check. The person confirms this when approving the plan.
- The second `xfail` test of `tests/e2e/parity/doc/test_icon.py`, which expects pages to get their icons back, is named by no parity row and contradicts the same criterion: it is left as it is.
- The roadmap row's paths do not name `src/hscaffold/module/rule/check/`, the rules configuration model, `conf/`, the harness command catalogue, `tests/e2e/parity/` or `docs/technical/parity.md`, which criteria 4 and 10 and the setting `rules.lessons-file` need: the ticket changes only what those need there.
- The row names no test folder for the icons check: its tests go in the folder that mirrors `src/hscaffold/module/rule/icon/`.
- The specifications name no icon for the statuses "worked around" and "by design" of a lesson: the icons of the one list are used where a meaning matches, and no new icon is chosen without the person.
