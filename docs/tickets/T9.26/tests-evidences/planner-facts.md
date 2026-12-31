# 🧭 Planner facts: T9.26

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `892112343` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.32** (open): `docs/technical/configuration.md`, `src/hscaffold/command/board/babysit/__init__.py`, `src/hscaffold/command/board/babysit/babysit.py`, `src/hscaffold/command/board/board.py`, `src/hscaffold/command/board/watch/__init__.py`, `src/hscaffold/command/board/watch/watch.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/board/watch/classifier.md`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/board/config.py`, `src/hscaffold/model/core/config/board/exception/__init__.py`, `src/hscaffold/model/core/config/board/exception/board_config_exceptions.py`, `src/hscaffold/model/core/config/board/watch/__init__.py`, `src/hscaffold/model/core/config/board/watch/exception/__init__.py`, `src/hscaffold/model/core/config/board/watch/exception/board_watch_config_exceptions.py`, `src/hscaffold/model/core/config/board/watch/watch.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/watch/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/enums.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`, `src/hscaffold/model/module/board/watch/classification/__init__.py`, `src/hscaffold/model/module/board/watch/classification/classification.py`, `src/hscaffold/model/module/board/watch/classification/enums.py`, `src/hscaffold/model/module/board/watch/classification/exception/__init__.py`, `src/hscaffold/model/module/board/watch/classification/exception/comment_classification_exceptions.py`, `src/hscaffold/model/module/board/watch/comment/__init__.py`, `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`, `src/hscaffold/model/module/board/watch/enums.py`, `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`, `src/hscaffold/model/module/board/watch/round/__init__.py`, `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`, `src/hscaffold/model/module/board/watch/round/round.py`, `src/hscaffold/model/module/board/watch/table/__init__.py`, `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`, `src/hscaffold/model/module/board/watch/table/table.py`, `src/hscaffold/model/module/board/watch/watch.py`, `src/hscaffold/model/module/mcp/README.md`, `src/hscaffold/model/module/mcp/argument/argument.py`, `src/hscaffold/model/module/mcp/argument/exception/__init__.py`, `src/hscaffold/model/module/mcp/argument/exception/mcp_tool_arguments_exceptions.py`, `src/hscaffold/model/module/mcp/catalog/entry/enums.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/watch/__init__.py`, `src/hscaffold/module/board/watch/bound/__init__.py`, `src/hscaffold/module/board/watch/bound/bound.py`, `src/hscaffold/module/board/watch/catalog/__init__.py`, `src/hscaffold/module/board/watch/catalog/catalog.py`, `src/hscaffold/module/board/watch/classifier/__init__.py`, `src/hscaffold/module/board/watch/classifier/classifier.py`, `src/hscaffold/module/board/watch/diff/__init__.py`, `src/hscaffold/module/board/watch/diff/diff.py`, `src/hscaffold/module/board/watch/exception/__init__.py`, `src/hscaffold/module/board/watch/exception/watch_errors.py`, `src/hscaffold/module/board/watch/fix/__init__.py`, `src/hscaffold/module/board/watch/fix/fix.py`, `src/hscaffold/module/board/watch/fix/wait/__init__.py`, `src/hscaffold/module/board/watch/fix/wait/wait.py`, `src/hscaffold/module/board/watch/notice/__init__.py`, `src/hscaffold/module/board/watch/notice/notice.py`, `src/hscaffold/module/board/watch/sort/__init__.py`, `src/hscaffold/module/board/watch/sort/sort.py`, `src/hscaffold/module/board/watch/status/__init__.py`, `src/hscaffold/module/board/watch/status/status.py`, `src/hscaffold/module/board/watch/store/__init__.py`, `src/hscaffold/module/board/watch/store/store.py`, `src/hscaffold/module/board/watch/table/__init__.py`, `src/hscaffold/module/board/watch/table/table.py`, `src/hscaffold/module/board/watch/watch.py`, `src/hscaffold/module/mcp/README.md`, `src/hscaffold/module/mcp/server/factory/factory.py`, `src/hscaffold/module/mcp/tool/watch/__init__.py`, `src/hscaffold/module/mcp/tool/watch/watch.py`, `tests/command/board/babysit/test_babysit.py`, `tests/command/board/test_board.py`, `tests/command/board/watch/test_watch.py`, `tests/contract/mcp/catalog/test_catalog.py`, `tests/contract/mcp/server/conftest.py`, `tests/contract/mcp/server/test_stdio.py`, `tests/contract/mcp/server/test_untrusted.py`, `tests/model/core/config/board/test_config.py`, `tests/model/core/config/board/watch/test_watch.py`, `tests/model/module/board/watch/catalog/test_catalog.py`, `tests/model/module/board/watch/catalog/test_enums.py`, `tests/model/module/board/watch/classification/test_classification.py`, `tests/model/module/board/watch/classification/test_enums.py`, `tests/model/module/board/watch/comment/test_comment.py`, `tests/model/module/board/watch/round/test_round.py`, `tests/model/module/board/watch/table/test_table.py`, `tests/model/module/board/watch/test_enums.py`, `tests/model/module/board/watch/test_watch.py`, `tests/model/module/mcp/argument/test_argument.py`, `tests/model/module/mcp/catalog/entry/test_enums.py`, `tests/module/board/watch/bound/test_bound.py`, `tests/module/board/watch/catalog/test_catalog.py`, `tests/module/board/watch/classifier/stand_in_classifier.py`, `tests/module/board/watch/classifier/test_classifier.py`, `tests/module/board/watch/diff/test_diff.py`, `tests/module/board/watch/exception/test_watch_errors.py`, `tests/module/board/watch/fix/wait/test_wait.py`, `tests/module/board/watch/notice/recording_sink.py`, `tests/module/board/watch/notice/test_notice.py`, `tests/module/board/watch/sort/test_sort.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py`, `tests/module/board/watch/table/test_table.py`, `tests/module/board/watch/watch/conftest.py`, `tests/module/board/watch/watch/fake/classifier.py`, `tests/module/board/watch/watch/fake/host.py`, `tests/module/board/watch/watch/fake/lookup.py`, `tests/module/board/watch/watch/fake/sink.py`, `tests/module/board/watch/watch/helpers.py`, `tests/module/board/watch/watch/test_fix.py`, `tests/module/board/watch/watch/test_safety.py`, `tests/module/board/watch/watch/test_sorting.py`, `tests/module/board/watch/watch/test_status.py`, `tests/module/mcp/server/factory/test_factory.py`, `tests/module/mcp/tool/watch/counting_classifier.py`, `tests/module/mcp/tool/watch/spy_board.py`, `tests/module/mcp/tool/watch/stand_in_lookup.py`, `tests/module/mcp/tool/watch/test_watch.py`
- **T9.45** (open): `docs/manual/f03-harness-lifecycle.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/workflow.py`, `src/hscaffold/engine/managed/README.md`, `src/hscaffold/engine/managed/agent/agent.py`, `src/hscaffold/engine/managed/layer/__init__.py`, `src/hscaffold/engine/managed/layer/agent/__init__.py`, `src/hscaffold/engine/managed/layer/agent/agent.py`, `src/hscaffold/engine/managed/layer/application/__init__.py`, `src/hscaffold/engine/managed/layer/application/application.py`, `src/hscaffold/engine/managed/layer/base.py`, `src/hscaffold/engine/managed/layer/chain/__init__.py`, `src/hscaffold/engine/managed/layer/chain/chain.py`, `src/hscaffold/engine/managed/layer/exception/__init__.py`, `src/hscaffold/engine/managed/layer/exception/pack_layer_errors.py`, `src/hscaffold/engine/managed/layer/merge/__init__.py`, `src/hscaffold/engine/managed/layer/merge/merge.py`, `src/hscaffold/engine/managed/layer/rule/__init__.py`, `src/hscaffold/engine/managed/layer/rule/rule.py`, `src/hscaffold/engine/managed/layer/workflow/__init__.py`, `src/hscaffold/engine/managed/layer/workflow/workflow.py`, `src/hscaffold/extension/registry/README.md`, `src/hscaffold/extension/registry/source/exception/__init__.py`, `src/hscaffold/extension/registry/source/exception/pack_source_errors.py`, `src/hscaffold/extension/registry/source/lock/lock.py`, `src/hscaffold/extension/registry/source/source.py`, `src/hscaffold/model/engine/managed/README.md`, `src/hscaffold/model/engine/managed/layer/__init__.py`, `src/hscaffold/model/engine/managed/layer/base/__init__.py`, `src/hscaffold/model/engine/managed/layer/base/base.py`, `src/hscaffold/model/engine/managed/layer/base/exception/__init__.py`, `src/hscaffold/model/engine/managed/layer/base/exception/pack_base_exceptions.py`, `src/hscaffold/model/engine/managed/layer/change/__init__.py`, `src/hscaffold/model/engine/managed/layer/change/change.py`, `src/hscaffold/model/engine/managed/layer/change/exception/__init__.py`, `src/hscaffold/model/engine/managed/layer/change/exception/layer_change_exceptions.py`, `src/hscaffold/model/engine/managed/layer/enums.py`, `src/hscaffold/model/engine/managed/layer/extension/__init__.py`, `src/hscaffold/model/engine/managed/layer/extension/exception/__init__.py`, `src/hscaffold/model/engine/managed/layer/extension/exception/pack_extension_exceptions.py`, `src/hscaffold/model/engine/managed/layer/extension/extension.py`, `src/hscaffold/model/engine/managed/layer/item/__init__.py`, `src/hscaffold/model/engine/managed/layer/item/exception/__init__.py`, `src/hscaffold/model/engine/managed/layer/item/exception/pack_item_exceptions.py`, `src/hscaffold/model/engine/managed/layer/item/item.py`, `src/hscaffold/model/engine/managed/layer/merge/__init__.py`, `src/hscaffold/model/engine/managed/layer/merge/exception/__init__.py`, `src/hscaffold/model/engine/managed/layer/merge/exception/pack_merge_exceptions.py`, `src/hscaffold/model/engine/managed/layer/merge/merge.py`, `src/hscaffold/model/engine/managed/layer/overlap/__init__.py`, `src/hscaffold/model/engine/managed/layer/overlap/exception/__init__.py`, `src/hscaffold/model/engine/managed/layer/overlap/exception/pack_overlap_exceptions.py`, `src/hscaffold/model/engine/managed/layer/overlap/overlap.py`, `src/hscaffold/model/engine/managed/layer/policy/__init__.py`, `src/hscaffold/model/engine/managed/layer/policy/exception/__init__.py`, `src/hscaffold/model/engine/managed/layer/policy/exception/layer_policy_exceptions.py`, `src/hscaffold/model/engine/managed/layer/policy/policy.py`, `src/hscaffold/model/extension/registry/source/manifest/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/manifest/exception/pack_manifest_exceptions.py`, `src/hscaffold/model/extension/registry/source/manifest/manifest.py`, `src/hscaffold/model/extension/registry/source/pin/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/pin/exception/pack_pin_exceptions.py`, `src/hscaffold/model/extension/registry/source/pin/pin.py`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/workflow/merge/__init__.py`, `src/hscaffold/model/module/lifecycle/workflow/merge/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/workflow/merge/exception/extension_merge_exceptions.py`, `src/hscaffold/model/module/lifecycle/workflow/merge/merge.py`, `src/hscaffold/model/module/lifecycle/workflow/plan/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/workflow/plan/exception/workflow_update_plan_exceptions.py`, `src/hscaffold/model/module/lifecycle/workflow/plan/plan.py`, `src/hscaffold/model/module/lifecycle/workflow/resolved/__init__.py`, `src/hscaffold/model/module/lifecycle/workflow/resolved/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/workflow/resolved/exception/resolved_workflow_pack_exceptions.py`, `src/hscaffold/model/module/lifecycle/workflow/resolved/resolved.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/workflow/custom/custom.py`, `src/hscaffold/module/lifecycle/workflow/diagram/diagram.py`, `src/hscaffold/module/lifecycle/workflow/extension/__init__.py`, `src/hscaffold/module/lifecycle/workflow/extension/extension.py`, `src/hscaffold/module/lifecycle/workflow/preview/preview.py`, `src/hscaffold/module/lifecycle/workflow/update/update.py`, `tests/command/workflow/test_workflow.py`, `tests/engine/managed/agent/agent/conftest.py`, `tests/engine/managed/agent/agent/test_team.py`, `tests/engine/managed/layer/agent/test_agent.py`, `tests/engine/managed/layer/application/test_application.py`, `tests/engine/managed/layer/chain/test_chain.py`, `tests/engine/managed/layer/exception/test_pack_layer_errors.py`, `tests/engine/managed/layer/merge/test_merge.py`, `tests/engine/managed/layer/rule/test_rule.py`, `tests/engine/managed/layer/stand_in_layering.py`, `tests/engine/managed/layer/test_base.py`, `tests/engine/managed/layer/workflow/test_workflow.py`, `tests/extension/registry/source/exception/test_pack_source_errors.py`, `tests/extension/registry/source/lock/test_file.py`, `tests/extension/registry/source/source/conftest.py`, `tests/extension/registry/source/source/test_base.py`, `tests/model/engine/managed/layer/base/test_base.py`, `tests/model/engine/managed/layer/change/test_change.py`, `tests/model/engine/managed/layer/extension/test_extension.py`, `tests/model/engine/managed/layer/item/test_item.py`, `tests/model/engine/managed/layer/merge/test_merge.py`, `tests/model/engine/managed/layer/overlap/test_overlap.py`, `tests/model/engine/managed/layer/policy/test_policy.py`, `tests/model/engine/managed/layer/test_enums.py`, `tests/model/extension/registry/source/manifest/test_manifest.py`, `tests/model/extension/registry/source/pin/test_pin.py`, `tests/model/module/lifecycle/workflow/merge/test_merge.py`, `tests/model/module/lifecycle/workflow/plan/test_plan.py`, `tests/model/module/lifecycle/workflow/resolved/test_resolved.py`, `tests/module/lifecycle/workflow/custom/custom/test_check.py`, `tests/module/lifecycle/workflow/custom/custom/test_explain.py`, `tests/module/lifecycle/workflow/custom/custom/test_extension.py`, `tests/module/lifecycle/workflow/custom/custom/test_new.py`, `tests/module/lifecycle/workflow/diagram/test_diagram.py`, `tests/module/lifecycle/workflow/extension/extension/conftest.py`, `tests/module/lifecycle/workflow/extension/extension/helpers.py`, `tests/module/lifecycle/workflow/extension/extension/test_merges.py`, `tests/module/lifecycle/workflow/extension/extension/test_read.py`, `tests/module/lifecycle/workflow/extension/extension/test_resolve.py`, `tests/module/lifecycle/workflow/preview/test_preview.py`, `tests/module/lifecycle/workflow/update/update/extension/conftest.py`, `tests/module/lifecycle/workflow/update/update/extension/helpers.py`, `tests/module/lifecycle/workflow/update/update/extension/test_merge.py`, `tests/module/lifecycle/workflow/update/update/extension/test_overlap.py`
- **T9.62** (open): `docs/technical/parity.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/rule/git/__init__.py`, `src/hscaffold/command/rule/git/git.py`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/pull.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/automerge.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/pull.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/automerge.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/pull.yml`, `src/hscaffold/conf/templates/rule/hook/pre-commit.txt`, `src/hscaffold/conf/templates/rule/hook/pre-push.txt`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py`, `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py`, `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/hook/owner/__init__.py`, `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py`, `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, `src/hscaffold/model/module/rule/hook/owner/owner.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/hook/check/check.py`, `src/hscaffold/module/rule/hook/check/failure/__init__.py`, `src/hscaffold/module/rule/hook/check/failure/failure.py`, `src/hscaffold/module/rule/hook/check/failure/owner/__init__.py`, `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/rule/hook/git/__init__.py`, `src/hscaffold/module/rule/hook/git/commit/__init__.py`, `src/hscaffold/module/rule/hook/git/commit/commit.py`, `src/hscaffold/module/rule/hook/git/flow/__init__.py`, `src/hscaffold/module/rule/hook/git/flow/flow.py`, `src/hscaffold/module/rule/hook/git/git.py`, `src/hscaffold/module/rule/hook/git/push/__init__.py`, `src/hscaffold/module/rule/hook/git/push/push.py`, `src/hscaffold/module/rule/hook/git/setup/__init__.py`, `src/hscaffold/module/rule/hook/git/setup/setup.py`, `src/hscaffold/module/rule/hook/guard/role/role.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pipeline/agent/__init__.py`, `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`, `src/hscaffold/module/setup/generation/pipeline/automerge/__init__.py`, `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `tests/command/rule/git/test_git.py`, `tests/command/ticket/ticket/test_setup.py`, `tests/e2e/parity/git/test_flow.py`, `tests/e2e/parity/git/test_publish.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/team/test_role.py`, `tests/extension/adapter/ai/claude/claude/test_headless.py`, `tests/model/extension/adapter/ai/run/request/test_request.py`, `tests/model/module/rule/hook/owner/exception/test_failure_owners_exceptions.py`, `tests/model/module/rule/hook/owner/test_owner.py`, `tests/module/rule/hook/check/failure/owner/test_owner.py`, `tests/module/rule/hook/check/failure/test_failure.py`, `tests/module/rule/hook/check/other/test_other.py`, `tests/module/rule/hook/git/commit/test_commit.py`, `tests/module/rule/hook/git/flow/test_flow.py`, `tests/module/rule/hook/git/push/test_push.py`, `tests/module/rule/hook/git/setup/test_setup.py`, `tests/module/rule/hook/git/test_git.py`, `tests/module/rule/hook/guard/role/test_role.py`, `tests/module/setup/generation/pipeline/agent/test_agent.py`, `tests/module/setup/generation/pipeline/automerge/test_automerge.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T9.32 |
| `docs/technical/parity.md` | T9.62 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | T9.45, T9.62 |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/capture/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 16 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/http/client.py, src/hscaffold/extension/adapter/http/pm.py, src/hscaffold/extension/adapter/pm, src/hscaffold/module/board, src/hscaffold/module/qa/bug/sink, src/hscaffold/module/qa/replay, src/hscaffold/module/qa/report, tests/contract/pm, tests/extension/adapter/pm). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/contract/pm` | 4 of 5 | none |
| `tests/contract/pm/github` | 5 of 5 | none |
| `tests/contract/pm/gitlab` | 5 of 5 | none |
| `tests/contract/pm/jira` | 5 of 5 | none |
| `tests/contract/pm/linear` | 5 of 5 | none |
| `tests/contract/pm/linear/fake` | 4 of 5 | none |
| `tests/contract/pm/notion` | 4 of 5 | none |
| `tests/contract/pm/shortcut` | 5 of 5 | none |
| `tests/contract/pm/trello` | 4 of 5 | none |
| `tests/extension/adapter/pm/assignee` | 5 of 5 | none |
| `tests/extension/adapter/pm/trello/trello` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.25

Commits on `origin/develop`: `63f09400d` T9.25: The Git host adapters as coroutines.

- `hscaffold.command.claim`: class `ClaimCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `TAKE_OVER_HELP: ClassVar[str]`
  - `TO_HELP: ClassVar[str]`
  - `def __init__(self, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def take(self, ctx: typer.Context, tickets: Annotated[List[str], typer.Argument(help='Tickets to claim, such as T2.04.')], take_over: Annotated[bool, typer.Option('--take-over', help=ClaimCommand.TAKE_OVER_HELP)]=False) -> None`
  - `def handover(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help='Ticket to hand over, such as T2.04.')], to: Annotated[str, typer.Option('--to', help=ClaimCommand.TO_HELP)]) -> None`
  - `def release(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help='Ticket to release, such as T2.04.')]) -> None`
  - `def idle(self, ctx: typer.Context) -> None`
- `hscaffold.command.lifecycle.own`: class `OwnCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `ADD_HELP: ClassVar[str]`
  - `REMOVE_HELP: ClassVar[str]`
  - `PATH_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None`
  - `def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None`
- `hscaffold.command.lifecycle.uninstall`: class `UninstallCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SCOPE_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `PURGE_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def uninstall(self, ctx: typer.Context, scope: Annotated[Optional[AiToolScope], typer.Option('--scope', help=UninstallCommand.SCOPE_HELP)]=None, dry_run: Annotated[bool, typer.Option('--dry-run', help=UninstallCommand.DRY_RUN_HELP)]=False, assume_yes: Annotated[bool, typer.Option('--yes', help=UninstallCommand.YES_HELP)]=False, purge_overrides: Annotated[bool, typer.Option('--purge-overrides', help=UninstallCommand.PURGE_HELP)]=False) -> None`
- `hscaffold.command.lifecycle.upgrade`: class `UpgradeCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SCOPE_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def upgrade(self, ctx: typer.Context, scope: Annotated[Optional[AiToolScope], typer.Option('--scope', help=UpgradeCommand.SCOPE_HELP)]=None, dry_run: Annotated[bool, typer.Option('--dry-run', help=UpgradeCommand.DRY_RUN_HELP)]=False, assume_yes: Annotated[bool, typer.Option('--yes', help=UpgradeCommand.YES_HELP)]=False) -> None`
- `hscaffold.command.whoami`: class `WhoamiCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SET_HELP: ClassVar[str]`
  - `def __init__(self, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def whoami(self, ctx: typer.Context, handle: Annotated[Optional[str], typer.Option('--set', help=WhoamiCommand.SET_HELP)]=None) -> None`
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
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `async def release_assets(self, tag: str) -> Union[List[str], Degradation]`
  - `async def secret_exists(self, name: str) -> Union[bool, Degradation]`
  - `async def check_access(self) -> Union[GitAccess, Degradation]`
  - `async def current_account(self) -> Union[GitAccount, Degradation]`
  - `async def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `async def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `async def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `async def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `async def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `async def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `async def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `async def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `async def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `async def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `async def review_comments(self, number: int, since: Optional[datetime]=None) -> Union[List[ReviewComment], Degradation]`
  - `async def reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]`
  - `async def milestones(self) -> Union[List[str], Degradation]`
  - `async def close_milestone(self, name: str) -> Optional[Degradation]`
  - `async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `async def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.bitbucket.client.client`: class `BitbucketApi(GitHostClient)`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `SITE: ClassVar[str]`
  - `RETRIES_MAX: ClassVar[int]`
  - `DENIED_STATUSES: ClassVar[Tuple[int, ...]]`
  - `UNREACHABLE_CAUSE: ClassVar[str]`
  - `RATE_CAUSE: ClassVar[str]`
  - `def __init__(self, repository: Optional[str]=None, site: Optional[str]=None, store: Optional[CredentialStore]=None, logger: Optional[Logger]=None) -> None`
  - `def repository_path(self, operation: str, suffix: str) -> str`
  - `async def pages(self, operation: str, path: str, query: Optional[Dict[str, str]]=None) -> List[JsonValue]`
- `hscaffold.extension.adapter.git.bitbucket.reader.reader`: class `BitbucketReader`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `OPERATION_LIST: ClassVar[str]`
  - `OPERATION_DELETE: ClassVar[str]`
  - `PULL_STATES: ClassVar[Dict[PullRequestState, str]]`
  - `CHECK_STATES: ClassVar[Dict[str, CheckState]]`
  - `KIND_APPROVALS: ClassVar[str]`
  - `KIND_BUILDS: ClassVar[str]`
  - `KIND_FORCE: ClassVar[str]`
  - `MATCH_KIND: ClassVar[str]`
  - `OPERATION_COMMENTS: ClassVar[str]`
  - `OPERATION_REPLY: ClassVar[str]`
  - `FORBIDDEN_MARK: ClassVar[str]`
  - `def __init__(self, api: BitbucketApi, logger: Optional[Logger]=None) -> None`
  - `async def me(self) -> GitAccount`
  - `async def look_up(self, handle: str) -> Optional[GitAccount]`
  - `async def access(self) -> GitAccess`
  - `async def branches(self) -> List[GitBranch]`
  - `async def remove_branch(self, name: str) -> None`
  - `async def find_open_pull_request(self, branch: str) -> Optional[PullRequest]`
  - `async def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> PullRequest`
  - `async def read_pull_request(self, number: int) -> PullRequest`
  - `async def pull_requests_in_state(self, state: PullRequestState) -> List[PullRequest]`
  - `async def approvals_of(self, number: int) -> List[Approval]`
  - `async def merge_pull_request(self, number: int) -> PullRequest`
  - `async def checks_of_ref(self, ref: str) -> List[CheckRun]`
  - `async def checks_of_pull_request(self, number: int) -> List[CheckRun]`
  - `async def read_protection(self, branch: str) -> BranchProtection`
  - `async def write_protection(self, branch: str, rules: BranchProtection) -> None`
  - `async def comments_of(self, number: int) -> List[ReviewComment]`
  - `async def reply(self, number: int, comment: ReviewComment, body: str) -> ReviewComment`
- `hscaffold.extension.adapter.git.bitbucket.release.release`: class `BitbucketDownloads`
  - `FIELD: ClassVar[str]`
  - `def __init__(self, api: BitbucketApi, logger: Optional[Logger]=None) -> None`
  - `async def names(self) -> List[str]`
  - `async def attach(self, tag: str, assets: Sequence[Path]) -> Optional[Degradation]`
  - `async def secret_exists(self, name: str) -> bool`
- `hscaffold.extension.adapter.git.github.client.client`: class `GitHubClient(GitHostClient)`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `PUBLIC_SITE: ClassVar[str]`
  - `PUBLIC_API: ClassVar[str]`
  - `PUBLIC_GRAPHQL: ClassVar[str]`
  - `ENTERPRISE_API_PATH: ClassVar[str]`
  - `ENTERPRISE_GRAPHQL_PATH: ClassVar[str]`
  - `API_VERSION: ClassVar[str]`
  - `UPLOAD_HOSTS: ClassVar[Tuple[str, ...]]`
  - `PAGE_SIZE_ITEMS: ClassVar[int]`
  - `NEXT_LINK: ClassVar[str]`
  - `DENIED_CAUSE: ClassVar[str]`
  - `NOT_FOUND_CAUSE: ClassVar[str]`
- … 547 more line(s) left out: read the files above.
