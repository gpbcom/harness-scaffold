# 🧭 Planner facts: T9.52

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `802d17e6a` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.28** (open): `AGENT.md`, `packaging/marketplaces/README.md`, `packaging/marketplaces/plugin.py`, `packaging/marketplaces/wheel.py`, `src/hscaffold/core/file/lock/lock.py`, `src/hscaffold/core/packaging/README.md`, `src/hscaffold/core/packaging/download/__init__.py`, `src/hscaffold/core/packaging/download/download.py`, `src/hscaffold/core/packaging/download/factory/__init__.py`, `src/hscaffold/core/packaging/download/factory/factory.py`, `src/hscaffold/core/packaging/listing/listing.py`, `src/hscaffold/core/packaging/process/__init__.py`, `src/hscaffold/core/packaging/process/factory/__init__.py`, `src/hscaffold/core/packaging/process/factory/factory.py`, `src/hscaffold/core/packaging/process/process.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/release/publish/index/folder/folder.py`, `src/hscaffold/module/board/release/release.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/assignee/assignee.py`, `src/hscaffold/module/ticket/finish/finish.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `src/hscaffold/module/ticket/progress/status/status.py`, `tests/convention/README.md`, `tests/convention/base/rule.py`, `tests/convention/catalog/form.py`, `tests/convention/catalog/rule.py`, `tests/convention/catalog/rule_catalog.py`, `tests/convention/fixtures/agent-run-path/request/src/hscaffold/core/pkg/asker.py.txt`, `tests/convention/fixtures/agent-run-path/request/src/hscaffold/engine/orchestrator/run/request.py.txt`, `tests/convention/fixtures/agent-run-path/run-factory/src/hscaffold/engine/orchestrator/run/call.py.txt`, `tests/convention/fixtures/agent-run-path/run-factory/src/hscaffold/module/pkg/drafter.py.txt`, `tests/convention/fixtures/agent-run-path/run/src/hscaffold/extension/pkg/runner.py.txt`, `tests/convention/fixtures/agent-run-path/run/src/hscaffold/module/pkg/status.py.txt`, `tests/convention/fixtures/agent-run-path/tier-constant/src/hscaffold/extension/pkg/adapter.py.txt`, `tests/convention/fixtures/agent-run-path/tier-constant/src/hscaffold/module/pkg/drafter.py.txt`, `tests/convention/fixtures/agent-run-path/tier/src/hscaffold/extension/adapter/ai/tool.py.txt`, `tests/convention/fixtures/agent-run-path/tier/src/hscaffold/module/pkg/drafter.py.txt`, `tests/convention/fixtures/agent-run-path/tool/src/hscaffold/module/pkg/drafter.py.txt`, `tests/convention/fixtures/agent-run-path/tool/src/hscaffold/module/pkg/request.py.txt`, `tests/convention/fixtures/async-sleep/imported-sleep/packaging/release/waiter.py.txt`, `tests/convention/fixtures/async-sleep/time-sleep/src/hscaffold/pkg/poller.py.txt`, `tests/convention/fixtures/async-sleep/time-sleep/src/hscaffold/pkg/waiter.py.txt`, `tests/convention/fixtures/process-runnable/create-connection/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/http-connection/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/https-connection/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/httpx-async-client/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/httpx-client/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/open-connection/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/packaging-process/packaging/release/tool.py.txt`, `tests/convention/fixtures/process-runnable/process-pool/src/hscaffold/pkg/pool.py.txt`, `tests/convention/fixtures/process-runnable/run-in-executor/src/hscaffold/pkg/loop.py.txt`, `tests/convention/fixtures/process-runnable/socket/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/src/hscaffold/pkg/probe.py.txt`, `tests/convention/fixtures/process-runnable/start-server/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/fixtures/process-runnable/subprocess/src/hscaffold/pkg/probe.py.txt`, `tests/convention/fixtures/process-runnable/thread-pool/src/hscaffold/pkg/telemetry.py.txt`, `tests/convention/fixtures/process-runnable/thread/src/hscaffold/module/telemetry/worker/worker.py.txt`, `tests/convention/fixtures/process-runnable/thread/src/hscaffold/pkg/background.py.txt`, `tests/convention/fixtures/process-runnable/to-thread/src/hscaffold/pkg/exchange.py.txt`, `tests/convention/fixtures/process-runnable/urlopen/src/hscaffold/pkg/exchange.py.txt`, `tests/convention/fixtures/process-runnable/urlopen/src/hscaffold/pkg/fetch.py.txt`, `tests/convention/helpers.py`, `tests/convention/scanner/agent/run_path.py`, `tests/convention/scanner/call/target.py`, `tests/convention/scanner/call/test_target.py`, `tests/convention/scanner/coroutine/sleep.py`, `tests/convention/scanner/lifecycle/process.py`, `tests/convention/test_broken_fixtures.py`, `tests/core/file/lock/test_lock.py`, `tests/core/packaging/download/factory/test_factory.py`, `tests/core/packaging/download/test_download.py`, `tests/core/packaging/process/factory/test_factory.py`, `tests/core/packaging/process/test_process.py`, `tests/core/runnable/executor/stand_in_executor.py`, `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py`, `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`, `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`, `tests/module/board/release/publish/index/folder/test_folder.py`, `tests/module/board/release/release/test_plain.py`, `tests/module/ticket/assignee/assignee/test_claim.py`, `tests/module/ticket/assignee/assignee/test_other.py`, `tests/module/ticket/progress/status/test_status.py`, `tests/packaging/marketplace/test_build.py`, `tests/packaging/marketplace/wheel/conftest.py`, `tests/packaging/marketplace/wheel/test_wheel.py`
- **T9.33** (open): `src/hscaffold/command/board/babysit/babysit.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/watch/answer/__init__.py`, `src/hscaffold/model/module/board/watch/answer/answer.py`, `src/hscaffold/model/module/board/watch/answer/exception/__init__.py`, `src/hscaffold/model/module/board/watch/answer/exception/gate_answer_exceptions.py`, `src/hscaffold/model/module/board/watch/diff/__init__.py`, `src/hscaffold/model/module/board/watch/diff/diff.py`, `src/hscaffold/model/module/board/watch/diff/exception/__init__.py`, `src/hscaffold/model/module/board/watch/diff/exception/fix_diff_exceptions.py`, `src/hscaffold/model/module/board/watch/enums.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/babysit/__init__.py`, `src/hscaffold/module/board/babysit/answer/__init__.py`, `src/hscaffold/module/board/babysit/answer/answer.py`, `src/hscaffold/module/board/babysit/approval/__init__.py`, `src/hscaffold/module/board/babysit/approval/approval.py`, `src/hscaffold/module/board/babysit/babysit.py`, `src/hscaffold/module/board/babysit/bound/__init__.py`, `src/hscaffold/module/board/babysit/bound/bound.py`, `src/hscaffold/module/board/babysit/build/__init__.py`, `src/hscaffold/module/board/babysit/build/build.py`, `src/hscaffold/module/board/babysit/clean/__init__.py`, `src/hscaffold/module/board/babysit/clean/clean.py`, `src/hscaffold/module/board/babysit/exception/__init__.py`, `src/hscaffold/module/board/babysit/exception/babysit_errors.py`, `src/hscaffold/module/board/babysit/gate/__init__.py`, `src/hscaffold/module/board/babysit/gate/gate.py`, `src/hscaffold/module/board/babysit/notice/__init__.py`, `src/hscaffold/module/board/babysit/notice/notice.py`, `src/hscaffold/module/board/babysit/plan/__init__.py`, `src/hscaffold/module/board/babysit/plan/plan.py`, `src/hscaffold/module/board/babysit/plan/writer/__init__.py`, `src/hscaffold/module/board/babysit/plan/writer/writer.py`, `src/hscaffold/module/board/babysit/push/__init__.py`, `src/hscaffold/module/board/babysit/push/push.py`, `src/hscaffold/module/board/babysit/qa/__init__.py`, `src/hscaffold/module/board/babysit/qa/fleet/__init__.py`, `src/hscaffold/module/board/babysit/qa/fleet/fleet.py`, `src/hscaffold/module/board/babysit/qa/qa.py`, `src/hscaffold/module/board/babysit/round/__init__.py`, `src/hscaffold/module/board/babysit/round/round.py`, `tests/command/board/babysit/test_babysit.py`, `tests/e2e/README.md`, `tests/e2e/board/babysit/conftest.py`, `tests/e2e/board/babysit/fake/agent.py`, `tests/e2e/board/babysit/fake/host.py`, `tests/e2e/board/babysit/fake/lookup.py`, `tests/e2e/board/babysit/fake/push.py`, `tests/e2e/board/babysit/fake/qa.py`, `tests/e2e/board/babysit/helpers.py`, `tests/e2e/board/babysit/test_gate.py`, `tests/e2e/board/babysit/test_push.py`, `tests/e2e/board/babysit/test_safety.py`, `tests/e2e/board/babysit/test_stop.py`, `tests/model/module/board/watch/answer/test_answer.py`, `tests/model/module/board/watch/diff/test_diff.py`, `tests/model/module/board/watch/test_enums.py`, `tests/module/board/babysit/answer/stand_in_host.py`, `tests/module/board/babysit/answer/test_answer.py`, `tests/module/board/babysit/approval/test_approval.py`, `tests/module/board/babysit/babysit/test_babysit.py`, `tests/module/board/babysit/bound/test_bound.py`, `tests/module/board/babysit/build/test_build.py`, `tests/module/board/babysit/clean/test_clean.py`, `tests/module/board/babysit/exception/test_babysit_errors.py`, `tests/module/board/babysit/gate/test_gate.py`, `tests/module/board/babysit/notice/recording_sink.py`, `tests/module/board/babysit/notice/test_notice.py`, `tests/module/board/babysit/plan/stand_in_host.py`, `tests/module/board/babysit/plan/test_plan.py`, `tests/module/board/babysit/plan/writer/test_writer.py`, `tests/module/board/babysit/push/recording_push.py`, `tests/module/board/babysit/push/stand_in_host.py`, `tests/module/board/babysit/push/test_push.py`, `tests/module/board/babysit/qa/fleet/test_fleet.py`, `tests/module/board/babysit/round/round/conftest.py`, `tests/module/board/babysit/round/round/fake/approval.py`, `tests/module/board/babysit/round/round/fake/build.py`, `tests/module/board/babysit/round/round/fake/clean/recorder.py`, `tests/module/board/babysit/round/round/fake/gates.py`, `tests/module/board/babysit/round/round/fake/push.py`, `tests/module/board/babysit/round/round/fake/qa.py`, `tests/module/board/babysit/round/round/helpers.py`, `tests/module/board/babysit/round/round/test_build.py`, `tests/module/board/babysit/round/round/test_plan.py`, `tests/module/board/babysit/round/round/test_push.py`, `tests/module/board/babysit/round/round/test_stop.py`
- **T9.37** (open): `docs/manual/f06-board-gitflow-and-release.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/board/board.py`, `src/hscaffold/command/board/schedule/__init__.py`, `src/hscaffold/command/board/schedule/schedule.py`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/adapter/ai/command/board-babysit.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-schedule.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-watch.md`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/model/core/skill/README.md`, `src/hscaffold/model/core/skill/command/command.py`, `src/hscaffold/model/core/skill/command/exception/__init__.py`, `src/hscaffold/model/core/skill/command/exception/harness_command_exceptions.py`, `src/hscaffold/model/extension/adapter/ai/desktop/desktop.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/schedule/__init__.py`, `src/hscaffold/model/module/board/schedule/catalog/__init__.py`, `src/hscaffold/model/module/board/schedule/catalog/catalog.py`, `src/hscaffold/model/module/board/schedule/catalog/exception/__init__.py`, `src/hscaffold/model/module/board/schedule/catalog/exception/board_schedule_catalog_exceptions.py`, `src/hscaffold/model/module/board/schedule/guide/__init__.py`, `src/hscaffold/model/module/board/schedule/guide/exception/__init__.py`, `src/hscaffold/model/module/board/schedule/guide/exception/schedule_guide_exceptions.py`, `src/hscaffold/model/module/board/schedule/guide/guide.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/schedule/__init__.py`, `src/hscaffold/module/board/schedule/catalog/__init__.py`, `src/hscaffold/module/board/schedule/catalog/catalog.py`, `src/hscaffold/module/board/schedule/exception/__init__.py`, `src/hscaffold/module/board/schedule/exception/schedule_errors.py`, `src/hscaffold/module/board/schedule/mark/__init__.py`, `src/hscaffold/module/board/schedule/mark/mark.py`, `src/hscaffold/module/board/schedule/schedule.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/hook/git/git.py`, `src/hscaffold/module/rule/hook/guard/git/git.py`, `src/hscaffold/module/rule/hook/guard/reserved/__init__.py`, `src/hscaffold/module/rule/hook/guard/reserved/reserved.py`, `tests/command/board/schedule/test_schedule.py`, `tests/command/board/schedule/test_untouched.py`, `tests/command/board/test_board.py`, `tests/command/hscaffold/test_mark.py`, `tests/contract/README.md`, `tests/contract/ai/common/test_md.py`, `tests/contract/ai/common/test_upgrade.py`, `tests/contract/ai/opencode/test_scopes.py`, `tests/contract/ai/pack/neutral/test_skill.py`, `tests/contract/ai/skill/run/test_confirmation.py`, `tests/contract/ai/skill/run/test_missing.py`, `tests/contract/ai/skill/run/test_run.py`, `tests/contract/ai/skill/test_form.py`, `tests/contract/ai/skill/test_generation.py`, `tests/contract/ai/skill/test_lack.py`, `tests/core/skill/catalog/test_catalog.py`, `tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py`, `tests/extension/adapter/ai/codex/desktop/test_desktop.py`, `tests/extension/adapter/ai/tool/command/test_scheduler.py`, `tests/extension/adapter/ai/tool/command/test_template.py`, `tests/model/core/skill/command/test_command.py`, `tests/model/extension/adapter/ai/desktop/test_desktop.py`, `tests/model/module/board/schedule/catalog/test_catalog.py`, `tests/model/module/board/schedule/guide/test_guide.py`, `tests/module/board/schedule/catalog/test_catalog.py`, `tests/module/board/schedule/exception/test_schedule_errors.py`, `tests/module/board/schedule/mark/test_mark.py`, `tests/module/board/schedule/mark/test_refusal.py`, `tests/module/board/schedule/schedule/helpers.py`, `tests/module/board/schedule/schedule/test_cloud.py`, `tests/module/board/schedule/schedule/test_guide.py`, `tests/module/rule/hook/git/test_bypass.py`, `tests/module/rule/hook/guard/git/test_scheduled.py`, `tests/module/rule/hook/guard/reserved/test_reserved.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `AGENT.md` | T9.28 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | T9.37 |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | T9.37 |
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

The other 18 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/lifecycle/override.py, src/hscaffold/module/lifecycle/override, tests/module/lifecycle/override). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.49

Commits on `origin/develop`: `802d17e6a` T9.49: A personal level for the method, on one's own tickets.

- `hscaffold.core.config.people.settings.settings`: class `PersonalSettingsFile`
  - `def __init__(self, home: Optional[Path]=None, environment: Optional[Mapping[str, str]]=None, platform: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def path(self) -> Path`
  - `def read(self) -> PersonalSettings`
  - `def record_me(self, person_id: str) -> bool`
- `hscaffold.engine.orchestrator.run.agent.request`: class `AgentRunRequestBuilder`
  - `SECTION: ClassVar[str]`
  - `READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `TURN_LIMIT_LINE: ClassVar[str]`
  - `TIME_LIMIT_LINE: ClassVar[str]`
  - `PERSONAL_BRIEF_HEADING: ClassVar[str]`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def kind_catalog(self) -> AgentKindCatalog`
  - `def tier_for(self, kind: AgentKind) -> AgentTier`
  - `def tools_for(self, kind: AgentKind) -> List[AgentTool]`
  - `def timeout_for(self, kind: AgentKind) -> int`
  - `def read_only_kinds(self) -> List[AgentKind]`
  - `def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int]=None) -> str`
  - `def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]`
  - `def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None`
  - `def brief_for(self, kind: AgentKind) -> Optional[str]`
  - `def personal(self, prompt: str, kind: AgentKind) -> str`
  - `def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int]=None) -> AgentRequest`
- `hscaffold.model.core.config.personal.exception`: re-exports `SEInvalidPersonalSettingsException`, `SEPersonalSettingsInvalidMethod`, `SEPersonalSettingsInvalidTeam`
- `hscaffold.model.core.config.personal.exception.personal_settings_exceptions`: class `SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException)`; class `SEPersonalSettingsInvalidMethod(SEInvalidPersonalSettingsException)`; class `SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException)`
- `hscaffold.model.core.config.personal.method.exception`: re-exports `SEInvalidPersonalMethodException`, `SEPersonalMethodInvalidOverridesDir`, `SEPersonalMethodInvalidRules`, `SEPersonalMethodInvalidWorkflow`
- `hscaffold.model.core.config.personal.method.exception.personal_method_exceptions`: class `SEInvalidPersonalMethodException(SEInvalidHarnessConfigException)`; class `SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException)`; class `SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException)`; class `SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException)`
- `hscaffold.model.core.config.personal.method.method`: class `PersonalMethod(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `RULE_SUFFIX: ClassVar[str]`
  - `HOME_MARK: ClassVar[str]`
  - `workflow: Optional[str]`
  - `overrides_dir: Optional[str]`
  - `rules: List[str]`
  - `@property def empty(self) -> bool`
- `hscaffold.model.core.config.personal.settings`: class `PersonalSettings(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `team: PersonalTeam`
  - `method: PersonalMethod`
  - `def serialize_settings(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`
- `hscaffold.model.core.config.personal.variant.brief.brief`: class `VariantBrief(BaseModel)`
  - `kind: AgentKind`
  - `text: str`
- `hscaffold.model.core.config.personal.variant.brief.exception`: re-exports `SEInvalidVariantBriefException`, `SEVariantBriefInvalidKind`, `SEVariantBriefInvalidText`
- `hscaffold.model.core.config.personal.variant.brief.exception.variant_brief_exceptions`: class `SEInvalidVariantBriefException(SEInvalidModelException)`; class `SEVariantBriefInvalidKind(SEInvalidVariantBriefException)`; class `SEVariantBriefInvalidText(SEInvalidVariantBriefException)`
- `hscaffold.model.core.config.personal.variant.enums`: class `VariantPartKind(StrEnum)`
- `hscaffold.model.core.config.personal.variant.exception`: re-exports `SEInvalidPersonalVariantException`, `SEPersonalVariantInvalidBriefs`, `SEPersonalVariantInvalidPack`, `SEPersonalVariantInvalidParts`
- `hscaffold.model.core.config.personal.variant.exception.personal_variant_exceptions`: class `SEInvalidPersonalVariantException(SEInvalidModelException)`; class `SEPersonalVariantInvalidBriefs(SEInvalidPersonalVariantException)`; class `SEPersonalVariantInvalidPack(SEInvalidPersonalVariantException)`; class `SEPersonalVariantInvalidParts(SEInvalidPersonalVariantException)`
- `hscaffold.model.core.config.personal.variant.part.exception`: re-exports `SEInvalidVariantPartException`, `SEVariantPartInvalidHash`, `SEVariantPartInvalidKind`, `SEVariantPartInvalidName`, `SEVariantPartInvalidVersion`, `SEVariantPartMissingHash`, `SEVariantPartMissingVersion`
- `hscaffold.model.core.config.personal.variant.part.exception.variant_part_exceptions`: class `SEInvalidVariantPartException(SEInvalidModelException)`; class `SEVariantPartInvalidHash(SEInvalidVariantPartException)`; class `SEVariantPartInvalidKind(SEInvalidVariantPartException)`; class `SEVariantPartInvalidName(SEInvalidVariantPartException)`; class `SEVariantPartInvalidVersion(SEInvalidVariantPartException)`; class `SEVariantPartMissingHash(SEInvalidVariantPartException)`; class `SEVariantPartMissingVersion(SEInvalidVariantPartException)`
- `hscaffold.model.core.config.personal.variant.part.part`: class `VariantPart(BaseModel)`
  - `HASH_PATTERN: ClassVar[str]`
  - `UNSAFE_NAME: ClassVar[re.Pattern[str]]`
  - `kind: VariantPartKind`
  - `name: str`
  - `version: Optional[str]`
  - `hash: Optional[str]`
- `hscaffold.model.core.config.personal.variant.variant`: class `PersonalVariant(BaseModel)`
  - `parts: List[VariantPart]`
  - `briefs: List[VariantBrief]`
  - `pack: Optional[WorkflowPack]`
  - `@property def empty(self) -> bool`
- `hscaffold.module.ticket.pack.selection.selection`: class `TicketPackSelection`
  - `ANSWER_FROM: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `PROPOSAL_WARNING: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, packs: Optional[WorkflowPackFile]=None, proposal: Optional[WorkflowPackProposal]=None, personal: Optional[WorkflowPackFile]=None, logger: Optional[Logger]=None) -> None`
  - `def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str]=None, ask: bool=True) -> WorkflowPack`
  - `def recorded(self, plan: TicketPlanFile) -> WorkflowPack`
- `hscaffold.module.ticket.plan.approval.gate`: class `PlanApprovalGate(TicketFlow)`
  - `APPROVED_EVENT: ClassVar[str]`
  - `DIGEST_MARK: ClassVar[str]`
  - `VOID_EVENT: ClassVar[str]`
  - `VARIANT_EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, guard: Optional[ApprovalGuard]=None, variants: Optional[PersonalVariantResolver]=None, logger: Optional[Logger]=None) -> None`
  - `async def check(self, ticket_id: str) -> None`
- `hscaffold.module.ticket.plan.document.document`: class `TicketPlanFile`
  - `FILE_NAME: ClassVar[str]`
  - `PLAN_PREFIX: ClassVar[str]`
  - `AWAITING_ENTRY: ClassVar[str]`
  - `AWAITING_WORD: ClassVar[str]`
  - `APPROVED_ENTRY: ClassVar[str]`
  - `APPROVED_WORD: ClassVar[str]`
  - `TITLE_ENTRY: ClassVar[str]`
  - `WAVES_ENTRY: ClassVar[str]`
  - `GRAPH_ENTRY: ClassVar[str]`
  - `TASKS_ENTRY: ClassVar[str]`
  - `PUSH_PREFIX: ClassVar[str]`
  - `PUSH_AWAITING_WORD: ClassVar[str]`
  - `WORKFLOW_PREFIX: ClassVar[str]`
  - `WORKFLOW_LINE: ClassVar[re.Pattern[str]]`
  - `VIEW_START: ClassVar[str]`
  - `VIEW_END: ClassVar[str]`
  - `FINGERPRINT: ClassVar[str]`
  - `JSON_BLOCK: ClassVar[re.Pattern[str]]`
  - `FENCE_LINE: ClassVar[re.Pattern[str]]`
  - `BACKTICKS: ClassVar[re.Pattern[str]]`
  - `TILDES: ClassVar[re.Pattern[str]]`
  - `ZERO_WIDTH_SPACE: ClassVar[str]`
  - `COMMAND: ClassVar[str]`
  - `NARROW_COLS_MAX: ClassVar[int]`
  - `EMPTY: ClassVar[str]`
  - `STALE: ClassVar[str]`
  - `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement]=None, text_file: Optional[TextFile]=None, console: Optional[TerminalConsole]=None, icons: Optional[DocumentIcons]=None, keeps_variant: bool=False, logger: Optional[Logger]=None) -> None`
  - `def awaiting_line(self) -> str`
  - `def approved_line(self) -> str`
  - `def push_awaiting_line(self) -> str`
  - `def push_approved_line(self) -> str`
  - `def exists(self) -> bool`
  - `def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack]=None, variant: Optional[PersonalVariant]=None) -> None`
  - `def tasks(self) -> List[PlanTask]`
  - `def waves(self) -> List[List[PlanTask]]`
  - `def approved(self) -> bool`
  - `def push(self) -> str`
  - `def workflow(self) -> Optional[Tuple[str, str]]`
  - `def variant_digest(self) -> str`
  - `def variant_lines(self) -> List[str]`
  - `def write_variant(self, variant: Optional[PersonalVariant]) -> None`
  - `def current(self) -> bool`
  - `def digest(self) -> str`
  - `def void(self) -> None`
  - `def approve(self) -> None`
  - `def write_push(self, line: str) -> None`
  - `def render(self, waves: List[List[PlanTask]]) -> str`
  - `def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None`
- `hscaffold.module.ticket.plan.planning`: class `TicketPlanning(TicketFlow)`
  - `PROMPT_FILE: ClassVar[str]`
  - `ANSWERS_MAX: ClassVar[int]`
  - `WRITTEN_EVENT: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `PLAN_FILE: ClassVar[str]`
  - `NO_PROBLEM: ClassVar[str]`
  - `KEPT_PACK_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, assignee: Optional[TicketAssignee]=None, variants: Optional[PersonalVariantResolver]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, ticket_id: str, workflow: Optional[str]=None, ask: bool=True) -> ExitCode`
- `hscaffold.module.ticket.plan.variant.eligibility.eligibility`: class `PersonalVariantEligibility`
  - `CI_VARIABLE: ClassVar[str]`
  - `SCHEDULED_VARIABLE: ClassVar[str]`
  - `OFF_VALUES: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, root: Path, settings: Optional[PersonalSettingsFile]=None, claims: Optional[ClaimFile]=None, environment: Optional[Mapping[str, str]]=None, logger: Optional[Logger]=None) -> None`
  - `def reason(self, ticket_id: str) -> Optional[str]`
  - `def applies(self, ticket_id: str) -> bool`
- `hscaffold.module.ticket.plan.variant.exception`: re-exports `SEPersonalVariantError`, `SEPersonalVariantInsideRepository`, `SEPersonalVariantRefused`, `SEPersonalVariantUnreadable`
- `hscaffold.module.ticket.plan.variant.exception.personal_variant_errors`: class `SEPersonalVariantError(SEError)`; class `SEPersonalVariantInsideRepository(SEPersonalVariantError)`; class `SEPersonalVariantRefused(SEPersonalVariantError)`; class `SEPersonalVariantUnreadable(SEPersonalVariantError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- … 31 more line(s) left out: read the files above.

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
  - `PERSONAL_BRIEF_HEADING: ClassVar[str]`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def kind_catalog(self) -> AgentKindCatalog`
  - `def tier_for(self, kind: AgentKind) -> AgentTier`
  - `def tools_for(self, kind: AgentKind) -> List[AgentTool]`
  - `def timeout_for(self, kind: AgentKind) -> int`
  - `def read_only_kinds(self) -> List[AgentKind]`
  - `def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int]=None) -> str`
  - `def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]`
  - `def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None`
  - `def brief_for(self, kind: AgentKind) -> Optional[str]`
  - `def personal(self, prompt: str, kind: AgentKind) -> str`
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

- None: no file imports a name the areas define.
