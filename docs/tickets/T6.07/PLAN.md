# 🎫 T6.07: Customer issue forms and the approval label

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)
- [Git host interface](../../technical/interfaces/git-host.md#operations)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📏 BR-F6-05 One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📌 REQ-T03-01 One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [📌 REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [📌 REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)
- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📝 UC-F3-04 Check for hand-edited managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md#what-the-adapter-does)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [🕶️ Privacy](../../specs/05-non-functional/privacy.md)
- [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
<!-- /ticket:specs -->

## 📑 Summary

T6.07 plan: 16 tasks. It builds the customer issue forms and the approval label from UC-F6-07, keeping clear of the files T6.08 holds (host.py, the adapters, git-host.md, doctor.py, HarnessConfig, the lifecycle README).

- **Wave 1: tests (7 test-writers).**
  - K01: the models.
  - K02: the adapter's approval-label guard.
  - K03: form rendering per host: GitHub schema, config.yml, GitLab, Bitbucket and plain Git.
  - K04: an agent filing an issue, the board failure, and the module errors.
  - K05: the refused removal of the approval label, and the plannable rule.
  - K06: checks that the shipped templates and the board-issue section of app.yaml agree.
  - K07: init writing the forms and listing them in the manifest.
- **Wave 2: models, guard and data.**
  - K08: the models in model/module/board/issue/: CustomerIssueKind, IssueLabels, FiledCustomerIssue and IssueFormReport.
  - K09: ApprovalLabelGuard in extension/adapter/git/label/.
  - K10: the forms, a new config.yml and the GitLab templates in conf/templates/adapter/git/, plus a board-issue section in conf/app.yaml.
- **Wave 3: rendering.** K11 writes IssueFormRender, which renders a host's forms and the other templates in the same folder.
- **Wave 4: filing, approval and init.**
  - K12: CustomerIssueFiling and the SEIssue errors.
  - K13: IssueApproval.
  - K14: StepFiles.render_issue_forms, and the init CI step that writes the forms and lists them in the manifest.
- **Wave 5: READMEs (2 doc-writers).** K15 and K16 update the READMEs of module/board, model/module/board, module/setup, extension/adapter/git and conf.

**Blocker to settle:** K16 owns src/hscaffold/conf/README.md, which open tickets T5.09, T5.12 and T5.13 hold. It cannot be avoided: the templates must change for AC 6 and 7, and conf/ is not a container folder. T6.07 therefore waits for those three tickets (TKT-16).

The relayed request ("What are the running tickets? What tickets will start?") was for the coordinator, and nothing in this plan acts on it.

## 🧐 Assumptions

- The configuration keys `board.approval-label` (`needs-maintainer-approval`), `board.issue-labels` (`USER-REPORTED-BUG`, `USER-FEATURE-REQUEST`) and `board.issue-forms` (`true`) are Proposed in UC-F6-07, and the Proposed values are followed as the most conservative option.
- The exact rendering of the forms per host is Proposed in UC-F6-07. GitHub gets YAML issue forms and a configuration, GitLab gets Markdown issue templates, and a host or tool that offers less is reported as a degradation.
- The roadmap row names Bitbucket templates, while REQ-T03-04 says Bitbucket cannot render an issue form. The ticket renders what the host offers and reports the rest as a degradation a test can read, never skipping it silently.
- The approval label's colour and description are not set by the specifications. The adapter creates the label at first use with the ones the ticket chooses, noted in its plan.
- Adding the issue to the board's first column is done by the host's automation or the adapter, and a failure is repaired by `hscaffold board sync`, which UC-F6-07 names but the roadmap does not assign to this ticket. This ticket reports the failure and does not build the sync.
- The roadmap row names no design page of `docs/technical/` for the issue forms. The Git host interface page and the GitLab adapter page are the closest, and the use case carries the behaviour.
- File lock (TKT-16): K16 owns src/hscaffold/conf/README.md, which open tickets T5.09, T5.12 and T5.13 hold. The templates in conf/ must change for acceptance criteria 6 and 7. conf/ is not a container folder, so check_plan requires a task to own its README. T6.07 therefore waits for those three tickets. The plan avoids every file T6.08 holds: host.py, github.py, gitlab.py, bitbucket.py, plain.py, docs/technical/interfaces/git-host.md, docs/technical/adapters/github.md, HarnessConfig, module/lifecycle/README.md and doctor.py.
- TICKET.md places the templates in extension/adapter/git/<host>/templates/issue_forms/. The data-placement rule puts YAML only in conf/, and the folder-names rule refuses `issue_forms`. The templates therefore stay where they already are: src/hscaffold/conf/templates/adapter/git/github/form/ and gitlab/issue/.
- The GitHub adapter's issue_form_files lists only bug-report and feature-request, and github.py is held by T6.08. IssueFormRender therefore also renders every other template in the folder of a listed form, so form/config.yml becomes .github/ISSUE_TEMPLATE/config.yml. PipelineRender already renders its parts from the same folder this way. Once T6.08 merges, a follow-up may add `config` to ISSUE_FORMS.
- The configuration keys board.approval-label, board.issue-labels and board.issue-forms are Proposed in UC-F6-07. HarnessConfig is held by T6.08, so they cannot be added to harness.yaml now. Their Proposed values live in a `board-issue` section of conf/app.yaml, read as IssueLabels. board.issue-forms is not built: the forms are rendered wherever the host gives them.
- The specifications set no colour or description for the approval label. This plan picks the colour b60205, and the GitHub default colours d73a4a and a2eeef for the bug and feature labels. ensure_label has no description parameter, so no description is set.
- The Git host interface has no call that removes a label. The role guard is ApprovalLabelGuard in the adapter package (extension/adapter/git/label/), built on the adapter's caller. It raises the existing SEGitHostReservedError with the operation remove_approval_label and logs at ERROR, like check_caller. A person's removal goes through ProjectToolAdapter.remove_label, and a maintainer may also remove the label on the host itself.
- The project-management interface has no call that puts an existing host issue on the board. CustomerIssueFiling calls move_item with the host issue's address as the tool id and TicketState.BACKLOG as the first column. A degradation or an SEProjectToolError is reported in FiledCustomerIssue.board_problem and never raised. The repair by `hscaffold board sync` is out of scope, as TICKET.md says.
- On plain Git, IssueFormReport.off() is true and nothing is written. The `doctor` line that lists the feature as off, and the `upgrade` refresh of the forms, are left for a later ticket because doctor.py and module/lifecycle/README.md are held by T6.08. The forms are written by init's CI step and recorded in the manifest.
- The security policy link of config.yml is https://{{ site }}/{{ repository }}/security/policy, filled from git.site and git.repository. When either is unset, config.yml is not rendered: it goes to IssueFormReport.skipped with its reason and a WARNING, so a form that cannot be rendered is reported (UC-F6-07, Postconditions).
- The GitHub forms keep their labels literal. A test (K06) checks that they equal the catalogue's kind labels, so the adapter's existing tests of those templates keep passing.
- Bitbucket renders no issue form (REQ-T03-04). Its adapter's degradation is carried in IssueFormReport.degradation, which a test reads, instead of being skipped silently.
- The relayed user message ("What are the running tickets? What tickets will start?") was addressed to the coordinator and is not a task of this plan (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10) | 3 of 3 |
| 3 | [K11](#k11) | 1 of 1 |
| 4 | [K12](#k12), [K13](#k13), [K14](#k14) | 3 of 3 |
| 5 | [K15](#k15), [K16](#k16) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the issue models | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the adapter's approval-label guard | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the issue form rendering per host | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K04](#k04) Tests of filing a customer issue and of the issue errors | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the approval label: refusal and plannable | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the shipped issue templates and the board-issue catalogue | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K07](#k07) Tests of init writing the forms and listing them in the manifest | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) Models of the issue module | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15) |
| 2 | [K09](#k09) The adapter's approval-label guard | 🐍 implementer | [K02](#k02) | [K13](#k13), [K16](#k16) |
| 2 | [K10](#k10) Issue form templates and the board-issue catalogue | 🐍 implementer | [K03](#k03), [K06](#k06) | [K11](#k11), [K16](#k16) |
| 3 | [K11](#k11) Issue form rendering | 🐍 implementer | [K03](#k03), [K06](#k06), [K08](#k08), [K10](#k10) | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) |
| 4 | [K12](#k12) Filing a customer issue with the approval label, and the issue errors | 🐍 implementer | [K04](#k04), [K08](#k08), [K11](#k11) | [K15](#k15) |
| 4 | [K13](#k13) The approval label: guarded removal and the plannable rule | 🐍 implementer | [K05](#k05), [K08](#k08), [K09](#k09), [K11](#k11) | [K15](#k15) |
| 4 | [K14](#k14) Init writes the issue forms as managed files | 🐍 implementer | [K07](#k07), [K11](#k11) | [K16](#k16) |
| 5 | [K15](#k15) READMEs of the board module and its models | 📝 doc-writer | [K08](#k08), [K11](#k11), [K12](#k12), [K13](#k13) | none |
| 5 | [K16](#k16) READMEs of setup, the Git adapters and conf | 📝 doc-writer | [K09](#k09), [K10](#k10), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the issue models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the adapter's approval-label guard"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the issue form rendering per host"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of filing a customer issue and of the issue errors"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the approval label: refusal and plannable"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the shipped issue templates and the board-issue catalogue"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of init writing the forms and listing them in the manifest"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Models of the issue module"]:::implementer
    K09["K09 · 🐍 implementer<br/>The adapter's approval-label guard"]:::implementer
    K10["K10 · 🐍 implementer<br/>Issue form templates and the board-issue catalogue"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Issue form rendering"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Filing a customer issue with the approval label, and the issue errors"]:::implementer
    K13["K13 · 🐍 implementer<br/>The approval label: guarded removal and the plannable rule"]:::implementer
    K14["K14 · 🐍 implementer<br/>Init writes the issue forms as managed files"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>READMEs of the board module and its models"]:::doc_writer
    K16["K16 · 📝 doc-writer<br/>READMEs of setup, the Git adapters and conf"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K06 --> K10
  K03 --> K11
  K06 --> K11
  K08 --> K11
  K10 --> K11
  K04 --> K12
  K08 --> K12
  K11 --> K12
  K05 --> K13
  K08 --> K13
  K09 --> K13
  K11 --> K13
  K07 --> K14
  K11 --> K14
  K08 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K09 --> K16
  K10 --> K16
  K14 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the issue models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/issue/test_enums.py`
- `tests/model/module/board/issue/label/test_label.py`
- `tests/model/module/board/issue/filed/test_filed.py`
- `tests/model/module/board/issue/report/test_report.py`

**Done when:** `uv run ruff check tests/model/module/board/issue` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/model/module/board/issue -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of the four models of the issue module, before they exist, against the interface below.

- `test_enums.py`: one `TestEnums` class, the two members of `CustomerIssueKind` and their kebab-case values.
- One `Test<Model>` class per model, each with the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add tests for each rule of the interface:
  - IssueLabels: its kebab-case aliases (`approval-label`...), the colour normalised from `#B60205` to `b60205`, an approval label equal to a kind label refused, and `label_of` and `colour_of` for both kinds.
  - FiledCustomerIssue: empty or duplicate labels refused, a non-bool flag refused, `on_board` true with a `board_problem` refused.
  - IssueFormReport: unsorted or duplicate paths refused, an empty skipped reason refused, and `off()` true only for a degradation with `off=True`.
- Assert the specific exception every time (`pytest.raises(SEIssueLabelsInvalidColour)`). Use `pytest.mark.parametrize` for cases of one behaviour. No `unittest.mock`, no `__init__.py`, and test names that read as sentences.

Specifications: UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), its configuration keys `board.approval-label` and `board.issue-labels`; E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md); BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md); D37 and D38 as AGENT.md states them (Pydantic models, kebab-case data names). The models are in `model/module/board/issue/`, as in the repository layout (docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Models, package hscaffold.model.module.board.issue. They are Pydantic models with ConfigDict(extra="forbid", frozen=True), and import only hscaffold.model and hscaffold.core.exception. They never log. Every field has Field(description=...) and a validate_&lt;field> validator in mode="before" that raises its own exception. None becomes the default.

- hscaffold.model.module.board.issue.enums
  - @unique class CustomerIssueKind(StrEnum): BUG = "bug", FEATURE = "feature".

- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), the board-issue section of conf/app.yaml.
  - Config: ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True). Each field has a kebab-case alias.
  - COLOUR_PATTERN: ClassVar[str] = r"^[0-9a-f]{6}$"
  - approval_label: str, alias "approval-label", default "needs-maintainer-approval"
  - approval_colour: str, alias "approval-colour", default "b60205"
  - bug_label: str, alias "bug-label", default "USER-REPORTED-BUG"
  - bug_colour: str, alias "bug-colour", default "d73a4a"
  - feature_label: str, alias "feature-label", default "USER-FEATURE-REQUEST"
  - feature_colour: str, alias "feature-colour", default "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str: bug_label for BUG, feature_label for FEATURE, through match/case.
  - def colour_of(self, kind: CustomerIssueKind) -> str: bug_colour or feature_colour, the same way.
  - Rules:
    - A label is a stripped, non-empty string, else SEIssueLabelsInvalidLabel.
    - A colour is six hexadecimal digits: a leading "#" is removed and upper case is lowered. Anything else raises SEIssueLabelsInvalidColour.
    - A model_validator(mode="after") raises SEIssueLabelsDuplicateLabel when the approval label equals the bug or the feature label.
- hscaffold.model.module.board.issue.label.exception re-exports, in a sorted __all__, the classes of label/exception/issue_labels_exceptions.py:
  - SEInvalidIssueLabelsException(SEInvalidModelException), from hscaffold.core.exception
  - SEIssueLabelsDuplicateLabel, SEIssueLabelsInvalidColour and SEIssueLabelsInvalidLabel, each a subclass of SEInvalidIssueLabelsException

- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)
  - issue: GitIssue, from hscaffold.model.extension.adapter.git.issue.issue
  - kind: CustomerIssueKind
  - labels: List[str]: a non-empty list of stripped, non-empty strings with no duplicates, else SEFiledCustomerIssueInvalidLabels
  - awaiting_approval: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag
  - on_board: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag
  - board_problem: Optional[str] = None: stripped and non-empty when given, else SEFiledCustomerIssueInvalidBoardProblem
  - A model_validator(mode="after") raises SEFiledCustomerIssueBoardMismatch when on_board is True and board_problem is set.
- hscaffold.model.module.board.issue.filed.exception re-exports, in a sorted __all__, the classes of filed/exception/filed_customer_issue_exceptions.py:
  - SEInvalidFiledCustomerIssueException(SEInvalidModelException)
  - SEFiledCustomerIssueBoardMismatch, SEFiledCustomerIssueInvalidBoardProblem, SEFiledCustomerIssueInvalidFlag and SEFiledCustomerIssueInvalidLabels, each a subclass of SEInvalidFiledCustomerIssueException

- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel), what rendering the issue forms of a host gave.
  - host: str: the Git host adapter's ID, stripped and non-empty, else SEIssueFormReportInvalidHost
  - paths: List[str] = []: the relative POSIX paths rendered, sorted, unique and non-empty, else SEIssueFormReportInvalidPaths
  - skipped: Dict[str, str] = {}: each form path not rendered, with its reason. Both are non-empty strings, else SEIssueFormReportInvalidSkipped.
  - degradation: Optional[Degradation] = None: Degradation is from hscaffold.model.extension.adapter.git.degradation.degradation.
  - def off(self) -> bool: True when degradation is set and degradation.off is True.
- hscaffold.model.module.board.issue.report.exception re-exports, in a sorted __all__, the classes of report/exception/issue_form_report_exceptions.py:
  - SEInvalidIssueFormReportException(SEInvalidModelException)
  - SEIssueFormReportInvalidHost, SEIssueFormReportInvalidPaths and SEIssueFormReportInvalidSkipped, each a subclass of SEInvalidIssueFormReportException

### <a id="k02"></a>K02: Tests of the adapter's approval-label guard

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/git/label/test_label.py`

**Done when:** `uv run ruff check tests/extension/adapter/git/label` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/extension/adapter/git/label -n 2` fails only because `hscaffold.extension.adapter.git.label.label` does not exist yet.

**Brief:**

Write the tests of `ApprovalLabelGuard`, before it exists, against the interface below, in one `TestApprovalLabelGuard` class.

Build the guard on the real plain Git adapter of `src/hscaffold/extension/adapter/git/plain/plain.py`. Give it a `GitConfig` and the caller each test needs: no stand-in and no network.

Cover:

- an agent (`GitCaller.AGENT`) calling the removal of the approval label is refused with `SEGitHostReservedError`, whose operation is `remove_approval_label`;
- the refusal is logged at `ERROR`, read with pytest's `caplog`;
- a person (any `GitCaller` member other than `AGENT`) passes;
- an agent removing another label passes;
- a label with spaces around it is compared stripped.

Specifications:

- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);
- UC-F6-07, error flow 5a and acceptance criterion 3 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md);
- the reserved operations of docs/technical/interfaces/git-host.md;
- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).

This covers acceptance criterion 4 of TICKET.md.

Interface (the tests and the code meet on it): Adapter guard

- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard, the role guard of a Git host adapter that keeps the approval label for a person.
  - OPERATION: ClassVar[str] = "remove_approval_label"
  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None. GitHostAdapter is from hscaffold.extension.adapter.git.host. The constructor stores adapter, label (stripped) and logger, as self.logger = logger if logger else getLogger(__name__).
  - def check_removal(self, label: str) -> None
    - Raises SEGitHostReservedError(self.adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and self.adapter.caller == GitCaller.AGENT. GitCaller is from hscaffold.model.extension.adapter.git.enums.
    - Any other caller or label passes, with a DEBUG log.

### <a id="k03"></a>K03: Tests of the issue form rendering per host

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/board/issue/form/form/conftest.py`
- `tests/module/board/issue/form/form/test_github.py`
- `tests/module/board/issue/form/form/test_gitlab.py`
- `tests/module/board/issue/form/form/test_off.py`

**Done when:** `uv run ruff check tests/module/board/issue/form` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/board/issue/form -n 2` fails only because `hscaffold.module.board.issue.form.form` and the models do not exist yet.

**Brief:**

Write the tests of `IssueFormRender`, before it exists, against the interface below. Use one Test class per file: `TestGitHubForms`, `TestGitLabForms` and `TestFormsOff`.

Build a real `HarnessConfig` per host in `conftest.py`. Use the real `AdapterLookup` and the shipped templates of `src/hscaffold/conf/templates/adapter/git/`. Make no network call, and use no `unittest.mock`.

- **GitHub**, with `git.site` and `git.repository` set:
  - `render` gives `.github/ISSUE_TEMPLATE/bug-report.yml`, `feature-request.yml` and `config.yml`.
  - Each parses with `yaml.safe_load` and passes the issue form schema, checked in the test:
    - a form has `name`, `description` and a list `body`; each body item has a `type` among markdown, textarea, input, dropdown and checkboxes, and an `id` where the type needs one;
    - the configuration has a bool `blank_issues_enabled`, and `contact_links` items with `name`, `url` and `about`.
  - The bug form:
    - requires the description textarea;
    - has two required confirmations: not reported yet, and no secret and no personal data;
    - its text warns against secrets and personal data and says to mask logs and screenshots.
  - The configuration has `blank_issues_enabled: false` and a contact link whose url ends with `/security/policy` and holds the repository.
  - The forms' `labels` equal `IssueLabels().label_of(kind)`.
  - Without `git.repository`, `report` lists `config.yml` under `skipped` with a reason, and renders the two forms.
- **GitLab:** `.gitlab/issue_templates/bug.md` and `feature.md` are rendered, warn against secrets and personal data, and carry the kind label of `IssueLabels`.
- **Off:**
  - with `git.host: plain`, `render` gives nothing and `report(...).off()` is true (acceptance criterion 8);
  - with Bitbucket, nothing is rendered, `report(...).degradation` is set and `off()` is false: a degradation a test can read, never a silent skip.
- `origins` gives the adapter ID and the template id of each path.

Specifications:

- UC-F6-07, flows A2, A3 and A4 and acceptance criteria 1, 5, 6 and 7 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- REQ-T03-01 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md), REQ-T03-02 (req-t03-02-github.md), REQ-T03-03 (req-t03-03-gitlab.md), REQ-T03-04 (req-t03-04-bitbucket.md) and REQ-T03-05 (req-t03-05-plain-git-with-the-hosting-features-off.md), all in docs/specs/03-technical/t03-git-host-adapters/requirements/;
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);
- the privacy budget (docs/specs/05-non-functional/privacy.md);
- the GitLab adapter page (docs/technical/adapters/gitlab.md).

This covers acceptance criteria 1, 6, 7 and 8 of TICKET.md.

Interface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra="forbid"):

- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = "bug", FEATURE = "feature".
- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.
  - approval_label: str = "needs-maintainer-approval"
  - approval_colour: str = "b60205"
  - bug_label: str = "USER-REPORTED-BUG"
  - bug_colour: str = "d73a4a"
  - feature_label: str = "USER-FEATURE-REQUEST"
  - feature_colour: str = "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str
  - def colour_of(self, kind: CustomerIssueKind) -> str
- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel)
  - host: str
  - paths: List[str] = [], sorted and unique
  - skipped: Dict[str, str] = {}, each path with its reason
  - degradation: Optional[Degradation] = None, from hscaffold.model.extension.adapter.git.degradation.degradation
  - def off(self) -> bool: True when degradation is set and degradation.off

Module

- hscaffold.module.board.issue.form.form: class IssueFormRender, which renders the issue forms of the configured Git host.
  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
    - AdapterLookup is from hscaffold.extension.adapter.lookup.lookup; a new one is made when lookup is None.
    - labels defaults to IssueLabels.model_validate(AppConfigFile().section("board-issue")), with AppConfigFile from hscaffold.core.config.app.file.
  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
    - Returns the text of each path, and the (adapter ID, template id, kind) of each path. HarnessConfig is from hscaffold.model.core.config.harness.config.config, and ManagedFileKind from hscaffold.model.core.file.enums.
    - Both are empty when issue_form_files() returns a Degradation.
  - def report(self, config: HarnessConfig) -> IssueFormReport
  - How it renders:
    - It takes the adapter from lookup.git_host(config), and the files from adapter.issue_form_files().
    - The templates folder is AppConfigFile().templates_of(Path(inspect.getfile(type(adapter)))).
    - Each listed PipelineFile is rendered with TemplateRenderer().fill. So is every other file in the folder of a listed template, not searching deeper, written to the folder of that form's path under its own name; on GitHub, form/config.yml becomes .github/ISSUE_TEMPLATE/config.yml.
    - The fill values are "bug-label", "feature-label" and "approval-label" from IssueLabels, plus "site" and "repository" from config.git, given only when set.
    - A template that needs a value that is not set is not rendered. It goes to IssueFormReport.skipped with its reason, logged at WARNING.
    - Each text is normalised by TextFile().normalise and ends with one line feed.
    - No content of a file is logged, and the code has no branch on a host's name.

### <a id="k04"></a>K04: Tests of filing a customer issue and of the issue errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/board/issue/filing/conftest.py`
- `tests/module/board/issue/filing/stand_in_host.py`
- `tests/module/board/issue/filing/stand_in_tool.py`
- `tests/module/board/issue/filing/test_filing.py`
- `tests/module/board/issue/exception/test_issue_errors.py`

**Done when:** `uv run ruff check tests/module/board/issue/filing tests/module/board/issue/exception` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/board/issue/filing tests/module/board/issue/exception -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of `CustomerIssueFiling` and of the module's errors, before they exist, against the interface below.

**Stand-ins**, one class each:

- `stand_in_host.py`: a subclass of the plain Git adapter of `src/hscaffold/extension/adapter/git/plain/plain.py`. It overrides `ensure_label` and `create_issue` to record their calls and return a `GitIssue`. It can be set to return a Degradation, or to raise `SEGitHostUnreachableError`.
- `stand_in_tool.py`: a concrete `ProjectToolAdapter` whose `move_item` records the tool id and the `TicketState`. It can be set to return a pm Degradation, or to raise an `SEProjectToolError` subclass. Every other operation returns a degradation.

**`TestCustomerIssueFiling`:**

- an agent's issue (caller `GitCaller.AGENT`) is created with the kind label and the approval label, both ensured with their colours first;
- the result has `awaiting_approval` true, and the board got `move_item(issue.address, TicketState.BACKLOG)`, the first column (acceptance criterion 3);
- a person's issue carries no approval label;
- the tool down (it raises, or it degrades) still gives the created issue, with `on_board` false, `board_problem` set and a WARNING log (acceptance criterion 9);
- with no tool, `on_board` is false and `board_problem` is None;
- a host degradation raises `SEIssueFilingUnavailable`;
- a refused or unreachable host raises `SEIssueFilingFailed`, with the cause kept.

**`TestIssueErrors`:** the base `SEIssueError` subclasses `SEBoardError`, each error subclasses it, and the `exception` package re-exports them in a sorted `__all__`.

Specifications:

- UC-F6-07, flow A1, error flow 4a and acceptance criteria 2 and 9 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);
- BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the board call writes no tracked file;
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);
- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).

This covers acceptance criteria 3 and 9 of TICKET.md.

Interface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra="forbid"):

- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = "bug", FEATURE = "feature".
- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.
  - approval_label: str = "needs-maintainer-approval"
  - approval_colour: str = "b60205"
  - bug_label: str = "USER-REPORTED-BUG"
  - bug_colour: str = "d73a4a"
  - feature_label: str = "USER-FEATURE-REQUEST"
  - feature_colour: str = "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str
  - def colour_of(self, kind: CustomerIssueKind) -> str
- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)
  - issue: GitIssue
  - kind: CustomerIssueKind
  - labels: List[str]
  - awaiting_approval: bool
  - on_board: bool
  - board_problem: Optional[str] = None
  - on_board True with a board_problem is refused.

Module errors

- hscaffold.module.board.issue.exception re-exports, in a sorted __all__, the classes of exception/issue_errors.py:
  - SEIssueError(SEBoardError), with SEBoardError from hscaffold.module.board.exception; EXIT_CODE is inherited, ExitCode.FAILURE
  - SEIssueFilingFailed(SEIssueError)
  - SEIssueFilingUnavailable(SEIssueError)
  - Each is built as SEXxx(cause: str, action: str), like every SEError.

Module

- hscaffold.module.board.issue.filing.filing: class CustomerIssueFiling, which files a customer issue through the Git host adapter and puts it in the first column of the board.
  - def __init__(self, host: GitHostAdapter, tool: Optional[ProjectToolAdapter] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
    - GitHostAdapter is from hscaffold.extension.adapter.git.host, and ProjectToolAdapter from hscaffold.extension.adapter.pm.tool.
    - labels defaults to IssueLabels.model_validate(AppConfigFile().section("board-issue")).
  - def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue
    1. The labels are [labels.label_of(kind)], plus labels.approval_label when host.caller == GitCaller.AGENT.
    2. host.ensure_label(name, colour) runs for each label, with labels.colour_of(kind) or approval_colour. A returned Degradation is logged at WARNING and the filing goes on.
    3. host.create_issue(title, body, labels):
       - a Degradation raises SEIssueFilingUnavailable, after an ERROR log;
       - an SEGitHostError raises SEIssueFilingFailed from it, after an ERROR log. SEGitHostError is the base of SEGitHostRefusedError and SEGitHostUnreachableError, from hscaffold.model.extension.adapter.git.exception.
    4. With a tool, tool.move_item(created.address, TicketState.BACKLOG) runs, with TicketState from hscaffold.model.extension.adapter.pm.enums:
       - a BoardItem gives on_board True;
       - a pm Degradation, or an SEProjectToolError from hscaffold.model.extension.adapter.pm.exception, gives on_board False and board_problem set to the reason or the error's cause, logged at WARNING and never raised.
       - With no tool, on_board is False and board_problem is None.
    5. awaiting_approval is True when the approval label is among the labels.
    6. The created issue is logged at INFO, with its number.

### <a id="k05"></a>K05: Tests of the approval label: refusal and plannable

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/board/issue/approval/stand_in_tool.py`
- `tests/module/board/issue/approval/test_approval.py`

**Done when:** `uv run ruff check tests/module/board/issue/approval` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/board/issue/approval -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of `IssueApproval`, before it exists, against the interface below, in one `TestIssueApproval` class.

- Use the real plain Git adapter of `src/hscaffold/extension/adapter/git/plain/plain.py`, built with the caller each test needs.
- `stand_in_tool.py` holds one concrete `ProjectToolAdapter`. It records `remove_label` calls and gives the stand-in board items; every other operation returns a degradation. Use no `unittest.mock`.

Cover:

- the agent role calling `remove` raises `SEGitHostReservedError`, logs the refusal at ERROR, and never reaches the tool's `remove_label` (acceptance criterion 4);
- a person's `remove` calls `remove_label(tool_id, approval_label)` and returns its result;
- `plannable` is False for a `BoardItem` whose labels hold the approval label;
- `plannable` is True once a maintainer has removed it (acceptance criterion 5);
- a different label does not block planning.

Specifications:

- UC-F6-07, main flow steps 5 and 6, error flow 5a and acceptance criteria 3 and 4 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);
- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);
- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).

Interface (the tests and the code meet on it): Models used

- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.
  - approval_label: str = "needs-maintainer-approval"
  - approval_colour: str = "b60205"
  - bug_label: str = "USER-REPORTED-BUG"
  - bug_colour: str = "d73a4a"
  - feature_label: str = "USER-FEATURE-REQUEST"
  - feature_colour: str = "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str
  - def colour_of(self, kind: CustomerIssueKind) -> str

Adapter guard

- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard
  - OPERATION: ClassVar[str] = "remove_approval_label"
  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None
  - def check_removal(self, label: str) -> None
    - Raises SEGitHostReservedError(adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and adapter.caller == GitCaller.AGENT.
    - Any other case passes.

Module

- hscaffold.module.board.issue.approval.approval: class IssueApproval, the approval label of the issues an agent files.
  - def __init__(self, host: GitHostAdapter, tool: ProjectToolAdapter, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
    - labels defaults to IssueLabels.model_validate(AppConfigFile().section("board-issue")).
  - def plannable(self, item: BoardItem) -> bool
    - True when labels.approval_label is not in item.labels. BoardItem is from hscaffold.model.extension.adapter.pm.board.item.item.
  - def remove(self, tool_id: str) -> Optional[Degradation]
    - First ApprovalLabelGuard(host, labels.approval_label).check_removal(labels.approval_label), which raises SEGitHostReservedError for an agent.
    - Then it returns tool.remove_label(tool_id, labels.approval_label), logged at INFO. Degradation is the pm one, from hscaffold.model.extension.adapter.pm.degradation.degradation.

### <a id="k06"></a>K06: Tests of the shipped issue templates and the board-issue catalogue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/board/issue/form/test_template.py`

**Done when:** `uv run ruff check tests/module/board/issue/form/test_template.py` prints no error, `uv run pytest tests/convention -n 2` passes, and the test fails only on the missing `IssueLabels` module, the missing `board-issue` section and the template content still to be written.

**Brief:**

Write one `TestIssueTemplates` class. It reads the shipped files directly, with no engine class but `IssueLabels` and `AppConfigFile`.

- The `board-issue` section of `src/hscaffold/conf/app.yaml` validates as `IssueLabels`, with the Proposed defaults of UC-F6-07: `needs-maintainer-approval`, `USER-REPORTED-BUG` and `USER-FEATURE-REQUEST`.
- `conf/templates/adapter/git/github/form/bug-report.yml`, `feature-request.yml` and `config.yml` exist.
- The `labels` of each GitHub form equal the catalogue's kind label.
- Every GitHub form's first markdown block names secrets and personal data, and says to mask logs and screenshots.
- `config.yml` holds `blank_issues_enabled: false` and a `{{ site }}`/`{{ repository }}` placeholder in its security link.
- `conf/templates/adapter/git/gitlab/issue/bug.md` and `feature.md` warn against secrets and personal data, and carry the catalogue's kind label in their `/label` quick action.

Specifications:

- UC-F6-07, "Commands and configuration", main flow step 2 and flow A4 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- the privacy budget (docs/specs/05-non-functional/privacy.md);
- REQ-T03-02 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md) and REQ-T03-03 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md);
- D38: data placement and kebab-case keys, as AGENT.md states it.

Interface (the tests and the code meet on it): Models used

- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = "bug", FEATURE = "feature".
- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.
  - approval_label: str, alias "approval-label", default "needs-maintainer-approval"
  - approval_colour: str, alias "approval-colour", default "b60205"
  - bug_label: str, alias "bug-label", default "USER-REPORTED-BUG"
  - bug_colour: str, alias "bug-colour", default "d73a4a"
  - feature_label: str, alias "feature-label", default "USER-FEATURE-REQUEST"
  - feature_colour: str, alias "feature-colour", default "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str
  - def colour_of(self, kind: CustomerIssueKind) -> str

Catalogue

- The section is read as AppConfigFile().section("board-issue"), with AppConfigFile from hscaffold.core.config.app.file.

### <a id="k07"></a>K07: Tests of init writing the forms and listing them in the manifest

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/step/file/test_issue_form.py`
- `tests/module/setup/generation/step/performer/test_issue_form.py`

**Done when:** `uv run ruff check tests/module/setup/generation/step` prints no error, `uv run pytest tests/convention -n 2` passes, and the two new files fail only because `render_issue_forms` and the CI-step wiring do not exist yet, while the other tests of `tests/module/setup/generation/step` still pass.

**Brief:**

Write the tests of the init wiring, before it exists, against the interface below. Follow the existing `tests/module/setup/generation/step/file/test_pipeline.py` and `tests/module/setup/generation/step/performer/test_performer.py` in a `tmp_path` project.

- `TestStepFilesIssueForms`:
  - on GitHub, `StepFiles.render_issue_forms` gives a `ManagedFile` for each form path;
  - `StepFiles.write` then writes them, and the scope's `.hscaffold/manifest.json` (read with `ManifestFile().read`) lists each path with its hash (acceptance criterion 2);
  - with plain Git it gives an empty list, so nothing is written (acceptance criterion 8);
  - after a form file is edited by hand, its bytes no longer match the hash the manifest holds, the drift UC-F3-04 checks.
- `TestPerformerIssueForms`: the CI step of a GitHub project writes the issue forms beside the pipeline, and the manifest lists them.

Specifications:

- UC-F6-07, "Files written" and acceptance criteria 1 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md);
- REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md).

This covers acceptance criterion 2 of TICKET.md.

Interface (the tests and the code meet on it): Module used

- hscaffold.module.board.issue.form.form: class IssueFormRender
  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
    - Returns the text of each form path, and the (adapter ID, template id, kind) of each. Both are empty when the host degrades issue_form_files.
  - def report(self, config: HarnessConfig) -> IssueFormReport

Setup wiring

- hscaffold.module.setup.generation.step.file.file: StepFiles gains one sync public method, after render_pipeline:
  - def render_issue_forms(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
    - It calls IssueFormRender(self.lookup).render(config). When that gives no text, it logs at DEBUG and returns [].
    - Otherwise it returns self._merge(config, texts, origins, scope_root), sorted by path. ManagedFile is from hscaffold.model.engine.managed.file.file.
- hscaffold.module.setup.generation.step.performer.performer: the CI step (SetupStepKind.CI) writes the files of render_issue_forms with self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file) after the pipeline, through a new sync private helper _issue_forms(self, project_root: Path) -> None. The manifest of the project scope therefore lists them. No new public method.

### <a id="k08"></a>K08: Models of the issue module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/issue/__init__.py`
- `src/hscaffold/model/module/board/issue/enums.py`
- `src/hscaffold/model/module/board/issue/label/__init__.py`
- `src/hscaffold/model/module/board/issue/label/label.py`
- `src/hscaffold/model/module/board/issue/label/exception/__init__.py`
- `src/hscaffold/model/module/board/issue/label/exception/issue_labels_exceptions.py`
- `src/hscaffold/model/module/board/issue/filed/__init__.py`
- `src/hscaffold/model/module/board/issue/filed/filed.py`
- `src/hscaffold/model/module/board/issue/filed/exception/__init__.py`
- `src/hscaffold/model/module/board/issue/filed/exception/filed_customer_issue_exceptions.py`
- `src/hscaffold/model/module/board/issue/report/__init__.py`
- `src/hscaffold/model/module/board/issue/report/report.py`
- `src/hscaffold/model/module/board/issue/report/exception/__init__.py`
- `src/hscaffold/model/module/board/issue/report/exception/issue_form_report_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/issue -n 2` passes, `uv run ruff check src/hscaffold/model/module/board/issue` and `uv run mypy src/hscaffold/model/module/board/issue` print no error, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the models of the interface below, so that K01's tests pass.

Follow the Pydantic rules of AGENT.md:

- every field has `Field(description=...)` and a `validate_<field>` validator in `mode="before"`, with no `@classmethod`;
- reject `bool` where a number or a string is expected, strip strings and refuse empty ones;
- messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first ending with `# noqa: E501`;
- Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`;
- the exceptions grouped in their `<model>_exceptions.py`, base first, re-exported by `exception/__init__.py` in a sorted `__all__`;
- the enum in `enums.py` with `@unique` and its members under `Attributes:`;
- `match`/`case` on `CustomerIssueKind`.

Models never log, and import only `hscaffold.model` and `hscaffold.core.exception`.

Specifications:

- UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), its keys `board.approval-label` and `board.issue-labels` with their Proposed defaults;
- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);
- D37 and D38 as AGENT.md states them;
- the repository layout (docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Models, package hscaffold.model.module.board.issue. They are Pydantic models with ConfigDict(extra="forbid", frozen=True), and import only hscaffold.model and hscaffold.core.exception. They never log. Every field has Field(description=...) and a validate_&lt;field> validator in mode="before" that raises its own exception. None becomes the default.

- hscaffold.model.module.board.issue.enums
  - @unique class CustomerIssueKind(StrEnum): BUG = "bug", FEATURE = "feature".

- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), the board-issue section of conf/app.yaml.
  - Config: ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True). Each field has a kebab-case alias.
  - COLOUR_PATTERN: ClassVar[str] = r"^[0-9a-f]{6}$"
  - approval_label: str, alias "approval-label", default "needs-maintainer-approval"
  - approval_colour: str, alias "approval-colour", default "b60205"
  - bug_label: str, alias "bug-label", default "USER-REPORTED-BUG"
  - bug_colour: str, alias "bug-colour", default "d73a4a"
  - feature_label: str, alias "feature-label", default "USER-FEATURE-REQUEST"
  - feature_colour: str, alias "feature-colour", default "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str: bug_label for BUG, feature_label for FEATURE, through match/case.
  - def colour_of(self, kind: CustomerIssueKind) -> str: bug_colour or feature_colour, the same way.
  - Rules:
    - A label is a stripped, non-empty string, else SEIssueLabelsInvalidLabel.
    - A colour is six hexadecimal digits: a leading "#" is removed and upper case is lowered. Anything else raises SEIssueLabelsInvalidColour.
    - A model_validator(mode="after") raises SEIssueLabelsDuplicateLabel when the approval label equals the bug or the feature label.
- hscaffold.model.module.board.issue.label.exception re-exports, in a sorted __all__, the classes of label/exception/issue_labels_exceptions.py:
  - SEInvalidIssueLabelsException(SEInvalidModelException), from hscaffold.core.exception
  - SEIssueLabelsDuplicateLabel, SEIssueLabelsInvalidColour and SEIssueLabelsInvalidLabel, each a subclass of SEInvalidIssueLabelsException

- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)
  - issue: GitIssue, from hscaffold.model.extension.adapter.git.issue.issue
  - kind: CustomerIssueKind
  - labels: List[str]: a non-empty list of stripped, non-empty strings with no duplicates, else SEFiledCustomerIssueInvalidLabels
  - awaiting_approval: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag
  - on_board: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag
  - board_problem: Optional[str] = None: stripped and non-empty when given, else SEFiledCustomerIssueInvalidBoardProblem
  - A model_validator(mode="after") raises SEFiledCustomerIssueBoardMismatch when on_board is True and board_problem is set.
- hscaffold.model.module.board.issue.filed.exception re-exports, in a sorted __all__, the classes of filed/exception/filed_customer_issue_exceptions.py:
  - SEInvalidFiledCustomerIssueException(SEInvalidModelException)
  - SEFiledCustomerIssueBoardMismatch, SEFiledCustomerIssueInvalidBoardProblem, SEFiledCustomerIssueInvalidFlag and SEFiledCustomerIssueInvalidLabels, each a subclass of SEInvalidFiledCustomerIssueException

- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel), what rendering the issue forms of a host gave.
  - host: str: the Git host adapter's ID, stripped and non-empty, else SEIssueFormReportInvalidHost
  - paths: List[str] = []: the relative POSIX paths rendered, sorted, unique and non-empty, else SEIssueFormReportInvalidPaths
  - skipped: Dict[str, str] = {}: each form path not rendered, with its reason. Both are non-empty strings, else SEIssueFormReportInvalidSkipped.
  - degradation: Optional[Degradation] = None: Degradation is from hscaffold.model.extension.adapter.git.degradation.degradation.
  - def off(self) -> bool: True when degradation is set and degradation.off is True.
- hscaffold.model.module.board.issue.report.exception re-exports, in a sorted __all__, the classes of report/exception/issue_form_report_exceptions.py:
  - SEInvalidIssueFormReportException(SEInvalidModelException)
  - SEIssueFormReportInvalidHost, SEIssueFormReportInvalidPaths and SEIssueFormReportInvalidSkipped, each a subclass of SEInvalidIssueFormReportException

### <a id="k09"></a>K09: The adapter's approval-label guard

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/git/label/__init__.py`
- `src/hscaffold/extension/adapter/git/label/label.py`

**Done when:** `uv run pytest tests/extension/adapter/git/label -n 2` passes, `uv run ruff check src/hscaffold/extension/adapter/git/label` and `uv run mypy src/hscaffold/extension/adapter/git/label` print no error, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create `ApprovalLabelGuard` in the Git host adapter package, as the interface below states, so that K02's tests pass.

It is the adapter's role guard for the approval label: the guard is the adapter's, not the agent's reading (UC-F6-07, "Non-functional notes").

- Reuse `SEGitHostReservedError(adapter_id, operation, cause, action)`, exactly as `GitHostAdapter.check_caller` in `src/hscaffold/extension/adapter/git/host.py` does, with an ERROR log just before the raise.
- Do not change `host.py`, the adapters or `docs/technical/interfaces/git-host.md`: T6.08 holds them.

Follow AGENT.md:

- one class in the file, a Google docstring on the class and each method;
- the logger as the last argument, stored itself;
- lazy log arguments, messages one sentence per line;
- the banners, and imports under their group comments.

The adapter package imports the engine's interfaces, never another adapter.

Specifications:

- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);
- UC-F6-07, error flow 5a (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md);
- docs/technical/interfaces/git-host.md, "Reserved operations";
- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).

Interface (the tests and the code meet on it): Adapter guard

- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard, the role guard of a Git host adapter that keeps the approval label for a person.
  - OPERATION: ClassVar[str] = "remove_approval_label"
  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None. GitHostAdapter is from hscaffold.extension.adapter.git.host. The constructor stores adapter, label (stripped) and logger, as self.logger = logger if logger else getLogger(__name__).
  - def check_removal(self, label: str) -> None
    - Raises SEGitHostReservedError(self.adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and self.adapter.caller == GitCaller.AGENT. GitCaller is from hscaffold.model.extension.adapter.git.enums.
    - Any other caller or label passes, with a DEBUG log.

### <a id="k10"></a>K10: Issue form templates and the board-issue catalogue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03), [K06](#k06) | [K11](#k11), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml`
- `src/hscaffold/conf/templates/adapter/git/github/form/feature-request.yml`
- `src/hscaffold/conf/templates/adapter/git/github/form/config.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md`
- `src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md`
- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run pytest tests/extension/adapter/git -n 2` still passes, `uv run pytest tests/module/board/issue/form/test_template.py -n 2` fails only for the missing `IssueLabels` module until K08 lands, and every changed YAML file parses with `yaml.safe_load`, `config.yml` once its two placeholders are filled.

**Brief:**

Write the data of the issue forms. You change no Python.

1. **`bug-report.yml` (GitHub).** Keep the name, title prefix `[Bug]: `, the literal label `USER-REPORTED-BUG` and the existing ids.
   - The first markdown block warns never to paste a secret, a token, a password or personal data, says to mask logs and screenshots, and says to report a security problem through the security policy, never in a public issue.
   - Ask, as UC-F6-07 step 2 says: what happens (a required textarea), where, the version (required), how they run the product, and the evidence.
   - Keep the two required confirmations: not reported yet, and no secret and no personal data.
2. **`feature-request.yml` (GitHub).** The same warning block. Keep the label `USER-FEATURE-REQUEST`, the required need and the two required confirmations.
3. **`config.yml` (new, GitHub).** `blank_issues_enabled: false`, and one `contact_links` item named after the security policy, its `url` `https://{{ site }}/{{ repository }}/security/policy`, and an `about` that says never to report a security problem in a public issue. These are the only placeholders, filled by `TemplateRenderer.fill`.
4. **`bug.md` and `feature.md` (GitLab).** The warning against secrets and personal data, and the mask of logs and screenshots. The quick action becomes `/label ~"USER-REPORTED-BUG"` for the bug and `/label ~"USER-FEATURE-REQUEST"` for the feature.
5. **`conf/app.yaml`.** Add one section `board-issue:` with kebab-case keys:
   - `approval-label: needs-maintainer-approval`
   - `approval-colour: b60205`
   - `bug-label: USER-REPORTED-BUG`
   - `bug-colour: d73a4a`
   - `feature-label: USER-FEATURE-REQUEST`
   - `feature-colour: a2eeef`

   Say in a YAML comment that these are UC-F6-07's Proposed `board.approval-label` and `board.issue-labels` values.

Bitbucket gets no template: REQ-T03-04 says it renders no issue form, and its adapter reports the degradation.

Specifications:

- UC-F6-07, step 2, flows A2 and A4, and "Commands and configuration" (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- REQ-T03-02 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), REQ-T03-03 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md) and REQ-T03-04 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md);
- the GitLab adapter page (docs/technical/adapters/gitlab.md);
- the privacy budget (docs/specs/05-non-functional/privacy.md);
- D38: YAML only in `conf/`, kebab-case file names and keys.

### <a id="k11"></a>K11: Issue form rendering

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K06](#k06), [K08](#k08), [K10](#k10) | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/issue/__init__.py`
- `src/hscaffold/module/board/issue/form/__init__.py`
- `src/hscaffold/module/board/issue/form/form.py`

**Done when:** `uv run pytest tests/module/board/issue/form -n 2` passes, `uv run ruff check src/hscaffold/module/board/issue` and `uv run mypy src/hscaffold/module/board/issue` print no error, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create `IssueFormRender` as the interface below states, so that K03's and K06's tests pass.

- Model it on `PipelineRender` of `src/hscaffold/module/setup/generation/pipeline/render.py`: the adapter from `AdapterLookup.git_host(config)`, its templates folder through `AppConfigFile().templates_of(...)`, `TemplateRenderer().fill`, and `TextFile().normalise`.
- The code has no branch on a host's name: a host differs only by its templates.
- `.github/ISSUE_TEMPLATE/config.yml` comes from rendering every template in the folder of a listed form, since `issue_form_files` of the GitHub adapter lists only the two forms. Do not change `src/hscaffold/extension/adapter/git/github/github.py`: T6.08 holds it.
- Find the exception `TemplateRenderer.fill` raises for a placeholder with no value in `src/hscaffold/engine/managed/file/template/template.py`. Catch only that one, and record the path under `skipped` with a WARNING.
- Log at INFO what was rendered (counts and paths, never content), at DEBUG each decision, and at WARNING each degradation.

Follow AGENT.md: one class, docstrings, the logger last, banners, imports and typing.

Specifications:

- UC-F6-07, flows A2, A3 and A4 and acceptance criteria 1, 5, 6 and 7 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- REQ-T03-01 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md) and REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);
- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and docs/technical/interfaces/git-host.md, "Degradations";
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);
- the repository layout (docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra="forbid"):

- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = "bug", FEATURE = "feature".
- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.
  - approval_label: str = "needs-maintainer-approval"
  - approval_colour: str = "b60205"
  - bug_label: str = "USER-REPORTED-BUG"
  - bug_colour: str = "d73a4a"
  - feature_label: str = "USER-FEATURE-REQUEST"
  - feature_colour: str = "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str
  - def colour_of(self, kind: CustomerIssueKind) -> str
- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel)
  - host: str
  - paths: List[str] = [], sorted and unique
  - skipped: Dict[str, str] = {}, each path with its reason
  - degradation: Optional[Degradation] = None, from hscaffold.model.extension.adapter.git.degradation.degradation
  - def off(self) -> bool: True when degradation is set and degradation.off

Module

- hscaffold.module.board.issue.form.form: class IssueFormRender, which renders the issue forms of the configured Git host.
  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
    - AdapterLookup is from hscaffold.extension.adapter.lookup.lookup; a new one is made when lookup is None.
    - labels defaults to IssueLabels.model_validate(AppConfigFile().section("board-issue")), with AppConfigFile from hscaffold.core.config.app.file.
  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
    - Returns the text of each path, and the (adapter ID, template id, kind) of each path. HarnessConfig is from hscaffold.model.core.config.harness.config.config, and ManagedFileKind from hscaffold.model.core.file.enums.
    - Both are empty when issue_form_files() returns a Degradation.
  - def report(self, config: HarnessConfig) -> IssueFormReport
  - How it renders:
    - It takes the adapter from lookup.git_host(config), and the files from adapter.issue_form_files().
    - The templates folder is AppConfigFile().templates_of(Path(inspect.getfile(type(adapter)))).
    - Each listed PipelineFile is rendered with TemplateRenderer().fill. So is every other file in the folder of a listed template, not searching deeper, written to the folder of that form's path under its own name; on GitHub, form/config.yml becomes .github/ISSUE_TEMPLATE/config.yml.
    - The fill values are "bug-label", "feature-label" and "approval-label" from IssueLabels, plus "site" and "repository" from config.git, given only when set.
    - A template that needs a value that is not set is not rendered. It goes to IssueFormReport.skipped with its reason, logged at WARNING.
    - Each text is normalised by TextFile().normalise and ends with one line feed.
    - No content of a file is logged, and the code has no branch on a host's name.

### <a id="k12"></a>K12: Filing a customer issue with the approval label, and the issue errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K08](#k08), [K11](#k11) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/issue/exception/__init__.py`
- `src/hscaffold/module/board/issue/exception/issue_errors.py`
- `src/hscaffold/module/board/issue/filing/__init__.py`
- `src/hscaffold/module/board/issue/filing/filing.py`

**Done when:** `uv run pytest tests/module/board/issue/filing tests/module/board/issue/exception -n 2` passes, `uv run ruff check src/hscaffold/module/board/issue` and `uv run mypy src/hscaffold/module/board/issue` print no error, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the `SEIssue` errors and `CustomerIssueFiling` as the interface below states, so that K04's tests pass.

- The issue is made on the Git host first, and only then put on the board. A board failure (a degradation, or an `SEProjectToolError`) is reported in `FiledCustomerIssue.board_problem` and logged at WARNING, never raised: the issue still exists on the host (error flow 4a). The repair by `hscaffold board sync` is out of scope.
- The board call changes no tracked file (BR-F6-02).
- Keep the cause with `raise ... from error`, and log at ERROR before each raise.
- Never log the body of the issue, only its number, address and labels.
- The errors file holds one family, base first, re-exported in a sorted `__all__`.

Follow AGENT.md: one class per file, docstrings, the logger last, banners, imports and typing.

Specifications:

- UC-F6-07, flow A1, error flow 4a and acceptance criteria 2 and 9 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) and BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md);
- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);
- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and docs/technical/interfaces/git-host.md.

Interface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra="forbid"):

- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = "bug", FEATURE = "feature".
- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.
  - approval_label: str = "needs-maintainer-approval"
  - approval_colour: str = "b60205"
  - bug_label: str = "USER-REPORTED-BUG"
  - bug_colour: str = "d73a4a"
  - feature_label: str = "USER-FEATURE-REQUEST"
  - feature_colour: str = "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str
  - def colour_of(self, kind: CustomerIssueKind) -> str
- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)
  - issue: GitIssue
  - kind: CustomerIssueKind
  - labels: List[str]
  - awaiting_approval: bool
  - on_board: bool
  - board_problem: Optional[str] = None
  - on_board True with a board_problem is refused.

Module errors

- hscaffold.module.board.issue.exception re-exports, in a sorted __all__, the classes of exception/issue_errors.py:
  - SEIssueError(SEBoardError), with SEBoardError from hscaffold.module.board.exception; EXIT_CODE is inherited, ExitCode.FAILURE
  - SEIssueFilingFailed(SEIssueError)
  - SEIssueFilingUnavailable(SEIssueError)
  - Each is built as SEXxx(cause: str, action: str), like every SEError.

Module

- hscaffold.module.board.issue.filing.filing: class CustomerIssueFiling, which files a customer issue through the Git host adapter and puts it in the first column of the board.
  - def __init__(self, host: GitHostAdapter, tool: Optional[ProjectToolAdapter] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
    - GitHostAdapter is from hscaffold.extension.adapter.git.host, and ProjectToolAdapter from hscaffold.extension.adapter.pm.tool.
    - labels defaults to IssueLabels.model_validate(AppConfigFile().section("board-issue")).
  - def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue
    1. The labels are [labels.label_of(kind)], plus labels.approval_label when host.caller == GitCaller.AGENT.
    2. host.ensure_label(name, colour) runs for each label, with labels.colour_of(kind) or approval_colour. A returned Degradation is logged at WARNING and the filing goes on.
    3. host.create_issue(title, body, labels):
       - a Degradation raises SEIssueFilingUnavailable, after an ERROR log;
       - an SEGitHostError raises SEIssueFilingFailed from it, after an ERROR log. SEGitHostError is the base of SEGitHostRefusedError and SEGitHostUnreachableError, from hscaffold.model.extension.adapter.git.exception.
    4. With a tool, tool.move_item(created.address, TicketState.BACKLOG) runs, with TicketState from hscaffold.model.extension.adapter.pm.enums:
       - a BoardItem gives on_board True;
       - a pm Degradation, or an SEProjectToolError from hscaffold.model.extension.adapter.pm.exception, gives on_board False and board_problem set to the reason or the error's cause, logged at WARNING and never raised.
       - With no tool, on_board is False and board_problem is None.
    5. awaiting_approval is True when the approval label is among the labels.
    6. The created issue is logged at INFO, with its number.

### <a id="k13"></a>K13: The approval label: guarded removal and the plannable rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K08](#k08), [K09](#k09), [K11](#k11) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/issue/approval/__init__.py`
- `src/hscaffold/module/board/issue/approval/approval.py`

**Done when:** `uv run pytest tests/module/board/issue/approval -n 2` passes, `uv run ruff check src/hscaffold/module/board/issue/approval` and `uv run mypy src/hscaffold/module/board/issue/approval` print no error, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create `IssueApproval` as the interface below states, so that K05's tests pass.

- The removal goes through `ApprovalLabelGuard`, the adapter's role guard, before the project-management tool is ever called. An agent is refused, and the refusal is logged by the guard.
- A person's removal goes to `ProjectToolAdapter.remove_label` with the approval label, logged at INFO. A maintainer may also remove the label on the host itself (UC-F6-07, step 5).
- `plannable` reads the labels of a `BoardItem`. It is a one-line predicate, so it needs no log.

Follow AGENT.md: one class, docstrings, the logger last, banners, imports and typing. `src/` never passes a logger when it creates a class.

Specifications:

- UC-F6-07, steps 5 and 6, error flow 5a, "AI involvement" and acceptance criteria 3 and 4 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);
- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);
- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).

Interface (the tests and the code meet on it): Models used

- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.
  - approval_label: str = "needs-maintainer-approval"
  - approval_colour: str = "b60205"
  - bug_label: str = "USER-REPORTED-BUG"
  - bug_colour: str = "d73a4a"
  - feature_label: str = "USER-FEATURE-REQUEST"
  - feature_colour: str = "a2eeef"
  - def label_of(self, kind: CustomerIssueKind) -> str
  - def colour_of(self, kind: CustomerIssueKind) -> str

Adapter guard

- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard
  - OPERATION: ClassVar[str] = "remove_approval_label"
  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None
  - def check_removal(self, label: str) -> None
    - Raises SEGitHostReservedError(adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and adapter.caller == GitCaller.AGENT.
    - Any other case passes.

Module

- hscaffold.module.board.issue.approval.approval: class IssueApproval, the approval label of the issues an agent files.
  - def __init__(self, host: GitHostAdapter, tool: ProjectToolAdapter, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
    - labels defaults to IssueLabels.model_validate(AppConfigFile().section("board-issue")).
  - def plannable(self, item: BoardItem) -> bool
    - True when labels.approval_label is not in item.labels. BoardItem is from hscaffold.model.extension.adapter.pm.board.item.item.
  - def remove(self, tool_id: str) -> Optional[Degradation]
    - First ApprovalLabelGuard(host, labels.approval_label).check_removal(labels.approval_label), which raises SEGitHostReservedError for an agent.
    - Then it returns tool.remove_label(tool_id, labels.approval_label), logged at INFO. Degradation is the pm one, from hscaffold.model.extension.adapter.pm.degradation.degradation.

### <a id="k14"></a>K14: Init writes the issue forms as managed files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K11](#k11) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/step/file/file.py`
- `src/hscaffold/module/setup/generation/step/performer/performer.py`
- `tests/module/setup/generation/step/performer/test_performer.py`

**Done when:** `uv run pytest tests/module/setup/generation/step -n 2` passes, `uv run ruff check src/hscaffold/module/setup/generation/step` and `uv run mypy src/hscaffold/module/setup/generation/step` print no error, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Wire the issue forms into `hscaffold init`, as the interface below states, so that K07's tests pass. The forms then become managed files, hashed in the manifest, overridable through the overrides folder, and checked for drift.

1. **`StepFiles.render_issue_forms`.** Add it after `render_pipeline`, built the same way: `IssueFormRender(self.lookup).render(config)`, then `self._merge`.
2. **The CI step.** In the performer, a sync private helper `_issue_forms(project_root)` writes those files through `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)`. The CI case of `_dispatch` calls it, so a host with forms gets them beside its pipeline, and plain Git gets none.

Keep the existing behaviour and tests of the pipeline unchanged. Put sync methods before async ones in each banner section.

Do not touch `module/lifecycle/` (`upgrade` and `doctor`): its README and `doctor.py` are held by T6.08, so the `upgrade` refresh and the `doctor` line are left for a later ticket.

Specifications:

- UC-F6-07, "Commands and configuration", "Files written" and acceptance criteria 1, 7 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md);
- REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md).

Interface (the tests and the code meet on it): Module used

- hscaffold.module.board.issue.form.form: class IssueFormRender
  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None
  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]
    - Returns the text of each form path, and the (adapter ID, template id, kind) of each. Both are empty when the host degrades issue_form_files.
  - def report(self, config: HarnessConfig) -> IssueFormReport

Setup wiring

- hscaffold.module.setup.generation.step.file.file: StepFiles gains one sync public method, after render_pipeline:
  - def render_issue_forms(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]
    - It calls IssueFormRender(self.lookup).render(config). When that gives no text, it logs at DEBUG and returns [].
    - Otherwise it returns self._merge(config, texts, origins, scope_root), sorted by path. ManagedFile is from hscaffold.model.engine.managed.file.file.
- hscaffold.module.setup.generation.step.performer.performer: the CI step (SetupStepKind.CI) writes the files of render_issue_forms with self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file) after the pipeline, through a new sync private helper _issue_forms(self, project_root: Path) -> None. The manifest of the project scope therefore lists them. No new public method.

### <a id="k15"></a>K15: READMEs of the board module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K08](#k08), [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/module/board/README.md`
- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/upgrade/render/render.py`
- `tests/module/lifecycle/upgrade/render/test_pipeline.py`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.

**Brief:**

Update the two READMEs to the shape of the `readme` skill (`.claude/skills/readme/`). Write prose on how the code works, keep the Mermaid diagrams, and draw no graph: no task touches `.graphify/` (TKT-29).

**`src/hscaffold/module/board/README.md`:**

- Move T6.07 from "What the roadmap will deliver" to "What is built": `issue/`, with `form/` (IssueFormRender), `filing/` (CustomerIssueFiling), `approval/` (IssueApproval) and `exception/` (the SEIssue errors).
- Add a "How the issue forms and the approval label work" section:
  - the forms rendered from the host's templates, and `config.yml` as a sibling template;
  - the degradation on Bitbucket and the feature off on plain Git;
  - an agent's issue created with its kind label and the approval label, then moved to the first column, a board failure reported and never raised;
  - the removal refused to an agent by the adapter's `ApprovalLabelGuard`, and `plannable`.
- Add BR-F6-05 and REQ-T08-04 to the business logic, and the classes to the class diagram and to the structure tree.
- Record what is left for later: the `upgrade` refresh and the `doctor` line, held by T6.08's files, and `board sync`.

**`src/hscaffold/model/module/board/README.md`:** add the `issue/` models (CustomerIssueKind, IssueLabels, FiledCustomerIssue, IssueFormReport) with their fields and exceptions.

Link, as relative paths:

- UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);
- BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md);
- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

Write in British English, with no em dash.

### <a id="k16"></a>K16: READMEs of setup, the Git adapters and conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K10](#k10), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/extension/adapter/git/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update the three READMEs to the shape of the `readme` skill (`.claude/skills/readme/`). Draw no graph and touch no `.graphify/` folder (TKT-29).

- **`src/hscaffold/module/setup/README.md`:** the CI step of `init` now also writes the host's issue forms through `StepFiles.render_issue_forms`, as managed files listed in the manifest. Plain Git and Bitbucket write none.
- **`src/hscaffold/extension/adapter/git/README.md`:**
  - add `label/` and `ApprovalLabelGuard`, the role guard that refuses an agent the removal of the approval label with `SEGitHostReservedError` (operation `remove_approval_label`) and logs it;
  - update the `issue_form_files` row: the GitHub forms with their `config.yml` (blank issues off, the security policy linked), and the GitLab Markdown templates.
- **`src/hscaffold/conf/README.md`:** the `board-issue` section of `app.yaml` (the approval and kind labels and their colours, UC-F6-07's Proposed values), and the issue form templates of `templates/adapter/git/github/form/` and `templates/adapter/git/gitlab/issue/`.

T5.09, T5.12 and T5.13 hold this file too. Keep your change to these additions, so that it merges beside theirs.

Link, as relative paths:

- UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);
- REQ-T03-02 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), REQ-T03-03 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), REQ-T03-04 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md) and REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);
- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).

Write in British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the issue models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/issue/test_enums.py",
      "tests/model/module/board/issue/label/test_label.py",
      "tests/model/module/board/issue/filed/test_filed.py",
      "tests/model/module/board/issue/report/test_report.py"
    ],
    "brief": "Write the tests of the four models of the issue module, before they exist, against the interface below.\n\n- `test_enums.py`: one `TestEnums` class, the two members of `CustomerIssueKind` and their kebab-case values.\n- One `Test<Model>` class per model, each with the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add tests for each rule of the interface:\n  - IssueLabels: its kebab-case aliases (`approval-label`...), the colour normalised from `#B60205` to `b60205`, an approval label equal to a kind label refused, and `label_of` and `colour_of` for both kinds.\n  - FiledCustomerIssue: empty or duplicate labels refused, a non-bool flag refused, `on_board` true with a `board_problem` refused.\n  - IssueFormReport: unsorted or duplicate paths refused, an empty skipped reason refused, and `off()` true only for a degradation with `off=True`.\n- Assert the specific exception every time (`pytest.raises(SEIssueLabelsInvalidColour)`). Use `pytest.mark.parametrize` for cases of one behaviour. No `unittest.mock`, no `__init__.py`, and test names that read as sentences.\n\nSpecifications: UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), its configuration keys `board.approval-label` and `board.issue-labels`; E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md); BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md); D37 and D38 as AGENT.md states them (Pydantic models, kebab-case data names). The models are in `model/module/board/issue/`, as in the repository layout (docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Models, package hscaffold.model.module.board.issue. They are Pydantic models with ConfigDict(extra=\"forbid\", frozen=True), and import only hscaffold.model and hscaffold.core.exception. They never log. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default.\n\n- hscaffold.model.module.board.issue.enums\n  - @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), the board-issue section of conf/app.yaml.\n  - Config: ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True). Each field has a kebab-case alias.\n  - COLOUR_PATTERN: ClassVar[str] = r\"^[0-9a-f]{6}$\"\n  - approval_label: str, alias \"approval-label\", default \"needs-maintainer-approval\"\n  - approval_colour: str, alias \"approval-colour\", default \"b60205\"\n  - bug_label: str, alias \"bug-label\", default \"USER-REPORTED-BUG\"\n  - bug_colour: str, alias \"bug-colour\", default \"d73a4a\"\n  - feature_label: str, alias \"feature-label\", default \"USER-FEATURE-REQUEST\"\n  - feature_colour: str, alias \"feature-colour\", default \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str: bug_label for BUG, feature_label for FEATURE, through match/case.\n  - def colour_of(self, kind: CustomerIssueKind) -> str: bug_colour or feature_colour, the same way.\n  - Rules:\n    - A label is a stripped, non-empty string, else SEIssueLabelsInvalidLabel.\n    - A colour is six hexadecimal digits: a leading \"#\" is removed and upper case is lowered. Anything else raises SEIssueLabelsInvalidColour.\n    - A model_validator(mode=\"after\") raises SEIssueLabelsDuplicateLabel when the approval label equals the bug or the feature label.\n- hscaffold.model.module.board.issue.label.exception re-exports, in a sorted __all__, the classes of label/exception/issue_labels_exceptions.py:\n  - SEInvalidIssueLabelsException(SEInvalidModelException), from hscaffold.core.exception\n  - SEIssueLabelsDuplicateLabel, SEIssueLabelsInvalidColour and SEIssueLabelsInvalidLabel, each a subclass of SEInvalidIssueLabelsException\n\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue, from hscaffold.model.extension.adapter.git.issue.issue\n  - kind: CustomerIssueKind\n  - labels: List[str]: a non-empty list of stripped, non-empty strings with no duplicates, else SEFiledCustomerIssueInvalidLabels\n  - awaiting_approval: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - on_board: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - board_problem: Optional[str] = None: stripped and non-empty when given, else SEFiledCustomerIssueInvalidBoardProblem\n  - A model_validator(mode=\"after\") raises SEFiledCustomerIssueBoardMismatch when on_board is True and board_problem is set.\n- hscaffold.model.module.board.issue.filed.exception re-exports, in a sorted __all__, the classes of filed/exception/filed_customer_issue_exceptions.py:\n  - SEInvalidFiledCustomerIssueException(SEInvalidModelException)\n  - SEFiledCustomerIssueBoardMismatch, SEFiledCustomerIssueInvalidBoardProblem, SEFiledCustomerIssueInvalidFlag and SEFiledCustomerIssueInvalidLabels, each a subclass of SEInvalidFiledCustomerIssueException\n\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel), what rendering the issue forms of a host gave.\n  - host: str: the Git host adapter's ID, stripped and non-empty, else SEIssueFormReportInvalidHost\n  - paths: List[str] = []: the relative POSIX paths rendered, sorted, unique and non-empty, else SEIssueFormReportInvalidPaths\n  - skipped: Dict[str, str] = {}: each form path not rendered, with its reason. Both are non-empty strings, else SEIssueFormReportInvalidSkipped.\n  - degradation: Optional[Degradation] = None: Degradation is from hscaffold.model.extension.adapter.git.degradation.degradation.\n  - def off(self) -> bool: True when degradation is set and degradation.off is True.\n- hscaffold.model.module.board.issue.report.exception re-exports, in a sorted __all__, the classes of report/exception/issue_form_report_exceptions.py:\n  - SEInvalidIssueFormReportException(SEInvalidModelException)\n  - SEIssueFormReportInvalidHost, SEIssueFormReportInvalidPaths and SEIssueFormReportInvalidSkipped, each a subclass of SEInvalidIssueFormReportException",
    "done_when": "`uv run ruff check tests/model/module/board/issue` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/model/module/board/issue -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Models, package hscaffold.model.module.board.issue. They are Pydantic models with ConfigDict(extra=\"forbid\", frozen=True), and import only hscaffold.model and hscaffold.core.exception. They never log. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default.\n\n- hscaffold.model.module.board.issue.enums\n  - @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), the board-issue section of conf/app.yaml.\n  - Config: ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True). Each field has a kebab-case alias.\n  - COLOUR_PATTERN: ClassVar[str] = r\"^[0-9a-f]{6}$\"\n  - approval_label: str, alias \"approval-label\", default \"needs-maintainer-approval\"\n  - approval_colour: str, alias \"approval-colour\", default \"b60205\"\n  - bug_label: str, alias \"bug-label\", default \"USER-REPORTED-BUG\"\n  - bug_colour: str, alias \"bug-colour\", default \"d73a4a\"\n  - feature_label: str, alias \"feature-label\", default \"USER-FEATURE-REQUEST\"\n  - feature_colour: str, alias \"feature-colour\", default \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str: bug_label for BUG, feature_label for FEATURE, through match/case.\n  - def colour_of(self, kind: CustomerIssueKind) -> str: bug_colour or feature_colour, the same way.\n  - Rules:\n    - A label is a stripped, non-empty string, else SEIssueLabelsInvalidLabel.\n    - A colour is six hexadecimal digits: a leading \"#\" is removed and upper case is lowered. Anything else raises SEIssueLabelsInvalidColour.\n    - A model_validator(mode=\"after\") raises SEIssueLabelsDuplicateLabel when the approval label equals the bug or the feature label.\n- hscaffold.model.module.board.issue.label.exception re-exports, in a sorted __all__, the classes of label/exception/issue_labels_exceptions.py:\n  - SEInvalidIssueLabelsException(SEInvalidModelException), from hscaffold.core.exception\n  - SEIssueLabelsDuplicateLabel, SEIssueLabelsInvalidColour and SEIssueLabelsInvalidLabel, each a subclass of SEInvalidIssueLabelsException\n\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue, from hscaffold.model.extension.adapter.git.issue.issue\n  - kind: CustomerIssueKind\n  - labels: List[str]: a non-empty list of stripped, non-empty strings with no duplicates, else SEFiledCustomerIssueInvalidLabels\n  - awaiting_approval: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - on_board: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - board_problem: Optional[str] = None: stripped and non-empty when given, else SEFiledCustomerIssueInvalidBoardProblem\n  - A model_validator(mode=\"after\") raises SEFiledCustomerIssueBoardMismatch when on_board is True and board_problem is set.\n- hscaffold.model.module.board.issue.filed.exception re-exports, in a sorted __all__, the classes of filed/exception/filed_customer_issue_exceptions.py:\n  - SEInvalidFiledCustomerIssueException(SEInvalidModelException)\n  - SEFiledCustomerIssueBoardMismatch, SEFiledCustomerIssueInvalidBoardProblem, SEFiledCustomerIssueInvalidFlag and SEFiledCustomerIssueInvalidLabels, each a subclass of SEInvalidFiledCustomerIssueException\n\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel), what rendering the issue forms of a host gave.\n  - host: str: the Git host adapter's ID, stripped and non-empty, else SEIssueFormReportInvalidHost\n  - paths: List[str] = []: the relative POSIX paths rendered, sorted, unique and non-empty, else SEIssueFormReportInvalidPaths\n  - skipped: Dict[str, str] = {}: each form path not rendered, with its reason. Both are non-empty strings, else SEIssueFormReportInvalidSkipped.\n  - degradation: Optional[Degradation] = None: Degradation is from hscaffold.model.extension.adapter.git.degradation.degradation.\n  - def off(self) -> bool: True when degradation is set and degradation.off is True.\n- hscaffold.model.module.board.issue.report.exception re-exports, in a sorted __all__, the classes of report/exception/issue_form_report_exceptions.py:\n  - SEInvalidIssueFormReportException(SEInvalidModelException)\n  - SEIssueFormReportInvalidHost, SEIssueFormReportInvalidPaths and SEIssueFormReportInvalidSkipped, each a subclass of SEInvalidIssueFormReportException",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the adapter's approval-label guard",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/git/label/test_label.py"
    ],
    "brief": "Write the tests of `ApprovalLabelGuard`, before it exists, against the interface below, in one `TestApprovalLabelGuard` class.\n\nBuild the guard on the real plain Git adapter of `src/hscaffold/extension/adapter/git/plain/plain.py`. Give it a `GitConfig` and the caller each test needs: no stand-in and no network.\n\nCover:\n\n- an agent (`GitCaller.AGENT`) calling the removal of the approval label is refused with `SEGitHostReservedError`, whose operation is `remove_approval_label`;\n- the refusal is logged at `ERROR`, read with pytest's `caplog`;\n- a person (any `GitCaller` member other than `AGENT`) passes;\n- an agent removing another label passes;\n- a label with spaces around it is compared stripped.\n\nSpecifications:\n\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);\n- UC-F6-07, error flow 5a and acceptance criterion 3 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md);\n- the reserved operations of docs/technical/interfaces/git-host.md;\n- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).\n\nThis covers acceptance criterion 4 of TICKET.md.\n\nInterface (the tests and the code meet on it): Adapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard, the role guard of a Git host adapter that keeps the approval label for a person.\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None. GitHostAdapter is from hscaffold.extension.adapter.git.host. The constructor stores adapter, label (stripped) and logger, as self.logger = logger if logger else getLogger(__name__).\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(self.adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and self.adapter.caller == GitCaller.AGENT. GitCaller is from hscaffold.model.extension.adapter.git.enums.\n    - Any other caller or label passes, with a DEBUG log.",
    "done_when": "`uv run ruff check tests/extension/adapter/git/label` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/extension/adapter/git/label -n 2` fails only because `hscaffold.extension.adapter.git.label.label` does not exist yet.",
    "interface": "Adapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard, the role guard of a Git host adapter that keeps the approval label for a person.\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None. GitHostAdapter is from hscaffold.extension.adapter.git.host. The constructor stores adapter, label (stripped) and logger, as self.logger = logger if logger else getLogger(__name__).\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(self.adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and self.adapter.caller == GitCaller.AGENT. GitCaller is from hscaffold.model.extension.adapter.git.enums.\n    - Any other caller or label passes, with a DEBUG log.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the issue form rendering per host",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/issue/form/form/conftest.py",
      "tests/module/board/issue/form/form/test_github.py",
      "tests/module/board/issue/form/form/test_gitlab.py",
      "tests/module/board/issue/form/form/test_off.py"
    ],
    "brief": "Write the tests of `IssueFormRender`, before it exists, against the interface below. Use one Test class per file: `TestGitHubForms`, `TestGitLabForms` and `TestFormsOff`.\n\nBuild a real `HarnessConfig` per host in `conftest.py`. Use the real `AdapterLookup` and the shipped templates of `src/hscaffold/conf/templates/adapter/git/`. Make no network call, and use no `unittest.mock`.\n\n- **GitHub**, with `git.site` and `git.repository` set:\n  - `render` gives `.github/ISSUE_TEMPLATE/bug-report.yml`, `feature-request.yml` and `config.yml`.\n  - Each parses with `yaml.safe_load` and passes the issue form schema, checked in the test:\n    - a form has `name`, `description` and a list `body`; each body item has a `type` among markdown, textarea, input, dropdown and checkboxes, and an `id` where the type needs one;\n    - the configuration has a bool `blank_issues_enabled`, and `contact_links` items with `name`, `url` and `about`.\n  - The bug form:\n    - requires the description textarea;\n    - has two required confirmations: not reported yet, and no secret and no personal data;\n    - its text warns against secrets and personal data and says to mask logs and screenshots.\n  - The configuration has `blank_issues_enabled: false` and a contact link whose url ends with `/security/policy` and holds the repository.\n  - The forms' `labels` equal `IssueLabels().label_of(kind)`.\n  - Without `git.repository`, `report` lists `config.yml` under `skipped` with a reason, and renders the two forms.\n- **GitLab:** `.gitlab/issue_templates/bug.md` and `feature.md` are rendered, warn against secrets and personal data, and carry the kind label of `IssueLabels`.\n- **Off:**\n  - with `git.host: plain`, `render` gives nothing and `report(...).off()` is true (acceptance criterion 8);\n  - with Bitbucket, nothing is rendered, `report(...).degradation` is set and `off()` is false: a degradation a test can read, never a silent skip.\n- `origins` gives the adapter ID and the template id of each path.\n\nSpecifications:\n\n- UC-F6-07, flows A2, A3 and A4 and acceptance criteria 1, 5, 6 and 7 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- REQ-T03-01 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md), REQ-T03-02 (req-t03-02-github.md), REQ-T03-03 (req-t03-03-gitlab.md), REQ-T03-04 (req-t03-04-bitbucket.md) and REQ-T03-05 (req-t03-05-plain-git-with-the-hosting-features-off.md), all in docs/specs/03-technical/t03-git-host-adapters/requirements/;\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);\n- the privacy budget (docs/specs/05-non-functional/privacy.md);\n- the GitLab adapter page (docs/technical/adapters/gitlab.md).\n\nThis covers acceptance criteria 1, 6, 7 and 8 of TICKET.md.\n\nInterface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel)\n  - host: str\n  - paths: List[str] = [], sorted and unique\n  - skipped: Dict[str, str] = {}, each path with its reason\n  - degradation: Optional[Degradation] = None, from hscaffold.model.extension.adapter.git.degradation.degradation\n  - def off(self) -> bool: True when degradation is set and degradation.off\n\nModule\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender, which renders the issue forms of the configured Git host.\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - AdapterLookup is from hscaffold.extension.adapter.lookup.lookup; a new one is made when lookup is None.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")), with AppConfigFile from hscaffold.core.config.app.file.\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each path, and the (adapter ID, template id, kind) of each path. HarnessConfig is from hscaffold.model.core.config.harness.config.config, and ManagedFileKind from hscaffold.model.core.file.enums.\n    - Both are empty when issue_form_files() returns a Degradation.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n  - How it renders:\n    - It takes the adapter from lookup.git_host(config), and the files from adapter.issue_form_files().\n    - The templates folder is AppConfigFile().templates_of(Path(inspect.getfile(type(adapter)))).\n    - Each listed PipelineFile is rendered with TemplateRenderer().fill. So is every other file in the folder of a listed template, not searching deeper, written to the folder of that form's path under its own name; on GitHub, form/config.yml becomes .github/ISSUE_TEMPLATE/config.yml.\n    - The fill values are \"bug-label\", \"feature-label\" and \"approval-label\" from IssueLabels, plus \"site\" and \"repository\" from config.git, given only when set.\n    - A template that needs a value that is not set is not rendered. It goes to IssueFormReport.skipped with its reason, logged at WARNING.\n    - Each text is normalised by TextFile().normalise and ends with one line feed.\n    - No content of a file is logged, and the code has no branch on a host's name.",
    "done_when": "`uv run ruff check tests/module/board/issue/form` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/board/issue/form -n 2` fails only because `hscaffold.module.board.issue.form.form` and the models do not exist yet.",
    "interface": "Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel)\n  - host: str\n  - paths: List[str] = [], sorted and unique\n  - skipped: Dict[str, str] = {}, each path with its reason\n  - degradation: Optional[Degradation] = None, from hscaffold.model.extension.adapter.git.degradation.degradation\n  - def off(self) -> bool: True when degradation is set and degradation.off\n\nModule\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender, which renders the issue forms of the configured Git host.\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - AdapterLookup is from hscaffold.extension.adapter.lookup.lookup; a new one is made when lookup is None.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")), with AppConfigFile from hscaffold.core.config.app.file.\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each path, and the (adapter ID, template id, kind) of each path. HarnessConfig is from hscaffold.model.core.config.harness.config.config, and ManagedFileKind from hscaffold.model.core.file.enums.\n    - Both are empty when issue_form_files() returns a Degradation.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n  - How it renders:\n    - It takes the adapter from lookup.git_host(config), and the files from adapter.issue_form_files().\n    - The templates folder is AppConfigFile().templates_of(Path(inspect.getfile(type(adapter)))).\n    - Each listed PipelineFile is rendered with TemplateRenderer().fill. So is every other file in the folder of a listed template, not searching deeper, written to the folder of that form's path under its own name; on GitHub, form/config.yml becomes .github/ISSUE_TEMPLATE/config.yml.\n    - The fill values are \"bug-label\", \"feature-label\" and \"approval-label\" from IssueLabels, plus \"site\" and \"repository\" from config.git, given only when set.\n    - A template that needs a value that is not set is not rendered. It goes to IssueFormReport.skipped with its reason, logged at WARNING.\n    - Each text is normalised by TextFile().normalise and ends with one line feed.\n    - No content of a file is logged, and the code has no branch on a host's name.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of filing a customer issue and of the issue errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/issue/filing/conftest.py",
      "tests/module/board/issue/filing/stand_in_host.py",
      "tests/module/board/issue/filing/stand_in_tool.py",
      "tests/module/board/issue/filing/test_filing.py",
      "tests/module/board/issue/exception/test_issue_errors.py"
    ],
    "brief": "Write the tests of `CustomerIssueFiling` and of the module's errors, before they exist, against the interface below.\n\n**Stand-ins**, one class each:\n\n- `stand_in_host.py`: a subclass of the plain Git adapter of `src/hscaffold/extension/adapter/git/plain/plain.py`. It overrides `ensure_label` and `create_issue` to record their calls and return a `GitIssue`. It can be set to return a Degradation, or to raise `SEGitHostUnreachableError`.\n- `stand_in_tool.py`: a concrete `ProjectToolAdapter` whose `move_item` records the tool id and the `TicketState`. It can be set to return a pm Degradation, or to raise an `SEProjectToolError` subclass. Every other operation returns a degradation.\n\n**`TestCustomerIssueFiling`:**\n\n- an agent's issue (caller `GitCaller.AGENT`) is created with the kind label and the approval label, both ensured with their colours first;\n- the result has `awaiting_approval` true, and the board got `move_item(issue.address, TicketState.BACKLOG)`, the first column (acceptance criterion 3);\n- a person's issue carries no approval label;\n- the tool down (it raises, or it degrades) still gives the created issue, with `on_board` false, `board_problem` set and a WARNING log (acceptance criterion 9);\n- with no tool, `on_board` is false and `board_problem` is None;\n- a host degradation raises `SEIssueFilingUnavailable`;\n- a refused or unreachable host raises `SEIssueFilingFailed`, with the cause kept.\n\n**`TestIssueErrors`:** the base `SEIssueError` subclasses `SEBoardError`, each error subclasses it, and the `exception` package re-exports them in a sorted `__all__`.\n\nSpecifications:\n\n- UC-F6-07, flow A1, error flow 4a and acceptance criteria 2 and 9 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);\n- BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the board call writes no tracked file;\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);\n- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).\n\nThis covers acceptance criteria 3 and 9 of TICKET.md.\n\nInterface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue\n  - kind: CustomerIssueKind\n  - labels: List[str]\n  - awaiting_approval: bool\n  - on_board: bool\n  - board_problem: Optional[str] = None\n  - on_board True with a board_problem is refused.\n\nModule errors\n\n- hscaffold.module.board.issue.exception re-exports, in a sorted __all__, the classes of exception/issue_errors.py:\n  - SEIssueError(SEBoardError), with SEBoardError from hscaffold.module.board.exception; EXIT_CODE is inherited, ExitCode.FAILURE\n  - SEIssueFilingFailed(SEIssueError)\n  - SEIssueFilingUnavailable(SEIssueError)\n  - Each is built as SEXxx(cause: str, action: str), like every SEError.\n\nModule\n\n- hscaffold.module.board.issue.filing.filing: class CustomerIssueFiling, which files a customer issue through the Git host adapter and puts it in the first column of the board.\n  - def __init__(self, host: GitHostAdapter, tool: Optional[ProjectToolAdapter] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - GitHostAdapter is from hscaffold.extension.adapter.git.host, and ProjectToolAdapter from hscaffold.extension.adapter.pm.tool.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue\n    1. The labels are [labels.label_of(kind)], plus labels.approval_label when host.caller == GitCaller.AGENT.\n    2. host.ensure_label(name, colour) runs for each label, with labels.colour_of(kind) or approval_colour. A returned Degradation is logged at WARNING and the filing goes on.\n    3. host.create_issue(title, body, labels):\n       - a Degradation raises SEIssueFilingUnavailable, after an ERROR log;\n       - an SEGitHostError raises SEIssueFilingFailed from it, after an ERROR log. SEGitHostError is the base of SEGitHostRefusedError and SEGitHostUnreachableError, from hscaffold.model.extension.adapter.git.exception.\n    4. With a tool, tool.move_item(created.address, TicketState.BACKLOG) runs, with TicketState from hscaffold.model.extension.adapter.pm.enums:\n       - a BoardItem gives on_board True;\n       - a pm Degradation, or an SEProjectToolError from hscaffold.model.extension.adapter.pm.exception, gives on_board False and board_problem set to the reason or the error's cause, logged at WARNING and never raised.\n       - With no tool, on_board is False and board_problem is None.\n    5. awaiting_approval is True when the approval label is among the labels.\n    6. The created issue is logged at INFO, with its number.",
    "done_when": "`uv run ruff check tests/module/board/issue/filing tests/module/board/issue/exception` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/board/issue/filing tests/module/board/issue/exception -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue\n  - kind: CustomerIssueKind\n  - labels: List[str]\n  - awaiting_approval: bool\n  - on_board: bool\n  - board_problem: Optional[str] = None\n  - on_board True with a board_problem is refused.\n\nModule errors\n\n- hscaffold.module.board.issue.exception re-exports, in a sorted __all__, the classes of exception/issue_errors.py:\n  - SEIssueError(SEBoardError), with SEBoardError from hscaffold.module.board.exception; EXIT_CODE is inherited, ExitCode.FAILURE\n  - SEIssueFilingFailed(SEIssueError)\n  - SEIssueFilingUnavailable(SEIssueError)\n  - Each is built as SEXxx(cause: str, action: str), like every SEError.\n\nModule\n\n- hscaffold.module.board.issue.filing.filing: class CustomerIssueFiling, which files a customer issue through the Git host adapter and puts it in the first column of the board.\n  - def __init__(self, host: GitHostAdapter, tool: Optional[ProjectToolAdapter] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - GitHostAdapter is from hscaffold.extension.adapter.git.host, and ProjectToolAdapter from hscaffold.extension.adapter.pm.tool.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue\n    1. The labels are [labels.label_of(kind)], plus labels.approval_label when host.caller == GitCaller.AGENT.\n    2. host.ensure_label(name, colour) runs for each label, with labels.colour_of(kind) or approval_colour. A returned Degradation is logged at WARNING and the filing goes on.\n    3. host.create_issue(title, body, labels):\n       - a Degradation raises SEIssueFilingUnavailable, after an ERROR log;\n       - an SEGitHostError raises SEIssueFilingFailed from it, after an ERROR log. SEGitHostError is the base of SEGitHostRefusedError and SEGitHostUnreachableError, from hscaffold.model.extension.adapter.git.exception.\n    4. With a tool, tool.move_item(created.address, TicketState.BACKLOG) runs, with TicketState from hscaffold.model.extension.adapter.pm.enums:\n       - a BoardItem gives on_board True;\n       - a pm Degradation, or an SEProjectToolError from hscaffold.model.extension.adapter.pm.exception, gives on_board False and board_problem set to the reason or the error's cause, logged at WARNING and never raised.\n       - With no tool, on_board is False and board_problem is None.\n    5. awaiting_approval is True when the approval label is among the labels.\n    6. The created issue is logged at INFO, with its number.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the approval label: refusal and plannable",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/issue/approval/stand_in_tool.py",
      "tests/module/board/issue/approval/test_approval.py"
    ],
    "brief": "Write the tests of `IssueApproval`, before it exists, against the interface below, in one `TestIssueApproval` class.\n\n- Use the real plain Git adapter of `src/hscaffold/extension/adapter/git/plain/plain.py`, built with the caller each test needs.\n- `stand_in_tool.py` holds one concrete `ProjectToolAdapter`. It records `remove_label` calls and gives the stand-in board items; every other operation returns a degradation. Use no `unittest.mock`.\n\nCover:\n\n- the agent role calling `remove` raises `SEGitHostReservedError`, logs the refusal at ERROR, and never reaches the tool's `remove_label` (acceptance criterion 4);\n- a person's `remove` calls `remove_label(tool_id, approval_label)` and returns its result;\n- `plannable` is False for a `BoardItem` whose labels hold the approval label;\n- `plannable` is True once a maintainer has removed it (acceptance criterion 5);\n- a different label does not block planning.\n\nSpecifications:\n\n- UC-F6-07, main flow steps 5 and 6, error flow 5a and acceptance criteria 3 and 4 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);\n- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);\n- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).\n\nInterface (the tests and the code meet on it): Models used\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n\nAdapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and adapter.caller == GitCaller.AGENT.\n    - Any other case passes.\n\nModule\n\n- hscaffold.module.board.issue.approval.approval: class IssueApproval, the approval label of the issues an agent files.\n  - def __init__(self, host: GitHostAdapter, tool: ProjectToolAdapter, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def plannable(self, item: BoardItem) -> bool\n    - True when labels.approval_label is not in item.labels. BoardItem is from hscaffold.model.extension.adapter.pm.board.item.item.\n  - def remove(self, tool_id: str) -> Optional[Degradation]\n    - First ApprovalLabelGuard(host, labels.approval_label).check_removal(labels.approval_label), which raises SEGitHostReservedError for an agent.\n    - Then it returns tool.remove_label(tool_id, labels.approval_label), logged at INFO. Degradation is the pm one, from hscaffold.model.extension.adapter.pm.degradation.degradation.",
    "done_when": "`uv run ruff check tests/module/board/issue/approval` prints no error, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/board/issue/approval -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Models used\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n\nAdapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and adapter.caller == GitCaller.AGENT.\n    - Any other case passes.\n\nModule\n\n- hscaffold.module.board.issue.approval.approval: class IssueApproval, the approval label of the issues an agent files.\n  - def __init__(self, host: GitHostAdapter, tool: ProjectToolAdapter, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def plannable(self, item: BoardItem) -> bool\n    - True when labels.approval_label is not in item.labels. BoardItem is from hscaffold.model.extension.adapter.pm.board.item.item.\n  - def remove(self, tool_id: str) -> Optional[Degradation]\n    - First ApprovalLabelGuard(host, labels.approval_label).check_removal(labels.approval_label), which raises SEGitHostReservedError for an agent.\n    - Then it returns tool.remove_label(tool_id, labels.approval_label), logged at INFO. Degradation is the pm one, from hscaffold.model.extension.adapter.pm.degradation.degradation.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the shipped issue templates and the board-issue catalogue",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/issue/form/test_template.py"
    ],
    "brief": "Write one `TestIssueTemplates` class. It reads the shipped files directly, with no engine class but `IssueLabels` and `AppConfigFile`.\n\n- The `board-issue` section of `src/hscaffold/conf/app.yaml` validates as `IssueLabels`, with the Proposed defaults of UC-F6-07: `needs-maintainer-approval`, `USER-REPORTED-BUG` and `USER-FEATURE-REQUEST`.\n- `conf/templates/adapter/git/github/form/bug-report.yml`, `feature-request.yml` and `config.yml` exist.\n- The `labels` of each GitHub form equal the catalogue's kind label.\n- Every GitHub form's first markdown block names secrets and personal data, and says to mask logs and screenshots.\n- `config.yml` holds `blank_issues_enabled: false` and a `{{ site }}`/`{{ repository }}` placeholder in its security link.\n- `conf/templates/adapter/git/gitlab/issue/bug.md` and `feature.md` warn against secrets and personal data, and carry the catalogue's kind label in their `/label` quick action.\n\nSpecifications:\n\n- UC-F6-07, \"Commands and configuration\", main flow step 2 and flow A4 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- the privacy budget (docs/specs/05-non-functional/privacy.md);\n- REQ-T03-02 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md) and REQ-T03-03 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md);\n- D38: data placement and kebab-case keys, as AGENT.md states it.\n\nInterface (the tests and the code meet on it): Models used\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.\n  - approval_label: str, alias \"approval-label\", default \"needs-maintainer-approval\"\n  - approval_colour: str, alias \"approval-colour\", default \"b60205\"\n  - bug_label: str, alias \"bug-label\", default \"USER-REPORTED-BUG\"\n  - bug_colour: str, alias \"bug-colour\", default \"d73a4a\"\n  - feature_label: str, alias \"feature-label\", default \"USER-FEATURE-REQUEST\"\n  - feature_colour: str, alias \"feature-colour\", default \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n\nCatalogue\n\n- The section is read as AppConfigFile().section(\"board-issue\"), with AppConfigFile from hscaffold.core.config.app.file.",
    "done_when": "`uv run ruff check tests/module/board/issue/form/test_template.py` prints no error, `uv run pytest tests/convention -n 2` passes, and the test fails only on the missing `IssueLabels` module, the missing `board-issue` section and the template content still to be written.",
    "interface": "Models used\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.\n  - approval_label: str, alias \"approval-label\", default \"needs-maintainer-approval\"\n  - approval_colour: str, alias \"approval-colour\", default \"b60205\"\n  - bug_label: str, alias \"bug-label\", default \"USER-REPORTED-BUG\"\n  - bug_colour: str, alias \"bug-colour\", default \"d73a4a\"\n  - feature_label: str, alias \"feature-label\", default \"USER-FEATURE-REQUEST\"\n  - feature_colour: str, alias \"feature-colour\", default \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n\nCatalogue\n\n- The section is read as AppConfigFile().section(\"board-issue\"), with AppConfigFile from hscaffold.core.config.app.file.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of init writing the forms and listing them in the manifest",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/step/file/test_issue_form.py",
      "tests/module/setup/generation/step/performer/test_issue_form.py"
    ],
    "brief": "Write the tests of the init wiring, before it exists, against the interface below. Follow the existing `tests/module/setup/generation/step/file/test_pipeline.py` and `tests/module/setup/generation/step/performer/test_performer.py` in a `tmp_path` project.\n\n- `TestStepFilesIssueForms`:\n  - on GitHub, `StepFiles.render_issue_forms` gives a `ManagedFile` for each form path;\n  - `StepFiles.write` then writes them, and the scope's `.hscaffold/manifest.json` (read with `ManifestFile().read`) lists each path with its hash (acceptance criterion 2);\n  - with plain Git it gives an empty list, so nothing is written (acceptance criterion 8);\n  - after a form file is edited by hand, its bytes no longer match the hash the manifest holds, the drift UC-F3-04 checks.\n- `TestPerformerIssueForms`: the CI step of a GitHub project writes the issue forms beside the pipeline, and the manifest lists them.\n\nSpecifications:\n\n- UC-F6-07, \"Files written\" and acceptance criteria 1 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md);\n- REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md).\n\nThis covers acceptance criterion 2 of TICKET.md.\n\nInterface (the tests and the code meet on it): Module used\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each form path, and the (adapter ID, template id, kind) of each. Both are empty when the host degrades issue_form_files.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n\nSetup wiring\n\n- hscaffold.module.setup.generation.step.file.file: StepFiles gains one sync public method, after render_pipeline:\n  - def render_issue_forms(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n    - It calls IssueFormRender(self.lookup).render(config). When that gives no text, it logs at DEBUG and returns [].\n    - Otherwise it returns self._merge(config, texts, origins, scope_root), sorted by path. ManagedFile is from hscaffold.model.engine.managed.file.file.\n- hscaffold.module.setup.generation.step.performer.performer: the CI step (SetupStepKind.CI) writes the files of render_issue_forms with self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file) after the pipeline, through a new sync private helper _issue_forms(self, project_root: Path) -> None. The manifest of the project scope therefore lists them. No new public method.",
    "done_when": "`uv run ruff check tests/module/setup/generation/step` prints no error, `uv run pytest tests/convention -n 2` passes, and the two new files fail only because `render_issue_forms` and the CI-step wiring do not exist yet, while the other tests of `tests/module/setup/generation/step` still pass.",
    "interface": "Module used\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each form path, and the (adapter ID, template id, kind) of each. Both are empty when the host degrades issue_form_files.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n\nSetup wiring\n\n- hscaffold.module.setup.generation.step.file.file: StepFiles gains one sync public method, after render_pipeline:\n  - def render_issue_forms(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n    - It calls IssueFormRender(self.lookup).render(config). When that gives no text, it logs at DEBUG and returns [].\n    - Otherwise it returns self._merge(config, texts, origins, scope_root), sorted by path. ManagedFile is from hscaffold.model.engine.managed.file.file.\n- hscaffold.module.setup.generation.step.performer.performer: the CI step (SetupStepKind.CI) writes the files of render_issue_forms with self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file) after the pipeline, through a new sync private helper _issue_forms(self, project_root: Path) -> None. The manifest of the project scope therefore lists them. No new public method.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Models of the issue module",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/board/issue/__init__.py",
      "src/hscaffold/model/module/board/issue/enums.py",
      "src/hscaffold/model/module/board/issue/label/__init__.py",
      "src/hscaffold/model/module/board/issue/label/label.py",
      "src/hscaffold/model/module/board/issue/label/exception/__init__.py",
      "src/hscaffold/model/module/board/issue/label/exception/issue_labels_exceptions.py",
      "src/hscaffold/model/module/board/issue/filed/__init__.py",
      "src/hscaffold/model/module/board/issue/filed/filed.py",
      "src/hscaffold/model/module/board/issue/filed/exception/__init__.py",
      "src/hscaffold/model/module/board/issue/filed/exception/filed_customer_issue_exceptions.py",
      "src/hscaffold/model/module/board/issue/report/__init__.py",
      "src/hscaffold/model/module/board/issue/report/report.py",
      "src/hscaffold/model/module/board/issue/report/exception/__init__.py",
      "src/hscaffold/model/module/board/issue/report/exception/issue_form_report_exceptions.py"
    ],
    "brief": "Create the models of the interface below, so that K01's tests pass.\n\nFollow the Pydantic rules of AGENT.md:\n\n- every field has `Field(description=...)` and a `validate_<field>` validator in `mode=\"before\"`, with no `@classmethod`;\n- reject `bool` where a number or a string is expected, strip strings and refuse empty ones;\n- messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first ending with `# noqa: E501`;\n- Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`;\n- the exceptions grouped in their `<model>_exceptions.py`, base first, re-exported by `exception/__init__.py` in a sorted `__all__`;\n- the enum in `enums.py` with `@unique` and its members under `Attributes:`;\n- `match`/`case` on `CustomerIssueKind`.\n\nModels never log, and import only `hscaffold.model` and `hscaffold.core.exception`.\n\nSpecifications:\n\n- UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), its keys `board.approval-label` and `board.issue-labels` with their Proposed defaults;\n- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);\n- D37 and D38 as AGENT.md states them;\n- the repository layout (docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Models, package hscaffold.model.module.board.issue. They are Pydantic models with ConfigDict(extra=\"forbid\", frozen=True), and import only hscaffold.model and hscaffold.core.exception. They never log. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default.\n\n- hscaffold.model.module.board.issue.enums\n  - @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), the board-issue section of conf/app.yaml.\n  - Config: ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True). Each field has a kebab-case alias.\n  - COLOUR_PATTERN: ClassVar[str] = r\"^[0-9a-f]{6}$\"\n  - approval_label: str, alias \"approval-label\", default \"needs-maintainer-approval\"\n  - approval_colour: str, alias \"approval-colour\", default \"b60205\"\n  - bug_label: str, alias \"bug-label\", default \"USER-REPORTED-BUG\"\n  - bug_colour: str, alias \"bug-colour\", default \"d73a4a\"\n  - feature_label: str, alias \"feature-label\", default \"USER-FEATURE-REQUEST\"\n  - feature_colour: str, alias \"feature-colour\", default \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str: bug_label for BUG, feature_label for FEATURE, through match/case.\n  - def colour_of(self, kind: CustomerIssueKind) -> str: bug_colour or feature_colour, the same way.\n  - Rules:\n    - A label is a stripped, non-empty string, else SEIssueLabelsInvalidLabel.\n    - A colour is six hexadecimal digits: a leading \"#\" is removed and upper case is lowered. Anything else raises SEIssueLabelsInvalidColour.\n    - A model_validator(mode=\"after\") raises SEIssueLabelsDuplicateLabel when the approval label equals the bug or the feature label.\n- hscaffold.model.module.board.issue.label.exception re-exports, in a sorted __all__, the classes of label/exception/issue_labels_exceptions.py:\n  - SEInvalidIssueLabelsException(SEInvalidModelException), from hscaffold.core.exception\n  - SEIssueLabelsDuplicateLabel, SEIssueLabelsInvalidColour and SEIssueLabelsInvalidLabel, each a subclass of SEInvalidIssueLabelsException\n\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue, from hscaffold.model.extension.adapter.git.issue.issue\n  - kind: CustomerIssueKind\n  - labels: List[str]: a non-empty list of stripped, non-empty strings with no duplicates, else SEFiledCustomerIssueInvalidLabels\n  - awaiting_approval: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - on_board: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - board_problem: Optional[str] = None: stripped and non-empty when given, else SEFiledCustomerIssueInvalidBoardProblem\n  - A model_validator(mode=\"after\") raises SEFiledCustomerIssueBoardMismatch when on_board is True and board_problem is set.\n- hscaffold.model.module.board.issue.filed.exception re-exports, in a sorted __all__, the classes of filed/exception/filed_customer_issue_exceptions.py:\n  - SEInvalidFiledCustomerIssueException(SEInvalidModelException)\n  - SEFiledCustomerIssueBoardMismatch, SEFiledCustomerIssueInvalidBoardProblem, SEFiledCustomerIssueInvalidFlag and SEFiledCustomerIssueInvalidLabels, each a subclass of SEInvalidFiledCustomerIssueException\n\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel), what rendering the issue forms of a host gave.\n  - host: str: the Git host adapter's ID, stripped and non-empty, else SEIssueFormReportInvalidHost\n  - paths: List[str] = []: the relative POSIX paths rendered, sorted, unique and non-empty, else SEIssueFormReportInvalidPaths\n  - skipped: Dict[str, str] = {}: each form path not rendered, with its reason. Both are non-empty strings, else SEIssueFormReportInvalidSkipped.\n  - degradation: Optional[Degradation] = None: Degradation is from hscaffold.model.extension.adapter.git.degradation.degradation.\n  - def off(self) -> bool: True when degradation is set and degradation.off is True.\n- hscaffold.model.module.board.issue.report.exception re-exports, in a sorted __all__, the classes of report/exception/issue_form_report_exceptions.py:\n  - SEInvalidIssueFormReportException(SEInvalidModelException)\n  - SEIssueFormReportInvalidHost, SEIssueFormReportInvalidPaths and SEIssueFormReportInvalidSkipped, each a subclass of SEInvalidIssueFormReportException",
    "done_when": "`uv run pytest tests/model/module/board/issue -n 2` passes, `uv run ruff check src/hscaffold/model/module/board/issue` and `uv run mypy src/hscaffold/model/module/board/issue` print no error, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models, package hscaffold.model.module.board.issue. They are Pydantic models with ConfigDict(extra=\"forbid\", frozen=True), and import only hscaffold.model and hscaffold.core.exception. They never log. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default.\n\n- hscaffold.model.module.board.issue.enums\n  - @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), the board-issue section of conf/app.yaml.\n  - Config: ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True, validate_default=True). Each field has a kebab-case alias.\n  - COLOUR_PATTERN: ClassVar[str] = r\"^[0-9a-f]{6}$\"\n  - approval_label: str, alias \"approval-label\", default \"needs-maintainer-approval\"\n  - approval_colour: str, alias \"approval-colour\", default \"b60205\"\n  - bug_label: str, alias \"bug-label\", default \"USER-REPORTED-BUG\"\n  - bug_colour: str, alias \"bug-colour\", default \"d73a4a\"\n  - feature_label: str, alias \"feature-label\", default \"USER-FEATURE-REQUEST\"\n  - feature_colour: str, alias \"feature-colour\", default \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str: bug_label for BUG, feature_label for FEATURE, through match/case.\n  - def colour_of(self, kind: CustomerIssueKind) -> str: bug_colour or feature_colour, the same way.\n  - Rules:\n    - A label is a stripped, non-empty string, else SEIssueLabelsInvalidLabel.\n    - A colour is six hexadecimal digits: a leading \"#\" is removed and upper case is lowered. Anything else raises SEIssueLabelsInvalidColour.\n    - A model_validator(mode=\"after\") raises SEIssueLabelsDuplicateLabel when the approval label equals the bug or the feature label.\n- hscaffold.model.module.board.issue.label.exception re-exports, in a sorted __all__, the classes of label/exception/issue_labels_exceptions.py:\n  - SEInvalidIssueLabelsException(SEInvalidModelException), from hscaffold.core.exception\n  - SEIssueLabelsDuplicateLabel, SEIssueLabelsInvalidColour and SEIssueLabelsInvalidLabel, each a subclass of SEInvalidIssueLabelsException\n\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue, from hscaffold.model.extension.adapter.git.issue.issue\n  - kind: CustomerIssueKind\n  - labels: List[str]: a non-empty list of stripped, non-empty strings with no duplicates, else SEFiledCustomerIssueInvalidLabels\n  - awaiting_approval: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - on_board: bool: a real bool only, else SEFiledCustomerIssueInvalidFlag\n  - board_problem: Optional[str] = None: stripped and non-empty when given, else SEFiledCustomerIssueInvalidBoardProblem\n  - A model_validator(mode=\"after\") raises SEFiledCustomerIssueBoardMismatch when on_board is True and board_problem is set.\n- hscaffold.model.module.board.issue.filed.exception re-exports, in a sorted __all__, the classes of filed/exception/filed_customer_issue_exceptions.py:\n  - SEInvalidFiledCustomerIssueException(SEInvalidModelException)\n  - SEFiledCustomerIssueBoardMismatch, SEFiledCustomerIssueInvalidBoardProblem, SEFiledCustomerIssueInvalidFlag and SEFiledCustomerIssueInvalidLabels, each a subclass of SEInvalidFiledCustomerIssueException\n\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel), what rendering the issue forms of a host gave.\n  - host: str: the Git host adapter's ID, stripped and non-empty, else SEIssueFormReportInvalidHost\n  - paths: List[str] = []: the relative POSIX paths rendered, sorted, unique and non-empty, else SEIssueFormReportInvalidPaths\n  - skipped: Dict[str, str] = {}: each form path not rendered, with its reason. Both are non-empty strings, else SEIssueFormReportInvalidSkipped.\n  - degradation: Optional[Degradation] = None: Degradation is from hscaffold.model.extension.adapter.git.degradation.degradation.\n  - def off(self) -> bool: True when degradation is set and degradation.off is True.\n- hscaffold.model.module.board.issue.report.exception re-exports, in a sorted __all__, the classes of report/exception/issue_form_report_exceptions.py:\n  - SEInvalidIssueFormReportException(SEInvalidModelException)\n  - SEIssueFormReportInvalidHost, SEIssueFormReportInvalidPaths and SEIssueFormReportInvalidSkipped, each a subclass of SEInvalidIssueFormReportException",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The adapter's approval-label guard",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/extension/adapter/git/label/__init__.py",
      "src/hscaffold/extension/adapter/git/label/label.py"
    ],
    "brief": "Create `ApprovalLabelGuard` in the Git host adapter package, as the interface below states, so that K02's tests pass.\n\nIt is the adapter's role guard for the approval label: the guard is the adapter's, not the agent's reading (UC-F6-07, \"Non-functional notes\").\n\n- Reuse `SEGitHostReservedError(adapter_id, operation, cause, action)`, exactly as `GitHostAdapter.check_caller` in `src/hscaffold/extension/adapter/git/host.py` does, with an ERROR log just before the raise.\n- Do not change `host.py`, the adapters or `docs/technical/interfaces/git-host.md`: T6.08 holds them.\n\nFollow AGENT.md:\n\n- one class in the file, a Google docstring on the class and each method;\n- the logger as the last argument, stored itself;\n- lazy log arguments, messages one sentence per line;\n- the banners, and imports under their group comments.\n\nThe adapter package imports the engine's interfaces, never another adapter.\n\nSpecifications:\n\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);\n- UC-F6-07, error flow 5a (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md);\n- docs/technical/interfaces/git-host.md, \"Reserved operations\";\n- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).\n\nInterface (the tests and the code meet on it): Adapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard, the role guard of a Git host adapter that keeps the approval label for a person.\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None. GitHostAdapter is from hscaffold.extension.adapter.git.host. The constructor stores adapter, label (stripped) and logger, as self.logger = logger if logger else getLogger(__name__).\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(self.adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and self.adapter.caller == GitCaller.AGENT. GitCaller is from hscaffold.model.extension.adapter.git.enums.\n    - Any other caller or label passes, with a DEBUG log.",
    "done_when": "`uv run pytest tests/extension/adapter/git/label -n 2` passes, `uv run ruff check src/hscaffold/extension/adapter/git/label` and `uv run mypy src/hscaffold/extension/adapter/git/label` print no error, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Adapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard, the role guard of a Git host adapter that keeps the approval label for a person.\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None. GitHostAdapter is from hscaffold.extension.adapter.git.host. The constructor stores adapter, label (stripped) and logger, as self.logger = logger if logger else getLogger(__name__).\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(self.adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and self.adapter.caller == GitCaller.AGENT. GitCaller is from hscaffold.model.extension.adapter.git.enums.\n    - Any other caller or label passes, with a DEBUG log.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Issue form templates and the board-issue catalogue",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml",
      "src/hscaffold/conf/templates/adapter/git/github/form/feature-request.yml",
      "src/hscaffold/conf/templates/adapter/git/github/form/config.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md",
      "src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md",
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Write the data of the issue forms. You change no Python.\n\n1. **`bug-report.yml` (GitHub).** Keep the name, title prefix `[Bug]: `, the literal label `USER-REPORTED-BUG` and the existing ids.\n   - The first markdown block warns never to paste a secret, a token, a password or personal data, says to mask logs and screenshots, and says to report a security problem through the security policy, never in a public issue.\n   - Ask, as UC-F6-07 step 2 says: what happens (a required textarea), where, the version (required), how they run the product, and the evidence.\n   - Keep the two required confirmations: not reported yet, and no secret and no personal data.\n2. **`feature-request.yml` (GitHub).** The same warning block. Keep the label `USER-FEATURE-REQUEST`, the required need and the two required confirmations.\n3. **`config.yml` (new, GitHub).** `blank_issues_enabled: false`, and one `contact_links` item named after the security policy, its `url` `https://{{ site }}/{{ repository }}/security/policy`, and an `about` that says never to report a security problem in a public issue. These are the only placeholders, filled by `TemplateRenderer.fill`.\n4. **`bug.md` and `feature.md` (GitLab).** The warning against secrets and personal data, and the mask of logs and screenshots. The quick action becomes `/label ~\"USER-REPORTED-BUG\"` for the bug and `/label ~\"USER-FEATURE-REQUEST\"` for the feature.\n5. **`conf/app.yaml`.** Add one section `board-issue:` with kebab-case keys:\n   - `approval-label: needs-maintainer-approval`\n   - `approval-colour: b60205`\n   - `bug-label: USER-REPORTED-BUG`\n   - `bug-colour: d73a4a`\n   - `feature-label: USER-FEATURE-REQUEST`\n   - `feature-colour: a2eeef`\n\n   Say in a YAML comment that these are UC-F6-07's Proposed `board.approval-label` and `board.issue-labels` values.\n\nBitbucket gets no template: REQ-T03-04 says it renders no issue form, and its adapter reports the degradation.\n\nSpecifications:\n\n- UC-F6-07, step 2, flows A2 and A4, and \"Commands and configuration\" (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- REQ-T03-02 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), REQ-T03-03 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md) and REQ-T03-04 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md);\n- the GitLab adapter page (docs/technical/adapters/gitlab.md);\n- the privacy budget (docs/specs/05-non-functional/privacy.md);\n- D38: YAML only in `conf/`, kebab-case file names and keys.",
    "done_when": "`uv run pytest tests/extension/adapter/git -n 2` still passes, `uv run pytest tests/module/board/issue/form/test_template.py -n 2` fails only for the missing `IssueLabels` module until K08 lands, and every changed YAML file parses with `yaml.safe_load`, `config.yml` once its two placeholders are filled.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Issue form rendering",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/board/issue/__init__.py",
      "src/hscaffold/module/board/issue/form/__init__.py",
      "src/hscaffold/module/board/issue/form/form.py"
    ],
    "brief": "Create `IssueFormRender` as the interface below states, so that K03's and K06's tests pass.\n\n- Model it on `PipelineRender` of `src/hscaffold/module/setup/generation/pipeline/render.py`: the adapter from `AdapterLookup.git_host(config)`, its templates folder through `AppConfigFile().templates_of(...)`, `TemplateRenderer().fill`, and `TextFile().normalise`.\n- The code has no branch on a host's name: a host differs only by its templates.\n- `.github/ISSUE_TEMPLATE/config.yml` comes from rendering every template in the folder of a listed form, since `issue_form_files` of the GitHub adapter lists only the two forms. Do not change `src/hscaffold/extension/adapter/git/github/github.py`: T6.08 holds it.\n- Find the exception `TemplateRenderer.fill` raises for a placeholder with no value in `src/hscaffold/engine/managed/file/template/template.py`. Catch only that one, and record the path under `skipped` with a WARNING.\n- Log at INFO what was rendered (counts and paths, never content), at DEBUG each decision, and at WARNING each degradation.\n\nFollow AGENT.md: one class, docstrings, the logger last, banners, imports and typing.\n\nSpecifications:\n\n- UC-F6-07, flows A2, A3 and A4 and acceptance criteria 1, 5, 6 and 7 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- REQ-T03-01 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md) and REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);\n- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and docs/technical/interfaces/git-host.md, \"Degradations\";\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);\n- the repository layout (docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel)\n  - host: str\n  - paths: List[str] = [], sorted and unique\n  - skipped: Dict[str, str] = {}, each path with its reason\n  - degradation: Optional[Degradation] = None, from hscaffold.model.extension.adapter.git.degradation.degradation\n  - def off(self) -> bool: True when degradation is set and degradation.off\n\nModule\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender, which renders the issue forms of the configured Git host.\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - AdapterLookup is from hscaffold.extension.adapter.lookup.lookup; a new one is made when lookup is None.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")), with AppConfigFile from hscaffold.core.config.app.file.\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each path, and the (adapter ID, template id, kind) of each path. HarnessConfig is from hscaffold.model.core.config.harness.config.config, and ManagedFileKind from hscaffold.model.core.file.enums.\n    - Both are empty when issue_form_files() returns a Degradation.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n  - How it renders:\n    - It takes the adapter from lookup.git_host(config), and the files from adapter.issue_form_files().\n    - The templates folder is AppConfigFile().templates_of(Path(inspect.getfile(type(adapter)))).\n    - Each listed PipelineFile is rendered with TemplateRenderer().fill. So is every other file in the folder of a listed template, not searching deeper, written to the folder of that form's path under its own name; on GitHub, form/config.yml becomes .github/ISSUE_TEMPLATE/config.yml.\n    - The fill values are \"bug-label\", \"feature-label\" and \"approval-label\" from IssueLabels, plus \"site\" and \"repository\" from config.git, given only when set.\n    - A template that needs a value that is not set is not rendered. It goes to IssueFormReport.skipped with its reason, logged at WARNING.\n    - Each text is normalised by TextFile().normalise and ends with one line feed.\n    - No content of a file is logged, and the code has no branch on a host's name.",
    "done_when": "`uv run pytest tests/module/board/issue/form -n 2` passes, `uv run ruff check src/hscaffold/module/board/issue` and `uv run mypy src/hscaffold/module/board/issue` print no error, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases and populate_by_name=True.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.report.report: class IssueFormReport(BaseModel)\n  - host: str\n  - paths: List[str] = [], sorted and unique\n  - skipped: Dict[str, str] = {}, each path with its reason\n  - degradation: Optional[Degradation] = None, from hscaffold.model.extension.adapter.git.degradation.degradation\n  - def off(self) -> bool: True when degradation is set and degradation.off\n\nModule\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender, which renders the issue forms of the configured Git host.\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - AdapterLookup is from hscaffold.extension.adapter.lookup.lookup; a new one is made when lookup is None.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")), with AppConfigFile from hscaffold.core.config.app.file.\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each path, and the (adapter ID, template id, kind) of each path. HarnessConfig is from hscaffold.model.core.config.harness.config.config, and ManagedFileKind from hscaffold.model.core.file.enums.\n    - Both are empty when issue_form_files() returns a Degradation.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n  - How it renders:\n    - It takes the adapter from lookup.git_host(config), and the files from adapter.issue_form_files().\n    - The templates folder is AppConfigFile().templates_of(Path(inspect.getfile(type(adapter)))).\n    - Each listed PipelineFile is rendered with TemplateRenderer().fill. So is every other file in the folder of a listed template, not searching deeper, written to the folder of that form's path under its own name; on GitHub, form/config.yml becomes .github/ISSUE_TEMPLATE/config.yml.\n    - The fill values are \"bug-label\", \"feature-label\" and \"approval-label\" from IssueLabels, plus \"site\" and \"repository\" from config.git, given only when set.\n    - A template that needs a value that is not set is not rendered. It goes to IssueFormReport.skipped with its reason, logged at WARNING.\n    - Each text is normalised by TextFile().normalise and ends with one line feed.\n    - No content of a file is logged, and the code has no branch on a host's name.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Filing a customer issue with the approval label, and the issue errors",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/board/issue/exception/__init__.py",
      "src/hscaffold/module/board/issue/exception/issue_errors.py",
      "src/hscaffold/module/board/issue/filing/__init__.py",
      "src/hscaffold/module/board/issue/filing/filing.py"
    ],
    "brief": "Create the `SEIssue` errors and `CustomerIssueFiling` as the interface below states, so that K04's tests pass.\n\n- The issue is made on the Git host first, and only then put on the board. A board failure (a degradation, or an `SEProjectToolError`) is reported in `FiledCustomerIssue.board_problem` and logged at WARNING, never raised: the issue still exists on the host (error flow 4a). The repair by `hscaffold board sync` is out of scope.\n- The board call changes no tracked file (BR-F6-02).\n- Keep the cause with `raise ... from error`, and log at ERROR before each raise.\n- Never log the body of the issue, only its number, address and labels.\n- The errors file holds one family, base first, re-exported in a sorted `__all__`.\n\nFollow AGENT.md: one class per file, docstrings, the logger last, banners, imports and typing.\n\nSpecifications:\n\n- UC-F6-07, flow A1, error flow 4a and acceptance criteria 2 and 9 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) and BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md);\n- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);\n- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) and docs/technical/interfaces/git-host.md.\n\nInterface (the tests and the code meet on it): Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue\n  - kind: CustomerIssueKind\n  - labels: List[str]\n  - awaiting_approval: bool\n  - on_board: bool\n  - board_problem: Optional[str] = None\n  - on_board True with a board_problem is refused.\n\nModule errors\n\n- hscaffold.module.board.issue.exception re-exports, in a sorted __all__, the classes of exception/issue_errors.py:\n  - SEIssueError(SEBoardError), with SEBoardError from hscaffold.module.board.exception; EXIT_CODE is inherited, ExitCode.FAILURE\n  - SEIssueFilingFailed(SEIssueError)\n  - SEIssueFilingUnavailable(SEIssueError)\n  - Each is built as SEXxx(cause: str, action: str), like every SEError.\n\nModule\n\n- hscaffold.module.board.issue.filing.filing: class CustomerIssueFiling, which files a customer issue through the Git host adapter and puts it in the first column of the board.\n  - def __init__(self, host: GitHostAdapter, tool: Optional[ProjectToolAdapter] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - GitHostAdapter is from hscaffold.extension.adapter.git.host, and ProjectToolAdapter from hscaffold.extension.adapter.pm.tool.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue\n    1. The labels are [labels.label_of(kind)], plus labels.approval_label when host.caller == GitCaller.AGENT.\n    2. host.ensure_label(name, colour) runs for each label, with labels.colour_of(kind) or approval_colour. A returned Degradation is logged at WARNING and the filing goes on.\n    3. host.create_issue(title, body, labels):\n       - a Degradation raises SEIssueFilingUnavailable, after an ERROR log;\n       - an SEGitHostError raises SEIssueFilingFailed from it, after an ERROR log. SEGitHostError is the base of SEGitHostRefusedError and SEGitHostUnreachableError, from hscaffold.model.extension.adapter.git.exception.\n    4. With a tool, tool.move_item(created.address, TicketState.BACKLOG) runs, with TicketState from hscaffold.model.extension.adapter.pm.enums:\n       - a BoardItem gives on_board True;\n       - a pm Degradation, or an SEProjectToolError from hscaffold.model.extension.adapter.pm.exception, gives on_board False and board_problem set to the reason or the error's cause, logged at WARNING and never raised.\n       - With no tool, on_board is False and board_problem is None.\n    5. awaiting_approval is True when the approval label is among the labels.\n    6. The created issue is logged at INFO, with its number.",
    "done_when": "`uv run pytest tests/module/board/issue/filing tests/module/board/issue/exception -n 2` passes, `uv run ruff check src/hscaffold/module/board/issue` and `uv run mypy src/hscaffold/module/board/issue` print no error, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models used, package hscaffold.model.module.board.issue (frozen Pydantic models, extra=\"forbid\"):\n\n- hscaffold.model.module.board.issue.enums: @unique class CustomerIssueKind(StrEnum): BUG = \"bug\", FEATURE = \"feature\".\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n- hscaffold.model.module.board.issue.filed.filed: class FiledCustomerIssue(BaseModel)\n  - issue: GitIssue\n  - kind: CustomerIssueKind\n  - labels: List[str]\n  - awaiting_approval: bool\n  - on_board: bool\n  - board_problem: Optional[str] = None\n  - on_board True with a board_problem is refused.\n\nModule errors\n\n- hscaffold.module.board.issue.exception re-exports, in a sorted __all__, the classes of exception/issue_errors.py:\n  - SEIssueError(SEBoardError), with SEBoardError from hscaffold.module.board.exception; EXIT_CODE is inherited, ExitCode.FAILURE\n  - SEIssueFilingFailed(SEIssueError)\n  - SEIssueFilingUnavailable(SEIssueError)\n  - Each is built as SEXxx(cause: str, action: str), like every SEError.\n\nModule\n\n- hscaffold.module.board.issue.filing.filing: class CustomerIssueFiling, which files a customer issue through the Git host adapter and puts it in the first column of the board.\n  - def __init__(self, host: GitHostAdapter, tool: Optional[ProjectToolAdapter] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - GitHostAdapter is from hscaffold.extension.adapter.git.host, and ProjectToolAdapter from hscaffold.extension.adapter.pm.tool.\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def file(self, title: str, body: str, kind: CustomerIssueKind) -> FiledCustomerIssue\n    1. The labels are [labels.label_of(kind)], plus labels.approval_label when host.caller == GitCaller.AGENT.\n    2. host.ensure_label(name, colour) runs for each label, with labels.colour_of(kind) or approval_colour. A returned Degradation is logged at WARNING and the filing goes on.\n    3. host.create_issue(title, body, labels):\n       - a Degradation raises SEIssueFilingUnavailable, after an ERROR log;\n       - an SEGitHostError raises SEIssueFilingFailed from it, after an ERROR log. SEGitHostError is the base of SEGitHostRefusedError and SEGitHostUnreachableError, from hscaffold.model.extension.adapter.git.exception.\n    4. With a tool, tool.move_item(created.address, TicketState.BACKLOG) runs, with TicketState from hscaffold.model.extension.adapter.pm.enums:\n       - a BoardItem gives on_board True;\n       - a pm Degradation, or an SEProjectToolError from hscaffold.model.extension.adapter.pm.exception, gives on_board False and board_problem set to the reason or the error's cause, logged at WARNING and never raised.\n       - With no tool, on_board is False and board_problem is None.\n    5. awaiting_approval is True when the approval label is among the labels.\n    6. The created issue is logged at INFO, with its number.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The approval label: guarded removal and the plannable rule",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/board/issue/approval/__init__.py",
      "src/hscaffold/module/board/issue/approval/approval.py"
    ],
    "brief": "Create `IssueApproval` as the interface below states, so that K05's tests pass.\n\n- The removal goes through `ApprovalLabelGuard`, the adapter's role guard, before the project-management tool is ever called. An agent is refused, and the refusal is logged by the guard.\n- A person's removal goes to `ProjectToolAdapter.remove_label` with the approval label, logged at INFO. A maintainer may also remove the label on the host itself (UC-F6-07, step 5).\n- `plannable` reads the labels of a `BoardItem`. It is a one-line predicate, so it needs no log.\n\nFollow AGENT.md: one class, docstrings, the logger last, banners, imports and typing. `src/` never passes a logger when it creates a class.\n\nSpecifications:\n\n- UC-F6-07, steps 5 and 6, error flow 5a, \"AI involvement\" and acceptance criteria 3 and 4 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);\n- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);\n- security NFR-SEC-03 (docs/specs/05-non-functional/security.md).\n\nInterface (the tests and the code meet on it): Models used\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n\nAdapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and adapter.caller == GitCaller.AGENT.\n    - Any other case passes.\n\nModule\n\n- hscaffold.module.board.issue.approval.approval: class IssueApproval, the approval label of the issues an agent files.\n  - def __init__(self, host: GitHostAdapter, tool: ProjectToolAdapter, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def plannable(self, item: BoardItem) -> bool\n    - True when labels.approval_label is not in item.labels. BoardItem is from hscaffold.model.extension.adapter.pm.board.item.item.\n  - def remove(self, tool_id: str) -> Optional[Degradation]\n    - First ApprovalLabelGuard(host, labels.approval_label).check_removal(labels.approval_label), which raises SEGitHostReservedError for an agent.\n    - Then it returns tool.remove_label(tool_id, labels.approval_label), logged at INFO. Degradation is the pm one, from hscaffold.model.extension.adapter.pm.degradation.degradation.",
    "done_when": "`uv run pytest tests/module/board/issue/approval -n 2` passes, `uv run ruff check src/hscaffold/module/board/issue/approval` and `uv run mypy src/hscaffold/module/board/issue/approval` print no error, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models used\n\n- hscaffold.model.module.board.issue.label.label: class IssueLabels(BaseModel), with kebab-case aliases.\n  - approval_label: str = \"needs-maintainer-approval\"\n  - approval_colour: str = \"b60205\"\n  - bug_label: str = \"USER-REPORTED-BUG\"\n  - bug_colour: str = \"d73a4a\"\n  - feature_label: str = \"USER-FEATURE-REQUEST\"\n  - feature_colour: str = \"a2eeef\"\n  - def label_of(self, kind: CustomerIssueKind) -> str\n  - def colour_of(self, kind: CustomerIssueKind) -> str\n\nAdapter guard\n\n- hscaffold.extension.adapter.git.label.label: class ApprovalLabelGuard\n  - OPERATION: ClassVar[str] = \"remove_approval_label\"\n  - def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None\n  - def check_removal(self, label: str) -> None\n    - Raises SEGitHostReservedError(adapter.ID, OPERATION, cause, action), from hscaffold.model.extension.adapter.git.exception, after an ERROR log, when label.strip() == self.label and adapter.caller == GitCaller.AGENT.\n    - Any other case passes.\n\nModule\n\n- hscaffold.module.board.issue.approval.approval: class IssueApproval, the approval label of the issues an agent files.\n  - def __init__(self, host: GitHostAdapter, tool: ProjectToolAdapter, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n    - labels defaults to IssueLabels.model_validate(AppConfigFile().section(\"board-issue\")).\n  - def plannable(self, item: BoardItem) -> bool\n    - True when labels.approval_label is not in item.labels. BoardItem is from hscaffold.model.extension.adapter.pm.board.item.item.\n  - def remove(self, tool_id: str) -> Optional[Degradation]\n    - First ApprovalLabelGuard(host, labels.approval_label).check_removal(labels.approval_label), which raises SEGitHostReservedError for an agent.\n    - Then it returns tool.remove_label(tool_id, labels.approval_label), logged at INFO. Degradation is the pm one, from hscaffold.model.extension.adapter.pm.degradation.degradation.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Init writes the issue forms as managed files",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/step/file/file.py",
      "src/hscaffold/module/setup/generation/step/performer/performer.py",
      "tests/module/setup/generation/step/performer/test_performer.py"
    ],
    "brief": "Wire the issue forms into `hscaffold init`, as the interface below states, so that K07's tests pass. The forms then become managed files, hashed in the manifest, overridable through the overrides folder, and checked for drift.\n\n1. **`StepFiles.render_issue_forms`.** Add it after `render_pipeline`, built the same way: `IssueFormRender(self.lookup).render(config)`, then `self._merge`.\n2. **The CI step.** In the performer, a sync private helper `_issue_forms(project_root)` writes those files through `self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file)`. The CI case of `_dispatch` calls it, so a host with forms gets them beside its pipeline, and plain Git gets none.\n\nKeep the existing behaviour and tests of the pipeline unchanged. Put sync methods before async ones in each banner section.\n\nDo not touch `module/lifecycle/` (`upgrade` and `doctor`): its README and `doctor.py` are held by T6.08, so the `upgrade` refresh and the `doctor` line are left for a later ticket.\n\nSpecifications:\n\n- UC-F6-07, \"Commands and configuration\", \"Files written\" and acceptance criteria 1, 7 and 8 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- UC-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md);\n- REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md).\n\nInterface (the tests and the code meet on it): Module used\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each form path, and the (adapter ID, template id, kind) of each. Both are empty when the host degrades issue_form_files.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n\nSetup wiring\n\n- hscaffold.module.setup.generation.step.file.file: StepFiles gains one sync public method, after render_pipeline:\n  - def render_issue_forms(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n    - It calls IssueFormRender(self.lookup).render(config). When that gives no text, it logs at DEBUG and returns [].\n    - Otherwise it returns self._merge(config, texts, origins, scope_root), sorted by path. ManagedFile is from hscaffold.model.engine.managed.file.file.\n- hscaffold.module.setup.generation.step.performer.performer: the CI step (SetupStepKind.CI) writes the files of render_issue_forms with self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file) after the pipeline, through a new sync private helper _issue_forms(self, project_root: Path) -> None. The manifest of the project scope therefore lists them. No new public method.",
    "done_when": "`uv run pytest tests/module/setup/generation/step -n 2` passes, `uv run ruff check src/hscaffold/module/setup/generation/step` and `uv run mypy src/hscaffold/module/setup/generation/step` print no error, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module used\n\n- hscaffold.module.board.issue.form.form: class IssueFormRender\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, labels: Optional[IssueLabels] = None, logger: Optional[Logger] = None) -> None\n  - def render(self, config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]\n    - Returns the text of each form path, and the (adapter ID, template id, kind) of each. Both are empty when the host degrades issue_form_files.\n  - def report(self, config: HarnessConfig) -> IssueFormReport\n\nSetup wiring\n\n- hscaffold.module.setup.generation.step.file.file: StepFiles gains one sync public method, after render_pipeline:\n  - def render_issue_forms(self, config: HarnessConfig, scope_root: Path) -> List[Tuple[ManagedFile, bytes]]\n    - It calls IssueFormRender(self.lookup).render(config). When that gives no text, it logs at DEBUG and returns [].\n    - Otherwise it returns self._merge(config, texts, origins, scope_root), sorted by path. ManagedFile is from hscaffold.model.engine.managed.file.file.\n- hscaffold.module.setup.generation.step.performer.performer: the CI step (SetupStepKind.CI) writes the files of render_issue_forms with self.files.write(project_root, AiToolScope.PROJECT, files, self._on_file) after the pipeline, through a new sync private helper _issue_forms(self, project_root: Path) -> None. The manifest of the project scope therefore lists them. No new public method.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "READMEs of the board module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/module/board/README.md",
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/upgrade/render/render.py",
      "tests/module/lifecycle/upgrade/render/test_pipeline.py"
    ],
    "brief": "Update the two READMEs to the shape of the `readme` skill (`.claude/skills/readme/`). Write prose on how the code works, keep the Mermaid diagrams, and draw no graph: no task touches `.graphify/` (TKT-29).\n\n**`src/hscaffold/module/board/README.md`:**\n\n- Move T6.07 from \"What the roadmap will deliver\" to \"What is built\": `issue/`, with `form/` (IssueFormRender), `filing/` (CustomerIssueFiling), `approval/` (IssueApproval) and `exception/` (the SEIssue errors).\n- Add a \"How the issue forms and the approval label work\" section:\n  - the forms rendered from the host's templates, and `config.yml` as a sibling template;\n  - the degradation on Bitbucket and the feature off on plain Git;\n  - an agent's issue created with its kind label and the approval label, then moved to the first column, a board failure reported and never raised;\n  - the removal refused to an agent by the adapter's `ApprovalLabelGuard`, and `plannable`.\n- Add BR-F6-05 and REQ-T08-04 to the business logic, and the classes to the class diagram and to the structure tree.\n- Record what is left for later: the `upgrade` refresh and the `doctor` line, held by T6.08's files, and `board sync`.\n\n**`src/hscaffold/model/module/board/README.md`:** add the `issue/` models (CustomerIssueKind, IssueLabels, FiledCustomerIssue, IssueFormReport) with their fields and exceptions.\n\nLink, as relative paths:\n\n- UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- BR-F6-05 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md);\n- BR-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md);\n- E-F6-01 (docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md);\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nWrite in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "READMEs of setup, the Git adapters and conf",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/extension/adapter/git/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update the three READMEs to the shape of the `readme` skill (`.claude/skills/readme/`). Draw no graph and touch no `.graphify/` folder (TKT-29).\n\n- **`src/hscaffold/module/setup/README.md`:** the CI step of `init` now also writes the host's issue forms through `StepFiles.render_issue_forms`, as managed files listed in the manifest. Plain Git and Bitbucket write none.\n- **`src/hscaffold/extension/adapter/git/README.md`:**\n  - add `label/` and `ApprovalLabelGuard`, the role guard that refuses an agent the removal of the approval label with `SEGitHostReservedError` (operation `remove_approval_label`) and logs it;\n  - update the `issue_form_files` row: the GitHub forms with their `config.yml` (blank issues off, the security policy linked), and the GitLab Markdown templates.\n- **`src/hscaffold/conf/README.md`:** the `board-issue` section of `app.yaml` (the approval and kind labels and their colours, UC-F6-07's Proposed values), and the issue form templates of `templates/adapter/git/github/form/` and `templates/adapter/git/gitlab/issue/`.\n\nT5.09, T5.12 and T5.13 hold this file too. Keep your change to these additions, so that it merges beside theirs.\n\nLink, as relative paths:\n\n- UC-F6-07 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md);\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md);\n- REQ-T03-02 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), REQ-T03-03 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), REQ-T03-04 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md) and REQ-T03-05 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md);\n- I-T03-01 (docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).\n\nWrite in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/git` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
