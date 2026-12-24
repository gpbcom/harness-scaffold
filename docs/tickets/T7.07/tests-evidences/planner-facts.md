# 🧭 Planner facts: T7.07

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `ed45835d1` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.13** (open): `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/adapter/ai/command/board-branches.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-create.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-prune.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-publish.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-release.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-show.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-handover.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-idle.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-release.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-take.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-approve.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-open.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-plan.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-run.md`, `src/hscaffold/core/skill/README.md`, `src/hscaffold/core/skill/__init__.py`, `src/hscaffold/core/skill/catalog/__init__.py`, `src/hscaffold/core/skill/catalog/catalog.py`, `src/hscaffold/core/skill/exception/__init__.py`, `src/hscaffold/core/skill/exception/skill_errors.py`, `src/hscaffold/engine/skill/README.md`, `src/hscaffold/engine/skill/__init__.py`, `src/hscaffold/engine/skill/check.py`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/common/README.md`, `src/hscaffold/extension/adapter/ai/common/md.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/cursor.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/model/core/skill/README.md`, `src/hscaffold/model/core/skill/__init__.py`, `src/hscaffold/model/core/skill/catalog/__init__.py`, `src/hscaffold/model/core/skill/catalog/catalog.py`, `src/hscaffold/model/core/skill/catalog/exception/__init__.py`, `src/hscaffold/model/core/skill/catalog/exception/harness_command_catalog_exceptions.py`, `src/hscaffold/model/core/skill/command/__init__.py`, `src/hscaffold/model/core/skill/command/command.py`, `src/hscaffold/model/core/skill/command/enums.py`, `src/hscaffold/model/core/skill/command/exception/__init__.py`, `src/hscaffold/model/core/skill/command/exception/harness_command_exceptions.py`, `tests/contract/ai/skill/fake/bare_tool.py`, `tests/contract/ai/skill/fake/command_tool.py`, `tests/contract/ai/skill/run/conftest.py`, `tests/contract/ai/skill/run/line.py`, `tests/contract/ai/skill/run/skill_line.py`, `tests/contract/ai/skill/run/stand_in_hscaffold.py`, `tests/contract/ai/skill/run/test_confirmation.py`, `tests/contract/ai/skill/run/test_run.py`, `tests/contract/ai/skill/test_form.py`, `tests/contract/ai/skill/test_generation.py`, `tests/contract/ai/skill/test_lack.py`, `tests/contract/ai/skill/test_template.py`, `tests/core/skill/catalog/test_catalog.py`, `tests/core/skill/catalog/test_registration.py`, `tests/core/skill/exception/test_skill_errors.py`, `tests/engine/skill/conftest.py`, `tests/engine/skill/test_check.py`, `tests/extension/adapter/ai/tool/catalog_ai_tool.py`, `tests/model/core/skill/catalog/test_catalog.py`, `tests/model/core/skill/command/test_command.py`, `tests/model/core/skill/command/test_enums.py`
- **T7.05** (committed on feature/tickets, not merged): `.github/workflows/README.md`, `.github/workflows/package-pypi.yml`, `.github/workflows/package-winget-scoop.yml`, `.github/workflows/release.yml`, `AGENT.md`, `packaging/README.md`, `packaging/freeze/registry_listing_entry.py`, `packaging/homebrew/README.md`, `packaging/homebrew/formula.py`, `packaging/pypi/environment.py`, `packaging/pypi/metadata.py`, `packaging/release/summary.py`, `packaging/scoop/manifest.py`, `packaging/winget/manifest.py`, `src/hscaffold/engine/managed/README.md`, `src/hscaffold/engine/managed/file/settings/settings.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/limit/credit/check.py`, `src/hscaffold/engine/orchestrator/routing/routing.py`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/journal/resume/resume.py`, `src/hscaffold/engine/orchestrator/run/progress/deadlock/deadlock.py`, `src/hscaffold/engine/orchestrator/run/progress/state/state.py`, `src/hscaffold/extension/adapter/ai/hook.py`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/github/reader/reader.py`, `src/hscaffold/extension/adapter/pm/github/README.md`, `src/hscaffold/extension/adapter/pm/github/client/client.py`, `src/hscaffold/extension/adapter/pm/github/github.py`, `src/hscaffold/extension/adapter/pm/gitlab/README.md`, `src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py`, `src/hscaffold/extension/adapter/pm/gitlab/board/board.py`, `src/hscaffold/extension/adapter/pm/gitlab/client/client.py`, `src/hscaffold/extension/adapter/pm/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/pm/gitlab/link/link.py`, `src/hscaffold/extension/adapter/pm/gitlab/reader/reader.py`, `src/hscaffold/extension/adapter/pm/jira/README.md`, `src/hscaffold/extension/adapter/pm/jira/jira.py`, `src/hscaffold/extension/adapter/pm/jira/reader/reader.py`, `src/hscaffold/extension/adapter/pm/linear/README.md`, `src/hscaffold/extension/adapter/pm/linear/client/client.py`, `src/hscaffold/extension/adapter/pm/linear/linear.py`, `src/hscaffold/extension/adapter/pm/linear/reader/reader.py`, `src/hscaffold/extension/adapter/pm/notion/README.md`, `src/hscaffold/extension/adapter/pm/notion/client/client.py`, `src/hscaffold/extension/adapter/pm/notion/notion.py`, `src/hscaffold/extension/adapter/pm/notion/reader/reader.py`, `src/hscaffold/extension/adapter/pm/trello/README.md`, `src/hscaffold/extension/adapter/pm/trello/reader/reader.py`, `src/hscaffold/extension/adapter/pm/trello/trello.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/language/toolchain/__init__.py`, `src/hscaffold/model/core/config/language/toolchain/exception/__init__.py`, `src/hscaffold/model/core/config/language/toolchain/exception/pack_toolchains_exceptions.py`, `src/hscaffold/model/core/config/language/toolchain/toolchain.py`, `src/hscaffold/model/core/config/team/approver/approver.py`, `src/hscaffold/model/core/config/team/config.py`, `src/hscaffold/model/core/config/team/step/`, `src/hscaffold/model/core/packaging/__init__.py`, `src/hscaffold/model/core/packaging/freeze/__init__.py`, `src/hscaffold/model/core/packaging/freeze/listing/`, `src/hscaffold/model/core/packaging/homebrew/__init__.py`, `src/hscaffold/model/core/packaging/homebrew/archive/`, `src/hscaffold/model/core/packaging/pypi/__init__.py`, `src/hscaffold/model/core/packaging/pypi/header/`, `src/hscaffold/model/core/packaging/pypi/script/`, `src/hscaffold/model/core/packaging/release/__init__.py`, `src/hscaffold/model/core/packaging/release/state/`, `src/hscaffold/model/core/packaging/scoop/__init__.py`, `src/hscaffold/model/core/packaging/scoop/architecture/`, `src/hscaffold/model/core/packaging/scoop/document/`, `src/hscaffold/model/core/packaging/scoop/installer/`, `src/hscaffold/model/core/packaging/winget/__init__.py`, `src/hscaffold/model/core/packaging/winget/file/`, `src/hscaffold/model/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/routing/__init__.py`, `src/hscaffold/model/engine/orchestrator/routing/route/`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/digest/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/digest/digest.py`, `src/hscaffold/model/engine/orchestrator/run/journal/digest/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/digest/exception/task_digest_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/partner/`, `src/hscaffold/model/extension/adapter/pm/README.md`, `src/hscaffold/model/extension/adapter/pm/github/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/answer.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/addition/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/addition/addition.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/addition/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/addition/exception/add_assignees_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/removal/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/removal/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/removal/exception/remove_assignees_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/assignee/removal/removal.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/closure/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/closure/closure.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/closure/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/closure/exception/close_issue_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/creation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/creation/creation.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/creation/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/creation/exception/create_issue_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/subissue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/subissue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/subissue/exception/add_sub_issue_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/subissue/subissue.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/update/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/update/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/update/exception/update_issue_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/issue/update/update.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/creation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/creation/creation.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/creation/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/creation/exception/create_label_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/removal/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/removal/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/removal/exception/remove_labels_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/label/removal/removal.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/creation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/creation/creation.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/creation/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/creation/exception/create_project_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/item/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/item/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/item/exception/add_project_item_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/item/item.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/status/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/status/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/status/exception/set_status_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/mutation/project/status/status.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/issue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/issue/exception/issue_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/issue/issue.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/exception/projects_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/item/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/item/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/item/exception/project_items_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/item/item.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/project/project.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/backlog/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/backlog/backlog.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/backlog/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/backlog/exception/repository_issues_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/exception/repository_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/repository/repository.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/user/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/user/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/user/exception/user_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/user/user.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/viewer/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/viewer/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/viewer/exception/viewer_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/answer/query/viewer/viewer.py`, `src/hscaffold/model/extension/adapter/pm/github/comment/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/comment/comment.py`, `src/hscaffold/model/extension/adapter/pm/github/comment/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/comment/exception/comment_resource_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/milestone/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/milestone/enums.py`, `src/hscaffold/model/extension/adapter/pm/github/milestone/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/milestone/exception/milestone_resource_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/milestone/milestone.py`, `src/hscaffold/model/extension/adapter/pm/github/model.py`, `src/hscaffold/model/extension/adapter/pm/github/node/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/connection/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/connection/connection.py`, `src/hscaffold/model/extension/adapter/pm/github/node/connection/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/connection/exception/node_connection_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/exception/issue_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/issue.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/milestone/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/milestone/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/milestone/exception/milestone_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/milestone/milestone.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/parent/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/parent/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/parent/exception/parent_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/parent/parent.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/placement/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/placement/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/placement/exception/placement_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/issue/placement/placement.py`, `src/hscaffold/model/extension/adapter/pm/github/node/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/label/exception/label_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/label/label.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/exception/node_page_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/info/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/info/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/info/exception/page_info_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/info/info.py`, `src/hscaffold/model/extension/adapter/pm/github/node/page/page.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/board/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/board/board.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/board/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/board/exception/board_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/exception/project_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/exception/status_field_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/field.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/option/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/option/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/option/exception/status_option_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/field/option/option.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/item/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/item/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/item/exception/project_item_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/item/item.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/owner/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/owner/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/owner/exception/project_owner_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/owner/owner.py`, `src/hscaffold/model/extension/adapter/pm/github/node/project/project.py`, `src/hscaffold/model/extension/adapter/pm/github/node/reference/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/reference/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/reference/exception/reference_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/reference/reference.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/backlog/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/backlog/backlog.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/backlog/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/backlog/exception/backlog_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/exception/repository_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/repository/repository.py`, `src/hscaffold/model/extension/adapter/pm/github/node/status/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/status/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/status/exception/status_value_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/status/status.py`, `src/hscaffold/model/extension/adapter/pm/github/node/user/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/user/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/node/user/exception/user_node_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/node/user/user.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/assignable/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/assignable/assignable.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/assignable/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/assignable/exception/assignable_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/issue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/issue/exception/issue_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/issue/issue.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/item/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/item/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/item/exception/item_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/item/item.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/label/exception/label_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/label/label.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/mutation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/mutation/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/mutation/exception/mutation_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/mutation/mutation.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/project/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/project/exception/project_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/project/project.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/status/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/status/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/status/exception/status_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/status/status.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/subissue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/subissue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/subissue/exception/sub_issue_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/github/payload/subissue/subissue.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/board.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/exception/git_lab_board_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/exception/gitlab_board_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/list/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/list/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/list/exception/git_lab_board_list_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/list/exception/gitlab_board_list_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/board/list/list.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/epic/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/epic/epic.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/epic/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/epic/exception/git_lab_epic_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/epic/exception/gitlab_epic_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/issue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/issue/exception/git_lab_issue_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/issue/exception/gitlab_issue_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/issue/issue.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/label/exception/git_lab_label_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/label/exception/gitlab_label_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/label/label.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/link/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/link/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/link/exception/git_lab_issue_link_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/link/exception/gitlab_issue_link_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/link/link.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/milestone/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/milestone/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/milestone/exception/git_lab_milestone_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/milestone/exception/gitlab_milestone_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/milestone/milestone.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/project/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/project/exception/git_lab_project_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/project/exception/gitlab_project_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/project/project.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/token/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/token/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/token/exception/git_lab_access_token_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/token/exception/gitlab_access_token_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/token/token.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/user/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/user/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/user/exception/git_lab_user_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/user/exception/gitlab_user_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/gitlab/user/user.py`, `src/hscaffold/model/extension/adapter/pm/linear/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/account.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/exception/linear_account_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/user/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/user/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/user/exception/linear_user_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/account/user/user.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/answer.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/create/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/create/create.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/create/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/create/exception/linear_issue_create_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/exception/linear_issue_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/issue.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/label/exception/linear_issue_label_create_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/label/label.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/page/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/page/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/page/exception/linear_issues_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/page/page.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/relation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/relation/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/relation/exception/linear_issue_relation_create_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/relation/relation.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/update/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/update/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/update/exception/linear_issue_update_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/issue/update/update.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/create/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/create/create.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/create/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/create/exception/linear_project_create_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/exception/linear_projects_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/project.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/update/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/update/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/update/exception/linear_project_update_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/project/update/update.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/exception/linear_team_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/label/exception/linear_team_labels_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/label/label.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/team/team.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/user/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/user/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/user/exception/linear_users_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/user/user.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/viewer/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/viewer/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/viewer/exception/linear_viewer_answer_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/answer/viewer/viewer.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/connection.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/exception/linear_connection_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/exception/linear_page_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/info/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/info/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/info/exception/linear_page_info_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/info/info.py`, `src/hscaffold/model/extension/adapter/pm/linear/connection/page/page.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/exception/linear_issue_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/inverse/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/inverse/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/inverse/exception/linear_inverse_relation_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/inverse/inverse.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/issue.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/reference/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/reference/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/reference/exception/linear_issue_reference_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/reference/reference.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/relation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/relation/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/relation/exception/linear_issue_relation_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/issue/relation/relation.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/exception/linear_label_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/holder/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/holder/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/holder/exception/linear_label_holder_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/holder/holder.py`, `src/hscaffold/model/extension/adapter/pm/linear/label/label.py`, `src/hscaffold/model/extension/adapter/pm/linear/model.py`, `src/hscaffold/model/extension/adapter/pm/linear/organization/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/organization/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/organization/exception/linear_organization_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/organization/organization.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/exception/linear_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/issue/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/issue/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/issue/exception/linear_issue_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/issue/issue.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/label/exception/linear_issue_label_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/label/label.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/payload.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/project/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/project/exception/linear_project_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/project/project.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/relation/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/relation/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/relation/exception/linear_issue_relation_payload_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/payload/relation/relation.py`, `src/hscaffold/model/extension/adapter/pm/linear/project/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/project/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/project/exception/linear_project_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/project/project.py`, `src/hscaffold/model/extension/adapter/pm/linear/state/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/state/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/state/exception/linear_state_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/state/state.py`, `src/hscaffold/model/extension/adapter/pm/linear/team/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/team/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/linear/team/exception/linear_team_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/linear/team/team.py`, `src/hscaffold/model/extension/adapter/pm/notion/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/database/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/database/database.py`, `src/hscaffold/model/extension/adapter/pm/notion/database/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/database/exception/notion_database_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/notion/page/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/page/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/page/exception/notion_page_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/notion/page/page.py`, `src/hscaffold/model/extension/adapter/pm/notion/paragraph/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/paragraph/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/paragraph/exception/notion_paragraph_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/notion/paragraph/paragraph.py`, `src/hscaffold/model/extension/adapter/pm/notion/property/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/property/enums.py`, `src/hscaffold/model/extension/adapter/pm/notion/property/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/property/exception/notion_property_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/notion/property/property.py`, `src/hscaffold/model/extension/adapter/pm/notion/user/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/user/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/notion/user/exception/notion_user_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/notion/user/user.py`, `src/hscaffold/model/extension/adapter/pm/tool/column/__init__.py`, `src/hscaffold/model/extension/adapter/pm/tool/column/column.py`, `src/hscaffold/model/extension/adapter/pm/tool/column/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/tool/column/exception/tool_column_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/tool/label/__init__.py`, `src/hscaffold/model/extension/adapter/pm/tool/label/exception/__init__.py`, `src/hscaffold/model/extension/adapter/pm/tool/label/exception/tool_label_exceptions.py`, `src/hscaffold/model/extension/adapter/pm/tool/label/label.py`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/inference/__init__.py`, `src/hscaffold/model/module/adoption/inference/config/__init__.py`, `src/hscaffold/model/module/adoption/inference/config/config.py`, `src/hscaffold/model/module/adoption/inference/config/exception/__init__.py`, `src/hscaffold/model/module/adoption/inference/config/exception/inference_config_exceptions.py`, `src/hscaffold/model/module/adoption/inference/convention/__init__.py`, `src/hscaffold/model/module/adoption/inference/convention/convention.py`, `src/hscaffold/model/module/adoption/inference/convention/evidence/__init__.py`, `src/hscaffold/model/module/adoption/inference/convention/evidence/evidence.py`, `src/hscaffold/model/module/adoption/inference/convention/evidence/exception/__init__.py`, `src/hscaffold/model/module/adoption/inference/convention/evidence/exception/convention_evidence_exceptions.py`, `src/hscaffold/model/module/adoption/inference/convention/exception/__init__.py`, `src/hscaffold/model/module/adoption/inference/convention/exception/inferred_convention_exceptions.py`, `src/hscaffold/model/module/adoption/inference/digest/__init__.py`, `src/hscaffold/model/module/adoption/inference/digest/digest.py`, `src/hscaffold/model/module/adoption/inference/digest/exception/__init__.py`, `src/hscaffold/model/module/adoption/inference/digest/exception/file_digest_exceptions.py`, `src/hscaffold/model/module/adoption/screen/owner/`, `src/hscaffold/model/module/adoption/state/exception/__init__.py`, `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`, `src/hscaffold/model/module/adoption/state/state.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/branch/reference/__init__.py`, `src/hscaffold/model/module/board/branch/reference/exception/__init__.py`, `src/hscaffold/model/module/board/branch/reference/exception/branch_reference_exceptions.py`, `src/hscaffold/model/module/board/branch/reference/reference.py`, `src/hscaffold/model/module/board/branch/worktree/__init__.py`, `src/hscaffold/model/module/board/branch/worktree/exception/__init__.py`, `src/hscaffold/model/module/board/branch/worktree/exception/branch_worktree_exceptions.py`, `src/hscaffold/model/module/board/branch/worktree/worktree.py`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/persona/draw/__init__.py`, `src/hscaffold/model/module/qa/persona/draw/draw.py`, `src/hscaffold/model/module/qa/persona/draw/exception/__init__.py`, `src/hscaffold/model/module/qa/persona/draw/exception/persona_draw_exceptions.py`, `src/hscaffold/model/module/qa/scenario/text/`, `src/hscaffold/model/module/qa/verdict/count/`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/pack/pack.py`, `src/hscaffold/model/module/rule/pack/snapshot/__init__.py`, `src/hscaffold/model/module/rule/pack/snapshot/exception/__init__.py`, `src/hscaffold/model/module/rule/pack/snapshot/exception/rule_pack_snapshot_exceptions.py`, `src/hscaffold/model/module/rule/pack/snapshot/snapshot.py`, `src/hscaffold/model/module/rule/status/__init__.py`, `src/hscaffold/model/module/rule/status/count/__init__.py`, `src/hscaffold/model/module/rule/status/count/count.py`, `src/hscaffold/model/module/rule/status/count/exception/__init__.py`, `src/hscaffold/model/module/rule/status/count/exception/ticket_state_count_exceptions.py`, `src/hscaffold/model/module/setup/generation/__init__.py`, `src/hscaffold/model/module/setup/generation/raw/__init__.py`, `src/hscaffold/model/module/setup/generation/raw/file/__init__.py`, `src/hscaffold/model/module/setup/generation/raw/file/exception/__init__.py`, `src/hscaffold/model/module/setup/generation/raw/file/exception/raw_file_exceptions.py`, `src/hscaffold/model/module/setup/generation/raw/file/file.py`, `src/hscaffold/model/module/setup/interview/README.md`, `src/hscaffold/model/module/setup/interview/answer/carry/__init__.py`, `src/hscaffold/model/module/setup/interview/answer/carry/carry.py`, `src/hscaffold/model/module/setup/interview/answer/carry/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/answer/carry/exception/answer_carry_exceptions.py`, `src/hscaffold/model/module/setup/interview/count/__init__.py`, `src/hscaffold/model/module/setup/interview/count/count.py`, `src/hscaffold/model/module/setup/interview/count/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/count/exception/part_count_exceptions.py`, `src/hscaffold/model/module/setup/language/choice/choice.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/change/text/__init__.py`, `src/hscaffold/model/module/spec/change/text/exception/__init__.py`, `src/hscaffold/model/module/spec/change/text/exception/spec_change_text_exceptions.py`, `src/hscaffold/model/module/spec/change/text/text.py`, `src/hscaffold/model/module/spec/contradiction/citation/`, `src/hscaffold/model/module/spec/data/model/README.md`, `src/hscaffold/model/module/spec/data/model/section/`, `src/hscaffold/model/module/spec/duplicate/term/__init__.py`, `src/hscaffold/model/module/spec/duplicate/term/exception/__init__.py`, `src/hscaffold/model/module/spec/duplicate/term/exception/term_aliases_exceptions.py`, `src/hscaffold/model/module/spec/duplicate/term/term.py`, `src/hscaffold/model/module/spec/usage/__init__.py`, `src/hscaffold/model/module/spec/usage/line/__init__.py`, `src/hscaffold/model/module/spec/usage/line/exception/__init__.py`, `src/hscaffold/model/module/spec/usage/line/exception/cited_line_exceptions.py`, `src/hscaffold/model/module/spec/usage/line/line.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/approval/holder/`, `src/hscaffold/model/module/ticket/done/pack/__init__.py`, `src/hscaffold/model/module/ticket/done/pack/exception/__init__.py`, `src/hscaffold/model/module/ticket/done/pack/exception/done_pack_exceptions.py`, `src/hscaffold/model/module/ticket/done/pack/pack.py`, `src/hscaffold/model/module/ticket/draft/draft.py`, `src/hscaffold/model/module/ticket/plan/holding/__init__.py`, `src/hscaffold/model/module/ticket/plan/holding/exception/__init__.py`, `src/hscaffold/model/module/ticket/plan/holding/exception/ticket_holding_exceptions.py`, `src/hscaffold/model/module/ticket/plan/holding/holding.py`, `src/hscaffold/model/module/ticket/review/owner/`, `src/hscaffold/model/module/ticket/review/placeholder/`, `src/hscaffold/model/module/ticket/run/__init__.py`, `src/hscaffold/model/module/ticket/run/refusal/__init__.py`, `src/hscaffold/model/module/ticket/run/refusal/exception/__init__.py`, `src/hscaffold/model/module/ticket/run/refusal/exception/handoff_refusal_exceptions.py`, `src/hscaffold/model/module/ticket/run/refusal/refusal.py`, `src/hscaffold/model/module/ticket/timing/total/`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/inference/__init__.py`, `src/hscaffold/module/adoption/inference/answer/__init__.py`, `src/hscaffold/module/adoption/inference/answer/answer.py`, `src/hscaffold/module/adoption/inference/brief/__init__.py`, `src/hscaffold/module/adoption/inference/brief/brief.py`, `src/hscaffold/module/adoption/inference/digest/__init__.py`, `src/hscaffold/module/adoption/inference/digest/digest.py`, `src/hscaffold/module/adoption/inference/evidence/__init__.py`, `src/hscaffold/module/adoption/inference/evidence/evidence.py`, `src/hscaffold/module/adoption/inference/exception/__init__.py`, `src/hscaffold/module/adoption/inference/exception/inference_errors.py`, `src/hscaffold/module/adoption/inference/inference.py`, `src/hscaffold/module/adoption/inference/inference/__init__.py`, `src/hscaffold/module/adoption/inference/inference/inference.py`, `src/hscaffold/module/adoption/inference/request/__init__.py`, `src/hscaffold/module/adoption/inference/request/request.py`, `src/hscaffold/module/adoption/inference/rule/__init__.py`, `src/hscaffold/module/adoption/inference/rule/rule.py`, `src/hscaffold/module/adoption/inference/secret/__init__.py`, `src/hscaffold/module/adoption/inference/secret/secret.py`, `src/hscaffold/module/adoption/inference/step/__init__.py`, `src/hscaffold/module/adoption/inference/step/step.py`, `src/hscaffold/module/adoption/inference/tool/__init__.py`, `src/hscaffold/module/adoption/inference/tool/tool.py`, `src/hscaffold/module/adoption/screen/coverage/coverage.py`, `src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/branch/repository/repository.py`, `src/hscaffold/module/board/branch/survey/survey.py`, `src/hscaffold/module/board/issue/form/form.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/upgrade/render/render.py`, `src/hscaffold/module/lifecycle/upgrade/upgrade.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/contract/contract.py`, `src/hscaffold/module/qa/persona/agent/agent.py`, `src/hscaffold/module/qa/persona/flow.py`, `src/hscaffold/module/qa/scenario/run/run.py`, `src/hscaffold/module/qa/scenario/source/source.py`, `src/hscaffold/module/qa/verdict/rule/tally/tally.py`, `src/hscaffold/module/qa/verdict/run/run.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/efficiency/fact/fact.py`, `src/hscaffold/module/rule/hook/flow.py`, `src/hscaffold/module/rule/pack/file/file.py`, `src/hscaffold/module/rule/pack/install/install.py`, `src/hscaffold/module/rule/pack/removal/removal.py`, `src/hscaffold/module/rule/status/board/board.py`, `src/hscaffold/module/rule/status/line.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pack/set.py`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `src/hscaffold/module/setup/generation/step/file/file.py`, `src/hscaffold/module/setup/init/replay/replay.py`, `src/hscaffold/module/setup/init/summary/summary.py`, `src/hscaffold/module/setup/interview/answer/config/config.py`, `src/hscaffold/module/setup/interview/mode/report/report.py`, `src/hscaffold/module/setup/wizard/wizard.py`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/change/check/check.py`, `src/hscaffold/module/spec/change/merge/merge.py`, `src/hscaffold/module/spec/change/plan/plan.py`, `src/hscaffold/module/spec/contradiction/pair/pair.py`, `src/hscaffold/module/spec/data/model/README.md`, `src/hscaffold/module/spec/data/model/page/page.py`, `src/hscaffold/module/spec/duplicate/candidate/candidate.py`, `src/hscaffold/module/spec/duplicate/edit/edit.py`, `src/hscaffold/module/spec/usage/graph/graph.py`, `src/hscaffold/module/spec/usage/scope/scope.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/agent/agent.py`, `src/hscaffold/module/ticket/approval/guard.py`, `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/done/check/selection/selection.py`, `src/hscaffold/module/ticket/opening/opening.py`, `src/hscaffold/module/ticket/plan/fact/fact.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/review/agent/agent.py`, `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `src/hscaffold/module/ticket/timing/timing.py`, `tests/command/adoption/sample_project.py`, `tests/command/adoption/test_adopt.py`, `tests/command/adoption/test_failure.py`, `tests/command/qa/test_replay.py`, `tests/contract/hook/contract.py`, `tests/contract/pm/github/api/test_client.py`, `tests/contract/pm/github/query/test_document.py`, `tests/contract/pm/gitlab/item/test_item.py`, `tests/contract/pm/gitlab/test_move.py`, `tests/contract/pm/gitlab/test_token.py`, `tests/contract/pm/jira/test_board.py`, `tests/contract/pm/linear/fake/workspace.py`, `tests/contract/pm/linear/test_board.py`, `tests/contract/pm/linear/test_move.py`, `tests/contract/pm/notion/server/handler.py`, `tests/contract/pm/notion/server/server.py`, `tests/contract/qa/test_example.py`, `tests/contract/qa/test_failures.py`, `tests/contract/qa/test_schema.py`, `tests/convention/README.md`, `tests/convention/catalog/rule_catalog.py`, `tests/convention/fixtures/public-raw-dict/packaging/release/answer.py.txt`, `tests/convention/scanner/annotation/raw_dict.py`, `tests/core/credential/leak/test_unusable_token.py`, `tests/core/exception/test_catalog.py`, `tests/e2e/qa/replay/replay/helpers.py`, `tests/e2e/qa/replay/script/run/helpers.py`, `tests/engine/managed/file/settings/settings/test_merge.py`, `tests/engine/managed/file/settings/settings/test_report.py`, `tests/engine/managed/file/settings/settings/test_upgrade.py`, `tests/engine/orchestrator/limit/credit/check/test_check.py`, `tests/engine/orchestrator/routing/test_routing.py`, `tests/engine/orchestrator/run/journal/resume/test_plan_digest.py`, `tests/engine/orchestrator/run/journal/resume/test_resume.py`, `tests/engine/orchestrator/run/journal/test_tool.py`, `tests/engine/orchestrator/run/progress/deadlock/test_deadlock.py`, `tests/extension/adapter/ai/hook/test_mapping.py`, `tests/extension/adapter/git/github/github/repository/test_protection.py`, `tests/extension/adapter/git/github/test_answer.py`, `tests/extension/adapter/git/pipeline/project/check/test_syntax.py`, `tests/extension/adapter/git/pipeline/project/image/test_scan.py`, `tests/extension/adapter/git/pipeline/project/image/test_tag.py`, `tests/extension/adapter/git/pipeline/project/test_bare.py`, `tests/extension/adapter/git/pipeline/project/test_openapi.py`, `tests/extension/adapter/git/pipeline/project/test_playwright.py`, `tests/extension/adapter/git/pipeline/test_release.py`, `tests/extension/adapter/git/pipeline/test_syntax.py`, `tests/extension/adapter/git/rebase/run/test_github.py`, `tests/extension/adapter/git/rebase/run/test_gitlab.py`, `tests/extension/adapter/git/rebase/test_lack.py`, `tests/extension/adapter/git/rebase/test_render.py`, `tests/extension/adapter/git/rebase/test_syntax.py`, `tests/extension/adapter/pm/gitlab/board/test_board.py`, `tests/extension/adapter/pm/gitlab/client/test_client.py`, `tests/extension/adapter/pm/gitlab/link/test_link.py`, `tests/extension/adapter/pm/gitlab/reader/test_reader.py`, `tests/extension/adapter/pm/jira/reader/test_issue.py`, `tests/extension/adapter/pm/linear/client/test_client.py`, `tests/extension/adapter/pm/linear/reader/test_reader.py`, `tests/extension/adapter/pm/notion/client/test_client.py`, `tests/extension/adapter/pm/notion/reader/test_database.py`, `tests/extension/adapter/pm/notion/reader/test_page.py`, `tests/extension/adapter/pm/trello/reader/test_board.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/language/toolchain/test_toolchain.py`, `tests/model/core/config/team/approver/test_approver.py`, `tests/model/core/config/team/step/test_step.py`, `tests/model/core/config/team/test_config.py`, `tests/model/core/packaging/freeze/listing/test_listing.py`, `tests/model/core/packaging/homebrew/archive/test_archive.py`, `tests/model/core/packaging/pypi/header/test_header.py`, `tests/model/core/packaging/pypi/script/test_script.py`, `tests/model/core/packaging/release/state/test_state.py`, `tests/model/core/packaging/scoop/architecture/test_architecture.py`, `tests/model/core/packaging/scoop/document/test_document.py`, `tests/model/core/packaging/scoop/installer/test_installer.py`, `tests/model/core/packaging/winget/file/test_file.py`, `tests/model/engine/orchestrator/routing/route/test_route.py`, `tests/model/engine/orchestrator/run/journal/digest/test_digest.py`, `tests/model/engine/orchestrator/run/progress/partner/test_partner.py`, `tests/model/extension/adapter/pm/github/answer/mutation/assignee/addition/test_addition.py`, `tests/model/extension/adapter/pm/github/answer/mutation/assignee/removal/test_removal.py`, `tests/model/extension/adapter/pm/github/answer/mutation/issue/closure/test_closure.py`, `tests/model/extension/adapter/pm/github/answer/mutation/issue/creation/test_creation.py`, `tests/model/extension/adapter/pm/github/answer/mutation/issue/subissue/test_subissue.py`, `tests/model/extension/adapter/pm/github/answer/mutation/issue/update/test_update.py`, `tests/model/extension/adapter/pm/github/answer/mutation/label/creation/test_creation.py`, `tests/model/extension/adapter/pm/github/answer/mutation/label/removal/test_removal.py`, `tests/model/extension/adapter/pm/github/answer/mutation/project/creation/test_creation.py`, `tests/model/extension/adapter/pm/github/answer/mutation/project/item/test_item.py`, `tests/model/extension/adapter/pm/github/answer/mutation/project/status/test_status.py`, `tests/model/extension/adapter/pm/github/answer/query/issue/test_issue.py`, `tests/model/extension/adapter/pm/github/answer/query/project/item/test_item.py`, `tests/model/extension/adapter/pm/github/answer/query/project/test_project.py`, `tests/model/extension/adapter/pm/github/answer/query/repository/backlog/test_backlog.py`, `tests/model/extension/adapter/pm/github/answer/query/repository/test_repository.py`, `tests/model/extension/adapter/pm/github/answer/query/user/test_user.py`, `tests/model/extension/adapter/pm/github/answer/query/viewer/test_viewer.py`, `tests/model/extension/adapter/pm/github/answer/test_answer.py`, `tests/model/extension/adapter/pm/github/comment/test_comment.py`, `tests/model/extension/adapter/pm/github/helpers.py`, `tests/model/extension/adapter/pm/github/milestone/test_enums.py`, `tests/model/extension/adapter/pm/github/milestone/test_milestone.py`, `tests/model/extension/adapter/pm/github/node/connection/test_connection.py`, `tests/model/extension/adapter/pm/github/node/issue/milestone/test_milestone.py`, `tests/model/extension/adapter/pm/github/node/issue/parent/test_parent.py`, `tests/model/extension/adapter/pm/github/node/issue/placement/test_placement.py`, `tests/model/extension/adapter/pm/github/node/issue/test_issue.py`, `tests/model/extension/adapter/pm/github/node/label/test_label.py`, `tests/model/extension/adapter/pm/github/node/page/info/test_info.py`, `tests/model/extension/adapter/pm/github/node/page/test_page.py`, `tests/model/extension/adapter/pm/github/node/project/board/test_board.py`, `tests/model/extension/adapter/pm/github/node/project/field/option/test_option.py`, `tests/model/extension/adapter/pm/github/node/project/field/test_field.py`, `tests/model/extension/adapter/pm/github/node/project/item/test_item.py`, `tests/model/extension/adapter/pm/github/node/project/owner/test_owner.py`, `tests/model/extension/adapter/pm/github/node/project/test_project.py`, `tests/model/extension/adapter/pm/github/node/reference/test_reference.py`, `tests/model/extension/adapter/pm/github/node/repository/backlog/test_backlog.py`, `tests/model/extension/adapter/pm/github/node/repository/test_repository.py`, `tests/model/extension/adapter/pm/github/node/status/test_status.py`, `tests/model/extension/adapter/pm/github/node/user/test_user.py`, `tests/model/extension/adapter/pm/github/payload/assignable/test_assignable.py`, `tests/model/extension/adapter/pm/github/payload/issue/test_issue.py`, `tests/model/extension/adapter/pm/github/payload/item/test_item.py`, `tests/model/extension/adapter/pm/github/payload/label/test_label.py`, `tests/model/extension/adapter/pm/github/payload/mutation/test_mutation.py`, `tests/model/extension/adapter/pm/github/payload/project/test_project.py`, `tests/model/extension/adapter/pm/github/payload/status/test_status.py`, `tests/model/extension/adapter/pm/github/payload/subissue/test_subissue.py`, `tests/model/extension/adapter/pm/github/test_model.py`, `tests/model/extension/adapter/pm/gitlab/board/list/test_list.py`, `tests/model/extension/adapter/pm/gitlab/board/test_board.py`, `tests/model/extension/adapter/pm/gitlab/epic/test_epic.py`, `tests/model/extension/adapter/pm/gitlab/issue/test_issue.py`, `tests/model/extension/adapter/pm/gitlab/label/test_label.py`, `tests/model/extension/adapter/pm/gitlab/link/test_link.py`, `tests/model/extension/adapter/pm/gitlab/milestone/test_milestone.py`, `tests/model/extension/adapter/pm/gitlab/project/test_project.py`, `tests/model/extension/adapter/pm/gitlab/token/test_token.py`, `tests/model/extension/adapter/pm/gitlab/user/test_user.py`, `tests/model/extension/adapter/pm/linear/account/test_account.py`, `tests/model/extension/adapter/pm/linear/account/user/test_user.py`, `tests/model/extension/adapter/pm/linear/answer/issue/create/test_create.py`, `tests/model/extension/adapter/pm/linear/answer/issue/label/test_label.py`, `tests/model/extension/adapter/pm/linear/answer/issue/page/test_page.py`, `tests/model/extension/adapter/pm/linear/answer/issue/relation/test_relation.py`, `tests/model/extension/adapter/pm/linear/answer/issue/test_issue.py`, `tests/model/extension/adapter/pm/linear/answer/issue/update/test_update.py`, `tests/model/extension/adapter/pm/linear/answer/project/create/test_create.py`, `tests/model/extension/adapter/pm/linear/answer/project/test_project.py`, `tests/model/extension/adapter/pm/linear/answer/project/update/test_update.py`, `tests/model/extension/adapter/pm/linear/answer/team/label/test_label.py`, `tests/model/extension/adapter/pm/linear/answer/team/test_team.py`, `tests/model/extension/adapter/pm/linear/answer/test_answer.py`, `tests/model/extension/adapter/pm/linear/answer/user/test_user.py`, `tests/model/extension/adapter/pm/linear/answer/viewer/test_viewer.py`, `tests/model/extension/adapter/pm/linear/connection/page/info/test_info.py`, `tests/model/extension/adapter/pm/linear/connection/page/test_page.py`, `tests/model/extension/adapter/pm/linear/connection/test_connection.py`, `tests/model/extension/adapter/pm/linear/issue/inverse/test_inverse.py`, `tests/model/extension/adapter/pm/linear/issue/reference/test_reference.py`, `tests/model/extension/adapter/pm/linear/issue/relation/test_relation.py`, `tests/model/extension/adapter/pm/linear/issue/test_issue.py`, `tests/model/extension/adapter/pm/linear/label/holder/test_holder.py`, `tests/model/extension/adapter/pm/linear/label/test_label.py`, `tests/model/extension/adapter/pm/linear/organization/test_organization.py`, `tests/model/extension/adapter/pm/linear/payload/issue/test_issue.py`, `tests/model/extension/adapter/pm/linear/payload/label/test_label.py`, `tests/model/extension/adapter/pm/linear/payload/project/test_project.py`, `tests/model/extension/adapter/pm/linear/payload/relation/test_relation.py`, `tests/model/extension/adapter/pm/linear/payload/test_payload.py`, `tests/model/extension/adapter/pm/linear/project/test_project.py`, `tests/model/extension/adapter/pm/linear/state/test_state.py`, `tests/model/extension/adapter/pm/linear/team/test_team.py`, `tests/model/extension/adapter/pm/linear/test_model.py`, `tests/model/extension/adapter/pm/notion/database/test_database.py`, `tests/model/extension/adapter/pm/notion/page/test_page.py`, `tests/model/extension/adapter/pm/notion/paragraph/test_paragraph.py`, `tests/model/extension/adapter/pm/notion/property/test_enums.py`, `tests/model/extension/adapter/pm/notion/property/test_property.py`, `tests/model/extension/adapter/pm/notion/user/test_user.py`, `tests/model/extension/adapter/pm/tool/column/test_column.py`, `tests/model/extension/adapter/pm/tool/label/test_label.py`, `tests/model/module/adoption/inference/config/test_config.py`, `tests/model/module/adoption/inference/convention/evidence/test_evidence.py`, `tests/model/module/adoption/inference/convention/test_convention.py`, `tests/model/module/adoption/inference/digest/test_digest.py`, `tests/model/module/adoption/screen/owner/test_owner.py`, `tests/model/module/adoption/state/test_state.py`, `tests/model/module/board/branch/reference/test_reference.py`, `tests/model/module/board/branch/worktree/test_worktree.py`, `tests/model/module/qa/persona/draw/test_draw.py`, `tests/model/module/qa/scenario/text/test_text.py`, `tests/model/module/qa/verdict/count/test_count.py`, `tests/model/module/rule/pack/snapshot/test_snapshot.py`, `tests/model/module/rule/pack/test_pack.py`, `tests/model/module/rule/status/count/test_count.py`, `tests/model/module/setup/generation/raw/file/test_file.py`, `tests/model/module/setup/interview/answer/carry/test_carry.py`, `tests/model/module/setup/interview/count/test_count.py`, `tests/model/module/setup/language/choice/test_choice.py`, `tests/model/module/spec/change/text/test_text.py`, `tests/model/module/spec/contradiction/citation/test_citation.py`, `tests/model/module/spec/data/model/section/test_section.py`, `tests/model/module/spec/duplicate/term/test_term.py`, `tests/model/module/spec/usage/line/test_line.py`, `tests/model/module/ticket/approval/holder/test_holder.py`, `tests/model/module/ticket/done/pack/test_pack.py`, `tests/model/module/ticket/draft/test_draft.py`, `tests/model/module/ticket/plan/holding/test_holding.py`, `tests/model/module/ticket/review/owner/test_owner.py`, `tests/model/module/ticket/review/placeholder/test_placeholder.py`, `tests/model/module/ticket/run/refusal/test_refusal.py`, `tests/model/module/ticket/timing/total/test_total.py`, `tests/module/adoption/inference/answer/test_answer.py`, `tests/module/adoption/inference/brief/test_brief.py`, `tests/module/adoption/inference/digest/test_digest.py`, `tests/module/adoption/inference/evidence/test_evidence.py`, `tests/module/adoption/inference/exception/test_inference_errors.py`, `tests/module/adoption/inference/fake/tool.py`, `tests/module/adoption/inference/inference/conftest.py`, `tests/module/adoption/inference/inference/helpers.py`, `tests/module/adoption/inference/inference/test_merge.py`, `tests/module/adoption/inference/inference/test_proposal.py`, `tests/module/adoption/inference/inference/test_refusal.py`, `tests/module/adoption/inference/inference/test_retry.py`, `tests/module/adoption/inference/request/test_request.py`, `tests/module/adoption/inference/rule/test_rule.py`, `tests/module/adoption/inference/secret/test_secret.py`, `tests/module/adoption/inference/step/test_step.py`, `tests/module/adoption/inference/test_neutrality.py`, `tests/module/adoption/inference/tool/test_tool.py`, `tests/module/adoption/screen/coverage/test_coverage.py`, `tests/module/board/branch/repository/test_deletion.py`, `tests/module/board/branch/repository/test_reading.py`, `tests/module/board/branch/repository/test_worktree.py`, `tests/module/board/issue/form/form/test_github.py`, `tests/module/board/issue/form/form/test_gitlab.py`, `tests/module/board/issue/form/form/test_off.py`, `tests/module/lifecycle/upgrade/render/test_pipeline.py`, `tests/module/lifecycle/upgrade/render/test_scope_render.py`, `tests/module/qa/bug/filing/conftest.py`, `tests/module/qa/bug/ledger/test_ledger.py`, `tests/module/qa/contract/test_contract.py`, `tests/module/qa/persona/agent/test_agent.py`, `tests/module/qa/report/run/run/conftest.py`, `tests/module/qa/report/text/conftest.py`, `tests/module/qa/scenario/check/test_check.py`, `tests/module/qa/scenario/persona/test_persona.py`, `tests/module/qa/scenario/run/run/helpers.py`, `tests/module/qa/scenario/run/run/test_answer.py`, `tests/module/qa/scenario/source/test_source.py`, `tests/module/qa/scenario/store/test_store.py`, `tests/module/qa/verdict/rule/tally/test_tally.py`, `tests/module/qa/verdict/run/run/helpers.py`, `tests/module/rule/pack/file/test_restore.py`, `tests/module/rule/status/board/test_board.py`, `tests/module/setup/generation/pack/test_set.py`, `tests/module/setup/generation/pipeline/test_release.py`, `tests/module/setup/generation/pipeline/test_render.py`, `tests/module/setup/init/replay/test_names.py`, `tests/module/setup/init/summary/summary/test_build.py`, `tests/module/setup/init/summary/summary/test_groups.py`, `tests/module/setup/interview/answer/config/test_carry.py`, `tests/module/setup/interview/mode/report/test_display.py`, `tests/module/setup/wizard/step/language/test_step.py`, `tests/module/setup/wizard/step/language/test_toolchain.py`, `tests/module/setup/wizard/wizard/test_flow.py`, `tests/module/spec/change/check/test_check.py`, `tests/module/spec/change/plan/test_plan.py`, `tests/module/spec/change/tree/test_tree.py`, `tests/module/spec/contradiction/pair/test_pair.py`, `tests/module/spec/data/model/page/test_page.py`, `tests/module/spec/duplicate/candidate/candidate/test_alias.py`, `tests/module/spec/usage/graph/test_graph.py`, `tests/module/ticket/agent/conftest.py`, `tests/module/ticket/agent/test_agent.py`, `tests/module/ticket/approval/guard/test_covering.py`, `tests/module/ticket/done/check/selection/test_selection.py`, `tests/module/ticket/plan/fact/test_holding.py`, `tests/module/ticket/review/agent/test_agent.py`, `tests/module/ticket/review/agent/test_lens.py`, `tests/module/ticket/review/fix/test_fix.py`, `tests/module/ticket/run/integration/test_integration.py`, `tests/module/ticket/run/integration/test_reading.py`, `tests/module/ticket/run/integration/test_tests_first.py`, `tests/module/ticket/timing/test_timing.py`, `tests/packaging/freeze/test_registry_listing_entry.py`, `tests/packaging/homebrew/formula/test_text.py`, `tests/packaging/pypi/test_build.py`, `tests/packaging/pypi/test_environment.py`, `tests/packaging/pypi/test_metadata.py`, `tests/packaging/pypi/test_workflow.py`, `tests/packaging/release/test_summary.py`, `tests/packaging/release/workflow/test_build.py`, `tests/packaging/release/workflow/test_summary.py`, `tests/packaging/scoop/test_manifest.py`, `tests/packaging/winget/test_manifest.py`, `tests/packaging/winget/workflow/test_package_winget_scoop.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `AGENT.md` | T7.05 |
| `packaging/README.md` | T7.05 |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | T6.13 |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | T7.05 |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | T7.05 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | T7.05 |
| `uv.lock` | free |

The other 16 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/adopt.py, src/hscaffold/model/adoption/report, src/hscaffold/module/adoption/install, tests/e2e/adoption, tests/module/adoption/install). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.01

Commits on `origin/develop`: `b2584ae0d` T3.01: Rule index, rule pages and enforcement registry.

- No Python or TypeScript source module: nothing to pin.

### T3.02

Commits on `origin/develop`: `0390d58b7` T3.02: Rules rendered for each AI coding tool.

- `hscaffold.module.rule.render.render`: class `RuleRender`
  - `TEMPLATE_ID: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `EMPTY_LINE: ClassVar[str]`
  - `def __init__(self, packs: Optional[PackSet]=None, layouts: Optional[Sequence[RuleLayout]]=None, logger: Optional[Logger]=None) -> None`
  - `def lines(self, config: HarnessConfig, project_root: Path) -> List[Tuple[str, str]]`
  - `def layout(self, tool_id: str, offered: Sequence[RuleLayout]=()) -> Optional[RuleLayout]`
  - `def rendering(self, layout: RuleLayout, lines: Sequence[Tuple[str, str]], existing: Optional[str]) -> RuleRendering`
  - `def renderings(self, config: HarnessConfig, tool_id: str, scope: AiToolScope, project_root: Path, texts: Mapping[str, str], offered: Sequence[RuleLayout]=()) -> List[RuleRendering]`

### T3.03

Commits on `origin/develop`: `819360f33` T3.03: Hooks that format and check edited files, per language pack.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.module.rule.exception`: re-exports `SERuleConfigRefusedError`, `SERuleDefinitionUnreadableError`, `SERuleEnforcerKindUnknownError`, `SERuleEnforcerPathMissingError`, `SERuleEnforcerRunError`, `SERuleError`, `SERuleIndexMalformedError`, `SERuleInputMissingError`, `SERuleModuleOffError`, `SERulePageExistsError`, `SERuleRegistryOrphanError`, `SERuleRegistryUnreadableError`, `SERuleStatementTooLongError`, `SERuleUnknownError`
- `hscaffold.module.rule.hook.flow`: class `HookFlow`
  - `CONFIG_FILE: ClassVar[str]`
  - `REQUIREMENT: ClassVar[str]`
  - `def __init__(self, hooks: Optional[List[Hook]]=None, source: Optional[TextIO]=None, out: Optional[TextIO]=None, err: Optional[TextIO]=None, tools: Optional[HookToolLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def names(self) -> List[str]`
  - `def read_event(self, name: HookName, raw: str, tool: str, mode: HookMode=HookMode.LOCAL) -> HookEvent`
  - `def answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode`
- `hscaffold.module.rule.hook.hook`: class `Hook(ABC)`
  - `NAME: ClassVar[HookName]`
  - `MODULE: ClassVar[str]`
  - `FAILS_CLOSED: ClassVar[bool]`
  - `TIME_LIMIT_S: ClassVar[Optional[float]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision`

### T3.30

Commits on `origin/develop`: `1cc59a650` T3.30: Every write approved by the person, never into the engine's own repository.

- `hscaffold.extension.adapter.ai.claude.claude`: class `ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `GLOBAL_FOLDER: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `SETTINGS_PATH: ClassVar[str]`
  - `CI_SETTINGS_PATH: ClassVar[str]`
  - `MCP_PATH: ClassVar[str]`
  - `MCP_NAME: ClassVar[str]`
  - `LOCAL_SETTINGS_PATH: ClassVar[str]`
  - `WORKTREES_FOLDER: ClassVar[str]`
  - `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]]`
  - `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `CI_DENY: ClassVar[Tuple[str, ...]]`
  - `GUARD_ROLE_HOOK: ClassVar[str]`
  - `RULE_INDEX_NAME: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `AGENT_NAMES: ClassVar[Tuple[str, ...]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `HOOK_EVENTS: ClassVar[Dict[str, str]]`
  - `HOOK_COMMAND_PREFIX: ClassVar[str]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def templates(self) -> List[Template]`
  - `def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.extension.adapter.ai.claude.hook.mapping`: class `ClaudeCodeHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
- `hscaffold.extension.adapter.ai.codex.hook.mapping`: class `CodexHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `SHELL_EVENTS_ONLY: ClassVar[bool]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
- `hscaffold.extension.adapter.ai.cursor.hook.mapping`: class `CursorHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
- `hscaffold.extension.adapter.ai.gemini.hook.mapping`: class `GeminiHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
- `hscaffold.extension.adapter.ai.hook`: class `HookMapping(ABC)`
  - `CONTRACT_VERSION: ClassVar[str]`
  - `REFUSAL_CODE: ClassVar[int]`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
  - `SHELL_EVENTS_ONLY: ClassVar[bool]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]`
  - `def hook_lacks(self) -> List[Lack]`
  - `def read_event(self, name: HookName, raw: str, mode: HookMode=HookMode.LOCAL) -> HookEvent`
  - `def write_decision(self, decision: HookDecision) -> HookAnswer`
- `hscaffold.model.module.lifecycle.approval.change.change`: class `RequiredChange(BaseModel)`
  - `HARNESS_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `file: ManagedFile`
  - `content: str`
  - `summary: str`
  - `caller: str`
  - `caller_kind: ChangeCaller`
- `hscaffold.model.module.lifecycle.approval.change.enums`: class `ChangeCaller(StrEnum)`
- `hscaffold.model.module.lifecycle.approval.change.exception`: re-exports `SEInvalidRequiredChangeException`, `SERequiredChangeInvalidCaller`, `SERequiredChangeInvalidCallerKind`, `SERequiredChangeInvalidContent`, `SERequiredChangeInvalidFile`, `SERequiredChangeInvalidSummary`, `SERequiredChangeOutsideHarness`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions`: class `SEInvalidRequiredChangeException(SEInvalidModelException)`; class `SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)`; class `SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)`
- `hscaffold.model.module.lifecycle.approval.change.set.exception`: re-exports `SEInvalidRequiredChangeSetException`, `SERequiredChangeSetDuplicatePath`, `SERequiredChangeSetInvalidChanges`
- `hscaffold.model.module.lifecycle.approval.change.set.exception.required_change_set_exceptions`: class `SEInvalidRequiredChangeSetException(SEInvalidModelException)`; class `SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)`; class `SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)`
- `hscaffold.model.module.lifecycle.approval.change.set.set`: class `RequiredChangeSet(BaseModel)`
  - `changes: List[RequiredChange]`
  - `@property def paths(self) -> List[str]`
- `hscaffold.model.module.rule.hook.enums`: class `HookKind(StrEnum)`; class `HookMode(StrEnum)`; class `HookName(StrEnum)`; class `HookVerdict(StrEnum)`
- `hscaffold.model.module.rule.hook.event.event`: class `HookEvent(BaseModel)`
  - `name: HookName`
  - `tool: str`
  - `cwd: str`
  - `paths: List[str]`
  - `agent_id: Optional[str]`
  - `mode: HookMode`
  - `command: Optional[str]`
  - `tool_name: Optional[str]`
  - `@property def kind(self) -> HookKind`
- `hscaffold.module.lifecycle.approval.approval`: class `WriteApproval`
  - `YES_OPTION: ClassVar[str]`
  - `UNATTENDED: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, assume_yes: bool=False, logger: Optional[Logger]=None) -> None`
  - `def confirm(self, question: str) -> ConfirmAnswer`
  - `def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]`
- `hscaffold.module.lifecycle.approval.change.change`: class `ChangeSetApproval`
  - `WRITE_QUESTION: ClassVar[str]`
  - `def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool=False, dry_run: bool=False, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def preview(self, changes: RequiredChangeSet) -> ChangePreview`
  - `def apply(self, changes: RequiredChangeSet) -> ExitCode`
- `hscaffold.module.lifecycle.approval.repository.repository`: class `OwnRepositoryGuard`
  - `PROJECT_NAME: ClassVar[str]`
  - `PROJECT_FILE: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `DOGFOODING_KEY: ClassVar[str]`
  - `REMOTE: ClassVar[str]`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, executable: str='git', logger: Optional[Logger]=None) -> None`
  - `def is_own(self, root: Path) -> bool`
  - `def dogfooding_on(self, root: Path) -> bool`
  - `def check(self, root: Path) -> None`
- `hscaffold.module.lifecycle.exception`: re-exports `SELifecycleAccountMismatch`, `SELifecycleBackupFailed`, `SELifecycleConfigRefused`, `SELifecycleDogfoodingOff`, `SELifecycleError`, `SELifecycleManifestUnreadable`, `SELifecyclePathOutsideScope`, `SELifecyclePersonUnknown`, `SELifecycleScopeMissing`, `SELifecycleTeamMissing`
- `hscaffold.module.lifecycle.exception.lifecycle_errors`: class `SELifecycleError(SEError)`; class `SELifecycleAccountMismatch(SELifecycleError)`; class `SELifecycleBackupFailed(SELifecycleError)`; class `SELifecycleConfigRefused(SELifecycleError)`; class `SELifecycleDogfoodingOff(SELifecycleError)`; class `SELifecycleManifestUnreadable(SELifecycleError)`; class `SELifecyclePathOutsideScope(SELifecycleError)`; class `SELifecyclePersonUnknown(SELifecycleError)`; class `SELifecycleScopeMissing(SELifecycleError)`; class `SELifecycleTeamMissing(SELifecycleError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.lifecycle.uninstall.uninstall`: class `Uninstall(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `REMOVE_QUESTION: ClassVar[str]`
  - `REMOVE_EDITED_QUESTION: ClassVar[str]`
  - `MANAGED: ClassVar[str]`
  - `EDITED_BY_HAND: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, scope: Optional[AiToolScope]=None, dry_run: bool=False, assume_yes: bool=False, purge_overrides: bool=False, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def uninstall(self) -> ExitCode`
- `hscaffold.module.lifecycle.upgrade.upgrade`: class `Upgrade(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `REPLACE_QUESTION: ClassVar[str]`
- … 26 more line(s) left out: read the files above.

### T7.02

Commits on `origin/develop`: `091f899da` T7.02: Rules of the AI coding tool instructions.

- `hscaffold.core.instruction.reader`: class `InstructionReader(ABC)`
  - `TOOL_ID: ClassVar[str]`
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `AT_INCLUDE_PATTERN: ClassVar[str]`
  - `INCLUDE_PATTERN: ClassVar[Optional[str]]`
  - `DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]]`
  - `ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `BULLET_PATTERN: ClassVar[str]`
  - `COMMENT_START: ClassVar[str]`
  - `COMMENT_END: ClassVar[str]`
  - `TRAILING_PUNCTUATION: ClassVar[str]`
  - `FENCE_MARKERS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def files(self, root: Path, found: Sequence[Path]) -> List[Path]`
  - `def split(self, path: str, text: str) -> List[ToolInstruction]`
  - `def includes(self, text: str) -> List[InstructionInclude]`
  - `def enforcers(self, text: str) -> List[str]`
- `hscaffold.extension.adapter.ai.claude.claude`: class `ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `GLOBAL_FOLDER: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `SETTINGS_PATH: ClassVar[str]`
  - `CI_SETTINGS_PATH: ClassVar[str]`
  - `MCP_PATH: ClassVar[str]`
  - `MCP_NAME: ClassVar[str]`
  - `LOCAL_SETTINGS_PATH: ClassVar[str]`
  - `WORKTREES_FOLDER: ClassVar[str]`
  - `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]]`
  - `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `CI_DENY: ClassVar[Tuple[str, ...]]`
  - `GUARD_ROLE_HOOK: ClassVar[str]`
  - `RULE_INDEX_NAME: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `AGENT_NAMES: ClassVar[Tuple[str, ...]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `HOOK_EVENTS: ClassVar[Dict[str, str]]`
  - `HOOK_COMMAND_PREFIX: ClassVar[str]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def templates(self) -> List[Template]`
  - `def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.extension.adapter.ai.claude.instruction.reader`: class `ClaudeCodeInstructionReader(InstructionReader)`
  - `TOOL_ID: ClassVar[str]`
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `INCLUDE_PATTERN: ClassVar[Optional[str]]`
- `hscaffold.extension.adapter.ai.codex.codex`: class `CodexAdapter(AiToolAdapter[CodexOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `HOOKS_FILE: ClassVar[str]`
  - `AGENTS_FOLDER: ClassVar[str]`
  - `SKILLS_FOLDER: ClassVar[str]`
  - `RULES_FOLDER: ClassVar[str]`
  - `RULES_NAME: ClassVar[str]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `AGENT_TIERS: ClassVar[Dict[str, AgentTier]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `EXEC_COMMAND: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `SANDBOX_OPTION: ClassVar[str]`
  - `JSON_OPTION: ClassVar[str]`
  - `STDIN_PROMPT: ClassVar[str]`
  - `READ_ONLY_SANDBOX: ClassVar[str]`
  - `WRITE_SANDBOX: ClassVar[str]`
  - `WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def templates(self) -> List[Template]`
- `hscaffold.extension.adapter.ai.codex.instruction.reader`: class `CodexInstructionReader(InstructionReader)`
  - `TOOL_ID: ClassVar[str]`
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `INCLUDE_PATTERN: ClassVar[Optional[str]]`
- `hscaffold.extension.adapter.ai.cursor.cursor`: class `CursorAdapter(AiToolAdapter[CursorOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `EDITOR_FOLDER: ClassVar[str]`
  - `COMMAND_LINE_FOLDER: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `PATHS: ClassVar[Dict[Tuple[FileKind, str], str]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `DEFAULT_MODEL: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
- `hscaffold.extension.adapter.ai.cursor.instruction.reader`: class `CursorInstructionReader(InstructionReader)`
  - `TOOL_ID: ClassVar[str]`
  - `FILE_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `INCLUDE_PATTERN: ClassVar[Optional[str]]`
- `hscaffold.extension.adapter.ai.gemini.gemini`: class `GeminiAdapter(AiToolAdapter[GeminiOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `TOOL_FOLDER: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `SETTINGS_FILE: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `SCOPE_PRECEDENCE: ClassVar[Tuple[AiToolScope, ...]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
- … 147 more line(s) left out: read the files above.

### T7.03

Commits on `origin/develop`: `ad17e514e` T7.03: Rules of the linter and formatter configuration.

- `hscaffold.extension.pack.python.linter.editorconfig.editorconfig`: class `EditorConfigSettingReader(PythonSettingReader)`
  - `NAMES: ClassVar[Tuple[str, ...]]`
  - `SAMPLES: ClassVar[Tuple[str, ...]]`
  - `BRACES: ClassVar[re.Pattern[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.python.linter.linter`: class `PythonLinter`
  - `PACK_ID: ClassVar[str]`
  - `PATTERNS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.python.linter.mypy.mypy`: class `MypySettingReader(PythonSettingReader)`
  - `COMMAND: ClassVar[str]`
  - `NAMES: ClassVar[Tuple[str, ...]]`
  - `STRICT_STATEMENT: ClassVar[str]`
  - `SECTION: ClassVar[str]`
  - `TABLE: ClassVar[Tuple[str, ...]]`
  - `CHECKS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.python.linter.reader`: class `PythonSettingReader(ABC)`
  - `PACK_ID: ClassVar[str]`
  - `TOML_LINE: ClassVar[re.Pattern[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.python.linter.ruff.ruff`: class `RuffSettingReader(PythonSettingReader)`
  - `COMMAND: ClassVar[str]`
  - `NAMES: ClassVar[Tuple[str, ...]]`
  - `PYPROJECT: ClassVar[str]`
  - `TABLE: ClassVar[Tuple[str, ...]]`
  - `SELECTS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.python.linter.source.source`: class `KeyLines`
  - `HEADER: ClassVar[re.Pattern[str]]`
  - `KEY: ClassVar[re.Pattern[str]]`
  - `def __init__(self, lines: Sequence[str], logger: Optional[Logger]=None) -> None`
  - `def find(self, section: str, key: str) -> Optional[int]`
  - `def line_of(self, section: str, key: str) -> int`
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
- `hscaffold.extension.pack.typescript.linter.linter`: class `TypeScriptLinter`
  - `PACK_ID: ClassVar[str]`
  - `PATTERNS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.typescript.settings.eslint`: class `EslintSettingReader(SettingReader)`
  - `COMMAND: ClassVar[str]`
  - `QUOTES: ClassVar[str]`
  - `OPENERS: ClassVar[Dict[str, str]]`
  - `WORD: ClassVar[Pattern[str]]`
  - `STRING_SEVERITIES: ClassVar[Dict[str, str]]`
  - `NUMBER_SEVERITIES: ClassVar[Dict[str, str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.typescript.settings.prettier`: class `PrettierSettingReader(SettingReader)`
  - `COMMAND: ClassVar[str]`
  - `NAMES: ClassVar[Tuple[str, ...]]`
  - `SKIPPED: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.typescript.settings.reader`: class `SettingReader(ABC)`
  - `PACK_ID: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.typescript.settings.tsconfig`: class `TsconfigSettingReader(SettingReader)`
  - `COMMAND: ClassVar[str]`
  - `SECTION: ClassVar[str]`
  - `PATH_OPTIONS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.extension.pack.typescript.typescript`: class `TypeScriptPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `MARKER: ClassVar[str]`
  - `DEFAULT_TOOLCHAIN: ClassVar[str]`
  - `SKIPPED_FOLDER: ClassVar[str]`
  - `LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `TREE_LANGUAGES: ClassVar[Tuple[TreeLanguage, ...]]`
  - `CONFIG_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
  - `def templates_folder(self) -> Path`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.model.extension.pack.exception`: re-exports `SELanguagePackCommandsRefusedError`, `SELanguagePackError`, `SELanguagePackSettingsUnreadableError`, `SELanguagePackSettingsUnsupportedError`, `SELanguagePackTargetOutsideError`, `SELanguagePackToolchainUnknownError`
- `hscaffold.model.extension.pack.exception.language_pack_errors`: class `SELanguagePackError(SEError)`; class `SELanguagePackCommandsRefusedError(SELanguagePackError)`; class `SELanguagePackSettingsUnreadableError(SELanguagePackError)`; class `SELanguagePackSettingsUnsupportedError(SELanguagePackSettingsUnreadableError)`; class `SELanguagePackTargetOutsideError(SELanguagePackError)`; class `SELanguagePackToolchainUnknownError(SELanguagePackError)`
  - `def __init__(self, pack_id: str, cause: str, action: str) -> None`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.model.extension.pack.settings.exception`: re-exports `SEInvalidPackSettingException`, `SEPackSettingInvalidCommand`, `SEPackSettingInvalidFile`, `SEPackSettingInvalidKey`, `SEPackSettingInvalidLine`, `SEPackSettingInvalidStatement`, `SEPackSettingInvalidTool`
- `hscaffold.model.extension.pack.settings.exception.pack_setting_exceptions`: class `SEInvalidPackSettingException(SEInvalidModelException)`; class `SEPackSettingInvalidCommand(SEInvalidPackSettingException)`; class `SEPackSettingInvalidFile(SEInvalidPackSettingException)`; class `SEPackSettingInvalidKey(SEInvalidPackSettingException)`; class `SEPackSettingInvalidLine(SEInvalidPackSettingException)`; class `SEPackSettingInvalidStatement(SEInvalidPackSettingException)`; class `SEPackSettingInvalidTool(SEInvalidPackSettingException)`
- `hscaffold.model.extension.pack.settings.setting`: class `PackSetting(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `statement: str`
  - `file: str`
- … 40 more line(s) left out: read the files above.

### T7.04

Commits on `origin/develop`: `bce98e10c` T7.04: What CI, hooks and branch protection enforce.

- `hscaffold.extension.adapter.git.bitbucket.protection.protection`: class `BitbucketProtectionReader(ProtectionReader)`
  - `HOST_ID: ClassVar[str]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `TOKEN_HINT: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read_jobs(self, root: Path, path: str) -> List[PipelineJob]`
- `hscaffold.extension.adapter.git.github.protection.protection`: class `GitHubProtectionReader(ProtectionReader)`
  - `HOST_ID: ClassVar[str]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `TOKEN_HINT: ClassVar[str]`
  - `LOCAL_PREFIX: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read_jobs(self, root: Path, path: str) -> List[PipelineJob]`
- `hscaffold.extension.adapter.git.gitlab.protection.protection`: class `GitLabProtectionReader(ProtectionReader)`
  - `HOST_ID: ClassVar[str]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `TOKEN_HINT: ClassVar[str]`
  - `RESERVED: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read_jobs(self, root: Path, path: str) -> List[PipelineJob]`
- `hscaffold.extension.adapter.git.protection`: class `ProtectionReader(ABC)`
  - `HOST_ID: ClassVar[str]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `TOKEN_HINT: ClassVar[str]`
  - `SECRET_PLACEHOLDER: ClassVar[str]`
  - `OPERATION: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def claims(self, path: str) -> bool`
  - `def resource(self, branch: str) -> str`
  - `def mask(self, command: str, environment: Mapping[str, str]) -> str`
  - `def read_protection(self, adapter: GitHostAdapter, branch: str) -> Union[BranchProtection, Degradation]`
  - `def read_jobs(self, root: Path, path: str) -> List[PipelineJob]`
- `hscaffold.model.extension.adapter.git.exception`: re-exports `SEGitHostError`, `SEGitHostNotFoundError`, `SEGitHostRateLimitedError`, `SEGitHostRefusedError`, `SEGitHostReservedError`, `SEGitHostUnauthorizedError`, `SEGitHostUnreachableError`, `SEPipelineReadError`, `SEPipelineReadUnparsableError`, `SEPipelineReadUnreadableError`
- `hscaffold.model.extension.adapter.git.exception.pipeline_read_errors`: class `SEPipelineReadError(SEError)`; class `SEPipelineReadUnparsableError(SEPipelineReadError)`; class `SEPipelineReadUnreadableError(SEPipelineReadError)`
- `hscaffold.model.extension.adapter.git.pipeline.job.exception`: re-exports `SEInvalidPipelineJobException`, `SEPipelineJobInvalidCalls`, `SEPipelineJobInvalidCommand`, `SEPipelineJobInvalidJob`, `SEPipelineJobInvalidLineEnd`, `SEPipelineJobInvalidLineStart`, `SEPipelineJobInvalidPath`, `SEPipelineJobInvalidStep`
- `hscaffold.model.extension.adapter.git.pipeline.job.exception.pipeline_job_exceptions`: class `SEInvalidPipelineJobException(SEInvalidModelException)`; class `SEPipelineJobInvalidCalls(SEInvalidPipelineJobException)`; class `SEPipelineJobInvalidCommand(SEInvalidPipelineJobException)`; class `SEPipelineJobInvalidJob(SEInvalidPipelineJobException)`; class `SEPipelineJobInvalidLineEnd(SEInvalidPipelineJobException)`; class `SEPipelineJobInvalidLineStart(SEInvalidPipelineJobException)`; class `SEPipelineJobInvalidPath(SEInvalidPipelineJobException)`; class `SEPipelineJobInvalidStep(SEInvalidPipelineJobException)`
- `hscaffold.model.extension.adapter.git.pipeline.job.job`: class `PipelineJob(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `path: str`
  - `job: str`
  - `step: Optional[str]`
  - `command: str`
  - `line_start: int`
  - `line_end: Optional[int]`
  - `calls: Optional[str]`
- `hscaffold.model.module.adoption.state.exception`: re-exports `SEAdoptStateInvalidImportFrom`, `SEAdoptStateInvalidNotRead`, `SEAdoptStateInvalidRoot`, `SEAdoptStateInvalidRules`, `SEAdoptStateInvalidScan`, `SEInvalidAdoptStateException`
- `hscaffold.model.module.adoption.state.exception.adopt_state_exceptions`: class `SEInvalidAdoptStateException(SEInvalidModelException)`; class `SEAdoptStateInvalidImportFrom(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidNotRead(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidRoot(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidRules(SEInvalidAdoptStateException)`; class `SEAdoptStateInvalidScan(SEInvalidAdoptStateException)`
- `hscaffold.model.module.adoption.state.state`: class `AdoptState(BaseModel)`
  - `root: Path`
  - `scan: Optional[ScanResult]`
  - `rules: List[ExtractedRule]`
  - `not_read: List[ScanGap]`
  - `import_from: Optional[ImportSource]`
- `hscaffold.module.adoption.pipeline.check.check`: class `CheckCommand`
  - `TOOLS: ClassVar[Dict[str, str]]`
  - `BUILDERS: ClassVar[Tuple[str, ...]]`
  - `BUILD: ClassVar[str]`
  - `SEPARATORS: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def tool(self, command: str) -> Optional[str]`
- `hscaffold.module.adoption.pipeline.ci.ci`: class `CiRuleReader`
  - `UNCLAIMED_FILES: ClassVar[Tuple[str, ...]]`
  - `UNCLAIMED_REASON: ClassVar[str]`
  - `EXCERPT_LENGTH_MAX: ClassVar[int]`
  - `def __init__(self, root: Path, readers: Sequence[ProtectionReader], numbering: RuleNumbering, check: Optional[CheckCommand]=None, logger: Optional[Logger]=None) -> None`
  - `def found_ci(self, files: Sequence[FileFinding]) -> bool`
  - `def read(self, files: Sequence[FileFinding]) -> Tuple[List[ExtractedRule], List[ScanGap]]`
- `hscaffold.module.adoption.pipeline.hook.hook`: class `HookRuleReader`
  - `PRE_COMMIT: ClassVar[str]`
  - `HOOK_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `USER_HOOKS: ClassVar[str]`
  - `READ_BY: ClassVar[str]`
  - `USER_HOOKS_REASON: ClassVar[str]`
  - `def __init__(self, root: Path, numbering: RuleNumbering, logger: Optional[Logger]=None) -> None`
  - `def read(self, files: Sequence[FileFinding]) -> Tuple[List[ExtractedRule], List[ScanGap]]`
- `hscaffold.module.adoption.pipeline.join.join`: class `RuleJoin`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def join(self, rules: Sequence[ExtractedRule], found: Sequence[ExtractedRule]) -> List[ExtractedRule]`
- `hscaffold.module.adoption.pipeline.number.number`: class `RuleNumbering`
  - `PREFIX: ClassVar[str]`
  - `PATTERN: ClassVar[str]`
  - `def __init__(self, taken: Sequence[str], logger: Optional[Logger]=None) -> None`
  - `def take(self) -> str`
- `hscaffold.module.adoption.pipeline.owner.owner`: class `CodeOwnerRuleReader`
  - `READ_BY: ClassVar[str]`
  - `def __init__(self, root: Path, numbering: RuleNumbering, logger: Optional[Logger]=None) -> None`
  - `def read(self, files: Sequence[FileFinding]) -> Tuple[List[ExtractedRule], List[ScanGap]]`
- `hscaffold.module.adoption.pipeline.protection.protection`: class `ProtectionRuleReader`
  - `GENERIC_TOKEN: ClassVar[str]`
  - `PLAIN_REASON: ClassVar[str]`
  - `def __init__(self, numbering: RuleNumbering, reader: Optional[ProtectionReader]=None, adapter: Optional[GitHostAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self, branches: Sequence[str]) -> Tuple[List[ExtractedRule], List[ScanGap]]`
- `hscaffold.module.adoption.pipeline.step.step`: class `PipelineStep(AdoptStep)`
  - `STAGE: ClassVar[AdoptStage]`
  - `NO_CI: ClassVar[str]`
  - `BRANCHES: ClassVar[Tuple[str, ...]]`
  - `READER_MODULE: ClassVar[str]`
  - `SOURCES_HEADERS: ClassVar[Tuple[str, str]]`
  - `NOT_READ: ClassVar[str]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger]=None) -> None`
  - `async def perform(self) -> None`

### T7.05

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T7.06

Commits on `origin/develop`: `f1bc4d9dc` T7.06: Review and confirmation of the proposed rules.

- `hscaffold.model.module.adoption.review.decision.decision`: class `ReviewDecision(BaseModel)`
  - `ID_PATTERN: ClassVar[str]`
  - `EDITED_STATEMENT_LENGTH_MAX: ClassVar[int]`
  - `id: str`
  - `statement: str`
  - `status: DecisionStatus`
  - `edited_statement: Optional[str]`
  - `decided_by: Optional[str]`
- `hscaffold.model.module.adoption.review.decision.enums`: class `DecisionStatus(StrEnum)`
- `hscaffold.model.module.adoption.review.decision.exception`: re-exports `SEInvalidReviewDecisionException`, `SEReviewDecisionInvalidDecidedBy`, `SEReviewDecisionInvalidEditedStatement`, `SEReviewDecisionInvalidId`, `SEReviewDecisionInvalidStatement`, `SEReviewDecisionInvalidStatus`
- `hscaffold.model.module.adoption.review.decision.exception.review_decision_exceptions`: class `SEInvalidReviewDecisionException(SEInvalidModelException)`; class `SEReviewDecisionInvalidDecidedBy(SEInvalidReviewDecisionException)`; class `SEReviewDecisionInvalidEditedStatement(SEInvalidReviewDecisionException)`; class `SEReviewDecisionInvalidId(SEInvalidReviewDecisionException)`; class `SEReviewDecisionInvalidStatement(SEInvalidReviewDecisionException)`; class `SEReviewDecisionInvalidStatus(SEInvalidReviewDecisionException)`
- `hscaffold.model.module.adoption.review.enums`: class `ReviewAction(StrEnum)`; class `ReviewGroup(StrEnum)`
- `hscaffold.model.module.adoption.review.outcome.exception`: re-exports `SEInvalidReviewOutcomeException`, `SEReviewOutcomeInvalidAccepted`, `SEReviewOutcomeInvalidCancelled`, `SEReviewOutcomeInvalidRules`, `SEReviewOutcomeInvalidWaitingItems`
- `hscaffold.model.module.adoption.review.outcome.exception.review_outcome_exceptions`: class `SEInvalidReviewOutcomeException(SEInvalidModelException)`; class `SEReviewOutcomeInvalidAccepted(SEInvalidReviewOutcomeException)`; class `SEReviewOutcomeInvalidCancelled(SEInvalidReviewOutcomeException)`; class `SEReviewOutcomeInvalidRules(SEInvalidReviewOutcomeException)`; class `SEReviewOutcomeInvalidWaitingItems(SEInvalidReviewOutcomeException)`
- `hscaffold.model.module.adoption.review.outcome.outcome`: class `ReviewOutcome(BaseModel)`
  - `WAITING_ITEMS_MIN: ClassVar[int]`
  - `rules: List[ExtractedRule]`
  - `accepted: List[ExtractedRule]`
  - `waiting_items: int`
  - `cancelled: bool`
- `hscaffold.module.adoption.merge.step.step`: class `MergeStep(AdoptStep)`
  - `STAGE: ClassVar[AdoptStage]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger]=None) -> None`
  - `async def perform(self) -> None`
- `hscaffold.module.adoption.review.exception`: re-exports `SEReviewError`, `SEReviewFileError`
- `hscaffold.module.adoption.review.exception.review_errors`: class `SEReviewError(SEAdoptionError)`; class `SEReviewFileError(SEReviewError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.adoption.review.file.file`: class `ReviewFile`
  - `FOLDER: ClassVar[str]`
  - `FILE_NAME: ClassVar[str]`
  - `DECISIONS_KEY: ClassVar[str]`
  - `ENTRY_KEYS: ClassVar[List[str]]`
  - `REQUIRED_KEYS: ClassVar[List[str]]`
  - `FIELD_BY_ERROR: ClassVar[Dict[Type[SEInvalidReviewDecisionException], str]]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def exists(self) -> bool`
  - `def read(self) -> List[ReviewDecision]`
  - `def write(self, decisions: Sequence[ReviewDecision]) -> None`
- `hscaffold.module.adoption.review.interaction.interaction`: class `ReviewInteraction`
  - `KEYS: ClassVar[Dict[str, ReviewAction]]`
  - `DEFAULT_KEY: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, view: ReviewView, ledger: ReviewLedger, file: ReviewFile, logger: Optional[Logger]=None) -> None`
  - `def ask(self, rules: Sequence[ExtractedRule]) -> ReviewAction`
- `hscaffold.module.adoption.review.interaction.statement`: class `StatementPrompt(TextPrompt)`
  - `EMPTY_LINE: ClassVar[str]`
  - `TOO_LONG_LINE: ClassVar[str]`
  - `SECRET_LINE: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, rule_id: str, logger: Optional[Logger]=None) -> None`
- `hscaffold.module.adoption.review.ledger.ledger`: class `ReviewLedger`
  - `DECIDED: ClassVar[Set[ExtractedRuleStatus]]`
  - `def __init__(self, decisions: Optional[Sequence[ReviewDecision]]=None, logger: Optional[Logger]=None) -> None`
  - `def extracted_statement(self, rule: ExtractedRule) -> str`
  - `def decision_for(self, rule: ExtractedRule) -> Optional[ReviewDecision]`
  - `def is_decided(self, rule: ExtractedRule) -> bool`
  - `def apply(self, rule: ExtractedRule) -> ExtractedRule`
  - `def decide(self, rule: ExtractedRule, status: DecisionStatus, edited_statement: Optional[str]=None) -> ExtractedRule`
  - `def saved(self) -> List[ReviewDecision]`
  - `def unresolved_conflicts(self, rules: Sequence[ExtractedRule]) -> List[Tuple[str, str]]`
  - `def accepted(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]`
  - `def waiting(self, rules: Sequence[ExtractedRule]) -> int`
- `hscaffold.module.adoption.review.merge.merge`: class `RuleMerge`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def normalise(self, statement: str) -> str`
  - `def merge(self, rules: Sequence[ExtractedRule]) -> List[ExtractedRule]`
- `hscaffold.module.adoption.review.review`: class `RuleReview`
  - `QUESTION: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `CANCELLED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `def review(self, rules: Sequence[ExtractedRule]) -> ReviewOutcome`
- `hscaffold.module.adoption.review.step.step`: class `ReviewStep(AdoptStep)`
  - `STAGE: ClassVar[AdoptStage]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger]=None) -> None`
  - `async def perform(self) -> None`
- `hscaffold.module.adoption.review.view.view`: class `ReviewView`
  - `UNENFORCED: ClassVar[str]`
  - `ENFORCED: ClassVar[str]`
  - `PROPOSED: ClassVar[str]`
  - `EMPTY_LINE: ClassVar[str]`
  - `GROUP_ORDER: ClassVar[Tuple[ReviewGroup, ...]]`
  - `GROUP_TITLES: ClassVar[Dict[ReviewGroup, str]]`
  - `HELP_LINE: ClassVar[str]`
  - `CONFLICT_LINE: ClassVar[str]`
  - `WAITING_LINE: ClassVar[str]`
  - `UNDECIDED_LINE: ClassVar[str]`
  - `MORE_FILES: ClassVar[str]`
  - `UNKNOWN: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `def group_of(self, rule: ExtractedRule) -> ReviewGroup`
  - `def citation(self, rule: ExtractedRule) -> str`
  - `def row(self, rule: ExtractedRule) -> str`
  - `def conflict_line(self, first: Union[ExtractedRule, str], second: Union[ExtractedRule, str]) -> str`
  - `def waiting_line(self, confirmed: int, waiting_items: int) -> str`
  - `def show(self, rules: Sequence[ExtractedRule], conflicts: Sequence[Tuple[str, str]]) -> None`
  - `def details(self, rule: ExtractedRule) -> None`
  - `def summary(self, rules: Sequence[ExtractedRule], conflicts: Sequence[Tuple[str, str]]) -> None`
