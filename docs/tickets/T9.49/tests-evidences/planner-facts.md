# 🧭 Planner facts: T9.49

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `c8a3cf166` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.26** (open): `docs/technical/interfaces/pm-tool.md`, `src/hscaffold/command/board/create.py`, `src/hscaffold/command/claim.py`, `src/hscaffold/extension/adapter/README.md`, `src/hscaffold/extension/adapter/http/client.py`, `src/hscaffold/extension/adapter/http/pm.py`, `src/hscaffold/extension/adapter/pm/README.md`, `src/hscaffold/extension/adapter/pm/assignee.py`, `src/hscaffold/extension/adapter/pm/github/README.md`, `src/hscaffold/extension/adapter/pm/github/assignee/assignee.py`, `src/hscaffold/extension/adapter/pm/github/client/client.py`, `src/hscaffold/extension/adapter/pm/github/github.py`, `src/hscaffold/extension/adapter/pm/gitlab/README.md`, `src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py`, `src/hscaffold/extension/adapter/pm/gitlab/board/board.py`, `src/hscaffold/extension/adapter/pm/gitlab/client/client.py`, `src/hscaffold/extension/adapter/pm/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/pm/gitlab/link/link.py`, `src/hscaffold/extension/adapter/pm/gitlab/reader/reader.py`, `src/hscaffold/extension/adapter/pm/jira/README.md`, `src/hscaffold/extension/adapter/pm/jira/assignee/assignee.py`, `src/hscaffold/extension/adapter/pm/jira/client/client.py`, `src/hscaffold/extension/adapter/pm/jira/jira.py`, `src/hscaffold/extension/adapter/pm/jira/reader/reader.py`, `src/hscaffold/extension/adapter/pm/linear/README.md`, `src/hscaffold/extension/adapter/pm/linear/client/client.py`, `src/hscaffold/extension/adapter/pm/linear/linear.py`, `src/hscaffold/extension/adapter/pm/linear/reader/reader.py`, `src/hscaffold/extension/adapter/pm/none/README.md`, `src/hscaffold/extension/adapter/pm/none/none.py`, `src/hscaffold/extension/adapter/pm/notion/README.md`, `src/hscaffold/extension/adapter/pm/notion/client/client.py`, `src/hscaffold/extension/adapter/pm/notion/notion.py`, `src/hscaffold/extension/adapter/pm/notion/reader/reader.py`, `src/hscaffold/extension/adapter/pm/shortcut/README.md`, `src/hscaffold/extension/adapter/pm/shortcut/client/client.py`, `src/hscaffold/extension/adapter/pm/shortcut/reader/reader.py`, `src/hscaffold/extension/adapter/pm/shortcut/shortcut.py`, `src/hscaffold/extension/adapter/pm/tool.py`, `src/hscaffold/extension/adapter/pm/trello/README.md`, `src/hscaffold/extension/adapter/pm/trello/client/client.py`, `src/hscaffold/extension/adapter/pm/trello/reader/reader.py`, `src/hscaffold/extension/adapter/pm/trello/trello.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/board/creation/creation.py`, `src/hscaffold/module/board/claim/claim.py`, `src/hscaffold/module/board/claim/item/item.py`, `src/hscaffold/module/board/column/column.py`, `src/hscaffold/module/board/issue/approval/approval.py`, `src/hscaffold/module/board/issue/filing/filing.py`, `src/hscaffold/module/board/move/closing/closing.py`, `src/hscaffold/module/board/move/move.py`, `src/hscaffold/module/board/move/parent/parent.py`, `src/hscaffold/module/board/move/replay/replay.py`, `src/hscaffold/module/board/move/waiting/waiting.py`, `src/hscaffold/module/board/sync/card/card.py`, `src/hscaffold/module/board/sync/sync.py`, `src/hscaffold/module/board/view/sync/sync.py`, `src/hscaffold/module/board/view/view.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/bug/filing/filing.py`, `src/hscaffold/module/qa/bug/sink/file/file.py`, `src/hscaffold/module/qa/bug/sink/sink.py`, `src/hscaffold/module/qa/bug/sink/tool/tool.py`, `src/hscaffold/module/qa/replay/item/item.py`, `src/hscaffold/module/qa/replay/replay.py`, `src/hscaffold/module/qa/report/run/run.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/assignee/assignee.py`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `src/hscaffold/module/ticket/start/rule/team/team.py`, `tests/command/claim/stand_in_tool.py`, `tests/contract/mcp/server/fake/tool.py`, `tests/contract/mcp/server/test_read_only.py`, `tests/contract/pm/conftest.py`, `tests/contract/pm/contract.py`, `tests/contract/pm/fake/forgetful_pm_tool.py`, `tests/contract/pm/fake/incomplete_pm_tool.py`, `tests/contract/pm/fake/tool.py`, `tests/contract/pm/github/api/test_client.py`, `tests/contract/pm/github/comment/test_comment.py`, `tests/contract/pm/github/conftest.py`, `tests/contract/pm/github/query/test_document.py`, `tests/contract/pm/github/recording/api.py`, `tests/contract/pm/github/recording/board.py`, `tests/contract/pm/github/recording/handler.py`, `tests/contract/pm/github/scope/test_page.py`, `tests/contract/pm/github/test_board.py`, `tests/contract/pm/github/test_contract.py`, `tests/contract/pm/github/test_link.py`, `tests/contract/pm/github/test_move.py`, `tests/contract/pm/github/test_token.py`, `tests/contract/pm/gitlab/conftest.py`, `tests/contract/pm/gitlab/fake/handler.py`, `tests/contract/pm/gitlab/fake/server.py`, `tests/contract/pm/gitlab/fake/workspace.py`, `tests/contract/pm/gitlab/item/test_assignee.py`, `tests/contract/pm/gitlab/item/test_item.py`, `tests/contract/pm/gitlab/scope/test_page.py`, `tests/contract/pm/gitlab/test_board.py`, `tests/contract/pm/gitlab/test_contract.py`, `tests/contract/pm/gitlab/test_link.py`, `tests/contract/pm/gitlab/test_move.py`, `tests/contract/pm/gitlab/test_token.py`, `tests/contract/pm/jira/api/handler.py`, `tests/contract/pm/jira/api/server.py`, `tests/contract/pm/jira/api/test_server.py`, `tests/contract/pm/jira/conftest.py`, `tests/contract/pm/jira/test_board.py`, `tests/contract/pm/jira/test_contract.py`, `tests/contract/pm/jira/test_credential.py`, `tests/contract/pm/jira/test_registration.py`, `tests/contract/pm/jira/test_workflow.py`, `tests/contract/pm/linear/conftest.py`, `tests/contract/pm/linear/fake/graphql_selection.py`, `tests/contract/pm/linear/fake/handler.py`, `tests/contract/pm/linear/fake/server.py`, `tests/contract/pm/linear/fake/workspace.py`, `tests/contract/pm/linear/test_assignee.py`, `tests/contract/pm/linear/test_board.py`, `tests/contract/pm/linear/test_contract.py`, `tests/contract/pm/linear/test_move.py`, `tests/contract/pm/linear/test_token.py`, `tests/contract/pm/notion/conftest.py`, `tests/contract/pm/notion/server/handler.py`, `tests/contract/pm/notion/server/server.py`, `tests/contract/pm/notion/test_board.py`, `tests/contract/pm/notion/test_contract.py`, `tests/contract/pm/notion/test_failures.py`, `tests/contract/pm/notion/test_registration.py`, `tests/contract/pm/recorded/tools.py`, `tests/contract/pm/shortcut/conftest.py`, `tests/contract/pm/shortcut/fake/handler.py`, `tests/contract/pm/shortcut/fake/server.py`, `tests/contract/pm/shortcut/fake/workspace.py`, `tests/contract/pm/shortcut/test_assignee.py`, `tests/contract/pm/shortcut/test_board.py`, `tests/contract/pm/shortcut/test_contract.py`, `tests/contract/pm/shortcut/test_move.py`, `tests/contract/pm/shortcut/test_token.py`, `tests/contract/pm/test_contract.py`, `tests/contract/pm/test_failures.py`, `tests/contract/pm/test_registration.py`, `tests/contract/pm/trello/conftest.py`, `tests/contract/pm/trello/server/handler.py`, `tests/contract/pm/trello/server/server.py`, `tests/contract/pm/trello/server/test_server.py`, `tests/contract/pm/trello/test_contract.py`, `tests/contract/pm/trello/test_registration.py`, `tests/contract/pm/trello/test_secret.py`, `tests/contract/pm/trello/test_workflow.py`, `tests/core/credential/leak/test_unusable_token.py`, `tests/e2e/parity/git/conftest.py`, `tests/e2e/parity/git/test_board.py`, `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_rule.py`, `tests/e2e/qa/replay/exception/test_replay_errors.py`, `tests/e2e/qa/replay/item/stand_in_tool.py`, `tests/e2e/qa/replay/item/test_item.py`, `tests/e2e/qa/replay/replay/stand_in_tool.py`, `tests/extension/adapter/http/sample_client.py`, `tests/extension/adapter/http/test_client.py`, `tests/extension/adapter/pm/assignee/test_assignee.py`, `tests/extension/adapter/pm/assignee/test_github.py`, `tests/extension/adapter/pm/assignee/test_gitlab.py`, `tests/extension/adapter/pm/assignee/test_jira.py`, `tests/extension/adapter/pm/gitlab/board/test_board.py`, `tests/extension/adapter/pm/gitlab/client/test_client.py`, `tests/extension/adapter/pm/gitlab/conftest.py`, `tests/extension/adapter/pm/gitlab/link/test_link.py`, `tests/extension/adapter/pm/gitlab/reader/test_reader.py`, `tests/extension/adapter/pm/gitlab/test_gitlab.py`, `tests/extension/adapter/pm/jira/client/conftest.py`, `tests/extension/adapter/pm/jira/client/test_client.py`, `tests/extension/adapter/pm/jira/reader/test_issue.py`, `tests/extension/adapter/pm/jira/reader/test_transition.py`, `tests/extension/adapter/pm/linear/client/test_client.py`, `tests/extension/adapter/pm/linear/reader/test_reader.py`, `tests/extension/adapter/pm/linear/test_linear.py`, `tests/extension/adapter/pm/none/test_no_tool.py`, `tests/extension/adapter/pm/notion/client/conftest.py`, `tests/extension/adapter/pm/notion/client/test_client.py`, `tests/extension/adapter/pm/notion/reader/test_database.py`, `tests/extension/adapter/pm/notion/reader/test_page.py`, `tests/extension/adapter/pm/shortcut/client/test_client.py`, `tests/extension/adapter/pm/shortcut/reader/test_reader.py`, `tests/extension/adapter/pm/shortcut/test_shortcut.py`, `tests/extension/adapter/pm/stub_pm_tool.py`, `tests/extension/adapter/pm/test_comment.py`, `tests/extension/adapter/pm/test_project_tool.py`, `tests/extension/adapter/pm/trello/client/conftest.py`, `tests/extension/adapter/pm/trello/client/test_api.py`, `tests/extension/adapter/pm/trello/reader/conftest.py`, `tests/extension/adapter/pm/trello/reader/test_board.py`, `tests/extension/adapter/pm/trello/reader/test_description.py`, `tests/extension/adapter/pm/trello/trello/conftest.py`, `tests/extension/adapter/pm/trello/trello/test_assignees.py`, `tests/extension/adapter/pm/trello/trello/test_credentials.py`, `tests/extension/adapter/pm/trello/trello/test_items.py`, `tests/extension/adapter/pm/trello/trello/test_links.py`, `tests/extension/adapter/pm/trello/trello/test_moves.py`, `tests/module/board/board/creation/refresh/test_refresh.py`, `tests/module/board/board/creation/stand_in_tool.py`, `tests/module/board/board/creation/test_creation.py`, `tests/module/board/board/creation/test_failure.py`, `tests/module/board/board/creation/test_option.py`, `tests/module/board/board/creation/test_tracking.py`, `tests/module/board/claim/claim/conftest.py`, `tests/module/board/claim/claim/helpers.py`, `tests/module/board/claim/claim/network/tool.py`, `tests/module/board/claim/claim/test_hand_over.py`, `tests/module/board/claim/claim/test_release.py`, `tests/module/board/claim/claim/test_release_idle.py`, `tests/module/board/claim/claim/test_take.py`, `tests/module/board/claim/conftest.py`, `tests/module/board/claim/item/test_item.py`, `tests/module/board/claim/stand_in_tool.py`, `tests/module/board/column/stand_in_tool.py`, `tests/module/board/column/test_column.py`, `tests/module/board/issue/approval/stand_in_tool.py`, `tests/module/board/issue/approval/test_approval.py`, `tests/module/board/issue/filing/conftest.py`, `tests/module/board/issue/filing/stand_in_tool.py`, `tests/module/board/issue/filing/test_filing.py`, `tests/module/board/move/closing/test_closing.py`, `tests/module/board/move/conftest.py`, `tests/module/board/move/move/test_column.py`, `tests/module/board/move/move/test_no_tool.py`, `tests/module/board/move/move/test_order.py`, `tests/module/board/move/move/test_tracking.py`, `tests/module/board/move/move/test_unreachable.py`, `tests/module/board/move/move/waiting/conftest.py`, `tests/module/board/move/move/waiting/stand_in_paced.py`, `tests/module/board/move/move/waiting/test_pending.py`, `tests/module/board/move/move/waiting/test_ready.py`, `tests/module/board/move/move/waiting/test_spacing.py`, `tests/module/board/move/move/waiting/test_tracked.py`, `tests/module/board/move/parent/test_parent.py`, `tests/module/board/move/replay/test_replay.py`, `tests/module/board/move/stand_in_tool.py`, `tests/module/board/move/waiting/test_waiting.py`, `tests/module/board/sync/card/test_card.py`, `tests/module/board/sync/sync/conftest.py`, `tests/module/board/sync/sync/test_close.py`, `tests/module/board/sync/sync/test_dry_run.py`, `tests/module/board/sync/sync/test_repair.py`, `tests/module/board/sync/sync/test_second_run.py`, `tests/module/board/sync/sync/test_tool.py`, `tests/module/board/view/sync/stand_in_tool.py`, `tests/module/board/view/sync/test_sync.py`, `tests/module/board/view/view/conftest.py`, `tests/module/board/view/view/helpers.py`, `tests/module/board/view/view/stand_in_tool.py`, `tests/module/board/view/view/test_degraded.py`, `tests/module/board/view/view/test_show.py`, `tests/module/qa/bug/filing/conftest.py`, `tests/module/qa/bug/filing/test_cap.py`, `tests/module/qa/bug/filing/test_item.py`, `tests/module/qa/bug/filing/test_repeat.py`, `tests/module/qa/bug/filing/test_route.py`, `tests/module/qa/bug/filing/test_secret.py`, `tests/module/qa/bug/sink/file/test_file.py`, `tests/module/qa/bug/sink/tool/test_tool.py`, `tests/module/qa/bug/stand_in_tool.py`, `tests/module/qa/report/run/factory/test_factory.py`, `tests/module/qa/report/run/run/conftest.py`, `tests/module/qa/report/run/run/test_repeat.py`, `tests/module/qa/report/run/run/test_run.py`, `tests/module/ticket/assignee/assignee/group/test_group.py`, `tests/module/ticket/assignee/assignee/test_claim.py`, `tests/module/ticket/assignee/assignee/test_other.py`, `tests/module/ticket/assignee/assignee/test_plain.py`, `tests/module/ticket/assignee/assignee/test_unattended.py`, `tests/module/ticket/assignee/assignee/test_unverified.py`, `tests/module/ticket/assignee/flow/stand_in_assignee.py`, `tests/module/ticket/assignee/helpers.py`, `tests/module/ticket/assignee/tool/stand_in_tool.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/run/test_assignee.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/start/rule/rule/force/test_progress.py`, `tests/module/ticket/start/rule/rule/team/conftest.py`, `tests/module/ticket/start/rule/rule/team/helpers.py`, `tests/module/ticket/start/rule/rule/team/refusal/test_publish.py`, `tests/module/ticket/start/rule/rule/team/refusal/test_unreachable.py`, `tests/module/ticket/start/rule/rule/team/test_force.py`, `tests/module/ticket/start/rule/rule/team/test_prerequisite.py`, `tests/module/ticket/start/rule/team/publication/test_publication.py`, `tests/module/ticket/start/rule/team/stand_in_tool.py`, `tests/module/ticket/start/rule/team/team/helpers.py`, `tests/module/ticket/start/rule/team/team/test_forced.py`, `tests/module/ticket/start/rule/team/team/test_publish.py`, `tests/module/ticket/start/rule/team/team/test_read.py`
- **T9.42** (open): `docs/technical/configuration.md`, `docs/technical/interfaces/ai-tool.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json`, `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/claude/rule/layout.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/rule/layout.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/hook.py`, `src/hscaffold/extension/adapter/ai/layout.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/budget/cap/__init__.py`, `src/hscaffold/model/module/rule/budget/cap/cap.py`, `src/hscaffold/model/module/rule/budget/cap/exception/__init__.py`, `src/hscaffold/model/module/rule/budget/cap/exception/session_cap_exceptions.py`, `src/hscaffold/model/module/rule/budget/measure/exception/__init__.py`, `src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py`, `src/hscaffold/model/module/rule/budget/measure/measure.py`, `src/hscaffold/model/module/rule/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/length/__init__.py`, `src/hscaffold/module/lifecycle/doctor/length/length.py`, `src/hscaffold/module/lifecycle/upgrade/render/render.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/budget/budget.py`, `src/hscaffold/module/rule/render/command/__init__.py`, `src/hscaffold/module/rule/render/command/command.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/step/file/file.py`, `tests/contract/README.md`, `tests/contract/hook/contract.py`, `tests/contract/hook/failure/stand_in.py`, `tests/contract/hook/failure/test_failure.py`, `tests/contract/hook/test_wiring.py`, `tests/extension/adapter/ai/hook/test_failure.py`, `tests/extension/adapter/ai/layout/test_cap.py`, `tests/model/module/rule/budget/cap/test_cap.py`, `tests/model/module/rule/budget/measure/test_limit.py`, `tests/model/module/rule/test_enums.py`, `tests/module/lifecycle/doctor/guard/test_guard.py`, `tests/module/lifecycle/doctor/length/test_length.py`, `tests/module/lifecycle/upgrade/practice/test_preview.py`, `tests/module/rule/budget/cap/test_cap.py`, `tests/module/rule/render/command/test_command.py`, `tests/module/setup/generation/practice/test_instruction.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T9.42 |
| `docs/technical/interfaces/ai-tool.md` | T9.42 |
| `docs/technical/interfaces/pm-tool.md` | T9.26 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | T9.26 |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/capture/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | T9.26 |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/engine/orchestrator/run/agent/request.py, src/hscaffold/model/core/config/personal, src/hscaffold/module/ticket/plan, tests/model/core/config/personal, tests/module/ticket/plan). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/module/ticket/plan/document` | 5 of 5 | none |
| `tests/module/ticket/plan/planning` | 5 of 5 | none |
| `tests/module/ticket/plan/question/review` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.48

Commits on `origin/develop`: `cc7766d18` T9.48: A company level, by source.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.command.lifecycle.company.company`: class `CompanyCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `UPDATE_HELP: ClassVar[str]`
  - `ROLLBACK_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def update(self, ctx: typer.Context, rollback: Annotated[bool, typer.Option('--rollback', help=CompanyCommand.ROLLBACK_HELP)]=False) -> None`
- `hscaffold.core.config.company.company`: class `CompanyLevelFile`
  - `LOCK_FILE: ClassVar[str]`
  - `STORE_PARTS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, root: Path, digest: Optional[FolderDigest]=None, logger: Optional[Logger]=None) -> None`
  - `def folder(self, name: str) -> Path`
  - `def pin(self, reference: CompanyReference) -> PackPin`
  - `def parse(self, folder: Path, source: str, name: str) -> CompanyConfig`
  - `def read(self, reference: CompanyReference) -> CompanyConfig`
- `hscaffold.core.config.company.exception`: re-exports `SECompanyLevelCredentialError`, `SECompanyLevelError`, `SECompanyLevelHashError`, `SECompanyLevelInvalidError`, `SECompanyLevelLockedKeyError`, `SECompanyLevelPinError`, `SECompanyLevelUnreadableError`, `SECompanyLevelUnsignedError`
- `hscaffold.core.config.company.exception.company_level_errors`: class `SECompanyLevelError(SEError)`; class `SECompanyLevelCredentialError(SECompanyLevelError)`; class `SECompanyLevelHashError(SECompanyLevelError)`; class `SECompanyLevelInvalidError(SECompanyLevelError)`; class `SECompanyLevelLockedKeyError(SECompanyLevelError)`; class `SECompanyLevelPinError(SECompanyLevelError)`; class `SECompanyLevelUnreadableError(SECompanyLevelError)`; class `SECompanyLevelUnsignedError(SECompanyLevelError)`
- `hscaffold.core.config.file`: class `HarnessConfigFile`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def load(self, path: Path) -> HarnessConfig`
  - `def read_data(self, path: Path) -> JsonValue`
  - `def is_telemetry_on(self, path: Path) -> bool`
  - `def validate(self, data: JsonValue) -> HarnessConfig`
  - `def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig`
  - `def dump(self, config: HarnessSection) -> str`
  - `def write(self, config: HarnessSection, path: Path) -> None`
  - `def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`
- `hscaffold.core.file.digest.digest`: class `FolderDigest`
  - `ALGORITHM: ClassVar[str]`
  - `IGNORED: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def files(self, folder: Path) -> List[str]`
  - `def hash_of(self, folder: Path) -> str`
- `hscaffold.core.file.digest.exception`: re-exports `SEFolderDigestError`, `SEFolderDigestLinkError`, `SEFolderDigestReadError`
- `hscaffold.core.file.digest.exception.folder_digest_errors`: class `SEFolderDigestError(SEError)`; class `SEFolderDigestLinkError(SEFolderDigestError)`; class `SEFolderDigestReadError(SEFolderDigestError)`
- `hscaffold.engine.managed.override.company.company`: class `CompanyOverrideFolder(OverrideFolder)`
  - `def __init__(self, root: Path, company_folder: str, folder: Optional[str]=None, comment_styles: Optional[Mapping[str, CommentStyle]]=None, app_config: Optional[AppConfigFile]=None, team_owned: Optional[Iterable[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport`
- `hscaffold.extension.registry.source.store.store`: class `PackStore`
  - `FOLDER_PARTS: ClassVar[Tuple[str, ...]]`
  - `IGNORED: ClassVar[Tuple[str, ...]]`
  - `ALGORITHM: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def folder(self, kind: PackKind, name: str) -> Path`
  - `def holds(self, kind: PackKind, name: str) -> bool`
  - `def files(self, folder: Path) -> List[str]`
  - `def hash_of(self, folder: Path) -> str`
  - `def place(self, kind: PackKind, name: str, checkout: Path, then: Callable[[], None]) -> Path`
  - `def delete(self, kind: PackKind, name: str) -> None`
- `hscaffold.model.core.config.company.company`: class `CompanyConfig(BaseModel)`
  - `FILE_NAME: ClassVar[str]`
  - `OVERRIDES_FOLDER: ClassVar[str]`
  - `LOCKED_KEY: ClassVar[str]`
  - `SHARED_KEYS: ClassVar[Tuple[str, ...]]`
  - `source: str`
  - `name: str`
  - `settings: Dict[str, JsonValue]`
  - `locked: List[str]`
  - `overrides: Optional[str]`
  - `def is_locked(self, key: str) -> bool`
- `hscaffold.model.core.config.company.exception`: re-exports `SECompanyConfigInvalidLocked`, `SECompanyConfigInvalidName`, `SECompanyConfigInvalidOverrides`, `SECompanyConfigInvalidSettings`, `SECompanyConfigInvalidSource`, `SEInvalidCompanyConfigException`
- `hscaffold.model.core.config.company.exception.company_config_exceptions`: class `SEInvalidCompanyConfigException(SEInvalidModelException)`; class `SECompanyConfigInvalidLocked(SEInvalidCompanyConfigException)`; class `SECompanyConfigInvalidName(SEInvalidCompanyConfigException)`; class `SECompanyConfigInvalidOverrides(SEInvalidCompanyConfigException)`; class `SECompanyConfigInvalidSettings(SEInvalidCompanyConfigException)`; class `SECompanyConfigInvalidSource(SEInvalidCompanyConfigException)`
- `hscaffold.model.core.config.company.reference.exception`: re-exports `SECompanyReferenceInvalidText`, `SECompanyReferenceInvalidUrl`, `SECompanyReferenceInvalidVersion`, `SEInvalidCompanyReferenceException`
- `hscaffold.model.core.config.company.reference.exception.company_reference_exceptions`: class `SEInvalidCompanyReferenceException(SEInvalidModelException)`; class `SECompanyReferenceInvalidText(SEInvalidCompanyReferenceException)`; class `SECompanyReferenceInvalidUrl(SEInvalidCompanyReferenceException)`; class `SECompanyReferenceInvalidVersion(SEInvalidCompanyReferenceException)`
- `hscaffold.model.core.config.company.reference.reference`: class `CompanyReference(BaseModel)`
  - `SEPARATOR: ClassVar[str]`
  - `LATEST: ClassVar[str]`
  - `RANGE_MARKS: ClassVar[Tuple[str, ...]]`
  - `CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `url: str`
  - `version: str`
  - `@property def text(self) -> str`
- `hscaffold.model.core.config.harness.config.config`: class `HarnessConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `project: ProjectConfig`
  - `languages: List[LanguageConfig]`
  - `git: GitConfig`
  - `project_management: ProjectManagementConfig`
  - `ai_tools: List[AiToolConfig]`
  - `modules: ModulesConfig`
  - `rules: Optional[RulesConfig]`
  - `specs: Optional[SpecsConfig]`
  - `telemetry: Optional[bool]`
  - `orchestrator: Optional[OrchestratorConfig]`
  - `gui: Optional[GuiConfig]`
  - `team: Optional[TeamConfig]`
  - `board: Optional[BoardConfig]`
  - `release: Optional[ReleaseConfig]`
  - `qa: Optional[QaConfig]`
  - `tickets: Optional[TicketsConfig]`
  - `packs: Optional[PacksConfig]`
  - `extends: Optional[str]`
  - `@property def language_ids(self) -> List[str]`
  - `@property def company(self) -> Optional[CompanyReference]`
  - `def check_toolchains(self, toolchains: Sequence[PackToolchains]) -> None`
  - `def without_default_toolchains(self, toolchains: Sequence[PackToolchains]) -> HarnessConfig`
- `hscaffold.model.core.config.harness.config.exception`: re-exports `SEHarnessConfigCredential`, `SEHarnessConfigInvalidAiTools`, `SEHarnessConfigInvalidExtends`, `SEHarnessConfigInvalidLanguages`, `SEHarnessConfigInvalidSection`, `SEHarnessConfigInvalidTelemetry`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey`, `SEInvalidHarnessConfigException`
- `hscaffold.model.core.config.harness.config.exception.harness_config_exceptions`: class `SEInvalidHarnessConfigException(SEInvalidModelException)`; class `SEHarnessConfigCredential(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidAiTools(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidLanguages(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidSection(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException)`; class `SEHarnessConfigMissingKey(SEInvalidHarnessConfigException)`; class `SEHarnessConfigUnknownKey(SEInvalidHarnessConfigException)`
- `hscaffold.model.engine.managed.file.exception`: re-exports `SEInvalidManagedFileException`, `SEManagedFileInvalidKind`, `SEManagedFileInvalidLayers`, `SEManagedFileInvalidOverride`, `SEManagedFileInvalidPath`, `SEManagedFileInvalidTemplate`, `SEManagedFileInvalidTool`
- `hscaffold.model.engine.managed.file.exception.managed_file_exceptions`: class `SEInvalidManagedFileException(SEInvalidModelException)`; class `SEManagedFileInvalidKind(SEInvalidManagedFileException)`; class `SEManagedFileInvalidLayers(SEInvalidManagedFileException)`; class `SEManagedFileInvalidOverride(SEInvalidManagedFileException)`; class `SEManagedFileInvalidPath(SEInvalidManagedFileException)`; class `SEManagedFileInvalidTemplate(SEInvalidManagedFileException)`; class `SEManagedFileInvalidTool(SEInvalidManagedFileException)`
- `hscaffold.model.engine.managed.file.file`: class `ManagedFile(BaseModel)`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `path: str`
  - `tool: str`
  - `kind: ManagedFileKind`
  - `template: str`
  - `override: Optional[str]`
  - `layers: Optional[List[OverrideLayer]]`
- `hscaffold.model.engine.managed.override.exception`: re-exports `SEInvalidOverrideException`, `SEInvalidOverrideReportException`, `SEOverrideInvalidContent`, `SEOverrideInvalidMode`, `SEOverrideInvalidPath`, `SEOverrideReportInvalidApplied`, `SEOverrideReportInvalidLayers`, `SEOverrideReportInvalidMerged`, `SEOverrideReportInvalidOrphans`, `SEOverrideReportInvalidSkipped`
- `hscaffold.model.engine.managed.override.exception.override_report_exceptions`: class `SEInvalidOverrideReportException(SEInvalidModelException)`; class `SEOverrideReportInvalidApplied(SEInvalidOverrideReportException)`; class `SEOverrideReportInvalidLayers(SEInvalidOverrideReportException)`; class `SEOverrideReportInvalidMerged(SEInvalidOverrideReportException)`; class `SEOverrideReportInvalidOrphans(SEInvalidOverrideReportException)`; class `SEOverrideReportInvalidSkipped(SEInvalidOverrideReportException)`
- `hscaffold.model.engine.managed.override.layer.exception`: re-exports `SEInvalidOverrideLayerException`, `SEOverrideLayerInvalidHash`, `SEOverrideLayerInvalidPath`
- `hscaffold.model.engine.managed.override.layer.exception.override_layer_exceptions`: class `SEInvalidOverrideLayerException(SEInvalidModelException)`; class `SEOverrideLayerInvalidHash(SEInvalidOverrideLayerException)`; class `SEOverrideLayerInvalidPath(SEInvalidOverrideLayerException)`
- `hscaffold.model.engine.managed.override.layer.layer`: class `OverrideLayer(BaseModel)`
  - `HASH_PATTERN: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `path: str`
  - `hash: str`
- `hscaffold.model.engine.managed.override.report`: class `OverrideReport(BaseModel)`
  - `merged: Dict[str, str]`
  - `applied: List[str]`
  - `skipped: Dict[str, str]`
  - `orphans: List[str]`
  - `layers: Dict[str, List[OverrideLayer]]`
- `hscaffold.model.extension.registry.source.enums`: class `PackKind(StrEnum)`
- `hscaffold.model.module.adoption.state.exception`: re-exports `SEAdoptStateInvalidExtends`, `SEAdoptStateInvalidImportFrom`, `SEAdoptStateInvalidInference`, `SEAdoptStateInvalidNotRead`, `SEAdoptStateInvalidRoot`, `SEAdoptStateInvalidRules`, `SEAdoptStateInvalidScan`, `SEInvalidAdoptStateException`
- `hscaffold.model.module.adoption.state.exception.adopt_state_exceptions`: class `SEInvalidAdoptStateException(SEInvalidModelException)`; class `SEAdoptStateInvalidExtends(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidImportFrom(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidInference(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidNotRead(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidRoot(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidRules(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidScan(SEInvalidAdoptStateException)`
- `hscaffold.model.module.adoption.state.state`: class `AdoptState(BaseModel)`
  - `root: Path`
  - `scan: Optional[ScanResult]`
  - `rules: List[ExtractedRule]`
  - `not_read: List[ScanGap]`
  - `import_from: Optional[ImportSource]`
  - `inference: InferenceConfig`
  - `extends: Optional[str]`
- `hscaffold.model.module.lifecycle.company.change.change`: class `CompanyChange(BaseModel)`
  - `source: str`
  - `current: str`
  - `offered: str`
  - `keys: List[str]`
  - `files: List[str]`
- … 112 more line(s) left out: read the files above.

### T9.46

Commits on `origin/develop`: `27165f713` T9.46: Each step records what shaped its agent.

- `hscaffold.engine.orchestrator.run.agent.request`: class `AgentRunRequestBuilder`
  - `SECTION: ClassVar[str]`
  - `READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `TURN_LIMIT_LINE: ClassVar[str]`
  - `TIME_LIMIT_LINE: ClassVar[str]`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def kind_catalog(self) -> AgentKindCatalog`
  - `def tier_for(self, kind: AgentKind) -> AgentTier`
  - `def tools_for(self, kind: AgentKind) -> List[AgentTool]`
  - `def timeout_for(self, kind: AgentKind) -> int`
  - `def read_only_kinds(self) -> List[AgentKind]`
  - `def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int]=None) -> str`
  - `def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]`
  - `def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int]=None) -> AgentRequest`
- `hscaffold.engine.orchestrator.run.journal.journal`: class `JournalRecorder`
  - `FILE_NAME: ClassVar[str]`
  - `FOLDER_NAME: ClassVar[str]`
  - `TEMPORARY_PREFIX: ClassVar[str]`
  - `TEMPORARY_SUFFIX: ClassVar[str]`
  - `def __init__(self, git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def location(self) -> Path`
  - `def exists(self) -> bool`
  - `def journal(self) -> Optional[RunJournal]`
  - `def parse(self, path: Path) -> RunJournal`
  - `def to_json(self, journal: RunJournal) -> str`
  - `def leftovers(self) -> List[Path]`
  - `def save(self, journal: RunJournal) -> Path`
  - `def begin(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal`
  - `def adopt_plan(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal`
  - `def events(self) -> List[JournalEvent]`
  - `def record_event(self, kind: JournalEventKind, by: str='engine', reason: Optional[str]=None, pid: Optional[int]=None) -> RunJournal`
  - `def task_started(self, task_id: str, tool: Optional[str]=None) -> RunJournal`
  - `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str]=None, shaping: Optional[StepShaping]=None) -> RunJournal`
  - `def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal`
  - `def task_integrated(self, task_id: str) -> RunJournal`
- `hscaffold.engine.orchestrator.run.journal.shaping.shaping`: class `StepShapingBuilder`
  - `PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def pack_input(self, pin: PackPin) -> Optional[ShapingInput]`
  - `def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput`
  - `def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput]=None, company_source: Optional[str]=None, company_version: Optional[str]=None) -> StepShaping`
- `hscaffold.extension.adapter.ai.output`: class `AgentOutputReader(ABC, Generic[PayloadT])`
  - `ADAPTER_ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `RATE_LIMIT_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def tells_rate_limit(self) -> bool`
  - `def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
- `hscaffold.model.engine.orchestrator.run.journal.task.exception`: re-exports `SEInvalidJournalTaskException`, `SEJournalTaskEndedBeforeStarted`, `SEJournalTaskInvalidCreditWait`, `SEJournalTaskInvalidDefinition`, `SEJournalTaskInvalidDigest`, `SEJournalTaskInvalidEnded`, `SEJournalTaskInvalidHandoff`, `SEJournalTaskInvalidId`, `SEJournalTaskInvalidShaping`, `SEJournalTaskInvalidStarted`, `SEJournalTaskInvalidState`, `SEJournalTaskInvalidTool`, `SEJournalTaskMissingHandoff`, `SEJournalTaskMissingStarted`
- `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`: class `SEInvalidJournalTaskException(SEInvalidModelException)`; class `SEJournalTaskEndedBeforeStarted(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidDefinition(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidDigest(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidEnded(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidHandoff(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidId(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidStarted(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidState(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`; class `SEJournalTaskMissingHandoff(SEInvalidJournalTaskException)`; class `SEJournalTaskMissingStarted(SEInvalidJournalTaskException)`
- `hscaffold.model.engine.orchestrator.run.journal.task.task`: class `JournalTask(BaseModel)`
  - `DIGEST_PREFIX: ClassVar[str]`
  - `DIGEST_HEX_LENGTH: ClassVar[int]`
  - `TOOL_PATTERN: ClassVar[str]`
  - `id: str`
  - `digest: str`
  - `state: JournalTaskState`
  - `started: Optional[datetime]`
  - `ended: Optional[datetime]`
  - `handoff: Optional[str]`
  - `tool: Optional[str]`
  - `definition: Optional[str]`
  - `shaping: Optional[StepShaping]`
  - `credit_wait: Optional[CreditWait]`
- `hscaffold.model.engine.orchestrator.run.shaping.enums`: class `ShapingInputKind(StrEnum)`
- `hscaffold.model.engine.orchestrator.run.shaping.exception`: re-exports `SEInvalidStepShapingException`, `SEStepShapingInvalidCompanySource`, `SEStepShapingInvalidCompanyVersion`, `SEStepShapingInvalidInputs`, `SEStepShapingInvalidRefusals`, `SEStepShapingInvalidToolCalls`
- `hscaffold.model.engine.orchestrator.run.shaping.exception.step_shaping_exceptions`: class `SEInvalidStepShapingException(SEInvalidModelException)`; class `SEStepShapingInvalidCompanySource(SEInvalidStepShapingException)`; class `SEStepShapingInvalidCompanyVersion(SEInvalidStepShapingException)`; class `SEStepShapingInvalidInputs(SEInvalidStepShapingException)`; class `SEStepShapingInvalidRefusals(SEInvalidStepShapingException)`; class `SEStepShapingInvalidToolCalls(SEInvalidStepShapingException)`
- `hscaffold.model.engine.orchestrator.run.shaping.input.exception`: re-exports `SEInvalidShapingInputException`, `SEShapingInputInvalidHash`, `SEShapingInputInvalidKind`, `SEShapingInputInvalidName`, `SEShapingInputInvalidPath`, `SEShapingInputInvalidVersion`, `SEShapingInputMissingName`
- `hscaffold.model.engine.orchestrator.run.shaping.input.exception.shaping_input_exceptions`: class `SEInvalidShapingInputException(SEInvalidModelException)`; class `SEShapingInputInvalidHash(SEInvalidShapingInputException)`; class `SEShapingInputInvalidKind(SEInvalidShapingInputException)`; class `SEShapingInputInvalidName(SEInvalidShapingInputException)`; class `SEShapingInputInvalidPath(SEInvalidShapingInputException)`; class `SEShapingInputInvalidVersion(SEInvalidShapingInputException)`; class `SEShapingInputMissingName(SEInvalidShapingInputException)`
- `hscaffold.model.engine.orchestrator.run.shaping.input.input`: class `ShapingInput(BaseModel)`
  - `NOT_KNOWN: ClassVar[str]`
  - `HASH_PATTERN: ClassVar[str]`
  - `PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]]`
  - `kind: ShapingInputKind`
  - `name: Optional[str]`
  - `version: Optional[str]`
  - `hash: Optional[str]`
  - `path: Optional[str]`
  - `@property def key(self) -> str`
- `hscaffold.model.engine.orchestrator.run.shaping.shaping`: class `StepShaping(BaseModel)`
  - `inputs: List[ShapingInput]`
  - `company_source: Optional[str]`
  - `company_version: Optional[str]`
  - `tool_calls: Optional[Dict[str, int]]`
  - `refusals: Optional[List[HookRefusal]]`
  - `def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]`
  - `def telemetry(self) -> StepShaping`
- `hscaffold.model.extension.adapter.ai.run.output.exception`: re-exports `SEAgentOutputInvalidCostUsd`, `SEAgentOutputInvalidRateLimited`, `SEAgentOutputInvalidRefusals`, `SEAgentOutputInvalidResult`, `SEAgentOutputInvalidText`, `SEAgentOutputInvalidTokens`, `SEAgentOutputInvalidToolCalls`, `SEInvalidAgentOutputException`
- `hscaffold.model.extension.adapter.ai.run.output.exception.agent_output_exceptions`: class `SEInvalidAgentOutputException(SEInvalidModelException)`; class `SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidResult(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidText(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidTokens(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)`
- `hscaffold.model.extension.adapter.ai.run.output.output`: class `AgentOutput(BaseModel)`
  - `COST_USD_MIN: ClassVar[float]`
  - `text: str`
  - `result: Optional[Dict[str, JsonValue]]`
  - `tokens: Optional[Dict[str, int]]`
  - `rate_limited: bool`
  - `cost_usd: Optional[float]`
  - `tool_calls: Optional[Dict[str, int]]`
  - `refusals: Optional[List[HookRefusal]]`
- `hscaffold.model.extension.adapter.ai.run.refusal.exception`: re-exports `SEHookRefusalInvalidHook`, `SEHookRefusalInvalidTool`, `SEInvalidHookRefusalException`
- `hscaffold.model.extension.adapter.ai.run.refusal.exception.hook_refusal_exceptions`: class `SEInvalidHookRefusalException(SEInvalidModelException)`; class `SEHookRefusalInvalidHook(SEInvalidHookRefusalException)`; class `SEHookRefusalInvalidTool(SEInvalidHookRefusalException)`
- `hscaffold.model.extension.adapter.ai.run.refusal.refusal`: class `HookRefusal(BaseModel)`
  - `hook: str`
  - `tool: AgentTool`
- `hscaffold.model.module.rule.efficiency.step.exception`: re-exports `SEInvalidStepFiguresException`, `SEStepFiguresInvalidCost`, `SEStepFiguresInvalidFindings`, `SEStepFiguresInvalidRework`, `SEStepFiguresInvalidShaping`, `SEStepFiguresInvalidTask`, `SEStepFiguresInvalidTicket`, `SEStepFiguresInvalidTimeS`, `SEStepFiguresInvalidTokens`
- `hscaffold.model.module.rule.efficiency.step.exception.step_figures_exceptions`: class `SEInvalidStepFiguresException(SEInvalidModelException)`; class `SEStepFiguresInvalidCost(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidFindings(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidRework(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidShaping(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTask(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTicket(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTimeS(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTokens(SEInvalidStepFiguresException)`
- `hscaffold.model.module.rule.efficiency.step.step`: class `StepFigures(BaseModel)`
  - `COUNT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidStepFiguresException]]]`
  - `ticket: str`
  - `task: str`
  - `shaping: Optional[StepShaping]`
  - `time_s: Optional[int]`
  - `tokens: Optional[int]`
  - `cost: Optional[float]`
  - `rework: Optional[int]`
  - `findings: Optional[int]`
- `hscaffold.model.module.rule.efficiency.variant.exception`: re-exports `SEInvalidVariantGroupException`, `SEVariantGroupInvalidContext`, `SEVariantGroupInvalidCost`, `SEVariantGroupInvalidFindings`, `SEVariantGroupInvalidKind`, `SEVariantGroupInvalidRework`, `SEVariantGroupInvalidSteps`, `SEVariantGroupInvalidTimeS`, `SEVariantGroupInvalidTokens`, `SEVariantGroupInvalidValue`
- `hscaffold.model.module.rule.efficiency.variant.exception.variant_group_exceptions`: class `SEInvalidVariantGroupException(SEInvalidModelException)`; class `SEVariantGroupInvalidContext(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidCost(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidFindings(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidKind(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidRework(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidSteps(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidTimeS(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidTokens(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidValue(SEInvalidVariantGroupException)`
- `hscaffold.model.module.rule.efficiency.variant.variant`: class `VariantGroup(BaseModel)`
  - `STEPS_MIN: ClassVar[int]`
  - `COUNT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidVariantGroupException]]]`
  - `kind: ShapingInputKind`
  - `value: str`
  - `context: str`
  - `steps: int`
  - `time_s: Optional[int]`
  - `tokens: Optional[int]`
  - `cost: Optional[float]`
  - `rework: Optional[int]`
  - `findings: Optional[int]`
- `hscaffold.module.rule.efficiency.report.variant.variant`: class `VariantComparison`
  - `NOT_KNOWN: ClassVar[str]`
  - `NONE: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `HEADER: ClassVar[str]`
  - `SEPARATOR: ClassVar[str]`
  - `EMPTY: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str`
  - `def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str`
  - `def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]`
  - `def section(self, groups: Sequence[VariantGroup]) -> str`

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `hscaffold.engine.orchestrator.run.agent.request.AgentRunRequestBuilder` (`src/hscaffold/engine/orchestrator/run/agent/request.py`): `src/hscaffold/engine/orchestrator/run/agent/call/call.py`, `src/hscaffold/engine/orchestrator/run/agent/call/factory/factory.py`, `src/hscaffold/module/ticket/agent/request/request.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `tests/contract/ai/headless/test_contract.py`, `tests/contract/ai/headless/test_unavailable.py`, `tests/contract/ai/opencode/test_headless.py`, `tests/contract/ai/pack/neutral/test_kind.py`, `tests/contract/brief/test_delimiter.py`, `tests/contract/brief/test_planted.py` and 18 more
- `hscaffold.model.core.config.personal.exception.personal_settings_exceptions.SEInvalidPersonalSettingsException` (`src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`): `src/hscaffold/model/core/config/personal/exception/__init__.py`
- `hscaffold.model.core.config.personal.exception.personal_settings_exceptions.SEPersonalSettingsInvalidTeam` (`src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`): `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/settings.py`, `tests/model/core/config/personal/test_settings.py`
- `hscaffold.model.core.config.personal.settings.PersonalSettings` (`src/hscaffold/model/core/config/personal/settings.py`): `src/hscaffold/core/config/people/settings/settings.py`, `tests/core/config/people/settings/test_settings.py`, `tests/model/core/config/personal/test_settings.py`
- `hscaffold.model.core.config.personal.team.exception.personal_team_exceptions.SEInvalidPersonalTeamException` (`src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`): `src/hscaffold/model/core/config/personal/team/exception/__init__.py`
- `hscaffold.model.core.config.personal.team.exception.personal_team_exceptions.SEPersonalTeamInvalidMe` (`src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`): `src/hscaffold/model/core/config/personal/team/exception/__init__.py`, `src/hscaffold/model/core/config/personal/team/team.py`, `tests/model/core/config/personal/team/test_team.py`, `tests/model/core/config/personal/test_settings.py`
- `hscaffold.model.core.config.personal.team.team.PersonalTeam` (`src/hscaffold/model/core/config/personal/team/team.py`): `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/model/core/config/personal/settings.py`, `tests/model/core/config/personal/team/test_team.py`, `tests/model/core/config/personal/test_settings.py`
- `hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate` (`src/hscaffold/module/ticket/plan/approval/gate.py`): `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/run/gate/gate.py`, `tests/e2e/parity/plan/test_approval.py`, `tests/e2e/parity/run/test_wave.py`, `tests/module/ticket/approval/plan/test_gate.py`, `tests/module/ticket/plan/approval/test_gate.py`, `tests/module/ticket/run/run/test_push.py`, `tests/module/ticket/run/run/test_resume.py`
- `hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement` (`src/hscaffold/module/ticket/plan/arrangement/arrangement.py`): `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/question/detection/detection.py`, `src/hscaffold/module/ticket/plan/question/review/review.py`, `src/hscaffold/module/ticket/plan/question/task/task.py`, `tests/contract/ai/pack/neutral/test_kind.py`, `tests/e2e/parity/plan/test_graph.py`, `tests/module/ticket/plan/arrangement/test_arrangement.py`, `tests/module/ticket/plan/arrangement/test_interface.py`, `tests/module/ticket/plan/document/test_file.py` and 1 more
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile` (`src/hscaffold/module/ticket/plan/document/document.py`): `src/hscaffold/module/board/activity/approval/approval.py`, `src/hscaffold/module/board/sync/state/state.py`, `src/hscaffold/module/board/view/state/state.py`, `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/rule/hook/guard/ownership/ownership.py`, `src/hscaffold/module/spec/impact/plan/plan.py`, `src/hscaffold/module/spec/impact/project/project.py`, `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/group/planning/planning.py` and 74 more
- `hscaffold.module.ticket.plan.fact.fact.PlannerFacts` (`src/hscaffold/module/ticket/plan/fact/fact.py`): `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/area/area.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/e2e/parity/plan/test_approval.py`, `tests/module/ticket/plan/fact/test_facts.py`, `tests/module/ticket/plan/fact/test_holding.py`
- `hscaffold.module.ticket.plan.planning.TicketPlanning` (`src/hscaffold/module/ticket/plan/planning.py`): `src/hscaffold/module/ticket/group/planning/planning.py`, `tests/e2e/parity/plan/conftest.py`, `tests/module/ticket/plan/planning/helpers.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/question/test_planning.py`
- `hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection` (`src/hscaffold/module/ticket/plan/question/detection/detection.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/detection/test_catalog.py`, `tests/module/ticket/plan/question/detection/test_detection.py`, `tests/module/ticket/plan/question/detection/test_words.py`, `tests/module/ticket/plan/question/review/helpers.py`
- `hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview` (`src/hscaffold/module/ticket/plan/question/review/review.py`): `src/hscaffold/module/ticket/plan/planning.py`, `tests/module/ticket/plan/question/review/helpers.py`, `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- `hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt` (`src/hscaffold/module/ticket/plan/question/task/task.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/task/test_task.py`
- `hscaffold.module.ticket.plan.question.view.view.PlanQuestionView` (`src/hscaffold/module/ticket/plan/question/view/view.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/view/test_view.py`
- `tests.module.ticket.plan.helpers.a_plan` (`tests/module/ticket/plan/helpers.py`): `tests/module/ticket/pack/selection/selection/test_recorded.py`, `tests/module/ticket/plan/arrangement/test_arrangement.py`, `tests/module/ticket/plan/document/test_file.py`, `tests/module/ticket/plan/document/test_icon.py`, `tests/module/ticket/plan/document/test_view.py`, `tests/module/ticket/plan/document/workflow/test_record.py`, `tests/module/ticket/plan/document/workflow/test_show.py`, `tests/module/ticket/plan/question/task/test_task.py`
- `tests.module.ticket.plan.helpers.a_task` (`tests/module/ticket/plan/helpers.py`): `tests/command/ticket/helpers.py`, `tests/command/ticket/test_run.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/module/rule/hook/check/failure/owner/test_owner.py`, `tests/module/rule/hook/guard/ownership/helpers.py`, `tests/module/rule/hook/guard/ownership/test_glob.py`, `tests/module/ticket/done/check/helpers.py`, `tests/module/ticket/done/check/project/helpers.py`, `tests/module/ticket/plan/arrangement/test_arrangement.py`, `tests/module/ticket/plan/arrangement/test_interface.py` and 8 more
- `tests.module.ticket.plan.planning.helpers.a_task` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/question/test_planning.py`
- `tests.module.ticket.plan.planning.helpers.adapter` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/planning/test_workflow.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py` and 2 more
- `tests.module.ticket.plan.planning.helpers.an_answer` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/planning/test_workflow.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py` and 2 more
- `tests.module.ticket.plan.planning.helpers.cyclic_tasks` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_refusal.py`
- `tests.module.ticket.plan.planning.helpers.log_folder` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_plan.py`
- `tests.module.ticket.plan.planning.helpers.plan` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`
- `tests.module.ticket.plan.planning.helpers.planning` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/question/test_planning.py`
- `tests.module.ticket.plan.planning.helpers.project` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/question/test_planning.py`
- `tests.module.ticket.plan.planning.helpers.prompts` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/question/test_planning.py`
- `tests.module.ticket.plan.planning.helpers.valid_tasks` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/planning/test_workflow.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py` and 2 more
- `tests.module.ticket.plan.question.conftest.terminal` (`tests/module/ticket/plan/question/conftest.py`): `tests/module/ticket/plan/question/review/helpers.py`, `tests/module/ticket/plan/question/task/test_task.py`, `tests/module/ticket/plan/question/test_planning.py`, `tests/module/ticket/plan/question/view/test_view.py`
- `tests.module.ticket.plan.question.review.helpers.a_project` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_unattended.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- `tests.module.ticket.plan.question.review.helpers.approve` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_unattended.py`
- `tests.module.ticket.plan.question.review.helpers.covering_tasks` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_workflow.py`
- `tests.module.ticket.plan.question.review.helpers.run_review` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_unattended.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- `tests.module.ticket.plan.question.review.helpers.storage_tasks` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_unattended.py`
- `tests.module.ticket.plan.question.review.helpers.unread` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_unattended.py`
