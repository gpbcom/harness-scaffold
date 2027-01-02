# 🎫 T9.62: Git hooks and agent hooks

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)
- [📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)
- [📌 REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)
- [📌 REQ-T13-01: One catalogue of hooks, run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
- [Parity checklist](../../technical/parity.md#the-checklist)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.62 has 22 tasks. Wave 1 is 9 test-writer tasks, the parity tests among them, written before the code like the others. After them come 10 implementer tasks, one concern and one layer each. Then a doc-writer task updates the parity checklist once the code and the parity tests are in, and two doc-writer tasks update the READMEs.

The plan covers:
- **Hand-back check (criteria 1 and 2):** a worker whose only failures are in another task's or another open ticket's files is let go, and the failure is left to the done check.
- **Git hooks (criteria 3 and 4, and the tidy_staged row):** the pre-commit and pre-push hooks run through `hscaffold git-hook <name>`. The pre-commit hook also formats the staged files. They are installed by `hscaffold ticket setup`.
- **Agent hook (criterion 5):** guard-git already refuses `--no-verify` and `HSCAFFOLD_GITFLOW_BYPASS`, so only the parity tests prove it.
- **Pull request check and automerge (criteria 6 to 8):** each Git host gets pipeline templates for the pull request check and the automerge job.
- **Role guard (TKT-31 and guard_role.py rows):** guard-role refuses removing the needs-maintainer-approval label.
- **CI settings (criteria 9 to 12):** the Claude Code headless command is started with its CI settings file, and an AI tool with no CI settings file is reported as a lack.
- **Parity rows (criterion 13):** the six parity rows move to carried and their xfail marks are removed.

Most tasks avoid the files other open tickets hold. Four held files cannot be avoided:
- `docs/technical/parity.md` and `src/hscaffold/command/ticket/ticket.py` (T9.54);
- `src/hscaffold/command/README.md` (T9.54);
- `src/hscaffold/conf/README.md` (T9.39 and T9.54).

Each is given to one task only. As a result, the tasks K13, K20 and K22 wait for T9.39 and T9.54 to finish.

## 🧐 Assumptions

- The roadmap row does not list its parity rows. The most conservative reading is that they are `TKT-28`, `TKT-31`, `tickets-setup`, `.claude/hooks/guard_role.py`, `.claude/scripts/github/gitflow.py` and `.claude/scripts/github/tidy_staged.py`; the plan confirms each, and leaves the session sync rows to T9.61.
- No specification page states a commit hook that formats the staged files (row `tidy_staged.py`), a command `hscaffold ticket setup` that turns on the Git hooks of a clone (row `tickets-setup`) or a refusal of removing the `needs-maintainer-approval` label (rows `TKT-31` and `guard_role.py`): only the parity checklist and its tests ask for them. REQ-T13-05 denies twelve commands of the project the engine was extracted from, deleting a label among them, and does not name removing one from a pull request or an issue. The person confirms before these are built.
- The roadmap row puts templates in `src/hscaffold/extension/adapter/git/<host>/templates/`, which do not exist. The repository layout puts them in `src/hscaffold/conf/templates/adapter/git/<host>/`, and the ticket follows the layout.
- The roadmap row's paths are `module/rule/hook/`, the host templates and `tests/module/rule/hook/`. The parity tests, `docs/technical/parity.md`, and any command, configuration or adapter code the criteria need are outside them; the plan lists each file and checks the start rule.
- How the generated hooks run on Windows is open ([Q10](../../specs/07-questions/q10-hooks-on-windows.md)): the ticket assumes they call the `hscaffold` binary, as NFR-PLAT-06 proposes.
- The roadmap row does not list its parity rows. The most conservative reading is that they are `TKT-28`, `TKT-31`, `tickets-setup`, `.claude/hooks/guard_role.py`, `.claude/scripts/github/gitflow.py` and `.claude/scripts/github/tidy_staged.py`; the plan confirms each, and leaves the session sync rows to T9.61.
- No specification page states a commit hook that formats the staged files (row `tidy_staged.py`), a command `hscaffold ticket setup` that turns on the Git hooks of a clone (row `tickets-setup`) or a refusal of removing the `needs-maintainer-approval` label (rows `TKT-31` and `guard_role.py`): only the parity checklist and its tests ask for them. REQ-T13-05 denies twelve commands of the source project, deleting a label among them, and does not name removing one from a pull request or an issue. The person confirms before these are built.
- The roadmap row puts templates in `src/hscaffold/extension/adapter/git/<host>/templates/`, which do not exist. The repository layout puts them in `src/hscaffold/conf/templates/adapter/git/<host>/`, and the ticket follows the layout.
- The roadmap row's paths are `module/rule/hook/`, the host templates and `tests/module/rule/hook/`. The parity tests, `docs/technical/parity.md`, and any command, configuration or adapter code the criteria need are outside them; the plan lists each file and checks the start rule.
- How the generated hooks run on Windows is open ([Q10](../../specs/07-questions/q10-hooks-on-windows.md)): the ticket assumes they call the `hscaffold` binary, as NFR-PLAT-06 proposes.
- The relayed user message ('Yes', about claiming 8 tickets and planning them) was addressed to the coordinator. It asks nothing of this planner, so this plan acts only on its brief (TKT-19).
- **Files held by open tickets.** `docs/technical/parity.md`, `src/hscaffold/command/ticket/ticket.py` and `src/hscaffold/command/README.md` are held by T9.54, and `src/hscaffold/conf/README.md` by T9.39 and T9.54. They cannot be planned around:
- Criterion 13 needs the parity rows changed, and the strict `xfail` tests of TKT-28 and TKT-31 pass as soon as their features exist, so they must move to `carried` in this ticket.
- The parity test calls `hscaffold ticket setup`.
- The new templates sit under `conf/`.

Each held file is given to one task only (K13, K20, K22), and those tasks wait for their holders to merge under the start rule (TKT-16).
- The six parity rows are those the TICKET.md assumption lists: `TKT-28`, `TKT-31`, `tickets-setup`, `.claude/hooks/guard_role.py`, `.claude/scripts/github/gitflow.py` and `.claude/scripts/github/tidy_staged.py`. The other `xfail` tests of `TestRoleParity` (writes through an allowed command, the agent-to-role mapping) are not this ticket's. If they keep `TKT-31` and `guard_role.py` failing, K20 keeps those two rows failing and records it.
- TICKET.md asks the person to confirm the formatting commit hook (K04 and K12 commit part), `hscaffold ticket setup` (K05 and K13) and the refusal of removing `needs-maintainer-approval` (K07 and K15). Approving this plan is that confirmation. Each sits in its own tasks, so the person can drop it before approval.
- Criterion 5 (`git push --no-verify` and `HSCAFFOLD_GITFLOW_BYPASS` refused for an agent) is already met by `GuardGitHook` (`src/hscaffold/module/rule/hook/guard/git/git.py`). Only the parity tests prove it, and no task changes that hook.
- The generated Git hooks are two-line `#!/bin/sh` shims that run `exec hscaffold git-hook <name> "$@"`, so all their logic is in the `hscaffold` binary, as NFR-PLAT-06 proposes and Q10 leaves open. They are written to `.githooks/` with `core.hooksPath`. The folder name follows the hook folders the adoption reader already knows (`HookRuleReader.HOOK_FOLDERS`).
- `hscaffold git-hook` is a command of its own, not a name of `hscaffold hook`. `HookFlow` reads an AI tool's JSON event, and a Git hook gets ref lines or nothing. `command/rule/` is at its 5-file limit, so the command goes in `command/rule/git/`.
- The pull request check reads the ticket ID from the head branch name (`feature/T9.62` gives `T9.62`). A branch with no ticket ID in its name (for example `feature/harness-fix`) has no title requirement. No specification gives the ID pattern of another project, so this is the most conservative reading of BR-F6-01.
- A pull request that changes CI files is labelled `needs-person` (the source project's label, named in UC-F6-04 A4) and commented on. The label is a `ClassVar` of `AutomergeJobRender`, because no configuration key for it is specified.
- The engine's pipeline does not start any agent yet: the CI agent team is dormant (TKT-31, TKT-32). Criterion 9 is therefore met by `AgentRequest.settings_file` and the Claude Code `--settings` argument, and the code that sets it in CI belongs to whichever ticket starts agents in CI. Criterion 12 is met by `CiSettingsReport.lacks`. No task wires the report into a generation step held by T9.39 (`engine/managed/generation/generation.py`).
- `tests/module/rule/hook/check/` is at its limit of 5 Python files, so K03's tests go in the sub-folder `tests/module/rule/hook/check/other/`.
- The open tickets' files that the hand-back check leaves to others come from `PlannerFacts.held` (an open ticket is one whose `PLAN.md` push line is not approved). The start rule itself is T9.57's and stays out of scope.
- The parity tests of the Git hooks need `hscaffold` on `PATH`, which `uv run pytest` gives. They are skipped when it is missing, as the `git` fixture skips without git.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K19](#k19) | 8 of 9 |
| 2 | [K09](#k09), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) | 6 of 6 |
| 3 | [K10](#k10), [K13](#k13), [K17](#k17) | 3 of 3 |
| 4 | [K11](#k11), [K22](#k22), [K24](#k24) | 3 of 3 |
| 5 | [K21](#k21), [K23](#k23) | 2 of 2 |
| 6 | [K20](#k20) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the FailureOwners model | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the failure classifier and the owners reader | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the hand-back check letting a worker go for others' failures | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the Git hooks module | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the git-hook and ticket setup commands | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the automerge and pull request check jobs of the pipeline | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the role guard refusing removal of the maintainer approval label | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the CI settings file of the agents and the report of its lack | 🧪 test-writer | none | [K16](#k16), [K18](#k18), [K17](#k17) |
| 1 | [K19](#k19) The parity tests of the Git hooks, automerge, role guard and setup, written first | 🧪 test-writer | none | [K20](#k20), [K23](#k23) |
| 2 | [K09](#k09) The FailureOwners model | 🐍 implementer | [K01](#k01) | [K10](#k10), [K21](#k21) |
| 2 | [K12](#k12) The Git hooks: pre-commit, pre-push, their setup and their flow | 🐍 implementer | [K04](#k04) | [K13](#k13), [K22](#k22), [K20](#k20), [K21](#k21), [K23](#k23) |
| 2 | [K14](#k14) The automerge and pull request check jobs of each Git host | 🐍 implementer | [K06](#k06) | [K22](#k22), [K20](#k20), [K21](#k21) |
| 2 | [K15](#k15) The role guard refuses removing the maintainer approval label | 🐍 implementer | [K07](#k07) | [K20](#k20), [K21](#k21) |
| 2 | [K16](#k16) The settings_file field of AgentRequest | 🐍 implementer | [K08](#k08) | [K17](#k17) |
| 2 | [K18](#k18) The report of an AI tool with no CI settings file | 🐍 implementer | [K08](#k08) | [K21](#k21) |
| 3 | [K10](#k10) The failure classifier and the owners reader | 🐍 implementer | [K02](#k02), [K09](#k09) | [K11](#k11), [K21](#k21) |
| 3 | [K13](#k13) The git-hook and ticket setup commands | 🐍 implementer | [K05](#k05), [K12](#k12) | [K22](#k22), [K20](#k20), [K24](#k24) |
| 3 | [K17](#k17) Claude Code starts with the CI settings file when asked | 🐍 implementer | [K08](#k08), [K16](#k16) | [K22](#k22) |
| 4 | [K11](#k11) The hand-back check lets a worker go for others' failures | 🐍 implementer | [K03](#k03), [K10](#k10) | [K20](#k20), [K21](#k21) |
| 4 | [K22](#k22) READMEs of the Claude Code adapter, the commands and the configuration | 📝 doc-writer | [K12](#k12), [K13](#k13), [K14](#k14), [K17](#k17) | none |
| 6 | [K20](#k20) Turn the parity rows to carried | 📝 doc-writer | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K19](#k19), [K23](#k23) | none |
| 5 | [K21](#k21) READMEs of the rule hooks, the hook models and the setup module | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15), [K18](#k18) | none |
| 5 | [K23](#k23) The pre-commit hook formats the staged Python files of a project | 🐍 implementer | [K12](#k12), [K19](#k19) | [K20](#k20) |
| 4 | [K24](#k24) The manual pages of the git-hook and ticket setup commands | 📝 doc-writer | [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the FailureOwners model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the failure classifier and the owners reader"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the hand-back check letting a worker go for others' failures"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the Git hooks module"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the git-hook and ticket setup commands"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the automerge and pull request check jobs of the pipeline"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the role guard refusing removal of the maintainer approval label"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the CI settings file of the agents and the report of its lack"]:::test_writer
    K19["K19 · 🧪 test-writer<br/>The parity tests of the Git hooks, automerge, role guard and setup, written first"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The FailureOwners model"]:::implementer
    K12["K12 · 🐍 implementer<br/>The Git hooks: pre-commit, pre-push, their setup and their flow"]:::implementer
    K14["K14 · 🐍 implementer<br/>The automerge and pull request check jobs of each Git host"]:::implementer
    K15["K15 · 🐍 implementer<br/>The role guard refuses removing the maintainer approval label"]:::implementer
    K16["K16 · 🐍 implementer<br/>The settings_file field of AgentRequest"]:::implementer
    K18["K18 · 🐍 implementer<br/>The report of an AI tool with no CI settings file"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The failure classifier and the owners reader"]:::implementer
    K13["K13 · 🐍 implementer<br/>The git-hook and ticket setup commands"]:::implementer
    K17["K17 · 🐍 implementer<br/>Claude Code starts with the CI settings file when asked"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The hand-back check lets a worker go for others' failures"]:::implementer
    K22["K22 · 📝 doc-writer<br/>READMEs of the Claude Code adapter, the commands and the configuration"]:::doc_writer
    K24["K24 · 📝 doc-writer<br/>The manual pages of the git-hook and ticket setup commands"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>READMEs of the rule hooks, the hook models and the setup module"]:::doc_writer
    K23["K23 · 🐍 implementer<br/>The pre-commit hook formats the staged Python files of a project"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>Turn the parity rows to carried"]:::doc_writer
  end
  K01 --> K09
  K04 --> K12
  K06 --> K14
  K07 --> K15
  K08 --> K16
  K08 --> K18
  K02 --> K10
  K09 --> K10
  K05 --> K13
  K12 --> K13
  K08 --> K17
  K16 --> K17
  K03 --> K11
  K10 --> K11
  K12 --> K22
  K13 --> K22
  K14 --> K22
  K17 --> K22
  K11 --> K20
  K12 --> K20
  K13 --> K20
  K14 --> K20
  K15 --> K20
  K19 --> K20
  K23 --> K20
  K09 --> K21
  K10 --> K21
  K11 --> K21
  K12 --> K21
  K14 --> K21
  K15 --> K21
  K18 --> K21
  K12 --> K23
  K19 --> K23
  K13 --> K24
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the FailureOwners model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/hook/owner/test_owner.py`
- `tests/model/module/rule/hook/owner/exception/test_failure_owners_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/hook/owner --collect-only -q` fails only because `hscaffold.model.module.rule.hook.owner` does not exist yet. `uv run ruff check tests/model/module/rule/hook/owner` passes.

**Brief:**

~~~~text
Write the tests of the new Pydantic model `FailureOwners`, which says who holds each file a failed check names, so that the hand-back check sends a worker back only for its own failures (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Write one `TestFailureOwners` class in `tests/model/module/rule/hook/owner/test_owner.py` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Cover these cases: an empty string in `own` or `other_files`, a non-list value, a `bool`, and an `open_tickets` entry that is no `TicketHolding`. Each test asserts the specific exception. Also write `TestFailureOwnersExceptions` in `tests/model/module/rule/hook/owner/exception/test_failure_owners_exceptions.py`: each field exception subclasses `SEInvalidFailureOwnersException`, and the package `__all__` is sorted. No mocks. The tests are written before the code, so they fail on the import until K09 lands. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module `src/hscaffold/model/module/rule/hook/owner/owner.py`:

```python
class FailureOwners(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    own: List[str] = Field(default_factory=list, description="The worker's own files, POSIX paths relative to the repository.")
    other_files: List[str] = Field(default_factory=list, description="Every file of the ticket's other tasks.")
    open_tickets: List[TicketHolding] = Field(default_factory=list, description="The files each other open ticket holds.")

    @field_validator("own", mode="before")
    def validate_own(cls, value: JsonValue) -> List[str]  # None -> []; a list of non-empty strings, stripped; anything else (a bool included) raises SEFailureOwnersInvalidOwn
    @field_validator("other_files", mode="before")
    def validate_other_files(cls, value: JsonValue) -> List[str]  # same rule, raises SEFailureOwnersInvalidOtherFiles
    @field_validator("open_tickets", mode="before")
    def validate_open_tickets(cls, value: JsonValue) -> List[TicketHolding]  # None -> []; a list of TicketHolding or of mappings TicketHolding validates; anything else raises SEFailureOwnersInvalidOpenTickets
```

`TicketHolding` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`, with fields `ticket: str` and `files: List[str]`. No field is a dictionary.

Exceptions are in `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, re-exported by `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py` with a sorted `__all__`:

- `SEInvalidFailureOwnersException(SEInvalidModelException)` (from `hscaffold.core.exception`)
- `SEFailureOwnersInvalidOpenTickets(SEInvalidFailureOwnersException)`
- `SEFailureOwnersInvalidOtherFiles(SEInvalidFailureOwnersException)`
- `SEFailureOwnersInvalidOwn(SEInvalidFailureOwnersException)`
~~~~

### <a id="k02"></a>K02: Tests of the failure classifier and the owners reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/check/failure/test_failure.py`
- `tests/module/rule/hook/check/failure/owner/test_owner.py`

**Done when:** `uv run pytest tests/module/rule/hook/check/failure --collect-only -q` fails only on the missing module `hscaffold.module.rule.hook.check.failure`. `uv run ruff check tests/module/rule/hook/check/failure` passes.

**Brief:**

~~~~text
Write the tests of `FailureClassifier` and `FailureOwnersReader`. Together they decide whether a failed check of the hand-back hook belongs to the worker or to someone else: another task of the ticket, or another open ticket (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). The bootstrap's `.claude/scripts/bootstrap_harness/hooks/touched/failure_classifier.py` is the behaviour to carry over. Read it, and do not import it.

`TestFailureClassifier` (`tests/module/rule/hook/check/failure/test_failure.py`) covers:
- the paths named by mypy and ruff lines `<path>:<line>:...` and by pytest `FAILED <path>::name` and `ERROR <path>` lines;
- the quoted `src/...` and `tests/...` paths of a convention test's `E ` lines;
- `holder` answering `None` for an own file and for a folder that holds an own file, `another task` for a file of `other_files`, and the ticket id for a file under a path of `open_tickets`;
- `others_only` giving a note when every named path has a holder, and `None` when any is the worker's or nobody's, or when no path is named.

`TestFailureOwnersReader` (`tests/module/rule/hook/check/failure/owner/test_owner.py`) builds a real main checkout in `tmp_path`, with a `docs/tickets/T1.01/PLAN.md` of two tasks and the worker folder `.<checkout><WorktreeFolder.SUFFIX>/T1.01-K01`. It asserts:
- `own` and `other_files` come from the plan;
- `open_tickets` comes from another open ticket's `PLAN.md`;
- `read` gives `None` for a folder that is no worker worktree and for an unreadable plan.

Build the plan as the tests of `src/hscaffold/module/rule/hook/guard/ownership/ownership.py` do, in `tests/module/rule/hook/guard/ownership/helpers.py`. Import those helpers by their full path. Do not change that file. No mocks.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/check/failure/failure.py`:

```python
class FailureClassifier:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def named_paths(self, output: str) -> List[str]
        # Sorted, unique POSIX paths a failed check's output names:
        # mypy and ruff '<path>:<line>:' lines, pytest 'FAILED <path>::...' and 'ERROR <path>' lines, and the
        # quoted 'src/...' or 'tests/...' paths of the 'E ' lines of a failure located in tests/convention/.
    def holder(self, path: str, owners: FailureOwners) -> Optional[str]
        # None when the path is in owners.own, or is a folder holding a file of owners.own, or nobody holds it;
        # 'another task' when it is in owners.other_files; the ticket of owners.open_tickets whose file or folder
        # is the path or holds it.
    def others_only(self, output: str, owners: FailureOwners) -> Optional[str]
        # The note '<path> (<holder>), ...: left to the done check.' when the output names at least one path
        # and every one has a holder; None otherwise, so that the failure blocks.
```

Module `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`:

```python
class FailureOwnersReader:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, top: Path) -> Optional[FailureOwners]
        # top is a worker worktree '<parent>/.<checkout><WorktreeFolder.SUFFIX>/<ticket>-<task>'
        # (hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder.SUFFIX), and the checkout is
        # '<parent>/<checkout>'. The plan is read with
        # hscaffold.module.ticket.plan.document.document.TicketPlanFile(checkout / 'docs' / 'tickets' / ticket),
        # as GuardOwnershipHook does: own = the task's files, other_files = the other tasks' files (sorted),
        # open_tickets = hscaffold.module.ticket.plan.fact.fact.PlannerFacts(checkout, checkout / 'docs' / 'tickets').held(ticket).
        # None, logged at WARNING, when top is no worker worktree or the plan cannot be read
        # (SETicketPlanUnreadable of hscaffold.module.ticket.exception, SEGraphError of
        # hscaffold.engine.orchestrator.run.graph.exception). It never raises.
```

`FailureOwners` is `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`, with fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`. `TicketHolding` has fields `ticket: str` and `files: List[str]`.
~~~~

### <a id="k03"></a>K03: Tests of the hand-back check letting a worker go for others' failures

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/check/other/test_other.py`

**Done when:** `uv run pytest tests/module/rule/hook/check/other --collect-only -q` fails only on the missing `owners` argument or the missing `hscaffold.model.module.rule.hook.owner` module. `uv run ruff check tests/module/rule/hook/check/other` passes.

**Brief:**

~~~~text
Write `TestOther` in `tests/module/rule/hook/check/other/test_other.py`. It holds the tests of `CheckTouchedHook` (`src/hscaffold/module/rule/hook/check/check.py`) for criteria 1 and 2 of T9.62, which are criteria 8 and 5 of UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

`tests/module/rule/hook/check/` already holds 5 Python files, its limit, so the new file goes in the sub-folder `other/`. Do not change the files of `tests/module/rule/hook/check/`. Import their helpers by their full path (`tests.module.rule.hook.check.helpers`), as `test_touched.py` and `test_round.py` do.

Cases:
1. A worker whose only failed check names only a file of `owners.other_files` gets `ALLOW`. Its message says the failure is left to the done check, and its round count stays 0.
2. The same holds for a file under a path of an open ticket's `TicketHolding`.
3. A failed check that also names an own file gets `REPORT` with `FIX_MESSAGE`, and a round is counted.
4. After `fix_rounds` (2) rounds of own failures, the worker gets `ALLOW`.
5. A failure that names no file still blocks.
6. `owners=None` with no plan readable keeps every failure blocking.

Use the real linked worktrees and the stand-in check commands of the existing helpers. Pass `FailureOwners` through the new `owners` argument. No mocks.

Interface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/check/check.py`, `class CheckTouchedHook(Hook)`, changes as follows. The existing members keep their signatures: `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`, `round_count`, `advance_round`, `reset_rounds`, `worktree` and `changed_paths`.

```python
OTHERS_NOTE: ClassVar[str] = "{name} failed only on files of others, left to the done check: {note}"

def __init__(
    self,
    sets: Optional[List[HookSet]] = None,
    git: Optional[GitProcess] = None,
    slot: Optional[HeavySlot] = None,
    hand_back_wait_s: Optional[int] = None,
    owners: Optional[FailureOwners] = None,
    logger: Optional[Logger] = None,
) -> None
```

- `owners` (`Optional[FailureOwners]`, `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`) holds who owns the files. When it is `None` at a decision, `FailureOwnersReader().read(top)` (`hscaffold.module.rule.hook.check.failure.owner.owner`) gives it. A `None` from the reader keeps every failure blocking.
- A failed check is judged on its full output, before the tail is kept. When `FailureClassifier().others_only(output, owners)` (`hscaffold.module.rule.hook.check.failure.failure`) gives a note, the failure becomes the note `OTHERS_NOTE.format(name=check.name, note=note)`. It is no failure: it advances no round, and the verdict is `HookVerdict.ALLOW` when no other failure is left.
- Unchanged: a failure the worker owns gives `HookVerdict.REPORT` with `FIX_MESSAGE` while rounds are left, and `HookVerdict.ALLOW` after `settings.fix_rounds` rounds.

`FailureOwners` has fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`, where `TicketHolding(ticket: str, files: List[str])` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`.
~~~~

### <a id="k04"></a>K04: Tests of the Git hooks module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/git/test_git.py`
- `tests/module/rule/hook/git/commit/test_commit.py`
- `tests/module/rule/hook/git/push/test_push.py`
- `tests/module/rule/hook/git/setup/test_setup.py`
- `tests/module/rule/hook/git/flow/test_flow.py`

**Done when:** `uv run pytest tests/module/rule/hook/git --collect-only -q` fails only on the missing `hscaffold.module.rule.hook.git` package. `uv run ruff check tests/module/rule/hook/git` passes.

**Brief:**

~~~~text
Write the tests of the generated Git hooks that refuse a direct commit or push to the long-lived branches, on plain Git too (criteria 3 and 4 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md). The pre-commit hook also formats the staged files with the packs' formatters (parity row `.claude/scripts/github/tidy_staged.py`). The bootstrap's `.claude/scripts/bootstrap_harness/github/` gitflow and tidy_staged code is the behaviour to carry over. Read it, and do not import it.

Write one `Test<Subject>` class per file, each in a real Git repository in `tmp_path`. Set `GIT_CONFIG_GLOBAL=os.devnull` and give the repository a `harness.yaml`.

- `test_git.py` (`TestGitHook`): `long_lived` reads `git.main-branch` and `git.development-branch`, with defaults `main` and `develop` for a missing file or key; `bypassed` is true only for a non-empty `HSCAFFOLD_GITFLOW_BYPASS`. Use a small subclass defined in the test.
- `test_commit.py` (`TestGitCommitHook`): a commit on `develop` or `main` is refused naming BR-F6-01; a bypass allows it; on `feature/x` it is allowed, and a staged file the stand-in formatter matches is formatted and staged again. Pass a `HookSet` whose formatter is a small Python script. A missing formatter is a note and still allows.
- `test_push.py` (`TestGitPushHook`): pre-push lines to `refs/heads/develop`, to `refs/heads/main` and the deletion of one are refused; `refs/heads/feature/x` is allowed; a bypass allows.
- `test_setup.py` (`TestGitHookSetup`): `install` writes executable `.githooks/pre-commit` and `.githooks/pre-push` that call `hscaffold git-hook <name>`, and sets `core.hooksPath` to `.githooks`; a second run changes nothing.
- `test_flow.py` (`TestGitHookFlow`): `answer('pre-push')` reads its lines from `source` and gives `ExitCode.USAGE` on a refusal, with the message on `err`; `answer('pre-commit')` gives `ExitCode.SUCCESS` on a work branch; an unknown name gives `ExitCode.USAGE`; `setup()` gives `ExitCode.SUCCESS` and prints the paths on `out`.

Async calls run through `asyncio.run`, with no async test. No mocks.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/git/git.py`:

```python
class GitHook(ABC):
    BYPASS_SETTING: ClassVar[str] = "HSCAFFOLD_GITFLOW_BYPASS"
    RULE: ClassVar[str] = "BR-F6-01, long-lived branches change only through pull requests."
    DEFAULT_BRANCHES: ClassVar[Tuple[str, str]] = ("main", "develop")
    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ
    def long_lived(self) -> List[str]  # sorted git.main-branch and git.development-branch of root/harness.yaml (HarnessConfigFile().read_data), each defaulting to main and develop
    def bypassed(self) -> bool  # True when environment holds a non-empty BYPASS_SETTING
    @abstractmethod
    async def judge(self) -> HookDecision
```

Module `src/hscaffold/module/rule/hook/git/commit/commit.py`:

```python
class GitCommitHook(GitHook):
    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None
    async def judge(self) -> HookDecision
```

- It refuses (`HookVerdict.REFUSE`, a message naming `RULE`) when the branch of HEAD is long-lived and the bypass is not set.
- Otherwise each formatter of the hook sets (`HookSetFile().installed()` when `sets` is `None`) whose pattern matches a staged file (`git diff --cached --name-only --diff-filter=ACM`) runs on that file, and the file is staged again (`git add`).
- A missing formatter or a missing need is a note. The verdict is `HookVerdict.ALLOW` with the notes as messages.

Module `src/hscaffold/module/rule/hook/git/push/push.py`:

```python
class GitPushHook(GitHook):
    def __init__(self, root: Path, lines: List[str], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # lines are pre-push stdin lines '<local ref> <local sha> <remote ref> <remote sha>'
    async def judge(self) -> HookDecision  # REFUSE naming RULE when a remote ref is refs/heads/<long-lived>, a deletion included, unless bypassed; ALLOW otherwise
```

Module `src/hscaffold/module/rule/hook/git/setup/setup.py`:

```python
class GitHookSetup:
    FOLDER: ClassVar[str] = ".githooks"
    HOOKS: ClassVar[Tuple[str, str]] = ("pre-commit", "pre-push")
    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    async def install(self) -> List[str]
```

`install` writes `.githooks/<name>` for each hook, from `src/hscaffold/conf/templates/rule/hook/<name>.txt`. Each file is executable and is a two-line shim, `#!/bin/sh` then `exec hscaffold git-hook <name> "$@"`. It then runs `git config core.hooksPath .githooks` and returns the written POSIX paths, sorted. It can run again with the same result.

Module `src/hscaffold/module/rule/hook/git/flow/flow.py`:

```python
class GitHookFlow:
    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr
    def answer(self, name: str) -> ExitCode
    def setup(self) -> ExitCode
```

- `answer` runs `GitCommitHook` for `pre-commit` and `GitPushHook` (with the lines of `source`) for `pre-push`, through `asyncio.run`. It gives `ExitCode.SUCCESS` on `ALLOW` or `REPORT` and `ExitCode.USAGE` on `REFUSE`, and writes the messages on `err`. An unknown name gives `ExitCode.USAGE` with a message.
- `setup` runs `GitHookSetup.install`, prints each path on `out`, and gives `ExitCode.SUCCESS`.

Types used: `HookDecision` (`hscaffold.model.module.rule.hook.decision.decision`), `HookVerdict` (`hscaffold.model.module.rule.hook.enums`), `HookSet` (`hscaffold.model.extension.pack.hook.set.set`), `HookSetFile` (`hscaffold.module.rule.hook.set.set`), `GitProcess` (`hscaffold.core.git.process.process`) and `ExitCode` (`hscaffold.core.exception.enums`).
~~~~

### <a id="k05"></a>K05: Tests of the git-hook and ticket setup commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/command/rule/git/test_git.py`
- `tests/command/ticket/ticket/test_setup.py`

**Done when:** `uv run pytest tests/command/rule/git tests/command/ticket/ticket/test_setup.py --collect-only -q` loads, and the tests fail only because the commands do not exist yet. `uv run ruff check tests/command/rule/git tests/command/ticket/ticket/test_setup.py` passes.

**Brief:**

~~~~text
Write the command-line tests of `hscaffold git-hook <name>`, the entry the generated Git hooks call, and of `hscaffold ticket setup`, which turns on the Git hooks of a clone (BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md; parity row `tickets-setup`). Follow the way the existing tests of `tests/command/` run a command, for example `tests/command/ticket/ticket/test_diff.py`.

- `TestGitHookCommand` (`tests/command/rule/git/test_git.py`): in a real repository on `develop`, `git-hook pre-push` with the stdin line of a push to `refs/heads/develop` exits with `ExitCode.USAGE`; `git-hook pre-commit` on `feature/x` exits with `ExitCode.SUCCESS`; an unknown name exits with `ExitCode.USAGE`.
- `TestTicketSetup` (`tests/command/ticket/ticket/test_setup.py`): `ticket setup` in a fresh clone exits with `ExitCode.SUCCESS`, `git config core.hooksPath` then gives `.githooks`, and both shims exist.

Set `GIT_CONFIG_GLOBAL=os.devnull`. No mocks.

Interface (the tests and the code meet on it): - `src/hscaffold/command/rule/git/git.py`: `class GitHookCommand`, built like `HookCommand` of `src/hscaffold/command/rule/hook.py`, with no logic. `hscaffold git-hook NAME` exits with the code of `GitHookFlow().answer(NAME)`.
- `src/hscaffold/command/hscaffold.py` registers `git-hook`.
- `src/hscaffold/command/ticket/ticket.py`: the ticket command gains `hscaffold ticket setup`, which exits with the code of `GitHookFlow().setup()`.

`GitHookFlow` is `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow`:

```python
class GitHookFlow:
    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr
    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name
    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS
```

`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.
~~~~

### <a id="k06"></a>K06: Tests of the automerge and pull request check jobs of the pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/pipeline/automerge/test_automerge.py`

**Done when:** `uv run pytest tests/module/setup/generation/pipeline/automerge --collect-only -q` fails only on the missing `hscaffold.module.setup.generation.pipeline.automerge` module. `uv run ruff check tests/module/setup/generation/pipeline/automerge` passes.

**Brief:**

~~~~text
Write `TestAutomergeJobRender` in `tests/module/setup/generation/pipeline/automerge/test_automerge.py`. It covers the jobs of each Git host's pipeline that check a pull request and merge a labelled one once CI passes (criteria 6 to 8 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; UC-F6-04 step 9 and flows A3 to A5, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md; templates in `conf/templates/<owner>/`, docs/specs/03-technical/repository-layout.md).

Build the configuration and the packs as `tests/module/setup/generation/pipeline/test_render.py` does, with `StepPack` and `StandInPackSet`. For each host (`github`, `gitlab`, `bitbucket`), parametrised, assert:
- `jobs` gives the pull request check then the automerge job;
- the automerge job waits for every given job id;
- it names the configured `git.automerge-label`, or `automerge` when the key is unset;
- it skips a draft;
- it labels with `needs-person`, and comments on, a pull request that changes the host's CI files;
- the GitHub one merges with `gh pr merge`, `--match-head-commit` and `--delete-branch`;
- the pull request check refuses a `feature/` or `bugfix/` head to the main branch, allows `release/` and `hotfix/`, and refuses a title without the ticket ID that its branch name holds;
- a parts folder with neither part gives `[]`.

Also assert, with `PipelineRender(...).render(config)`, that the rendered GitHub pipeline holds `gh pr merge` and that its `pull_request` trigger lists the `labeled`, `edited` and `ready_for_review` types. No mocks.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`:

```python
class AutomergeJobRender:
    AUTOMERGE_PART: ClassVar[str] = "automerge.yml"
    PULL_PART: ClassVar[str] = "pull.yml"
    DEFAULT_LABEL: ClassVar[str] = "automerge"
    PERSON_LABEL: ClassVar[str] = "needs-person"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def jobs(self, config: HarnessConfig, parts: Path, needs: List[str]) -> List[str]
```

- `jobs` gives the filled `pull.yml`, then the filled `automerge.yml`, of the folder `parts`. Each is filled only when its part exists, through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), with its trailing line feeds removed.
- The values are `main-branch`, `development-branch`, `automerge-label` (`config.git.automerge_label`, or `DEFAULT_LABEL` when it is `None`), `person-label` (`PERSON_LABEL`) and `needs` (`json.dumps(needs)`).

`PipelineRender.render` (`src/hscaffold/module/setup/generation/pipeline/render.py`) appends `AutomergeJobRender().jobs(config, parts, self._job_ids(jobs))` to the jobs after the project jobs and before the rebase job. Its public methods keep their signatures: `paths(config) -> List[str]`, `render(config) -> List[RawFile]` and `rebase_lack(config) -> Optional[Degradation]`.

The templates are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml`, for `github`, `gitlab` and `bitbucket`. The GitHub `pipeline/ci.yml` `pull_request` trigger lists the types `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.

`HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.
~~~~

### <a id="k07"></a>K07: Tests of the role guard refusing removal of the maintainer approval label

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/role/test_role.py`

**Done when:** `uv run pytest tests/module/rule/hook/guard/role/test_role.py -n 2` runs. The old tests pass, and only the new refusal cases fail until K15 lands. `uv run ruff check tests/module/rule/hook/guard/role/test_role.py` passes.

**Brief:**

~~~~text
Add tests to `TestGuardRoleHook` in `tests/module/rule/hook/guard/role/test_role.py`. They cover the refusal, in CI mode, of a command that removes the `needs-maintainer-approval` label from a pull request or an issue (parity rows `TKT-31` and `.claude/hooks/guard_role.py`; REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md). Keep the existing tests unchanged. Reuse the file's own way of building a CI project with `ci-roles`.

Parametrise these cases:
- `gh pr edit 12 --remove-label needs-maintainer-approval`, `gh issue edit 12 --remove-label=needs-maintainer-approval`, `gh pr edit 12 --remove-label bug,needs-maintainer-approval` and `gh -R o/r pr edit 12 --remove-label needs-maintainer-approval` are refused for a role whose `Bash` prefixes allow `gh pr` and `gh issue`. The message names the role, the label and `REQ-T08-04`.
- `gh pr edit 12 --remove-label bug` and `gh pr edit 12 --add-label needs-maintainer-approval` are allowed for that role.
- The local mode still allows everything.

No mocks.

Interface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/guard/role/role.py`, `class GuardRoleHook(GuardHook)`, gains these members and keeps the others: `ROLE_SETTING`, `DENIED_COMMANDS`, `RULE_ROLES` and `RULE_DENIED`, and `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`.

```python
PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ("needs-maintainer-approval",)
LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (("gh", "pr"), ("gh", "issue"))
def _label_removal(self, commands: List[List[str]]) -> Optional[str]
```

- `_label_removal` gives the protected label that a simple command `gh [global options] pr|issue edit ... --remove-label <labels>` (or `--remove-label=<labels>`, the labels comma-separated) removes, else `None`.
- In CI mode, `decide` refuses such a command (`HookVerdict.REFUSE`) under `RULE_DENIED` (`REQ-T08-04`). The message is `"The role {role} cannot remove the label {label} with the tool {tool}."` and the allowed way is `"A person removes it."`. The command is judged after the denied commands and before the role's prefixes.
- Local mode is unchanged.
~~~~

### <a id="k08"></a>K08: Tests of the CI settings file of the agents and the report of its lack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K18](#k18), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/ai/run/request/test_request.py`
- `tests/extension/adapter/ai/claude/claude/test_headless.py`
- `tests/module/setup/generation/pipeline/agent/test_agent.py`

**Done when:** `uv run pytest tests/model/extension/adapter/ai/run/request/test_request.py tests/extension/adapter/ai/claude/claude/test_headless.py tests/module/setup/generation/pipeline/agent --collect-only -q` loads but for the missing names. `uv run ruff check` on these files passes.

**Brief:**

~~~~text
Write the tests of criteria 9 and 12 of T9.62 (REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md).

1. In `tests/model/extension/adapter/ai/run/request/test_request.py` (`TestAgentRequest`), extend the six model tests for the new field `settings_file`: it defaults to `None`; `None` becomes the default; a path is stripped; an empty string, a number and a `bool` raise `SEAgentRequestInvalidSettingsFile`; it round-trips.
2. In `tests/extension/adapter/ai/claude/claude/test_headless.py`, extend the class there: a request with `settings_file='.claude/ci/settings.json'` gives a command holding `--settings .claude/ci/settings.json`, and a request without it holds no `--settings`. A local session therefore never loads the CI file. Keep the existing tests.
3. Write `TestCiSettingsReport` in `tests/module/setup/generation/pipeline/agent/test_agent.py`. A configuration with `claude-code` gives no lack. A configuration with an AI tool whose adapter has no `FileKind.CI` template gives one `Degradation` with operation `ci-settings`, naming the tool. The report says the role's tools are passed on the command line when the tool has `AdapterCapability.HEADLESS`. Use a real adapter of `src/hscaffold/extension/adapter/ai/` that ships no CI template, or a small stand-in adapter class in its own helper file in that folder.

No mocks.

Interface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:

```python
settings_file: Optional[str] = Field(default=None, description="The settings file the tool is started with, the CI one in CI, or None for the tool's own.")

@field_validator("settings_file", mode="before")
def validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused
```

It raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.

`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `["--settings", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.

Module `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:

```python
class CiSettingsReport:
    OPERATION: ClassVar[str] = "ci-settings"
    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
    def lacks(self, config: HarnessConfig) -> List[Degradation]
```

- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.
- Each has `operation=OPERATION`, `reason="The AI tool <DISPLAY_NAME> has no settings file for CI."`, and `instead="The role's tools are passed with the allowed tools of its headless command."` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `"No agent of this tool is started in CI."`.

Types: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.
~~~~

### <a id="k19"></a>K19: The parity tests of the Git hooks, automerge, role guard and setup, written first

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/git/test_flow.py`
- `tests/e2e/parity/git/test_publish.py`
- `tests/e2e/parity/team/test_role.py`
- `tests/e2e/parity/start/test_group.py`

**Done when:** `uv run pytest tests/e2e/parity/git tests/e2e/parity/team/test_role.py tests/e2e/parity/start/test_group.py --collect-only -q` fails only on the missing `hscaffold.module.rule.hook.git` package imported by `tests/e2e/parity/git/test_flow.py`, and no `xfail` is left on the five tests named. `uv run ruff check` on the four files passes.

**Brief:**

~~~~text
Remove the strict `xfail` marks of the parity tests this ticket makes pass, and make each prove its row (criterion 13 of T9.62; REQ-T06-19, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; UC-F6-04, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md; REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md). These tests are written before the code, in the first wave: they fail until K12, K13, K14 and K15 land, and K20 runs them once the code is in.

The tests to change:
- `TestGitFlowParity.test_a_commit_on_the_development_branch_is_refused` and `test_the_staged_python_files_are_formatted_at_commit`. Turn the hooks on first with `GitHookFlow(project).setup()`, then commit through `git`. Keep the asserts.
- `TestPublishParity.test_the_labelled_pull_request_is_merged_by_the_pipeline`.
- `TestRoleParity.test_no_role_removes_the_maintainer_approval_label`.
- `TestGroupParity.test_the_git_hooks_of_a_clone_are_turned_on`.

Add `test_a_person_s_push_to_a_long_lived_branch_is_refused_by_the_pre_push_hook` to `TestGitFlowParity`. With the hooks set up, a `git push origin develop` from `develop` is refused, and the remote is unchanged.

Leave the other `xfail` marks as they are: they belong to other tickets. The generated hooks call `hscaffold` on `PATH`, which `uv run pytest` gives. Skip the test when `shutil.which('hscaffold')` is `None`, as the `git` fixture skips without git. K20 updates the parity checklist page, so do not change it here. No mocks.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/git/flow/flow.py`:

```python
class GitHookFlow:
    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr
    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name
    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS
```

- The generated hooks are two-line shims, `#!/bin/sh` then `exec hscaffold git-hook <name> "$@"`, in `.githooks/`.
- A commit or a push to the long-lived branches (`git.main-branch` and `git.development-branch` of `harness.yaml`, defaulting to `main` and `develop`) is refused naming `BR-F6-01`, unless `HSCAFFOLD_GITFLOW_BYPASS` is set to a non-empty value.
- The pre-commit hook formats the staged files with the packs' formatters and stages them again.
- `hscaffold ticket setup` exits with the code of `GitHookFlow().setup()`.
- The automerge job of the rendered pipeline (`AutomergeJobRender` of `hscaffold.module.setup.generation.pipeline.automerge.automerge`) merges a pull request labelled with `git.automerge-label` (default `automerge`) with `gh pr merge --match-head-commit <sha> --delete-branch` on GitHub.
- In CI mode, `GuardRoleHook` (`hscaffold.module.rule.hook.guard.role.role`) refuses `gh pr|issue edit ... --remove-label needs-maintainer-approval` under `REQ-T08-04`.

`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.
~~~~

### <a id="k09"></a>K09: The FailureOwners model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/hook/owner/__init__.py`
- `src/hscaffold/model/module/rule/hook/owner/owner.py`
- `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py`
- `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`

**Done when:** `uv run pytest tests/model/module/rule/hook/owner -n 2` passes. `uv run mypy src/hscaffold/model/module/rule/hook/owner`, `uv run ruff check src/hscaffold/model/module/rule/hook/owner` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Create the Pydantic model `FailureOwners` and its exceptions, as the interface states. It says who holds each file a failed check names, so that the hand-back check sends a worker back only for its own failures (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Follow AGENT.md, Pydantic models and Exceptions: every field has a `Field(description=...)` and a `validate_<field>` with `mode="before"`, with `extra="forbid"` and `frozen=True`. The model never logs and imports only `hscaffold.model` and `hscaffold.core.exception`. Messages follow the exception-and-log-messages skill. The tests of K01 must pass unchanged.

Interface (the tests and the code meet on it): Module `src/hscaffold/model/module/rule/hook/owner/owner.py`:

```python
class FailureOwners(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    own: List[str] = Field(default_factory=list, description="The worker's own files, POSIX paths relative to the repository.")
    other_files: List[str] = Field(default_factory=list, description="Every file of the ticket's other tasks.")
    open_tickets: List[TicketHolding] = Field(default_factory=list, description="The files each other open ticket holds.")

    @field_validator("own", mode="before")
    def validate_own(cls, value: JsonValue) -> List[str]  # None -> []; a list of non-empty strings, stripped; anything else (a bool included) raises SEFailureOwnersInvalidOwn
    @field_validator("other_files", mode="before")
    def validate_other_files(cls, value: JsonValue) -> List[str]  # same rule, raises SEFailureOwnersInvalidOtherFiles
    @field_validator("open_tickets", mode="before")
    def validate_open_tickets(cls, value: JsonValue) -> List[TicketHolding]  # None -> []; a list of TicketHolding or of mappings TicketHolding validates; anything else raises SEFailureOwnersInvalidOpenTickets
```

`TicketHolding` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`, with fields `ticket: str` and `files: List[str]`. No field is a dictionary.

Exceptions are in `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, re-exported by `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py` with a sorted `__all__`:

- `SEInvalidFailureOwnersException(SEInvalidModelException)` (from `hscaffold.core.exception`)
- `SEFailureOwnersInvalidOpenTickets(SEInvalidFailureOwnersException)`
- `SEFailureOwnersInvalidOtherFiles(SEInvalidFailureOwnersException)`
- `SEFailureOwnersInvalidOwn(SEInvalidFailureOwnersException)`
~~~~

### <a id="k12"></a>K12: The Git hooks: pre-commit, pre-push, their setup and their flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K13](#k13), [K22](#k22), [K20](#k20), [K21](#k21), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/git/__init__.py`
- `src/hscaffold/module/rule/hook/git/git.py`
- `src/hscaffold/module/rule/hook/git/commit/__init__.py`
- `src/hscaffold/module/rule/hook/git/commit/commit.py`
- `src/hscaffold/module/rule/hook/git/push/__init__.py`
- `src/hscaffold/module/rule/hook/git/push/push.py`
- `src/hscaffold/module/rule/hook/git/setup/__init__.py`
- `src/hscaffold/module/rule/hook/git/setup/setup.py`
- `src/hscaffold/module/rule/hook/git/flow/__init__.py`
- `src/hscaffold/module/rule/hook/git/flow/flow.py`
- `src/hscaffold/conf/templates/rule/hook/pre-commit.txt`
- `src/hscaffold/conf/templates/rule/hook/pre-push.txt`

**Done when:** `uv run pytest tests/module/rule/hook/git -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/git`, `uv run ruff check src/hscaffold/module/rule/hook/git` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Build the generated Git hooks that refuse a direct commit or push to the main and development branches, on plain Git too, with `HSCAFFOLD_GITFLOW_BYPASS` as the person's own bypass. The pre-commit hook also formats the staged files with the language packs' formatters and stages them again. The hooks run through the `hscaffold` binary: each hook file is a two-line shim. Specifications: criteria 3 and 4 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md; Q10, docs/specs/07-questions/q10-hooks-on-windows.md; templates in `conf/templates/<owner>/`, docs/specs/03-technical/repository-layout.md.

Read the long-lived branches as `GuardGitHook._long_lived` of `src/hscaffold/module/rule/hook/guard/git/git.py` does, and leave that file unchanged. Find the formatters through `HookSet` of `hscaffold.model.extension.pack.hook.set.set` and `HookSetFile().installed()`. A missing formatter is a note (BR-F7-03). Fill the shim templates with `TemplateRenderer` or read them through `AppConfigFile`'s templates folder, as other module code does. Write files with `encoding="utf-8"` and make them executable. Follow AGENT.md: one class per file; `GitHook` is the base sharing `judge`; no command text and no path logged; async after sync. The layers are `module`, `engine`, `core` and `model` only. The tests of K04 must pass unchanged.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/git/git.py`:

```python
class GitHook(ABC):
    BYPASS_SETTING: ClassVar[str] = "HSCAFFOLD_GITFLOW_BYPASS"
    RULE: ClassVar[str] = "BR-F6-01, long-lived branches change only through pull requests."
    DEFAULT_BRANCHES: ClassVar[Tuple[str, str]] = ("main", "develop")
    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ
    def long_lived(self) -> List[str]  # sorted git.main-branch and git.development-branch of root/harness.yaml (HarnessConfigFile().read_data), each defaulting to main and develop
    def bypassed(self) -> bool  # True when environment holds a non-empty BYPASS_SETTING
    @abstractmethod
    async def judge(self) -> HookDecision
```

Module `src/hscaffold/module/rule/hook/git/commit/commit.py`:

```python
class GitCommitHook(GitHook):
    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None
    async def judge(self) -> HookDecision
```

- It refuses (`HookVerdict.REFUSE`, a message naming `RULE`) when the branch of HEAD is long-lived and the bypass is not set.
- Otherwise each formatter of the hook sets (`HookSetFile().installed()` when `sets` is `None`) whose pattern matches a staged file (`git diff --cached --name-only --diff-filter=ACM`) runs on that file, and the file is staged again (`git add`).
- A missing formatter or a missing need is a note. The verdict is `HookVerdict.ALLOW` with the notes as messages.

Module `src/hscaffold/module/rule/hook/git/push/push.py`:

```python
class GitPushHook(GitHook):
    def __init__(self, root: Path, lines: List[str], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # lines are pre-push stdin lines '<local ref> <local sha> <remote ref> <remote sha>'
    async def judge(self) -> HookDecision  # REFUSE naming RULE when a remote ref is refs/heads/<long-lived>, a deletion included, unless bypassed; ALLOW otherwise
```

Module `src/hscaffold/module/rule/hook/git/setup/setup.py`:

```python
class GitHookSetup:
    FOLDER: ClassVar[str] = ".githooks"
    HOOKS: ClassVar[Tuple[str, str]] = ("pre-commit", "pre-push")
    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    async def install(self) -> List[str]
```

`install` writes `.githooks/<name>` for each hook, from `src/hscaffold/conf/templates/rule/hook/<name>.txt`. Each file is executable and is a two-line shim, `#!/bin/sh` then `exec hscaffold git-hook <name> "$@"`. It then runs `git config core.hooksPath .githooks` and returns the written POSIX paths, sorted. It can run again with the same result.

Module `src/hscaffold/module/rule/hook/git/flow/flow.py`:

```python
class GitHookFlow:
    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr
    def answer(self, name: str) -> ExitCode
    def setup(self) -> ExitCode
```

- `answer` runs `GitCommitHook` for `pre-commit` and `GitPushHook` (with the lines of `source`) for `pre-push`, through `asyncio.run`. It gives `ExitCode.SUCCESS` on `ALLOW` or `REPORT` and `ExitCode.USAGE` on `REFUSE`, and writes the messages on `err`. An unknown name gives `ExitCode.USAGE` with a message.
- `setup` runs `GitHookSetup.install`, prints each path on `out`, and gives `ExitCode.SUCCESS`.

Types used: `HookDecision` (`hscaffold.model.module.rule.hook.decision.decision`), `HookVerdict` (`hscaffold.model.module.rule.hook.enums`), `HookSet` (`hscaffold.model.extension.pack.hook.set.set`), `HookSetFile` (`hscaffold.module.rule.hook.set.set`), `GitProcess` (`hscaffold.core.git.process.process`) and `ExitCode` (`hscaffold.core.exception.enums`).
~~~~

### <a id="k14"></a>K14: The automerge and pull request check jobs of each Git host

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K22](#k22), [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/automerge/__init__.py`
- `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`
- `src/hscaffold/module/setup/generation/pipeline/render.py`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/automerge.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/pull.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/automerge.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/pull.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/pull.yml`
- `tests/extension/adapter/git/pipeline/project/image/test_tag.py`
- `tests/extension/adapter/git/pipeline/project/test_bare.py`
- `tests/extension/adapter/git/pipeline/release/today/bitbucket.txt`
- `tests/extension/adapter/git/pipeline/release/today/github.txt`
- `tests/extension/adapter/git/pipeline/release/today/gitlab.txt`
- `tests/module/setup/generation/pipeline/test_release.py`

**Done when:** `uv run pytest tests/module/setup/generation/pipeline -n 2` passes. `uv run mypy src/hscaffold/module/setup/generation/pipeline`, `uv run ruff check src/hscaffold/module/setup/generation/pipeline` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Add to each Git host's rendered pipeline two jobs.

- **Pull request check:** it refuses a pull request of a `feature/` or `bugfix/` branch to the main branch (only `release/` and `hotfix/` go there), and one whose title lacks the ticket ID its branch name holds.
- **Automerge job:** it merges a pull request labelled with `git.automerge-label` once every other job of the run has passed, then deletes the branch unless it moved since. It never merges a draft. It labels `needs-person`, and comments on, a pull request that changes the host's CI files, which the host's token cannot touch.

Specifications: criteria 6 to 8 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; UC-F6-04 step 9 and flows A3 to A5, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md; templates in `conf/templates/<owner>/`, docs/specs/03-technical/repository-layout.md.

Build these as the rebase job is built: a part per host beside `rebase.yml`, and a renderer class like `ProjectJobRender` of `pipeline/project/project.py`. Hosts differ only by their templates, with no branch on a host's name.

- GitHub: `gh pr merge --squash --match-head-commit <sha> --delete-branch` in a job with `needs:` set to the other jobs, and the `pull_request` trigger of `ci.yml` widened to `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.
- GitLab: merge when the pipeline succeeds, through the API.
- Bitbucket: the merge API in a step after the others.

Template values come only from the interface. No file content is logged. The tests of K06 and the existing tests of `tests/module/setup/generation/pipeline/` must pass.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`:

```python
class AutomergeJobRender:
    AUTOMERGE_PART: ClassVar[str] = "automerge.yml"
    PULL_PART: ClassVar[str] = "pull.yml"
    DEFAULT_LABEL: ClassVar[str] = "automerge"
    PERSON_LABEL: ClassVar[str] = "needs-person"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def jobs(self, config: HarnessConfig, parts: Path, needs: List[str]) -> List[str]
```

- `jobs` gives the filled `pull.yml`, then the filled `automerge.yml`, of the folder `parts`. Each is filled only when its part exists, through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), with its trailing line feeds removed.
- The values are `main-branch`, `development-branch`, `automerge-label` (`config.git.automerge_label`, or `DEFAULT_LABEL` when it is `None`), `person-label` (`PERSON_LABEL`) and `needs` (`json.dumps(needs)`).

`PipelineRender.render` (`src/hscaffold/module/setup/generation/pipeline/render.py`) appends `AutomergeJobRender().jobs(config, parts, self._job_ids(jobs))` to the jobs after the project jobs and before the rebase job. Its public methods keep their signatures: `paths(config) -> List[str]`, `render(config) -> List[RawFile]` and `rebase_lack(config) -> Optional[Degradation]`.

The templates are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml`, for `github`, `gitlab` and `bitbucket`. The GitHub `pipeline/ci.yml` `pull_request` trigger lists the types `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.

`HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.
~~~~

### <a id="k15"></a>K15: The role guard refuses removing the maintainer approval label

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/role/role.py`

**Done when:** `uv run pytest tests/module/rule/hook/guard/role -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/guard/role`, `uv run ruff check src/hscaffold/module/rule/hook/guard/role` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Make `GuardRoleHook` refuse, in CI mode and for any role, a command that removes the `needs-maintainer-approval` label from a pull request or an issue. The refusal names the role, the label and REQ-T08-04 (parity rows `TKT-31` and `.claude/hooks/guard_role.py`; REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md). Read the words through the existing `ShellCommandReader`, `_positionals` and `VALUED_OPTIONS`, so that `gh -R o/r pr edit` is read too. Never log a command's text: log only the role and the label. Keep the local mode unchanged. The existing tests and the tests of K07 must pass.

Interface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/guard/role/role.py`, `class GuardRoleHook(GuardHook)`, gains these members and keeps the others: `ROLE_SETTING`, `DENIED_COMMANDS`, `RULE_ROLES` and `RULE_DENIED`, and `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`.

```python
PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ("needs-maintainer-approval",)
LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (("gh", "pr"), ("gh", "issue"))
def _label_removal(self, commands: List[List[str]]) -> Optional[str]
```

- `_label_removal` gives the protected label that a simple command `gh [global options] pr|issue edit ... --remove-label <labels>` (or `--remove-label=<labels>`, the labels comma-separated) removes, else `None`.
- In CI mode, `decide` refuses such a command (`HookVerdict.REFUSE`) under `RULE_DENIED` (`REQ-T08-04`). The message is `"The role {role} cannot remove the label {label} with the tool {tool}."` and the allowed way is `"A person removes it."`. The command is judged after the denied commands and before the role's prefixes.
- Local mode is unchanged.
~~~~

### <a id="k16"></a>K16: The settings_file field of AgentRequest

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/adapter/ai/run/request/request.py`
- `src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/adapter/ai/run/request -n 2` passes. `uv run mypy src/hscaffold/model/extension/adapter/ai/run/request`, `uv run ruff check src/hscaffold/model/extension/adapter/ai/run/request` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Add the field `settings_file` to `AgentRequest`. It carries the settings file an AI tool is started with, so that an agent in CI is started with the CI settings file and a local session never loads it (criterion 9 of T9.62; REQ-T13-05 criterion 1, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md). Follow AGENT.md, Pydantic models: a `Field(description=...)`, a `validate_settings_file` with `mode="before"`, and a `bool` refused. Add the field exception to the model's grouped exceptions file, sorted by name after its base, and to the sorted `__all__`. Update the `Attributes:` of the class docstring. The model never logs. Only the `AgentRequest` part of the interface is this task's. The tests of `tests/model/extension/adapter/ai/run/request/test_request.py` written by K08 must pass.

Interface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:

```python
settings_file: Optional[str] = Field(default=None, description="The settings file the tool is started with, the CI one in CI, or None for the tool's own.")

@field_validator("settings_file", mode="before")
def validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused
```

It raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.

`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `["--settings", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.

Module `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:

```python
class CiSettingsReport:
    OPERATION: ClassVar[str] = "ci-settings"
    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
    def lacks(self, config: HarnessConfig) -> List[Degradation]
```

- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.
- Each has `operation=OPERATION`, `reason="The AI tool <DISPLAY_NAME> has no settings file for CI."`, and `instead="The role's tools are passed with the allowed tools of its headless command."` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `"No agent of this tool is started in CI."`.

Types: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.
~~~~

### <a id="k18"></a>K18: The report of an AI tool with no CI settings file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/agent/__init__.py`
- `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`

**Done when:** `uv run pytest tests/module/setup/generation/pipeline/agent -n 2` passes. `uv run mypy src/hscaffold/module/setup/generation/pipeline/agent`, `uv run ruff check src/hscaffold/module/setup/generation/pipeline/agent` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Create `CiSettingsReport`, which reports, as a `Degradation`, each configured AI tool that has no settings file for CI. It says whether the role's limits are passed on the command line instead (criterion 12 of T9.62; REQ-T13-05 criterion 4, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md; REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md). Find the adapters through `AdapterLookup`, and read each one's templates and `CAPABILITIES`, with `FileKind` and `AdapterCapability` from their enums modules. Change no adapter. Log the lack at `WARNING`, naming the tool only. Only the `CiSettingsReport` part of the interface is this task's. The tests of `tests/module/setup/generation/pipeline/agent/test_agent.py` written by K08 must pass.

Interface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:

```python
settings_file: Optional[str] = Field(default=None, description="The settings file the tool is started with, the CI one in CI, or None for the tool's own.")

@field_validator("settings_file", mode="before")
def validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused
```

It raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.

`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `["--settings", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.

Module `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:

```python
class CiSettingsReport:
    OPERATION: ClassVar[str] = "ci-settings"
    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
    def lacks(self, config: HarnessConfig) -> List[Degradation]
```

- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.
- Each has `operation=OPERATION`, `reason="The AI tool <DISPLAY_NAME> has no settings file for CI."`, and `instead="The role's tools are passed with the allowed tools of its headless command."` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `"No agent of this tool is started in CI."`.

Types: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.
~~~~

### <a id="k10"></a>K10: The failure classifier and the owners reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K11](#k11), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/check/failure/__init__.py`
- `src/hscaffold/module/rule/hook/check/failure/failure.py`
- `src/hscaffold/module/rule/hook/check/failure/owner/__init__.py`
- `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`

**Done when:** `uv run pytest tests/module/rule/hook/check/failure -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/check/failure`, `uv run ruff check src/hscaffold/module/rule/hook/check/failure` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Create `FailureClassifier` and `FailureOwnersReader`, as the interface states. Together they tell whether a failed hand-back check belongs to the worker or to another task or open ticket (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Carry over the path patterns and the holder rule of the bootstrap's `.claude/scripts/bootstrap_harness/hooks/touched/failure_classifier.py` (`MYPY_ERROR`, `PYTEST_FAILED`, `CONVENTION_LOCATION`, `NAMED_PATH`, `_holder`). Patterns are `ClassVar`s. Read the plan as `GuardOwnershipHook` of `src/hscaffold/module/rule/hook/guard/ownership/ownership.py` does, and do not change that file. Follow AGENT.md: banners, docstrings, logging at each level, and no output text or path logged. The layers are `module`, `engine` and `model` only. The tests of K02 must pass unchanged.

Interface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/check/failure/failure.py`:

```python
class FailureClassifier:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def named_paths(self, output: str) -> List[str]
        # Sorted, unique POSIX paths a failed check's output names:
        # mypy and ruff '<path>:<line>:' lines, pytest 'FAILED <path>::...' and 'ERROR <path>' lines, and the
        # quoted 'src/...' or 'tests/...' paths of the 'E ' lines of a failure located in tests/convention/.
    def holder(self, path: str, owners: FailureOwners) -> Optional[str]
        # None when the path is in owners.own, or is a folder holding a file of owners.own, or nobody holds it;
        # 'another task' when it is in owners.other_files; the ticket of owners.open_tickets whose file or folder
        # is the path or holds it.
    def others_only(self, output: str, owners: FailureOwners) -> Optional[str]
        # The note '<path> (<holder>), ...: left to the done check.' when the output names at least one path
        # and every one has a holder; None otherwise, so that the failure blocks.
```

Module `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`:

```python
class FailureOwnersReader:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, top: Path) -> Optional[FailureOwners]
        # top is a worker worktree '<parent>/.<checkout><WorktreeFolder.SUFFIX>/<ticket>-<task>'
        # (hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder.SUFFIX), and the checkout is
        # '<parent>/<checkout>'. The plan is read with
        # hscaffold.module.ticket.plan.document.document.TicketPlanFile(checkout / 'docs' / 'tickets' / ticket),
        # as GuardOwnershipHook does: own = the task's files, other_files = the other tasks' files (sorted),
        # open_tickets = hscaffold.module.ticket.plan.fact.fact.PlannerFacts(checkout, checkout / 'docs' / 'tickets').held(ticket).
        # None, logged at WARNING, when top is no worker worktree or the plan cannot be read
        # (SETicketPlanUnreadable of hscaffold.module.ticket.exception, SEGraphError of
        # hscaffold.engine.orchestrator.run.graph.exception). It never raises.
```

`FailureOwners` is `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`, with fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`. `TicketHolding` has fields `ticket: str` and `files: List[str]`.
~~~~

### <a id="k13"></a>K13: The git-hook and ticket setup commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K12](#k12) | [K22](#k22), [K20](#k20), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/rule/git/__init__.py`
- `src/hscaffold/command/rule/git/git.py`
- `src/hscaffold/command/hscaffold.py`
- `src/hscaffold/command/ticket/ticket.py`

**Done when:** `uv run pytest tests/command/rule/git tests/command/ticket/ticket -n 2` passes. `uv run mypy src/hscaffold/command`, `uv run ruff check src/hscaffold/command` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Add `hscaffold git-hook <name>`, the entry the generated Git hooks call, and `hscaffold ticket setup`, which turns on the Git hooks of a clone. Specifications: BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md; parity row `tickets-setup`.

`src/hscaffold/command/rule/` already holds 5 Python files, so the new command goes in the sub-folder `command/rule/git/`. Build it like `HookCommand` of `src/hscaffold/command/rule/hook.py`, and register it in `src/hscaffold/command/hscaffold.py` as the existing commands are. Add `setup` to the ticket command of `src/hscaffold/command/ticket/ticket.py`, beside its other sub-commands. Follow AGENT.md, "Reversed": Typer only in `command/`, and a command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls `GitHookFlow`.

**`src/hscaffold/command/ticket/ticket.py` is held by the open ticket T9.54.** This task waits until T9.54 is merged, then edits the merged file. The tests of K05 must pass unchanged.

Interface (the tests and the code meet on it): - `src/hscaffold/command/rule/git/git.py`: `class GitHookCommand`, built like `HookCommand` of `src/hscaffold/command/rule/hook.py`, with no logic. `hscaffold git-hook NAME` exits with the code of `GitHookFlow().answer(NAME)`.
- `src/hscaffold/command/hscaffold.py` registers `git-hook`.
- `src/hscaffold/command/ticket/ticket.py`: the ticket command gains `hscaffold ticket setup`, which exits with the code of `GitHookFlow().setup()`.

`GitHookFlow` is `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow`:

```python
class GitHookFlow:
    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr
    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name
    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS
```

`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.
~~~~

### <a id="k17"></a>K17: Claude Code starts with the CI settings file when asked

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K16](#k16) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/claude.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/claude -n 2` passes. `uv run mypy src/hscaffold/extension/adapter/ai/claude`, `uv run ruff check src/hscaffold/extension/adapter/ai/claude` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Make `ClaudeCodeAdapter._headless_command` pass `--settings <file>` when the request carries a `settings_file`, so that an agent in CI is started as `claude --settings .claude/ci/settings.json`. The CI file sits apart from `.claude/settings.json`, so a local session never loads it (criterion 9 of T9.62; REQ-T13-05 criterion 1, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md). Do not change `src/hscaffold/extension/adapter/ai/tool.py`, which the open ticket T9.39 holds. Log the count of arguments, never their text. Only the Claude Code part of the interface is this task's. The tests of `tests/extension/adapter/ai/claude/claude/test_headless.py` written by K08, and every other test of `tests/extension/adapter/ai/claude/`, must pass.

Interface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:

```python
settings_file: Optional[str] = Field(default=None, description="The settings file the tool is started with, the CI one in CI, or None for the tool's own.")

@field_validator("settings_file", mode="before")
def validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused
```

It raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.

`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `["--settings", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.

Module `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:

```python
class CiSettingsReport:
    OPERATION: ClassVar[str] = "ci-settings"
    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
    def lacks(self, config: HarnessConfig) -> List[Degradation]
```

- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.
- Each has `operation=OPERATION`, `reason="The AI tool <DISPLAY_NAME> has no settings file for CI."`, and `instead="The role's tools are passed with the allowed tools of its headless command."` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `"No agent of this tool is started in CI."`.

Types: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.
~~~~

### <a id="k11"></a>K11: The hand-back check lets a worker go for others' failures

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K10](#k10) | [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/check/check.py`

**Done when:** `uv run pytest tests/module/rule/hook/check -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/check`, `uv run ruff check src/hscaffold/module/rule/hook/check` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

~~~~text
Change `CheckTouchedHook` so that a failed check whose output names only files of the ticket's other tasks or of other open tickets is left to the done check, and the worker is let go. A failure the worker owns still goes back to it, at most `fix_rounds` times (criteria 1 and 2 of T9.62; criteria 8 and 5 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md; NFR-PERF-05, docs/specs/05-non-functional/performance.md). Judge each failure on the full output inside `_run` or `_run_all`, before `_tail` cuts it. Never log the output or a path. Keep the class under AGENT.md's File shape, with async methods after sync ones in each banner. The existing tests of `tests/module/rule/hook/check/` and the tests of K03 must pass unchanged.

Interface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/check/check.py`, `class CheckTouchedHook(Hook)`, changes as follows. The existing members keep their signatures: `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`, `round_count`, `advance_round`, `reset_rounds`, `worktree` and `changed_paths`.

```python
OTHERS_NOTE: ClassVar[str] = "{name} failed only on files of others, left to the done check: {note}"

def __init__(
    self,
    sets: Optional[List[HookSet]] = None,
    git: Optional[GitProcess] = None,
    slot: Optional[HeavySlot] = None,
    hand_back_wait_s: Optional[int] = None,
    owners: Optional[FailureOwners] = None,
    logger: Optional[Logger] = None,
) -> None
```

- `owners` (`Optional[FailureOwners]`, `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`) holds who owns the files. When it is `None` at a decision, `FailureOwnersReader().read(top)` (`hscaffold.module.rule.hook.check.failure.owner.owner`) gives it. A `None` from the reader keeps every failure blocking.
- A failed check is judged on its full output, before the tail is kept. When `FailureClassifier().others_only(output, owners)` (`hscaffold.module.rule.hook.check.failure.failure`) gives a note, the failure becomes the note `OTHERS_NOTE.format(name=check.name, note=note)`. It is no failure: it advances no round, and the verdict is `HookVerdict.ALLOW` when no other failure is left.
- Unchanged: a failure the worker owns gives `HookVerdict.REPORT` with `FIX_MESSAGE` while rounds are left, and `HookVerdict.ALLOW` after `settings.fix_rounds` rounds.

`FailureOwners` has fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`, where `TicketHolding(ticket: str, files: List[str])` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`.
~~~~

### <a id="k22"></a>K22: READMEs of the Claude Code adapter, the commands and the configuration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K12](#k12), [K13](#k13), [K14](#k14), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/command/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update three READMEs in the shape of the `readme` skill (`.claude/skills/readme/`), with prose and an updated Mermaid diagram (TKT-29). Draw no graph and touch no `.graphify/` folder.

- `src/hscaffold/extension/adapter/ai/claude/README.md`: the headless command adding `--settings <file>` when the request carries a `settings_file`, and the CI settings file a local session never loads (REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md).
- `src/hscaffold/command/README.md`: the new `hscaffold git-hook <name>` (`command/rule/git/git.py`) and `hscaffold ticket setup` (BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).
- `src/hscaffold/conf/README.md`: the new templates `templates/rule/hook/pre-commit.txt` and `pre-push.txt`, and `templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml` (docs/specs/03-technical/repository-layout.md).

T9.54 (#659) and T9.39 (#655) are merged into develop, so `src/hscaffold/command/README.md` and `src/hscaffold/conf/README.md` are this task's own: edit them as they stand in the ticket's tree. British English, no em dash.

### <a id="k20"></a>K20: Turn the parity rows to carried

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K19](#k19), [K23](#k23) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`

**Done when:** `uv run pytest tests/e2e/parity -n 2` passes: the parity tests of K19 pass on the code of K11 to K15, and the parity check finds no row whose state disagrees with its tests.

**Brief:**

In `docs/technical/parity.md`, move the six rows of this ticket from `failing` to `carried`: `TKT-28`, `TKT-31`, `tickets-setup`, `.claude/hooks/guard_role.py`, `.claude/scripts/github/gitflow.py` and `.claude/scripts/github/tidy_staged.py`. Each row names its engine feature: `AutomergeJobRender`, `GuardRoleHook`, `GitHookFlow`, `GitHookFlow`, `GitPushHook` or `GitCommitHook`, and `GitCommitHook`. Remove their lines from the list of failing rows below the table (criterion 13 of T9.62; REQ-T06-19, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Name each feature by its full module path, as the carried rows do. A row naming several tests is carried only when none of its tests is still `xfail`. Keep `TKT-31` and `.claude/hooks/guard_role.py` `failing` if `TestRoleParity` still holds an `xfail` test of theirs, and record it in the result. T9.54 (#659) is merged into develop, so `docs/technical/parity.md` is this task's own: edit it as it stands in the ticket's tree. British English, no em dash.

### <a id="k21"></a>K21: READMEs of the rule hooks, the hook models and the setup module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/module/setup/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` print nothing.

**Brief:**

Update the READMEs of the folders whose code this ticket changes, in the shape of the `readme` skill (`.claude/skills/readme/`): sections in order, prose on how it works, and an updated Mermaid diagram (TKT-29). Draw no graphify graph and touch no `.graphify/` folder.

- `src/hscaffold/module/rule/README.md`: the hand-back check sending back only the worker's own failures, with `FailureClassifier` and `FailureOwnersReader` (UC-F7-04 criterion 8, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md). Also the Git hooks package `hook/git/` (`GitHook`, `GitCommitHook`, `GitPushHook`, `GitHookSetup`, `GitHookFlow`), its shims and `HSCAFFOLD_GITFLOW_BYPASS` (BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md), and guard-role's refusal of removing `needs-maintainer-approval` (REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md).
- `src/hscaffold/model/module/rule/README.md`: the `FailureOwners` model and its exceptions.
- `src/hscaffold/module/setup/README.md`: `AutomergeJobRender` with its `pull.yml` and `automerge.yml` parts per host (UC-F6-04, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), and `CiSettingsReport`.

The container READMEs above them (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) are not this task's. British English, no em dash.

### <a id="k23"></a>K23: The pre-commit hook formats the staged Python files of a project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K12](#k12), [K19](#k19) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/git/commit/commit.py`
- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/extension/pack/python/README.md`
- `tests/extension/pack/python/hook/test_set.py`

**Done when:** `uv run pytest tests/e2e/parity/git/test_flow.py -n 2` and `uv run pytest tests/module/rule/hook/git -n 2` pass.

**Brief:**

`tests/e2e/parity/git/test_flow.py::TestGitFlowParity::test_the_staged_python_files_are_formatted_at_commit` (K19) fails: in the parity project of `tests/e2e/parity/git/conftest.py` (a `harness.yaml` with `languages: [python]`, the hooks turned on by `GitHookFlow.setup()`), `git commit` succeeds but the staged `untidy.py` stays unformatted (`value=  {  'a':1 }`). The parity row of `.claude/scripts/github/tidy_staged.py` (REQ-T06-19, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md; BR-F7-03 for a missing formatter being a note) says staged Python files are formatted and staged again at commit. Find why `GitCommitHook` (K12) formats nothing there: the hook sets `HookSetFile().installed()` returns in that project, the formatter's `pattern`, or the Python pack's formatter command `uv run ruff format {file}` failing in a folder that is not a uv project. Fix it in the engine so the test passes as written; never change the test. Keep a partly staged file unformatted with its note, and a missing formatter a note, never a refusal. A file you need outside your own goes in `blocked_by` (TKT-19).

Interface: `hscaffold.module.rule.hook.git.commit.commit.GitCommitHook` keeps K12's interface unchanged: `GitCommitHook(root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None)`, `async judge() -> HookDecision` (verdict `HookVerdict.ALLOW` with the notes of the files not formatted, or a refusal naming BR-F6-01 on a long-lived branch). No new public name or exception.

### <a id="k24"></a>K24: The manual pages of the git-hook and ticket setup commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f05-tickets.md`
- `docs/manual/f07-rules-and-enforcement.md`

**Done when:** `uv run pytest tests/layout/documentation/manual -n 2` passes, and the two pages hold `hscaffold ticket setup` and `hscaffold git-hook` with their real `--help` output.

**Brief:**

K13 added `hscaffold git-hook` and `hscaffold ticket setup`, and the manual guard tests now fail: `tests/layout/documentation/manual/run/test_run.py` (the transcript of `hscaffold ticket --help` in `docs/manual/f05-tickets.md` no longer matches the command) and `tests/layout/documentation/manual/help/test_coverage.py` (no manual page holds `hscaffold git-hook` nor `hscaffold ticket setup`). Never change either test. In `docs/manual/f05-tickets.md`: add `setup` to the `hscaffold ticket --help` block after the `status` line, with the same indent and the help text the command prints; change every "eight commands" of the ticket group to "nine commands" and add `setup` to the list of line 9; add a short section for `hscaffold ticket setup` with a `console` block of `$ hscaffold ticket setup --help` and its real output. In `docs/manual/f07-rules-and-enforcement.md`: add a section beside "Run the hooks" for `hscaffold git-hook`, the entry the generated Git hooks call, with a `console` block of `$ hscaffold git-hook --help` and its real output. Copy every output from the command itself, run as the run test runs it (`COLUMNS=80`), never from memory. Specifications: BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md. British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the FailureOwners model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/hook/owner/test_owner.py",
      "tests/model/module/rule/hook/owner/exception/test_failure_owners_exceptions.py"
    ],
    "brief": "Write the tests of the new Pydantic model `FailureOwners`, which says who holds each file a failed check names, so that the hand-back check sends a worker back only for its own failures (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Write one `TestFailureOwners` class in `tests/model/module/rule/hook/owner/test_owner.py` with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Cover these cases: an empty string in `own` or `other_files`, a non-list value, a `bool`, and an `open_tickets` entry that is no `TicketHolding`. Each test asserts the specific exception. Also write `TestFailureOwnersExceptions` in `tests/model/module/rule/hook/owner/exception/test_failure_owners_exceptions.py`: each field exception subclasses `SEInvalidFailureOwnersException`, and the package `__all__` is sorted. No mocks. The tests are written before the code, so they fail on the import until K09 lands. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/model/module/rule/hook/owner/owner.py`:\n\n```python\nclass FailureOwners(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    own: List[str] = Field(default_factory=list, description=\"The worker's own files, POSIX paths relative to the repository.\")\n    other_files: List[str] = Field(default_factory=list, description=\"Every file of the ticket's other tasks.\")\n    open_tickets: List[TicketHolding] = Field(default_factory=list, description=\"The files each other open ticket holds.\")\n\n    @field_validator(\"own\", mode=\"before\")\n    def validate_own(cls, value: JsonValue) -> List[str]  # None -> []; a list of non-empty strings, stripped; anything else (a bool included) raises SEFailureOwnersInvalidOwn\n    @field_validator(\"other_files\", mode=\"before\")\n    def validate_other_files(cls, value: JsonValue) -> List[str]  # same rule, raises SEFailureOwnersInvalidOtherFiles\n    @field_validator(\"open_tickets\", mode=\"before\")\n    def validate_open_tickets(cls, value: JsonValue) -> List[TicketHolding]  # None -> []; a list of TicketHolding or of mappings TicketHolding validates; anything else raises SEFailureOwnersInvalidOpenTickets\n```\n\n`TicketHolding` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`, with fields `ticket: str` and `files: List[str]`. No field is a dictionary.\n\nExceptions are in `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, re-exported by `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py` with a sorted `__all__`:\n\n- `SEInvalidFailureOwnersException(SEInvalidModelException)` (from `hscaffold.core.exception`)\n- `SEFailureOwnersInvalidOpenTickets(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOtherFiles(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOwn(SEInvalidFailureOwnersException)`",
    "done_when": "`uv run pytest tests/model/module/rule/hook/owner --collect-only -q` fails only because `hscaffold.model.module.rule.hook.owner` does not exist yet. `uv run ruff check tests/model/module/rule/hook/owner` passes.",
    "interface": "Module `src/hscaffold/model/module/rule/hook/owner/owner.py`:\n\n```python\nclass FailureOwners(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    own: List[str] = Field(default_factory=list, description=\"The worker's own files, POSIX paths relative to the repository.\")\n    other_files: List[str] = Field(default_factory=list, description=\"Every file of the ticket's other tasks.\")\n    open_tickets: List[TicketHolding] = Field(default_factory=list, description=\"The files each other open ticket holds.\")\n\n    @field_validator(\"own\", mode=\"before\")\n    def validate_own(cls, value: JsonValue) -> List[str]  # None -> []; a list of non-empty strings, stripped; anything else (a bool included) raises SEFailureOwnersInvalidOwn\n    @field_validator(\"other_files\", mode=\"before\")\n    def validate_other_files(cls, value: JsonValue) -> List[str]  # same rule, raises SEFailureOwnersInvalidOtherFiles\n    @field_validator(\"open_tickets\", mode=\"before\")\n    def validate_open_tickets(cls, value: JsonValue) -> List[TicketHolding]  # None -> []; a list of TicketHolding or of mappings TicketHolding validates; anything else raises SEFailureOwnersInvalidOpenTickets\n```\n\n`TicketHolding` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`, with fields `ticket: str` and `files: List[str]`. No field is a dictionary.\n\nExceptions are in `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, re-exported by `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py` with a sorted `__all__`:\n\n- `SEInvalidFailureOwnersException(SEInvalidModelException)` (from `hscaffold.core.exception`)\n- `SEFailureOwnersInvalidOpenTickets(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOtherFiles(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOwn(SEInvalidFailureOwnersException)`",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the failure classifier and the owners reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/check/failure/test_failure.py",
      "tests/module/rule/hook/check/failure/owner/test_owner.py"
    ],
    "brief": "Write the tests of `FailureClassifier` and `FailureOwnersReader`. Together they decide whether a failed check of the hand-back hook belongs to the worker or to someone else: another task of the ticket, or another open ticket (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). The bootstrap's `.claude/scripts/bootstrap_harness/hooks/touched/failure_classifier.py` is the behaviour to carry over. Read it, and do not import it.\n\n`TestFailureClassifier` (`tests/module/rule/hook/check/failure/test_failure.py`) covers:\n- the paths named by mypy and ruff lines `<path>:<line>:...` and by pytest `FAILED <path>::name` and `ERROR <path>` lines;\n- the quoted `src/...` and `tests/...` paths of a convention test's `E ` lines;\n- `holder` answering `None` for an own file and for a folder that holds an own file, `another task` for a file of `other_files`, and the ticket id for a file under a path of `open_tickets`;\n- `others_only` giving a note when every named path has a holder, and `None` when any is the worker's or nobody's, or when no path is named.\n\n`TestFailureOwnersReader` (`tests/module/rule/hook/check/failure/owner/test_owner.py`) builds a real main checkout in `tmp_path`, with a `docs/tickets/T1.01/PLAN.md` of two tasks and the worker folder `.<checkout><WorktreeFolder.SUFFIX>/T1.01-K01`. It asserts:\n- `own` and `other_files` come from the plan;\n- `open_tickets` comes from another open ticket's `PLAN.md`;\n- `read` gives `None` for a folder that is no worker worktree and for an unreadable plan.\n\nBuild the plan as the tests of `src/hscaffold/module/rule/hook/guard/ownership/ownership.py` do, in `tests/module/rule/hook/guard/ownership/helpers.py`. Import those helpers by their full path. Do not change that file. No mocks.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/check/failure/failure.py`:\n\n```python\nclass FailureClassifier:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def named_paths(self, output: str) -> List[str]\n        # Sorted, unique POSIX paths a failed check's output names:\n        # mypy and ruff '<path>:<line>:' lines, pytest 'FAILED <path>::...' and 'ERROR <path>' lines, and the\n        # quoted 'src/...' or 'tests/...' paths of the 'E ' lines of a failure located in tests/convention/.\n    def holder(self, path: str, owners: FailureOwners) -> Optional[str]\n        # None when the path is in owners.own, or is a folder holding a file of owners.own, or nobody holds it;\n        # 'another task' when it is in owners.other_files; the ticket of owners.open_tickets whose file or folder\n        # is the path or holds it.\n    def others_only(self, output: str, owners: FailureOwners) -> Optional[str]\n        # The note '<path> (<holder>), ...: left to the done check.' when the output names at least one path\n        # and every one has a holder; None otherwise, so that the failure blocks.\n```\n\nModule `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`:\n\n```python\nclass FailureOwnersReader:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, top: Path) -> Optional[FailureOwners]\n        # top is a worker worktree '<parent>/.<checkout><WorktreeFolder.SUFFIX>/<ticket>-<task>'\n        # (hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder.SUFFIX), and the checkout is\n        # '<parent>/<checkout>'. The plan is read with\n        # hscaffold.module.ticket.plan.document.document.TicketPlanFile(checkout / 'docs' / 'tickets' / ticket),\n        # as GuardOwnershipHook does: own = the task's files, other_files = the other tasks' files (sorted),\n        # open_tickets = hscaffold.module.ticket.plan.fact.fact.PlannerFacts(checkout, checkout / 'docs' / 'tickets').held(ticket).\n        # None, logged at WARNING, when top is no worker worktree or the plan cannot be read\n        # (SETicketPlanUnreadable of hscaffold.module.ticket.exception, SEGraphError of\n        # hscaffold.engine.orchestrator.run.graph.exception). It never raises.\n```\n\n`FailureOwners` is `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`, with fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`. `TicketHolding` has fields `ticket: str` and `files: List[str]`.",
    "done_when": "`uv run pytest tests/module/rule/hook/check/failure --collect-only -q` fails only on the missing module `hscaffold.module.rule.hook.check.failure`. `uv run ruff check tests/module/rule/hook/check/failure` passes.",
    "interface": "Module `src/hscaffold/module/rule/hook/check/failure/failure.py`:\n\n```python\nclass FailureClassifier:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def named_paths(self, output: str) -> List[str]\n        # Sorted, unique POSIX paths a failed check's output names:\n        # mypy and ruff '<path>:<line>:' lines, pytest 'FAILED <path>::...' and 'ERROR <path>' lines, and the\n        # quoted 'src/...' or 'tests/...' paths of the 'E ' lines of a failure located in tests/convention/.\n    def holder(self, path: str, owners: FailureOwners) -> Optional[str]\n        # None when the path is in owners.own, or is a folder holding a file of owners.own, or nobody holds it;\n        # 'another task' when it is in owners.other_files; the ticket of owners.open_tickets whose file or folder\n        # is the path or holds it.\n    def others_only(self, output: str, owners: FailureOwners) -> Optional[str]\n        # The note '<path> (<holder>), ...: left to the done check.' when the output names at least one path\n        # and every one has a holder; None otherwise, so that the failure blocks.\n```\n\nModule `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`:\n\n```python\nclass FailureOwnersReader:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, top: Path) -> Optional[FailureOwners]\n        # top is a worker worktree '<parent>/.<checkout><WorktreeFolder.SUFFIX>/<ticket>-<task>'\n        # (hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder.SUFFIX), and the checkout is\n        # '<parent>/<checkout>'. The plan is read with\n        # hscaffold.module.ticket.plan.document.document.TicketPlanFile(checkout / 'docs' / 'tickets' / ticket),\n        # as GuardOwnershipHook does: own = the task's files, other_files = the other tasks' files (sorted),\n        # open_tickets = hscaffold.module.ticket.plan.fact.fact.PlannerFacts(checkout, checkout / 'docs' / 'tickets').held(ticket).\n        # None, logged at WARNING, when top is no worker worktree or the plan cannot be read\n        # (SETicketPlanUnreadable of hscaffold.module.ticket.exception, SEGraphError of\n        # hscaffold.engine.orchestrator.run.graph.exception). It never raises.\n```\n\n`FailureOwners` is `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`, with fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`. `TicketHolding` has fields `ticket: str` and `files: List[str]`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the hand-back check letting a worker go for others' failures",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/check/other/test_other.py"
    ],
    "brief": "Write `TestOther` in `tests/module/rule/hook/check/other/test_other.py`. It holds the tests of `CheckTouchedHook` (`src/hscaffold/module/rule/hook/check/check.py`) for criteria 1 and 2 of T9.62, which are criteria 8 and 5 of UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n\n`tests/module/rule/hook/check/` already holds 5 Python files, its limit, so the new file goes in the sub-folder `other/`. Do not change the files of `tests/module/rule/hook/check/`. Import their helpers by their full path (`tests.module.rule.hook.check.helpers`), as `test_touched.py` and `test_round.py` do.\n\nCases:\n1. A worker whose only failed check names only a file of `owners.other_files` gets `ALLOW`. Its message says the failure is left to the done check, and its round count stays 0.\n2. The same holds for a file under a path of an open ticket's `TicketHolding`.\n3. A failed check that also names an own file gets `REPORT` with `FIX_MESSAGE`, and a round is counted.\n4. After `fix_rounds` (2) rounds of own failures, the worker gets `ALLOW`.\n5. A failure that names no file still blocks.\n6. `owners=None` with no plan readable keeps every failure blocking.\n\nUse the real linked worktrees and the stand-in check commands of the existing helpers. Pass `FailureOwners` through the new `owners` argument. No mocks.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/check/check.py`, `class CheckTouchedHook(Hook)`, changes as follows. The existing members keep their signatures: `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`, `round_count`, `advance_round`, `reset_rounds`, `worktree` and `changed_paths`.\n\n```python\nOTHERS_NOTE: ClassVar[str] = \"{name} failed only on files of others, left to the done check: {note}\"\n\ndef __init__(\n    self,\n    sets: Optional[List[HookSet]] = None,\n    git: Optional[GitProcess] = None,\n    slot: Optional[HeavySlot] = None,\n    hand_back_wait_s: Optional[int] = None,\n    owners: Optional[FailureOwners] = None,\n    logger: Optional[Logger] = None,\n) -> None\n```\n\n- `owners` (`Optional[FailureOwners]`, `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`) holds who owns the files. When it is `None` at a decision, `FailureOwnersReader().read(top)` (`hscaffold.module.rule.hook.check.failure.owner.owner`) gives it. A `None` from the reader keeps every failure blocking.\n- A failed check is judged on its full output, before the tail is kept. When `FailureClassifier().others_only(output, owners)` (`hscaffold.module.rule.hook.check.failure.failure`) gives a note, the failure becomes the note `OTHERS_NOTE.format(name=check.name, note=note)`. It is no failure: it advances no round, and the verdict is `HookVerdict.ALLOW` when no other failure is left.\n- Unchanged: a failure the worker owns gives `HookVerdict.REPORT` with `FIX_MESSAGE` while rounds are left, and `HookVerdict.ALLOW` after `settings.fix_rounds` rounds.\n\n`FailureOwners` has fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`, where `TicketHolding(ticket: str, files: List[str])` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`.",
    "done_when": "`uv run pytest tests/module/rule/hook/check/other --collect-only -q` fails only on the missing `owners` argument or the missing `hscaffold.model.module.rule.hook.owner` module. `uv run ruff check tests/module/rule/hook/check/other` passes.",
    "interface": "`src/hscaffold/module/rule/hook/check/check.py`, `class CheckTouchedHook(Hook)`, changes as follows. The existing members keep their signatures: `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`, `round_count`, `advance_round`, `reset_rounds`, `worktree` and `changed_paths`.\n\n```python\nOTHERS_NOTE: ClassVar[str] = \"{name} failed only on files of others, left to the done check: {note}\"\n\ndef __init__(\n    self,\n    sets: Optional[List[HookSet]] = None,\n    git: Optional[GitProcess] = None,\n    slot: Optional[HeavySlot] = None,\n    hand_back_wait_s: Optional[int] = None,\n    owners: Optional[FailureOwners] = None,\n    logger: Optional[Logger] = None,\n) -> None\n```\n\n- `owners` (`Optional[FailureOwners]`, `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`) holds who owns the files. When it is `None` at a decision, `FailureOwnersReader().read(top)` (`hscaffold.module.rule.hook.check.failure.owner.owner`) gives it. A `None` from the reader keeps every failure blocking.\n- A failed check is judged on its full output, before the tail is kept. When `FailureClassifier().others_only(output, owners)` (`hscaffold.module.rule.hook.check.failure.failure`) gives a note, the failure becomes the note `OTHERS_NOTE.format(name=check.name, note=note)`. It is no failure: it advances no round, and the verdict is `HookVerdict.ALLOW` when no other failure is left.\n- Unchanged: a failure the worker owns gives `HookVerdict.REPORT` with `FIX_MESSAGE` while rounds are left, and `HookVerdict.ALLOW` after `settings.fix_rounds` rounds.\n\n`FailureOwners` has fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`, where `TicketHolding(ticket: str, files: List[str])` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the Git hooks module",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/git/test_git.py",
      "tests/module/rule/hook/git/commit/test_commit.py",
      "tests/module/rule/hook/git/push/test_push.py",
      "tests/module/rule/hook/git/setup/test_setup.py",
      "tests/module/rule/hook/git/flow/test_flow.py"
    ],
    "brief": "Write the tests of the generated Git hooks that refuse a direct commit or push to the long-lived branches, on plain Git too (criteria 3 and 4 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md). The pre-commit hook also formats the staged files with the packs' formatters (parity row `.claude/scripts/github/tidy_staged.py`). The bootstrap's `.claude/scripts/bootstrap_harness/github/` gitflow and tidy_staged code is the behaviour to carry over. Read it, and do not import it.\n\nWrite one `Test<Subject>` class per file, each in a real Git repository in `tmp_path`. Set `GIT_CONFIG_GLOBAL=os.devnull` and give the repository a `harness.yaml`.\n\n- `test_git.py` (`TestGitHook`): `long_lived` reads `git.main-branch` and `git.development-branch`, with defaults `main` and `develop` for a missing file or key; `bypassed` is true only for a non-empty `HSCAFFOLD_GITFLOW_BYPASS`. Use a small subclass defined in the test.\n- `test_commit.py` (`TestGitCommitHook`): a commit on `develop` or `main` is refused naming BR-F6-01; a bypass allows it; on `feature/x` it is allowed, and a staged file the stand-in formatter matches is formatted and staged again. Pass a `HookSet` whose formatter is a small Python script. A missing formatter is a note and still allows.\n- `test_push.py` (`TestGitPushHook`): pre-push lines to `refs/heads/develop`, to `refs/heads/main` and the deletion of one are refused; `refs/heads/feature/x` is allowed; a bypass allows.\n- `test_setup.py` (`TestGitHookSetup`): `install` writes executable `.githooks/pre-commit` and `.githooks/pre-push` that call `hscaffold git-hook <name>`, and sets `core.hooksPath` to `.githooks`; a second run changes nothing.\n- `test_flow.py` (`TestGitHookFlow`): `answer('pre-push')` reads its lines from `source` and gives `ExitCode.USAGE` on a refusal, with the message on `err`; `answer('pre-commit')` gives `ExitCode.SUCCESS` on a work branch; an unknown name gives `ExitCode.USAGE`; `setup()` gives `ExitCode.SUCCESS` and prints the paths on `out`.\n\nAsync calls run through `asyncio.run`, with no async test. No mocks.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/git/git.py`:\n\n```python\nclass GitHook(ABC):\n    BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n    RULE: ClassVar[str] = \"BR-F6-01, long-lived branches change only through pull requests.\"\n    DEFAULT_BRANCHES: ClassVar[Tuple[str, str]] = (\"main\", \"develop\")\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n    def long_lived(self) -> List[str]  # sorted git.main-branch and git.development-branch of root/harness.yaml (HarnessConfigFile().read_data), each defaulting to main and develop\n    def bypassed(self) -> bool  # True when environment holds a non-empty BYPASS_SETTING\n    @abstractmethod\n    async def judge(self) -> HookDecision\n```\n\nModule `src/hscaffold/module/rule/hook/git/commit/commit.py`:\n\n```python\nclass GitCommitHook(GitHook):\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None\n    async def judge(self) -> HookDecision\n```\n\n- It refuses (`HookVerdict.REFUSE`, a message naming `RULE`) when the branch of HEAD is long-lived and the bypass is not set.\n- Otherwise each formatter of the hook sets (`HookSetFile().installed()` when `sets` is `None`) whose pattern matches a staged file (`git diff --cached --name-only --diff-filter=ACM`) runs on that file, and the file is staged again (`git add`).\n- A missing formatter or a missing need is a note. The verdict is `HookVerdict.ALLOW` with the notes as messages.\n\nModule `src/hscaffold/module/rule/hook/git/push/push.py`:\n\n```python\nclass GitPushHook(GitHook):\n    def __init__(self, root: Path, lines: List[str], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # lines are pre-push stdin lines '<local ref> <local sha> <remote ref> <remote sha>'\n    async def judge(self) -> HookDecision  # REFUSE naming RULE when a remote ref is refs/heads/<long-lived>, a deletion included, unless bypassed; ALLOW otherwise\n```\n\nModule `src/hscaffold/module/rule/hook/git/setup/setup.py`:\n\n```python\nclass GitHookSetup:\n    FOLDER: ClassVar[str] = \".githooks\"\n    HOOKS: ClassVar[Tuple[str, str]] = (\"pre-commit\", \"pre-push\")\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def install(self) -> List[str]\n```\n\n`install` writes `.githooks/<name>` for each hook, from `src/hscaffold/conf/templates/rule/hook/<name>.txt`. Each file is executable and is a two-line shim, `#!/bin/sh` then `exec hscaffold git-hook <name> \"$@\"`. It then runs `git config core.hooksPath .githooks` and returns the written POSIX paths, sorted. It can run again with the same result.\n\nModule `src/hscaffold/module/rule/hook/git/flow/flow.py`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode\n    def setup(self) -> ExitCode\n```\n\n- `answer` runs `GitCommitHook` for `pre-commit` and `GitPushHook` (with the lines of `source`) for `pre-push`, through `asyncio.run`. It gives `ExitCode.SUCCESS` on `ALLOW` or `REPORT` and `ExitCode.USAGE` on `REFUSE`, and writes the messages on `err`. An unknown name gives `ExitCode.USAGE` with a message.\n- `setup` runs `GitHookSetup.install`, prints each path on `out`, and gives `ExitCode.SUCCESS`.\n\nTypes used: `HookDecision` (`hscaffold.model.module.rule.hook.decision.decision`), `HookVerdict` (`hscaffold.model.module.rule.hook.enums`), `HookSet` (`hscaffold.model.extension.pack.hook.set.set`), `HookSetFile` (`hscaffold.module.rule.hook.set.set`), `GitProcess` (`hscaffold.core.git.process.process`) and `ExitCode` (`hscaffold.core.exception.enums`).",
    "done_when": "`uv run pytest tests/module/rule/hook/git --collect-only -q` fails only on the missing `hscaffold.module.rule.hook.git` package. `uv run ruff check tests/module/rule/hook/git` passes.",
    "interface": "Module `src/hscaffold/module/rule/hook/git/git.py`:\n\n```python\nclass GitHook(ABC):\n    BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n    RULE: ClassVar[str] = \"BR-F6-01, long-lived branches change only through pull requests.\"\n    DEFAULT_BRANCHES: ClassVar[Tuple[str, str]] = (\"main\", \"develop\")\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n    def long_lived(self) -> List[str]  # sorted git.main-branch and git.development-branch of root/harness.yaml (HarnessConfigFile().read_data), each defaulting to main and develop\n    def bypassed(self) -> bool  # True when environment holds a non-empty BYPASS_SETTING\n    @abstractmethod\n    async def judge(self) -> HookDecision\n```\n\nModule `src/hscaffold/module/rule/hook/git/commit/commit.py`:\n\n```python\nclass GitCommitHook(GitHook):\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None\n    async def judge(self) -> HookDecision\n```\n\n- It refuses (`HookVerdict.REFUSE`, a message naming `RULE`) when the branch of HEAD is long-lived and the bypass is not set.\n- Otherwise each formatter of the hook sets (`HookSetFile().installed()` when `sets` is `None`) whose pattern matches a staged file (`git diff --cached --name-only --diff-filter=ACM`) runs on that file, and the file is staged again (`git add`).\n- A missing formatter or a missing need is a note. The verdict is `HookVerdict.ALLOW` with the notes as messages.\n\nModule `src/hscaffold/module/rule/hook/git/push/push.py`:\n\n```python\nclass GitPushHook(GitHook):\n    def __init__(self, root: Path, lines: List[str], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # lines are pre-push stdin lines '<local ref> <local sha> <remote ref> <remote sha>'\n    async def judge(self) -> HookDecision  # REFUSE naming RULE when a remote ref is refs/heads/<long-lived>, a deletion included, unless bypassed; ALLOW otherwise\n```\n\nModule `src/hscaffold/module/rule/hook/git/setup/setup.py`:\n\n```python\nclass GitHookSetup:\n    FOLDER: ClassVar[str] = \".githooks\"\n    HOOKS: ClassVar[Tuple[str, str]] = (\"pre-commit\", \"pre-push\")\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def install(self) -> List[str]\n```\n\n`install` writes `.githooks/<name>` for each hook, from `src/hscaffold/conf/templates/rule/hook/<name>.txt`. Each file is executable and is a two-line shim, `#!/bin/sh` then `exec hscaffold git-hook <name> \"$@\"`. It then runs `git config core.hooksPath .githooks` and returns the written POSIX paths, sorted. It can run again with the same result.\n\nModule `src/hscaffold/module/rule/hook/git/flow/flow.py`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode\n    def setup(self) -> ExitCode\n```\n\n- `answer` runs `GitCommitHook` for `pre-commit` and `GitPushHook` (with the lines of `source`) for `pre-push`, through `asyncio.run`. It gives `ExitCode.SUCCESS` on `ALLOW` or `REPORT` and `ExitCode.USAGE` on `REFUSE`, and writes the messages on `err`. An unknown name gives `ExitCode.USAGE` with a message.\n- `setup` runs `GitHookSetup.install`, prints each path on `out`, and gives `ExitCode.SUCCESS`.\n\nTypes used: `HookDecision` (`hscaffold.model.module.rule.hook.decision.decision`), `HookVerdict` (`hscaffold.model.module.rule.hook.enums`), `HookSet` (`hscaffold.model.extension.pack.hook.set.set`), `HookSetFile` (`hscaffold.module.rule.hook.set.set`), `GitProcess` (`hscaffold.core.git.process.process`) and `ExitCode` (`hscaffold.core.exception.enums`).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the git-hook and ticket setup commands",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/rule/git/test_git.py",
      "tests/command/ticket/ticket/test_setup.py"
    ],
    "brief": "Write the command-line tests of `hscaffold git-hook <name>`, the entry the generated Git hooks call, and of `hscaffold ticket setup`, which turns on the Git hooks of a clone (BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md; parity row `tickets-setup`). Follow the way the existing tests of `tests/command/` run a command, for example `tests/command/ticket/ticket/test_diff.py`.\n\n- `TestGitHookCommand` (`tests/command/rule/git/test_git.py`): in a real repository on `develop`, `git-hook pre-push` with the stdin line of a push to `refs/heads/develop` exits with `ExitCode.USAGE`; `git-hook pre-commit` on `feature/x` exits with `ExitCode.SUCCESS`; an unknown name exits with `ExitCode.USAGE`.\n- `TestTicketSetup` (`tests/command/ticket/ticket/test_setup.py`): `ticket setup` in a fresh clone exits with `ExitCode.SUCCESS`, `git config core.hooksPath` then gives `.githooks`, and both shims exist.\n\nSet `GIT_CONFIG_GLOBAL=os.devnull`. No mocks.\n\nInterface (the tests and the code meet on it): - `src/hscaffold/command/rule/git/git.py`: `class GitHookCommand`, built like `HookCommand` of `src/hscaffold/command/rule/hook.py`, with no logic. `hscaffold git-hook NAME` exits with the code of `GitHookFlow().answer(NAME)`.\n- `src/hscaffold/command/hscaffold.py` registers `git-hook`.\n- `src/hscaffold/command/ticket/ticket.py`: the ticket command gains `hscaffold ticket setup`, which exits with the code of `GitHookFlow().setup()`.\n\n`GitHookFlow` is `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name\n    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS\n```\n\n`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.",
    "done_when": "`uv run pytest tests/command/rule/git tests/command/ticket/ticket/test_setup.py --collect-only -q` loads, and the tests fail only because the commands do not exist yet. `uv run ruff check tests/command/rule/git tests/command/ticket/ticket/test_setup.py` passes.",
    "interface": "- `src/hscaffold/command/rule/git/git.py`: `class GitHookCommand`, built like `HookCommand` of `src/hscaffold/command/rule/hook.py`, with no logic. `hscaffold git-hook NAME` exits with the code of `GitHookFlow().answer(NAME)`.\n- `src/hscaffold/command/hscaffold.py` registers `git-hook`.\n- `src/hscaffold/command/ticket/ticket.py`: the ticket command gains `hscaffold ticket setup`, which exits with the code of `GitHookFlow().setup()`.\n\n`GitHookFlow` is `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name\n    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS\n```\n\n`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the automerge and pull request check jobs of the pipeline",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/pipeline/automerge/test_automerge.py"
    ],
    "brief": "Write `TestAutomergeJobRender` in `tests/module/setup/generation/pipeline/automerge/test_automerge.py`. It covers the jobs of each Git host's pipeline that check a pull request and merge a labelled one once CI passes (criteria 6 to 8 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; UC-F6-04 step 9 and flows A3 to A5, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md; templates in `conf/templates/<owner>/`, docs/specs/03-technical/repository-layout.md).\n\nBuild the configuration and the packs as `tests/module/setup/generation/pipeline/test_render.py` does, with `StepPack` and `StandInPackSet`. For each host (`github`, `gitlab`, `bitbucket`), parametrised, assert:\n- `jobs` gives the pull request check then the automerge job;\n- the automerge job waits for every given job id;\n- it names the configured `git.automerge-label`, or `automerge` when the key is unset;\n- it skips a draft;\n- it labels with `needs-person`, and comments on, a pull request that changes the host's CI files;\n- the GitHub one merges with `gh pr merge`, `--match-head-commit` and `--delete-branch`;\n- the pull request check refuses a `feature/` or `bugfix/` head to the main branch, allows `release/` and `hotfix/`, and refuses a title without the ticket ID that its branch name holds;\n- a parts folder with neither part gives `[]`.\n\nAlso assert, with `PipelineRender(...).render(config)`, that the rendered GitHub pipeline holds `gh pr merge` and that its `pull_request` trigger lists the `labeled`, `edited` and `ready_for_review` types. No mocks.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`:\n\n```python\nclass AutomergeJobRender:\n    AUTOMERGE_PART: ClassVar[str] = \"automerge.yml\"\n    PULL_PART: ClassVar[str] = \"pull.yml\"\n    DEFAULT_LABEL: ClassVar[str] = \"automerge\"\n    PERSON_LABEL: ClassVar[str] = \"needs-person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def jobs(self, config: HarnessConfig, parts: Path, needs: List[str]) -> List[str]\n```\n\n- `jobs` gives the filled `pull.yml`, then the filled `automerge.yml`, of the folder `parts`. Each is filled only when its part exists, through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), with its trailing line feeds removed.\n- The values are `main-branch`, `development-branch`, `automerge-label` (`config.git.automerge_label`, or `DEFAULT_LABEL` when it is `None`), `person-label` (`PERSON_LABEL`) and `needs` (`json.dumps(needs)`).\n\n`PipelineRender.render` (`src/hscaffold/module/setup/generation/pipeline/render.py`) appends `AutomergeJobRender().jobs(config, parts, self._job_ids(jobs))` to the jobs after the project jobs and before the rebase job. Its public methods keep their signatures: `paths(config) -> List[str]`, `render(config) -> List[RawFile]` and `rebase_lack(config) -> Optional[Degradation]`.\n\nThe templates are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml`, for `github`, `gitlab` and `bitbucket`. The GitHub `pipeline/ci.yml` `pull_request` trigger lists the types `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.\n\n`HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "done_when": "`uv run pytest tests/module/setup/generation/pipeline/automerge --collect-only -q` fails only on the missing `hscaffold.module.setup.generation.pipeline.automerge` module. `uv run ruff check tests/module/setup/generation/pipeline/automerge` passes.",
    "interface": "Module `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`:\n\n```python\nclass AutomergeJobRender:\n    AUTOMERGE_PART: ClassVar[str] = \"automerge.yml\"\n    PULL_PART: ClassVar[str] = \"pull.yml\"\n    DEFAULT_LABEL: ClassVar[str] = \"automerge\"\n    PERSON_LABEL: ClassVar[str] = \"needs-person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def jobs(self, config: HarnessConfig, parts: Path, needs: List[str]) -> List[str]\n```\n\n- `jobs` gives the filled `pull.yml`, then the filled `automerge.yml`, of the folder `parts`. Each is filled only when its part exists, through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), with its trailing line feeds removed.\n- The values are `main-branch`, `development-branch`, `automerge-label` (`config.git.automerge_label`, or `DEFAULT_LABEL` when it is `None`), `person-label` (`PERSON_LABEL`) and `needs` (`json.dumps(needs)`).\n\n`PipelineRender.render` (`src/hscaffold/module/setup/generation/pipeline/render.py`) appends `AutomergeJobRender().jobs(config, parts, self._job_ids(jobs))` to the jobs after the project jobs and before the rebase job. Its public methods keep their signatures: `paths(config) -> List[str]`, `render(config) -> List[RawFile]` and `rebase_lack(config) -> Optional[Degradation]`.\n\nThe templates are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml`, for `github`, `gitlab` and `bitbucket`. The GitHub `pipeline/ci.yml` `pull_request` trigger lists the types `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.\n\n`HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the role guard refusing removal of the maintainer approval label",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/role/test_role.py"
    ],
    "brief": "Add tests to `TestGuardRoleHook` in `tests/module/rule/hook/guard/role/test_role.py`. They cover the refusal, in CI mode, of a command that removes the `needs-maintainer-approval` label from a pull request or an issue (parity rows `TKT-31` and `.claude/hooks/guard_role.py`; REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md). Keep the existing tests unchanged. Reuse the file's own way of building a CI project with `ci-roles`.\n\nParametrise these cases:\n- `gh pr edit 12 --remove-label needs-maintainer-approval`, `gh issue edit 12 --remove-label=needs-maintainer-approval`, `gh pr edit 12 --remove-label bug,needs-maintainer-approval` and `gh -R o/r pr edit 12 --remove-label needs-maintainer-approval` are refused for a role whose `Bash` prefixes allow `gh pr` and `gh issue`. The message names the role, the label and `REQ-T08-04`.\n- `gh pr edit 12 --remove-label bug` and `gh pr edit 12 --add-label needs-maintainer-approval` are allowed for that role.\n- The local mode still allows everything.\n\nNo mocks.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/guard/role/role.py`, `class GuardRoleHook(GuardHook)`, gains these members and keeps the others: `ROLE_SETTING`, `DENIED_COMMANDS`, `RULE_ROLES` and `RULE_DENIED`, and `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`.\n\n```python\nPROTECTED_LABELS: ClassVar[Tuple[str, ...]] = (\"needs-maintainer-approval\",)\nLABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"gh\", \"pr\"), (\"gh\", \"issue\"))\ndef _label_removal(self, commands: List[List[str]]) -> Optional[str]\n```\n\n- `_label_removal` gives the protected label that a simple command `gh [global options] pr|issue edit ... --remove-label <labels>` (or `--remove-label=<labels>`, the labels comma-separated) removes, else `None`.\n- In CI mode, `decide` refuses such a command (`HookVerdict.REFUSE`) under `RULE_DENIED` (`REQ-T08-04`). The message is `\"The role {role} cannot remove the label {label} with the tool {tool}.\"` and the allowed way is `\"A person removes it.\"`. The command is judged after the denied commands and before the role's prefixes.\n- Local mode is unchanged.",
    "done_when": "`uv run pytest tests/module/rule/hook/guard/role/test_role.py -n 2` runs. The old tests pass, and only the new refusal cases fail until K15 lands. `uv run ruff check tests/module/rule/hook/guard/role/test_role.py` passes.",
    "interface": "`src/hscaffold/module/rule/hook/guard/role/role.py`, `class GuardRoleHook(GuardHook)`, gains these members and keeps the others: `ROLE_SETTING`, `DENIED_COMMANDS`, `RULE_ROLES` and `RULE_DENIED`, and `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`.\n\n```python\nPROTECTED_LABELS: ClassVar[Tuple[str, ...]] = (\"needs-maintainer-approval\",)\nLABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"gh\", \"pr\"), (\"gh\", \"issue\"))\ndef _label_removal(self, commands: List[List[str]]) -> Optional[str]\n```\n\n- `_label_removal` gives the protected label that a simple command `gh [global options] pr|issue edit ... --remove-label <labels>` (or `--remove-label=<labels>`, the labels comma-separated) removes, else `None`.\n- In CI mode, `decide` refuses such a command (`HookVerdict.REFUSE`) under `RULE_DENIED` (`REQ-T08-04`). The message is `\"The role {role} cannot remove the label {label} with the tool {tool}.\"` and the allowed way is `\"A person removes it.\"`. The command is judged after the denied commands and before the role's prefixes.\n- Local mode is unchanged.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the CI settings file of the agents and the report of its lack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/ai/run/request/test_request.py",
      "tests/extension/adapter/ai/claude/claude/test_headless.py",
      "tests/module/setup/generation/pipeline/agent/test_agent.py"
    ],
    "brief": "Write the tests of criteria 9 and 12 of T9.62 (REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md).\n\n1. In `tests/model/extension/adapter/ai/run/request/test_request.py` (`TestAgentRequest`), extend the six model tests for the new field `settings_file`: it defaults to `None`; `None` becomes the default; a path is stripped; an empty string, a number and a `bool` raise `SEAgentRequestInvalidSettingsFile`; it round-trips.\n2. In `tests/extension/adapter/ai/claude/claude/test_headless.py`, extend the class there: a request with `settings_file='.claude/ci/settings.json'` gives a command holding `--settings .claude/ci/settings.json`, and a request without it holds no `--settings`. A local session therefore never loads the CI file. Keep the existing tests.\n3. Write `TestCiSettingsReport` in `tests/module/setup/generation/pipeline/agent/test_agent.py`. A configuration with `claude-code` gives no lack. A configuration with an AI tool whose adapter has no `FileKind.CI` template gives one `Degradation` with operation `ci-settings`, naming the tool. The report says the role's tools are passed on the command line when the tool has `AdapterCapability.HEADLESS`. Use a real adapter of `src/hscaffold/extension/adapter/ai/` that ships no CI template, or a small stand-in adapter class in its own helper file in that folder.\n\nNo mocks.\n\nInterface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "done_when": "`uv run pytest tests/model/extension/adapter/ai/run/request/test_request.py tests/extension/adapter/ai/claude/claude/test_headless.py tests/module/setup/generation/pipeline/agent --collect-only -q` loads but for the missing names. `uv run ruff check` on these files passes.",
    "interface": "`src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "wave": 1
  },
  {
    "id": "K19",
    "title": "The parity tests of the Git hooks, automerge, role guard and setup, written first",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/git/test_flow.py",
      "tests/e2e/parity/git/test_publish.py",
      "tests/e2e/parity/team/test_role.py",
      "tests/e2e/parity/start/test_group.py"
    ],
    "brief": "Remove the strict `xfail` marks of the parity tests this ticket makes pass, and make each prove its row (criterion 13 of T9.62; REQ-T06-19, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; UC-F6-04, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md; REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md). These tests are written before the code, in the first wave: they fail until K12, K13, K14 and K15 land, and K20 runs them once the code is in.\n\nThe tests to change:\n- `TestGitFlowParity.test_a_commit_on_the_development_branch_is_refused` and `test_the_staged_python_files_are_formatted_at_commit`. Turn the hooks on first with `GitHookFlow(project).setup()`, then commit through `git`. Keep the asserts.\n- `TestPublishParity.test_the_labelled_pull_request_is_merged_by_the_pipeline`.\n- `TestRoleParity.test_no_role_removes_the_maintainer_approval_label`.\n- `TestGroupParity.test_the_git_hooks_of_a_clone_are_turned_on`.\n\nAdd `test_a_person_s_push_to_a_long_lived_branch_is_refused_by_the_pre_push_hook` to `TestGitFlowParity`. With the hooks set up, a `git push origin develop` from `develop` is refused, and the remote is unchanged.\n\nLeave the other `xfail` marks as they are: they belong to other tickets. The generated hooks call `hscaffold` on `PATH`, which `uv run pytest` gives. Skip the test when `shutil.which('hscaffold')` is `None`, as the `git` fixture skips without git. K20 updates the parity checklist page, so do not change it here. No mocks.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/git/flow/flow.py`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name\n    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS\n```\n\n- The generated hooks are two-line shims, `#!/bin/sh` then `exec hscaffold git-hook <name> \"$@\"`, in `.githooks/`.\n- A commit or a push to the long-lived branches (`git.main-branch` and `git.development-branch` of `harness.yaml`, defaulting to `main` and `develop`) is refused naming `BR-F6-01`, unless `HSCAFFOLD_GITFLOW_BYPASS` is set to a non-empty value.\n- The pre-commit hook formats the staged files with the packs' formatters and stages them again.\n- `hscaffold ticket setup` exits with the code of `GitHookFlow().setup()`.\n- The automerge job of the rendered pipeline (`AutomergeJobRender` of `hscaffold.module.setup.generation.pipeline.automerge.automerge`) merges a pull request labelled with `git.automerge-label` (default `automerge`) with `gh pr merge --match-head-commit <sha> --delete-branch` on GitHub.\n- In CI mode, `GuardRoleHook` (`hscaffold.module.rule.hook.guard.role.role`) refuses `gh pr|issue edit ... --remove-label needs-maintainer-approval` under `REQ-T08-04`.\n\n`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.",
    "done_when": "`uv run pytest tests/e2e/parity/git tests/e2e/parity/team/test_role.py tests/e2e/parity/start/test_group.py --collect-only -q` fails only on the missing `hscaffold.module.rule.hook.git` package imported by `tests/e2e/parity/git/test_flow.py`, and no `xfail` is left on the five tests named. `uv run ruff check` on the four files passes.",
    "interface": "Module `src/hscaffold/module/rule/hook/git/flow/flow.py`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name\n    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS\n```\n\n- The generated hooks are two-line shims, `#!/bin/sh` then `exec hscaffold git-hook <name> \"$@\"`, in `.githooks/`.\n- A commit or a push to the long-lived branches (`git.main-branch` and `git.development-branch` of `harness.yaml`, defaulting to `main` and `develop`) is refused naming `BR-F6-01`, unless `HSCAFFOLD_GITFLOW_BYPASS` is set to a non-empty value.\n- The pre-commit hook formats the staged files with the packs' formatters and stages them again.\n- `hscaffold ticket setup` exits with the code of `GitHookFlow().setup()`.\n- The automerge job of the rendered pipeline (`AutomergeJobRender` of `hscaffold.module.setup.generation.pipeline.automerge.automerge`) merges a pull request labelled with `git.automerge-label` (default `automerge`) with `gh pr merge --match-head-commit <sha> --delete-branch` on GitHub.\n- In CI mode, `GuardRoleHook` (`hscaffold.module.rule.hook.guard.role.role`) refuses `gh pr|issue edit ... --remove-label needs-maintainer-approval` under `REQ-T08-04`.\n\n`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The FailureOwners model",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/rule/hook/owner/__init__.py",
      "src/hscaffold/model/module/rule/hook/owner/owner.py",
      "src/hscaffold/model/module/rule/hook/owner/exception/__init__.py",
      "src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py"
    ],
    "brief": "Create the Pydantic model `FailureOwners` and its exceptions, as the interface states. It says who holds each file a failed check names, so that the hand-back check sends a worker back only for its own failures (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Follow AGENT.md, Pydantic models and Exceptions: every field has a `Field(description=...)` and a `validate_<field>` with `mode=\"before\"`, with `extra=\"forbid\"` and `frozen=True`. The model never logs and imports only `hscaffold.model` and `hscaffold.core.exception`. Messages follow the exception-and-log-messages skill. The tests of K01 must pass unchanged.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/model/module/rule/hook/owner/owner.py`:\n\n```python\nclass FailureOwners(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    own: List[str] = Field(default_factory=list, description=\"The worker's own files, POSIX paths relative to the repository.\")\n    other_files: List[str] = Field(default_factory=list, description=\"Every file of the ticket's other tasks.\")\n    open_tickets: List[TicketHolding] = Field(default_factory=list, description=\"The files each other open ticket holds.\")\n\n    @field_validator(\"own\", mode=\"before\")\n    def validate_own(cls, value: JsonValue) -> List[str]  # None -> []; a list of non-empty strings, stripped; anything else (a bool included) raises SEFailureOwnersInvalidOwn\n    @field_validator(\"other_files\", mode=\"before\")\n    def validate_other_files(cls, value: JsonValue) -> List[str]  # same rule, raises SEFailureOwnersInvalidOtherFiles\n    @field_validator(\"open_tickets\", mode=\"before\")\n    def validate_open_tickets(cls, value: JsonValue) -> List[TicketHolding]  # None -> []; a list of TicketHolding or of mappings TicketHolding validates; anything else raises SEFailureOwnersInvalidOpenTickets\n```\n\n`TicketHolding` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`, with fields `ticket: str` and `files: List[str]`. No field is a dictionary.\n\nExceptions are in `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, re-exported by `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py` with a sorted `__all__`:\n\n- `SEInvalidFailureOwnersException(SEInvalidModelException)` (from `hscaffold.core.exception`)\n- `SEFailureOwnersInvalidOpenTickets(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOtherFiles(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOwn(SEInvalidFailureOwnersException)`",
    "done_when": "`uv run pytest tests/model/module/rule/hook/owner -n 2` passes. `uv run mypy src/hscaffold/model/module/rule/hook/owner`, `uv run ruff check src/hscaffold/model/module/rule/hook/owner` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `src/hscaffold/model/module/rule/hook/owner/owner.py`:\n\n```python\nclass FailureOwners(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    own: List[str] = Field(default_factory=list, description=\"The worker's own files, POSIX paths relative to the repository.\")\n    other_files: List[str] = Field(default_factory=list, description=\"Every file of the ticket's other tasks.\")\n    open_tickets: List[TicketHolding] = Field(default_factory=list, description=\"The files each other open ticket holds.\")\n\n    @field_validator(\"own\", mode=\"before\")\n    def validate_own(cls, value: JsonValue) -> List[str]  # None -> []; a list of non-empty strings, stripped; anything else (a bool included) raises SEFailureOwnersInvalidOwn\n    @field_validator(\"other_files\", mode=\"before\")\n    def validate_other_files(cls, value: JsonValue) -> List[str]  # same rule, raises SEFailureOwnersInvalidOtherFiles\n    @field_validator(\"open_tickets\", mode=\"before\")\n    def validate_open_tickets(cls, value: JsonValue) -> List[TicketHolding]  # None -> []; a list of TicketHolding or of mappings TicketHolding validates; anything else raises SEFailureOwnersInvalidOpenTickets\n```\n\n`TicketHolding` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`, with fields `ticket: str` and `files: List[str]`. No field is a dictionary.\n\nExceptions are in `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, re-exported by `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py` with a sorted `__all__`:\n\n- `SEInvalidFailureOwnersException(SEInvalidModelException)` (from `hscaffold.core.exception`)\n- `SEFailureOwnersInvalidOpenTickets(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOtherFiles(SEInvalidFailureOwnersException)`\n- `SEFailureOwnersInvalidOwn(SEInvalidFailureOwnersException)`",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The Git hooks: pre-commit, pre-push, their setup and their flow",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/git/__init__.py",
      "src/hscaffold/module/rule/hook/git/git.py",
      "src/hscaffold/module/rule/hook/git/commit/__init__.py",
      "src/hscaffold/module/rule/hook/git/commit/commit.py",
      "src/hscaffold/module/rule/hook/git/push/__init__.py",
      "src/hscaffold/module/rule/hook/git/push/push.py",
      "src/hscaffold/module/rule/hook/git/setup/__init__.py",
      "src/hscaffold/module/rule/hook/git/setup/setup.py",
      "src/hscaffold/module/rule/hook/git/flow/__init__.py",
      "src/hscaffold/module/rule/hook/git/flow/flow.py",
      "src/hscaffold/conf/templates/rule/hook/pre-commit.txt",
      "src/hscaffold/conf/templates/rule/hook/pre-push.txt"
    ],
    "brief": "Build the generated Git hooks that refuse a direct commit or push to the main and development branches, on plain Git too, with `HSCAFFOLD_GITFLOW_BYPASS` as the person's own bypass. The pre-commit hook also formats the staged files with the language packs' formatters and stages them again. The hooks run through the `hscaffold` binary: each hook file is a two-line shim. Specifications: criteria 3 and 4 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md; Q10, docs/specs/07-questions/q10-hooks-on-windows.md; templates in `conf/templates/<owner>/`, docs/specs/03-technical/repository-layout.md.\n\nRead the long-lived branches as `GuardGitHook._long_lived` of `src/hscaffold/module/rule/hook/guard/git/git.py` does, and leave that file unchanged. Find the formatters through `HookSet` of `hscaffold.model.extension.pack.hook.set.set` and `HookSetFile().installed()`. A missing formatter is a note (BR-F7-03). Fill the shim templates with `TemplateRenderer` or read them through `AppConfigFile`'s templates folder, as other module code does. Write files with `encoding=\"utf-8\"` and make them executable. Follow AGENT.md: one class per file; `GitHook` is the base sharing `judge`; no command text and no path logged; async after sync. The layers are `module`, `engine`, `core` and `model` only. The tests of K04 must pass unchanged.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/git/git.py`:\n\n```python\nclass GitHook(ABC):\n    BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n    RULE: ClassVar[str] = \"BR-F6-01, long-lived branches change only through pull requests.\"\n    DEFAULT_BRANCHES: ClassVar[Tuple[str, str]] = (\"main\", \"develop\")\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n    def long_lived(self) -> List[str]  # sorted git.main-branch and git.development-branch of root/harness.yaml (HarnessConfigFile().read_data), each defaulting to main and develop\n    def bypassed(self) -> bool  # True when environment holds a non-empty BYPASS_SETTING\n    @abstractmethod\n    async def judge(self) -> HookDecision\n```\n\nModule `src/hscaffold/module/rule/hook/git/commit/commit.py`:\n\n```python\nclass GitCommitHook(GitHook):\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None\n    async def judge(self) -> HookDecision\n```\n\n- It refuses (`HookVerdict.REFUSE`, a message naming `RULE`) when the branch of HEAD is long-lived and the bypass is not set.\n- Otherwise each formatter of the hook sets (`HookSetFile().installed()` when `sets` is `None`) whose pattern matches a staged file (`git diff --cached --name-only --diff-filter=ACM`) runs on that file, and the file is staged again (`git add`).\n- A missing formatter or a missing need is a note. The verdict is `HookVerdict.ALLOW` with the notes as messages.\n\nModule `src/hscaffold/module/rule/hook/git/push/push.py`:\n\n```python\nclass GitPushHook(GitHook):\n    def __init__(self, root: Path, lines: List[str], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # lines are pre-push stdin lines '<local ref> <local sha> <remote ref> <remote sha>'\n    async def judge(self) -> HookDecision  # REFUSE naming RULE when a remote ref is refs/heads/<long-lived>, a deletion included, unless bypassed; ALLOW otherwise\n```\n\nModule `src/hscaffold/module/rule/hook/git/setup/setup.py`:\n\n```python\nclass GitHookSetup:\n    FOLDER: ClassVar[str] = \".githooks\"\n    HOOKS: ClassVar[Tuple[str, str]] = (\"pre-commit\", \"pre-push\")\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def install(self) -> List[str]\n```\n\n`install` writes `.githooks/<name>` for each hook, from `src/hscaffold/conf/templates/rule/hook/<name>.txt`. Each file is executable and is a two-line shim, `#!/bin/sh` then `exec hscaffold git-hook <name> \"$@\"`. It then runs `git config core.hooksPath .githooks` and returns the written POSIX paths, sorted. It can run again with the same result.\n\nModule `src/hscaffold/module/rule/hook/git/flow/flow.py`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode\n    def setup(self) -> ExitCode\n```\n\n- `answer` runs `GitCommitHook` for `pre-commit` and `GitPushHook` (with the lines of `source`) for `pre-push`, through `asyncio.run`. It gives `ExitCode.SUCCESS` on `ALLOW` or `REPORT` and `ExitCode.USAGE` on `REFUSE`, and writes the messages on `err`. An unknown name gives `ExitCode.USAGE` with a message.\n- `setup` runs `GitHookSetup.install`, prints each path on `out`, and gives `ExitCode.SUCCESS`.\n\nTypes used: `HookDecision` (`hscaffold.model.module.rule.hook.decision.decision`), `HookVerdict` (`hscaffold.model.module.rule.hook.enums`), `HookSet` (`hscaffold.model.extension.pack.hook.set.set`), `HookSetFile` (`hscaffold.module.rule.hook.set.set`), `GitProcess` (`hscaffold.core.git.process.process`) and `ExitCode` (`hscaffold.core.exception.enums`).",
    "done_when": "`uv run pytest tests/module/rule/hook/git -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/git`, `uv run ruff check src/hscaffold/module/rule/hook/git` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `src/hscaffold/module/rule/hook/git/git.py`:\n\n```python\nclass GitHook(ABC):\n    BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n    RULE: ClassVar[str] = \"BR-F6-01, long-lived branches change only through pull requests.\"\n    DEFAULT_BRANCHES: ClassVar[Tuple[str, str]] = (\"main\", \"develop\")\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n    def long_lived(self) -> List[str]  # sorted git.main-branch and git.development-branch of root/harness.yaml (HarnessConfigFile().read_data), each defaulting to main and develop\n    def bypassed(self) -> bool  # True when environment holds a non-empty BYPASS_SETTING\n    @abstractmethod\n    async def judge(self) -> HookDecision\n```\n\nModule `src/hscaffold/module/rule/hook/git/commit/commit.py`:\n\n```python\nclass GitCommitHook(GitHook):\n    def __init__(self, root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None\n    async def judge(self) -> HookDecision\n```\n\n- It refuses (`HookVerdict.REFUSE`, a message naming `RULE`) when the branch of HEAD is long-lived and the bypass is not set.\n- Otherwise each formatter of the hook sets (`HookSetFile().installed()` when `sets` is `None`) whose pattern matches a staged file (`git diff --cached --name-only --diff-filter=ACM`) runs on that file, and the file is staged again (`git add`).\n- A missing formatter or a missing need is a note. The verdict is `HookVerdict.ALLOW` with the notes as messages.\n\nModule `src/hscaffold/module/rule/hook/git/push/push.py`:\n\n```python\nclass GitPushHook(GitHook):\n    def __init__(self, root: Path, lines: List[str], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # lines are pre-push stdin lines '<local ref> <local sha> <remote ref> <remote sha>'\n    async def judge(self) -> HookDecision  # REFUSE naming RULE when a remote ref is refs/heads/<long-lived>, a deletion included, unless bypassed; ALLOW otherwise\n```\n\nModule `src/hscaffold/module/rule/hook/git/setup/setup.py`:\n\n```python\nclass GitHookSetup:\n    FOLDER: ClassVar[str] = \".githooks\"\n    HOOKS: ClassVar[Tuple[str, str]] = (\"pre-commit\", \"pre-push\")\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    async def install(self) -> List[str]\n```\n\n`install` writes `.githooks/<name>` for each hook, from `src/hscaffold/conf/templates/rule/hook/<name>.txt`. Each file is executable and is a two-line shim, `#!/bin/sh` then `exec hscaffold git-hook <name> \"$@\"`. It then runs `git config core.hooksPath .githooks` and returns the written POSIX paths, sorted. It can run again with the same result.\n\nModule `src/hscaffold/module/rule/hook/git/flow/flow.py`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode\n    def setup(self) -> ExitCode\n```\n\n- `answer` runs `GitCommitHook` for `pre-commit` and `GitPushHook` (with the lines of `source`) for `pre-push`, through `asyncio.run`. It gives `ExitCode.SUCCESS` on `ALLOW` or `REPORT` and `ExitCode.USAGE` on `REFUSE`, and writes the messages on `err`. An unknown name gives `ExitCode.USAGE` with a message.\n- `setup` runs `GitHookSetup.install`, prints each path on `out`, and gives `ExitCode.SUCCESS`.\n\nTypes used: `HookDecision` (`hscaffold.model.module.rule.hook.decision.decision`), `HookVerdict` (`hscaffold.model.module.rule.hook.enums`), `HookSet` (`hscaffold.model.extension.pack.hook.set.set`), `HookSetFile` (`hscaffold.module.rule.hook.set.set`), `GitProcess` (`hscaffold.core.git.process.process`) and `ExitCode` (`hscaffold.core.exception.enums`).",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The automerge and pull request check jobs of each Git host",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/automerge/__init__.py",
      "src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py",
      "src/hscaffold/module/setup/generation/pipeline/render.py",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/automerge.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/pull.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/automerge.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/pull.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/pull.yml",
      "tests/extension/adapter/git/pipeline/project/image/test_tag.py",
      "tests/extension/adapter/git/pipeline/project/test_bare.py",
      "tests/extension/adapter/git/pipeline/release/today/bitbucket.txt",
      "tests/extension/adapter/git/pipeline/release/today/github.txt",
      "tests/extension/adapter/git/pipeline/release/today/gitlab.txt",
      "tests/module/setup/generation/pipeline/test_release.py"
    ],
    "brief": "Add to each Git host's rendered pipeline two jobs.\n\n- **Pull request check:** it refuses a pull request of a `feature/` or `bugfix/` branch to the main branch (only `release/` and `hotfix/` go there), and one whose title lacks the ticket ID its branch name holds.\n- **Automerge job:** it merges a pull request labelled with `git.automerge-label` once every other job of the run has passed, then deletes the branch unless it moved since. It never merges a draft. It labels `needs-person`, and comments on, a pull request that changes the host's CI files, which the host's token cannot touch.\n\nSpecifications: criteria 6 to 8 of T9.62; BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; UC-F6-04 step 9 and flows A3 to A5, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md; templates in `conf/templates/<owner>/`, docs/specs/03-technical/repository-layout.md.\n\nBuild these as the rebase job is built: a part per host beside `rebase.yml`, and a renderer class like `ProjectJobRender` of `pipeline/project/project.py`. Hosts differ only by their templates, with no branch on a host's name.\n\n- GitHub: `gh pr merge --squash --match-head-commit <sha> --delete-branch` in a job with `needs:` set to the other jobs, and the `pull_request` trigger of `ci.yml` widened to `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.\n- GitLab: merge when the pipeline succeeds, through the API.\n- Bitbucket: the merge API in a step after the others.\n\nTemplate values come only from the interface. No file content is logged. The tests of K06 and the existing tests of `tests/module/setup/generation/pipeline/` must pass.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`:\n\n```python\nclass AutomergeJobRender:\n    AUTOMERGE_PART: ClassVar[str] = \"automerge.yml\"\n    PULL_PART: ClassVar[str] = \"pull.yml\"\n    DEFAULT_LABEL: ClassVar[str] = \"automerge\"\n    PERSON_LABEL: ClassVar[str] = \"needs-person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def jobs(self, config: HarnessConfig, parts: Path, needs: List[str]) -> List[str]\n```\n\n- `jobs` gives the filled `pull.yml`, then the filled `automerge.yml`, of the folder `parts`. Each is filled only when its part exists, through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), with its trailing line feeds removed.\n- The values are `main-branch`, `development-branch`, `automerge-label` (`config.git.automerge_label`, or `DEFAULT_LABEL` when it is `None`), `person-label` (`PERSON_LABEL`) and `needs` (`json.dumps(needs)`).\n\n`PipelineRender.render` (`src/hscaffold/module/setup/generation/pipeline/render.py`) appends `AutomergeJobRender().jobs(config, parts, self._job_ids(jobs))` to the jobs after the project jobs and before the rebase job. Its public methods keep their signatures: `paths(config) -> List[str]`, `render(config) -> List[RawFile]` and `rebase_lack(config) -> Optional[Degradation]`.\n\nThe templates are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml`, for `github`, `gitlab` and `bitbucket`. The GitHub `pipeline/ci.yml` `pull_request` trigger lists the types `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.\n\n`HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "done_when": "`uv run pytest tests/module/setup/generation/pipeline -n 2` passes. `uv run mypy src/hscaffold/module/setup/generation/pipeline`, `uv run ruff check src/hscaffold/module/setup/generation/pipeline` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`:\n\n```python\nclass AutomergeJobRender:\n    AUTOMERGE_PART: ClassVar[str] = \"automerge.yml\"\n    PULL_PART: ClassVar[str] = \"pull.yml\"\n    DEFAULT_LABEL: ClassVar[str] = \"automerge\"\n    PERSON_LABEL: ClassVar[str] = \"needs-person\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def jobs(self, config: HarnessConfig, parts: Path, needs: List[str]) -> List[str]\n```\n\n- `jobs` gives the filled `pull.yml`, then the filled `automerge.yml`, of the folder `parts`. Each is filled only when its part exists, through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), with its trailing line feeds removed.\n- The values are `main-branch`, `development-branch`, `automerge-label` (`config.git.automerge_label`, or `DEFAULT_LABEL` when it is `None`), `person-label` (`PERSON_LABEL`) and `needs` (`json.dumps(needs)`).\n\n`PipelineRender.render` (`src/hscaffold/module/setup/generation/pipeline/render.py`) appends `AutomergeJobRender().jobs(config, parts, self._job_ids(jobs))` to the jobs after the project jobs and before the rebase job. Its public methods keep their signatures: `paths(config) -> List[str]`, `render(config) -> List[RawFile]` and `rebase_lack(config) -> Optional[Degradation]`.\n\nThe templates are `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml`, for `github`, `gitlab` and `bitbucket`. The GitHub `pipeline/ci.yml` `pull_request` trigger lists the types `opened`, `synchronize`, `reopened`, `labeled`, `edited` and `ready_for_review`.\n\n`HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "The role guard refuses removing the maintainer approval label",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/role/role.py"
    ],
    "brief": "Make `GuardRoleHook` refuse, in CI mode and for any role, a command that removes the `needs-maintainer-approval` label from a pull request or an issue. The refusal names the role, the label and REQ-T08-04 (parity rows `TKT-31` and `.claude/hooks/guard_role.py`; REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md). Read the words through the existing `ShellCommandReader`, `_positionals` and `VALUED_OPTIONS`, so that `gh -R o/r pr edit` is read too. Never log a command's text: log only the role and the label. Keep the local mode unchanged. The existing tests and the tests of K07 must pass.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/guard/role/role.py`, `class GuardRoleHook(GuardHook)`, gains these members and keeps the others: `ROLE_SETTING`, `DENIED_COMMANDS`, `RULE_ROLES` and `RULE_DENIED`, and `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`.\n\n```python\nPROTECTED_LABELS: ClassVar[Tuple[str, ...]] = (\"needs-maintainer-approval\",)\nLABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"gh\", \"pr\"), (\"gh\", \"issue\"))\ndef _label_removal(self, commands: List[List[str]]) -> Optional[str]\n```\n\n- `_label_removal` gives the protected label that a simple command `gh [global options] pr|issue edit ... --remove-label <labels>` (or `--remove-label=<labels>`, the labels comma-separated) removes, else `None`.\n- In CI mode, `decide` refuses such a command (`HookVerdict.REFUSE`) under `RULE_DENIED` (`REQ-T08-04`). The message is `\"The role {role} cannot remove the label {label} with the tool {tool}.\"` and the allowed way is `\"A person removes it.\"`. The command is judged after the denied commands and before the role's prefixes.\n- Local mode is unchanged.",
    "done_when": "`uv run pytest tests/module/rule/hook/guard/role -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/guard/role`, `uv run ruff check src/hscaffold/module/rule/hook/guard/role` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "`src/hscaffold/module/rule/hook/guard/role/role.py`, `class GuardRoleHook(GuardHook)`, gains these members and keeps the others: `ROLE_SETTING`, `DENIED_COMMANDS`, `RULE_ROLES` and `RULE_DENIED`, and `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`.\n\n```python\nPROTECTED_LABELS: ClassVar[Tuple[str, ...]] = (\"needs-maintainer-approval\",)\nLABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"gh\", \"pr\"), (\"gh\", \"issue\"))\ndef _label_removal(self, commands: List[List[str]]) -> Optional[str]\n```\n\n- `_label_removal` gives the protected label that a simple command `gh [global options] pr|issue edit ... --remove-label <labels>` (or `--remove-label=<labels>`, the labels comma-separated) removes, else `None`.\n- In CI mode, `decide` refuses such a command (`HookVerdict.REFUSE`) under `RULE_DENIED` (`REQ-T08-04`). The message is `\"The role {role} cannot remove the label {label} with the tool {tool}.\"` and the allowed way is `\"A person removes it.\"`. The command is judged after the denied commands and before the role's prefixes.\n- Local mode is unchanged.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "The settings_file field of AgentRequest",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/model/extension/adapter/ai/run/request/request.py",
      "src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py"
    ],
    "brief": "Add the field `settings_file` to `AgentRequest`. It carries the settings file an AI tool is started with, so that an agent in CI is started with the CI settings file and a local session never loads it (criterion 9 of T9.62; REQ-T13-05 criterion 1, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md). Follow AGENT.md, Pydantic models: a `Field(description=...)`, a `validate_settings_file` with `mode=\"before\"`, and a `bool` refused. Add the field exception to the model's grouped exceptions file, sorted by name after its base, and to the sorted `__all__`. Update the `Attributes:` of the class docstring. The model never logs. Only the `AgentRequest` part of the interface is this task's. The tests of `tests/model/extension/adapter/ai/run/request/test_request.py` written by K08 must pass.\n\nInterface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "done_when": "`uv run pytest tests/model/extension/adapter/ai/run/request -n 2` passes. `uv run mypy src/hscaffold/model/extension/adapter/ai/run/request`, `uv run ruff check src/hscaffold/model/extension/adapter/ai/run/request` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "`src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "The report of an AI tool with no CI settings file",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/agent/__init__.py",
      "src/hscaffold/module/setup/generation/pipeline/agent/agent.py"
    ],
    "brief": "Create `CiSettingsReport`, which reports, as a `Degradation`, each configured AI tool that has no settings file for CI. It says whether the role's limits are passed on the command line instead (criterion 12 of T9.62; REQ-T13-05 criterion 4, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md; REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md). Find the adapters through `AdapterLookup`, and read each one's templates and `CAPABILITIES`, with `FileKind` and `AdapterCapability` from their enums modules. Change no adapter. Log the lack at `WARNING`, naming the tool only. Only the `CiSettingsReport` part of the interface is this task's. The tests of `tests/module/setup/generation/pipeline/agent/test_agent.py` written by K08 must pass.\n\nInterface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "done_when": "`uv run pytest tests/module/setup/generation/pipeline/agent -n 2` passes. `uv run mypy src/hscaffold/module/setup/generation/pipeline/agent`, `uv run ruff check src/hscaffold/module/setup/generation/pipeline/agent` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "`src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The failure classifier and the owners reader",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/check/failure/__init__.py",
      "src/hscaffold/module/rule/hook/check/failure/failure.py",
      "src/hscaffold/module/rule/hook/check/failure/owner/__init__.py",
      "src/hscaffold/module/rule/hook/check/failure/owner/owner.py"
    ],
    "brief": "Create `FailureClassifier` and `FailureOwnersReader`, as the interface states. Together they tell whether a failed hand-back check belongs to the worker or to another task or open ticket (criterion 8 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Carry over the path patterns and the holder rule of the bootstrap's `.claude/scripts/bootstrap_harness/hooks/touched/failure_classifier.py` (`MYPY_ERROR`, `PYTEST_FAILED`, `CONVENTION_LOCATION`, `NAMED_PATH`, `_holder`). Patterns are `ClassVar`s. Read the plan as `GuardOwnershipHook` of `src/hscaffold/module/rule/hook/guard/ownership/ownership.py` does, and do not change that file. Follow AGENT.md: banners, docstrings, logging at each level, and no output text or path logged. The layers are `module`, `engine` and `model` only. The tests of K02 must pass unchanged.\n\nInterface (the tests and the code meet on it): Module `src/hscaffold/module/rule/hook/check/failure/failure.py`:\n\n```python\nclass FailureClassifier:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def named_paths(self, output: str) -> List[str]\n        # Sorted, unique POSIX paths a failed check's output names:\n        # mypy and ruff '<path>:<line>:' lines, pytest 'FAILED <path>::...' and 'ERROR <path>' lines, and the\n        # quoted 'src/...' or 'tests/...' paths of the 'E ' lines of a failure located in tests/convention/.\n    def holder(self, path: str, owners: FailureOwners) -> Optional[str]\n        # None when the path is in owners.own, or is a folder holding a file of owners.own, or nobody holds it;\n        # 'another task' when it is in owners.other_files; the ticket of owners.open_tickets whose file or folder\n        # is the path or holds it.\n    def others_only(self, output: str, owners: FailureOwners) -> Optional[str]\n        # The note '<path> (<holder>), ...: left to the done check.' when the output names at least one path\n        # and every one has a holder; None otherwise, so that the failure blocks.\n```\n\nModule `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`:\n\n```python\nclass FailureOwnersReader:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, top: Path) -> Optional[FailureOwners]\n        # top is a worker worktree '<parent>/.<checkout><WorktreeFolder.SUFFIX>/<ticket>-<task>'\n        # (hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder.SUFFIX), and the checkout is\n        # '<parent>/<checkout>'. The plan is read with\n        # hscaffold.module.ticket.plan.document.document.TicketPlanFile(checkout / 'docs' / 'tickets' / ticket),\n        # as GuardOwnershipHook does: own = the task's files, other_files = the other tasks' files (sorted),\n        # open_tickets = hscaffold.module.ticket.plan.fact.fact.PlannerFacts(checkout, checkout / 'docs' / 'tickets').held(ticket).\n        # None, logged at WARNING, when top is no worker worktree or the plan cannot be read\n        # (SETicketPlanUnreadable of hscaffold.module.ticket.exception, SEGraphError of\n        # hscaffold.engine.orchestrator.run.graph.exception). It never raises.\n```\n\n`FailureOwners` is `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`, with fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`. `TicketHolding` has fields `ticket: str` and `files: List[str]`.",
    "done_when": "`uv run pytest tests/module/rule/hook/check/failure -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/check/failure`, `uv run ruff check src/hscaffold/module/rule/hook/check/failure` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `src/hscaffold/module/rule/hook/check/failure/failure.py`:\n\n```python\nclass FailureClassifier:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def named_paths(self, output: str) -> List[str]\n        # Sorted, unique POSIX paths a failed check's output names:\n        # mypy and ruff '<path>:<line>:' lines, pytest 'FAILED <path>::...' and 'ERROR <path>' lines, and the\n        # quoted 'src/...' or 'tests/...' paths of the 'E ' lines of a failure located in tests/convention/.\n    def holder(self, path: str, owners: FailureOwners) -> Optional[str]\n        # None when the path is in owners.own, or is a folder holding a file of owners.own, or nobody holds it;\n        # 'another task' when it is in owners.other_files; the ticket of owners.open_tickets whose file or folder\n        # is the path or holds it.\n    def others_only(self, output: str, owners: FailureOwners) -> Optional[str]\n        # The note '<path> (<holder>), ...: left to the done check.' when the output names at least one path\n        # and every one has a holder; None otherwise, so that the failure blocks.\n```\n\nModule `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`:\n\n```python\nclass FailureOwnersReader:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, top: Path) -> Optional[FailureOwners]\n        # top is a worker worktree '<parent>/.<checkout><WorktreeFolder.SUFFIX>/<ticket>-<task>'\n        # (hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder.SUFFIX), and the checkout is\n        # '<parent>/<checkout>'. The plan is read with\n        # hscaffold.module.ticket.plan.document.document.TicketPlanFile(checkout / 'docs' / 'tickets' / ticket),\n        # as GuardOwnershipHook does: own = the task's files, other_files = the other tasks' files (sorted),\n        # open_tickets = hscaffold.module.ticket.plan.fact.fact.PlannerFacts(checkout, checkout / 'docs' / 'tickets').held(ticket).\n        # None, logged at WARNING, when top is no worker worktree or the plan cannot be read\n        # (SETicketPlanUnreadable of hscaffold.module.ticket.exception, SEGraphError of\n        # hscaffold.engine.orchestrator.run.graph.exception). It never raises.\n```\n\n`FailureOwners` is `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`, with fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`. `TicketHolding` has fields `ticket: str` and `files: List[str]`.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The git-hook and ticket setup commands",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/command/rule/git/__init__.py",
      "src/hscaffold/command/rule/git/git.py",
      "src/hscaffold/command/hscaffold.py",
      "src/hscaffold/command/ticket/ticket.py"
    ],
    "brief": "Add `hscaffold git-hook <name>`, the entry the generated Git hooks call, and `hscaffold ticket setup`, which turns on the Git hooks of a clone. Specifications: BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md; parity row `tickets-setup`.\n\n`src/hscaffold/command/rule/` already holds 5 Python files, so the new command goes in the sub-folder `command/rule/git/`. Build it like `HookCommand` of `src/hscaffold/command/rule/hook.py`, and register it in `src/hscaffold/command/hscaffold.py` as the existing commands are. Add `setup` to the ticket command of `src/hscaffold/command/ticket/ticket.py`, beside its other sub-commands. Follow AGENT.md, \"Reversed\": Typer only in `command/`, and a command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls `GitHookFlow`.\n\n**`src/hscaffold/command/ticket/ticket.py` is held by the open ticket T9.54.** This task waits until T9.54 is merged, then edits the merged file. The tests of K05 must pass unchanged.\n\nInterface (the tests and the code meet on it): - `src/hscaffold/command/rule/git/git.py`: `class GitHookCommand`, built like `HookCommand` of `src/hscaffold/command/rule/hook.py`, with no logic. `hscaffold git-hook NAME` exits with the code of `GitHookFlow().answer(NAME)`.\n- `src/hscaffold/command/hscaffold.py` registers `git-hook`.\n- `src/hscaffold/command/ticket/ticket.py`: the ticket command gains `hscaffold ticket setup`, which exits with the code of `GitHookFlow().setup()`.\n\n`GitHookFlow` is `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name\n    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS\n```\n\n`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.",
    "done_when": "`uv run pytest tests/command/rule/git tests/command/ticket/ticket -n 2` passes. `uv run mypy src/hscaffold/command`, `uv run ruff check src/hscaffold/command` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "- `src/hscaffold/command/rule/git/git.py`: `class GitHookCommand`, built like `HookCommand` of `src/hscaffold/command/rule/hook.py`, with no logic. `hscaffold git-hook NAME` exits with the code of `GitHookFlow().answer(NAME)`.\n- `src/hscaffold/command/hscaffold.py` registers `git-hook`.\n- `src/hscaffold/command/ticket/ticket.py`: the ticket command gains `hscaffold ticket setup`, which exits with the code of `GitHookFlow().setup()`.\n\n`GitHookFlow` is `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow`:\n\n```python\nclass GitHookFlow:\n    def __init__(self, root: Optional[Path] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None  # root defaults to Path.cwd(), the streams to sys.stdin, sys.stdout and sys.stderr\n    def answer(self, name: str) -> ExitCode  # 'pre-commit' or 'pre-push' (the push lines read from source); SUCCESS on ALLOW or REPORT, USAGE on REFUSE or an unknown name\n    def setup(self) -> ExitCode  # writes .githooks/pre-commit and .githooks/pre-push, sets core.hooksPath to .githooks, prints the paths, SUCCESS\n```\n\n`ExitCode` is `hscaffold.core.exception.enums.ExitCode`.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "Claude Code starts with the CI settings file when asked",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/claude.py"
    ],
    "brief": "Make `ClaudeCodeAdapter._headless_command` pass `--settings <file>` when the request carries a `settings_file`, so that an agent in CI is started as `claude --settings .claude/ci/settings.json`. The CI file sits apart from `.claude/settings.json`, so a local session never loads it (criterion 9 of T9.62; REQ-T13-05 criterion 1, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md). Do not change `src/hscaffold/extension/adapter/ai/tool.py`, which the open ticket T9.39 holds. Log the count of arguments, never their text. Only the Claude Code part of the interface is this task's. The tests of `tests/extension/adapter/ai/claude/claude/test_headless.py` written by K08, and every other test of `tests/extension/adapter/ai/claude/`, must pass.\n\nInterface (the tests and the code meet on it): `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/claude -n 2` passes. `uv run mypy src/hscaffold/extension/adapter/ai/claude`, `uv run ruff check src/hscaffold/extension/adapter/ai/claude` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "`src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `class AgentRequest(BaseModel)`, gains:\n\n```python\nsettings_file: Optional[str] = Field(default=None, description=\"The settings file the tool is started with, the CI one in CI, or None for the tool's own.\")\n\n@field_validator(\"settings_file\", mode=\"before\")\ndef validate_settings_file(cls, value: JsonValue) -> Optional[str]  # None stays None; a string is stripped and an empty one refused; anything else (a bool included) refused\n```\n\nIt raises `SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException)`, which is added to `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py` and re-exported in the sorted `__all__` of that `exception/__init__.py`.\n\n`src/hscaffold/extension/adapter/ai/claude/claude.py`: `ClaudeCodeAdapter._headless_command(executable, request, model) -> HeadlessCommand` adds `[\"--settings\", request.settings_file]` after the turn arguments when `request.settings_file` is set, and nothing otherwise.\n\nModule `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`:\n\n```python\nclass CiSettingsReport:\n    OPERATION: ClassVar[str] = \"ci-settings\"\n    def __init__(self, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n    def lacks(self, config: HarnessConfig) -> List[Degradation]\n```\n\n- `lacks` gives one `Degradation` per AI tool of `config`: each adapter of `lookup.ai_tools(config, scope, None)` for each `scope` of `lookup.scopes(config, None)`, each id once, whose `templates()` hold no template of `FileKind.CI`.\n- Each has `operation=OPERATION`, `reason=\"The AI tool <DISPLAY_NAME> has no settings file for CI.\"`, and `instead=\"The role's tools are passed with the allowed tools of its headless command.\"` when `AdapterCapability.HEADLESS` is in the adapter's `CAPABILITIES`, else `\"No agent of this tool is started in CI.\"`.\n\nTypes: `Degradation` is `hscaffold.model.extension.adapter.git.degradation.degradation.Degradation`, `AdapterLookup` is `hscaffold.extension.adapter.lookup.lookup.AdapterLookup`, and `HarnessConfig` is `hscaffold.model.core.config.harness.config.config.HarnessConfig`.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The hand-back check lets a worker go for others' failures",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/check/check.py"
    ],
    "brief": "Change `CheckTouchedHook` so that a failed check whose output names only files of the ticket's other tasks or of other open tickets is left to the done check, and the worker is let go. A failure the worker owns still goes back to it, at most `fix_rounds` times (criteria 1 and 2 of T9.62; criteria 8 and 5 of UC-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md; NFR-PERF-05, docs/specs/05-non-functional/performance.md). Judge each failure on the full output inside `_run` or `_run_all`, before `_tail` cuts it. Never log the output or a path. Keep the class under AGENT.md's File shape, with async methods after sync ones in each banner. The existing tests of `tests/module/rule/hook/check/` and the tests of K03 must pass unchanged.\n\nInterface (the tests and the code meet on it): `src/hscaffold/module/rule/hook/check/check.py`, `class CheckTouchedHook(Hook)`, changes as follows. The existing members keep their signatures: `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`, `round_count`, `advance_round`, `reset_rounds`, `worktree` and `changed_paths`.\n\n```python\nOTHERS_NOTE: ClassVar[str] = \"{name} failed only on files of others, left to the done check: {note}\"\n\ndef __init__(\n    self,\n    sets: Optional[List[HookSet]] = None,\n    git: Optional[GitProcess] = None,\n    slot: Optional[HeavySlot] = None,\n    hand_back_wait_s: Optional[int] = None,\n    owners: Optional[FailureOwners] = None,\n    logger: Optional[Logger] = None,\n) -> None\n```\n\n- `owners` (`Optional[FailureOwners]`, `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`) holds who owns the files. When it is `None` at a decision, `FailureOwnersReader().read(top)` (`hscaffold.module.rule.hook.check.failure.owner.owner`) gives it. A `None` from the reader keeps every failure blocking.\n- A failed check is judged on its full output, before the tail is kept. When `FailureClassifier().others_only(output, owners)` (`hscaffold.module.rule.hook.check.failure.failure`) gives a note, the failure becomes the note `OTHERS_NOTE.format(name=check.name, note=note)`. It is no failure: it advances no round, and the verdict is `HookVerdict.ALLOW` when no other failure is left.\n- Unchanged: a failure the worker owns gives `HookVerdict.REPORT` with `FIX_MESSAGE` while rounds are left, and `HookVerdict.ALLOW` after `settings.fix_rounds` rounds.\n\n`FailureOwners` has fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`, where `TicketHolding(ticket: str, files: List[str])` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`.",
    "done_when": "`uv run pytest tests/module/rule/hook/check -n 2` passes. `uv run mypy src/hscaffold/module/rule/hook/check`, `uv run ruff check src/hscaffold/module/rule/hook/check` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "`src/hscaffold/module/rule/hook/check/check.py`, `class CheckTouchedHook(Hook)`, changes as follows. The existing members keep their signatures: `decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision`, `round_count`, `advance_round`, `reset_rounds`, `worktree` and `changed_paths`.\n\n```python\nOTHERS_NOTE: ClassVar[str] = \"{name} failed only on files of others, left to the done check: {note}\"\n\ndef __init__(\n    self,\n    sets: Optional[List[HookSet]] = None,\n    git: Optional[GitProcess] = None,\n    slot: Optional[HeavySlot] = None,\n    hand_back_wait_s: Optional[int] = None,\n    owners: Optional[FailureOwners] = None,\n    logger: Optional[Logger] = None,\n) -> None\n```\n\n- `owners` (`Optional[FailureOwners]`, `hscaffold.model.module.rule.hook.owner.owner.FailureOwners`) holds who owns the files. When it is `None` at a decision, `FailureOwnersReader().read(top)` (`hscaffold.module.rule.hook.check.failure.owner.owner`) gives it. A `None` from the reader keeps every failure blocking.\n- A failed check is judged on its full output, before the tail is kept. When `FailureClassifier().others_only(output, owners)` (`hscaffold.module.rule.hook.check.failure.failure`) gives a note, the failure becomes the note `OTHERS_NOTE.format(name=check.name, note=note)`. It is no failure: it advances no round, and the verdict is `HookVerdict.ALLOW` when no other failure is left.\n- Unchanged: a failure the worker owns gives `HookVerdict.REPORT` with `FIX_MESSAGE` while rounds are left, and `HookVerdict.ALLOW` after `settings.fix_rounds` rounds.\n\n`FailureOwners` has fields `own: List[str]`, `other_files: List[str]` and `open_tickets: List[TicketHolding]`, where `TicketHolding(ticket: str, files: List[str])` is `hscaffold.model.module.ticket.plan.holding.holding.TicketHolding`.",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "READMEs of the Claude Code adapter, the commands and the configuration",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13",
      "K14",
      "K17"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/command/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update three READMEs in the shape of the `readme` skill (`.claude/skills/readme/`), with prose and an updated Mermaid diagram (TKT-29). Draw no graph and touch no `.graphify/` folder.\n\n- `src/hscaffold/extension/adapter/ai/claude/README.md`: the headless command adding `--settings <file>` when the request carries a `settings_file`, and the CI settings file a local session never loads (REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md).\n- `src/hscaffold/command/README.md`: the new `hscaffold git-hook <name>` (`command/rule/git/git.py`) and `hscaffold ticket setup` (BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).\n- `src/hscaffold/conf/README.md`: the new templates `templates/rule/hook/pre-commit.txt` and `pre-push.txt`, and `templates/adapter/git/<host>/pipeline/pull.yml` and `automerge.yml` (docs/specs/03-technical/repository-layout.md).\n\nT9.54 (#659) and T9.39 (#655) are merged into develop, so `src/hscaffold/command/README.md` and `src/hscaffold/conf/README.md` are this task's own: edit them as they stand in the ticket's tree. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K20",
    "title": "Turn the parity rows to carried",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K19",
      "K23"
    ],
    "files": [
      "docs/technical/parity.md"
    ],
    "brief": "In `docs/technical/parity.md`, move the six rows of this ticket from `failing` to `carried`: `TKT-28`, `TKT-31`, `tickets-setup`, `.claude/hooks/guard_role.py`, `.claude/scripts/github/gitflow.py` and `.claude/scripts/github/tidy_staged.py`. Each row names its engine feature: `AutomergeJobRender`, `GuardRoleHook`, `GitHookFlow`, `GitHookFlow`, `GitPushHook` or `GitCommitHook`, and `GitCommitHook`. Remove their lines from the list of failing rows below the table (criterion 13 of T9.62; REQ-T06-19, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md; D63, docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md). Name each feature by its full module path, as the carried rows do. A row naming several tests is carried only when none of its tests is still `xfail`. Keep `TKT-31` and `.claude/hooks/guard_role.py` `failing` if `TestRoleParity` still holds an `xfail` test of theirs, and record it in the result. T9.54 (#659) is merged into develop, so `docs/technical/parity.md` is this task's own: edit it as it stands in the ticket's tree. British English, no em dash.",
    "done_when": "`uv run pytest tests/e2e/parity -n 2` passes: the parity tests of K19 pass on the code of K11 to K15, and the parity check finds no row whose state disagrees with its tests.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "READMEs of the rule hooks, the hook models and the setup module",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12",
      "K14",
      "K15",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/module/setup/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code this ticket changes, in the shape of the `readme` skill (`.claude/skills/readme/`): sections in order, prose on how it works, and an updated Mermaid diagram (TKT-29). Draw no graphify graph and touch no `.graphify/` folder.\n\n- `src/hscaffold/module/rule/README.md`: the hand-back check sending back only the worker's own failures, with `FailureClassifier` and `FailureOwnersReader` (UC-F7-04 criterion 8, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md). Also the Git hooks package `hook/git/` (`GitHook`, `GitCommitHook`, `GitPushHook`, `GitHookSetup`, `GitHookFlow`), its shims and `HSCAFFOLD_GITFLOW_BYPASS` (BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; NFR-PLAT-06, docs/specs/05-non-functional/platforms.md), and guard-role's refusal of removing `needs-maintainer-approval` (REQ-T13-05, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md).\n- `src/hscaffold/model/module/rule/README.md`: the `FailureOwners` model and its exceptions.\n- `src/hscaffold/module/setup/README.md`: `AutomergeJobRender` with its `pull.yml` and `automerge.yml` parts per host (UC-F6-04, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), and `CiSettingsReport`.\n\nThe container READMEs above them (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) are not this task's. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K23",
    "title": "The pre-commit hook formats the staged Python files of a project",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/git/commit/commit.py",
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/extension/pack/python/README.md",
      "tests/extension/pack/python/hook/test_set.py"
    ],
    "brief": "`tests/e2e/parity/git/test_flow.py::TestGitFlowParity::test_the_staged_python_files_are_formatted_at_commit` (K19) fails: in the parity project of `tests/e2e/parity/git/conftest.py` (a `harness.yaml` with `languages: [python]`, the hooks turned on by `GitHookFlow.setup()`), `git commit` succeeds but the staged `untidy.py` stays unformatted (`value=  {  'a':1 }`). The parity row of `.claude/scripts/github/tidy_staged.py` (REQ-T06-19, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md; BR-F7-03 for a missing formatter being a note) says staged Python files are formatted and staged again at commit. Find why `GitCommitHook` (K12) formats nothing there: the hook sets `HookSetFile().installed()` returns in that project, the formatter's `pattern`, or the Python pack's formatter command `uv run ruff format {file}` failing in a folder that is not a uv project. Fix it in the engine so the test passes as written; never change the test. Keep a partly staged file unformatted with its note, and a missing formatter a note, never a refusal. A file you need outside your own goes in `blocked_by` (TKT-19).\n\nInterface: `hscaffold.module.rule.hook.git.commit.commit.GitCommitHook` keeps K12's interface unchanged: `GitCommitHook(root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None)`, `async judge() -> HookDecision` (verdict `HookVerdict.ALLOW` with the notes of the files not formatted, or a refusal naming BR-F6-01 on a long-lived branch). No new public name or exception.",
    "done_when": "`uv run pytest tests/e2e/parity/git/test_flow.py -n 2` and `uv run pytest tests/module/rule/hook/git -n 2` pass.",
    "interface": "`hscaffold.module.rule.hook.git.commit.commit.GitCommitHook` keeps K12's interface unchanged: `GitCommitHook(root: Path, environment: Optional[Mapping[str, str]] = None, git: Optional[GitProcess] = None, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None)`, `async judge() -> HookDecision` (verdict `HookVerdict.ALLOW` with the notes of the files not formatted, or a refusal naming BR-F6-01 on a long-lived branch). No new public name or exception.",
    "wave": 5
  },
  {
    "id": "K24",
    "title": "The manual pages of the git-hook and ticket setup commands",
    "agent": "doc-writer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "docs/manual/f05-tickets.md",
      "docs/manual/f07-rules-and-enforcement.md"
    ],
    "brief": "K13 added `hscaffold git-hook` and `hscaffold ticket setup`, and the manual guard tests now fail: `tests/layout/documentation/manual/run/test_run.py` (the transcript of `hscaffold ticket --help` in `docs/manual/f05-tickets.md` no longer matches the command) and `tests/layout/documentation/manual/help/test_coverage.py` (no manual page holds `hscaffold git-hook` nor `hscaffold ticket setup`). Never change either test. In `docs/manual/f05-tickets.md`: add `setup` to the `hscaffold ticket --help` block after the `status` line, with the same indent and the help text the command prints; change every \"eight commands\" of the ticket group to \"nine commands\" and add `setup` to the list of line 9; add a short section for `hscaffold ticket setup` with a `console` block of `$ hscaffold ticket setup --help` and its real output. In `docs/manual/f07-rules-and-enforcement.md`: add a section beside \"Run the hooks\" for `hscaffold git-hook`, the entry the generated Git hooks call, with a `console` block of `$ hscaffold git-hook --help` and its real output. Copy every output from the command itself, run as the run test runs it (`COLUMNS=80`), never from memory. Specifications: BR-F6-01, docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md; REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md. British English, no em dash.",
    "done_when": "`uv run pytest tests/layout/documentation/manual -n 2` passes, and the two pages hold `hscaffold ticket setup` and `hscaffold git-hook` with their real `--help` output.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
