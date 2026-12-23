# 🎫 T6.06: Release with its changelog and notes

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
- [🔀 FL-F6-02 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md)
- [📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
- [🗃️ E-F6-03 Release](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [🐙 GitHub adapter](../../technical/adapters/github.md#operations-reserved-to-a-person)
- [🦊 GitLab adapter](../../technical/adapters/gitlab.md#ci-pipeline)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
- [📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
<!-- /ticket:specs -->

## 📑 Summary

T6.06 builds `hscaffold release [<version>] [--dry-run]` in 13 tasks. There are 6 test-writer tasks in wave 1, then 6 implementer tasks and 1 doc-writer task. K04 uses K02's sample repository through its pinned interface, so both are written in wave 1.

**Models.** The Pydantic models of the release record (E-F6-03), its changes and its suite results go in `src/hscaffold/model/module/board/release/` (K01, K07).

**Module.** The release module goes in `src/hscaffold/module/board/release/`:
- the errors, the version choice and the Git history (K02, K08);
- the local run of the suites, the JUnit reader and the writer of `CHANGELOG.md`, `RELEASE_NOTES.md`, `TEST_REPORT.md` and the raw reports (K03, K09);
- the `ReleaseFlow` itself (K04, K10). It refuses an agent and refuses a version at or below a tag. It writes locally for plain Git, or for a host without workflows. Otherwise it checks the credential and the pushed development branch, asks the person, starts the host workflow and follows it.

**Host workflows.** The release job of each host is a part, `pipeline/release.yml`, that `PipelineRender` puts into the host's single pipeline file. That file is already managed and installed by `init` and `upgrade` (K05, K11).

**Command.** `ReleaseCommand` sits in `command/board/` and `BoardCommand.register` adds it to the root application (K06, K12). This leaves `command/hscaffold.py` alone, since T7.01 holds it.

**Docs.** K13 updates the READMEs and graphs of the folders whose code changes, and the GitHub and GitLab adapter pages.

**The ticket must wait for T3.37 and T7.01.** K13 must own `src/hscaffold/command/README.md` and its `.graphify/`, which both of those open tickets hold. That folder has code of its own, so it is not a container, and the README rule (TKT-29) needs one task to own them.

**Paths that differ from TICKET.md.** The templates sit in `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/`, not `extension/adapter/git/<host>/templates/releases/`. The command file is `command/board/release.py`, not `command/release.py`. Both choices are recorded as assumptions.

## 🧐 Assumptions

- The options `--yes`, `--follow` and the keys `release.first-version`, `release.notes-dir` and `release.groups` are Proposed in [UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md); the ticket builds only `hscaffold release [<version>]` and `--dry-run`, and takes the defaults the use case gives (`0.1.0` first, `docs/releases`).
- The roadmap row lists no prerequisite of the Git host adapters beyond the sprint before; the workflow templates follow the interface calls the adapter pages name, and no new call is added to the Git host interface.
- The hotfix flow (A4 of the use case) is Proposed and is not built here.
- The role check of [BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) belongs to T6.11, so the command here asks only the person's confirmation.
- The Bitbucket workflow follows [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) alone, as no design page of `docs/technical/adapters/` describes Bitbucket releases.
- The options `--yes`, `--follow` and the keys `release.first-version`, `release.notes-dir` and `release.groups` are Proposed in [UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md); the ticket builds only `hscaffold release [<version>]` and `--dry-run`, and takes the defaults the use case gives (`0.1.0` first, `docs/releases`).
- The roadmap row lists no prerequisite of the Git host adapters beyond the sprint before; the workflow templates follow the interface calls the adapter pages name, and no new call is added to the Git host interface.
- The hotfix flow (A4 of the use case) is Proposed and is not built here.
- The role check of [BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) belongs to T6.11, so the command here asks only the person's confirmation.
- The Bitbucket workflow follows [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) alone, as no design page of `docs/technical/adapters/` describes Bitbucket releases.
- The host workflow templates go in `src/hscaffold/conf/templates/adapter/git/<host>/pipeline/release.yml`, not in `src/hscaffold/extension/adapter/git/<host>/templates/releases/` as TICKET.md says. AGENT.md allows YAML only in `conf/` (data-placement), every folder name is one singular word (`releases` would fail folder-names), and T5.28 already moved the adapters' templates into `conf/templates/adapter/git/`.
- The release job is a part of each host's single pipeline file, which `PipelineRender` already renders as a managed file installed by `init` and `upgrade`, rather than a separate workflow file. Bitbucket has only `bitbucket-pipelines.yml` and GitLab only `.gitlab-ci.yml`, and this needs no change to the adapters' Python (held by T7.01) and no new call on the Git host interface (TICKET.md assumption 2). On GitHub the release is a `workflow_dispatch` of `ci.yml` with the input `version`; on GitLab a pipeline with the variable `version`; on Bitbucket the custom pipeline `release` (UC-F6-06 A3).
- The command class is `src/hscaffold/command/board/release.py`, not `src/hscaffold/command/release.py`. It is registered as the top-level `release` command by `BoardCommand.register`, which already receives the root application, because `src/hscaffold/command/hscaffold.py` is held by T7.01 and commands live in feature folders of `command/`.
- TKT-29 makes the plan own `src/hscaffold/command/README.md` and `src/hscaffold/command/.graphify/` (K13), which T3.37 and T7.01 hold, so the ticket waits for both of them under the start rule (TKT-16).
- No specification names the tool that writes the changelog, the notes and the reports on the host's runner. The release job runs the engine's own writer through a hidden option, `hscaffold release <version> --local`, which runs every suite locally and writes the files as with plain Git. It is the only addition to the command surface beyond `[<version>]` and `--dry-run`.
- With plain Git, and for a host whose adapter lacks the `workflows` capability (Bitbucket today, whose adapter starts no pipeline), the command writes the files in the working tree, commits and creates no branch, lists the pull request, merge, tag and publication as not done, and prints the Git commands a person types (UC-F6-06 A2, BR-F6-03).
- The suites of a local run are the CI steps of the language packs (`ci_steps`), one suite per pack and folder. Their raw report is a JUnit XML file the engine writes from the steps' exit codes and times, one testcase per step, because the packs' steps do not yet name a report file of their own.
- The kind that groups the changelog comes from the GitFlow prefix of the merged branch (`feature/`, `bugfix/`, `hotfix/`, `release/`, else `other`), read from the merge commits since the last tag. The `release.groups`, `release.first-version` and `release.notes-dir` keys are Proposed and not built, so `0.1.0` and `docs/releases` are class constants.
- An agent is detected by a non-empty `HSCAFFOLD_AGENT` variable, as `RuleAddition` does. An agent is refused with `SEReleaseReserved` (exit 1). A declined confirmation, a dry run, a host degradation and a time-out while following the run exit 0.
- `started_by` of the record stays empty, because the record of the approval and the role check belong to T6.11. A6 (a release already running), A4 (hotfix), `--yes` and `--follow` are not built, since the Git host interface has no call to list running workflows and those items are Proposed.
- The release credential is read in the host workflow from the secret `RELEASE_TOKEN`. No specification names it; REQ-T08-05's per-adapter documentation is where a person learns to create it.
- The `WorkflowRun` model holds no jobs, so the command reports the run's state and address rather than one line per job.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K11](#k11) | 2 of 2 |
| 3 | [K08](#k08) | 1 of 1 |
| 4 | [K09](#k09) | 1 of 1 |
| 5 | [K10](#k10) | 1 of 1 |
| 6 | [K12](#k12) | 1 of 1 |
| 7 | [K13](#k13) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the release models (enums, change, suite result, record) | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the release errors, the version choice and the Git history | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests of the local suite run, the JUnit reports and the release documents | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of the release flow: local, host, and refusals | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests of the release job in each host's rendered pipeline | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests of the release command line | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K07](#k07) Release models: enums, change, suite result, record | 🐍 implementer | [K01](#k01) | [K08](#k08), [K09](#k09), [K13](#k13) |
| 2 | [K11](#k11) Release job templates of each host and their rendering into the pipeline | 🐍 implementer | [K05](#k05) | [K13](#k13) |
| 3 | [K08](#k08) Release errors, version choice and Git history | 🐍 implementer | [K02](#k02), [K07](#k07) | [K09](#k09), [K10](#k10), [K13](#k13) |
| 4 | [K09](#k09) Local suite run, JUnit reports and the release documents | 🐍 implementer | [K03](#k03), [K07](#k07), [K08](#k08) | [K10](#k10), [K13](#k13) |
| 5 | [K10](#k10) The release flow | 🐍 implementer | [K04](#k04), [K08](#k08), [K09](#k09) | [K12](#k12), [K13](#k13) |
| 6 | [K12](#k12) The hscaffold release command | 🐍 implementer | [K06](#k06), [K10](#k10) | [K13](#k13) |
| 7 | [K13](#k13) READMEs, graphs and adapter pages for the release | 📝 doc-writer | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the release models (enums, change, suite result, record)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the release errors, the version choice and the Git history"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the local suite run, the JUnit reports and the release documents"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the release flow: local, host, and refusals"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the release job in each host's rendered pipeline"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the release command line"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Release models: enums, change, suite result, record"]:::implementer
    K11["K11 · 🐍 implementer<br/>Release job templates of each host and their rendering into the pipeline"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Release errors, version choice and Git history"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Local suite run, JUnit reports and the release documents"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The release flow"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The hscaffold release command"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>READMEs, graphs and adapter pages for the release"]:::doc_writer
  end
  K01 --> K07
  K05 --> K11
  K02 --> K08
  K07 --> K08
  K03 --> K09
  K07 --> K09
  K08 --> K09
  K04 --> K10
  K08 --> K10
  K09 --> K10
  K06 --> K12
  K10 --> K12
  K07 --> K13
  K08 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the release models (enums, change, suite result, record)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/release/test_enums.py`
- `tests/model/module/board/release/change/test_change.py`
- `tests/model/module/board/release/suite/test_suite.py`
- `tests/model/module/board/release/record/test_record.py`

**Done when:** `uv run pytest tests/model/module/board/release -n 2` is collected and fails only because the modules do not exist yet. `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests of the Pydantic models of a release, before the code. They apply the record of [E-F6-03 Release](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md) (fields, lifecycle states, the verdict `passed` only when every suite passed, the tag `v<version>` and the branch `release/<version>`) and [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md). The layout follows [the repository layout](docs/specs/03-technical/repository-layout.md) and AGENT.md (Tests, Pydantic models).

Files:
- `test_enums.py` holds one `TestEnums` class. It checks the members and values of `ChangeKind`, `ReleaseOutcome` and `ReleaseState`, and that every value is kebab-case.
- `change/test_change.py` holds `TestReleaseChange`.
- `suite/test_suite.py` holds `TestSuiteResult`.
- `record/test_record.py` holds `TestReleaseRecord`.

Each model class has the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised: bool where a number is expected, negative counts, empty strings, a non x.y.z version, a tag other than `v<version>`, a branch other than `release/<version>`, a verdict `passed` with a suite that has failures, no suite), `test_rejects_unknown_keys` and `test_round_trip`. Assert the exact `SE` exception, imported from the `exception` package of each model.

Construct the models with their Python field names. The round trip is `Model.model_validate(model.model_dump(by_alias=True))`.

No `__init__.py`, no `unittest.mock`, no async test. The tests must fail now (ImportError) and pass once K07 lands.

Interface (the tests and the code meet on it): Package `hscaffold.model.module.board.release`. It holds Pydantic models only: they import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Every exception is built as `SEError(cause: str, action: str)`, the signature of the `SE` roots, and the model exceptions subclass `SEInvalidModelException` of `hscaffold.core.exception`.

`hscaffold/model/module/board/release/enums.py`, with `@unique` StrEnums sorted by name:
- `ChangeKind(StrEnum)`: `BUGFIX = "bugfix"`, `FEATURE = "feature"`, `HOTFIX = "hotfix"`, `OTHER = "other"`, `RELEASE = "release"`.
- `ReleaseOutcome(StrEnum)`: `FAILED = "failed"`, `PASSED = "passed"`.
- `ReleaseState(StrEnum)`: `FAILED = "failed"`, `MERGED = "merged"`, `PUBLISHED = "published"`, `REQUESTED = "requested"`, `RETURNED = "returned"`, `TAGGED = "tagged"`, `TESTING = "testing"`, `WRITTEN = "written"`.

`hscaffold/model/module/board/release/change/change.py`: `class ReleaseChange(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True)`:
- `number: Optional[int] = None`: at least 1, bool refused.
- `title: str`: stripped, empty refused.
- `branch: Optional[str] = None`: stripped, an empty string becomes `None`.
- `kind: ChangeKind = ChangeKind.OTHER`.

Its exceptions are in `change/exception/release_change_exceptions.py`, re-exported by `hscaffold.model.module.board.release.change.exception`: `SEInvalidReleaseChangeException(SEInvalidModelException)`, then `SEReleaseChangeInvalidBranch`, `SEReleaseChangeInvalidKind`, `SEReleaseChangeInvalidNumber` and `SEReleaseChangeInvalidTitle`, each a subclass of `SEInvalidReleaseChangeException`.

`hscaffold/model/module/board/release/suite/suite.py`: `class SuiteResult(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)`:
- `name: str`: stripped, empty refused.
- `passed: int = 0`, `failed: int = 0`, `skipped: int = 0`: at least 0, bool refused.
- `time_s: float = Field(default=0.0, alias="time-s")`: at least 0, bool refused.

Its exceptions are in `suite/exception/suite_result_exceptions.py`, re-exported by `hscaffold.model.module.board.release.suite.exception`: `SEInvalidSuiteResultException(SEInvalidModelException)`, then `SESuiteResultInvalidCount`, `SESuiteResultInvalidName` and `SESuiteResultInvalidTime`.

`hscaffold/model/module/board/release/record/record.py`: `class ReleaseRecord(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)`:
- `version: str`: `x.y.z`, digits only, no leading `v`.
- `tag: str`: must equal `"v" + version`.
- `branch: str`: must equal `"release/" + version`.
- `from_commit: str = Field(alias="from-commit")`: non-empty.
- `last_tag: Optional[str] = Field(default=None, alias="last-tag")`.
- `started_by: Optional[str] = Field(default=None, alias="started-by")`.
- `suites: List[SuiteResult]`: at least one.
- `verdict: ReleaseOutcome`: `PASSED` only when every suite has `failed == 0`, checked in `@model_validator(mode="after")`.
- `changes: List[ReleaseChange] = []`.
- `notes_path: str = Field(alias="notes-path")`, `report_path: str = Field(alias="report-path")` and `raw_reports_dir: str = Field(alias="raw-reports-dir")`: non-empty relative POSIX paths.
- `pull_requests: List[int] = Field(default=[], alias="pull-requests")`.
- `state: ReleaseState = ReleaseState.REQUESTED`.

The field-to-check pairing is: `version` and the version part of `tag` give `SEReleaseRecordInvalidVersion` or `SEReleaseRecordInvalidTag`; `branch` gives `SEReleaseRecordInvalidBranch`; `from_commit` gives `SEReleaseRecordInvalidCommit`; the paths give `SEReleaseRecordInvalidPath`; an empty `suites` gives `SEReleaseRecordInvalidSuites`; the verdict check gives `SEReleaseRecordInvalidVerdict`.

Its exceptions are in `record/exception/release_record_exceptions.py`, re-exported by `hscaffold.model.module.board.release.record.exception`: `SEInvalidReleaseRecordException(SEInvalidModelException)`, then `SEReleaseRecordInvalidBranch`, `SEReleaseRecordInvalidCommit`, `SEReleaseRecordInvalidPath`, `SEReleaseRecordInvalidSuites`, `SEReleaseRecordInvalidTag`, `SEReleaseRecordInvalidVerdict` and `SEReleaseRecordInvalidVersion`.

### <a id="k02"></a>K02: Tests of the release errors, the version choice and the Git history

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/sample_release.py`
- `tests/module/board/release/exception/test_release_errors.py`
- `tests/module/board/release/version/test_version.py`
- `tests/module/board/release/history/test_history.py`

**Done when:** `uv run pytest tests/module/board/release/exception tests/module/board/release/version tests/module/board/release/history -n 2` fails only on the missing modules. `uv run pytest tests/convention -n 2` passes on the new files.

**Brief:**

Write the tests of the release errors, the version rules and the reading of the Git history, before the code. They apply:
- [📝 UC-F6-06 Release a version](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): main flow step 3 (the next minor after the last `v*` tag, `0.1.0` first), A5 (a version at or below a tag is refused) and acceptance criteria 7 and 8;
- [🗃️ E-F6-03 Release](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): the version format, and the refusal naming the tag it clashes with;
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md).

Files:
- `sample_release.py` holds one helper class `SampleRelease`, shared by the flow tests of K04 (written in the same wave against the same pinned interface). `create(self, root: Path) -> Path` makes a real Git repository with:
  - the branches `main` and `develop`;
  - a tag `v1.1.0` on an early commit;
  - after the tag, three merge commits on `develop`: one from `feature/T1.01` with subject `T1.01: merge feature/T1.01 into develop (#11)`, one from `bugfix/fix-login` with subject `Merge pull request #12 from owner/bugfix/fix-login` and body `Fix the login`, and one from `other-work` with subject `Merge branch other-work (#13)`;
  - `harness.yaml` with `git.host: plain`, main branch `main` and development branch `develop`.

  Run Git with `subprocess.run([...], check=True)` and set `user.name` and `user.email` locally. Look at `tests/core/git/sample_repository.py` and reuse its `SampleRepository` when it fits.
- `exception/test_release_errors.py` holds `TestReleaseErrors`. It checks that every error subclasses `SEReleaseError`, which subclasses `SEError`, plus their exit codes (`SEReleaseVersionRefused` is `ExitCode.USAGE`, the others `ExitCode.FAILURE`) and that `__all__` is sorted.
- `version/test_version.py` holds `TestReleaseVersions`, parametrised on:
  - parse;
  - `last_tag` with tags that are not versions and numeric order (`v1.10.0` > `v1.9.0`);
  - `choose` with no version: the next minor after the last tag (`1.3.0` after `v1.2.4`), `0.1.0` with no tag;
  - `choose` with a version above the last tag;
  - refusals at or below a tag, where the message names the clashing tag.
- `history/test_history.py` holds `TestReleaseHistory`, on `SampleRelease`:
  - `tags` lists `v1.1.0`;
  - `changes("v1.1.0", "develop")` gives the three merges oldest first, with numbers 11, 12 and 13, kinds feature, bugfix and other, and the title of the GitHub merge taken from its body;
  - `changes(None, ...)` includes every merge;
  - `head` of a missing branch raises `SEReleaseBranchNotPushed`;
  - `pushed` is false with no remote, and true after a push to a local bare remote.

Async methods run through `asyncio.run` inside sync tests (async-test convention). There are no mocks.

Interface (the tests and the code meet on it): `hscaffold/module/board/release/exception/release_errors.py`, re-exported by `hscaffold.module.board.release.exception` with a sorted `__all__`. Every error is built as `SEError(cause: str, action: str)`:
- `SEReleaseError(SEError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, where `ExitCode` comes from `hscaffold.core.exception.enums`.
- `SEReleaseBranchNotPushed(SEReleaseError)`
- `SEReleaseCredentialMissing(SEReleaseError)`
- `SEReleaseReportMissing(SEReleaseError)`
- `SEReleaseReserved(SEReleaseError)`
- `SEReleaseSuiteFailed(SEReleaseError)`
- `SEReleaseVersionRefused(SEReleaseError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`
- `SEReleaseWorkflowRefused(SEReleaseError)`

`hscaffold/module/board/release/version/version.py`: `class ReleaseVersions`
- `FIRST_VERSION: ClassVar[str] = "0.1.0"`
- `TAG_PREFIX: ClassVar[str] = "v"`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def parse(self, text: str) -> Tuple[int, int, int]` raises `SEReleaseVersionRefused` when the text is not three dot-separated runs of digits (a leading `v` is refused).
- `def last_tag(self, tags: Sequence[str]) -> Optional[str]` gives the highest `v<x.y.z>` tag in numeric order. Other tags are ignored, and it gives `None` when no tag matches.
- `def choose(self, wanted: Optional[str], tags: Sequence[str]) -> str` gives the version text. It gives `wanted` when it is above every `v` tag. With `None`, it gives the next minor after the last tag (`x.(y+1).0`), or `FIRST_VERSION` when there is no tag. It raises `SEReleaseVersionRefused` when `wanted` is malformed or at or below an existing tag, with a message naming the tag it clashes with: the equal tag, else the last tag.

`hscaffold/module/board/release/history/history.py`: `class ReleaseHistory`
- `KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]] = {"bugfix/": ChangeKind.BUGFIX, "feature/": ChangeKind.FEATURE, "hotfix/": ChangeKind.HOTFIX, "release/": ChangeKind.RELEASE}`
- `GIT_TIMEOUT_S: ClassVar[int] = 120`
- `REMOTE: ClassVar[str] = "origin"`
- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`
- `async def tags(self) -> List[str]` gives the tags matching `v*`.
- `async def head(self, branch: str) -> str` gives the commit of a local branch, and raises `SEReleaseBranchNotPushed` when the branch does not exist.
- `async def pushed(self, branch: str) -> bool` is `True` only when `origin/<branch>` exists and points to the local branch's commit.
- `async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]` gives the merge commits reachable from `branch` and not from `since` (all of them when `None`), oldest first. In each:
  - `number` is the first `#<digits>` of the subject or the body;
  - `branch` is the first `(feature|bugfix|hotfix|release)/<name>` found in the subject;
  - `kind` comes from `KIND_PREFIXES`, `ChangeKind.OTHER` when none matches;
  - `title` is the first non-empty body line when the subject starts with `Merge pull request`, else the subject.

Git runs through `hscaffold.core.git.command.factory.factory.GitCommandFactory(executable, arguments, folder, timeout_s).create()`, then `await command.execute()`.

`ChangeKind` is in `hscaffold.model.module.board.release.enums`, and `ReleaseChange` is `hscaffold.model.module.board.release.change.change.ReleaseChange` (fields `number: Optional[int]`, `title: str`, `branch: Optional[str]`, `kind: ChangeKind`).

Test helper `tests/module/board/release/sample_release.py`: `class SampleRelease` with `def create(self, root: Path) -> Path`.

### <a id="k03"></a>K03: Tests of the local suite run, the JUnit reports and the release documents

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/suite/test_suite.py`
- `tests/module/board/release/report/test_report.py`
- `tests/module/board/release/document/test_document.py`

**Done when:** `uv run pytest tests/module/board/release/suite tests/module/board/release/report tests/module/board/release/document -n 2` fails only on the missing modules. `uv run pytest tests/convention -n 2` passes on the new files.

**Brief:**

Write the tests of the local run of the suites, the reader of their reports and the writer of the changelog, the release notes and the test report, before the code. They apply:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): step 7, A2, error flow 7a, "Files written", and acceptance criteria 1, 9 and 11;
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): no release without its test reports;
- [🗃️ E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): the paths and the format;
- the budget [Platforms](docs/specs/05-non-functional/platforms.md): identical bytes, LF only.

Files:
- `suite/test_suite.py` holds `TestReleaseSuites`. Use the stand-in pack set `tests/module/setup/init/summary/stand_in_pack_set.py` (`StandInPackSet`) and `tests/module/setup/generation/pipeline/step_pack.py` (`StepPack`) with steps that run `sys.executable -c ...`, so that they work on Windows, macOS and Linux. Check:
  - one JUnit file per suite in the given folder, one testcase per step;
  - a failing step gives a failure element and stops its suite;
  - nothing is written under the root;
  - the names that are returned.
- `report/test_report.py` holds `TestReleaseReports`. Check:
  - counts read from `<testsuites>` and from `<testsuite>` roots (`failures` plus `errors` count as failed);
  - a missing or unreadable file raises `SEReleaseReportMissing` naming the suite;
  - `verdict`.
- `document/test_document.py` holds `TestReleaseDocuments`. Check:
  - `paths`;
  - the changelog section grouping the changes by kind;
  - `write` creating `CHANGELOG.md` with its title, `docs/releases/v<version>/RELEASE_NOTES.md`, `TEST_REPORT.md` (one row per suite and the verdict) and `tests/<suite>.xml`;
  - a second `write` of the same version giving the same bytes, with the section never doubled;
  - an older section kept below the new one;
  - a missing report (`SEReleaseReportMissing`) and a failed verdict (`SEReleaseSuiteFailed`) each leaving the tree unchanged (compare the bytes of every file before and after);
  - no `\r` in any written file.

Run the async methods through `asyncio.run`. There are no mocks.

Interface (the tests and the code meet on it): `hscaffold/module/board/release/suite/suite.py`: `class ReleaseSuites`
- `REPORT_SUFFIX: ClassVar[str] = ".xml"`
- `def __init__(self, root: Path, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, where `PackSet` is `hscaffold.module.setup.generation.pack.set.PackSet`.
- `async def run(self, config: HarnessConfig, folder: Path) -> List[str]`. For each pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, and for each of its folders (`packs.folders(config, pack)`), it runs every step (`CiStep.arguments`, in `root / folder / step.working_folder`) through `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv, cwd).create()`, then `await command.execute()`.
  - The suite's name is the pack id (`pack.describe().id`), and `<id>-<n>` for its n-th folder from the second on.
  - A suite stops at its first failing step.
  - It writes one JUnit XML file per suite, `folder / f"{suite}.xml"`, with one testcase per step that ran, its time, and a `failure` element for a non-zero exit.
  - It returns the suite names in order, and writes nothing under `root`.

`hscaffold/module/board/release/report/report.py`: `class ReleaseReports`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]` parses `folder / f"{suite}.xml"` (root `<testsuites>` or `<testsuite>`) with `xml.etree.ElementTree`, in the order of `suites`:
  - `passed = tests - failed - skipped`;
  - `failed = failures + errors`;
  - `time_s` is the `time` attribute, summed over the testsuites.

  It raises `SEReleaseReportMissing` naming the suite when a file is missing or cannot be parsed.
- `def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome` gives `PASSED` when every result has `failed == 0`, else `FAILED`.

`hscaffold/module/board/release/document/document.py`: `class ReleaseDocuments`
- `CHANGELOG_FILE: ClassVar[str] = "CHANGELOG.md"`
- `CHANGELOG_TITLE: ClassVar[str] = "# Changelog"`
- `NOTES_FOLDER: ClassVar[str] = "docs/releases"`
- `NOTES_FILE: ClassVar[str] = "RELEASE_NOTES.md"`
- `REPORT_FILE: ClassVar[str] = "TEST_REPORT.md"`
- `RAW_FOLDER: ClassVar[str] = "tests"`
- `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("board", "release")`
- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`
- `def paths(self, version: str) -> Tuple[str, str, str]` gives the relative POSIX paths `docs/releases/v<version>/RELEASE_NOTES.md`, `docs/releases/v<version>/TEST_REPORT.md` and `docs/releases/v<version>/tests/`.
- `def changelog_section(self, record: ReleaseRecord) -> str` gives `## v<version>`, then one `### <kind value>` heading per `ChangeKind` present, in the enum's order, each with one line `- <title> (#<number>)` per change (`- <title>` when there is no number).
- `def write(self, record: ReleaseRecord, reports: Path) -> List[str]`:
  - Before writing anything, it raises `SEReleaseReportMissing` when a suite of `record.suites` has no `reports / f"{name}.xml"`, and `SEReleaseSuiteFailed` when `record.verdict` is `ReleaseOutcome.FAILED`.
  - It writes `CHANGELOG.md` with `CHANGELOG_TITLE` first and the new section right below it. A section of the same version is replaced, never doubled, and older sections are kept.
  - It writes the notes (the version, the last tag, the changes and the test summary) and the test report (one row per suite with passed, failed, skipped and time, then the verdict).
  - It copies every report to the raw folder.
  - Every text is UTF-8 with LF only. It returns the written relative POSIX paths, sorted.
  - The texts are filled from `src/hscaffold/conf/templates/board/release/changelog.md`, `notes.md` and `report.md` through `hscaffold.engine.managed.file.template.template.TemplateRenderer().fill(path, values)`, found with `hscaffold.core.config.app.file.AppConfigFile().templates(*TEMPLATE_OWNER)`.

Models used: `SuiteResult` (`hscaffold.model.module.board.release.suite.suite`: `name`, `passed`, `failed`, `skipped`, `time_s`), `ReleaseRecord` (`hscaffold.model.module.board.release.record.record`: `version`, `tag`, `branch`, `from_commit`, `last_tag`, `started_by`, `suites`, `verdict`, `changes`, `notes_path`, `report_path`, `raw_reports_dir`, `pull_requests`, `state`), and `ReleaseOutcome` and `ChangeKind` (`hscaffold.model.module.board.release.enums`).

Errors come from `hscaffold.module.board.release.exception`: `SEReleaseReportMissing` and `SEReleaseSuiteFailed`, each built as `(cause: str, action: str)`.

### <a id="k04"></a>K04: Tests of the release flow: local, host, and refusals

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/release/conftest.py`
- `tests/module/board/release/release/stand_in_host.py`
- `tests/module/board/release/release/test_plain.py`
- `tests/module/board/release/release/test_host.py`
- `tests/module/board/release/release/test_refusal.py`

**Done when:** `uv run pytest tests/module/board/release/release -n 2` fails only on the missing `ReleaseFlow` (and, until K02 lands, the missing `SampleRelease`). `uv run pytest tests/convention -n 2` passes on the new files.

**Brief:**

Write the tests of `ReleaseFlow`, the flow behind `hscaffold release`, before the code. They apply:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the main flow, A1, A2, A5, error flows 2a, 2b, 4a, 5a and 6a, and acceptance criteria 1 to 9;
- [🔀 FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md);
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md);
- [📏 BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md);
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): an agent never starts a release.

Build the sample with `tests/module/board/release/sample_release.py` (`SampleRelease().create(tmp_path)`). Task K02 writes that helper in the same wave, so do not create or edit it: import it by its full path (`from tests.module.board.release.sample_release import SampleRelease`) and rely on what its pinned interface says it builds: a real Git repository with `main` and `develop`, a tag `v1.1.0` on an early commit, then three merge commits on `develop` (from `feature/T1.01` as #11, from `bugfix/fix-login` as `Merge pull request #12 ...` with body `Fix the login`, and from `other-work` as #13), and `harness.yaml` with `git.host: plain`, main branch `main` and development branch `develop`. Build the packs with `StandInPackSet` and `StepPack` (see `tests/module/setup/generation/pipeline/test_render.py`) whose steps run `sys.executable -c ...`, passing or failing.

Files:
- `stand_in_host.py` holds one class `StandInHost(GitHostAdapter)`. It is a real subclass with `ID = "stand-in"` and `CAPABILITIES` including `GitHostCapability.WORKFLOWS`, plus a variant flag that removes it. It records every call (`started`, `merged`, `tagged`). Its `pipeline_files` gives `.github/workflows/ci.yml`. Its `check_access` can raise `SEGitHostUnauthorizedError`, its `_start_workflow` can raise `SEGitHostRefusedError` or return a `Degradation`, and its `follow_run` returns a finished run (`CheckState` success or failure, with an address). Read `src/hscaffold/extension/adapter/git/host.py` and `tests/module/board/branch/prune/stand_in_host.py` for the shape.
- `conftest.py` holds the fixtures: the sample root, a console that can answer the confirmation (see how `tests/module/rule/` drives `ConfirmPrompt` and `TerminalConsole`), and an environment with or without `HSCAFFOLD_AGENT`.
- `test_plain.py` holds `TestReleasePlain`:
  - plain host: the files are written (the changelog groups the three merges, the notes, the test report, `tests/*.xml`);
  - the output lists the pull request, merge, tag and publication as not done and prints the Git commands;
  - no new tag, no new branch and no commit is made;
  - a failing suite writes nothing;
  - a suite that leaves no report writes nothing;
  - two runs give the same bytes, LF only;
  - `local=True` on the stand-in host writes the files and starts nothing.
- `test_host.py` holds `TestReleaseHost`:
  - with a confirmation, the stand-in host's workflow is started on `develop` with `{"version": "1.2.0"}` and the name `ci.yml`, and its run is followed;
  - the address is printed;
  - a failed run raises `SEReleaseSuiteFailed`, and the stand-in recorded no merge and no tag;
  - a degradation is printed and the code is 0;
  - a host refusal raises `SEReleaseWorkflowRefused` naming `.github/workflows/ci.yml` and `hscaffold upgrade`;
  - the default version is `1.2.0` after `v1.1.0`.
- `test_refusal.py` holds `TestReleaseRefusal`:
  - a declined confirmation starts nothing and the code is 0;
  - `HSCAFFOLD_AGENT` set raises `SEReleaseReserved` and starts nothing;
  - a version at or below `v1.1.0` raises `SEReleaseVersionRefused` naming `v1.1.0`;
  - a missing credential raises `SEReleaseCredentialMissing` before anything starts;
  - a development branch not pushed raises `SEReleaseBranchNotPushed`;
  - `dry_run` prints the last tag, the version and the number of merged pull requests and starts and writes nothing.

Set `ReleaseFlow.FOLLOW_INTERVAL_S` to 0 with `monkeypatch`. Drive the flow through `asyncio.run` in sync tests. There is no `unittest.mock`.

Interface (the tests and the code meet on it): `hscaffold/module/board/release/release.py`: `class ReleaseFlow(BoardFlow)`, where `BoardFlow` is `hscaffold.module.board.flow.BoardFlow` and gives `root`, `console` and `harness() -> HarnessConfig`.

Class constants:
- `AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"`
- `CONFIRM_QUESTION: ClassVar[str] = "Start the release?"`
- `DECLINED: ClassVar[str] = "Nothing started."`
- `FOLLOW_INTERVAL_S: ClassVar[float] = 10.0`
- `FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0`
- `INPUT: ClassVar[str] = "version"`
- `NOT_DONE: ClassVar[Tuple[str, ...]] = ("pull request", "merge", "tag", "publication")`
- `UPGRADE: ClassVar[str] = "hscaffold upgrade"`

`def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`

`async def release(self) -> int` returns the exit code: 0 on success, on a dry run, on a declined confirmation, on a degradation and on a follow time-out. It does these steps in order:
1. `config = self.harness()`.
2. When `console.probe.environment` holds a non-empty `AGENT_VARIABLE`, it raises `SEReleaseReserved` and starts and writes nothing.
3. The host is the one given, else `AdapterLookup().git_host(config, GitCaller.PERSON)`.
4. `ReleaseHistory(root).tags()`, then `ReleaseVersions().last_tag(...)` and `.choose(version, tags)`. A refusal raises `SEReleaseVersionRefused`.
5. `changes(last_tag, config.git.development_branch)`. It prints the last tag (or none), the version and the number of changes.
6. With `dry_run`, it returns 0.
7. **Local** when `local` is set or `GitHostCapability.WORKFLOWS` is not in `host.CAPABILITIES`:
   - `ReleaseSuites(root, packs).run(config, <a temporary folder>)`, then `ReleaseReports().read(...)`;
   - it builds `ReleaseRecord` (`from_commit` = the development branch's head, `state` = `WRITTEN`) and calls `ReleaseDocuments(root).write(record, folder)`, which raises `SEReleaseReportMissing` or `SEReleaseSuiteFailed` before writing anything;
   - it prints the written paths, each step of `NOT_DONE` as not done, and the Git commands a person types (switch to `release/<version>`, add, commit, merge into the main branch, tag `v<version>`, merge back into the development branch, delete the branch);
   - it never commits, merges, tags or creates a branch itself, and removes its temporary folder.
8. **Host**:
   - `host.check_access()`: an `SEGitHostUnauthorizedError` or an `SECredentialError` raises `SEReleaseCredentialMissing`, saying the credential is the person's to create;
   - `ReleaseHistory.pushed(development branch)` false raises `SEReleaseBranchNotPushed`;
   - it asks through `ConfirmPrompt(console, CONFIRM_QUESTION, "--yes", default=False).ask()`. Any answer but `ConfirmAnswer.YES` prints `DECLINED` and returns 0;
   - it calls `host.start_workflow(PurePosixPath(host.pipeline_files(config)[0].path).name, config.git.development_branch, {INPUT: version})`. An `SEGitHostRefusedError` or an `SEGitHostNotFoundError` raises `SEReleaseWorkflowRefused`, naming the pipeline path and `UPGRADE`. A `Degradation` is printed with its `instead`, and it returns 0;
   - it follows with `host.follow_run(run)` every `FOLLOW_INTERVAL_S` until the run's state is final or `FOLLOW_TIMEOUT_S` passes (a time-out says the release continues on the host and returns 0). It prints the run's state and address. A failed run raises `SEReleaseSuiteFailed` with the run's address.

Modules used:
- `hscaffold.module.board.release.version.version.ReleaseVersions`
- `hscaffold.module.board.release.history.history.ReleaseHistory`
- `hscaffold.module.board.release.suite.suite.ReleaseSuites`
- `hscaffold.module.board.release.report.report.ReleaseReports`
- `hscaffold.module.board.release.document.document.ReleaseDocuments`
- the errors of `hscaffold.module.board.release.exception`: `SEReleaseReserved`, `SEReleaseVersionRefused`, `SEReleaseCredentialMissing`, `SEReleaseBranchNotPushed`, `SEReleaseWorkflowRefused`, `SEReleaseSuiteFailed` and `SEReleaseReportMissing`
- `ConfirmPrompt` (`hscaffold.core.terminal.prompt.confirm`), `ConfirmAnswer` (`hscaffold.core.terminal.prompt.enums`) and `SETerminalNonInteractiveError` (`hscaffold.core.terminal.exception`, read as no)
- `GitCaller` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`)

Test helpers: `tests/module/board/release/release/stand_in_host.py` holds `class StandInHost(GitHostAdapter)`, and `tests/module/board/release/sample_release.py` holds `class SampleRelease` with `create(self, root: Path) -> Path`.

### <a id="k05"></a>K05: Tests of the release job in each host's rendered pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/generation/pipeline/test_release.py`
- `tests/extension/adapter/git/pipeline/test_release.py`

**Done when:** `uv run pytest tests/module/setup/generation/pipeline/test_release.py tests/extension/adapter/git/pipeline/test_release.py -n 2` fails only because the release job is not rendered yet. The existing `test_render.py` and `test_syntax.py` are unchanged.

**Brief:**

Write the tests of the release job rendered into the pipeline file of each Git host, before the code. They apply:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): A3 (GitHub a workflow dispatch, GitLab a pipeline with the version as a variable, Bitbucket a custom pipeline), "Files written" (a managed file installed by `init` and `upgrade`), and acceptance criterion 5;
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): every suite runs before the release job;
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

Files:
- `tests/module/setup/generation/pipeline/test_release.py` holds `TestPipelineRelease`, rendered the way `test_render.py` beside it does (`PipelineRender(AdapterLookup(), StandInPackSet(packs)).render(config)`, `StepPack`). Parametrised on github, gitlab and bitbucket, check:
  - each host still gives one path, with origin `(host, "pipeline/ci.yml", ManagedFileKind.CI)`;
  - the YAML holds a release job (GitHub: a job `release` whose `needs` lists every pack job and that runs only on `workflow_dispatch`, with `on.workflow_dispatch.inputs.version`; GitLab: a stage `release` after `checks` and a job in it with a rule on `$version`; Bitbucket: `pipelines.custom.release` with a variable `version`);
  - the release job runs `hscaffold release` with `--local`;
  - the release job names the main and development branches of the configuration;
  - two renders give the same text, LF only.
- `tests/extension/adapter/git/pipeline/test_release.py` holds `TestReleaseSyntax`. It checks that the rendered pipeline of each host, release job included, passes its host schema the way `test_syntax.py` and `host_schema.py` beside it do. Read them first and reuse `host_schema.py` without changing it.

Interface (the tests and the code meet on it): `hscaffold.module.setup.generation.pipeline.render.PipelineRender` keeps its constructor `(lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None)` and its methods `paths(config: HarnessConfig) -> List[str]` and `render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. It gains these constants:
- `RELEASE_PART: ClassVar[str] = "release.yml"`
- `NOTES_FOLDER: ClassVar[str] = "docs/releases"`

When the parts folder of a pipeline file (`(templates folder / file.template).parent`) holds `RELEASE_PART`, `render` fills it with these values:
- `needs`: a JSON flow list of the job ids in order, such as `["python", "typescript"]`;
- `main-branch`;
- `development-branch`;
- `notes-dir`: `NOTES_FOLDER`.

It passes the result to the pipeline template as the placeholder `release`. When the part is missing, `release` is the empty string. The pipeline file is still one path per host with origin `(host id, "pipeline/ci.yml", ManagedFileKind.CI)`.

Templates: `src/hscaffold/conf/templates/adapter/git/{github,gitlab,bitbucket}/pipeline/release.yml` (new), with `{{ release }}` added to each `pipeline/ci.yml`:
- **GitHub:** `on.workflow_dispatch.inputs.version` (a required string), and a job `release` with `needs: {{ needs }}` and `if: github.event_name == 'workflow_dispatch'`.
- **GitLab:** `stages: [checks, release]`, a workflow rule for `$CI_PIPELINE_SOURCE == "api"`, and a job in stage `release` with a rule `if: $version`.
- **Bitbucket:** `pipelines.custom.release`, with the variable `version`, running the check steps and then the release step.

Every release job runs `hscaffold release <version> --local`. Then it creates `release/<version>`, commits the written files, pushes with the release credential from the host's secrets, and opens the pull request to the main branch with the automerge label. Tag, publication and the way back follow the merge.

### <a id="k06"></a>K06: Tests of the release command line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/command/board/test_release.py`

**Done when:** `uv run pytest tests/command/board/test_release.py -n 2` fails only on the missing command. `uv run pytest tests/convention -n 2` passes on it.

**Brief:**

Write the tests of `hscaffold release`, before the code. They apply:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the trigger, A1 `--dry-run`, A2 plain Git, error flow 4a, and acceptance criteria 6 and 8 (the plain-Git run, and nothing started for an agent);
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

`tests/command/board/test_release.py` holds `TestReleaseCommand`. It uses the fixtures of `tests/command/board/conftest.py` (`invoke`, `repository`, `git`) unchanged: the repository there is a plain host with `main` and `develop`. Check:
- `hscaffold release --help` shows the version argument and `--dry-run`, and not the hidden `--local`;
- `hscaffold --help` lists `release`;
- `ReleaseCommand.NAME == "release"`;
- `hscaffold release 0.0.0` against a repository tagged `v0.1.0` exits 2 (usage) and names the tag;
- `hscaffold release --dry-run` prints the version `0.1.0` with no tag, exits 0 and changes no file (compare the tree);
- with `HSCAFFOLD_AGENT=1` in the environment (pass `env` to `CliRunner.invoke`), the command exits 1 and writes nothing.

The local write path is covered by the module tests, so keep the command tests to the wiring. There are no mocks.

Interface (the tests and the code meet on it): `hscaffold/command/board/release.py`: `class ReleaseCommand(LifecycleCommand)`, where `LifecycleCommand` is `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` and gives `_roots().project` and `_leave(ctx, code)`. It holds no logic.

Class constants:
- `NAME: ClassVar[str] = "release"`
- `HELP: ClassVar[str]`
- `VERSION_HELP: ClassVar[str]`
- `DRY_RUN_HELP: ClassVar[str]`
- `LOCAL_HELP: ClassVar[str]`

Methods:
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def register(self, app: typer.Typer) -> None` adds the top-level command `release` to the root application: `app.command(name=self.NAME, help=self.HELP)(self.release)`.
- `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)] = None, dry_run: Annotated[bool, typer.Option("--dry-run", help=ReleaseCommand.DRY_RUN_HELP)] = False, local: Annotated[bool, typer.Option("--local", help=ReleaseCommand.LOCAL_HELP, hidden=True)] = False) -> None` runs `code = asyncio.run(ReleaseFlow(self._roots().project, version, dry_run, local).release())`, then `self._leave(ctx, code)`.

`hscaffold/command/board/board.py`: `BoardCommand` gains the attribute `release (ReleaseCommand)`, built in `__init__`. Its `register(app)` calls `self.release.register(app)` on the root application before it adds the `board` group.

`ReleaseFlow` is `hscaffold.module.board.release.release.ReleaseFlow`, with `__init__(root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host=None, packs=None, console=None, logger=None)` and `async release() -> int`.

The `SE` errors end the process through `ErrorReport.guard`: `SEReleaseVersionRefused` exits 2, and the other `SEReleaseError` errors exit 1.

### <a id="k07"></a>K07: Release models: enums, change, suite result, record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K09](#k09), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/release/__init__.py`
- `src/hscaffold/model/module/board/release/enums.py`
- `src/hscaffold/model/module/board/release/change/__init__.py`
- `src/hscaffold/model/module/board/release/change/change.py`
- `src/hscaffold/model/module/board/release/change/exception/__init__.py`
- `src/hscaffold/model/module/board/release/change/exception/release_change_exceptions.py`
- `src/hscaffold/model/module/board/release/suite/__init__.py`
- `src/hscaffold/model/module/board/release/suite/suite.py`
- `src/hscaffold/model/module/board/release/suite/exception/__init__.py`
- `src/hscaffold/model/module/board/release/suite/exception/suite_result_exceptions.py`
- `src/hscaffold/model/module/board/release/record/__init__.py`
- `src/hscaffold/model/module/board/release/record/record.py`
- `src/hscaffold/model/module/board/release/record/exception/__init__.py`
- `src/hscaffold/model/module/board/release/record/exception/release_record_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/release -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Create the Pydantic models of a release, the record of [E-F6-03 Release](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), so that the tests of K01 pass.

They apply [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): the verdict is `passed` only when every suite passed. Follow AGENT.md (Pydantic models, Exceptions, Data names D38, Docstrings) and the model layout of `src/hscaffold/model/module/board/branch/` as the closest example:
- every field has `Field(description=...)` and a `validate_<field>` validator with `mode="before"` and no `@classmethod`, raising its own exception;
- bool is refused for numbers;
- strings are stripped;
- `extra="forbid"` and `frozen=True`;
- the cross-field checks are in `@model_validator(mode="after")`.

Models never log, and import only `hscaffold.model` and `hscaffold.core.exception`. The ticket's links are [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) and [the repository layout](docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Package `hscaffold.model.module.board.release`. It holds Pydantic models only: they import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Every exception is built as `SEError(cause: str, action: str)`, the signature of the `SE` roots, and the model exceptions subclass `SEInvalidModelException` of `hscaffold.core.exception`.

`hscaffold/model/module/board/release/enums.py`, with `@unique` StrEnums sorted by name:
- `ChangeKind(StrEnum)`: `BUGFIX = "bugfix"`, `FEATURE = "feature"`, `HOTFIX = "hotfix"`, `OTHER = "other"`, `RELEASE = "release"`.
- `ReleaseOutcome(StrEnum)`: `FAILED = "failed"`, `PASSED = "passed"`.
- `ReleaseState(StrEnum)`: `FAILED = "failed"`, `MERGED = "merged"`, `PUBLISHED = "published"`, `REQUESTED = "requested"`, `RETURNED = "returned"`, `TAGGED = "tagged"`, `TESTING = "testing"`, `WRITTEN = "written"`.

`hscaffold/model/module/board/release/change/change.py`: `class ReleaseChange(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True)`:
- `number: Optional[int] = None`: at least 1, bool refused.
- `title: str`: stripped, empty refused.
- `branch: Optional[str] = None`: stripped, an empty string becomes `None`.
- `kind: ChangeKind = ChangeKind.OTHER`.

Its exceptions are in `change/exception/release_change_exceptions.py`, re-exported by `hscaffold.model.module.board.release.change.exception`: `SEInvalidReleaseChangeException(SEInvalidModelException)`, then `SEReleaseChangeInvalidBranch`, `SEReleaseChangeInvalidKind`, `SEReleaseChangeInvalidNumber` and `SEReleaseChangeInvalidTitle`, each a subclass of `SEInvalidReleaseChangeException`.

`hscaffold/model/module/board/release/suite/suite.py`: `class SuiteResult(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)`:
- `name: str`: stripped, empty refused.
- `passed: int = 0`, `failed: int = 0`, `skipped: int = 0`: at least 0, bool refused.
- `time_s: float = Field(default=0.0, alias="time-s")`: at least 0, bool refused.

Its exceptions are in `suite/exception/suite_result_exceptions.py`, re-exported by `hscaffold.model.module.board.release.suite.exception`: `SEInvalidSuiteResultException(SEInvalidModelException)`, then `SESuiteResultInvalidCount`, `SESuiteResultInvalidName` and `SESuiteResultInvalidTime`.

`hscaffold/model/module/board/release/record/record.py`: `class ReleaseRecord(BaseModel)` with `model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)`:
- `version: str`: `x.y.z`, digits only, no leading `v`.
- `tag: str`: must equal `"v" + version`.
- `branch: str`: must equal `"release/" + version`.
- `from_commit: str = Field(alias="from-commit")`: non-empty.
- `last_tag: Optional[str] = Field(default=None, alias="last-tag")`.
- `started_by: Optional[str] = Field(default=None, alias="started-by")`.
- `suites: List[SuiteResult]`: at least one.
- `verdict: ReleaseOutcome`: `PASSED` only when every suite has `failed == 0`, checked in `@model_validator(mode="after")`.
- `changes: List[ReleaseChange] = []`.
- `notes_path: str = Field(alias="notes-path")`, `report_path: str = Field(alias="report-path")` and `raw_reports_dir: str = Field(alias="raw-reports-dir")`: non-empty relative POSIX paths.
- `pull_requests: List[int] = Field(default=[], alias="pull-requests")`.
- `state: ReleaseState = ReleaseState.REQUESTED`.

The field-to-check pairing is: `version` and the version part of `tag` give `SEReleaseRecordInvalidVersion` or `SEReleaseRecordInvalidTag`; `branch` gives `SEReleaseRecordInvalidBranch`; `from_commit` gives `SEReleaseRecordInvalidCommit`; the paths give `SEReleaseRecordInvalidPath`; an empty `suites` gives `SEReleaseRecordInvalidSuites`; the verdict check gives `SEReleaseRecordInvalidVerdict`.

Its exceptions are in `record/exception/release_record_exceptions.py`, re-exported by `hscaffold.model.module.board.release.record.exception`: `SEInvalidReleaseRecordException(SEInvalidModelException)`, then `SEReleaseRecordInvalidBranch`, `SEReleaseRecordInvalidCommit`, `SEReleaseRecordInvalidPath`, `SEReleaseRecordInvalidSuites`, `SEReleaseRecordInvalidTag`, `SEReleaseRecordInvalidVerdict` and `SEReleaseRecordInvalidVersion`.

### <a id="k11"></a>K11: Release job templates of each host and their rendering into the pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/pipeline/render.py`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml`
- `src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/ci.yml`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release.yml`
- `tests/extension/adapter/git/pipeline/project/test_bare.py`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/release.txt`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/release.txt`
- `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/node.yml`
- `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/node.yml`

**Done when:** `uv run pytest tests/module/setup/generation/pipeline tests/extension/adapter/git/pipeline -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Add the release job of each Git host to its rendered pipeline file, a managed file that `init` and `upgrade` already install, so that the tests of K05 pass along with the existing `tests/module/setup/generation/pipeline/test_render.py` and `tests/extension/adapter/git/pipeline/test_syntax.py`. It applies:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): A3, "Files written", and steps 5 to 10;
- [🔀 FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md);
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): every suite passes before anything is written, then the pull request with the automerge label, the merge, the tag, the publication and the way back;
- [📏 BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md): only `release/` goes to the main branch;
- the design pages [GitHub adapter](docs/technical/adapters/github.md) and [GitLab adapter](docs/technical/adapters/gitlab.md).

A host differs only by its templates, and `PipelineRender` gets no branch on a host's name. **`TemplateRenderer.fill` fills `{{ name }}` with a kebab-case name and raises for a placeholder with no value.** A GitHub expression must therefore never be a single kebab word: write `${{ inputs.version }}` and `${{ secrets.RELEASE_TOKEN }}`, which hold a dot.

The release credential is read from the host's secrets (`RELEASE_TOKEN`), never printed. The release job runs `hscaffold release <version> --local` to run every suite and write the files. It then creates `release/<version>`, commits the written files, pushes, and opens the pull request to the main branch with the automerge label. Tag, publication, the way back to the development branch and the deletion of the release branch run after the merge, as the host allows. A failing suite or a missing report stops the job before any branch, tag or merge.

Keep every existing test of `PipelineRender` passing. Install the engine in the job the way the pipeline's pack jobs set up their tools.

Interface (the tests and the code meet on it): `hscaffold.module.setup.generation.pipeline.render.PipelineRender` keeps its constructor `(lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None)` and its methods `paths(config: HarnessConfig) -> List[str]` and `render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. It gains these constants:
- `RELEASE_PART: ClassVar[str] = "release.yml"`
- `NOTES_FOLDER: ClassVar[str] = "docs/releases"`

When the parts folder of a pipeline file (`(templates folder / file.template).parent`) holds `RELEASE_PART`, `render` fills it with these values:
- `needs`: a JSON flow list of the job ids in order, such as `["python", "typescript"]`;
- `main-branch`;
- `development-branch`;
- `notes-dir`: `NOTES_FOLDER`.

It passes the result to the pipeline template as the placeholder `release`. When the part is missing, `release` is the empty string. The pipeline file is still one path per host with origin `(host id, "pipeline/ci.yml", ManagedFileKind.CI)`.

Templates: `src/hscaffold/conf/templates/adapter/git/{github,gitlab,bitbucket}/pipeline/release.yml` (new), with `{{ release }}` added to each `pipeline/ci.yml`:
- **GitHub:** `on.workflow_dispatch.inputs.version` (a required string), and a job `release` with `needs: {{ needs }}` and `if: github.event_name == 'workflow_dispatch'`.
- **GitLab:** `stages: [checks, release]`, a workflow rule for `$CI_PIPELINE_SOURCE == "api"`, and a job in stage `release` with a rule `if: $version`.
- **Bitbucket:** `pipelines.custom.release`, with the variable `version`, running the check steps and then the release step.

Every release job runs `hscaffold release <version> --local`. Then it creates `release/<version>`, commits the written files, pushes with the release credential from the host's secrets, and opens the pull request to the main branch with the automerge label. Tag, publication and the way back follow the merge.

### <a id="k08"></a>K08: Release errors, version choice and Git history

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07) | [K09](#k09), [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/__init__.py`
- `src/hscaffold/module/board/release/exception/__init__.py`
- `src/hscaffold/module/board/release/exception/release_errors.py`
- `src/hscaffold/module/board/release/version/__init__.py`
- `src/hscaffold/module/board/release/version/version.py`
- `src/hscaffold/module/board/release/history/__init__.py`
- `src/hscaffold/module/board/release/history/history.py`

**Done when:** `uv run pytest tests/module/board/release/exception tests/module/board/release/version tests/module/board/release/history -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Create the error family of the release, the choice of the version and the reading of the Git history, so that the tests of K02 pass. They apply:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): step 3 (the next minor after the last `v*` tag, `0.1.0` first), A5, 2b, and acceptance criteria 7 and 8;
- [🗃️ E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): a version that does not match `x.y.z` or is not above the last tag is refused with the tag it clashes with, and the changes since the last tag are grouped by kind;
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md).

Follow AGENT.md:
- Exceptions: the family in `exception/release_errors.py`, its base first, re-exported with a sorted `__all__`.
- Logging: the logger is the last argument, lazy arguments, `ERROR` before each raise, and no secret or commit message text logged beyond counts and IDs.
- Messages: one sentence per line, the first ending with `# noqa: E501`.
- Docstrings and banners, with async after sync.

Git runs only through `GitCommandFactory` (the `runnable-factory` and `process-runnable` conventions), with a time limit (the budget [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md)). Mirror `src/hscaffold/module/board/exception/board_errors.py` and `src/hscaffold/module/board/branch/repository/repository.py`.

Interface (the tests and the code meet on it): `hscaffold/module/board/release/exception/release_errors.py`, re-exported by `hscaffold.module.board.release.exception` with a sorted `__all__`. Every error is built as `SEError(cause: str, action: str)`:
- `SEReleaseError(SEError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, where `ExitCode` comes from `hscaffold.core.exception.enums`.
- `SEReleaseBranchNotPushed(SEReleaseError)`
- `SEReleaseCredentialMissing(SEReleaseError)`
- `SEReleaseReportMissing(SEReleaseError)`
- `SEReleaseReserved(SEReleaseError)`
- `SEReleaseSuiteFailed(SEReleaseError)`
- `SEReleaseVersionRefused(SEReleaseError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`
- `SEReleaseWorkflowRefused(SEReleaseError)`

`hscaffold/module/board/release/version/version.py`: `class ReleaseVersions`
- `FIRST_VERSION: ClassVar[str] = "0.1.0"`
- `TAG_PREFIX: ClassVar[str] = "v"`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def parse(self, text: str) -> Tuple[int, int, int]` raises `SEReleaseVersionRefused` when the text is not three dot-separated runs of digits (a leading `v` is refused).
- `def last_tag(self, tags: Sequence[str]) -> Optional[str]` gives the highest `v<x.y.z>` tag in numeric order. Other tags are ignored, and it gives `None` when no tag matches.
- `def choose(self, wanted: Optional[str], tags: Sequence[str]) -> str` gives the version text. It gives `wanted` when it is above every `v` tag. With `None`, it gives the next minor after the last tag (`x.(y+1).0`), or `FIRST_VERSION` when there is no tag. It raises `SEReleaseVersionRefused` when `wanted` is malformed or at or below an existing tag, with a message naming the tag it clashes with: the equal tag, else the last tag.

`hscaffold/module/board/release/history/history.py`: `class ReleaseHistory`
- `KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]] = {"bugfix/": ChangeKind.BUGFIX, "feature/": ChangeKind.FEATURE, "hotfix/": ChangeKind.HOTFIX, "release/": ChangeKind.RELEASE}`
- `GIT_TIMEOUT_S: ClassVar[int] = 120`
- `REMOTE: ClassVar[str] = "origin"`
- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`
- `async def tags(self) -> List[str]` gives the tags matching `v*`.
- `async def head(self, branch: str) -> str` gives the commit of a local branch, and raises `SEReleaseBranchNotPushed` when the branch does not exist.
- `async def pushed(self, branch: str) -> bool` is `True` only when `origin/<branch>` exists and points to the local branch's commit.
- `async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]` gives the merge commits reachable from `branch` and not from `since` (all of them when `None`), oldest first. In each:
  - `number` is the first `#<digits>` of the subject or the body;
  - `branch` is the first `(feature|bugfix|hotfix|release)/<name>` found in the subject;
  - `kind` comes from `KIND_PREFIXES`, `ChangeKind.OTHER` when none matches;
  - `title` is the first non-empty body line when the subject starts with `Merge pull request`, else the subject.

Git runs through `hscaffold.core.git.command.factory.factory.GitCommandFactory(executable, arguments, folder, timeout_s).create()`, then `await command.execute()`.

`ChangeKind` is in `hscaffold.model.module.board.release.enums`, and `ReleaseChange` is `hscaffold.model.module.board.release.change.change.ReleaseChange` (fields `number: Optional[int]`, `title: str`, `branch: Optional[str]`, `kind: ChangeKind`).

Test helper `tests/module/board/release/sample_release.py`: `class SampleRelease` with `def create(self, root: Path) -> Path`.

### <a id="k09"></a>K09: Local suite run, JUnit reports and the release documents

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K07](#k07), [K08](#k08) | [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/suite/__init__.py`
- `src/hscaffold/module/board/release/suite/suite.py`
- `src/hscaffold/module/board/release/report/__init__.py`
- `src/hscaffold/module/board/release/report/report.py`
- `src/hscaffold/module/board/release/document/__init__.py`
- `src/hscaffold/module/board/release/document/document.py`
- `src/hscaffold/conf/templates/board/release/changelog.md`
- `src/hscaffold/conf/templates/board/release/notes.md`
- `src/hscaffold/conf/templates/board/release/report.md`
- `src/hscaffold/module/board/release/suite/factory/__init__.py`
- `src/hscaffold/module/board/release/suite/factory/factory.py`

**Done when:** `uv run pytest tests/module/board/release/suite tests/module/board/release/report tests/module/board/release/document -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Create the local run of the suites, the reader of their JUnit reports and the writer of `CHANGELOG.md`, `docs/releases/v<version>/RELEASE_NOTES.md`, `TEST_REPORT.md` and `tests/`, so that the tests of K03 pass. They apply:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): step 7, A2, 7a, "Files written", and acceptance criteria 1, 9 and 11;
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): no release without its test reports, and nothing written when a suite fails;
- [🗃️ E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): the paths, Markdown notes and report, and JUnit XML raw reports;
- the budget [Platforms](docs/specs/05-non-functional/platforms.md): UTF-8, LF only, identical bytes on the three systems.

Run processes only through `FixedCommandFactory(...).create()` (the `process-runnable` and `runnable-factory` conventions). Write the Markdown texts as templates in `src/hscaffold/conf/templates/board/release/` (D38 data placement: Markdown only in `conf/templates/<owner>/`), filled by `TemplateRenderer().fill`, whose placeholders are one kebab-case name such as `{{ version }}`.

Check everything before writing anything: `write` refuses before the first byte. Parse XML with the standard library only, and never follow external entities. Log paths and counts, never file contents. Follow AGENT.md, with `PipelineRender` (`src/hscaffold/module/setup/generation/pipeline/render.py`) as an example of filling templates and `TextFile` (`hscaffold.core.file.text.text`) for LF normalisation and writing.

Interface (the tests and the code meet on it): `hscaffold/module/board/release/suite/suite.py`: `class ReleaseSuites`
- `REPORT_SUFFIX: ClassVar[str] = ".xml"`
- `def __init__(self, root: Path, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, where `PackSet` is `hscaffold.module.setup.generation.pack.set.PackSet`.
- `async def run(self, config: HarnessConfig, folder: Path) -> List[str]`. For each pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, and for each of its folders (`packs.folders(config, pack)`), it runs every step (`CiStep.arguments`, in `root / folder / step.working_folder`) through `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv, cwd).create()`, then `await command.execute()`.
  - The suite's name is the pack id (`pack.describe().id`), and `<id>-<n>` for its n-th folder from the second on.
  - A suite stops at its first failing step.
  - It writes one JUnit XML file per suite, `folder / f"{suite}.xml"`, with one testcase per step that ran, its time, and a `failure` element for a non-zero exit.
  - It returns the suite names in order, and writes nothing under `root`.

`hscaffold/module/board/release/report/report.py`: `class ReleaseReports`
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]` parses `folder / f"{suite}.xml"` (root `<testsuites>` or `<testsuite>`) with `xml.etree.ElementTree`, in the order of `suites`:
  - `passed = tests - failed - skipped`;
  - `failed = failures + errors`;
  - `time_s` is the `time` attribute, summed over the testsuites.

  It raises `SEReleaseReportMissing` naming the suite when a file is missing or cannot be parsed.
- `def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome` gives `PASSED` when every result has `failed == 0`, else `FAILED`.

`hscaffold/module/board/release/document/document.py`: `class ReleaseDocuments`
- `CHANGELOG_FILE: ClassVar[str] = "CHANGELOG.md"`
- `CHANGELOG_TITLE: ClassVar[str] = "# Changelog"`
- `NOTES_FOLDER: ClassVar[str] = "docs/releases"`
- `NOTES_FILE: ClassVar[str] = "RELEASE_NOTES.md"`
- `REPORT_FILE: ClassVar[str] = "TEST_REPORT.md"`
- `RAW_FOLDER: ClassVar[str] = "tests"`
- `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("board", "release")`
- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`
- `def paths(self, version: str) -> Tuple[str, str, str]` gives the relative POSIX paths `docs/releases/v<version>/RELEASE_NOTES.md`, `docs/releases/v<version>/TEST_REPORT.md` and `docs/releases/v<version>/tests/`.
- `def changelog_section(self, record: ReleaseRecord) -> str` gives `## v<version>`, then one `### <kind value>` heading per `ChangeKind` present, in the enum's order, each with one line `- <title> (#<number>)` per change (`- <title>` when there is no number).
- `def write(self, record: ReleaseRecord, reports: Path) -> List[str]`:
  - Before writing anything, it raises `SEReleaseReportMissing` when a suite of `record.suites` has no `reports / f"{name}.xml"`, and `SEReleaseSuiteFailed` when `record.verdict` is `ReleaseOutcome.FAILED`.
  - It writes `CHANGELOG.md` with `CHANGELOG_TITLE` first and the new section right below it. A section of the same version is replaced, never doubled, and older sections are kept.
  - It writes the notes (the version, the last tag, the changes and the test summary) and the test report (one row per suite with passed, failed, skipped and time, then the verdict).
  - It copies every report to the raw folder.
  - Every text is UTF-8 with LF only. It returns the written relative POSIX paths, sorted.
  - The texts are filled from `src/hscaffold/conf/templates/board/release/changelog.md`, `notes.md` and `report.md` through `hscaffold.engine.managed.file.template.template.TemplateRenderer().fill(path, values)`, found with `hscaffold.core.config.app.file.AppConfigFile().templates(*TEMPLATE_OWNER)`.

Models used: `SuiteResult` (`hscaffold.model.module.board.release.suite.suite`: `name`, `passed`, `failed`, `skipped`, `time_s`), `ReleaseRecord` (`hscaffold.model.module.board.release.record.record`: `version`, `tag`, `branch`, `from_commit`, `last_tag`, `started_by`, `suites`, `verdict`, `changes`, `notes_path`, `report_path`, `raw_reports_dir`, `pull_requests`, `state`), and `ReleaseOutcome` and `ChangeKind` (`hscaffold.model.module.board.release.enums`).

Errors come from `hscaffold.module.board.release.exception`: `SEReleaseReportMissing` and `SEReleaseSuiteFailed`, each built as `(cause: str, action: str)`.

### <a id="k10"></a>K10: The release flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K08](#k08), [K09](#k09) | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/release.py`

**Done when:** `uv run pytest tests/module/board/release -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Create `ReleaseFlow`, the flow behind `hscaffold release`, so that the tests of K04 pass. It applies:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the main flow, A1, A2, A3, A5, error flows 2a, 2b, 4a, 5a and 6a, and every acceptance criterion;
- [🔀 FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md);
- [📏 BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): with plain Git the tool writes the files and lists what it did not do, and never merges, tags or publishes;
- [📏 BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md);
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): an agent never starts a release, and the person confirms;
- [🗃️ E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md);
- the budget [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md): following the host has a time limit, and a re-run does nothing twice.

Read `src/hscaffold/module/board/branch/prune/prune.py` (a `BoardFlow` with a host, the console lines, the host errors) and `src/hscaffold/module/rule/draft/addition.py` (the agent check through `console.probe.environment`, `ConfirmPrompt`), and follow them.

Use `asyncio.to_thread` for the synchronous adapter calls and `asyncio.sleep` between follows. The temporary reports folder lives under the system's temporary folder and is removed in a `finally`. Never commit, merge, tag, push or create a branch. Never log or print a credential. Follow AGENT.md: logging, messages, `match`/`case` on enums, banners with async after sync.

Interface (the tests and the code meet on it): `hscaffold/module/board/release/release.py`: `class ReleaseFlow(BoardFlow)`, where `BoardFlow` is `hscaffold.module.board.flow.BoardFlow` and gives `root`, `console` and `harness() -> HarnessConfig`.

Class constants:
- `AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"`
- `CONFIRM_QUESTION: ClassVar[str] = "Start the release?"`
- `DECLINED: ClassVar[str] = "Nothing started."`
- `FOLLOW_INTERVAL_S: ClassVar[float] = 10.0`
- `FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0`
- `INPUT: ClassVar[str] = "version"`
- `NOT_DONE: ClassVar[Tuple[str, ...]] = ("pull request", "merge", "tag", "publication")`
- `UPGRADE: ClassVar[str] = "hscaffold upgrade"`

`def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`

`async def release(self) -> int` returns the exit code: 0 on success, on a dry run, on a declined confirmation, on a degradation and on a follow time-out. It does these steps in order:
1. `config = self.harness()`.
2. When `console.probe.environment` holds a non-empty `AGENT_VARIABLE`, it raises `SEReleaseReserved` and starts and writes nothing.
3. The host is the one given, else `AdapterLookup().git_host(config, GitCaller.PERSON)`.
4. `ReleaseHistory(root).tags()`, then `ReleaseVersions().last_tag(...)` and `.choose(version, tags)`. A refusal raises `SEReleaseVersionRefused`.
5. `changes(last_tag, config.git.development_branch)`. It prints the last tag (or none), the version and the number of changes.
6. With `dry_run`, it returns 0.
7. **Local** when `local` is set or `GitHostCapability.WORKFLOWS` is not in `host.CAPABILITIES`:
   - `ReleaseSuites(root, packs).run(config, <a temporary folder>)`, then `ReleaseReports().read(...)`;
   - it builds `ReleaseRecord` (`from_commit` = the development branch's head, `state` = `WRITTEN`) and calls `ReleaseDocuments(root).write(record, folder)`, which raises `SEReleaseReportMissing` or `SEReleaseSuiteFailed` before writing anything;
   - it prints the written paths, each step of `NOT_DONE` as not done, and the Git commands a person types (switch to `release/<version>`, add, commit, merge into the main branch, tag `v<version>`, merge back into the development branch, delete the branch);
   - it never commits, merges, tags or creates a branch itself, and removes its temporary folder.
8. **Host**:
   - `host.check_access()`: an `SEGitHostUnauthorizedError` or an `SECredentialError` raises `SEReleaseCredentialMissing`, saying the credential is the person's to create;
   - `ReleaseHistory.pushed(development branch)` false raises `SEReleaseBranchNotPushed`;
   - it asks through `ConfirmPrompt(console, CONFIRM_QUESTION, "--yes", default=False).ask()`. Any answer but `ConfirmAnswer.YES` prints `DECLINED` and returns 0;
   - it calls `host.start_workflow(PurePosixPath(host.pipeline_files(config)[0].path).name, config.git.development_branch, {INPUT: version})`. An `SEGitHostRefusedError` or an `SEGitHostNotFoundError` raises `SEReleaseWorkflowRefused`, naming the pipeline path and `UPGRADE`. A `Degradation` is printed with its `instead`, and it returns 0;
   - it follows with `host.follow_run(run)` every `FOLLOW_INTERVAL_S` until the run's state is final or `FOLLOW_TIMEOUT_S` passes (a time-out says the release continues on the host and returns 0). It prints the run's state and address. A failed run raises `SEReleaseSuiteFailed` with the run's address.

Modules used:
- `hscaffold.module.board.release.version.version.ReleaseVersions`
- `hscaffold.module.board.release.history.history.ReleaseHistory`
- `hscaffold.module.board.release.suite.suite.ReleaseSuites`
- `hscaffold.module.board.release.report.report.ReleaseReports`
- `hscaffold.module.board.release.document.document.ReleaseDocuments`
- the errors of `hscaffold.module.board.release.exception`: `SEReleaseReserved`, `SEReleaseVersionRefused`, `SEReleaseCredentialMissing`, `SEReleaseBranchNotPushed`, `SEReleaseWorkflowRefused`, `SEReleaseSuiteFailed` and `SEReleaseReportMissing`
- `ConfirmPrompt` (`hscaffold.core.terminal.prompt.confirm`), `ConfirmAnswer` (`hscaffold.core.terminal.prompt.enums`) and `SETerminalNonInteractiveError` (`hscaffold.core.terminal.exception`, read as no)
- `GitCaller` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`)

Test helpers: `tests/module/board/release/release/stand_in_host.py` holds `class StandInHost(GitHostAdapter)`, and `tests/module/board/release/sample_release.py` holds `class SampleRelease` with `create(self, root: Path) -> Path`.

### <a id="k12"></a>K12: The hscaffold release command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K06](#k06), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/board/release.py`
- `src/hscaffold/command/board/board.py`

**Done when:** `uv run pytest tests/command/board -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Create the command class of `hscaffold release [<version>] [--dry-run]`, with a hidden `--local` that the host's release job uses, and register it at the top level from `BoardCommand.register`, so that the tests of K06 pass. It applies:
- [📝 UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the trigger, the commands and A1;
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

The command class holds no logic (no branch, loop, `try`, `with` or comprehension: the `command-logic` convention). It calls `ReleaseFlow` and leaves with its code, as `src/hscaffold/command/board/branches.py` does. Typer is imported only in `command/`.

**Do not touch `src/hscaffold/command/hscaffold.py`**, which ticket T7.01 holds. The root application reaches the new command because `HscaffoldCommand.application()` already calls `BoardCommand().register(app)` with the root app. Keep the `board` group and its commands unchanged. Follow AGENT.md: docstrings, the logger as the last argument, the `Attributes:` list.

Interface (the tests and the code meet on it): `hscaffold/command/board/release.py`: `class ReleaseCommand(LifecycleCommand)`, where `LifecycleCommand` is `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` and gives `_roots().project` and `_leave(ctx, code)`. It holds no logic.

Class constants:
- `NAME: ClassVar[str] = "release"`
- `HELP: ClassVar[str]`
- `VERSION_HELP: ClassVar[str]`
- `DRY_RUN_HELP: ClassVar[str]`
- `LOCAL_HELP: ClassVar[str]`

Methods:
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def register(self, app: typer.Typer) -> None` adds the top-level command `release` to the root application: `app.command(name=self.NAME, help=self.HELP)(self.release)`.
- `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)] = None, dry_run: Annotated[bool, typer.Option("--dry-run", help=ReleaseCommand.DRY_RUN_HELP)] = False, local: Annotated[bool, typer.Option("--local", help=ReleaseCommand.LOCAL_HELP, hidden=True)] = False) -> None` runs `code = asyncio.run(ReleaseFlow(self._roots().project, version, dry_run, local).release())`, then `self._leave(ctx, code)`.

`hscaffold/command/board/board.py`: `BoardCommand` gains the attribute `release (ReleaseCommand)`, built in `__init__`. Its `register(app)` calls `self.release.register(app)` on the root application before it adds the `board` group.

`ReleaseFlow` is `hscaffold.module.board.release.release.ReleaseFlow`, with `__init__(root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host=None, packs=None, console=None, logger=None)` and `async release() -> int`.

The `SE` errors end the process through `ErrorReport.guard`: `SEReleaseVersionRefused` exits 2, and the other `SEReleaseError` errors exit 1.

### <a id="k13"></a>K13: READMEs, graphs and adapter pages for the release

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/module/board/.graphify/`
- `src/hscaffold/model/module/board/README.md`
- `src/hscaffold/model/module/board/.graphify/`
- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`
- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/module/setup/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`
- `docs/technical/adapters/github.md`
- `docs/technical/adapters/gitlab.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `--folder src/hscaffold/model/module/board`, `--folder src/hscaffold/command`, `--folder src/hscaffold/module/setup` and `--folder src/hscaffold/conf` each print nothing.

**Brief:**

Update the READMEs of the folders whose code this ticket changed, and redraw their graphs (TKT-29, the `readme` skill in `.claude/skills/readme/`). The ticket applies [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md), [E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), in [the repository layout](docs/specs/03-technical/repository-layout.md).

READMEs:
- `src/hscaffold/module/board/README.md`: the release flow (`release/`: version, history, suite, report, document, exception), with a Mermaid diagram of plain Git against a host and how a re-run does nothing twice.
- `src/hscaffold/model/module/board/README.md`: the models `ReleaseChange`, `SuiteResult` and `ReleaseRecord`, and the enums.
- `src/hscaffold/command/README.md`: the top-level `hscaffold release [<version>] [--dry-run]`, registered by `BoardCommand`, and the hidden `--local` the host's release job runs.
- `src/hscaffold/module/setup/README.md`: `PipelineRender` fills the `release.yml` part into each host's pipeline.
- `src/hscaffold/conf/README.md`: the new templates `templates/board/release/` and `templates/adapter/git/<host>/pipeline/release.yml`.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Adapter pages: in `docs/technical/adapters/github.md` ("Operations reserved to a person") and `docs/technical/adapters/gitlab.md` ("CI pipeline"), replace "the release job is not yet in the pipeline / not rendered yet" with how it is rendered now.

Leave the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/extension/...`) alone: `ticket_tree.py integrate` redraws them. Never edit `docs/specs/`.

British English, no em dash. Every link is relative and works.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the release models (enums, change, suite result, record)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/release/test_enums.py",
      "tests/model/module/board/release/change/test_change.py",
      "tests/model/module/board/release/suite/test_suite.py",
      "tests/model/module/board/release/record/test_record.py"
    ],
    "brief": "Write the tests of the Pydantic models of a release, before the code. They apply the record of [E-F6-03 Release](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md) (fields, lifecycle states, the verdict `passed` only when every suite passed, the tag `v<version>` and the branch `release/<version>`) and [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md). The layout follows [the repository layout](docs/specs/03-technical/repository-layout.md) and AGENT.md (Tests, Pydantic models).\n\nFiles:\n- `test_enums.py` holds one `TestEnums` class. It checks the members and values of `ChangeKind`, `ReleaseOutcome` and `ReleaseState`, and that every value is kebab-case.\n- `change/test_change.py` holds `TestReleaseChange`.\n- `suite/test_suite.py` holds `TestSuiteResult`.\n- `record/test_record.py` holds `TestReleaseRecord`.\n\nEach model class has the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised: bool where a number is expected, negative counts, empty strings, a non x.y.z version, a tag other than `v<version>`, a branch other than `release/<version>`, a verdict `passed` with a suite that has failures, no suite), `test_rejects_unknown_keys` and `test_round_trip`. Assert the exact `SE` exception, imported from the `exception` package of each model.\n\nConstruct the models with their Python field names. The round trip is `Model.model_validate(model.model_dump(by_alias=True))`.\n\nNo `__init__.py`, no `unittest.mock`, no async test. The tests must fail now (ImportError) and pass once K07 lands.\n\nInterface (the tests and the code meet on it): Package `hscaffold.model.module.board.release`. It holds Pydantic models only: they import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Every exception is built as `SEError(cause: str, action: str)`, the signature of the `SE` roots, and the model exceptions subclass `SEInvalidModelException` of `hscaffold.core.exception`.\n\n`hscaffold/model/module/board/release/enums.py`, with `@unique` StrEnums sorted by name:\n- `ChangeKind(StrEnum)`: `BUGFIX = \"bugfix\"`, `FEATURE = \"feature\"`, `HOTFIX = \"hotfix\"`, `OTHER = \"other\"`, `RELEASE = \"release\"`.\n- `ReleaseOutcome(StrEnum)`: `FAILED = \"failed\"`, `PASSED = \"passed\"`.\n- `ReleaseState(StrEnum)`: `FAILED = \"failed\"`, `MERGED = \"merged\"`, `PUBLISHED = \"published\"`, `REQUESTED = \"requested\"`, `RETURNED = \"returned\"`, `TAGGED = \"tagged\"`, `TESTING = \"testing\"`, `WRITTEN = \"written\"`.\n\n`hscaffold/model/module/board/release/change/change.py`: `class ReleaseChange(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`:\n- `number: Optional[int] = None`: at least 1, bool refused.\n- `title: str`: stripped, empty refused.\n- `branch: Optional[str] = None`: stripped, an empty string becomes `None`.\n- `kind: ChangeKind = ChangeKind.OTHER`.\n\nIts exceptions are in `change/exception/release_change_exceptions.py`, re-exported by `hscaffold.model.module.board.release.change.exception`: `SEInvalidReleaseChangeException(SEInvalidModelException)`, then `SEReleaseChangeInvalidBranch`, `SEReleaseChangeInvalidKind`, `SEReleaseChangeInvalidNumber` and `SEReleaseChangeInvalidTitle`, each a subclass of `SEInvalidReleaseChangeException`.\n\n`hscaffold/model/module/board/release/suite/suite.py`: `class SuiteResult(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `name: str`: stripped, empty refused.\n- `passed: int = 0`, `failed: int = 0`, `skipped: int = 0`: at least 0, bool refused.\n- `time_s: float = Field(default=0.0, alias=\"time-s\")`: at least 0, bool refused.\n\nIts exceptions are in `suite/exception/suite_result_exceptions.py`, re-exported by `hscaffold.model.module.board.release.suite.exception`: `SEInvalidSuiteResultException(SEInvalidModelException)`, then `SESuiteResultInvalidCount`, `SESuiteResultInvalidName` and `SESuiteResultInvalidTime`.\n\n`hscaffold/model/module/board/release/record/record.py`: `class ReleaseRecord(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `version: str`: `x.y.z`, digits only, no leading `v`.\n- `tag: str`: must equal `\"v\" + version`.\n- `branch: str`: must equal `\"release/\" + version`.\n- `from_commit: str = Field(alias=\"from-commit\")`: non-empty.\n- `last_tag: Optional[str] = Field(default=None, alias=\"last-tag\")`.\n- `started_by: Optional[str] = Field(default=None, alias=\"started-by\")`.\n- `suites: List[SuiteResult]`: at least one.\n- `verdict: ReleaseOutcome`: `PASSED` only when every suite has `failed == 0`, checked in `@model_validator(mode=\"after\")`.\n- `changes: List[ReleaseChange] = []`.\n- `notes_path: str = Field(alias=\"notes-path\")`, `report_path: str = Field(alias=\"report-path\")` and `raw_reports_dir: str = Field(alias=\"raw-reports-dir\")`: non-empty relative POSIX paths.\n- `pull_requests: List[int] = Field(default=[], alias=\"pull-requests\")`.\n- `state: ReleaseState = ReleaseState.REQUESTED`.\n\nThe field-to-check pairing is: `version` and the version part of `tag` give `SEReleaseRecordInvalidVersion` or `SEReleaseRecordInvalidTag`; `branch` gives `SEReleaseRecordInvalidBranch`; `from_commit` gives `SEReleaseRecordInvalidCommit`; the paths give `SEReleaseRecordInvalidPath`; an empty `suites` gives `SEReleaseRecordInvalidSuites`; the verdict check gives `SEReleaseRecordInvalidVerdict`.\n\nIts exceptions are in `record/exception/release_record_exceptions.py`, re-exported by `hscaffold.model.module.board.release.record.exception`: `SEInvalidReleaseRecordException(SEInvalidModelException)`, then `SEReleaseRecordInvalidBranch`, `SEReleaseRecordInvalidCommit`, `SEReleaseRecordInvalidPath`, `SEReleaseRecordInvalidSuites`, `SEReleaseRecordInvalidTag`, `SEReleaseRecordInvalidVerdict` and `SEReleaseRecordInvalidVersion`.",
    "done_when": "`uv run pytest tests/model/module/board/release -n 2` is collected and fails only because the modules do not exist yet. `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Package `hscaffold.model.module.board.release`. It holds Pydantic models only: they import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Every exception is built as `SEError(cause: str, action: str)`, the signature of the `SE` roots, and the model exceptions subclass `SEInvalidModelException` of `hscaffold.core.exception`.\n\n`hscaffold/model/module/board/release/enums.py`, with `@unique` StrEnums sorted by name:\n- `ChangeKind(StrEnum)`: `BUGFIX = \"bugfix\"`, `FEATURE = \"feature\"`, `HOTFIX = \"hotfix\"`, `OTHER = \"other\"`, `RELEASE = \"release\"`.\n- `ReleaseOutcome(StrEnum)`: `FAILED = \"failed\"`, `PASSED = \"passed\"`.\n- `ReleaseState(StrEnum)`: `FAILED = \"failed\"`, `MERGED = \"merged\"`, `PUBLISHED = \"published\"`, `REQUESTED = \"requested\"`, `RETURNED = \"returned\"`, `TAGGED = \"tagged\"`, `TESTING = \"testing\"`, `WRITTEN = \"written\"`.\n\n`hscaffold/model/module/board/release/change/change.py`: `class ReleaseChange(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`:\n- `number: Optional[int] = None`: at least 1, bool refused.\n- `title: str`: stripped, empty refused.\n- `branch: Optional[str] = None`: stripped, an empty string becomes `None`.\n- `kind: ChangeKind = ChangeKind.OTHER`.\n\nIts exceptions are in `change/exception/release_change_exceptions.py`, re-exported by `hscaffold.model.module.board.release.change.exception`: `SEInvalidReleaseChangeException(SEInvalidModelException)`, then `SEReleaseChangeInvalidBranch`, `SEReleaseChangeInvalidKind`, `SEReleaseChangeInvalidNumber` and `SEReleaseChangeInvalidTitle`, each a subclass of `SEInvalidReleaseChangeException`.\n\n`hscaffold/model/module/board/release/suite/suite.py`: `class SuiteResult(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `name: str`: stripped, empty refused.\n- `passed: int = 0`, `failed: int = 0`, `skipped: int = 0`: at least 0, bool refused.\n- `time_s: float = Field(default=0.0, alias=\"time-s\")`: at least 0, bool refused.\n\nIts exceptions are in `suite/exception/suite_result_exceptions.py`, re-exported by `hscaffold.model.module.board.release.suite.exception`: `SEInvalidSuiteResultException(SEInvalidModelException)`, then `SESuiteResultInvalidCount`, `SESuiteResultInvalidName` and `SESuiteResultInvalidTime`.\n\n`hscaffold/model/module/board/release/record/record.py`: `class ReleaseRecord(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `version: str`: `x.y.z`, digits only, no leading `v`.\n- `tag: str`: must equal `\"v\" + version`.\n- `branch: str`: must equal `\"release/\" + version`.\n- `from_commit: str = Field(alias=\"from-commit\")`: non-empty.\n- `last_tag: Optional[str] = Field(default=None, alias=\"last-tag\")`.\n- `started_by: Optional[str] = Field(default=None, alias=\"started-by\")`.\n- `suites: List[SuiteResult]`: at least one.\n- `verdict: ReleaseOutcome`: `PASSED` only when every suite has `failed == 0`, checked in `@model_validator(mode=\"after\")`.\n- `changes: List[ReleaseChange] = []`.\n- `notes_path: str = Field(alias=\"notes-path\")`, `report_path: str = Field(alias=\"report-path\")` and `raw_reports_dir: str = Field(alias=\"raw-reports-dir\")`: non-empty relative POSIX paths.\n- `pull_requests: List[int] = Field(default=[], alias=\"pull-requests\")`.\n- `state: ReleaseState = ReleaseState.REQUESTED`.\n\nThe field-to-check pairing is: `version` and the version part of `tag` give `SEReleaseRecordInvalidVersion` or `SEReleaseRecordInvalidTag`; `branch` gives `SEReleaseRecordInvalidBranch`; `from_commit` gives `SEReleaseRecordInvalidCommit`; the paths give `SEReleaseRecordInvalidPath`; an empty `suites` gives `SEReleaseRecordInvalidSuites`; the verdict check gives `SEReleaseRecordInvalidVerdict`.\n\nIts exceptions are in `record/exception/release_record_exceptions.py`, re-exported by `hscaffold.model.module.board.release.record.exception`: `SEInvalidReleaseRecordException(SEInvalidModelException)`, then `SEReleaseRecordInvalidBranch`, `SEReleaseRecordInvalidCommit`, `SEReleaseRecordInvalidPath`, `SEReleaseRecordInvalidSuites`, `SEReleaseRecordInvalidTag`, `SEReleaseRecordInvalidVerdict` and `SEReleaseRecordInvalidVersion`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the release errors, the version choice and the Git history",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/sample_release.py",
      "tests/module/board/release/exception/test_release_errors.py",
      "tests/module/board/release/version/test_version.py",
      "tests/module/board/release/history/test_history.py"
    ],
    "brief": "Write the tests of the release errors, the version rules and the reading of the Git history, before the code. They apply:\n- [UC-F6-06 Release a version](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): main flow step 3 (the next minor after the last `v*` tag, `0.1.0` first), A5 (a version at or below a tag is refused) and acceptance criteria 7 and 8;\n- [E-F6-03 Release](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): the version format, and the refusal naming the tag it clashes with;\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md).\n\nFiles:\n- `sample_release.py` holds one helper class `SampleRelease`, shared by the flow tests of K04 (written in the same wave against the same pinned interface). `create(self, root: Path) -> Path` makes a real Git repository with:\n  - the branches `main` and `develop`;\n  - a tag `v1.1.0` on an early commit;\n  - after the tag, three merge commits on `develop`: one from `feature/T1.01` with subject `T1.01: merge feature/T1.01 into develop (#11)`, one from `bugfix/fix-login` with subject `Merge pull request #12 from owner/bugfix/fix-login` and body `Fix the login`, and one from `other-work` with subject `Merge branch other-work (#13)`;\n  - `harness.yaml` with `git.host: plain`, main branch `main` and development branch `develop`.\n\n  Run Git with `subprocess.run([...], check=True)` and set `user.name` and `user.email` locally. Look at `tests/core/git/sample_repository.py` and reuse its `SampleRepository` when it fits.\n- `exception/test_release_errors.py` holds `TestReleaseErrors`. It checks that every error subclasses `SEReleaseError`, which subclasses `SEError`, plus their exit codes (`SEReleaseVersionRefused` is `ExitCode.USAGE`, the others `ExitCode.FAILURE`) and that `__all__` is sorted.\n- `version/test_version.py` holds `TestReleaseVersions`, parametrised on:\n  - parse;\n  - `last_tag` with tags that are not versions and numeric order (`v1.10.0` > `v1.9.0`);\n  - `choose` with no version: the next minor after the last tag (`1.3.0` after `v1.2.4`), `0.1.0` with no tag;\n  - `choose` with a version above the last tag;\n  - refusals at or below a tag, where the message names the clashing tag.\n- `history/test_history.py` holds `TestReleaseHistory`, on `SampleRelease`:\n  - `tags` lists `v1.1.0`;\n  - `changes(\"v1.1.0\", \"develop\")` gives the three merges oldest first, with numbers 11, 12 and 13, kinds feature, bugfix and other, and the title of the GitHub merge taken from its body;\n  - `changes(None, ...)` includes every merge;\n  - `head` of a missing branch raises `SEReleaseBranchNotPushed`;\n  - `pushed` is false with no remote, and true after a push to a local bare remote.\n\nAsync methods run through `asyncio.run` inside sync tests (async-test convention). There are no mocks.\n\nInterface (the tests and the code meet on it): `hscaffold/module/board/release/exception/release_errors.py`, re-exported by `hscaffold.module.board.release.exception` with a sorted `__all__`. Every error is built as `SEError(cause: str, action: str)`:\n- `SEReleaseError(SEError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, where `ExitCode` comes from `hscaffold.core.exception.enums`.\n- `SEReleaseBranchNotPushed(SEReleaseError)`\n- `SEReleaseCredentialMissing(SEReleaseError)`\n- `SEReleaseReportMissing(SEReleaseError)`\n- `SEReleaseReserved(SEReleaseError)`\n- `SEReleaseSuiteFailed(SEReleaseError)`\n- `SEReleaseVersionRefused(SEReleaseError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`\n- `SEReleaseWorkflowRefused(SEReleaseError)`\n\n`hscaffold/module/board/release/version/version.py`: `class ReleaseVersions`\n- `FIRST_VERSION: ClassVar[str] = \"0.1.0\"`\n- `TAG_PREFIX: ClassVar[str] = \"v\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def parse(self, text: str) -> Tuple[int, int, int]` raises `SEReleaseVersionRefused` when the text is not three dot-separated runs of digits (a leading `v` is refused).\n- `def last_tag(self, tags: Sequence[str]) -> Optional[str]` gives the highest `v<x.y.z>` tag in numeric order. Other tags are ignored, and it gives `None` when no tag matches.\n- `def choose(self, wanted: Optional[str], tags: Sequence[str]) -> str` gives the version text. It gives `wanted` when it is above every `v` tag. With `None`, it gives the next minor after the last tag (`x.(y+1).0`), or `FIRST_VERSION` when there is no tag. It raises `SEReleaseVersionRefused` when `wanted` is malformed or at or below an existing tag, with a message naming the tag it clashes with: the equal tag, else the last tag.\n\n`hscaffold/module/board/release/history/history.py`: `class ReleaseHistory`\n- `KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]] = {\"bugfix/\": ChangeKind.BUGFIX, \"feature/\": ChangeKind.FEATURE, \"hotfix/\": ChangeKind.HOTFIX, \"release/\": ChangeKind.RELEASE}`\n- `GIT_TIMEOUT_S: ClassVar[int] = 120`\n- `REMOTE: ClassVar[str] = \"origin\"`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `async def tags(self) -> List[str]` gives the tags matching `v*`.\n- `async def head(self, branch: str) -> str` gives the commit of a local branch, and raises `SEReleaseBranchNotPushed` when the branch does not exist.\n- `async def pushed(self, branch: str) -> bool` is `True` only when `origin/<branch>` exists and points to the local branch's commit.\n- `async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]` gives the merge commits reachable from `branch` and not from `since` (all of them when `None`), oldest first. In each:\n  - `number` is the first `#<digits>` of the subject or the body;\n  - `branch` is the first `(feature|bugfix|hotfix|release)/<name>` found in the subject;\n  - `kind` comes from `KIND_PREFIXES`, `ChangeKind.OTHER` when none matches;\n  - `title` is the first non-empty body line when the subject starts with `Merge pull request`, else the subject.\n\nGit runs through `hscaffold.core.git.command.factory.factory.GitCommandFactory(executable, arguments, folder, timeout_s).create()`, then `await command.execute()`.\n\n`ChangeKind` is in `hscaffold.model.module.board.release.enums`, and `ReleaseChange` is `hscaffold.model.module.board.release.change.change.ReleaseChange` (fields `number: Optional[int]`, `title: str`, `branch: Optional[str]`, `kind: ChangeKind`).\n\nTest helper `tests/module/board/release/sample_release.py`: `class SampleRelease` with `def create(self, root: Path) -> Path`.",
    "done_when": "`uv run pytest tests/module/board/release/exception tests/module/board/release/version tests/module/board/release/history -n 2` fails only on the missing modules. `uv run pytest tests/convention -n 2` passes on the new files.",
    "interface": "`hscaffold/module/board/release/exception/release_errors.py`, re-exported by `hscaffold.module.board.release.exception` with a sorted `__all__`. Every error is built as `SEError(cause: str, action: str)`:\n- `SEReleaseError(SEError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, where `ExitCode` comes from `hscaffold.core.exception.enums`.\n- `SEReleaseBranchNotPushed(SEReleaseError)`\n- `SEReleaseCredentialMissing(SEReleaseError)`\n- `SEReleaseReportMissing(SEReleaseError)`\n- `SEReleaseReserved(SEReleaseError)`\n- `SEReleaseSuiteFailed(SEReleaseError)`\n- `SEReleaseVersionRefused(SEReleaseError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`\n- `SEReleaseWorkflowRefused(SEReleaseError)`\n\n`hscaffold/module/board/release/version/version.py`: `class ReleaseVersions`\n- `FIRST_VERSION: ClassVar[str] = \"0.1.0\"`\n- `TAG_PREFIX: ClassVar[str] = \"v\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def parse(self, text: str) -> Tuple[int, int, int]` raises `SEReleaseVersionRefused` when the text is not three dot-separated runs of digits (a leading `v` is refused).\n- `def last_tag(self, tags: Sequence[str]) -> Optional[str]` gives the highest `v<x.y.z>` tag in numeric order. Other tags are ignored, and it gives `None` when no tag matches.\n- `def choose(self, wanted: Optional[str], tags: Sequence[str]) -> str` gives the version text. It gives `wanted` when it is above every `v` tag. With `None`, it gives the next minor after the last tag (`x.(y+1).0`), or `FIRST_VERSION` when there is no tag. It raises `SEReleaseVersionRefused` when `wanted` is malformed or at or below an existing tag, with a message naming the tag it clashes with: the equal tag, else the last tag.\n\n`hscaffold/module/board/release/history/history.py`: `class ReleaseHistory`\n- `KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]] = {\"bugfix/\": ChangeKind.BUGFIX, \"feature/\": ChangeKind.FEATURE, \"hotfix/\": ChangeKind.HOTFIX, \"release/\": ChangeKind.RELEASE}`\n- `GIT_TIMEOUT_S: ClassVar[int] = 120`\n- `REMOTE: ClassVar[str] = \"origin\"`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `async def tags(self) -> List[str]` gives the tags matching `v*`.\n- `async def head(self, branch: str) -> str` gives the commit of a local branch, and raises `SEReleaseBranchNotPushed` when the branch does not exist.\n- `async def pushed(self, branch: str) -> bool` is `True` only when `origin/<branch>` exists and points to the local branch's commit.\n- `async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]` gives the merge commits reachable from `branch` and not from `since` (all of them when `None`), oldest first. In each:\n  - `number` is the first `#<digits>` of the subject or the body;\n  - `branch` is the first `(feature|bugfix|hotfix|release)/<name>` found in the subject;\n  - `kind` comes from `KIND_PREFIXES`, `ChangeKind.OTHER` when none matches;\n  - `title` is the first non-empty body line when the subject starts with `Merge pull request`, else the subject.\n\nGit runs through `hscaffold.core.git.command.factory.factory.GitCommandFactory(executable, arguments, folder, timeout_s).create()`, then `await command.execute()`.\n\n`ChangeKind` is in `hscaffold.model.module.board.release.enums`, and `ReleaseChange` is `hscaffold.model.module.board.release.change.change.ReleaseChange` (fields `number: Optional[int]`, `title: str`, `branch: Optional[str]`, `kind: ChangeKind`).\n\nTest helper `tests/module/board/release/sample_release.py`: `class SampleRelease` with `def create(self, root: Path) -> Path`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the local suite run, the JUnit reports and the release documents",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/suite/test_suite.py",
      "tests/module/board/release/report/test_report.py",
      "tests/module/board/release/document/test_document.py"
    ],
    "brief": "Write the tests of the local run of the suites, the reader of their reports and the writer of the changelog, the release notes and the test report, before the code. They apply:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): step 7, A2, error flow 7a, \"Files written\", and acceptance criteria 1, 9 and 11;\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): no release without its test reports;\n- [E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): the paths and the format;\n- the budget [Platforms](docs/specs/05-non-functional/platforms.md): identical bytes, LF only.\n\nFiles:\n- `suite/test_suite.py` holds `TestReleaseSuites`. Use the stand-in pack set `tests/module/setup/init/summary/stand_in_pack_set.py` (`StandInPackSet`) and `tests/module/setup/generation/pipeline/step_pack.py` (`StepPack`) with steps that run `sys.executable -c ...`, so that they work on Windows, macOS and Linux. Check:\n  - one JUnit file per suite in the given folder, one testcase per step;\n  - a failing step gives a failure element and stops its suite;\n  - nothing is written under the root;\n  - the names that are returned.\n- `report/test_report.py` holds `TestReleaseReports`. Check:\n  - counts read from `<testsuites>` and from `<testsuite>` roots (`failures` plus `errors` count as failed);\n  - a missing or unreadable file raises `SEReleaseReportMissing` naming the suite;\n  - `verdict`.\n- `document/test_document.py` holds `TestReleaseDocuments`. Check:\n  - `paths`;\n  - the changelog section grouping the changes by kind;\n  - `write` creating `CHANGELOG.md` with its title, `docs/releases/v<version>/RELEASE_NOTES.md`, `TEST_REPORT.md` (one row per suite and the verdict) and `tests/<suite>.xml`;\n  - a second `write` of the same version giving the same bytes, with the section never doubled;\n  - an older section kept below the new one;\n  - a missing report (`SEReleaseReportMissing`) and a failed verdict (`SEReleaseSuiteFailed`) each leaving the tree unchanged (compare the bytes of every file before and after);\n  - no `\\r` in any written file.\n\nRun the async methods through `asyncio.run`. There are no mocks.\n\nInterface (the tests and the code meet on it): `hscaffold/module/board/release/suite/suite.py`: `class ReleaseSuites`\n- `REPORT_SUFFIX: ClassVar[str] = \".xml\"`\n- `def __init__(self, root: Path, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, where `PackSet` is `hscaffold.module.setup.generation.pack.set.PackSet`.\n- `async def run(self, config: HarnessConfig, folder: Path) -> List[str]`. For each pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, and for each of its folders (`packs.folders(config, pack)`), it runs every step (`CiStep.arguments`, in `root / folder / step.working_folder`) through `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv, cwd).create()`, then `await command.execute()`.\n  - The suite's name is the pack id (`pack.describe().id`), and `<id>-<n>` for its n-th folder from the second on.\n  - A suite stops at its first failing step.\n  - It writes one JUnit XML file per suite, `folder / f\"{suite}.xml\"`, with one testcase per step that ran, its time, and a `failure` element for a non-zero exit.\n  - It returns the suite names in order, and writes nothing under `root`.\n\n`hscaffold/module/board/release/report/report.py`: `class ReleaseReports`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]` parses `folder / f\"{suite}.xml\"` (root `<testsuites>` or `<testsuite>`) with `xml.etree.ElementTree`, in the order of `suites`:\n  - `passed = tests - failed - skipped`;\n  - `failed = failures + errors`;\n  - `time_s` is the `time` attribute, summed over the testsuites.\n\n  It raises `SEReleaseReportMissing` naming the suite when a file is missing or cannot be parsed.\n- `def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome` gives `PASSED` when every result has `failed == 0`, else `FAILED`.\n\n`hscaffold/module/board/release/document/document.py`: `class ReleaseDocuments`\n- `CHANGELOG_FILE: ClassVar[str] = \"CHANGELOG.md\"`\n- `CHANGELOG_TITLE: ClassVar[str] = \"# Changelog\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n- `NOTES_FILE: ClassVar[str] = \"RELEASE_NOTES.md\"`\n- `REPORT_FILE: ClassVar[str] = \"TEST_REPORT.md\"`\n- `RAW_FOLDER: ClassVar[str] = \"tests\"`\n- `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"board\", \"release\")`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `def paths(self, version: str) -> Tuple[str, str, str]` gives the relative POSIX paths `docs/releases/v<version>/RELEASE_NOTES.md`, `docs/releases/v<version>/TEST_REPORT.md` and `docs/releases/v<version>/tests/`.\n- `def changelog_section(self, record: ReleaseRecord) -> str` gives `## v<version>`, then one `### <kind value>` heading per `ChangeKind` present, in the enum's order, each with one line `- <title> (#<number>)` per change (`- <title>` when there is no number).\n- `def write(self, record: ReleaseRecord, reports: Path) -> List[str]`:\n  - Before writing anything, it raises `SEReleaseReportMissing` when a suite of `record.suites` has no `reports / f\"{name}.xml\"`, and `SEReleaseSuiteFailed` when `record.verdict` is `ReleaseOutcome.FAILED`.\n  - It writes `CHANGELOG.md` with `CHANGELOG_TITLE` first and the new section right below it. A section of the same version is replaced, never doubled, and older sections are kept.\n  - It writes the notes (the version, the last tag, the changes and the test summary) and the test report (one row per suite with passed, failed, skipped and time, then the verdict).\n  - It copies every report to the raw folder.\n  - Every text is UTF-8 with LF only. It returns the written relative POSIX paths, sorted.\n  - The texts are filled from `src/hscaffold/conf/templates/board/release/changelog.md`, `notes.md` and `report.md` through `hscaffold.engine.managed.file.template.template.TemplateRenderer().fill(path, values)`, found with `hscaffold.core.config.app.file.AppConfigFile().templates(*TEMPLATE_OWNER)`.\n\nModels used: `SuiteResult` (`hscaffold.model.module.board.release.suite.suite`: `name`, `passed`, `failed`, `skipped`, `time_s`), `ReleaseRecord` (`hscaffold.model.module.board.release.record.record`: `version`, `tag`, `branch`, `from_commit`, `last_tag`, `started_by`, `suites`, `verdict`, `changes`, `notes_path`, `report_path`, `raw_reports_dir`, `pull_requests`, `state`), and `ReleaseOutcome` and `ChangeKind` (`hscaffold.model.module.board.release.enums`).\n\nErrors come from `hscaffold.module.board.release.exception`: `SEReleaseReportMissing` and `SEReleaseSuiteFailed`, each built as `(cause: str, action: str)`.",
    "done_when": "`uv run pytest tests/module/board/release/suite tests/module/board/release/report tests/module/board/release/document -n 2` fails only on the missing modules. `uv run pytest tests/convention -n 2` passes on the new files.",
    "interface": "`hscaffold/module/board/release/suite/suite.py`: `class ReleaseSuites`\n- `REPORT_SUFFIX: ClassVar[str] = \".xml\"`\n- `def __init__(self, root: Path, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, where `PackSet` is `hscaffold.module.setup.generation.pack.set.PackSet`.\n- `async def run(self, config: HarnessConfig, folder: Path) -> List[str]`. For each pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, and for each of its folders (`packs.folders(config, pack)`), it runs every step (`CiStep.arguments`, in `root / folder / step.working_folder`) through `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv, cwd).create()`, then `await command.execute()`.\n  - The suite's name is the pack id (`pack.describe().id`), and `<id>-<n>` for its n-th folder from the second on.\n  - A suite stops at its first failing step.\n  - It writes one JUnit XML file per suite, `folder / f\"{suite}.xml\"`, with one testcase per step that ran, its time, and a `failure` element for a non-zero exit.\n  - It returns the suite names in order, and writes nothing under `root`.\n\n`hscaffold/module/board/release/report/report.py`: `class ReleaseReports`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]` parses `folder / f\"{suite}.xml\"` (root `<testsuites>` or `<testsuite>`) with `xml.etree.ElementTree`, in the order of `suites`:\n  - `passed = tests - failed - skipped`;\n  - `failed = failures + errors`;\n  - `time_s` is the `time` attribute, summed over the testsuites.\n\n  It raises `SEReleaseReportMissing` naming the suite when a file is missing or cannot be parsed.\n- `def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome` gives `PASSED` when every result has `failed == 0`, else `FAILED`.\n\n`hscaffold/module/board/release/document/document.py`: `class ReleaseDocuments`\n- `CHANGELOG_FILE: ClassVar[str] = \"CHANGELOG.md\"`\n- `CHANGELOG_TITLE: ClassVar[str] = \"# Changelog\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n- `NOTES_FILE: ClassVar[str] = \"RELEASE_NOTES.md\"`\n- `REPORT_FILE: ClassVar[str] = \"TEST_REPORT.md\"`\n- `RAW_FOLDER: ClassVar[str] = \"tests\"`\n- `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"board\", \"release\")`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `def paths(self, version: str) -> Tuple[str, str, str]` gives the relative POSIX paths `docs/releases/v<version>/RELEASE_NOTES.md`, `docs/releases/v<version>/TEST_REPORT.md` and `docs/releases/v<version>/tests/`.\n- `def changelog_section(self, record: ReleaseRecord) -> str` gives `## v<version>`, then one `### <kind value>` heading per `ChangeKind` present, in the enum's order, each with one line `- <title> (#<number>)` per change (`- <title>` when there is no number).\n- `def write(self, record: ReleaseRecord, reports: Path) -> List[str]`:\n  - Before writing anything, it raises `SEReleaseReportMissing` when a suite of `record.suites` has no `reports / f\"{name}.xml\"`, and `SEReleaseSuiteFailed` when `record.verdict` is `ReleaseOutcome.FAILED`.\n  - It writes `CHANGELOG.md` with `CHANGELOG_TITLE` first and the new section right below it. A section of the same version is replaced, never doubled, and older sections are kept.\n  - It writes the notes (the version, the last tag, the changes and the test summary) and the test report (one row per suite with passed, failed, skipped and time, then the verdict).\n  - It copies every report to the raw folder.\n  - Every text is UTF-8 with LF only. It returns the written relative POSIX paths, sorted.\n  - The texts are filled from `src/hscaffold/conf/templates/board/release/changelog.md`, `notes.md` and `report.md` through `hscaffold.engine.managed.file.template.template.TemplateRenderer().fill(path, values)`, found with `hscaffold.core.config.app.file.AppConfigFile().templates(*TEMPLATE_OWNER)`.\n\nModels used: `SuiteResult` (`hscaffold.model.module.board.release.suite.suite`: `name`, `passed`, `failed`, `skipped`, `time_s`), `ReleaseRecord` (`hscaffold.model.module.board.release.record.record`: `version`, `tag`, `branch`, `from_commit`, `last_tag`, `started_by`, `suites`, `verdict`, `changes`, `notes_path`, `report_path`, `raw_reports_dir`, `pull_requests`, `state`), and `ReleaseOutcome` and `ChangeKind` (`hscaffold.model.module.board.release.enums`).\n\nErrors come from `hscaffold.module.board.release.exception`: `SEReleaseReportMissing` and `SEReleaseSuiteFailed`, each built as `(cause: str, action: str)`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the release flow: local, host, and refusals",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/release/conftest.py",
      "tests/module/board/release/release/stand_in_host.py",
      "tests/module/board/release/release/test_plain.py",
      "tests/module/board/release/release/test_host.py",
      "tests/module/board/release/release/test_refusal.py"
    ],
    "brief": "Write the tests of `ReleaseFlow`, the flow behind `hscaffold release`, before the code. They apply:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the main flow, A1, A2, A5, error flows 2a, 2b, 4a, 5a and 6a, and acceptance criteria 1 to 9;\n- [FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md);\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md);\n- [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md);\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): an agent never starts a release.\n\nBuild the sample with `tests/module/board/release/sample_release.py` (`SampleRelease().create(tmp_path)`). Task K02 writes that helper in the same wave, so do not create or edit it: import it by its full path (`from tests.module.board.release.sample_release import SampleRelease`) and rely on what its pinned interface says it builds: a real Git repository with `main` and `develop`, a tag `v1.1.0` on an early commit, then three merge commits on `develop` (from `feature/T1.01` as #11, from `bugfix/fix-login` as `Merge pull request #12 ...` with body `Fix the login`, and from `other-work` as #13), and `harness.yaml` with `git.host: plain`, main branch `main` and development branch `develop`. Build the packs with `StandInPackSet` and `StepPack` (see `tests/module/setup/generation/pipeline/test_render.py`) whose steps run `sys.executable -c ...`, passing or failing.\n\nFiles:\n- `stand_in_host.py` holds one class `StandInHost(GitHostAdapter)`. It is a real subclass with `ID = \"stand-in\"` and `CAPABILITIES` including `GitHostCapability.WORKFLOWS`, plus a variant flag that removes it. It records every call (`started`, `merged`, `tagged`). Its `pipeline_files` gives `.github/workflows/ci.yml`. Its `check_access` can raise `SEGitHostUnauthorizedError`, its `_start_workflow` can raise `SEGitHostRefusedError` or return a `Degradation`, and its `follow_run` returns a finished run (`CheckState` success or failure, with an address). Read `src/hscaffold/extension/adapter/git/host.py` and `tests/module/board/branch/prune/stand_in_host.py` for the shape.\n- `conftest.py` holds the fixtures: the sample root, a console that can answer the confirmation (see how `tests/module/rule/` drives `ConfirmPrompt` and `TerminalConsole`), and an environment with or without `HSCAFFOLD_AGENT`.\n- `test_plain.py` holds `TestReleasePlain`:\n  - plain host: the files are written (the changelog groups the three merges, the notes, the test report, `tests/*.xml`);\n  - the output lists the pull request, merge, tag and publication as not done and prints the Git commands;\n  - no new tag, no new branch and no commit is made;\n  - a failing suite writes nothing;\n  - a suite that leaves no report writes nothing;\n  - two runs give the same bytes, LF only;\n  - `local=True` on the stand-in host writes the files and starts nothing.\n- `test_host.py` holds `TestReleaseHost`:\n  - with a confirmation, the stand-in host's workflow is started on `develop` with `{\"version\": \"1.2.0\"}` and the name `ci.yml`, and its run is followed;\n  - the address is printed;\n  - a failed run raises `SEReleaseSuiteFailed`, and the stand-in recorded no merge and no tag;\n  - a degradation is printed and the code is 0;\n  - a host refusal raises `SEReleaseWorkflowRefused` naming `.github/workflows/ci.yml` and `hscaffold upgrade`;\n  - the default version is `1.2.0` after `v1.1.0`.\n- `test_refusal.py` holds `TestReleaseRefusal`:\n  - a declined confirmation starts nothing and the code is 0;\n  - `HSCAFFOLD_AGENT` set raises `SEReleaseReserved` and starts nothing;\n  - a version at or below `v1.1.0` raises `SEReleaseVersionRefused` naming `v1.1.0`;\n  - a missing credential raises `SEReleaseCredentialMissing` before anything starts;\n  - a development branch not pushed raises `SEReleaseBranchNotPushed`;\n  - `dry_run` prints the last tag, the version and the number of merged pull requests and starts and writes nothing.\n\nSet `ReleaseFlow.FOLLOW_INTERVAL_S` to 0 with `monkeypatch`. Drive the flow through `asyncio.run` in sync tests. There is no `unittest.mock`.\n\nInterface (the tests and the code meet on it): `hscaffold/module/board/release/release.py`: `class ReleaseFlow(BoardFlow)`, where `BoardFlow` is `hscaffold.module.board.flow.BoardFlow` and gives `root`, `console` and `harness() -> HarnessConfig`.\n\nClass constants:\n- `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n- `CONFIRM_QUESTION: ClassVar[str] = \"Start the release?\"`\n- `DECLINED: ClassVar[str] = \"Nothing started.\"`\n- `FOLLOW_INTERVAL_S: ClassVar[float] = 10.0`\n- `FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0`\n- `INPUT: ClassVar[str] = \"version\"`\n- `NOT_DONE: ClassVar[Tuple[str, ...]] = (\"pull request\", \"merge\", \"tag\", \"publication\")`\n- `UPGRADE: ClassVar[str] = \"hscaffold upgrade\"`\n\n`def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n\n`async def release(self) -> int` returns the exit code: 0 on success, on a dry run, on a declined confirmation, on a degradation and on a follow time-out. It does these steps in order:\n1. `config = self.harness()`.\n2. When `console.probe.environment` holds a non-empty `AGENT_VARIABLE`, it raises `SEReleaseReserved` and starts and writes nothing.\n3. The host is the one given, else `AdapterLookup().git_host(config, GitCaller.PERSON)`.\n4. `ReleaseHistory(root).tags()`, then `ReleaseVersions().last_tag(...)` and `.choose(version, tags)`. A refusal raises `SEReleaseVersionRefused`.\n5. `changes(last_tag, config.git.development_branch)`. It prints the last tag (or none), the version and the number of changes.\n6. With `dry_run`, it returns 0.\n7. **Local** when `local` is set or `GitHostCapability.WORKFLOWS` is not in `host.CAPABILITIES`:\n   - `ReleaseSuites(root, packs).run(config, <a temporary folder>)`, then `ReleaseReports().read(...)`;\n   - it builds `ReleaseRecord` (`from_commit` = the development branch's head, `state` = `WRITTEN`) and calls `ReleaseDocuments(root).write(record, folder)`, which raises `SEReleaseReportMissing` or `SEReleaseSuiteFailed` before writing anything;\n   - it prints the written paths, each step of `NOT_DONE` as not done, and the Git commands a person types (switch to `release/<version>`, add, commit, merge into the main branch, tag `v<version>`, merge back into the development branch, delete the branch);\n   - it never commits, merges, tags or creates a branch itself, and removes its temporary folder.\n8. **Host**:\n   - `host.check_access()`: an `SEGitHostUnauthorizedError` or an `SECredentialError` raises `SEReleaseCredentialMissing`, saying the credential is the person's to create;\n   - `ReleaseHistory.pushed(development branch)` false raises `SEReleaseBranchNotPushed`;\n   - it asks through `ConfirmPrompt(console, CONFIRM_QUESTION, \"--yes\", default=False).ask()`. Any answer but `ConfirmAnswer.YES` prints `DECLINED` and returns 0;\n   - it calls `host.start_workflow(PurePosixPath(host.pipeline_files(config)[0].path).name, config.git.development_branch, {INPUT: version})`. An `SEGitHostRefusedError` or an `SEGitHostNotFoundError` raises `SEReleaseWorkflowRefused`, naming the pipeline path and `UPGRADE`. A `Degradation` is printed with its `instead`, and it returns 0;\n   - it follows with `host.follow_run(run)` every `FOLLOW_INTERVAL_S` until the run's state is final or `FOLLOW_TIMEOUT_S` passes (a time-out says the release continues on the host and returns 0). It prints the run's state and address. A failed run raises `SEReleaseSuiteFailed` with the run's address.\n\nModules used:\n- `hscaffold.module.board.release.version.version.ReleaseVersions`\n- `hscaffold.module.board.release.history.history.ReleaseHistory`\n- `hscaffold.module.board.release.suite.suite.ReleaseSuites`\n- `hscaffold.module.board.release.report.report.ReleaseReports`\n- `hscaffold.module.board.release.document.document.ReleaseDocuments`\n- the errors of `hscaffold.module.board.release.exception`: `SEReleaseReserved`, `SEReleaseVersionRefused`, `SEReleaseCredentialMissing`, `SEReleaseBranchNotPushed`, `SEReleaseWorkflowRefused`, `SEReleaseSuiteFailed` and `SEReleaseReportMissing`\n- `ConfirmPrompt` (`hscaffold.core.terminal.prompt.confirm`), `ConfirmAnswer` (`hscaffold.core.terminal.prompt.enums`) and `SETerminalNonInteractiveError` (`hscaffold.core.terminal.exception`, read as no)\n- `GitCaller` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`)\n\nTest helpers: `tests/module/board/release/release/stand_in_host.py` holds `class StandInHost(GitHostAdapter)`, and `tests/module/board/release/sample_release.py` holds `class SampleRelease` with `create(self, root: Path) -> Path`.",
    "done_when": "`uv run pytest tests/module/board/release/release -n 2` fails only on the missing `ReleaseFlow` (and, until K02 lands, the missing `SampleRelease`). `uv run pytest tests/convention -n 2` passes on the new files.",
    "interface": "`hscaffold/module/board/release/release.py`: `class ReleaseFlow(BoardFlow)`, where `BoardFlow` is `hscaffold.module.board.flow.BoardFlow` and gives `root`, `console` and `harness() -> HarnessConfig`.\n\nClass constants:\n- `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n- `CONFIRM_QUESTION: ClassVar[str] = \"Start the release?\"`\n- `DECLINED: ClassVar[str] = \"Nothing started.\"`\n- `FOLLOW_INTERVAL_S: ClassVar[float] = 10.0`\n- `FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0`\n- `INPUT: ClassVar[str] = \"version\"`\n- `NOT_DONE: ClassVar[Tuple[str, ...]] = (\"pull request\", \"merge\", \"tag\", \"publication\")`\n- `UPGRADE: ClassVar[str] = \"hscaffold upgrade\"`\n\n`def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n\n`async def release(self) -> int` returns the exit code: 0 on success, on a dry run, on a declined confirmation, on a degradation and on a follow time-out. It does these steps in order:\n1. `config = self.harness()`.\n2. When `console.probe.environment` holds a non-empty `AGENT_VARIABLE`, it raises `SEReleaseReserved` and starts and writes nothing.\n3. The host is the one given, else `AdapterLookup().git_host(config, GitCaller.PERSON)`.\n4. `ReleaseHistory(root).tags()`, then `ReleaseVersions().last_tag(...)` and `.choose(version, tags)`. A refusal raises `SEReleaseVersionRefused`.\n5. `changes(last_tag, config.git.development_branch)`. It prints the last tag (or none), the version and the number of changes.\n6. With `dry_run`, it returns 0.\n7. **Local** when `local` is set or `GitHostCapability.WORKFLOWS` is not in `host.CAPABILITIES`:\n   - `ReleaseSuites(root, packs).run(config, <a temporary folder>)`, then `ReleaseReports().read(...)`;\n   - it builds `ReleaseRecord` (`from_commit` = the development branch's head, `state` = `WRITTEN`) and calls `ReleaseDocuments(root).write(record, folder)`, which raises `SEReleaseReportMissing` or `SEReleaseSuiteFailed` before writing anything;\n   - it prints the written paths, each step of `NOT_DONE` as not done, and the Git commands a person types (switch to `release/<version>`, add, commit, merge into the main branch, tag `v<version>`, merge back into the development branch, delete the branch);\n   - it never commits, merges, tags or creates a branch itself, and removes its temporary folder.\n8. **Host**:\n   - `host.check_access()`: an `SEGitHostUnauthorizedError` or an `SECredentialError` raises `SEReleaseCredentialMissing`, saying the credential is the person's to create;\n   - `ReleaseHistory.pushed(development branch)` false raises `SEReleaseBranchNotPushed`;\n   - it asks through `ConfirmPrompt(console, CONFIRM_QUESTION, \"--yes\", default=False).ask()`. Any answer but `ConfirmAnswer.YES` prints `DECLINED` and returns 0;\n   - it calls `host.start_workflow(PurePosixPath(host.pipeline_files(config)[0].path).name, config.git.development_branch, {INPUT: version})`. An `SEGitHostRefusedError` or an `SEGitHostNotFoundError` raises `SEReleaseWorkflowRefused`, naming the pipeline path and `UPGRADE`. A `Degradation` is printed with its `instead`, and it returns 0;\n   - it follows with `host.follow_run(run)` every `FOLLOW_INTERVAL_S` until the run's state is final or `FOLLOW_TIMEOUT_S` passes (a time-out says the release continues on the host and returns 0). It prints the run's state and address. A failed run raises `SEReleaseSuiteFailed` with the run's address.\n\nModules used:\n- `hscaffold.module.board.release.version.version.ReleaseVersions`\n- `hscaffold.module.board.release.history.history.ReleaseHistory`\n- `hscaffold.module.board.release.suite.suite.ReleaseSuites`\n- `hscaffold.module.board.release.report.report.ReleaseReports`\n- `hscaffold.module.board.release.document.document.ReleaseDocuments`\n- the errors of `hscaffold.module.board.release.exception`: `SEReleaseReserved`, `SEReleaseVersionRefused`, `SEReleaseCredentialMissing`, `SEReleaseBranchNotPushed`, `SEReleaseWorkflowRefused`, `SEReleaseSuiteFailed` and `SEReleaseReportMissing`\n- `ConfirmPrompt` (`hscaffold.core.terminal.prompt.confirm`), `ConfirmAnswer` (`hscaffold.core.terminal.prompt.enums`) and `SETerminalNonInteractiveError` (`hscaffold.core.terminal.exception`, read as no)\n- `GitCaller` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`)\n\nTest helpers: `tests/module/board/release/release/stand_in_host.py` holds `class StandInHost(GitHostAdapter)`, and `tests/module/board/release/sample_release.py` holds `class SampleRelease` with `create(self, root: Path) -> Path`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the release job in each host's rendered pipeline",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/generation/pipeline/test_release.py",
      "tests/extension/adapter/git/pipeline/test_release.py"
    ],
    "brief": "Write the tests of the release job rendered into the pipeline file of each Git host, before the code. They apply:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): A3 (GitHub a workflow dispatch, GitLab a pipeline with the version as a variable, Bitbucket a custom pipeline), \"Files written\" (a managed file installed by `init` and `upgrade`), and acceptance criterion 5;\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): every suite runs before the release job;\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nFiles:\n- `tests/module/setup/generation/pipeline/test_release.py` holds `TestPipelineRelease`, rendered the way `test_render.py` beside it does (`PipelineRender(AdapterLookup(), StandInPackSet(packs)).render(config)`, `StepPack`). Parametrised on github, gitlab and bitbucket, check:\n  - each host still gives one path, with origin `(host, \"pipeline/ci.yml\", ManagedFileKind.CI)`;\n  - the YAML holds a release job (GitHub: a job `release` whose `needs` lists every pack job and that runs only on `workflow_dispatch`, with `on.workflow_dispatch.inputs.version`; GitLab: a stage `release` after `checks` and a job in it with a rule on `$version`; Bitbucket: `pipelines.custom.release` with a variable `version`);\n  - the release job runs `hscaffold release` with `--local`;\n  - the release job names the main and development branches of the configuration;\n  - two renders give the same text, LF only.\n- `tests/extension/adapter/git/pipeline/test_release.py` holds `TestReleaseSyntax`. It checks that the rendered pipeline of each host, release job included, passes its host schema the way `test_syntax.py` and `host_schema.py` beside it do. Read them first and reuse `host_schema.py` without changing it.\n\nInterface (the tests and the code meet on it): `hscaffold.module.setup.generation.pipeline.render.PipelineRender` keeps its constructor `(lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None)` and its methods `paths(config: HarnessConfig) -> List[str]` and `render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. It gains these constants:\n- `RELEASE_PART: ClassVar[str] = \"release.yml\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n\nWhen the parts folder of a pipeline file (`(templates folder / file.template).parent`) holds `RELEASE_PART`, `render` fills it with these values:\n- `needs`: a JSON flow list of the job ids in order, such as `[\"python\", \"typescript\"]`;\n- `main-branch`;\n- `development-branch`;\n- `notes-dir`: `NOTES_FOLDER`.\n\nIt passes the result to the pipeline template as the placeholder `release`. When the part is missing, `release` is the empty string. The pipeline file is still one path per host with origin `(host id, \"pipeline/ci.yml\", ManagedFileKind.CI)`.\n\nTemplates: `src/hscaffold/conf/templates/adapter/git/{github,gitlab,bitbucket}/pipeline/release.yml` (new), with `{{ release }}` added to each `pipeline/ci.yml`:\n- **GitHub:** `on.workflow_dispatch.inputs.version` (a required string), and a job `release` with `needs: {{ needs }}` and `if: github.event_name == 'workflow_dispatch'`.\n- **GitLab:** `stages: [checks, release]`, a workflow rule for `$CI_PIPELINE_SOURCE == \"api\"`, and a job in stage `release` with a rule `if: $version`.\n- **Bitbucket:** `pipelines.custom.release`, with the variable `version`, running the check steps and then the release step.\n\nEvery release job runs `hscaffold release <version> --local`. Then it creates `release/<version>`, commits the written files, pushes with the release credential from the host's secrets, and opens the pull request to the main branch with the automerge label. Tag, publication and the way back follow the merge.",
    "done_when": "`uv run pytest tests/module/setup/generation/pipeline/test_release.py tests/extension/adapter/git/pipeline/test_release.py -n 2` fails only because the release job is not rendered yet. The existing `test_render.py` and `test_syntax.py` are unchanged.",
    "interface": "`hscaffold.module.setup.generation.pipeline.render.PipelineRender` keeps its constructor `(lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None)` and its methods `paths(config: HarnessConfig) -> List[str]` and `render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. It gains these constants:\n- `RELEASE_PART: ClassVar[str] = \"release.yml\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n\nWhen the parts folder of a pipeline file (`(templates folder / file.template).parent`) holds `RELEASE_PART`, `render` fills it with these values:\n- `needs`: a JSON flow list of the job ids in order, such as `[\"python\", \"typescript\"]`;\n- `main-branch`;\n- `development-branch`;\n- `notes-dir`: `NOTES_FOLDER`.\n\nIt passes the result to the pipeline template as the placeholder `release`. When the part is missing, `release` is the empty string. The pipeline file is still one path per host with origin `(host id, \"pipeline/ci.yml\", ManagedFileKind.CI)`.\n\nTemplates: `src/hscaffold/conf/templates/adapter/git/{github,gitlab,bitbucket}/pipeline/release.yml` (new), with `{{ release }}` added to each `pipeline/ci.yml`:\n- **GitHub:** `on.workflow_dispatch.inputs.version` (a required string), and a job `release` with `needs: {{ needs }}` and `if: github.event_name == 'workflow_dispatch'`.\n- **GitLab:** `stages: [checks, release]`, a workflow rule for `$CI_PIPELINE_SOURCE == \"api\"`, and a job in stage `release` with a rule `if: $version`.\n- **Bitbucket:** `pipelines.custom.release`, with the variable `version`, running the check steps and then the release step.\n\nEvery release job runs `hscaffold release <version> --local`. Then it creates `release/<version>`, commits the written files, pushes with the release credential from the host's secrets, and opens the pull request to the main branch with the automerge label. Tag, publication and the way back follow the merge.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the release command line",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/board/test_release.py"
    ],
    "brief": "Write the tests of `hscaffold release`, before the code. They apply:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the trigger, A1 `--dry-run`, A2 plain Git, error flow 4a, and acceptance criteria 6 and 8 (the plain-Git run, and nothing started for an agent);\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\n`tests/command/board/test_release.py` holds `TestReleaseCommand`. It uses the fixtures of `tests/command/board/conftest.py` (`invoke`, `repository`, `git`) unchanged: the repository there is a plain host with `main` and `develop`. Check:\n- `hscaffold release --help` shows the version argument and `--dry-run`, and not the hidden `--local`;\n- `hscaffold --help` lists `release`;\n- `ReleaseCommand.NAME == \"release\"`;\n- `hscaffold release 0.0.0` against a repository tagged `v0.1.0` exits 2 (usage) and names the tag;\n- `hscaffold release --dry-run` prints the version `0.1.0` with no tag, exits 0 and changes no file (compare the tree);\n- with `HSCAFFOLD_AGENT=1` in the environment (pass `env` to `CliRunner.invoke`), the command exits 1 and writes nothing.\n\nThe local write path is covered by the module tests, so keep the command tests to the wiring. There are no mocks.\n\nInterface (the tests and the code meet on it): `hscaffold/command/board/release.py`: `class ReleaseCommand(LifecycleCommand)`, where `LifecycleCommand` is `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` and gives `_roots().project` and `_leave(ctx, code)`. It holds no logic.\n\nClass constants:\n- `NAME: ClassVar[str] = \"release\"`\n- `HELP: ClassVar[str]`\n- `VERSION_HELP: ClassVar[str]`\n- `DRY_RUN_HELP: ClassVar[str]`\n- `LOCAL_HELP: ClassVar[str]`\n\nMethods:\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def register(self, app: typer.Typer) -> None` adds the top-level command `release` to the root application: `app.command(name=self.NAME, help=self.HELP)(self.release)`.\n- `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)] = None, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=ReleaseCommand.DRY_RUN_HELP)] = False, local: Annotated[bool, typer.Option(\"--local\", help=ReleaseCommand.LOCAL_HELP, hidden=True)] = False) -> None` runs `code = asyncio.run(ReleaseFlow(self._roots().project, version, dry_run, local).release())`, then `self._leave(ctx, code)`.\n\n`hscaffold/command/board/board.py`: `BoardCommand` gains the attribute `release (ReleaseCommand)`, built in `__init__`. Its `register(app)` calls `self.release.register(app)` on the root application before it adds the `board` group.\n\n`ReleaseFlow` is `hscaffold.module.board.release.release.ReleaseFlow`, with `__init__(root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host=None, packs=None, console=None, logger=None)` and `async release() -> int`.\n\nThe `SE` errors end the process through `ErrorReport.guard`: `SEReleaseVersionRefused` exits 2, and the other `SEReleaseError` errors exit 1.",
    "done_when": "`uv run pytest tests/command/board/test_release.py -n 2` fails only on the missing command. `uv run pytest tests/convention -n 2` passes on it.",
    "interface": "`hscaffold/command/board/release.py`: `class ReleaseCommand(LifecycleCommand)`, where `LifecycleCommand` is `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` and gives `_roots().project` and `_leave(ctx, code)`. It holds no logic.\n\nClass constants:\n- `NAME: ClassVar[str] = \"release\"`\n- `HELP: ClassVar[str]`\n- `VERSION_HELP: ClassVar[str]`\n- `DRY_RUN_HELP: ClassVar[str]`\n- `LOCAL_HELP: ClassVar[str]`\n\nMethods:\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def register(self, app: typer.Typer) -> None` adds the top-level command `release` to the root application: `app.command(name=self.NAME, help=self.HELP)(self.release)`.\n- `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)] = None, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=ReleaseCommand.DRY_RUN_HELP)] = False, local: Annotated[bool, typer.Option(\"--local\", help=ReleaseCommand.LOCAL_HELP, hidden=True)] = False) -> None` runs `code = asyncio.run(ReleaseFlow(self._roots().project, version, dry_run, local).release())`, then `self._leave(ctx, code)`.\n\n`hscaffold/command/board/board.py`: `BoardCommand` gains the attribute `release (ReleaseCommand)`, built in `__init__`. Its `register(app)` calls `self.release.register(app)` on the root application before it adds the `board` group.\n\n`ReleaseFlow` is `hscaffold.module.board.release.release.ReleaseFlow`, with `__init__(root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host=None, packs=None, console=None, logger=None)` and `async release() -> int`.\n\nThe `SE` errors end the process through `ErrorReport.guard`: `SEReleaseVersionRefused` exits 2, and the other `SEReleaseError` errors exit 1.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Release models: enums, change, suite result, record",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/board/release/__init__.py",
      "src/hscaffold/model/module/board/release/enums.py",
      "src/hscaffold/model/module/board/release/change/__init__.py",
      "src/hscaffold/model/module/board/release/change/change.py",
      "src/hscaffold/model/module/board/release/change/exception/__init__.py",
      "src/hscaffold/model/module/board/release/change/exception/release_change_exceptions.py",
      "src/hscaffold/model/module/board/release/suite/__init__.py",
      "src/hscaffold/model/module/board/release/suite/suite.py",
      "src/hscaffold/model/module/board/release/suite/exception/__init__.py",
      "src/hscaffold/model/module/board/release/suite/exception/suite_result_exceptions.py",
      "src/hscaffold/model/module/board/release/record/__init__.py",
      "src/hscaffold/model/module/board/release/record/record.py",
      "src/hscaffold/model/module/board/release/record/exception/__init__.py",
      "src/hscaffold/model/module/board/release/record/exception/release_record_exceptions.py"
    ],
    "brief": "Create the Pydantic models of a release, the record of [E-F6-03 Release](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), so that the tests of K01 pass.\n\nThey apply [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): the verdict is `passed` only when every suite passed. Follow AGENT.md (Pydantic models, Exceptions, Data names D38, Docstrings) and the model layout of `src/hscaffold/model/module/board/branch/` as the closest example:\n- every field has `Field(description=...)` and a `validate_<field>` validator with `mode=\"before\"` and no `@classmethod`, raising its own exception;\n- bool is refused for numbers;\n- strings are stripped;\n- `extra=\"forbid\"` and `frozen=True`;\n- the cross-field checks are in `@model_validator(mode=\"after\")`.\n\nModels never log, and import only `hscaffold.model` and `hscaffold.core.exception`. The ticket's links are [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) and [the repository layout](docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Package `hscaffold.model.module.board.release`. It holds Pydantic models only: they import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Every exception is built as `SEError(cause: str, action: str)`, the signature of the `SE` roots, and the model exceptions subclass `SEInvalidModelException` of `hscaffold.core.exception`.\n\n`hscaffold/model/module/board/release/enums.py`, with `@unique` StrEnums sorted by name:\n- `ChangeKind(StrEnum)`: `BUGFIX = \"bugfix\"`, `FEATURE = \"feature\"`, `HOTFIX = \"hotfix\"`, `OTHER = \"other\"`, `RELEASE = \"release\"`.\n- `ReleaseOutcome(StrEnum)`: `FAILED = \"failed\"`, `PASSED = \"passed\"`.\n- `ReleaseState(StrEnum)`: `FAILED = \"failed\"`, `MERGED = \"merged\"`, `PUBLISHED = \"published\"`, `REQUESTED = \"requested\"`, `RETURNED = \"returned\"`, `TAGGED = \"tagged\"`, `TESTING = \"testing\"`, `WRITTEN = \"written\"`.\n\n`hscaffold/model/module/board/release/change/change.py`: `class ReleaseChange(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`:\n- `number: Optional[int] = None`: at least 1, bool refused.\n- `title: str`: stripped, empty refused.\n- `branch: Optional[str] = None`: stripped, an empty string becomes `None`.\n- `kind: ChangeKind = ChangeKind.OTHER`.\n\nIts exceptions are in `change/exception/release_change_exceptions.py`, re-exported by `hscaffold.model.module.board.release.change.exception`: `SEInvalidReleaseChangeException(SEInvalidModelException)`, then `SEReleaseChangeInvalidBranch`, `SEReleaseChangeInvalidKind`, `SEReleaseChangeInvalidNumber` and `SEReleaseChangeInvalidTitle`, each a subclass of `SEInvalidReleaseChangeException`.\n\n`hscaffold/model/module/board/release/suite/suite.py`: `class SuiteResult(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `name: str`: stripped, empty refused.\n- `passed: int = 0`, `failed: int = 0`, `skipped: int = 0`: at least 0, bool refused.\n- `time_s: float = Field(default=0.0, alias=\"time-s\")`: at least 0, bool refused.\n\nIts exceptions are in `suite/exception/suite_result_exceptions.py`, re-exported by `hscaffold.model.module.board.release.suite.exception`: `SEInvalidSuiteResultException(SEInvalidModelException)`, then `SESuiteResultInvalidCount`, `SESuiteResultInvalidName` and `SESuiteResultInvalidTime`.\n\n`hscaffold/model/module/board/release/record/record.py`: `class ReleaseRecord(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `version: str`: `x.y.z`, digits only, no leading `v`.\n- `tag: str`: must equal `\"v\" + version`.\n- `branch: str`: must equal `\"release/\" + version`.\n- `from_commit: str = Field(alias=\"from-commit\")`: non-empty.\n- `last_tag: Optional[str] = Field(default=None, alias=\"last-tag\")`.\n- `started_by: Optional[str] = Field(default=None, alias=\"started-by\")`.\n- `suites: List[SuiteResult]`: at least one.\n- `verdict: ReleaseOutcome`: `PASSED` only when every suite has `failed == 0`, checked in `@model_validator(mode=\"after\")`.\n- `changes: List[ReleaseChange] = []`.\n- `notes_path: str = Field(alias=\"notes-path\")`, `report_path: str = Field(alias=\"report-path\")` and `raw_reports_dir: str = Field(alias=\"raw-reports-dir\")`: non-empty relative POSIX paths.\n- `pull_requests: List[int] = Field(default=[], alias=\"pull-requests\")`.\n- `state: ReleaseState = ReleaseState.REQUESTED`.\n\nThe field-to-check pairing is: `version` and the version part of `tag` give `SEReleaseRecordInvalidVersion` or `SEReleaseRecordInvalidTag`; `branch` gives `SEReleaseRecordInvalidBranch`; `from_commit` gives `SEReleaseRecordInvalidCommit`; the paths give `SEReleaseRecordInvalidPath`; an empty `suites` gives `SEReleaseRecordInvalidSuites`; the verdict check gives `SEReleaseRecordInvalidVerdict`.\n\nIts exceptions are in `record/exception/release_record_exceptions.py`, re-exported by `hscaffold.model.module.board.release.record.exception`: `SEInvalidReleaseRecordException(SEInvalidModelException)`, then `SEReleaseRecordInvalidBranch`, `SEReleaseRecordInvalidCommit`, `SEReleaseRecordInvalidPath`, `SEReleaseRecordInvalidSuites`, `SEReleaseRecordInvalidTag`, `SEReleaseRecordInvalidVerdict` and `SEReleaseRecordInvalidVersion`.",
    "done_when": "`uv run pytest tests/model/module/board/release -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Package `hscaffold.model.module.board.release`. It holds Pydantic models only: they import only `hscaffold.model` and `hscaffold.core.exception`, and never log. Every exception is built as `SEError(cause: str, action: str)`, the signature of the `SE` roots, and the model exceptions subclass `SEInvalidModelException` of `hscaffold.core.exception`.\n\n`hscaffold/model/module/board/release/enums.py`, with `@unique` StrEnums sorted by name:\n- `ChangeKind(StrEnum)`: `BUGFIX = \"bugfix\"`, `FEATURE = \"feature\"`, `HOTFIX = \"hotfix\"`, `OTHER = \"other\"`, `RELEASE = \"release\"`.\n- `ReleaseOutcome(StrEnum)`: `FAILED = \"failed\"`, `PASSED = \"passed\"`.\n- `ReleaseState(StrEnum)`: `FAILED = \"failed\"`, `MERGED = \"merged\"`, `PUBLISHED = \"published\"`, `REQUESTED = \"requested\"`, `RETURNED = \"returned\"`, `TAGGED = \"tagged\"`, `TESTING = \"testing\"`, `WRITTEN = \"written\"`.\n\n`hscaffold/model/module/board/release/change/change.py`: `class ReleaseChange(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True)`:\n- `number: Optional[int] = None`: at least 1, bool refused.\n- `title: str`: stripped, empty refused.\n- `branch: Optional[str] = None`: stripped, an empty string becomes `None`.\n- `kind: ChangeKind = ChangeKind.OTHER`.\n\nIts exceptions are in `change/exception/release_change_exceptions.py`, re-exported by `hscaffold.model.module.board.release.change.exception`: `SEInvalidReleaseChangeException(SEInvalidModelException)`, then `SEReleaseChangeInvalidBranch`, `SEReleaseChangeInvalidKind`, `SEReleaseChangeInvalidNumber` and `SEReleaseChangeInvalidTitle`, each a subclass of `SEInvalidReleaseChangeException`.\n\n`hscaffold/model/module/board/release/suite/suite.py`: `class SuiteResult(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `name: str`: stripped, empty refused.\n- `passed: int = 0`, `failed: int = 0`, `skipped: int = 0`: at least 0, bool refused.\n- `time_s: float = Field(default=0.0, alias=\"time-s\")`: at least 0, bool refused.\n\nIts exceptions are in `suite/exception/suite_result_exceptions.py`, re-exported by `hscaffold.model.module.board.release.suite.exception`: `SEInvalidSuiteResultException(SEInvalidModelException)`, then `SESuiteResultInvalidCount`, `SESuiteResultInvalidName` and `SESuiteResultInvalidTime`.\n\n`hscaffold/model/module/board/release/record/record.py`: `class ReleaseRecord(BaseModel)` with `model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)`:\n- `version: str`: `x.y.z`, digits only, no leading `v`.\n- `tag: str`: must equal `\"v\" + version`.\n- `branch: str`: must equal `\"release/\" + version`.\n- `from_commit: str = Field(alias=\"from-commit\")`: non-empty.\n- `last_tag: Optional[str] = Field(default=None, alias=\"last-tag\")`.\n- `started_by: Optional[str] = Field(default=None, alias=\"started-by\")`.\n- `suites: List[SuiteResult]`: at least one.\n- `verdict: ReleaseOutcome`: `PASSED` only when every suite has `failed == 0`, checked in `@model_validator(mode=\"after\")`.\n- `changes: List[ReleaseChange] = []`.\n- `notes_path: str = Field(alias=\"notes-path\")`, `report_path: str = Field(alias=\"report-path\")` and `raw_reports_dir: str = Field(alias=\"raw-reports-dir\")`: non-empty relative POSIX paths.\n- `pull_requests: List[int] = Field(default=[], alias=\"pull-requests\")`.\n- `state: ReleaseState = ReleaseState.REQUESTED`.\n\nThe field-to-check pairing is: `version` and the version part of `tag` give `SEReleaseRecordInvalidVersion` or `SEReleaseRecordInvalidTag`; `branch` gives `SEReleaseRecordInvalidBranch`; `from_commit` gives `SEReleaseRecordInvalidCommit`; the paths give `SEReleaseRecordInvalidPath`; an empty `suites` gives `SEReleaseRecordInvalidSuites`; the verdict check gives `SEReleaseRecordInvalidVerdict`.\n\nIts exceptions are in `record/exception/release_record_exceptions.py`, re-exported by `hscaffold.model.module.board.release.record.exception`: `SEInvalidReleaseRecordException(SEInvalidModelException)`, then `SEReleaseRecordInvalidBranch`, `SEReleaseRecordInvalidCommit`, `SEReleaseRecordInvalidPath`, `SEReleaseRecordInvalidSuites`, `SEReleaseRecordInvalidTag`, `SEReleaseRecordInvalidVerdict` and `SEReleaseRecordInvalidVersion`.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Release job templates of each host and their rendering into the pipeline",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/pipeline/render.py",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml",
      "src/hscaffold/conf/templates/adapter/git/github/pipeline/release.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/ci.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/release.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/ci.yml",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/release.yml",
      "tests/extension/adapter/git/pipeline/project/test_bare.py",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/image/release.txt",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/image/release.txt",
      "src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/tool/node.yml",
      "src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/tool/node.yml"
    ],
    "brief": "Add the release job of each Git host to its rendered pipeline file, a managed file that `init` and `upgrade` already install, so that the tests of K05 pass along with the existing `tests/module/setup/generation/pipeline/test_render.py` and `tests/extension/adapter/git/pipeline/test_syntax.py`. It applies:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): A3, \"Files written\", and steps 5 to 10;\n- [FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md);\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): every suite passes before anything is written, then the pull request with the automerge label, the merge, the tag, the publication and the way back;\n- [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md): only `release/` goes to the main branch;\n- the design pages [GitHub adapter](docs/technical/adapters/github.md) and [GitLab adapter](docs/technical/adapters/gitlab.md).\n\nA host differs only by its templates, and `PipelineRender` gets no branch on a host's name. **`TemplateRenderer.fill` fills `{{ name }}` with a kebab-case name and raises for a placeholder with no value.** A GitHub expression must therefore never be a single kebab word: write `${{ inputs.version }}` and `${{ secrets.RELEASE_TOKEN }}`, which hold a dot.\n\nThe release credential is read from the host's secrets (`RELEASE_TOKEN`), never printed. The release job runs `hscaffold release <version> --local` to run every suite and write the files. It then creates `release/<version>`, commits the written files, pushes, and opens the pull request to the main branch with the automerge label. Tag, publication, the way back to the development branch and the deletion of the release branch run after the merge, as the host allows. A failing suite or a missing report stops the job before any branch, tag or merge.\n\nKeep every existing test of `PipelineRender` passing. Install the engine in the job the way the pipeline's pack jobs set up their tools.\n\nInterface (the tests and the code meet on it): `hscaffold.module.setup.generation.pipeline.render.PipelineRender` keeps its constructor `(lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None)` and its methods `paths(config: HarnessConfig) -> List[str]` and `render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. It gains these constants:\n- `RELEASE_PART: ClassVar[str] = \"release.yml\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n\nWhen the parts folder of a pipeline file (`(templates folder / file.template).parent`) holds `RELEASE_PART`, `render` fills it with these values:\n- `needs`: a JSON flow list of the job ids in order, such as `[\"python\", \"typescript\"]`;\n- `main-branch`;\n- `development-branch`;\n- `notes-dir`: `NOTES_FOLDER`.\n\nIt passes the result to the pipeline template as the placeholder `release`. When the part is missing, `release` is the empty string. The pipeline file is still one path per host with origin `(host id, \"pipeline/ci.yml\", ManagedFileKind.CI)`.\n\nTemplates: `src/hscaffold/conf/templates/adapter/git/{github,gitlab,bitbucket}/pipeline/release.yml` (new), with `{{ release }}` added to each `pipeline/ci.yml`:\n- **GitHub:** `on.workflow_dispatch.inputs.version` (a required string), and a job `release` with `needs: {{ needs }}` and `if: github.event_name == 'workflow_dispatch'`.\n- **GitLab:** `stages: [checks, release]`, a workflow rule for `$CI_PIPELINE_SOURCE == \"api\"`, and a job in stage `release` with a rule `if: $version`.\n- **Bitbucket:** `pipelines.custom.release`, with the variable `version`, running the check steps and then the release step.\n\nEvery release job runs `hscaffold release <version> --local`. Then it creates `release/<version>`, commits the written files, pushes with the release credential from the host's secrets, and opens the pull request to the main branch with the automerge label. Tag, publication and the way back follow the merge.",
    "done_when": "`uv run pytest tests/module/setup/generation/pipeline tests/extension/adapter/git/pipeline -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "`hscaffold.module.setup.generation.pipeline.render.PipelineRender` keeps its constructor `(lookup: Optional[AdapterLookup] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None)` and its methods `paths(config: HarnessConfig) -> List[str]` and `render(config: HarnessConfig) -> Tuple[Dict[str, str], Dict[str, Tuple[str, str, ManagedFileKind]]]`. It gains these constants:\n- `RELEASE_PART: ClassVar[str] = \"release.yml\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n\nWhen the parts folder of a pipeline file (`(templates folder / file.template).parent`) holds `RELEASE_PART`, `render` fills it with these values:\n- `needs`: a JSON flow list of the job ids in order, such as `[\"python\", \"typescript\"]`;\n- `main-branch`;\n- `development-branch`;\n- `notes-dir`: `NOTES_FOLDER`.\n\nIt passes the result to the pipeline template as the placeholder `release`. When the part is missing, `release` is the empty string. The pipeline file is still one path per host with origin `(host id, \"pipeline/ci.yml\", ManagedFileKind.CI)`.\n\nTemplates: `src/hscaffold/conf/templates/adapter/git/{github,gitlab,bitbucket}/pipeline/release.yml` (new), with `{{ release }}` added to each `pipeline/ci.yml`:\n- **GitHub:** `on.workflow_dispatch.inputs.version` (a required string), and a job `release` with `needs: {{ needs }}` and `if: github.event_name == 'workflow_dispatch'`.\n- **GitLab:** `stages: [checks, release]`, a workflow rule for `$CI_PIPELINE_SOURCE == \"api\"`, and a job in stage `release` with a rule `if: $version`.\n- **Bitbucket:** `pipelines.custom.release`, with the variable `version`, running the check steps and then the release step.\n\nEvery release job runs `hscaffold release <version> --local`. Then it creates `release/<version>`, commits the written files, pushes with the release credential from the host's secrets, and opens the pull request to the main branch with the automerge label. Tag, publication and the way back follow the merge.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Release errors, version choice and Git history",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/board/release/__init__.py",
      "src/hscaffold/module/board/release/exception/__init__.py",
      "src/hscaffold/module/board/release/exception/release_errors.py",
      "src/hscaffold/module/board/release/version/__init__.py",
      "src/hscaffold/module/board/release/version/version.py",
      "src/hscaffold/module/board/release/history/__init__.py",
      "src/hscaffold/module/board/release/history/history.py"
    ],
    "brief": "Create the error family of the release, the choice of the version and the reading of the Git history, so that the tests of K02 pass. They apply:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): step 3 (the next minor after the last `v*` tag, `0.1.0` first), A5, 2b, and acceptance criteria 7 and 8;\n- [E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): a version that does not match `x.y.z` or is not above the last tag is refused with the tag it clashes with, and the changes since the last tag are grouped by kind;\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md).\n\nFollow AGENT.md:\n- Exceptions: the family in `exception/release_errors.py`, its base first, re-exported with a sorted `__all__`.\n- Logging: the logger is the last argument, lazy arguments, `ERROR` before each raise, and no secret or commit message text logged beyond counts and IDs.\n- Messages: one sentence per line, the first ending with `# noqa: E501`.\n- Docstrings and banners, with async after sync.\n\nGit runs only through `GitCommandFactory` (the `runnable-factory` and `process-runnable` conventions), with a time limit (the budget [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md)). Mirror `src/hscaffold/module/board/exception/board_errors.py` and `src/hscaffold/module/board/branch/repository/repository.py`.\n\nInterface (the tests and the code meet on it): `hscaffold/module/board/release/exception/release_errors.py`, re-exported by `hscaffold.module.board.release.exception` with a sorted `__all__`. Every error is built as `SEError(cause: str, action: str)`:\n- `SEReleaseError(SEError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, where `ExitCode` comes from `hscaffold.core.exception.enums`.\n- `SEReleaseBranchNotPushed(SEReleaseError)`\n- `SEReleaseCredentialMissing(SEReleaseError)`\n- `SEReleaseReportMissing(SEReleaseError)`\n- `SEReleaseReserved(SEReleaseError)`\n- `SEReleaseSuiteFailed(SEReleaseError)`\n- `SEReleaseVersionRefused(SEReleaseError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`\n- `SEReleaseWorkflowRefused(SEReleaseError)`\n\n`hscaffold/module/board/release/version/version.py`: `class ReleaseVersions`\n- `FIRST_VERSION: ClassVar[str] = \"0.1.0\"`\n- `TAG_PREFIX: ClassVar[str] = \"v\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def parse(self, text: str) -> Tuple[int, int, int]` raises `SEReleaseVersionRefused` when the text is not three dot-separated runs of digits (a leading `v` is refused).\n- `def last_tag(self, tags: Sequence[str]) -> Optional[str]` gives the highest `v<x.y.z>` tag in numeric order. Other tags are ignored, and it gives `None` when no tag matches.\n- `def choose(self, wanted: Optional[str], tags: Sequence[str]) -> str` gives the version text. It gives `wanted` when it is above every `v` tag. With `None`, it gives the next minor after the last tag (`x.(y+1).0`), or `FIRST_VERSION` when there is no tag. It raises `SEReleaseVersionRefused` when `wanted` is malformed or at or below an existing tag, with a message naming the tag it clashes with: the equal tag, else the last tag.\n\n`hscaffold/module/board/release/history/history.py`: `class ReleaseHistory`\n- `KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]] = {\"bugfix/\": ChangeKind.BUGFIX, \"feature/\": ChangeKind.FEATURE, \"hotfix/\": ChangeKind.HOTFIX, \"release/\": ChangeKind.RELEASE}`\n- `GIT_TIMEOUT_S: ClassVar[int] = 120`\n- `REMOTE: ClassVar[str] = \"origin\"`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `async def tags(self) -> List[str]` gives the tags matching `v*`.\n- `async def head(self, branch: str) -> str` gives the commit of a local branch, and raises `SEReleaseBranchNotPushed` when the branch does not exist.\n- `async def pushed(self, branch: str) -> bool` is `True` only when `origin/<branch>` exists and points to the local branch's commit.\n- `async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]` gives the merge commits reachable from `branch` and not from `since` (all of them when `None`), oldest first. In each:\n  - `number` is the first `#<digits>` of the subject or the body;\n  - `branch` is the first `(feature|bugfix|hotfix|release)/<name>` found in the subject;\n  - `kind` comes from `KIND_PREFIXES`, `ChangeKind.OTHER` when none matches;\n  - `title` is the first non-empty body line when the subject starts with `Merge pull request`, else the subject.\n\nGit runs through `hscaffold.core.git.command.factory.factory.GitCommandFactory(executable, arguments, folder, timeout_s).create()`, then `await command.execute()`.\n\n`ChangeKind` is in `hscaffold.model.module.board.release.enums`, and `ReleaseChange` is `hscaffold.model.module.board.release.change.change.ReleaseChange` (fields `number: Optional[int]`, `title: str`, `branch: Optional[str]`, `kind: ChangeKind`).\n\nTest helper `tests/module/board/release/sample_release.py`: `class SampleRelease` with `def create(self, root: Path) -> Path`.",
    "done_when": "`uv run pytest tests/module/board/release/exception tests/module/board/release/version tests/module/board/release/history -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "`hscaffold/module/board/release/exception/release_errors.py`, re-exported by `hscaffold.module.board.release.exception` with a sorted `__all__`. Every error is built as `SEError(cause: str, action: str)`:\n- `SEReleaseError(SEError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, where `ExitCode` comes from `hscaffold.core.exception.enums`.\n- `SEReleaseBranchNotPushed(SEReleaseError)`\n- `SEReleaseCredentialMissing(SEReleaseError)`\n- `SEReleaseReportMissing(SEReleaseError)`\n- `SEReleaseReserved(SEReleaseError)`\n- `SEReleaseSuiteFailed(SEReleaseError)`\n- `SEReleaseVersionRefused(SEReleaseError)`: `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`\n- `SEReleaseWorkflowRefused(SEReleaseError)`\n\n`hscaffold/module/board/release/version/version.py`: `class ReleaseVersions`\n- `FIRST_VERSION: ClassVar[str] = \"0.1.0\"`\n- `TAG_PREFIX: ClassVar[str] = \"v\"`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def parse(self, text: str) -> Tuple[int, int, int]` raises `SEReleaseVersionRefused` when the text is not three dot-separated runs of digits (a leading `v` is refused).\n- `def last_tag(self, tags: Sequence[str]) -> Optional[str]` gives the highest `v<x.y.z>` tag in numeric order. Other tags are ignored, and it gives `None` when no tag matches.\n- `def choose(self, wanted: Optional[str], tags: Sequence[str]) -> str` gives the version text. It gives `wanted` when it is above every `v` tag. With `None`, it gives the next minor after the last tag (`x.(y+1).0`), or `FIRST_VERSION` when there is no tag. It raises `SEReleaseVersionRefused` when `wanted` is malformed or at or below an existing tag, with a message naming the tag it clashes with: the equal tag, else the last tag.\n\n`hscaffold/module/board/release/history/history.py`: `class ReleaseHistory`\n- `KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]] = {\"bugfix/\": ChangeKind.BUGFIX, \"feature/\": ChangeKind.FEATURE, \"hotfix/\": ChangeKind.HOTFIX, \"release/\": ChangeKind.RELEASE}`\n- `GIT_TIMEOUT_S: ClassVar[int] = 120`\n- `REMOTE: ClassVar[str] = \"origin\"`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `async def tags(self) -> List[str]` gives the tags matching `v*`.\n- `async def head(self, branch: str) -> str` gives the commit of a local branch, and raises `SEReleaseBranchNotPushed` when the branch does not exist.\n- `async def pushed(self, branch: str) -> bool` is `True` only when `origin/<branch>` exists and points to the local branch's commit.\n- `async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]` gives the merge commits reachable from `branch` and not from `since` (all of them when `None`), oldest first. In each:\n  - `number` is the first `#<digits>` of the subject or the body;\n  - `branch` is the first `(feature|bugfix|hotfix|release)/<name>` found in the subject;\n  - `kind` comes from `KIND_PREFIXES`, `ChangeKind.OTHER` when none matches;\n  - `title` is the first non-empty body line when the subject starts with `Merge pull request`, else the subject.\n\nGit runs through `hscaffold.core.git.command.factory.factory.GitCommandFactory(executable, arguments, folder, timeout_s).create()`, then `await command.execute()`.\n\n`ChangeKind` is in `hscaffold.model.module.board.release.enums`, and `ReleaseChange` is `hscaffold.model.module.board.release.change.change.ReleaseChange` (fields `number: Optional[int]`, `title: str`, `branch: Optional[str]`, `kind: ChangeKind`).\n\nTest helper `tests/module/board/release/sample_release.py`: `class SampleRelease` with `def create(self, root: Path) -> Path`.",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "Local suite run, JUnit reports and the release documents",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/board/release/suite/__init__.py",
      "src/hscaffold/module/board/release/suite/suite.py",
      "src/hscaffold/module/board/release/report/__init__.py",
      "src/hscaffold/module/board/release/report/report.py",
      "src/hscaffold/module/board/release/document/__init__.py",
      "src/hscaffold/module/board/release/document/document.py",
      "src/hscaffold/conf/templates/board/release/changelog.md",
      "src/hscaffold/conf/templates/board/release/notes.md",
      "src/hscaffold/conf/templates/board/release/report.md",
      "src/hscaffold/module/board/release/suite/factory/__init__.py",
      "src/hscaffold/module/board/release/suite/factory/factory.py"
    ],
    "brief": "Create the local run of the suites, the reader of their JUnit reports and the writer of `CHANGELOG.md`, `docs/releases/v<version>/RELEASE_NOTES.md`, `TEST_REPORT.md` and `tests/`, so that the tests of K03 pass. They apply:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): step 7, A2, 7a, \"Files written\", and acceptance criteria 1, 9 and 11;\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): no release without its test reports, and nothing written when a suite fails;\n- [E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): the paths, Markdown notes and report, and JUnit XML raw reports;\n- the budget [Platforms](docs/specs/05-non-functional/platforms.md): UTF-8, LF only, identical bytes on the three systems.\n\nRun processes only through `FixedCommandFactory(...).create()` (the `process-runnable` and `runnable-factory` conventions). Write the Markdown texts as templates in `src/hscaffold/conf/templates/board/release/` (D38 data placement: Markdown only in `conf/templates/<owner>/`), filled by `TemplateRenderer().fill`, whose placeholders are one kebab-case name such as `{{ version }}`.\n\nCheck everything before writing anything: `write` refuses before the first byte. Parse XML with the standard library only, and never follow external entities. Log paths and counts, never file contents. Follow AGENT.md, with `PipelineRender` (`src/hscaffold/module/setup/generation/pipeline/render.py`) as an example of filling templates and `TextFile` (`hscaffold.core.file.text.text`) for LF normalisation and writing.\n\nInterface (the tests and the code meet on it): `hscaffold/module/board/release/suite/suite.py`: `class ReleaseSuites`\n- `REPORT_SUFFIX: ClassVar[str] = \".xml\"`\n- `def __init__(self, root: Path, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, where `PackSet` is `hscaffold.module.setup.generation.pack.set.PackSet`.\n- `async def run(self, config: HarnessConfig, folder: Path) -> List[str]`. For each pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, and for each of its folders (`packs.folders(config, pack)`), it runs every step (`CiStep.arguments`, in `root / folder / step.working_folder`) through `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv, cwd).create()`, then `await command.execute()`.\n  - The suite's name is the pack id (`pack.describe().id`), and `<id>-<n>` for its n-th folder from the second on.\n  - A suite stops at its first failing step.\n  - It writes one JUnit XML file per suite, `folder / f\"{suite}.xml\"`, with one testcase per step that ran, its time, and a `failure` element for a non-zero exit.\n  - It returns the suite names in order, and writes nothing under `root`.\n\n`hscaffold/module/board/release/report/report.py`: `class ReleaseReports`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]` parses `folder / f\"{suite}.xml\"` (root `<testsuites>` or `<testsuite>`) with `xml.etree.ElementTree`, in the order of `suites`:\n  - `passed = tests - failed - skipped`;\n  - `failed = failures + errors`;\n  - `time_s` is the `time` attribute, summed over the testsuites.\n\n  It raises `SEReleaseReportMissing` naming the suite when a file is missing or cannot be parsed.\n- `def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome` gives `PASSED` when every result has `failed == 0`, else `FAILED`.\n\n`hscaffold/module/board/release/document/document.py`: `class ReleaseDocuments`\n- `CHANGELOG_FILE: ClassVar[str] = \"CHANGELOG.md\"`\n- `CHANGELOG_TITLE: ClassVar[str] = \"# Changelog\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n- `NOTES_FILE: ClassVar[str] = \"RELEASE_NOTES.md\"`\n- `REPORT_FILE: ClassVar[str] = \"TEST_REPORT.md\"`\n- `RAW_FOLDER: ClassVar[str] = \"tests\"`\n- `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"board\", \"release\")`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `def paths(self, version: str) -> Tuple[str, str, str]` gives the relative POSIX paths `docs/releases/v<version>/RELEASE_NOTES.md`, `docs/releases/v<version>/TEST_REPORT.md` and `docs/releases/v<version>/tests/`.\n- `def changelog_section(self, record: ReleaseRecord) -> str` gives `## v<version>`, then one `### <kind value>` heading per `ChangeKind` present, in the enum's order, each with one line `- <title> (#<number>)` per change (`- <title>` when there is no number).\n- `def write(self, record: ReleaseRecord, reports: Path) -> List[str]`:\n  - Before writing anything, it raises `SEReleaseReportMissing` when a suite of `record.suites` has no `reports / f\"{name}.xml\"`, and `SEReleaseSuiteFailed` when `record.verdict` is `ReleaseOutcome.FAILED`.\n  - It writes `CHANGELOG.md` with `CHANGELOG_TITLE` first and the new section right below it. A section of the same version is replaced, never doubled, and older sections are kept.\n  - It writes the notes (the version, the last tag, the changes and the test summary) and the test report (one row per suite with passed, failed, skipped and time, then the verdict).\n  - It copies every report to the raw folder.\n  - Every text is UTF-8 with LF only. It returns the written relative POSIX paths, sorted.\n  - The texts are filled from `src/hscaffold/conf/templates/board/release/changelog.md`, `notes.md` and `report.md` through `hscaffold.engine.managed.file.template.template.TemplateRenderer().fill(path, values)`, found with `hscaffold.core.config.app.file.AppConfigFile().templates(*TEMPLATE_OWNER)`.\n\nModels used: `SuiteResult` (`hscaffold.model.module.board.release.suite.suite`: `name`, `passed`, `failed`, `skipped`, `time_s`), `ReleaseRecord` (`hscaffold.model.module.board.release.record.record`: `version`, `tag`, `branch`, `from_commit`, `last_tag`, `started_by`, `suites`, `verdict`, `changes`, `notes_path`, `report_path`, `raw_reports_dir`, `pull_requests`, `state`), and `ReleaseOutcome` and `ChangeKind` (`hscaffold.model.module.board.release.enums`).\n\nErrors come from `hscaffold.module.board.release.exception`: `SEReleaseReportMissing` and `SEReleaseSuiteFailed`, each built as `(cause: str, action: str)`.",
    "done_when": "`uv run pytest tests/module/board/release/suite tests/module/board/release/report tests/module/board/release/document -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "`hscaffold/module/board/release/suite/suite.py`: `class ReleaseSuites`\n- `REPORT_SUFFIX: ClassVar[str] = \".xml\"`\n- `def __init__(self, root: Path, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`, where `PackSet` is `hscaffold.module.setup.generation.pack.set.PackSet`.\n- `async def run(self, config: HarnessConfig, folder: Path) -> List[str]`. For each pack of `packs.packs(config)` whose `ci_steps(config)` is not empty, and for each of its folders (`packs.folders(config, pack)`), it runs every step (`CiStep.arguments`, in `root / folder / step.working_folder`) through `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv, cwd).create()`, then `await command.execute()`.\n  - The suite's name is the pack id (`pack.describe().id`), and `<id>-<n>` for its n-th folder from the second on.\n  - A suite stops at its first failing step.\n  - It writes one JUnit XML file per suite, `folder / f\"{suite}.xml\"`, with one testcase per step that ran, its time, and a `failure` element for a non-zero exit.\n  - It returns the suite names in order, and writes nothing under `root`.\n\n`hscaffold/module/board/release/report/report.py`: `class ReleaseReports`\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]` parses `folder / f\"{suite}.xml\"` (root `<testsuites>` or `<testsuite>`) with `xml.etree.ElementTree`, in the order of `suites`:\n  - `passed = tests - failed - skipped`;\n  - `failed = failures + errors`;\n  - `time_s` is the `time` attribute, summed over the testsuites.\n\n  It raises `SEReleaseReportMissing` naming the suite when a file is missing or cannot be parsed.\n- `def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome` gives `PASSED` when every result has `failed == 0`, else `FAILED`.\n\n`hscaffold/module/board/release/document/document.py`: `class ReleaseDocuments`\n- `CHANGELOG_FILE: ClassVar[str] = \"CHANGELOG.md\"`\n- `CHANGELOG_TITLE: ClassVar[str] = \"# Changelog\"`\n- `NOTES_FOLDER: ClassVar[str] = \"docs/releases\"`\n- `NOTES_FILE: ClassVar[str] = \"RELEASE_NOTES.md\"`\n- `REPORT_FILE: ClassVar[str] = \"TEST_REPORT.md\"`\n- `RAW_FOLDER: ClassVar[str] = \"tests\"`\n- `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"board\", \"release\")`\n- `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None`\n- `def paths(self, version: str) -> Tuple[str, str, str]` gives the relative POSIX paths `docs/releases/v<version>/RELEASE_NOTES.md`, `docs/releases/v<version>/TEST_REPORT.md` and `docs/releases/v<version>/tests/`.\n- `def changelog_section(self, record: ReleaseRecord) -> str` gives `## v<version>`, then one `### <kind value>` heading per `ChangeKind` present, in the enum's order, each with one line `- <title> (#<number>)` per change (`- <title>` when there is no number).\n- `def write(self, record: ReleaseRecord, reports: Path) -> List[str]`:\n  - Before writing anything, it raises `SEReleaseReportMissing` when a suite of `record.suites` has no `reports / f\"{name}.xml\"`, and `SEReleaseSuiteFailed` when `record.verdict` is `ReleaseOutcome.FAILED`.\n  - It writes `CHANGELOG.md` with `CHANGELOG_TITLE` first and the new section right below it. A section of the same version is replaced, never doubled, and older sections are kept.\n  - It writes the notes (the version, the last tag, the changes and the test summary) and the test report (one row per suite with passed, failed, skipped and time, then the verdict).\n  - It copies every report to the raw folder.\n  - Every text is UTF-8 with LF only. It returns the written relative POSIX paths, sorted.\n  - The texts are filled from `src/hscaffold/conf/templates/board/release/changelog.md`, `notes.md` and `report.md` through `hscaffold.engine.managed.file.template.template.TemplateRenderer().fill(path, values)`, found with `hscaffold.core.config.app.file.AppConfigFile().templates(*TEMPLATE_OWNER)`.\n\nModels used: `SuiteResult` (`hscaffold.model.module.board.release.suite.suite`: `name`, `passed`, `failed`, `skipped`, `time_s`), `ReleaseRecord` (`hscaffold.model.module.board.release.record.record`: `version`, `tag`, `branch`, `from_commit`, `last_tag`, `started_by`, `suites`, `verdict`, `changes`, `notes_path`, `report_path`, `raw_reports_dir`, `pull_requests`, `state`), and `ReleaseOutcome` and `ChangeKind` (`hscaffold.model.module.board.release.enums`).\n\nErrors come from `hscaffold.module.board.release.exception`: `SEReleaseReportMissing` and `SEReleaseSuiteFailed`, each built as `(cause: str, action: str)`.",
    "wave": 4
  },
  {
    "id": "K10",
    "title": "The release flow",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/board/release/release.py"
    ],
    "brief": "Create `ReleaseFlow`, the flow behind `hscaffold release`, so that the tests of K04 pass. It applies:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the main flow, A1, A2, A3, A5, error flows 2a, 2b, 4a, 5a and 6a, and every acceptance criterion;\n- [FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md);\n- [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): with plain Git the tool writes the files and lists what it did not do, and never merges, tags or publishes;\n- [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md);\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): an agent never starts a release, and the person confirms;\n- [E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md);\n- the budget [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md): following the host has a time limit, and a re-run does nothing twice.\n\nRead `src/hscaffold/module/board/branch/prune/prune.py` (a `BoardFlow` with a host, the console lines, the host errors) and `src/hscaffold/module/rule/draft/addition.py` (the agent check through `console.probe.environment`, `ConfirmPrompt`), and follow them.\n\nUse `asyncio.to_thread` for the synchronous adapter calls and `asyncio.sleep` between follows. The temporary reports folder lives under the system's temporary folder and is removed in a `finally`. Never commit, merge, tag, push or create a branch. Never log or print a credential. Follow AGENT.md: logging, messages, `match`/`case` on enums, banners with async after sync.\n\nInterface (the tests and the code meet on it): `hscaffold/module/board/release/release.py`: `class ReleaseFlow(BoardFlow)`, where `BoardFlow` is `hscaffold.module.board.flow.BoardFlow` and gives `root`, `console` and `harness() -> HarnessConfig`.\n\nClass constants:\n- `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n- `CONFIRM_QUESTION: ClassVar[str] = \"Start the release?\"`\n- `DECLINED: ClassVar[str] = \"Nothing started.\"`\n- `FOLLOW_INTERVAL_S: ClassVar[float] = 10.0`\n- `FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0`\n- `INPUT: ClassVar[str] = \"version\"`\n- `NOT_DONE: ClassVar[Tuple[str, ...]] = (\"pull request\", \"merge\", \"tag\", \"publication\")`\n- `UPGRADE: ClassVar[str] = \"hscaffold upgrade\"`\n\n`def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n\n`async def release(self) -> int` returns the exit code: 0 on success, on a dry run, on a declined confirmation, on a degradation and on a follow time-out. It does these steps in order:\n1. `config = self.harness()`.\n2. When `console.probe.environment` holds a non-empty `AGENT_VARIABLE`, it raises `SEReleaseReserved` and starts and writes nothing.\n3. The host is the one given, else `AdapterLookup().git_host(config, GitCaller.PERSON)`.\n4. `ReleaseHistory(root).tags()`, then `ReleaseVersions().last_tag(...)` and `.choose(version, tags)`. A refusal raises `SEReleaseVersionRefused`.\n5. `changes(last_tag, config.git.development_branch)`. It prints the last tag (or none), the version and the number of changes.\n6. With `dry_run`, it returns 0.\n7. **Local** when `local` is set or `GitHostCapability.WORKFLOWS` is not in `host.CAPABILITIES`:\n   - `ReleaseSuites(root, packs).run(config, <a temporary folder>)`, then `ReleaseReports().read(...)`;\n   - it builds `ReleaseRecord` (`from_commit` = the development branch's head, `state` = `WRITTEN`) and calls `ReleaseDocuments(root).write(record, folder)`, which raises `SEReleaseReportMissing` or `SEReleaseSuiteFailed` before writing anything;\n   - it prints the written paths, each step of `NOT_DONE` as not done, and the Git commands a person types (switch to `release/<version>`, add, commit, merge into the main branch, tag `v<version>`, merge back into the development branch, delete the branch);\n   - it never commits, merges, tags or creates a branch itself, and removes its temporary folder.\n8. **Host**:\n   - `host.check_access()`: an `SEGitHostUnauthorizedError` or an `SECredentialError` raises `SEReleaseCredentialMissing`, saying the credential is the person's to create;\n   - `ReleaseHistory.pushed(development branch)` false raises `SEReleaseBranchNotPushed`;\n   - it asks through `ConfirmPrompt(console, CONFIRM_QUESTION, \"--yes\", default=False).ask()`. Any answer but `ConfirmAnswer.YES` prints `DECLINED` and returns 0;\n   - it calls `host.start_workflow(PurePosixPath(host.pipeline_files(config)[0].path).name, config.git.development_branch, {INPUT: version})`. An `SEGitHostRefusedError` or an `SEGitHostNotFoundError` raises `SEReleaseWorkflowRefused`, naming the pipeline path and `UPGRADE`. A `Degradation` is printed with its `instead`, and it returns 0;\n   - it follows with `host.follow_run(run)` every `FOLLOW_INTERVAL_S` until the run's state is final or `FOLLOW_TIMEOUT_S` passes (a time-out says the release continues on the host and returns 0). It prints the run's state and address. A failed run raises `SEReleaseSuiteFailed` with the run's address.\n\nModules used:\n- `hscaffold.module.board.release.version.version.ReleaseVersions`\n- `hscaffold.module.board.release.history.history.ReleaseHistory`\n- `hscaffold.module.board.release.suite.suite.ReleaseSuites`\n- `hscaffold.module.board.release.report.report.ReleaseReports`\n- `hscaffold.module.board.release.document.document.ReleaseDocuments`\n- the errors of `hscaffold.module.board.release.exception`: `SEReleaseReserved`, `SEReleaseVersionRefused`, `SEReleaseCredentialMissing`, `SEReleaseBranchNotPushed`, `SEReleaseWorkflowRefused`, `SEReleaseSuiteFailed` and `SEReleaseReportMissing`\n- `ConfirmPrompt` (`hscaffold.core.terminal.prompt.confirm`), `ConfirmAnswer` (`hscaffold.core.terminal.prompt.enums`) and `SETerminalNonInteractiveError` (`hscaffold.core.terminal.exception`, read as no)\n- `GitCaller` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`)\n\nTest helpers: `tests/module/board/release/release/stand_in_host.py` holds `class StandInHost(GitHostAdapter)`, and `tests/module/board/release/sample_release.py` holds `class SampleRelease` with `create(self, root: Path) -> Path`.",
    "done_when": "`uv run pytest tests/module/board/release -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "`hscaffold/module/board/release/release.py`: `class ReleaseFlow(BoardFlow)`, where `BoardFlow` is `hscaffold.module.board.flow.BoardFlow` and gives `root`, `console` and `harness() -> HarnessConfig`.\n\nClass constants:\n- `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n- `CONFIRM_QUESTION: ClassVar[str] = \"Start the release?\"`\n- `DECLINED: ClassVar[str] = \"Nothing started.\"`\n- `FOLLOW_INTERVAL_S: ClassVar[float] = 10.0`\n- `FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0`\n- `INPUT: ClassVar[str] = \"version\"`\n- `NOT_DONE: ClassVar[Tuple[str, ...]] = (\"pull request\", \"merge\", \"tag\", \"publication\")`\n- `UPGRADE: ClassVar[str] = \"hscaffold upgrade\"`\n\n`def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`\n\n`async def release(self) -> int` returns the exit code: 0 on success, on a dry run, on a declined confirmation, on a degradation and on a follow time-out. It does these steps in order:\n1. `config = self.harness()`.\n2. When `console.probe.environment` holds a non-empty `AGENT_VARIABLE`, it raises `SEReleaseReserved` and starts and writes nothing.\n3. The host is the one given, else `AdapterLookup().git_host(config, GitCaller.PERSON)`.\n4. `ReleaseHistory(root).tags()`, then `ReleaseVersions().last_tag(...)` and `.choose(version, tags)`. A refusal raises `SEReleaseVersionRefused`.\n5. `changes(last_tag, config.git.development_branch)`. It prints the last tag (or none), the version and the number of changes.\n6. With `dry_run`, it returns 0.\n7. **Local** when `local` is set or `GitHostCapability.WORKFLOWS` is not in `host.CAPABILITIES`:\n   - `ReleaseSuites(root, packs).run(config, <a temporary folder>)`, then `ReleaseReports().read(...)`;\n   - it builds `ReleaseRecord` (`from_commit` = the development branch's head, `state` = `WRITTEN`) and calls `ReleaseDocuments(root).write(record, folder)`, which raises `SEReleaseReportMissing` or `SEReleaseSuiteFailed` before writing anything;\n   - it prints the written paths, each step of `NOT_DONE` as not done, and the Git commands a person types (switch to `release/<version>`, add, commit, merge into the main branch, tag `v<version>`, merge back into the development branch, delete the branch);\n   - it never commits, merges, tags or creates a branch itself, and removes its temporary folder.\n8. **Host**:\n   - `host.check_access()`: an `SEGitHostUnauthorizedError` or an `SECredentialError` raises `SEReleaseCredentialMissing`, saying the credential is the person's to create;\n   - `ReleaseHistory.pushed(development branch)` false raises `SEReleaseBranchNotPushed`;\n   - it asks through `ConfirmPrompt(console, CONFIRM_QUESTION, \"--yes\", default=False).ask()`. Any answer but `ConfirmAnswer.YES` prints `DECLINED` and returns 0;\n   - it calls `host.start_workflow(PurePosixPath(host.pipeline_files(config)[0].path).name, config.git.development_branch, {INPUT: version})`. An `SEGitHostRefusedError` or an `SEGitHostNotFoundError` raises `SEReleaseWorkflowRefused`, naming the pipeline path and `UPGRADE`. A `Degradation` is printed with its `instead`, and it returns 0;\n   - it follows with `host.follow_run(run)` every `FOLLOW_INTERVAL_S` until the run's state is final or `FOLLOW_TIMEOUT_S` passes (a time-out says the release continues on the host and returns 0). It prints the run's state and address. A failed run raises `SEReleaseSuiteFailed` with the run's address.\n\nModules used:\n- `hscaffold.module.board.release.version.version.ReleaseVersions`\n- `hscaffold.module.board.release.history.history.ReleaseHistory`\n- `hscaffold.module.board.release.suite.suite.ReleaseSuites`\n- `hscaffold.module.board.release.report.report.ReleaseReports`\n- `hscaffold.module.board.release.document.document.ReleaseDocuments`\n- the errors of `hscaffold.module.board.release.exception`: `SEReleaseReserved`, `SEReleaseVersionRefused`, `SEReleaseCredentialMissing`, `SEReleaseBranchNotPushed`, `SEReleaseWorkflowRefused`, `SEReleaseSuiteFailed` and `SEReleaseReportMissing`\n- `ConfirmPrompt` (`hscaffold.core.terminal.prompt.confirm`), `ConfirmAnswer` (`hscaffold.core.terminal.prompt.enums`) and `SETerminalNonInteractiveError` (`hscaffold.core.terminal.exception`, read as no)\n- `GitCaller` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`)\n\nTest helpers: `tests/module/board/release/release/stand_in_host.py` holds `class StandInHost(GitHostAdapter)`, and `tests/module/board/release/sample_release.py` holds `class SampleRelease` with `create(self, root: Path) -> Path`.",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "The hscaffold release command",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/command/board/release.py",
      "src/hscaffold/command/board/board.py"
    ],
    "brief": "Create the command class of `hscaffold release [<version>] [--dry-run]`, with a hidden `--local` that the host's release job uses, and register it at the top level from `BoardCommand.register`, so that the tests of K06 pass. It applies:\n- [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): the trigger, the commands and A1;\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nThe command class holds no logic (no branch, loop, `try`, `with` or comprehension: the `command-logic` convention). It calls `ReleaseFlow` and leaves with its code, as `src/hscaffold/command/board/branches.py` does. Typer is imported only in `command/`.\n\n**Do not touch `src/hscaffold/command/hscaffold.py`**, which ticket T7.01 holds. The root application reaches the new command because `HscaffoldCommand.application()` already calls `BoardCommand().register(app)` with the root app. Keep the `board` group and its commands unchanged. Follow AGENT.md: docstrings, the logger as the last argument, the `Attributes:` list.\n\nInterface (the tests and the code meet on it): `hscaffold/command/board/release.py`: `class ReleaseCommand(LifecycleCommand)`, where `LifecycleCommand` is `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` and gives `_roots().project` and `_leave(ctx, code)`. It holds no logic.\n\nClass constants:\n- `NAME: ClassVar[str] = \"release\"`\n- `HELP: ClassVar[str]`\n- `VERSION_HELP: ClassVar[str]`\n- `DRY_RUN_HELP: ClassVar[str]`\n- `LOCAL_HELP: ClassVar[str]`\n\nMethods:\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def register(self, app: typer.Typer) -> None` adds the top-level command `release` to the root application: `app.command(name=self.NAME, help=self.HELP)(self.release)`.\n- `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)] = None, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=ReleaseCommand.DRY_RUN_HELP)] = False, local: Annotated[bool, typer.Option(\"--local\", help=ReleaseCommand.LOCAL_HELP, hidden=True)] = False) -> None` runs `code = asyncio.run(ReleaseFlow(self._roots().project, version, dry_run, local).release())`, then `self._leave(ctx, code)`.\n\n`hscaffold/command/board/board.py`: `BoardCommand` gains the attribute `release (ReleaseCommand)`, built in `__init__`. Its `register(app)` calls `self.release.register(app)` on the root application before it adds the `board` group.\n\n`ReleaseFlow` is `hscaffold.module.board.release.release.ReleaseFlow`, with `__init__(root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host=None, packs=None, console=None, logger=None)` and `async release() -> int`.\n\nThe `SE` errors end the process through `ErrorReport.guard`: `SEReleaseVersionRefused` exits 2, and the other `SEReleaseError` errors exit 1.",
    "done_when": "`uv run pytest tests/command/board -n 2` passes. `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "`hscaffold/command/board/release.py`: `class ReleaseCommand(LifecycleCommand)`, where `LifecycleCommand` is `hscaffold.command.lifecycle.lifecycle.LifecycleCommand` and gives `_roots().project` and `_leave(ctx, code)`. It holds no logic.\n\nClass constants:\n- `NAME: ClassVar[str] = \"release\"`\n- `HELP: ClassVar[str]`\n- `VERSION_HELP: ClassVar[str]`\n- `DRY_RUN_HELP: ClassVar[str]`\n- `LOCAL_HELP: ClassVar[str]`\n\nMethods:\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def register(self, app: typer.Typer) -> None` adds the top-level command `release` to the root application: `app.command(name=self.NAME, help=self.HELP)(self.release)`.\n- `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)] = None, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=ReleaseCommand.DRY_RUN_HELP)] = False, local: Annotated[bool, typer.Option(\"--local\", help=ReleaseCommand.LOCAL_HELP, hidden=True)] = False) -> None` runs `code = asyncio.run(ReleaseFlow(self._roots().project, version, dry_run, local).release())`, then `self._leave(ctx, code)`.\n\n`hscaffold/command/board/board.py`: `BoardCommand` gains the attribute `release (ReleaseCommand)`, built in `__init__`. Its `register(app)` calls `self.release.register(app)` on the root application before it adds the `board` group.\n\n`ReleaseFlow` is `hscaffold.module.board.release.release.ReleaseFlow`, with `__init__(root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host=None, packs=None, console=None, logger=None)` and `async release() -> int`.\n\nThe `SE` errors end the process through `ErrorReport.guard`: `SEReleaseVersionRefused` exits 2, and the other `SEReleaseError` errors exit 1.",
    "wave": 6
  },
  {
    "id": "K13",
    "title": "READMEs, graphs and adapter pages for the release",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08",
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/module/board/.graphify/",
      "src/hscaffold/model/module/board/README.md",
      "src/hscaffold/model/module/board/.graphify/",
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/",
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/module/setup/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/",
      "docs/technical/adapters/github.md",
      "docs/technical/adapters/gitlab.md"
    ],
    "brief": "Update the READMEs of the folders whose code this ticket changed, and redraw their graphs (TKT-29, the `readme` skill in `.claude/skills/readme/`). The ticket applies [UC-F6-06](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [FL-F6-02](docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md), [E-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), [BR-F6-03](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), in [the repository layout](docs/specs/03-technical/repository-layout.md).\n\nREADMEs:\n- `src/hscaffold/module/board/README.md`: the release flow (`release/`: version, history, suite, report, document, exception), with a Mermaid diagram of plain Git against a host and how a re-run does nothing twice.\n- `src/hscaffold/model/module/board/README.md`: the models `ReleaseChange`, `SuiteResult` and `ReleaseRecord`, and the enums.\n- `src/hscaffold/command/README.md`: the top-level `hscaffold release [<version>] [--dry-run]`, registered by `BoardCommand`, and the hidden `--local` the host's release job runs.\n- `src/hscaffold/module/setup/README.md`: `PipelineRender` fills the `release.yml` part into each host's pipeline.\n- `src/hscaffold/conf/README.md`: the new templates `templates/board/release/` and `templates/adapter/git/<host>/pipeline/release.yml`.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nAdapter pages: in `docs/technical/adapters/github.md` (\"Operations reserved to a person\") and `docs/technical/adapters/gitlab.md` (\"CI pipeline\"), replace \"the release job is not yet in the pipeline / not rendered yet\" with how it is rendered now.\n\nLeave the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/extension/...`) alone: `ticket_tree.py integrate` redraws them. Never edit `docs/specs/`.\n\nBritish English, no em dash. Every link is relative and works.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `--folder src/hscaffold/model/module/board`, `--folder src/hscaffold/command`, `--folder src/hscaffold/module/setup` and `--folder src/hscaffold/conf` each print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
