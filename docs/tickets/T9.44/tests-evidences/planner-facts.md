# 🧭 Planner facts: T9.44

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `f675b1abe` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.24** (open): `.github/workflows/README.md`, `.github/workflows/package-pypi.yml`, `.github/workflows/release.yml`, `packaging/pypi/index.py`, `pyproject.toml`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/core/http/README.md`, `src/hscaffold/core/http/__init__.py`, `src/hscaffold/core/http/exception/__init__.py`, `src/hscaffold/core/http/exception/http_errors.py`, `src/hscaffold/core/http/exchange/__init__.py`, `src/hscaffold/core/http/exchange/exchange.py`, `src/hscaffold/core/http/exchange/factory/__init__.py`, `src/hscaffold/core/http/exchange/factory/factory.py`, `src/hscaffold/core/http/exchange/filter/__init__.py`, `src/hscaffold/core/http/exchange/filter/filter.py`, `src/hscaffold/extension/adapter/http/client.py`, `src/hscaffold/extension/adapter/http/guard.py`, `src/hscaffold/model/core/http/README.md`, `src/hscaffold/model/core/http/__init__.py`, `src/hscaffold/model/core/http/enums.py`, `src/hscaffold/model/core/http/request/__init__.py`, `src/hscaffold/model/core/http/request/exception/__init__.py`, `src/hscaffold/model/core/http/request/exception/http_request_exceptions.py`, `src/hscaffold/model/core/http/request/request.py`, `src/hscaffold/model/extension/adapter/git/exception/git_host_errors.py`, `src/hscaffold/model/extension/adapter/pm/README.md`, `src/hscaffold/model/extension/adapter/pm/exception/project_tool_errors.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/pipeline/step/step.py`, `src/hscaffold/module/adoption/screen/application/application.py`, `src/hscaffold/module/adoption/screen/link/link.py`, `src/hscaffold/module/adoption/screen/step/step.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/sync/sync.py`, `src/hscaffold/module/board/view/view.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/replay/replay.py`, `src/hscaffold/module/qa/report/run/run.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `src/hscaffold/module/ticket/start/rule/team/team.py`, `tests/core/call/policy/test_file.py`, `tests/core/http/exception/test_http_errors.py`, `tests/core/http/exchange/exchange/stand_in_server.py`, `tests/core/http/exchange/exchange/test_answer.py`, `tests/core/http/exchange/exchange/test_concurrency.py`, `tests/core/http/exchange/exchange/test_failure.py`, `tests/core/http/exchange/exchange/test_secret.py`, `tests/core/http/exchange/factory/test_factory.py`, `tests/extension/adapter/http/sample_client.py`, `tests/extension/adapter/http/scripted_server.py`, `tests/extension/adapter/http/test_client.py`, `tests/extension/adapter/http/test_guard.py`, `tests/model/core/http/request/test_request.py`, `tests/model/core/http/test_enums.py`, `tests/model/extension/adapter/git/exception/test_git_host_errors.py`, `tests/model/extension/adapter/pm/exception/test_project_tool_errors.py`, `tests/module/adoption/screen/application/helpers.py`, `tests/module/adoption/screen/application/test_application.py`, `tests/module/adoption/screen/link/stand_in_site.py`, `tests/module/adoption/screen/link/test_link.py`, `tests/packaging/pypi/index/stand_in_index.py`, `tests/packaging/pypi/index/test_index.py`, `tests/packaging/pypi/test_workflow.py`, `tests/packaging/release/workflow/test_publish.py`, `uv.lock`
- **T9.27** (committed on feature/tickets, not merged): `packaging/README.md`, `packaging/marketplaces/README.md`, `packaging/marketplaces/check.py`, `packaging/pypi/environment.py`, `src/hscaffold/core/README.md`, `src/hscaffold/core/packaging/README.md`, `src/hscaffold/core/packaging/__init__.py`, `src/hscaffold/core/packaging/listing/__init__.py`, `src/hscaffold/core/packaging/listing/factory/__init__.py`, `src/hscaffold/core/packaging/listing/factory/factory.py`, `src/hscaffold/core/packaging/listing/listing.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/runner/doctor/doctor.py`, `src/hscaffold/module/qa/runner/doctor/probe/__init__.py`, `src/hscaffold/module/qa/runner/doctor/probe/factory/__init__.py`, `src/hscaffold/module/qa/runner/doctor/probe/factory/factory.py`, `src/hscaffold/module/qa/runner/doctor/probe/probe.py`, `src/hscaffold/module/telemetry/README.md`, `src/hscaffold/module/telemetry/telemetry.py`, `src/hscaffold/module/telemetry/worker/__init__.py`, `src/hscaffold/module/telemetry/worker/factory/__init__.py`, `src/hscaffold/module/telemetry/worker/factory/factory.py`, `src/hscaffold/module/telemetry/worker/worker.py`, `tests/core/packaging/listing/factory/test_factory.py`, `tests/core/packaging/listing/test_listing.py`, `tests/module/qa/runner/doctor/probe/factory/test_factory.py`, `tests/module/qa/runner/doctor/probe/stand_in_proxy.py`, `tests/module/qa/runner/doctor/probe/test_probe.py`, `tests/module/qa/runner/doctor/test_doctor.py`, `tests/module/telemetry/telemetry/test_worker.py`, `tests/module/telemetry/worker/factory/test_factory.py`, `tests/module/telemetry/worker/test_worker.py`, `tests/packaging/marketplace/test_check.py`, `tests/packaging/pypi/test_environment.py`
- **T9.54** (open): `docs/manual/f05-tickets.md`, `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md`, `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md`, `docs/technical/parity.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/limit/gate.py`, `src/hscaffold/engine/orchestrator/limit/machine/meter.py`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/entry/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/entry/entry.py`, `src/hscaffold/engine/orchestrator/run/progress/exception/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/exception/progress_errors.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/pull.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/source/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/source/source.py`, `src/hscaffold/engine/orchestrator/run/progress/session/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/session/session.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/timeline/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/timeline/timeline.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/factory/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/factory/factory.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/watch.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/event/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/event.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/exception/run_journal_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/machine_reading_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/reading.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/pull_request_line_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/line.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/enums.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/run_status_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/status.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/progress/exception/__init__.py`, `src/hscaffold/module/ticket/progress/exception/ticket_progress_errors.py`, `src/hscaffold/module/ticket/progress/progress.py`, `src/hscaffold/module/ticket/progress/status/__init__.py`, `src/hscaffold/module/ticket/progress/status/status.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/timing/exception/__init__.py`, `src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py`, `src/hscaffold/module/ticket/timing/review/__init__.py`, `src/hscaffold/module/ticket/timing/review/review.py`, `tests/command/ticket/ticket/test_review.py`, `tests/command/ticket/ticket/test_status.py`, `tests/core/terminal/progress/test_report.py`, `tests/e2e/parity/progress/test_report.py`, `tests/engine/orchestrator/limit/machine/test_meter.py`, `tests/engine/orchestrator/limit/test_gate.py`, `tests/engine/orchestrator/run/journal/event/test_event.py`, `tests/engine/orchestrator/run/journal/test_event.py`, `tests/engine/orchestrator/run/progress/entry/test_entry.py`, `tests/engine/orchestrator/run/progress/exception/test_progress_errors.py`, `tests/engine/orchestrator/run/progress/pull/host_stand_in.py`, `tests/engine/orchestrator/run/progress/pull/test_pull.py`, `tests/engine/orchestrator/run/progress/session/test_session.py`, `tests/engine/orchestrator/run/progress/source/journal/helpers.py`, `tests/engine/orchestrator/run/progress/source/journal/test_journal.py`, `tests/engine/orchestrator/run/progress/timeline/probe_stand_in.py`, `tests/engine/orchestrator/run/progress/timeline/test_timeline.py`, `tests/engine/orchestrator/run/progress/watch/factory/test_factory.py`, `tests/engine/orchestrator/run/progress/watch/helpers.py`, `tests/engine/orchestrator/run/progress/watch/pull_stand_in.py`, `tests/engine/orchestrator/run/progress/watch/scripted_source.py`, `tests/engine/orchestrator/run/progress/watch/test_watch.py`, `tests/model/core/config/orchestrator/test_config.py`, `tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py`, `tests/model/engine/orchestrator/run/journal/event/test_enums.py`, `tests/model/engine/orchestrator/run/journal/event/test_event.py`, `tests/model/engine/orchestrator/run/journal/test_journal.py`, `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py`, `tests/model/engine/orchestrator/run/progress/pull/line/test_line.py`, `tests/model/engine/orchestrator/run/progress/run/status/test_enums.py`, `tests/model/engine/orchestrator/run/progress/run/status/test_status.py`, `tests/module/ticket/progress/exception/test_ticket_progress_errors.py`, `tests/module/ticket/progress/status/helpers.py`, `tests/module/ticket/progress/status/test_status.py`, `tests/module/ticket/progress/status/test_volume.py`, `tests/module/ticket/progress/test_moment.py`, `tests/module/ticket/run/run/volume/test_volume.py`, `tests/module/ticket/run/test_journal_event.py`, `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`, `tests/module/ticket/timing/review/test_review.py`
- **T9.56** (open): `docs/technical/parity.md`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/fix/check/__init__.py`, `src/hscaffold/engine/orchestrator/fix/check/check.py`, `src/hscaffold/engine/orchestrator/fix/claim/__init__.py`, `src/hscaffold/engine/orchestrator/fix/claim/claim.py`, `src/hscaffold/engine/orchestrator/fix/drift/__init__.py`, `src/hscaffold/engine/orchestrator/fix/drift/drift.py`, `src/hscaffold/engine/orchestrator/fix/judge/__init__.py`, `src/hscaffold/engine/orchestrator/fix/judge/judge.py`, `src/hscaffold/engine/orchestrator/fix/proof/__init__.py`, `src/hscaffold/engine/orchestrator/fix/proof/proof.py`, `src/hscaffold/engine/orchestrator/fix/target/__init__.py`, `src/hscaffold/engine/orchestrator/fix/target/target.py`, `src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`, `src/hscaffold/model/engine/orchestrator/fix/check/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/check/check.py`, `src/hscaffold/model/engine/orchestrator/fix/check/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/check/exception/claim_check_result_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/claim.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/exception/blocker_claim_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/enums.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/exception/claim_judgement_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/judgement.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/enums.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/exception/claim_proof_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/proof.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/exception/forwarded_change_exceptions.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/forward.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/result/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/result/exception/integration_result_exceptions.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/result/result.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/check/__init__.py`, `src/hscaffold/module/ticket/run/check/check.py`, `src/hscaffold/module/ticket/run/claim/__init__.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/e2e/parity/run/test_fix.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/engine/orchestrator/fix/claim/test_claim.py`, `tests/engine/orchestrator/fix/drift/test_drift.py`, `tests/engine/orchestrator/fix/judge/test_judge.py`, `tests/engine/orchestrator/fix/proof/test_proof.py`, `tests/engine/orchestrator/fix/scripted_check.py`, `tests/engine/orchestrator/fix/target/test_target.py`, `tests/engine/orchestrator/worktree/handoff/test_forward.py`, `tests/model/engine/orchestrator/fix/check/test_check.py`, `tests/model/engine/orchestrator/fix/claim/test_claim.py`, `tests/model/engine/orchestrator/fix/judgement/test_enums.py`, `tests/model/engine/orchestrator/fix/judgement/test_judgement.py`, `tests/model/engine/orchestrator/fix/proof/test_enums.py`, `tests/model/engine/orchestrator/fix/proof/test_proof.py`, `tests/model/engine/orchestrator/worktree/integration/forward/test_forward.py`, `tests/model/engine/orchestrator/worktree/integration/result/test_result.py`, `tests/module/ticket/review/fix/test_claim.py`, `tests/module/ticket/run/check/test_check.py`, `tests/module/ticket/run/claim/scripted_check.py`, `tests/module/ticket/run/claim/test_claim.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`, `tests/module/ticket/run/integration/test_forward.py`, `tests/module/ticket/run/integration/test_integration.py`, `tests/module/ticket/run/integration/test_reading.py`, `tests/module/ticket/run/wave/test_claim.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/parity.md` | T9.54, T9.56 |
| `packaging/README.md` | T9.27 |
| `pyproject.toml` | T9.24 |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | T9.54 |
| `src/hscaffold/core/README.md` | T9.27 |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | T9.54 |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | T9.24 |

The other 16 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/conf/app.yaml, src/hscaffold/conf/templates/adapter/ai/claude/agents, src/hscaffold/conf/templates/adapter/ai/claude/skills, src/hscaffold/conf/templates/adapter/ai/codex/agents, src/hscaffold/conf/templates/adapter/ai/codex/skills, src/hscaffold/conf/templates/adapter/ai/cursor/agents, src/hscaffold/conf/templates/adapter/ai/cursor/skills, src/hscaffold/conf/templates/adapter/ai/gemini/agents, src/hscaffold/conf/templates/adapter/ai/gemini/skills, src/hscaffold/conf/templates/agent, src/hscaffold/engine/managed/override, src/hscaffold/extension/adapter/ai/antigravity/antigravity.py, src/hscaffold/extension/adapter/ai/claude/claude.py, src/hscaffold/extension/adapter/ai/codex/codex.py, src/hscaffold/extension/adapter/ai/cursor/cursor.py, src/hscaffold/extension/adapter/ai/gemini/gemini.py, src/hscaffold/extension/adapter/ai/opencode/opencode.py, src/hscaffold/module/lifecycle/upgrade/render, tests/contract/ai/pack). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/contract/ai/pack` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.38

Commits on `origin/develop`: `ee0affae9` T9.38: Team-owned files and name clashes at adoption.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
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
- `hscaffold.engine.managed.drift.folder.folder`: class `ToolFolder`
  - `UNMANAGED_DETAIL: ClassVar[str]`
  - `WAYS_OUT: ClassVar[str]`
  - `def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger]=None) -> None`
  - `def fix(self, path: str) -> str`
  - `def unmanaged(self) -> List[str]`
  - `def report(self) -> DriftReport`
- `hscaffold.engine.managed.drift.owned.owned`: class `OwnedFileReview`
  - `RECORD_QUESTION: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, scan: Optional[SafetyScan]=None, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]`
  - `def findings(self, manifest: Manifest) -> List[SafetyScanFinding]`
  - `def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest`
  - `def review(self, manifest: Manifest) -> Manifest`
- `hscaffold.engine.managed.file.manifest.manifest`: class `ManifestFile`
  - `FOLDER_NAME: ClassVar[str]`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def location(self, scope_root: Path) -> Path`
  - `def read(self, scope_root: Path) -> Optional[Manifest]`
  - `def parse(self, path: Path) -> Manifest`
  - `def to_model(self, data: JsonValue) -> Manifest`
  - `def to_json(self, manifest: Manifest) -> str`
  - `def save(self, manifest: Manifest, path: Path) -> bool`
- `hscaffold.engine.managed.generation.generation`: class `Generation`
  - `ROOT: ClassVar[str]`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan]=None, key_files: Optional[KeyManagedFile]=None, mcp_check: Optional[McpServerCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.engine.managed.override.override`: class `OverrideFolder`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `HEADER_TEXT: ClassVar[str]`
  - `THREE_WAY_TEXT: ClassVar[str]`
  - `JSON_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `YAML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `TOML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `STYLES_SECTION: ClassVar[str]`
  - `TEAM_OWNED_CAUSE: ClassVar[str]`
  - `TEAM_OWNED_ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, folder: Optional[str]=None, comment_styles: Optional[Mapping[str, CommentStyle]]=None, app_config: Optional[AppConfigFile]=None, team_owned: Optional[Iterable[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def target_format(self, path: str) -> OverrideFormat`
  - `def header(self, path: str) -> str`
  - `def three_way_header(self, path: str) -> str`
  - `def parse(self, path: str, text: str) -> Override`
  - `def merge_override(self, generated: str, override: Override) -> str`
  - `def targets(self) -> List[str]`
  - `def read(self, target: str) -> Optional[Override]`
  - `def refused(self) -> List[str]`
  - `def orphans(self, generated: Iterable[str]) -> List[str]`
  - `def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport`
- `hscaffold.model.engine.managed.manifest.entry.entry`: class `ManifestEntry(ManagedFile)`
  - `HASH_PATTERN: ClassVar[str]`
  - `TEAM_TOOL: ClassVar[str]`
  - `TEAM_TEMPLATE: ClassVar[str]`
  - `hash: str`
  - `owner: ManifestOwner`
  - `keys: Optional[List[ManagedKey]]`
  - `@property def is_team_owned(self) -> bool`
- `hscaffold.model.engine.managed.manifest.entry.enums`: class `ManifestOwner(StrEnum)`
- `hscaffold.model.engine.managed.manifest.entry.exception`: re-exports `SEInvalidManifestEntryException`, `SEManifestEntryInvalidHash`, `SEManifestEntryInvalidKeys`, `SEManifestEntryInvalidOwner`, `SEManifestEntryInvalidTeamEntry`
- `hscaffold.model.engine.managed.manifest.entry.exception.manifest_entry_exceptions`: class `SEInvalidManifestEntryException(SEInvalidManagedFileException)`; class `SEManifestEntryInvalidHash(SEInvalidManifestEntryException)`; class `SEManifestEntryInvalidKeys(SEInvalidManifestEntryException)`; class `SEManifestEntryInvalidOwner(SEInvalidManifestEntryException)`; class `SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException)`
- `hscaffold.model.engine.managed.manifest.manifest`: class `Manifest(BaseModel)`
  - `SUPPORTED_VERSIONS: ClassVar[Tuple[int, ...]]`
  - `CURRENT_VERSION: ClassVar[int]`
  - `manifest_version: int`
  - `engine_version: str`
  - `scope: AiToolScope`
  - `root: str`
  - `files: List[ManifestEntry]`
  - `@property def engine_files(self) -> List[ManifestEntry]`
  - `@property def team_files(self) -> List[ManifestEntry]`
  - `def entry(self, path: str) -> Optional[ManifestEntry]`
  - `def is_managed(self, path: str) -> bool`
  - `def is_team_owned(self, path: str) -> bool`
- `hscaffold.model.module.adoption.report.exception`: re-exports `SEAdoptionReportHoldsSecret`, `SEAdoptionReportInvalidBackups`, `SEAdoptionReportInvalidClashes`, `SEAdoptionReportInvalidCounts`, `SEAdoptionReportInvalidDoctor`, `SEAdoptionReportInvalidFailure`, `SEAdoptionReportInvalidFinishedAt`, `SEAdoptionReportInvalidInstalled`, `SEAdoptionReportInvalidNotRead`, `SEAdoptionReportInvalidOutcome`, `SEAdoptionReportInvalidProjectRoot`, `SEAdoptionReportInvalidRules`, `SEAdoptionReportInvalidRunId`, `SEAdoptionReportInvalidScan`, `SEAdoptionReportInvalidStartedAt`, `SEAdoptionReportInvalidTeamOwned`, `SEAdoptionReportInvalidToolVersion`, `SEAdoptionReportInvalidUnenforced`, `SEInvalidAdoptionReportException`
- `hscaffold.model.module.adoption.report.exception.adoption_report_exceptions`: class `SEInvalidAdoptionReportException(SEInvalidModelException)`; class `SEAdoptionReportHoldsSecret(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidBackups(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidClashes(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidCounts(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidDoctor(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidFailure(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidFinishedAt(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidInstalled(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidNotRead(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidOutcome(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidProjectRoot(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidRules(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidRunId(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidScan(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidStartedAt(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidTeamOwned(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidToolVersion(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidUnenforced(SEInvalidAdoptionReportException)`
- `hscaffold.model.module.adoption.report.report`: class `AdoptionReport(BaseModel)`
  - `RUN_ID_PATTERN: ClassVar[str]`
  - `run_id: str`
  - `started_at: datetime`
  - `finished_at: datetime`
  - `project_root: str`
  - `tool_version: str`
  - `outcome: ReportOutcome`
  - `scan: ReportScan`
  - `rules: List[ExtractedRule]`
  - `counts: ReportCount`
  - `unenforced: List[str]`
  - `not_read: List[ScanGap]`
  - `backups: List[ReportBackup]`
  - `installed: List[str]`
  - `doctor: Optional[ReportDoctor]`
  - `failure: Optional[str]`
  - `clashes: List[NameClash]`
  - `team_owned: List[str]`
  - `@property def is_empty(self) -> bool`
- `hscaffold.model.module.lifecycle.change.enums`: class `ChangeKind(StrEnum)`
- `hscaffold.model.module.lifecycle.own.clash.clash`: class `NameClash(BaseModel)`
  - `PATH_PATTERN: ClassVar[str]`
  - `path: str`
  - `renamed_to: str`
  - `choice: ClashChoice`
  - `hidden_command: Optional[str]`
- `hscaffold.model.module.lifecycle.own.clash.enums`: class `ClashChoice(StrEnum)`
- `hscaffold.model.module.lifecycle.own.clash.exception`: re-exports `SEInvalidNameClashException`, `SENameClashInvalidChoice`, `SENameClashInvalidHiddenCommand`, `SENameClashInvalidPath`, `SENameClashInvalidRenamedTo`, `SENameClashSamePath`
- `hscaffold.model.module.lifecycle.own.clash.exception.name_clash_exceptions`: class `SEInvalidNameClashException(SEInvalidModelException)`; class `SENameClashInvalidChoice(SEInvalidNameClashException)`; class `SENameClashInvalidHiddenCommand(SEInvalidNameClashException)`; class `SENameClashInvalidPath(SEInvalidNameClashException)`; class `SENameClashInvalidRenamedTo(SEInvalidNameClashException)`; class `SENameClashSamePath(SEInvalidNameClashException)`
- `hscaffold.model.module.lifecycle.preview.preview`: class `ChangePreview(BaseModel)`
  - `scope: AiToolScope`
  - `manifest: str`
  - `engine_from: Optional[str]`
  - `engine_to: Optional[str]`
  - `changes: List[FileChange]`
  - `overrides_kept: int`
  - `@property def pending(self) -> List[FileChange]`
  - `@property def drifted(self) -> List[FileChange]`
  - `@property def kept(self) -> List[FileChange]`
  - `@property def orphans(self) -> List[FileChange]`
  - `@property def unchanged_count(self) -> int`
  - `@property def is_up_to_date(self) -> bool`
- `hscaffold.module.adoption.install.install`: class `AdoptionInstall`
  - `COMMAND: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `AGENT_VARIABLE: ClassVar[str]`
  - `NEW_REASON: ClassVar[str]`
  - `REPLACED_REASON: ClassVar[str]`
  - `RULE_TOOL: ClassVar[str]`
  - `CLASH_REASON: ClassVar[str]`
  - `RETIRE_LINE: ClassVar[str]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, options: AdoptOptions, engine_version: str, home: Optional[Path]=None, doctor: Optional[Doctor]=None, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def run_id(self, moment: datetime) -> str`
  - `def render(self, config: HarnessConfig) -> List[Tuple[ManagedFile, bytes]]`
  - `def preview(self, files: Sequence[Tuple[ManagedFile, bytes]], config_text: str, backup: InstallBackup) -> ChangePreview`
  - `async def install(self) -> ExitCode`
- … 189 more line(s) left out: read the files above.

### T9.39

Commits on `origin/develop`: `9b01d92d6` T9.39: MCP and settings files merged key by key, TOML included, and MCP servers checked.

- `hscaffold.engine.managed.drift.drift`: class `DriftCheck(TerminalView[DriftReport])`
  - `NO_DRIFT: ClassVar[str]`
  - `REASONS: ClassVar[Dict[DriftState, str]]`
  - `FIXES: ClassVar[Dict[DriftState, str]]`
  - `def __init__(self, root: Path, expected: Mapping[str, str], console: Optional[TerminalConsole]=None, text_file: Optional[TextFile]=None, keys: Optional[Mapping[str, Sequence[ManagedKey]]]=None, key_files: Optional[KeyManagedFile]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self) -> DriftReport`
  - `def display(self, report: DriftReport) -> None`
- `hscaffold.engine.managed.exception`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEGenerationPackClash`, `SEGenerationPackFolderClash`, `SEGenerationPackOutsideFolders`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SESettingsFileError`, `SESettingsFileUnparsable`, `SESettingsFileUnreadable`, `SESettingsFileUnsupported`, `SESettingsFileUnwritable`, `SESettingsSpecUnreadable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`
- `hscaffold.engine.managed.exception.settings_file_errors`: class `SESettingsFileError(SEError)`; class `SESettingsFileUnparsable(SESettingsFileError)`; class `SESettingsFileUnreadable(SESettingsFileError)`; class `SESettingsFileUnwritable(SESettingsFileError)`; class `SESettingsFileUnsupported(SESettingsFileError)`; class `SESettingsSpecUnreadable(SESettingsFileError)`
- `hscaffold.engine.managed.file.key.key`: class `KeyManagedFile`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, json_file: Optional[SettingsFile]=None, toml_file: Optional[TomlSettingsFile]=None, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def specs(self) -> List[SettingsSpec]`
  - `def spec(self, path: str) -> Optional[SettingsSpec]`
  - `def handler(self, path: str) -> SettingsFile`
  - `def part(self, path: str, content: bytes) -> SettingsPart`
  - `def keys(self, part: SettingsPart) -> List[ManagedKey]`
  - `def digest(self, part: SettingsPart) -> str`
  - `def write(self, root: Path, part: SettingsPart) -> bool`
  - `def drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport`
  - `def uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool`
- `hscaffold.engine.managed.file.settings.settings`: class `SettingsFile`
  - `INDENT: ClassVar[int]`
  - `def __init__(self, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]`
  - `def to_text(self, data: Dict[str, JsonValue]) -> str`
  - `def digest(self, harness: Dict[str, JsonValue]) -> str`
  - `def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool`
  - `def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool`
  - `def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport`
  - `def parse(self, path: str, text: str) -> SettingsPart`
  - `def managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]`
  - `def changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]`
  - `def key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport`
  - `def remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool`
- `hscaffold.engine.managed.file.toml.toml`: class `TomlSettingsFile(SettingsFile)`
  - `def __init__(self, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def to_text(self, data: Dict[str, JsonValue]) -> str`
- `hscaffold.engine.managed.generation.generation`: class `Generation`
  - `ROOT: ClassVar[str]`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan]=None, key_files: Optional[KeyManagedFile]=None, mcp_check: Optional[McpServerCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.engine.managed.generation.scan.mcp.answer.answer`: class `McpAnswerFile`
  - `FOLDER_NAME: ClassVar[str]`
  - `FILE_NAME: ClassVar[str]`
  - `KEY: ClassVar[str]`
  - `def __init__(self, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def location(self, root: Path) -> Path`
  - `def read(self, root: Path) -> List[McpAnswerRecord]`
  - `def save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None`
  - `def answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]`
- `hscaffold.engine.managed.generation.scan.mcp.exception`: re-exports `SEMcpAnswerFileUnreadable`, `SEMcpAnswerFileUnwritable`, `SEMcpServerCredentialRefused`, `SEMcpServerError`, `SEMcpServerFileUnparsable`
- `hscaffold.engine.managed.generation.scan.mcp.exception.mcp_server_errors`: class `SEMcpServerError(SEError)`; class `SEMcpAnswerFileUnreadable(SEMcpServerError)`; class `SEMcpAnswerFileUnwritable(SEMcpServerError)`; class `SEMcpServerCredentialRefused(SEMcpServerError)`; class `SEMcpServerFileUnparsable(SEMcpServerError)`
- `hscaffold.engine.managed.generation.scan.mcp.mcp`: class `McpServerCheck(TerminalView[McpServer])`
  - `SECTION: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `CONFIRM: ClassVar[str]`
  - `LABELS: ClassVar[Dict[McpAnswer, str]]`
  - `BOOLEAN_OPTIONS: ClassVar[Tuple[str, ...]]`
  - `PACKAGE_OPTIONS: ClassVar[Tuple[str, ...]]`
  - `EXACT_VERSION: ClassVar[str]`
  - `VERSION_SUFFIX: ClassVar[str]`
  - `def __init__(self, console: Optional[TerminalConsole]=None, scan: Optional[SafetyScan]=None, key_files: Optional[KeyManagedFile]=None, answers: Optional[McpAnswerFile]=None, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]`
  - `def check(self, server: McpServer) -> List[McpFinding]`
  - `def digest(self, server: McpServer) -> str`
  - `def tool_list(self, server: McpServer) -> McpToolList`
  - `def display(self, server: McpServer) -> None`
  - `def review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]`
  - `def review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]`
- `hscaffold.engine.managed.override.override`: class `OverrideFolder`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `HEADER_TEXT: ClassVar[str]`
  - `THREE_WAY_TEXT: ClassVar[str]`
  - `JSON_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `YAML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `TOML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `STYLES_SECTION: ClassVar[str]`
  - `TEAM_OWNED_CAUSE: ClassVar[str]`
  - `TEAM_OWNED_ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, folder: Optional[str]=None, comment_styles: Optional[Mapping[str, CommentStyle]]=None, app_config: Optional[AppConfigFile]=None, team_owned: Optional[Iterable[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def target_format(self, path: str) -> OverrideFormat`
  - `def header(self, path: str) -> str`
  - `def three_way_header(self, path: str) -> str`
  - `def parse(self, path: str, text: str) -> Override`
  - `def merge_override(self, generated: str, override: Override) -> str`
  - `def targets(self) -> List[str]`
  - `def read(self, target: str) -> Optional[Override]`
  - `def refused(self) -> List[str]`
  - `def orphans(self, generated: Iterable[str]) -> List[str]`
  - `def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport`
- `hscaffold.extension.adapter.ai.antigravity.antigravity`: class `AntigravityAdapter(AiToolAdapter[AntigravityOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `RULES_INDEX_NAME: ClassVar[str]`
  - `USER_SETTINGS_PATH: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `PROJECT_PREFIX: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `FORMAT_OPTIONS: ClassVar[Tuple[str, str]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `CI_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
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
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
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
- … 226 more line(s) left out: read the files above.
