# 🧭 Planner facts: T8.05

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `bdee17bb6` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.08** (open): `docs/technical/adapters/github.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/whoami.py`, `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/file.py`, `src/hscaffold/core/config/people/__init__.py`, `src/hscaffold/core/config/people/account/__init__.py`, `src/hscaffold/core/config/people/account/account.py`, `src/hscaffold/core/config/people/exception/__init__.py`, `src/hscaffold/core/config/people/exception/people_errors.py`, `src/hscaffold/core/config/people/line/__init__.py`, `src/hscaffold/core/config/people/line/line.py`, `src/hscaffold/core/config/people/settings/__init__.py`, `src/hscaffold/core/config/people/settings/exception/__init__.py`, `src/hscaffold/core/config/people/settings/exception/personal_settings_errors.py`, `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/git/host.py`, `src/hscaffold/extension/adapter/git/plain/README.md`, `src/hscaffold/extension/adapter/git/plain/account/__init__.py`, `src/hscaffold/extension/adapter/git/plain/account/account.py`, `src/hscaffold/extension/adapter/git/plain/plain.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/personal/__init__.py`, `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`, `src/hscaffold/model/core/config/personal/settings.py`, `src/hscaffold/model/core/config/personal/team/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`, `src/hscaffold/model/core/config/personal/team/team.py`, `src/hscaffold/model/core/config/team/__init__.py`, `src/hscaffold/model/core/config/team/approver/__init__.py`, `src/hscaffold/model/core/config/team/approver/approver.py`, `src/hscaffold/model/core/config/team/approver/exception/__init__.py`, `src/hscaffold/model/core/config/team/approver/exception/team_approvers_exceptions.py`, `src/hscaffold/model/core/config/team/config.py`, `src/hscaffold/model/core/config/team/exception/__init__.py`, `src/hscaffold/model/core/config/team/exception/team_config_exceptions.py`, `src/hscaffold/model/core/config/team/person/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/team_person_exceptions.py`, `src/hscaffold/model/core/config/team/person/person.py`, `src/hscaffold/model/core/config/team/role/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/team_role_exceptions.py`, `src/hscaffold/model/core/config/team/role/role.py`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/doctor/check/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/team/__init__.py`, `src/hscaffold/module/lifecycle/doctor/team/team.py`, `src/hscaffold/module/lifecycle/exception/__init__.py`, `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`, `src/hscaffold/module/lifecycle/identity/__init__.py`, `src/hscaffold/module/lifecycle/identity/identity.py`, `src/hscaffold/module/lifecycle/whoami/__init__.py`, `src/hscaffold/module/lifecycle/whoami/whoami.py`, `tests/command/test_whoami.py`, `tests/core/config/people/account/test_account.py`, `tests/core/config/people/exception/test_people_errors.py`, `tests/core/config/people/line/test_line.py`, `tests/core/config/people/settings/exception/test_personal_settings_errors.py`, `tests/core/config/people/settings/test_settings.py`, `tests/core/config/people/test_load.py`, `tests/extension/adapter/git/account/cassette/bitbucket-actor.yaml`, `tests/extension/adapter/git/account/cassette/gitlab-actor.yaml`, `tests/extension/adapter/git/account/ci_host.py`, `tests/extension/adapter/git/account/conftest.py`, `tests/extension/adapter/git/account/test_actor.py`, `tests/extension/adapter/git/account/test_host.py`, `tests/extension/adapter/git/account/test_plain.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/personal/team/test_team.py`, `tests/model/core/config/personal/test_settings.py`, `tests/model/core/config/team/approver/test_approver.py`, `tests/model/core/config/team/person/test_person.py`, `tests/model/core/config/team/role/test_role.py`, `tests/model/core/config/team/test_config.py`, `tests/model/module/lifecycle/doctor/check/test_enums.py`, `tests/module/lifecycle/doctor/team/conftest.py`, `tests/module/lifecycle/doctor/team/helpers.py`, `tests/module/lifecycle/doctor/team/people_host.py`, `tests/module/lifecycle/doctor/team/test_people.py`, `tests/module/lifecycle/doctor/team/test_section.py`, `tests/module/lifecycle/doctor/team/test_user.py`, `tests/module/lifecycle/doctor/team/user/test_record.py`, `tests/module/lifecycle/doctor/team/user/test_user.py`, `tests/module/lifecycle/exception/test_lifecycle_errors.py`, `tests/module/lifecycle/identity/team_host.py`, `tests/module/lifecycle/identity/test_identity.py`, `tests/module/lifecycle/whoami/conftest.py`, `tests/module/lifecycle/whoami/helpers.py`, `tests/module/lifecycle/whoami/test_question.py`, `tests/module/lifecycle/whoami/test_statement.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/adapters/github.md` | T6.08 |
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
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/qa/verdict, tests/module/qa/verdict). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T5.02

Commits on `origin/develop`: `a268f84c7` T5.02: Agent runs through each AI coding tool's headless mode.

- No Python or TypeScript source module: nothing to pin.

### T8.03

Commits on `origin/develop`: `24e2614e6` T8.03: Scenarios of a release.

- `hscaffold.model.module.qa.release.delta.delta`: class `ReleaseDelta(QaModel)`
  - `release: str`
  - `previous: Optional[str]`
  - `added: List[str]`
  - `changed: List[str]`
  - `unchanged: List[str]`
  - `not_yet_delivered: List[str]`
  - `@property def to_compile(self) -> List[str]`
- `hscaffold.model.module.qa.release.delta.exception`: re-exports `SEInvalidReleaseDeltaException`, `SEReleaseDeltaInvalidAdded`, `SEReleaseDeltaInvalidChanged`, `SEReleaseDeltaInvalidNotYetDelivered`, `SEReleaseDeltaInvalidPrevious`, `SEReleaseDeltaInvalidRelease`, `SEReleaseDeltaInvalidUnchanged`, `SEReleaseDeltaOverlap`
- `hscaffold.model.module.qa.release.delta.exception.release_delta_exceptions`: class `SEInvalidReleaseDeltaException(SEInvalidModelException)`; class `SEReleaseDeltaInvalidAdded(SEInvalidReleaseDeltaException)`; class `SEReleaseDeltaInvalidChanged(SEInvalidReleaseDeltaException)`; class `SEReleaseDeltaInvalidNotYetDelivered(SEInvalidReleaseDeltaException)`; class `SEReleaseDeltaInvalidPrevious(SEInvalidReleaseDeltaException)`; class `SEReleaseDeltaInvalidRelease(SEInvalidReleaseDeltaException)`; class `SEReleaseDeltaInvalidUnchanged(SEInvalidReleaseDeltaException)`; class `SEReleaseDeltaOverlap(SEInvalidReleaseDeltaException)`
- `hscaffold.model.module.qa.scenario.answer.answer`: class `ScenarioAnswer(QaModel)`
  - `rules: List[ScenarioRuleAnswer]`
  - `ambiguity: Optional[ScenarioAmbiguity]`
- `hscaffold.model.module.qa.scenario.answer.exception`: re-exports `SEInvalidScenarioAnswerException`, `SEScenarioAnswerDuplicateRule`, `SEScenarioAnswerEmpty`, `SEScenarioAnswerInvalidAmbiguity`, `SEScenarioAnswerInvalidRules`
- `hscaffold.model.module.qa.scenario.answer.exception.scenario_answer_exceptions`: class `SEInvalidScenarioAnswerException(SEInvalidModelException)`; class `SEScenarioAnswerDuplicateRule(SEInvalidScenarioAnswerException)`; class `SEScenarioAnswerEmpty(SEInvalidScenarioAnswerException)`; class `SEScenarioAnswerInvalidAmbiguity(SEInvalidScenarioAnswerException)`; class `SEScenarioAnswerInvalidRules(SEInvalidScenarioAnswerException)`
- `hscaffold.model.module.qa.scenario.answer.rule.exception`: re-exports `SEInvalidScenarioRuleAnswerException`, `SEScenarioRuleAnswerInvalidForbids`, `SEScenarioRuleAnswerInvalidNegative`, `SEScenarioRuleAnswerInvalidPositive`, `SEScenarioRuleAnswerInvalidRule`, `SEScenarioRuleAnswerNoNegative`
- `hscaffold.model.module.qa.scenario.answer.rule.exception.scenario_rule_answer_exceptions`: class `SEInvalidScenarioRuleAnswerException(SEInvalidModelException)`; class `SEScenarioRuleAnswerInvalidForbids(SEInvalidScenarioRuleAnswerException)`; class `SEScenarioRuleAnswerInvalidNegative(SEInvalidScenarioRuleAnswerException)`; class `SEScenarioRuleAnswerInvalidPositive(SEInvalidScenarioRuleAnswerException)`; class `SEScenarioRuleAnswerInvalidRule(SEInvalidScenarioRuleAnswerException)`; class `SEScenarioRuleAnswerNoNegative(SEInvalidScenarioRuleAnswerException)`
- `hscaffold.model.module.qa.scenario.answer.rule.rule`: class `ScenarioRuleAnswer(QaModel)`
  - `rule: str`
  - `forbids: bool`
  - `positive: Dict[str, JsonValue]`
  - `negative: Optional[Dict[str, JsonValue]]`
- `hscaffold.model.module.qa.scenario.compilation.compilation`: class `ScenarioCompilation(QaModel)`
  - `release: str`
  - `attempted: int`
  - `written: List[str]`
  - `kept: List[str]`
  - `failed: List[str]`
  - `not_yet_delivered: List[str]`
  - `findings: List[ScenarioFinding]`
  - `@property def failure_pct(self) -> float`
- `hscaffold.model.module.qa.scenario.compilation.exception`: re-exports `SEInvalidScenarioCompilationException`, `SEScenarioCompilationFailedExceeded`, `SEScenarioCompilationInvalidAttempted`, `SEScenarioCompilationInvalidFailed`, `SEScenarioCompilationInvalidFindings`, `SEScenarioCompilationInvalidKept`, `SEScenarioCompilationInvalidNotYetDelivered`, `SEScenarioCompilationInvalidRelease`, `SEScenarioCompilationInvalidWritten`
- `hscaffold.model.module.qa.scenario.compilation.exception.scenario_compilation_exceptions`: class `SEInvalidScenarioCompilationException(SEInvalidModelException)`; class `SEScenarioCompilationFailedExceeded(SEInvalidScenarioCompilationException)`; class `SEScenarioCompilationInvalidAttempted(SEInvalidScenarioCompilationException)`; class `SEScenarioCompilationInvalidFailed(SEInvalidScenarioCompilationException)`; class `SEScenarioCompilationInvalidFindings(SEInvalidScenarioCompilationException)`; class `SEScenarioCompilationInvalidKept(SEInvalidScenarioCompilationException)`; class `SEScenarioCompilationInvalidNotYetDelivered(SEInvalidScenarioCompilationException)`; class `SEScenarioCompilationInvalidRelease(SEInvalidScenarioCompilationException)`; class `SEScenarioCompilationInvalidWritten(SEInvalidScenarioCompilationException)`
- `hscaffold.model.module.qa.scenario.finding.exception`: re-exports `SEInvalidScenarioFindingException`, `SEScenarioFindingInvalidKind`, `SEScenarioFindingInvalidQuestion`, `SEScenarioFindingInvalidScenarios`, `SEScenarioFindingInvalidSpecId`
- `hscaffold.model.module.qa.scenario.finding.exception.scenario_finding_exceptions`: class `SEInvalidScenarioFindingException(SEInvalidModelException)`; class `SEScenarioFindingInvalidKind(SEInvalidScenarioFindingException)`; class `SEScenarioFindingInvalidQuestion(SEInvalidScenarioFindingException)`; class `SEScenarioFindingInvalidScenarios(SEInvalidScenarioFindingException)`; class `SEScenarioFindingInvalidSpecId(SEInvalidScenarioFindingException)`
- `hscaffold.model.module.qa.scenario.finding.finding`: class `ScenarioFinding(QaModel)`
  - `kind: FindingKind`
  - `spec_id: str`
  - `scenarios: List[str]`
  - `question: str`
- `hscaffold.module.qa.scenario.agent.agent`: class `ScenarioCompilerAgent`
  - `TIMEOUT_S: ClassVar[int]`
  - `OWNER: ClassVar[str]`
  - `TEMPLATE: ClassVar[str]`
  - `TIER: ClassVar[AgentTier]`
  - `def __init__(self, spec_folder: Path, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, template: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str`
  - `def request(self, spec_id: str, prompt: str) -> AgentRequest`
  - `def adapter_for(self, config: HarnessConfig) -> AiToolAdapter`
  - `def answer(self, result: Dict[str, JsonValue], spec_id: str) -> ScenarioAnswer`
  - `async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer`
- `hscaffold.module.qa.scenario.check.check`: class `ScenarioCheck`
  - `def __init__(self, contract: Optional[FleetContract]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, data: Dict[str, JsonValue], source: str, spec_id: str, known_ids: Sequence[str], personas: Sequence[str]) -> QaScenario`
- `hscaffold.module.qa.scenario.delta.delta`: class `ReleaseDeltaBuilder`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def build(self, current: ReleaseManifest, previous: Optional[ReleaseManifest], current_texts: Mapping[str, str], previous_texts: Mapping[str, str]) -> ReleaseDelta`
- `hscaffold.module.qa.scenario.exception`: re-exports `SEScenarioAnswerInvalid`, `SEScenarioCompileFailed`, `SEScenarioError`, `SEScenarioPersonaMissing`, `SEScenarioRefused`, `SEScenarioSpecUnreadable`, `SEScenarioToolMissing`, `SEScenarioUnwritable`
- `hscaffold.module.qa.scenario.exception.scenario_errors`: class `SEScenarioError(SEQaError)`; class `SEScenarioAnswerInvalid(SEScenarioError)`; class `SEScenarioCompileFailed(SEScenarioError)`; class `SEScenarioPersonaMissing(SEScenarioError)`; class `SEScenarioRefused(SEScenarioError)`; class `SEScenarioSpecUnreadable(SEScenarioError)`; class `SEScenarioToolMissing(SEScenarioError)`; class `SEScenarioUnwritable(SEScenarioError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.qa.scenario.persona.persona`: class `ScenarioPersonas`
  - `INDEX: ClassVar[str]`
  - `SUFFIX: ClassVar[str]`
  - `def __init__(self, folder: Path, contract: Optional[FleetContract]=None, logger: Optional[Logger]=None) -> None`
  - `def for_item(self, personas: Sequence[QaPersona], spec_id: str) -> List[QaPersona]`
  - `def read(self, known_ids: Optional[Sequence[str]]=None) -> List[QaPersona]`
- `hscaffold.module.qa.scenario.run.factory.factory`: class `ScenarioCompileRunFactory(RunnableFactory[ScenarioCompileRun])`
  - `def __init__(self, config: HarnessConfig, spec_folder: Path, manifest: Path, personas_folder: Path, scenarios_folder: Path, previous_manifest: Optional[Path]=None, previous_spec_folder: Optional[Path]=None, agent: Optional[ScenarioCompilerAgent]=None, failure_limit_pct: Optional[int]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> ScenarioCompileRun`
- `hscaffold.module.qa.scenario.run.run`: class `ScenarioCompileRun(AsyncRunnable)`
  - `RETRIES: ClassVar[int]`
  - `FAILURE_LIMIT_PCT: ClassVar[int]`
  - `ID_FORMAT: ClassVar[str]`
  - `def __init__(self, config: HarnessConfig, spec_folder: Path, manifest: Path, personas_folder: Path, scenarios_folder: Path, previous_manifest: Optional[Path]=None, previous_spec_folder: Optional[Path]=None, agent: Optional[ScenarioCompilerAgent]=None, failure_limit_pct: Optional[int]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.qa.scenario.source.source`: class `SpecSource`
  - `def __init__(self, folder: Path, logger: Optional[Logger]=None) -> None`
  - `def known_ids(self) -> List[str]`
  - `def texts(self, spec_ids: Sequence[str]) -> Dict[str, str]`
- `hscaffold.module.qa.scenario.store.store`: class `ScenarioStore`
  - `SUFFIX: ClassVar[str]`
  - `SORTED_KEYS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, root: Path, contract: Optional[FleetContract]=None, logger: Optional[Logger]=None) -> None`
  - `def path_of(self, release: str, scenario_id: str) -> Path`
  - `def dump(self, scenario: QaScenario) -> bytes`
  - `def write(self, scenario: QaScenario) -> Path`
  - `def read(self, release: str, known_ids: Optional[Sequence[str]]=None) -> List[QaScenario]`

### T8.04

Commits on `origin/develop`: `9ebe73937` T8.04: Isolated runner.

- `hscaffold.command.qa.doctor`: class `QaDoctorCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `ALLOWLIST_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option('--allowlist', help=QaDoctorCommand.ALLOWLIST_HELP)]=None) -> None`
- `hscaffold.command.qa.qa`: class `QaCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
- `hscaffold.model.module.qa.runner.enums`: class `IncidentReason(StrEnum)`; class `RunStatus(StrEnum)`
- `hscaffold.model.module.qa.runner.run.input.exception`: re-exports `SEInvalidRunInputException`, `SERunInputInvalidBuild`, `SERunInputInvalidFleetVersion`, `SERunInputInvalidRelease`, `SERunInputInvalidSeed`, `SERunInputInvalidSpecChecksum`
- `hscaffold.model.module.qa.runner.run.input.exception.run_input_exceptions`: class `SEInvalidRunInputException(SEInvalidModelException)`; class `SERunInputInvalidBuild(SEInvalidRunInputException)`; class `SERunInputInvalidFleetVersion(SEInvalidRunInputException)`; class `SERunInputInvalidRelease(SEInvalidRunInputException)`; class `SERunInputInvalidSeed(SEInvalidRunInputException)`; class `SERunInputInvalidSpecChecksum(SEInvalidRunInputException)`
- `hscaffold.model.module.qa.runner.run.input.input`: class `RunInput(QaModel)`
  - `CHECKSUM_PATTERN: ClassVar[str]`
  - `release: str`
  - `build: str`
  - `spec_checksum: str`
  - `fleet_version: str`
  - `seed: str`
- `hscaffold.model.module.qa.runner.run.record.exception`: re-exports `SEInvalidRunRecordException`, `SERunRecordInvalidAttempt`, `SERunRecordInvalidDegraded`, `SERunRecordInvalidFailure`, `SERunRecordInvalidIncidentFile`, `SERunRecordInvalidReason`, `SERunRecordInvalidRunId`, `SERunRecordInvalidRunInput`, `SERunRecordInvalidRunKey`, `SERunRecordInvalidStatus`, `SERunRecordNoReason`, `SERunRecordRunIdMismatch`
- `hscaffold.model.module.qa.runner.run.record.exception.run_record_exceptions`: class `SEInvalidRunRecordException(SEInvalidModelException)`; class `SERunRecordInvalidAttempt(SEInvalidRunRecordException)`; class `SERunRecordInvalidDegraded(SEInvalidRunRecordException)`; class `SERunRecordInvalidFailure(SEInvalidRunRecordException)`; class `SERunRecordInvalidIncidentFile(SEInvalidRunRecordException)`; class `SERunRecordInvalidReason(SEInvalidRunRecordException)`; class `SERunRecordInvalidRunId(SEInvalidRunRecordException)`; class `SERunRecordInvalidRunInput(SEInvalidRunRecordException)`; class `SERunRecordInvalidRunKey(SEInvalidRunRecordException)`; class `SERunRecordInvalidStatus(SEInvalidRunRecordException)`; class `SERunRecordNoReason(SEInvalidRunRecordException)`; class `SERunRecordRunIdMismatch(SEInvalidRunRecordException)`
- `hscaffold.model.module.qa.runner.run.record.record`: class `RunRecord(QaModel)`
  - `RUN_KEY_PATTERN: ClassVar[str]`
  - `ATTEMPT_MIN: ClassVar[int]`
  - `run_id: str`
  - `run_key: str`
  - `run_input: RunInput`
  - `attempt: int`
  - `status: RunStatus`
  - `degraded: bool`
  - `reason: Optional[IncidentReason]`
  - `incident_file: Optional[str]`
  - `failure: Optional[str]`
  - `def check_record(self) -> RunRecord`
- `hscaffold.model.module.qa.runner.settings.exception`: re-exports `SEInvalidRunnerSettingsException`, `SERunnerSettingsInvalidCodeExtensions`, `SERunnerSettingsInvalidCredentialVariables`, `SERunnerSettingsInvalidDenyRules`, `SERunnerSettingsInvalidImage`, `SERunnerSettingsInvalidNetwork`, `SERunnerSettingsInvalidProbeTimeout`, `SERunnerSettingsInvalidRefusedHost`, `SERunnerSettingsInvalidRuntimes`, `SERunnerSettingsInvalidUser`
- `hscaffold.model.module.qa.runner.settings.exception.runner_settings_exceptions`: class `SEInvalidRunnerSettingsException(SEInvalidModelException)`; class `SERunnerSettingsInvalidCodeExtensions(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidCredentialVariables(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidDenyRules(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidImage(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidNetwork(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidProbeTimeout(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidRefusedHost(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidRuntimes(SEInvalidRunnerSettingsException)`; class `SERunnerSettingsInvalidUser(SEInvalidRunnerSettingsException)`
- `hscaffold.model.module.qa.runner.settings.settings`: class `RunnerSettings(QaModel)`
  - `USER_PATTERN: ClassVar[str]`
  - `EXTENSION_PATTERN: ClassVar[str]`
  - `VARIABLE_PATTERN: ClassVar[str]`
  - `PROBE_TIMEOUT_S_MIN: ClassVar[float]`
  - `PROBE_TIMEOUT_S_MAX: ClassVar[float]`
  - `runtimes: List[str]`
  - `image: str`
  - `user: str`
  - `network: str`
  - `code_extensions: List[str]`
  - `credential_variables: List[str]`
  - `deny_rules: List[str]`
  - `refused_host: str`
  - `probe_timeout_s: float`
- `hscaffold.module.qa.runner.canary.canary`: class `Canary`
  - `FILE_NAME: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def plant(self, code: Path) -> str`
  - `def scan(self, folders: Sequence[Path]) -> List[Path]`
  - `def remove(self, code: Path) -> None`
- `hscaffold.module.qa.runner.container.container`: class `RunnerContainer(AsyncRunnable)`
  - `SPEC_MOUNT: ClassVar[str]`
  - `RULES_MOUNT: ClassVar[str]`
  - `OUTPUT_MOUNT: ClassVar[str]`
  - `LOG_FILE: ClassVar[str]`
  - `def __init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, network: str, command: Sequence[str]=(), image: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def command_line(self) -> List[str]`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.qa.runner.container.factory.factory`: class `RunnerContainerFactory(RunnableFactory[RunnerContainer])`
  - `def __init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, network: str, command: Sequence[str]=(), image: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> RunnerContainer`
- `hscaffold.module.qa.runner.container.network.factory.factory`: class `RunnerNetworkFactory(RunnableFactory[RunnerNetwork])`
  - `def __init__(self, runtime: Sequence[str], name: str, credential_variables: Sequence[str]=(), logger: Optional[Logger]=None) -> None`
  - `def create(self) -> RunnerNetwork`
- `hscaffold.module.qa.runner.container.network.network`: class `RunnerNetwork(AsyncRunnable)`
  - `CREATE_TIMEOUT_S: ClassVar[float]`
  - `def __init__(self, runtime: Sequence[str], name: str, credential_variables: Sequence[str]=(), logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.qa.runner.container.runtime.runtime`: class `ContainerRuntime`
  - `def __init__(self, settings: RunnerSettings, search_path: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def find(self) -> List[str]`
- `hscaffold.module.qa.runner.doctor.doctor`: class `QaDoctor`
  - `SPECS: ClassVar[Tuple[str, ...]]`
  - `DEFAULT_PORT: ClassVar[int]`
  - `OK_STATUS: ClassVar[int]`
  - `REFUSED_STATUS: ClassVar[int]`
  - `EXPORT_FOLDER: ClassVar[str]`
  - `LOOPBACK: ClassVar[str]`
  - `NETWORK_SUFFIX: ClassVar[str]`
  - `def __init__(self, project: Path, allowlist: Optional[Path]=None, settings: Optional[RunnerSettings]=None, console: Optional[TerminalConsole]=None, search_path: Optional[str]=None, runtime: Optional[Sequence[str]]=None, logger: Optional[Logger]=None) -> None`
  - `async def doctor(self) -> ExitCode`
- `hscaffold.module.qa.runner.egress.allowlist.allowlist`: class `EgressAllowlist`
  - `DEFAULT: ClassVar[Tuple[str, ...]]`
  - `DEFAULT_PORT: ClassVar[int]`
  - `PORT_MIN: ClassVar[int]`
  - `PORT_MAX: ClassVar[int]`
  - `def __init__(self, path: Optional[Path]=None, extra: Sequence[str]=(), logger: Optional[Logger]=None) -> None`
  - `def hosts(self) -> List[str]`
  - `def allows(self, host: str, port: int) -> bool`
- `hscaffold.module.qa.runner.egress.proxy.factory.factory`: class `EgressProxyFactory(RunnableFactory[EgressProxy])`
  - `def __init__(self, allowlist: EgressAllowlist, host: str='127.0.0.1', port: int=0, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> EgressProxy`
- `hscaffold.module.qa.runner.egress.proxy.proxy`: class `EgressProxy(AsyncRunnable)`
  - `REFUSED_STATUS: ClassVar[int]`
  - `ESTABLISHED_STATUS: ClassVar[int]`
  - `UNREACHABLE_STATUS: ClassVar[int]`
  - `BAD_REQUEST_STATUS: ClassVar[int]`
  - `HEAD_LIMIT_B: ClassVar[int]`
  - `CHUNK_B: ClassVar[int]`
  - `def __init__(self, allowlist: EgressAllowlist, host: str='127.0.0.1', port: int=0, logger: Optional[Logger]=None) -> None`
  - `@property def address(self) -> str`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.qa.runner.exception`: re-exports `SEQaRunnerAllowlistUnreadable`, `SEQaRunnerEgressFailed`, `SEQaRunnerError`, `SEQaRunnerIsolationAborted`, `SEQaRunnerLedgerUnreadable`, `SEQaRunnerRuntimeMissing`, `SEQaRunnerSettingsUnreadable`
- `hscaffold.module.qa.runner.exception.qa_runner_errors`: class `SEQaRunnerError(SEQaError)`; class `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`; class `SEQaRunnerEgressFailed(SEQaRunnerError)`; class `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`; class `SEQaRunnerRuntimeMissing(SEQaRunnerError)`; class `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`; class `SEQaRunnerIsolationAborted(SEQaRunnerError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `def __init__(self, cause: str, action: str, reason: IncidentReason=IncidentReason.CODE_FILE, path: Optional[str]=None) -> None`
- `hscaffold.module.qa.runner.export.export`: class `SpecExport`
  - `FILE_MODE: int`
  - `FOLDER_MODE: int`
  - `WRITABLE_FOLDER_MODE: int`
  - `WRITABLE_FILE_MODE: int`
  - `def __init__(self, code_extensions: Sequence[str], logger: Optional[Logger]=None) -> None`
  - `def checksum(self, folder: Path) -> str`
  - `def build(self, source: Path, target: Path) -> str`
  - `def verify(self, folder: Path, expected: str) -> None`
  - `def remove(self, folder: Path) -> None`
- `hscaffold.module.qa.runner.run.factory.factory`: class `IsolatedRunFactory(RunnableFactory[IsolatedRun])`
  - `def __init__(self, run_input: RunInput, specs: Path, code: Path, runs: Path, target: str, settings: RunnerSettings, runtime: Optional[Sequence[str]]=None, contract: Optional[str]=None, command: Sequence[str]=(), allowlist: Optional[Path]=None, force: bool=False, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> IsolatedRun`
- `hscaffold.module.qa.runner.run.incident.incident`: class `IsolationIncident`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path`
- `hscaffold.module.qa.runner.run.key.key`: class `RunKey`
  - `LENGTH: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
- … 24 more line(s) left out: read the files above.
