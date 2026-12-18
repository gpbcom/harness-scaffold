# 🧭 Planner facts: T5.07

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `0453e9cd` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.28** (open): `AGENT.md`, `README.md`, `docs/specs/02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md`, `docs/specs/02-functional/f11-requirements-interview/technical-coverage.md`, `docs/specs/03-technical/repository-layout.md`, `docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md`, `docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md`, `docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md`, `docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md`, `docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md`, `docs/specs/06-decisions/README.md`, `docs/specs/06-decisions/technical/d55-the-engine-s-data-and-templates-in-one-conf-folder.md`, `pyproject.toml`, `src/hscaffold/README.md`, `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/logger.yaml`, `src/hscaffold/conf/templates/adapter/ai/`, `src/hscaffold/conf/templates/adapter/git/`, `src/hscaffold/conf/templates/pack/`, `src/hscaffold/conf/templates/spec/`, `src/hscaffold/conf/templates/ticket/`, `src/hscaffold/core/config/.graphify/`, `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/app/__init__.py`, `src/hscaffold/core/config/app/exception/__init__.py`, `src/hscaffold/core/config/app/exception/app_config_errors.py`, `src/hscaffold/core/config/app/file.py`, `src/hscaffold/core/terminal/.graphify/`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/log/setup.py`, `src/hscaffold/engine/managed/.graphify/`, `src/hscaffold/engine/managed/README.md`, `src/hscaffold/engine/managed/generation/scan/scan-patterns.yaml`, `src/hscaffold/engine/managed/generation/scan/scan.py`, `src/hscaffold/engine/managed/override/override.py`, `src/hscaffold/extension/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/.graphify/`, `src/hscaffold/extension/adapter/ai/antigravity/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/templates/`, `src/hscaffold/extension/adapter/ai/claude/.graphify/`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/templates/`, `src/hscaffold/extension/adapter/ai/codex/.graphify/`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/templates/`, `src/hscaffold/extension/adapter/ai/cursor/.graphify/`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/templates/`, `src/hscaffold/extension/adapter/ai/gemini/.graphify/`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/gemini/templates/`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/extension/adapter/git/github/.graphify/`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/templates/`, `src/hscaffold/extension/adapter/git/gitlab/.graphify/`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/templates/`, `src/hscaffold/extension/adapter/lookup/lookup.py`, `src/hscaffold/extension/catalog/.graphify/`, `src/hscaffold/extension/catalog/README.md`, `src/hscaffold/extension/catalog/data/`, `src/hscaffold/extension/catalog/provider/provider.py`, `src/hscaffold/extension/pack/README.md`, `src/hscaffold/extension/pack/catalog.py`, `src/hscaffold/extension/pack/python/.graphify/`, `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/extension/pack/python/hook/hook-set.yaml`, `src/hscaffold/extension/pack/python/interview.yaml`, `src/hscaffold/extension/pack/python/python.py`, `src/hscaffold/extension/pack/python/rule/rules.yaml`, `src/hscaffold/extension/pack/python/templates/`, `src/hscaffold/extension/pack/typescript/.graphify/`, `src/hscaffold/extension/pack/typescript/README.md`, `src/hscaffold/extension/pack/typescript/hook/hook-set.yaml`, `src/hscaffold/extension/pack/typescript/interview.yaml`, `src/hscaffold/extension/pack/typescript/rule/rules.yaml`, `src/hscaffold/extension/pack/typescript/skeleton/skeleton.py`, `src/hscaffold/extension/pack/typescript/templates/`, `src/hscaffold/extension/pack/typescript/typescript.py`, `src/hscaffold/extension/registry/.graphify/`, `src/hscaffold/extension/registry/README.md`, `src/hscaffold/extension/registry/source/manifest/manifest.py`, `src/hscaffold/extension/registry/source/manifest/vendor.yaml`, `src/hscaffold/model/module/setup/interview/.graphify/`, `src/hscaffold/model/module/setup/interview/README.md`, `src/hscaffold/model/module/setup/interview/objective/__init__.py`, `src/hscaffold/model/module/setup/interview/objective/enums.py`, `src/hscaffold/model/module/setup/interview/objective/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/objective/exception/interview_objective_exceptions.py`, `src/hscaffold/model/module/setup/interview/objective/objective.py`, `src/hscaffold/model/module/setup/interview/panel/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/ask/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/ask/ask.py`, `src/hscaffold/model/module/setup/interview/panel/ask/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/ask/exception/panel_ask_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/brief/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/brief/brief.py`, `src/hscaffold/model/module/setup/interview/panel/brief/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/brief/exception/panel_briefs_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/enums.py`, `src/hscaffold/model/module/setup/interview/panel/proposal/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/proposal/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/proposal/exception/panel_proposal_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/proposal/proposal.py`, `src/hscaffold/module/lifecycle/.graphify/`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/upgrade/render/render.py`, `src/hscaffold/module/rule/.graphify/`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/hook/set/set.py`, `src/hscaffold/module/setup/.graphify/`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/step/file/file.py`, `src/hscaffold/module/setup/interview/catalog/catalog.py`, `src/hscaffold/module/setup/interview/catalog/coverage/coverage.py`, `src/hscaffold/module/setup/interview/catalog/coverage/simpleerp.yaml`, `src/hscaffold/module/setup/interview/catalog/functional.yaml`, `src/hscaffold/module/setup/interview/catalog/technical.yaml`, `src/hscaffold/module/setup/interview/facilitation/__init__.py`, `src/hscaffold/module/setup/interview/facilitation/agent/__init__.py`, `src/hscaffold/module/setup/interview/facilitation/agent/agent.py`, `src/hscaffold/module/setup/interview/facilitation/agent/headless/__init__.py`, `src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py`, `src/hscaffold/module/setup/interview/facilitation/band/__init__.py`, `src/hscaffold/module/setup/interview/facilitation/band/band.py`, `src/hscaffold/module/setup/interview/facilitation/choice/__init__.py`, `src/hscaffold/module/setup/interview/facilitation/choice/choice.py`, `src/hscaffold/module/setup/interview/facilitation/exception/__init__.py`, `src/hscaffold/module/setup/interview/facilitation/exception/facilitation_errors.py`, `src/hscaffold/module/setup/interview/facilitation/facilitation.py`, `src/hscaffold/module/setup/interview/facilitation/panel/__init__.py`, `src/hscaffold/module/setup/interview/facilitation/panel/panel.py`, `src/hscaffold/module/setup/interview/question/proposal/proposal-markers.yaml`, `src/hscaffold/module/setup/interview/question/proposal/scan.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/page/kind/kind.py`, `src/hscaffold/module/spec/page/kind/kinds.yaml`, `src/hscaffold/module/spec/page/template/pages/`, `src/hscaffold/module/spec/page/template/readmes/`, `src/hscaffold/module/spec/page/template/template.py`, `src/hscaffold/module/spec/page/template/templates.yaml`, `src/hscaffold/module/spec/tree/kinds.yaml`, `src/hscaffold/module/spec/tree/tree.py`, `src/hscaffold/module/ticket/.graphify/`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/opening/opening.py`, `src/hscaffold/module/ticket/opening/template/`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/template/`, `tests/command/test_log_levels.py`, `tests/conftest.py`, `tests/convention/catalog/rule_catalog.py`, `tests/convention/fixtures/data-placement/src/hscaffold/pkg/settings.yaml.txt`, `tests/convention/scanner/layout/data_placement.py`, `tests/convention/scanner/layout/test_data_placement.py`, `tests/core/config/app/exception/test_app_config_errors.py`, `tests/core/config/app/test_file.py`, `tests/core/config/app/test_section.py`, `tests/core/config/app/test_template_folder.py`, `tests/core/terminal/log/test_setup.py`, `tests/engine/managed/generation/scan/test_detection.py`, `tests/engine/managed/generation/scan/test_pattern_file.py`, `tests/engine/managed/generation/scan/test_shipped.py`, `tests/engine/managed/override/override/merge/test_comment_style.py`, `tests/extension/adapter/ai/antigravity/rule/test_rule.py`, `tests/extension/adapter/ai/antigravity/surface/test_surfaces.py`, `tests/extension/adapter/ai/antigravity/templates/test_catalog.py`, `tests/extension/adapter/ai/antigravity/templates/test_generation.py`, `tests/extension/adapter/ai/codex/test_files.py`, `tests/extension/adapter/ai/cursor/surface/test_surfaces.py`, `tests/extension/adapter/ai/cursor/templates/test_catalog.py`, `tests/extension/adapter/ai/cursor/templates/test_generation.py`, `tests/extension/adapter/ai/cursor/templates/test_rendering.py`, `tests/extension/adapter/ai/gemini/surface/test_surfaces.py`, `tests/extension/adapter/ai/gemini/templates/test_catalog.py`, `tests/extension/adapter/ai/gemini/templates/test_generation.py`, `tests/extension/adapter/git/github/github/repository/test_tracking.py`, `tests/extension/adapter/git/gitlab/gitlab/test_issue.py`, `tests/extension/adapter/lookup/test_lookup.py`, `tests/extension/catalog/provider/test_file.py`, `tests/extension/pack/python/rule/conftest.py`, `tests/extension/pack/python/rule/test_catalog.py`, `tests/extension/pack/python/test_generated_project.py`, `tests/extension/pack/typescript/skeleton/test_skeleton.py`, `tests/extension/pack/typescript/typescript/test_description.py`, `tests/extension/pack/typescript/typescript/test_operations.py`, `tests/extension/registry/source/manifest/test_check.py`, `tests/model/module/setup/interview/objective/test_enums.py`, `tests/model/module/setup/interview/objective/test_objective.py`, `tests/model/module/setup/interview/panel/ask/test_ask.py`, `tests/model/module/setup/interview/panel/brief/test_brief.py`, `tests/model/module/setup/interview/panel/proposal/test_proposal.py`, `tests/model/module/setup/interview/panel/test_enums.py`, `tests/module/rule/hook/set/test_file.py`, `tests/module/setup/interview/catalog/catalog/helpers.py`, `tests/module/setup/interview/catalog/catalog/test_load.py`, `tests/module/setup/interview/catalog/catalog/test_page.py`, `tests/module/setup/interview/catalog/coverage/coverage/test_check.py`, `tests/module/setup/interview/catalog/coverage/coverage/test_page.py`, `tests/module/setup/interview/catalog/test_fragment.py`, `tests/module/setup/interview/facilitation/agent/headless/test_headless.py`, `tests/module/setup/interview/facilitation/band/conftest.py`, `tests/module/setup/interview/facilitation/band/test_band.py`, `tests/module/setup/interview/facilitation/choice/conftest.py`, `tests/module/setup/interview/facilitation/choice/test_choice.py`, `tests/module/setup/interview/facilitation/exception/test_facilitation_errors.py`, `tests/module/setup/interview/facilitation/panel/test_panel.py`, `tests/module/setup/interview/facilitation/stand_in_agent.py`, `tests/module/setup/interview/facilitation/test_facilitation.py`, `tests/module/setup/interview/question/proposal/test_scan.py`, `tests/module/spec/check/helpers.py`, `tests/module/spec/folder/test_init.py`, `tests/module/spec/page/creation/helpers.py`, `tests/module/spec/page/kind/test_catalog.py`, `tests/module/spec/page/template/test_set.py`, `tests/module/ticket/opening/helpers.py`, `tests/module/ticket/opening/test_template.py`, `tests/module/ticket/plan/planning/helpers.py`, `uv.lock`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `AGENT.md` | T5.28 |
| `README.md` | T5.28 |
| `pyproject.toml` | T5.28 |
| `src/hscaffold/README.md` | T5.28 |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | T5.28 |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | T5.28 |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `uv.lock` | T5.28 |

The other 5 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/ticket.py, src/hscaffold/module/ticket/run, tests/module/ticket/run). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T5.04

Commits on `origin/develop`: `333e4cd08` T5.04: Run journal and resume.

- No Python or TypeScript source module: nothing to pin.

### T5.06

Commits on `origin/develop`: `e23e5a4ba` T5.06: Open and plan a ticket.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.command.ticket.ticket`: class `TicketCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `OPEN_HELP: ClassVar[str]`
  - `PLAN_HELP: ClassVar[str]`
  - `RUN_HELP: ClassVar[str]`
  - `ID_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def plan_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
- `hscaffold.module.ticket.exception`: re-exports `SETicketAgentAnswerInvalid`, `SETicketCheckFailed`, `SETicketConfigRefused`, `SETicketError`, `SETicketIdInvalid`, `SETicketItemUnknown`, `SETicketModuleOff`, `SETicketPlanApproved`, `SETicketPlanInvalid`, `SETicketPlanMissing`, `SETicketPlanNotApproved`, `SETicketPlanStale`, `SETicketPlanUnreadable`, `SETicketRoadmapUnreadable`, `SETicketToolMissing`, `SETicketUnknown`, `SETicketUnspecified`
- `hscaffold.module.ticket.exception.ticket_errors`: class `SETicketError(SEError)`; class `SETicketAgentAnswerInvalid(SETicketError)`; class `SETicketCheckFailed(SETicketError)`; class `SETicketConfigRefused(SETicketError)`; class `SETicketIdInvalid(SETicketError)`; class `SETicketItemUnknown(SETicketError)`; class `SETicketModuleOff(SETicketError)`; class `SETicketPlanApproved(SETicketError)`; class `SETicketPlanInvalid(SETicketError)`; class `SETicketPlanMissing(SETicketError)`; class `SETicketPlanNotApproved(SETicketError)`; class `SETicketPlanStale(SETicketError)`; class `SETicketPlanUnreadable(SETicketError)`; class `SETicketRoadmapUnreadable(SETicketError)`; class `SETicketToolMissing(SETicketError)`; class `SETicketUnknown(SETicketError)`; class `SETicketUnspecified(SETicketError)`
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
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.flow`: class `TicketFlow`
  - `CONFIG_FILE: ClassVar[str]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `SPECS_FOLDER: ClassVar[str]`
  - `ID_PATTERN: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def folder(self, ticket_id: str) -> Path`
  - `def harness(self) -> HarnessConfig`
  - `def relative(self, path: Path) -> str`
  - `def ticket_id(self, text: str) -> str`
- `hscaffold.module.ticket.opening.check.check`: class `TicketCheck`
  - `SECTIONS: ClassVar[Tuple[str, ...]]`
  - `ROADMAP_FOLDER: ClassVar[str]`
  - `LINK: ClassVar[Pattern[str]]`
  - `ITEM: ClassVar[Pattern[str]]`
  - `NUMBER: ClassVar[Pattern[str]]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `NON_FUNCTIONAL_FOLDER: ClassVar[str]`
  - `def __init__(self, specs: Path, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def cited(self, text: str) -> List[str]`
  - `def page(self, item: str) -> Optional[Path]`
  - `def missing(self, items: List[str]) -> List[str]`
  - `def problems(self, text: str, folder: Path, specs: bool=True) -> List[str]`
- `hscaffold.module.ticket.opening.opening`: class `TicketOpening(TicketFlow)`
  - `FILE_NAME: ClassVar[str]`
  - `REJECTED_NAME: ClassVar[str]`
  - `TEMP_NAME: ClassVar[str]`
  - `PAGE_TEMPLATE: ClassVar[str]`
  - `PROMPT_FILE: ClassVar[str]`
  - `NONE: ClassVar[str]`
  - `NO_SPECS: ClassVar[str]`
  - `SECTION_LINK: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `def prompt_path(self) -> Path`
  - `def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str`
  - `async def open_ticket(self, ticket_id: str) -> ExitCode`
- `hscaffold.module.ticket.opening.roadmap.roadmap`: class `Roadmap`
  - `PHASES_FOLDER: ClassVar[str]`
  - `GRAPH_FILE: ClassVar[str]`
  - `NEAREST_MAX: ClassVar[int]`
  - `CELL_SPLIT: ClassVar[Pattern[str]]`
  - `TICKET_CELL: ClassVar[Pattern[str]]`
  - `EPIC_ID: ClassVar[Pattern[str]]`
  - `EPIC_TICKETS: ClassVar[Pattern[str]]`
  - `SPRINT_HEADING: ClassVar[Pattern[str]]`
  - `LINK: ClassVar[Pattern[str]]`
  - `ICON: ClassVar[Pattern[str]]`
  - `ID_PARTS: ClassVar[Pattern[str]]`
  - `EPIC_CELLS: ClassVar[int]`
  - `TICKET_CELLS: ClassVar[int]`
  - `def __init__(self, root: Path, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def ids(self) -> List[str]`
  - `def find(self, ticket_id: str) -> RoadmapTicketRow`
- `hscaffold.module.ticket.plan.approval.gate`: class `PlanApprovalGate(TicketFlow)`
  - `APPROVED_EVENT: ClassVar[str]`
  - `DIGEST_MARK: ClassVar[str]`
  - `VOID_EVENT: ClassVar[str]`
  - `NOT_BUILT: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, ticket_id: str) -> None`
  - `def answer(self, ticket_id: str) -> ExitCode`
- `hscaffold.module.ticket.plan.arrangement.arrangement`: class `PlanArrangement`
  - `AGENT_ROLES: ClassVar[Dict[str, AgentRole]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]`
  - `def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]`
- `hscaffold.module.ticket.plan.planning`: class `TicketPlanning(TicketFlow)`
  - `PROMPT_FILE: ClassVar[str]`
  - `ANSWERS_MAX: ClassVar[int]`
  - `WRITTEN_EVENT: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `PLAN_FILE: ClassVar[str]`
  - `NO_PROBLEM: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, ticket_id: str) -> ExitCode`
