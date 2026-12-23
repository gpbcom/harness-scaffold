# 🎫 T7.06: Review and confirmation of the proposed rules

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.06](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S20](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20), no fixed dates (sprints are ordering groups): the inference, the review, the installation, the screen specifications and the importers
- **Epic:** [E7.2 Adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the review of the proposed rules and the installation with backups, ending in the adoption report

## 🔭 What it delivers

- The review step of the `adopt` flow, in `src/hscaffold/module/adoption/review/` with tests in `tests/module/adoption/review/`, as [UC-F2-06 Review and confirm the proposed rules](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) states.
- The review screen: rules grouped by source, each with its statement, citation, enforcers and status, and "(Proposed)" on inferred ones, as [S-F2-02 Rule review](../../specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md) states.
- The same rule found by several sources merged into one rule with all its sources, and a conflict of values kept as two rules the maintainer must decide, as [BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md) states.
- Unenforced rules marked with the word "unenforced", as [BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md) states.
- The maintainer's confirm, edit or reject saved after each choice in the review file, so an interrupted review resumes, as [UC-F2-06 Review and confirm the proposed rules](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) states in its postconditions and main flow, steps 4 to 8.
- Non-interactive mode: nothing is asked, the decisions are read from the review file, a rule with no decision stays `proposed` and is kept out, and the run exits with a message naming how many rules wait for review, as [REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and [BR-F2-03 An inferred convention stays "(Proposed)" until confirmed](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md) state.

## 📚 Features, use cases and business rules

- [📝 UC-F2-06 Review and confirm the proposed rules](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)
- [📏 BR-F2-03 An inferred convention stays "(Proposed)" until confirmed](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)
- [📏 BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [🗃️ E-F2-01 Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02 Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)

## 🏗️ Technical pages it builds on

- [Architecture](../../technical/architecture.md#the-six-layers): the `module` layer holds the `adoption` feature and uses only the layers below it.
- [Repository layout](../../technical/layout.md): `src/hscaffold/module/adoption/` and `tests/module/adoption/` are where the review module and its tests sit.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a terminal review in `src/hscaffold/module/adoption/` and changes no front end (`frontend/`).

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor UC-F2-06 gives it a measure, other than the "Proposed" usability note on 200 rules.

## ☑️ Acceptance criteria

1. **Given** a rule found by two sources, **when** the review opens, **then** it is shown once with both sources. ([📏 BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
2. **Given** a rejected rule, **when** the review ends, **then** the rule is not in the result. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
3. **Given** no TTY and a review file that confirms two rules and leaves one undecided, **when** the run ends, **then** the undecided rule stays `proposed` and is kept out, and the output names how many rules wait for review. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
4. **Given** an interrupted review, **when** the review runs again, **then** the saved decisions are shown and only the undecided rules are asked about. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
5. **Given** an edited rule, **when** it is saved, **then** the original statement and its source are kept and the edited text is the rule's statement. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
6. **Given** an unenforced rule, **when** it is shown, **then** it carries the word "unenforced", not only a colour. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
7. **Given** two rules with different values for one setting, **when** the review shows them, **then** they are flagged as a conflict, never merged, and the maintainer must pick one or reject both before continuing. ([📏 BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
8. **Given** an edited statement that is empty, **when** it is submitted, **then** it is refused and the message says what is allowed. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
9. **Given** an unreadable or invalid review file, **when** the review reads it, **then** the error names the field and the line and the file is not overwritten. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))
10. **Given** a summary the maintainer does not confirm, **when** the review ends, **then** nothing is installed, the review is kept and the run exits with a code that says it was cancelled. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-06](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md))

## 🚫 Out of scope

- The scan and the extracted-rule and rule-source models, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of the three deterministic sources, see [T7.02](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), [T7.03](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) and [T7.04](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The conventions inferred by an agent, see [T7.05](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The installation with backups, the manifest and the adoption report, see [T7.07](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).

## 🧐 Assumptions

- The review file `.hscaffold/adoption/review.yaml`, the `hscaffold adopt --review` flag and `--non-interactive` are Proposed in UC-F2-06; the ticket takes them as written.
- Non-interactive behaviour is Proposed in the roadmap row; the ticket installs no rule that was not confirmed, the most conservative option.
- The exit code of a cancelled run is not given by the specifications; the ticket picks a non-zero code different from success and records it in its plan.
- Merge by hand and split of a rule, and the matching key of BR-F2-05 (the enforcer's identity or the normalised statement), are Proposed; the roadmap row names only the merge of the same rule found by several sources, and merge by hand and split are built only if the plan keeps them.
- The roadmap row says the review "saves" the decisions; the ticket saves them to the review file after each choice, as UC-F2-06 says.
- The usability of 200 rules (collapsing groups, bulk actions, pagination) is Proposed in UC-F2-06 and has no measure; the ticket builds the bulk action by group only.
- The screen page S-F2-02 is named `s-f2-02-...` and so does not match the screen-page pattern of the ticket check (`s-f02-...`); its page is linked under "What it delivers", not under "Screens touched".
- The review and its tests are written against the models of T7.01; the ticket does not build them.
