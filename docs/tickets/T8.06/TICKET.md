# 🎫 T8.06: Reports and bugs filed through the project-management adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T8.06](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22) in [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Phase:** [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Sprint:** [S22](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22), no fixed dates: verdicts, reports and replay
- **Epic:** [E8.1 Fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#epics): the contracts of the fleet, personas and scenarios, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay

## 🔭 What it delivers

- The run report, with its counts, coverage, findings and cost by stage and model, in `src/hscaffold/module/qa/report/`, as [🖥️ S-F8-01 QA run report](../../specs/02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md).
- The filing of each bug, usability issue and ambiguity through the project-management adapter, or the file sink when there is none, in `src/hscaffold/module/qa/bug/`, as [📝 UC-F8-05 Report bugs and usability issues](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md) and [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations) (`file_issue` files once for a fingerprint).
- A stable fingerprint per finding, so that the same failure seen again adds an occurrence and files nothing new, as [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).
- Redaction of tokens, cookies and authorisation headers before any upload, as [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
- A cap on new items per run, 50 by default and configurable, with a flag when it is reached, as [📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md).
- Tests in `tests/module/qa/report/` and `tests/module/qa/bug/`.

## 📚 Features, use cases and business rules

- [🕵️ F8 QA persona fleet](../../specs/02-functional/f08-qa-persona-fleet/README.md)
- [📝 UC-F8-05 Report bugs and usability issues](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md)
- [📏 BR-F8-05 Bugs are filed through the project-management adapter](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)
- [📏 BR-F8-03 Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📏 BR-F8-02 Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [🗃️ E-F8-04 Bug report](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [🗃️ E-F8-03 Verdict](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🔀 FL-F8-01 QA run of a release](../../specs/02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [📌 REQ-T04-06 No tool: the roadmap in files only](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)

## 🏗️ Technical pages it builds on

- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md): the `ProjectToolAdapter` operations the filing calls, among them `file_issue`, which returns the same issue for one fingerprint.
- [🏗️ Repository layout](../../technical/layout.md): the `module` layer holds the features, `qa` among them.
- [🏗️ Architecture](../../technical/architecture.md): the `module` layer uses only the layers below it.
- [📌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the interface the fleet files through.

## 🖥️ Screens touched

- [🖥️ S-F8-01 QA run report](../../specs/02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md)

## 📊 Budgets touched

- [🕶️ Privacy](../../specs/05-non-functional/privacy.md#measure): a filed finding that quotes a token has it redacted before any upload (NFR-PRIV-05).
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): the same inputs give the same items filed once, and a second run creates no second item (NFR-REL-01, NFR-REL-02).

## ☑️ Acceptance criteria

1. **Given** two runs on the same inputs, **when** both are reported, **then** the same items are filed once with the same fingerprints and the second run files nothing new. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
2. **Given** a token planted in a sample evidence file, **when** the item is filed, **then** the token is absent from the filed text and the uploaded files. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
3. **Given** the cap set to 2 and 5 failing scenarios, **when** the report is made, **then** 2 items are filed and the report says the cap was reached. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
4. **Given** no project-management adapter, **when** the report is made, **then** the items are written to the file sink and the report says so. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
5. **Given** a bug with no specification citation, **when** it is filed, **then** it is refused and listed as unclassified. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
6. **Given** an item the team closed as "won't fix", **when** the finding fails again, **then** it is not reopened and the report lists it. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
7. **Given** each filed item, **when** it is read, **then** it names the command that replays it. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
8. **Given** a write to the project-management tool other than through the adapter or the file sink, **when** it is attempted, **then** it is refused. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))
9. **Given** a run, **when** its report is rendered, **then** it shows the counts, the coverage, the findings, the filed items with their replay commands and the cost by stage and model. ([📏 BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md), [📝 UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md))

## 🚫 Out of scope

- The script runner, the triage rules and the verdicts, see [T8.05](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The replay command `hscaffold qa replay`, see [T8.07](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s22).
- The project-management adapters themselves, see [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).
- The isolated runner and its checks, see [T8.04](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).

## 🧐 Assumptions

- The cap of 50 new items and its being configurable are (Proposed) in the roadmap row and in BR-F8-05: they are taken as the default and the setting `qa.max-new-items`.
- The command `hscaffold qa report --run <run-id> [--dry-run]`, the settings `qa.sink` and `qa.labels` and the ledger and run paths are (Proposed) in UC-F8-05: the roadmap row for T8.06 lists no command file, so the ticket delivers the modules and leaves the command to the plan.
- A test defect is never filed on the product's board (Proposed in UC-F8-05), and is kept as the most conservative option.
- Whether the interface already has every operation the fleet needs (find by fingerprint, add an occurrence, propose a close, reopen, read status) is for T4 to state (UC-F8-05): the ticket uses the operations the interface has and records any gap.
