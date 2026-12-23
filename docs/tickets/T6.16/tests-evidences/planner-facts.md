# 🧭 Planner facts: T6.16

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `acc2df3dc` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.15** (committed on feature/tickets, not merged): `docs/technical/configuration.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/pack/__init__.py`, `src/hscaffold/engine/orchestrator/pack/choice/__init__.py`, `src/hscaffold/engine/orchestrator/pack/choice/choice.py`, `src/hscaffold/engine/orchestrator/pack/exception/__init__.py`, `src/hscaffold/engine/orchestrator/pack/exception/workflow_pack_errors.py`, `src/hscaffold/engine/orchestrator/pack/file/__init__.py`, `src/hscaffold/engine/orchestrator/pack/file/file.py`, `src/hscaffold/engine/orchestrator/pack/kind/__init__.py`, `src/hscaffold/engine/orchestrator/pack/kind/performer.py`, `src/hscaffold/engine/orchestrator/pack/kind/registry.py`, `src/hscaffold/engine/orchestrator/pack/run/__init__.py`, `src/hscaffold/engine/orchestrator/pack/run/factory/__init__.py`, `src/hscaffold/engine/orchestrator/pack/run/factory/factory.py`, `src/hscaffold/engine/orchestrator/pack/run/run.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/README.md`, `src/hscaffold/model/engine/orchestrator/pack/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/enums.py`, `src/hscaffold/model/engine/orchestrator/pack/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/exception/workflow_pack_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/pack.py`, `src/hscaffold/model/engine/orchestrator/pack/step/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/step/step.py`, `tests/engine/orchestrator/pack/choice/test_choice.py`, `tests/engine/orchestrator/pack/default/stand_in_recorder.py`, `tests/engine/orchestrator/pack/default/test_flow.py`, `tests/engine/orchestrator/pack/default/test_neutral.py`, `tests/engine/orchestrator/pack/default/test_parity.py`, `tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py`, `tests/engine/orchestrator/pack/file/helpers.py`, `tests/engine/orchestrator/pack/file/test_file.py`, `tests/engine/orchestrator/pack/kind/test_registry.py`, `tests/engine/orchestrator/pack/run/factory/test_factory.py`, `tests/engine/orchestrator/pack/run/stand_in_performer.py`, `tests/engine/orchestrator/pack/run/test_run.py`, `tests/model/core/config/orchestrator/test_config.py`, `tests/model/engine/orchestrator/pack/pack/helpers.py`, `tests/model/engine/orchestrator/pack/pack/test_control.py`, `tests/model/engine/orchestrator/pack/pack/test_pack.py`, `tests/model/engine/orchestrator/pack/step/test_step.py`, `tests/model/engine/orchestrator/pack/test_enums.py`
- **T5.23** (open): `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/assignee/__init__.py`, `src/hscaffold/module/ticket/assignee/assignee.py`, `src/hscaffold/module/ticket/assignee/exception/__init__.py`, `src/hscaffold/module/ticket/assignee/exception/ticket_assignee_errors.py`, `src/hscaffold/module/ticket/assignee/page/__init__.py`, `src/hscaffold/module/ticket/assignee/page/page.py`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/assignee/__init__.py`, `src/hscaffold/module/ticket/start/rule/assignee/assignee.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/module/ticket/assignee/assignee/conftest.py`, `tests/module/ticket/assignee/assignee/group/test_group.py`, `tests/module/ticket/assignee/assignee/test_claim.py`, `tests/module/ticket/assignee/assignee/test_other.py`, `tests/module/ticket/assignee/assignee/test_plain.py`, `tests/module/ticket/assignee/assignee/test_unattended.py`, `tests/module/ticket/assignee/assignee/test_unverified.py`, `tests/module/ticket/assignee/exception/test_ticket_assignee_errors.py`, `tests/module/ticket/assignee/flow/stand_in_assignee.py`, `tests/module/ticket/assignee/helpers.py`, `tests/module/ticket/assignee/host/stand_in_host.py`, `tests/module/ticket/assignee/lookup/stand_in_lookup.py`, `tests/module/ticket/assignee/page/test_page.py`, `tests/module/ticket/assignee/stand_in_assignee.py`, `tests/module/ticket/assignee/stand_in_host.py`, `tests/module/ticket/assignee/stand_in_lookup.py`, `tests/module/ticket/assignee/stand_in_tool.py`, `tests/module/ticket/assignee/tool/stand_in_tool.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/run/test_assignee.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/start/rule/assignee/test_assignee.py`, `tests/module/ticket/start/rule/rule/assignee/test_assignee.py`, `tests/module/ticket/start/rule/rule/assignee/test_force.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T7.09** (open): `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/capture/__init__.py`, `src/hscaffold/model/module/adoption/capture/enums.py`, `src/hscaffold/model/module/adoption/capture/result/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/application_shot_result_exceptions.py`, `src/hscaffold/model/module/adoption/capture/result/result.py`, `src/hscaffold/model/module/adoption/capture/shot/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/application_shot_exceptions.py`, `src/hscaffold/model/module/adoption/capture/shot/shot.py`, `src/hscaffold/model/module/adoption/capture/target/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/application_target_exceptions.py`, `src/hscaffold/model/module/adoption/capture/target/target.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/capture/__init__.py`, `src/hscaffold/module/adoption/capture/account/__init__.py`, `src/hscaffold/module/adoption/capture/account/account.py`, `src/hscaffold/module/adoption/capture/browser/__init__.py`, `src/hscaffold/module/adoption/capture/browser/browser.py`, `src/hscaffold/module/adoption/capture/browser/factory/__init__.py`, `src/hscaffold/module/adoption/capture/browser/factory/factory.py`, `src/hscaffold/module/adoption/capture/exception/__init__.py`, `src/hscaffold/module/adoption/capture/exception/adoption_capture_errors.py`, `src/hscaffold/module/adoption/capture/plan/__init__.py`, `src/hscaffold/module/adoption/capture/plan/plan.py`, `src/hscaffold/module/adoption/capture/report/__init__.py`, `src/hscaffold/module/adoption/capture/report/report.py`, `src/hscaffold/module/adoption/capture/request/__init__.py`, `src/hscaffold/module/adoption/capture/request/request.py`, `src/hscaffold/module/adoption/capture/run/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/factory.py`, `src/hscaffold/module/adoption/capture/run/run.py`, `src/hscaffold/module/adoption/capture/source/__init__.py`, `src/hscaffold/module/adoption/capture/source/source.py`, `src/hscaffold/module/adoption/capture/step/__init__.py`, `src/hscaffold/module/adoption/capture/step/step.py`, `tests/model/module/adoption/capture/result/test_result.py`, `tests/model/module/adoption/capture/shot/test_shot.py`, `tests/model/module/adoption/capture/target/test_target.py`, `tests/model/module/adoption/capture/test_enums.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/model/module/spec/screenshot/manifest/entry/test_entry.py`, `tests/model/module/spec/screenshot/manifest/test_manifest.py`, `tests/module/adoption/capture/account/test_account.py`, `tests/module/adoption/capture/browser/conftest.py`, `tests/module/adoption/capture/browser/factory/test_factory.py`, `tests/module/adoption/capture/browser/stand_in_site.py`, `tests/module/adoption/capture/browser/test_browser.py`, `tests/module/adoption/capture/exception/test_adoption_capture_errors.py`, `tests/module/adoption/capture/plan/test_plan.py`, `tests/module/adoption/capture/report/test_report.py`, `tests/module/adoption/capture/request/test_request.py`, `tests/module/adoption/capture/run/factory/test_factory.py`, `tests/module/adoption/capture/run/run/conftest.py`, `tests/module/adoption/capture/run/run/helpers.py`, `tests/module/adoption/capture/run/run/test_cleanup.py`, `tests/module/adoption/capture/run/run/test_outcome.py`, `tests/module/adoption/capture/run/run/test_refusal.py`, `tests/module/adoption/capture/run/stand_in_capture.py`, `tests/module/adoption/capture/source/test_source.py`, `tests/module/adoption/capture/step/step/conftest.py`, `tests/module/adoption/capture/step/step/helpers.py`, `tests/module/adoption/capture/step/step/test_capture.py`, `tests/module/adoption/capture/step/step/test_cleanup.py`, `tests/module/adoption/capture/step/step/test_refusal.py`, `tests/module/adoption/capture/step/step/test_secret.py`, `tests/module/spec/screenshot/manifest/test_manifest.py`
- **T8.07** (open): `src/hscaffold/command/README.md`, `src/hscaffold/command/qa/README.md`, `src/hscaffold/command/qa/qa.py`, `src/hscaffold/command/qa/replay.py`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/bug/bug.py`, `src/hscaffold/model/module/qa/bug/exception/__init__.py`, `src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`, `src/hscaffold/model/module/qa/bug/replay/__init__.py`, `src/hscaffold/model/module/qa/bug/replay/enums.py`, `src/hscaffold/model/module/qa/bug/replay/exception/__init__.py`, `src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py`, `src/hscaffold/model/module/qa/bug/replay/replay.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/contract/schema/bug-report.json`, `src/hscaffold/module/qa/replay/__init__.py`, `src/hscaffold/module/qa/replay/exception/__init__.py`, `src/hscaffold/module/qa/replay/exception/replay_errors.py`, `src/hscaffold/module/qa/replay/finding/__init__.py`, `src/hscaffold/module/qa/replay/finding/finding.py`, `src/hscaffold/module/qa/replay/item/__init__.py`, `src/hscaffold/module/qa/replay/item/item.py`, `src/hscaffold/module/qa/replay/replay.py`, `src/hscaffold/module/qa/replay/run/__init__.py`, `src/hscaffold/module/qa/replay/run/factory/__init__.py`, `src/hscaffold/module/qa/replay/run/factory/factory.py`, `src/hscaffold/module/qa/replay/run/run.py`, `src/hscaffold/module/qa/replay/script/__init__.py`, `src/hscaffold/module/qa/replay/script/run/__init__.py`, `src/hscaffold/module/qa/replay/script/run/factory/__init__.py`, `src/hscaffold/module/qa/replay/script/run/factory/factory.py`, `src/hscaffold/module/qa/replay/script/run/run.py`, `src/hscaffold/module/qa/replay/script/runner/__init__.py`, `src/hscaffold/module/qa/replay/script/runner/runner.py`, `src/hscaffold/module/qa/replay/text/__init__.py`, `src/hscaffold/module/qa/replay/text/text.py`, `tests/command/qa/test_qa.py`, `tests/command/qa/test_replay.py`, `tests/e2e/qa/replay/exception/test_replay_errors.py`, `tests/e2e/qa/replay/finding/test_finding.py`, `tests/e2e/qa/replay/item/stand_in_tool.py`, `tests/e2e/qa/replay/item/test_item.py`, `tests/e2e/qa/replay/replay/helpers.py`, `tests/e2e/qa/replay/replay/stand_in_tool.py`, `tests/e2e/qa/replay/replay/test_fingerprint.py`, `tests/e2e/qa/replay/replay/test_item.py`, `tests/e2e/qa/replay/replay/test_usage.py`, `tests/e2e/qa/replay/report/test_report.py`, `tests/e2e/qa/replay/run/factory/test_factory.py`, `tests/e2e/qa/replay/run/run/conftest.py`, `tests/e2e/qa/replay/run/run/helpers.py`, `tests/e2e/qa/replay/run/run/stand_in_runner.py`, `tests/e2e/qa/replay/run/run/test_label.py`, `tests/e2e/qa/replay/run/run/test_outcome.py`, `tests/e2e/qa/replay/run/run/test_refusal.py`, `tests/e2e/qa/replay/script/run/factory/test_factory.py`, `tests/e2e/qa/replay/script/run/helpers.py`, `tests/e2e/qa/replay/script/run/test_run.py`, `tests/e2e/qa/replay/script/runner/test_runner.py`, `tests/e2e/qa/replay/text/test_text.py`, `tests/model/module/qa/bug/replay/test_enums.py`, `tests/model/module/qa/bug/replay/test_replay.py`, `tests/model/module/qa/bug/test_bug.py`, `tests/model/module/qa/bug/test_replays.py`, `tests/module/qa/bug/ledger/test_ledger.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T5.15 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | T7.09 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/git/github/templates/rebases, src/hscaffold/extension/adapter/git/gitlab/templates/rebases, tests/extension/adapter/git/rebase). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T4.07

Commits on `origin/develop`: `ec8ecbf6d` T4.07: CI pipeline per Git host.

- `hscaffold.extension.adapter.git.bitbucket.bitbucket`: class `BitbucketAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CI_FLAG: ClassVar[str]`
  - `CI_ACTOR: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `REASONS: ClassVar[Dict[str, str]]`
  - `INSTEAD: ClassVar[Dict[str, str]]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, api: Optional[BitbucketApi]=None, logger: Optional[Logger]=None) -> None`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.github.github`: class `GitHubAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CI_FLAG: ClassVar[str]`
  - `CI_ACTOR: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `AUTOMERGE_LABEL: ClassVar[str]`
  - `PERSON_LABEL: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `PERSON_LABEL_COLOUR: ClassVar[str]`
  - `CI_FOLDER: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `ISSUE_FORMS: ClassVar[Tuple[str, ...]]`
  - `ISSUE_FOLDER: ClassVar[str]`
  - `MERGE_MUTATION: ClassVar[str]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, store: Optional[CredentialStore]=None, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def automerge_label(self) -> str`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.gitlab.gitlab`: class `GitLabAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CI_FLAG: ClassVar[str]`
  - `CI_ACTOR: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `ISSUE_TEMPLATES: ClassVar[Tuple[str, ...]]`
  - `DEGRADED_OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `ISSUE_FOLDER: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, logger: Optional[Logger]=None) -> None`
  - `def degradations(self) -> List[Degradation]`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.pack.python.python`: class `PythonPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `COMMENT_STYLES: ClassVar[Dict[str, CommentStyle]]`
  - `DEFAULT_TOOLCHAIN: ClassVar[str]`
  - `TOOLCHAINS: ClassVar[Dict[str, Dict[str, Tuple[str, ...]]]]`
  - `TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]]`
  - `CI_COMMAND_NAMES: ClassVar[Tuple[str, ...]]`
  - `HEAVY_COMMANDS: ClassVar[Tuple[str, ...]]`
  - `PYPROJECT_TEMPLATES: ClassVar[Dict[str, str]]`
  - `PACKAGE_TEMPLATE: ClassVar[str]`
  - `TEST_TEMPLATE: ClassVar[str]`
  - `TEST_FILE: ClassVar[str]`
  - `PACKAGE_FALLBACK: ClassVar[str]`
  - `TREE_LANGUAGES: ClassVar[Tuple[TreeLanguage, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def code_models(self, path: str, source: str) -> List[CodeModel]`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
  - `def package_name(self, config: HarnessConfig) -> str`
  - `def template_path(self, template: str) -> Path`
- `hscaffold.model.module.setup.summary.enums`: class `SummaryChoice(StrEnum)`; class `SummaryGroupKind(StrEnum)`; class `SummaryStep(StrEnum)`
- `hscaffold.module.lifecycle.upgrade.render.render`: class `ScopeRender`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, lookup: Optional[AdapterLookup]=None, rules: Optional[RuleRender]=None, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def render_raw(self, config: HarnessConfig, chosen: Optional[AiToolScope]=None) -> Dict[str, str]`
  - `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope]=None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`
- `hscaffold.module.setup.generation.pipeline.render`: class `PipelineRender`
- … 63 more line(s) left out: read the files above.

### T6.04

Commits on `origin/develop`: `131562db9` T6.04: Publish a branch with its automerge pull request.

- `hscaffold.command.board.board`: class `BoardCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
- `hscaffold.command.board.publish`: class `PublishCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `TITLE_HELP: ClassVar[str]`
  - `BODY_FILE_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def publish(self, ctx: typer.Context, title: Annotated[Optional[str], typer.Option('--title', help=PublishCommand.TITLE_HELP)]=None, body_file: Annotated[Optional[Path], typer.Option('--body-file', help=PublishCommand.BODY_FILE_HELP)]=None) -> None`
- `hscaffold.module.board.publication.branch.branch`: class `PublicationBranch`
  - `PREFIXES: ClassVar[Tuple[str, ...]]`
  - `MAIN_PREFIXES: ClassVar[Tuple[str, ...]]`
  - `SHARED_BRANCH: ClassVar[str]`
  - `def __init__(self, root: Path, config: GitConfig, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, branch: str) -> None`
  - `def base(self, branch: str) -> str`
  - `async def current(self) -> str`
- `hscaffold.module.board.publication.exception`: re-exports `SEPublicationAutomergeRefused`, `SEPublicationBodyUnreadable`, `SEPublicationBranchRefused`, `SEPublicationCredentialMissing`, `SEPublicationError`, `SEPublicationPullRequestRefused`, `SEPublicationPushFailed`
- `hscaffold.module.board.publication.exception.publication_errors`: class `SEPublicationError(SEBoardError)`; class `SEPublicationAutomergeRefused(SEPublicationError)`; class `SEPublicationBodyUnreadable(SEPublicationError)`; class `SEPublicationBranchRefused(SEPublicationError)`; class `SEPublicationCredentialMissing(SEPublicationError)`; class `SEPublicationPullRequestRefused(SEPublicationError)`; class `SEPublicationPushFailed(SEPublicationError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.board.publication.publication`: class `BranchPublication(BoardFlow)`
  - `AUTOMERGE_LABEL: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `BRANCH_LINE: ClassVar[str]`
  - `BASE_LINE: ClassVar[str]`
  - `ADDRESS_LINE: ClassVar[str]`
  - `NOT_PUSHED_LINE: ClassVar[str]`
  - `NO_PULL_REQUEST_LINE: ClassVar[str]`
  - `MERGE_TITLE: ClassVar[str]`
  - `MERGE_COMMANDS: ClassVar[Tuple[str, ...]]`
  - `DEGRADED_LINE: ClassVar[str]`
  - `NO_AUTOMERGE_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, title: Optional[str]=None, body_file: Optional[Path]=None, host: Optional[GitHostAdapter]=None, console: Optional[TerminalConsole]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `async def publish(self) -> int`
