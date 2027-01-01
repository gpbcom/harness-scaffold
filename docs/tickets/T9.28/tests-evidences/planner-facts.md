# 🧭 Planner facts: T9.28

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `c8a3cf166` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.42** (open): `docs/technical/configuration.md`, `docs/technical/interfaces/ai-tool.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json`, `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/claude/rule/layout.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/rule/layout.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/hook.py`, `src/hscaffold/extension/adapter/ai/layout.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/budget/cap/__init__.py`, `src/hscaffold/model/module/rule/budget/cap/cap.py`, `src/hscaffold/model/module/rule/budget/cap/exception/__init__.py`, `src/hscaffold/model/module/rule/budget/cap/exception/session_cap_exceptions.py`, `src/hscaffold/model/module/rule/budget/measure/exception/__init__.py`, `src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py`, `src/hscaffold/model/module/rule/budget/measure/measure.py`, `src/hscaffold/model/module/rule/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/length/__init__.py`, `src/hscaffold/module/lifecycle/doctor/length/length.py`, `src/hscaffold/module/lifecycle/upgrade/render/render.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/budget/budget.py`, `src/hscaffold/module/rule/render/command/__init__.py`, `src/hscaffold/module/rule/render/command/command.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/step/file/file.py`, `tests/contract/README.md`, `tests/contract/hook/contract.py`, `tests/contract/hook/failure/stand_in.py`, `tests/contract/hook/failure/test_failure.py`, `tests/contract/hook/test_wiring.py`, `tests/extension/adapter/ai/claude/claude/settings/test_settings.py`, `tests/extension/adapter/ai/claude/claude/settings/test_surfaces.py`, `tests/extension/adapter/ai/claude/claude/test_files.py`, `tests/extension/adapter/ai/hook/test_failure.py`, `tests/extension/adapter/ai/layout/test_cap.py`, `tests/model/module/rule/budget/cap/test_cap.py`, `tests/model/module/rule/budget/measure/test_limit.py`, `tests/model/module/rule/test_enums.py`, `tests/module/lifecycle/doctor/guard/test_guard.py`, `tests/module/lifecycle/doctor/length/test_length.py`, `tests/module/lifecycle/upgrade/practice/test_preview.py`, `tests/module/lifecycle/upgrade/render/test_scope_render.py`, `tests/module/lifecycle/upgrade/upgrade/test_confirmation.py`, `tests/module/lifecycle/upgrade/upgrade/test_write.py`, `tests/module/rule/budget/cap/test_cap.py`, `tests/module/rule/render/command/test_command.py`, `tests/module/setup/generation/practice/test_instruction.py`
- **T9.49** (open): `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/run/agent/request.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`, `src/hscaffold/model/core/config/personal/method/__init__.py`, `src/hscaffold/model/core/config/personal/method/exception/__init__.py`, `src/hscaffold/model/core/config/personal/method/exception/personal_method_exceptions.py`, `src/hscaffold/model/core/config/personal/method/method.py`, `src/hscaffold/model/core/config/personal/settings.py`, `src/hscaffold/model/core/config/personal/variant/__init__.py`, `src/hscaffold/model/core/config/personal/variant/brief/__init__.py`, `src/hscaffold/model/core/config/personal/variant/brief/brief.py`, `src/hscaffold/model/core/config/personal/variant/brief/exception/__init__.py`, `src/hscaffold/model/core/config/personal/variant/brief/exception/variant_brief_exceptions.py`, `src/hscaffold/model/core/config/personal/variant/enums.py`, `src/hscaffold/model/core/config/personal/variant/exception/__init__.py`, `src/hscaffold/model/core/config/personal/variant/exception/personal_variant_exceptions.py`, `src/hscaffold/model/core/config/personal/variant/part/__init__.py`, `src/hscaffold/model/core/config/personal/variant/part/exception/__init__.py`, `src/hscaffold/model/core/config/personal/variant/part/exception/variant_part_exceptions.py`, `src/hscaffold/model/core/config/personal/variant/part/part.py`, `src/hscaffold/model/core/config/personal/variant/variant.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/pack/selection/selection.py`, `src/hscaffold/module/ticket/plan/approval/gate.py`, `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/variant/__init__.py`, `src/hscaffold/module/ticket/plan/variant/eligibility/__init__.py`, `src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py`, `src/hscaffold/module/ticket/plan/variant/exception/__init__.py`, `src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py`, `src/hscaffold/module/ticket/plan/variant/guard/__init__.py`, `src/hscaffold/module/ticket/plan/variant/guard/guard.py`, `src/hscaffold/module/ticket/plan/variant/section/__init__.py`, `src/hscaffold/module/ticket/plan/variant/section/section.py`, `src/hscaffold/module/ticket/plan/variant/variant.py`, `tests/core/config/people/settings/test_record.py`, `tests/engine/orchestrator/run/agent/request/test_brief.py`, `tests/model/core/config/personal/method/test_method.py`, `tests/model/core/config/personal/test_settings.py`, `tests/model/core/config/personal/variant/brief/test_brief.py`, `tests/model/core/config/personal/variant/part/test_part.py`, `tests/model/core/config/personal/variant/test_enums.py`, `tests/model/core/config/personal/variant/test_variant.py`, `tests/module/ticket/pack/selection/selection/personal/test_personal.py`, `tests/module/ticket/plan/approval/test_variant.py`, `tests/module/ticket/plan/document/test_file.py`, `tests/module/ticket/plan/document/test_view.py`, `tests/module/ticket/plan/document/variant/test_variant.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/variant/eligibility/test_eligibility.py`, `tests/module/ticket/plan/variant/guard/test_guard.py`, `tests/module/ticket/plan/variant/helpers.py`, `tests/module/ticket/plan/variant/scenario/helpers.py`, `tests/module/ticket/plan/variant/scenario/test_people.py`, `tests/module/ticket/plan/variant/section/test_section.py`, `tests/module/ticket/plan/variant/test_variant.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T9.42 |
| `docs/technical/interfaces/ai-tool.md` | T9.42 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (AGENT.md, tests/convention/README.md, tests/convention/fixtures, tests/convention/helpers.py, tests/convention/scanner/lifecycle). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/convention/scanner/lifecycle` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.21

Commits on `origin/develop`: `ea398f81e` T9.21: Adoption and QA agent calls on the one-shot call.

- `hscaffold.model.module.adoption.inference.answer.answer`: class `InferenceAnswer(BaseModel)`
  - `conventions: List[JsonValue]`
- `hscaffold.model.module.adoption.inference.answer.exception`: re-exports `SEInferenceAnswerInvalidConventions`, `SEInvalidInferenceAnswerException`
- `hscaffold.model.module.adoption.inference.answer.exception.inference_answer_exceptions`: class `SEInvalidInferenceAnswerException(SEInvalidModelException)`; class `SEInferenceAnswerInvalidConventions(SEInvalidInferenceAnswerException)`
- `hscaffold.model.module.adoption.screen.answer.answer`: class `DrawingAnswer(BaseModel)`
  - `page: str`
- `hscaffold.model.module.adoption.screen.answer.exception`: re-exports `SEDrawingAnswerInvalidPage`, `SEInvalidDrawingAnswerException`
- `hscaffold.model.module.adoption.screen.answer.exception.drawing_answer_exceptions`: class `SEInvalidDrawingAnswerException(SEInvalidModelException)`; class `SEDrawingAnswerInvalidPage(SEInvalidDrawingAnswerException)`
- `hscaffold.model.module.qa.persona.answer.answer`: class `PersonaAnswer(BaseModel)`
  - `personas: List[Dict[str, JsonValue]]`
  - `denied: List[str]`
- `hscaffold.model.module.qa.persona.answer.exception`: re-exports `SEInvalidPersonaAnswerException`, `SEPersonaAnswerInvalidDenied`, `SEPersonaAnswerInvalidPersonas`
- `hscaffold.model.module.qa.persona.answer.exception.persona_answer_exceptions`: class `SEInvalidPersonaAnswerException(SEInvalidModelException)`; class `SEPersonaAnswerInvalidDenied(SEInvalidPersonaAnswerException)`; class `SEPersonaAnswerInvalidPersonas(SEInvalidPersonaAnswerException)`
- `hscaffold.module.adoption.inference.answer.answer`: class `InferenceAnswerReader`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, answer: InferenceAnswer) -> List[InferredConvention]`
- `hscaffold.module.adoption.inference.exception`: re-exports `SEInferenceAgentUnavailableError`, `SEInferenceAnswerUnreadableError`, `SEInferenceError`, `SEInferenceRunFailedError`, `SEInferenceTimeoutError`
- `hscaffold.module.adoption.inference.exception.inference_errors`: class `SEInferenceError(SEAdoptionError)`; class `SEInferenceAgentUnavailableError(SEInferenceError)`; class `SEInferenceAnswerUnreadableError(SEInferenceError)`; class `SEInferenceRunFailedError(SEInferenceError)`; class `SEInferenceTimeoutError(SEInferenceError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.adoption.inference.inference.inference`: class `ConventionInference`
  - `KIND: ClassVar[AgentKind]`
  - `TASK_ID: ClassVar[str]`
  - `def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, routing: Optional[AgentRouting]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]`
- `hscaffold.module.adoption.inference.step.step`: class `InferenceStep(AdoptStep)`
  - `STAGE: ClassVar[AdoptStage]`
  - `NOT_RUN_LINE: ClassVar[str]`
  - `PROPOSED_LINE: ClassVar[str]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger]=None) -> None`
  - `async def perform(self) -> None`
- `hscaffold.module.adoption.screen.spec.agent.agent`: class `DrawingAgent`
  - `KIND: ClassVar[AgentKind]`
  - `FAILED_ACTION: ClassVar[str]`
  - `WRITE_ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, routing: Optional[AgentRouting]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]`
  - `async def draw(self, config: HarnessConfig, task_id: str, brief: str) -> str`
- `hscaffold.module.adoption.screen.spec.drawing.drawing`: class `ScreenDrawing`
  - `TITLE: ClassVar[str]`
  - `TASK_PREFIX: ClassVar[str]`
  - `RETRIES: ClassVar[int]`
  - `PROPOSALS_FOLDER: ClassVar[str]`
  - `def __init__(self, root: Path, console: TerminalConsole, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def owner_of(self, interface: InterfaceConfig) -> Optional[str]`
  - `async def draw_screens(self) -> ExitCode`
- `hscaffold.module.qa.persona.agent.agent`: class `PersonaAgent`
  - `KIND: ClassVar[AgentKind]`
  - `TASK_ID: ClassVar[str]`
  - `INVALID_REPORT: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `PROMPT: ClassVar[str]`
  - `def __init__(self, roster: PersonaRoster, routing: Optional[AgentRouting]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `async def draw(self, config: HarnessConfig, folder: Path) -> PersonaDraw`
- `hscaffold.module.qa.persona.flow`: class `PersonaFlow(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `MODULE_KEY: ClassVar[str]`
  - `MODULE_LINE: ClassVar[str]`
  - `SPECS_FOLDER: ClassVar[str]`
  - `PERSONAS_FOLDER: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, dry_run: bool=False, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def personas(self) -> ExitCode`
- `hscaffold.module.qa.scenario.agent.agent`: class `ScenarioCompilerAgent`
  - `KIND: ClassVar[AgentKind]`
  - `OWNER: ClassVar[str]`
  - `TEMPLATE: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, spec_folder: Path, routing: Optional[AgentRouting]=None, template: Optional[Path]=None, project: Optional[Path]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def prompt(self, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> str`
  - `async def ask(self, config: HarnessConfig, release: str, spec_id: str, text: str, personas: Sequence[QaPersona]) -> ScenarioAnswer`
- `hscaffold.module.qa.verdict.triage.agent.agent`: class `TriageAgent`
  - `KIND: ClassVar[AgentKind]`
  - `TASK_ID: ClassVar[str]`
  - `PROMPT: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, folder: Path, routing: Optional[AgentRouting]=None, project: Optional[Path]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def prompt(self, candidate: TriageCandidate) -> str`
  - `async def ask(self, config: HarnessConfig, candidate: TriageCandidate, known_ids: Optional[Sequence[str]]=None) -> TriageAnswer`

### T9.22

Commits on `origin/develop`: `87f26e3ff` T9.22: Specification and interview agent calls on the one-shot call.

- `hscaffold.model.module.setup.interview.panel.answer.answer`: class `PanelAnswer(InterviewModel)`
  - `proposals: List[PanelQuestion]`
- `hscaffold.model.module.setup.interview.panel.answer.exception`: re-exports `SEInvalidPanelAnswerException`, `SEPanelAnswerInvalidProposals`
- `hscaffold.model.module.setup.interview.panel.answer.exception.panel_answer_exceptions`: class `SEInvalidPanelAnswerException(SEInvalidModelException)`; class `SEPanelAnswerInvalidProposals(SEInvalidPanelAnswerException)`
- `hscaffold.model.module.setup.interview.panel.question.exception`: re-exports `SEInvalidPanelQuestionException`, `SEPanelQuestionInvalidOptions`, `SEPanelQuestionInvalidQuestion`, `SEPanelQuestionInvalidReason`
- `hscaffold.model.module.setup.interview.panel.question.exception.panel_question_exceptions`: class `SEInvalidPanelQuestionException(SEInvalidModelException)`; class `SEPanelQuestionInvalidOptions(SEInvalidPanelQuestionException)`; class `SEPanelQuestionInvalidQuestion(SEInvalidPanelQuestionException)`; class `SEPanelQuestionInvalidReason(SEInvalidPanelQuestionException)`
- `hscaffold.model.module.setup.interview.panel.question.question`: class `PanelQuestion(InterviewModel)`
  - `question: str`
  - `reason: str`
  - `options: List[QuestionOption]`
- `hscaffold.model.module.spec.contradiction.judgement.exception`: re-exports `SEContradictionJudgementInvalidContradiction`, `SEContradictionJudgementInvalidReason`, `SEInvalidContradictionJudgementException`
- `hscaffold.model.module.spec.contradiction.judgement.exception.contradiction_judgement_exceptions`: class `SEInvalidContradictionJudgementException(SEInvalidModelException)`; class `SEContradictionJudgementInvalidContradiction(SEInvalidContradictionJudgementException)`; class `SEContradictionJudgementInvalidReason(SEInvalidContradictionJudgementException)`
- `hscaffold.model.module.spec.contradiction.judgement.judgement`: class `ContradictionJudgement(BaseModel)`
  - `contradiction: bool`
  - `reason: Optional[str]`
- `hscaffold.model.module.spec.duplicate.judgement.exception`: re-exports `SEDuplicateJudgementInvalidReason`, `SEDuplicateJudgementInvalidSame`, `SEInvalidDuplicateJudgementException`
- `hscaffold.model.module.spec.duplicate.judgement.exception.duplicate_judgement_exceptions`: class `SEInvalidDuplicateJudgementException(SEInvalidModelException)`; class `SEDuplicateJudgementInvalidReason(SEInvalidDuplicateJudgementException)`; class `SEDuplicateJudgementInvalidSame(SEInvalidDuplicateJudgementException)`
- `hscaffold.model.module.spec.duplicate.judgement.judgement`: class `DuplicateJudgement(BaseModel)`
  - `same: bool`
  - `reason: Optional[str]`
- `hscaffold.model.module.spec.generation.handback.exception`: re-exports `SEInvalidGenerationHandbackException`
- `hscaffold.model.module.spec.generation.handback.exception.generation_handback_exceptions`: class `SEInvalidGenerationHandbackException(SEInvalidModelException)`
- `hscaffold.model.module.spec.generation.handback.handback`: class `GenerationHandback(BaseModel)`
- `hscaffold.model.module.spec.generation.review.exception`: re-exports `SEGenerationReviewInvalidAccepted`, `SEGenerationReviewInvalidUnsourced`, `SEInvalidGenerationReviewException`
- `hscaffold.model.module.spec.generation.review.exception.generation_review_exceptions`: class `SEInvalidGenerationReviewException(SEInvalidModelException)`; class `SEGenerationReviewInvalidAccepted(SEInvalidGenerationReviewException)`; class `SEGenerationReviewInvalidUnsourced(SEInvalidGenerationReviewException)`
- `hscaffold.model.module.spec.generation.review.review`: class `GenerationReview(BaseModel)`
  - `accepted: bool`
  - `unsourced: List[str]`
- `hscaffold.model.module.spec.mockup.drawing.drawing`: class `MockupDrawing(BaseModel)`
  - `html: str`
- `hscaffold.model.module.spec.mockup.drawing.exception`: re-exports `SEInvalidMockupDrawingException`, `SEMockupDrawingInvalidHtml`
- `hscaffold.model.module.spec.mockup.drawing.exception.mockup_drawing_exceptions`: class `SEInvalidMockupDrawingException(SEInvalidModelException)`; class `SEMockupDrawingInvalidHtml(SEInvalidMockupDrawingException)`
- `hscaffold.module.setup.interview.facilitation.agent.headless.headless`: class `HeadlessProposalAgent(ProposalAgent)`
  - `BRIEFS_SECTION: ClassVar[str]`
  - `TASK_ID: ClassVar[str]`
  - `KIND: ClassVar[AgentKind]`
  - `ACTION: ClassVar[str]`
  - `PROMPT: ClassVar[str]`
  - `def __init__(self, project_root: Path, config: HarnessConfig, briefs: Optional[PanelBriefs]=None, routing: Optional[AgentRouting]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def brief(self, ask: PanelAsk) -> str`
  - `async def propose(self, ask: PanelAsk) -> List[PanelProposal]`
- `hscaffold.module.spec.contradiction.agent.agent`: class `ContradictionAgent`
  - `TASK_ID: ClassVar[str]`
  - `KIND: ClassVar[AgentKind]`
  - `PROMPT: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, config: HarnessConfig, project: Path, routing: Optional[AgentRouting]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def brief(self, candidate: ContradictionCandidate, number: int) -> str`
  - `async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate`
- `hscaffold.module.spec.contradiction.contradiction`: class `ContradictionCheck(SemanticCheck)`
  - `NAME: ClassVar[ClarificationCheck]`
  - `FINDING: ClassVar[str]`
  - `FIRST_LABEL: ClassVar[str]`
  - `SECOND_LABEL: ClassVar[str]`
  - `BOTH_LABEL: ClassVar[str]`
  - `NEITHER_LABEL: ClassVar[str]`
  - `SKIPPED_NOTICE: ClassVar[str]`
  - `UNCONFIRMED_NOTICE: ClassVar[str]`
  - `def __init__(self, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, values: Optional[StatementValues]=None, logger: Optional[Logger]=None) -> None`
  - `def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]`
  - `def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]`
  - `def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]`
  - `def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding`
  - `def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.data.model.agent.headless.headless`: class `HeadlessDataModelAgent(DataModelAgent)`
  - `TASK_ID: ClassVar[str]`
  - `KIND: ClassVar[AgentKind]`
  - `ACTION: ClassVar[str]`
  - `FIRST_TOPICS: ClassVar[List[str]]`
  - `INTRODUCTION: ClassVar[str]`
  - `DRAFT_ASK: ClassVar[str]`
  - `CHECK_ASK: ClassVar[str]`
  - `LIMITS: ClassVar[str]`
  - `SHAPE: ClassVar[str]`
  - `def __init__(self, root: Path, config: HarnessConfig, routing: Optional[AgentRouting]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def brief(self, record: InterviewRecord, given: Optional[DataModelDraft]=None) -> str`
  - `async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft]=None) -> DataModelDraft`
- `hscaffold.module.spec.duplicate.agent.agent`: class `DuplicateAgent`
  - `TASK_ID: ClassVar[str]`
  - `KIND: ClassVar[AgentKind]`
  - `PROMPT: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, config: HarnessConfig, project: Path, routing: Optional[AgentRouting]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def brief(self, pair: DuplicatePair, first_text: str, second_text: str, number: int) -> str`
  - `async def review(self, pair: DuplicatePair, first_text: str, second_text: str, number: int) -> DuplicatePair`
- `hscaffold.module.spec.duplicate.duplicate`: class `DuplicateCheck(SemanticCheck)`
  - `NAME: ClassVar[ClarificationCheck]`
  - `FINDING: ClassVar[str]`
  - `NAME_WHY: ClassVar[str]`
  - `ALIAS_WHY: ClassVar[str]`
  - `FIELDS_WHY: ClassVar[str]`
  - `USE_CASES_WHY: ClassVar[str]`
  - `MERGE_LABEL: ClassVar[str]`
  - `DIFFER_LABEL: ClassVar[str]`
  - `ALIAS_LABEL: ClassVar[str]`
  - `SKIPPED_NOTICE: ClassVar[str]`
  - `UNCONFIRMED_NOTICE: ClassVar[str]`
  - `def __init__(self, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def candidates(self, tree: SpecTree) -> List[DuplicatePair]`
  - `def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]`
  - `def confirm(self, tree: SpecTree, config: HarnessConfig, pairs: Sequence[DuplicatePair]) -> List[DuplicatePair]`
  - `def finding(self, tree: SpecTree, pair: DuplicatePair) -> ClarificationFinding`
  - `def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.generation.agent.agent`: class `GenerationAgents`
  - `WRITER_TEMPLATE: ClassVar[str]`
  - `REVIEWER_TEMPLATE: ClassVar[str]`
  - `WRITER_KIND: ClassVar[AgentKind]`
  - `REVIEWER_KIND: ClassVar[AgentKind]`
  - `RETRY_ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, ticket: str, config: HarnessConfig, routing: Optional[AgentRouting]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def writer_brief(self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]) -> str`
  - `def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str`
  - `async def write(self, task: str, brief: str, specs_folder: str, record: str) -> List[str]`
  - `async def review(self, task: str, brief: str, path: str) -> GenerationVerdict`
- `hscaffold.module.spec.generation.generation`: class `SpecGeneration(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `TICKET: ClassVar[str]`
  - `TRIES_MAX: ClassVar[int]`
  - `EXTRA_PREFIX: ClassVar[str]`
  - `MISSING_ACTION: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, record: Optional[str]=None, folder: Optional[str]=None, adapter: Optional[AiToolAdapter]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def generate(self) -> ExitCode`
- `hscaffold.module.spec.mockup.generation.generation`: class `MockupGeneration`
  - `ANSWER_KEY: ClassVar[str]`
  - `TEMPLATE: ClassVar[str]`
  - `EVERY_PERSONA: ClassVar[str]`
  - `ANSWER_PLACEHOLDER: ClassVar[str]`
  - `KIND: ClassVar[AgentKind]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, config: HarnessConfig, routing: Optional[AgentRouting]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str`
  - `async def generate(self, mockup: Mockup, brief: str) -> str`
- `hscaffold.module.spec.mockup.mockup`: class `SpecMockups(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `DEFAULT_MOCKUPS: ClassVar[str]`
  - `OFF_MESSAGE: ClassVar[str]`
  - `ENTITY_FOLDER: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str]=None, screen: Optional[str]=None, state: Optional[str]=None, persona: Optional[str]=None, interface: Optional[str]=None, force: bool=False, report_format: MockupReportFormat=MockupReportFormat.TEXT, adapter: Optional[AiToolAdapter]=None, browser_path: Optional[str]=None, console: Optional[TerminalConsole]=None, registry: Optional[Registry]=None, logger: Optional[Logger]=None) -> None`
  - `def generated_by(self) -> str`
  - `def mockups_folder(self, config: HarnessConfig) -> str`
  - `def targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]`
  - `def mockups(self) -> ExitCode`

### T9.23

Commits on `origin/develop`: `910a655c5` T9.23: Ticket and rule agent calls on the one-shot call.

- `hscaffold.model.module.rule.efficiency.analyst.analyst`: class `EfficiencyAnalystAnswer(BaseModel)`
  - `report: str`
- `hscaffold.model.module.rule.efficiency.analyst.exception`: re-exports `SEEfficiencyAnalystAnswerInvalidReport`, `SEInvalidEfficiencyAnalystAnswerException`
- `hscaffold.model.module.rule.efficiency.analyst.exception.efficiency_analyst_answer_exceptions`: class `SEInvalidEfficiencyAnalystAnswerException(SEInvalidModelException)`; class `SEEfficiencyAnalystAnswerInvalidReport(SEInvalidEfficiencyAnalystAnswerException)`
- `hscaffold.model.module.rule.efficiency.ticket.exception`: re-exports `SEInvalidTicketFactsException`, `SETicketFactsInvalidAgentTimeS`, `SETicketFactsInvalidCalls`, `SETicketFactsInvalidCost`, `SETicketFactsInvalidDone`, `SETicketFactsInvalidEvents`, `SETicketFactsInvalidPullRequestOpenS`, `SETicketFactsInvalidTicket`, `SETicketFactsInvalidTokens`, `SETicketFactsInvalidUntrustedRuns`
- `hscaffold.model.module.rule.efficiency.ticket.exception.ticket_facts_exceptions`: class `SEInvalidTicketFactsException(SEInvalidModelException)`; class `SETicketFactsInvalidAgentTimeS(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidCalls(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidCost(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidDone(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidEvents(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidPullRequestOpenS(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidTicket(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidTokens(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidUntrustedRuns(SEInvalidTicketFactsException)`
- `hscaffold.model.module.rule.efficiency.ticket.ticket`: class `TicketFacts(BaseModel)`
  - `TICKET_PATTERN: ClassVar[str]`
  - `COST_MIN: ClassVar[float]`
  - `ticket: str`
  - `done: bool`
  - `calls: int`
  - `agent_time_s: Optional[int]`
  - `tokens: Optional[Dict[str, Dict[str, int]]]`
  - `events: List[str]`
  - `pull_request_open_s: Optional[int]`
  - `untrusted_runs: int`
  - `cost: Optional[float]`
- `hscaffold.model.module.ticket.run.integrator.exception`: re-exports `SEIntegratorAnswerInvalidAssumptions`, `SEIntegratorAnswerInvalidBlockedBy`, `SEIntegratorAnswerInvalidProblem`, `SEInvalidIntegratorAnswerException`
- `hscaffold.model.module.ticket.run.integrator.exception.integrator_answer_exceptions`: class `SEInvalidIntegratorAnswerException(SEInvalidModelException)`; class `SEIntegratorAnswerInvalidAssumptions(SEInvalidIntegratorAnswerException)`; class `SEIntegratorAnswerInvalidBlockedBy(SEInvalidIntegratorAnswerException)`; class `SEIntegratorAnswerInvalidProblem(SEInvalidIntegratorAnswerException)`
- `hscaffold.model.module.ticket.run.integrator.integrator`: class `IntegratorAnswer(BaseModel)`
  - `blocked_by: List[str]`
  - `assumptions: List[str]`
  - `problem: Optional[str]`
- `hscaffold.module.rule.efficiency.fact.fact`: class `PhaseFactsReader`
  - `PHASE_PATTERN: ClassVar[str]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, roadmap: Optional[Roadmap]=None, done: Optional[DoneTickets]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def phase(self, text: str) -> str`
  - `def ticket_ids(self, phase: str) -> List[str]`
  - `def journal_calls(self, ticket_id: str, records: List[CallRecord]) -> List[CallRecord]`
  - `def ticket(self, ticket_id: str, done: bool, records: Optional[List[CallRecord]]=None) -> TicketFacts`
  - `async def read(self, phase: str) -> PhaseFacts`
- `hscaffold.module.rule.efficiency.writing.writing`: class `EfficiencyReportWriting(RulesFlow)`
  - `TASK_ID: ClassVar[str]`
  - `TEMPLATE: ClassVar[str]`
  - `ANSWER_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, reader: Optional[PhaseFactsReader]=None, report: Optional[EfficiencyReportFile]=None, checker: Optional[EfficiencyReportCheck]=None, journal: Optional[CallJournal]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def template(self) -> str`
  - `def prompt(self, facts: PhaseFacts, previous: Optional[str], template: str) -> str`
  - `async def analyse(self, prompt: str) -> str`
  - `async def write(self, phase: str) -> ExitCode`
- `hscaffold.module.ticket.agent.agent`: class `TicketAgent`
  - `def __init__(self, root: Path, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, journal: Optional[CallJournal]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def adapter_for(self, config: HarnessConfig) -> AiToolAdapter`
  - `def routing_for(self, config: HarnessConfig, kind: AgentKind) -> AgentRouting`
  - `async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT`
- `hscaffold.module.ticket.agent.request.request`: class `TicketRequestBuilder(AgentRunRequestBuilder)`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def kind_catalog(self) -> AgentKindCatalog`
- `hscaffold.module.ticket.review.agent.agent`: class `ReviewAgent`
  - `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]]`
  - `FULL_FILE: ClassVar[str]`
  - `CONFIRM_FILE: ClassVar[str]`
  - `ATTEMPTS_MAX: ClassVar[int]`
  - `NONE: ClassVar[str]`
  - `def __init__(self, root: Path, agent: Optional[TicketAgent]=None, lens: ReviewLens=ReviewLens.SPECIFICATIONS, logger: Optional[Logger]=None) -> None`
  - `def for_lens(self, lens: ReviewLens) -> ReviewAgent`
  - `def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewPlaceholders`
  - `async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer`
- `hscaffold.module.ticket.run.integration.integration`: class `TicketIntegration`
  - `APPENDED_EVENT: ClassVar[str]`
  - `CONFLICT_EVENT: ClassVar[str]`
  - `FORWARD_EVENT: ClassVar[str]`
  - `GIVEN_EVENT: ClassVar[str]`
  - `GRAPH_EVENT: ClassVar[str]`
  - `TESTS_AGENT: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig]=None, journal: Optional[CallJournal]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def give(self, task_id: str, path: str) -> None`
  - `def take_forwarded(self) -> List[ForwardedChange]`
  - `async def integrate(self, task_ids: List[str]) -> List[HandoffRefusal]`

### T9.26

Commits on `origin/develop`: `62622c8d1` T9.26: The project-management adapters as coroutines.

- `hscaffold.command.board.create`: class `CreateCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `REFRESH_NAME: ClassVar[str]`
  - `REFRESH_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option('--dry-run', help=CreateCommand.DRY_RUN_HELP)]=False) -> None`
  - `def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option('--dry-run', help=CreateCommand.DRY_RUN_HELP)]=False) -> None`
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
- `hscaffold.extension.adapter.http.client`: class `HttpClient(Generic[ErrorT])`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `POLICY_FAMILY: ClassVar[str]`
  - `TIMEOUT_S: ClassVar[float]`
  - `RETRIES_MAX: ClassVar[int]`
  - `RETRY_WAIT_S: ClassVar[float]`
  - `RETRY_WAIT_S_MAX: ClassVar[float]`
  - `CREDENTIAL_CAUSE: ClassVar[str]`
  - `CREDENTIAL_ACTION: ClassVar[str]`
  - `UNREACHABLE_CAUSE: ClassVar[str]`
  - `UNREACHABLE_ACTION: ClassVar[str]`
  - `RATE_CAUSE: ClassVar[str]`
  - `RATE_ACTION: ClassVar[str]`
  - `NOT_JSON_CAUSE: ClassVar[str]`
  - `NOT_JSON_ACTION: ClassVar[str]`
  - `RATE_LIMITED: Type[ErrorT]`
  - `REFUSED: Type[ErrorT]`
  - `UNAUTHORIZED: Type[ErrorT]`
  - `UNREACHABLE: Type[ErrorT]`
  - `def __init__(self, address: str, store: Optional[CredentialStore]=None, timeout_s: Optional[float]=None, retries_max: Optional[int]=None, retry_wait_s: Optional[float]=None, policies: Optional[RetryPolicyFile]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.extension.adapter.pm.github.client.client`: class `GitHubApiClient(ProjectToolClient)`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `RETRY_WAIT_S: ClassVar[float]`
  - `USER_AGENT: ClassVar[str]`
  - `CREDENTIAL_CAUSE: ClassVar[str]`
  - `CREDENTIAL_ACTION: ClassVar[str]`
  - `UNREACHABLE_CAUSE: ClassVar[str]`
  - `UNREACHABLE_ACTION: ClassVar[str]`
  - `RATE_CAUSE: ClassVar[str]`
  - `RATE_ACTION: ClassVar[str]`
  - `QUERY_OPERATION: ClassVar[str]`
  - `QUERY_SUFFIX: ClassVar[str]`
  - `BAD_ANSWER_CAUSE: ClassVar[str]`
  - `BAD_ANSWER_ACTION: ClassVar[str]`
  - `NOT_OBJECT_CAUSE: ClassVar[str]`
  - `NOT_LIST_CAUSE: ClassVar[str]`
  - `def __init__(self, graphql_url: str, rest_url: str, store: Optional[CredentialStore]=None, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def document(self, name: str) -> str`
  - `def names(self) -> List[str]`
  - `async def graphql(self, operation: str, answer: Type[AnswerT], variables: Dict[str, JsonValue]) -> AnswerT`
  - `async def rest(self, operation: str, method: str, path: str, answer: Type[ResourceT], body: Optional[Dict[str, JsonValue]]=None) -> ResourceT`
  - `async def rest_list(self, operation: str, path: str, answer: Type[ResourceT]) -> List[ResourceT]`
- `hscaffold.extension.adapter.pm.github.github`: class `GitHubProjectAdapter(ProjectToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[PmCapability]]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `TOKEN_SCOPES: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `STATUS_FIELD: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `MILESTONE_PAGE: ClassVar[int]`
  - `COMMENTS_PAGE: ClassVar[int]`
  - `KIND_MARKER: ClassVar[str]`
  - `FINGERPRINT_MARKER: ClassVar[str]`
  - `TASK_LINE: ClassVar[str]`
  - `BLOCKED_LINE: ClassVar[str]`
  - `HOSTS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, project: Optional[ProjectManagementConfig]=None, mapping: Optional[ColumnMapping]=None, client: Optional[GitHubApiClient]=None, logger: Optional[Logger]=None) -> None`
  - `def board_url(self) -> Optional[str]`
  - `async def check_access(self) -> Union[AccessCheck, Degradation]`
  - `async def ensure_project(self) -> Union[ProjectBoard, Degradation]`
  - `async def columns(self) -> Union[List[str], Degradation]`
  - `async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]`
  - `async def create_item(self, kind: BoardItemKind, roadmap_id: str, title: str, body: str, labels: List[str], milestone: Optional[str]) -> Union[BoardItem, Degradation]`
  - `async def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]`
  - `async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]`
  - `async def list_items(self) -> List[BoardItem]`
  - `async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]`
  - `async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]`
  - `async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]`
  - `async def ensure_milestone(self, name: str) -> Optional[Degradation]`
  - `async def close_milestone(self, name: str) -> Optional[Degradation]`
  - `async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]`
  - `async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]`
  - `async def unassign(self, tool_id: str) -> Optional[Degradation]`
  - `async def find_account(self, handle: str) -> Optional[ToolAccount]`
  - `async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]`
  - `async def comment(self, tool_id: str, body: str) -> Optional[Degradation]`
  - `async def comments(self, tool_id: str) -> Union[List[str], Degradation]`
  - `async def file_issue(self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind) -> Union[FiledIssue, Degradation]`
- `hscaffold.extension.adapter.pm.gitlab.board.board`: class `GitLabIssueBoard`
  - `BOARD_NAME: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `def __init__(self, client: GitLabIssueClient, logger: Optional[Logger]=None) -> None`
  - `def address(self) -> Optional[str]`
  - `async def columns(self, operation: str) -> List[str]`
  - `async def url(self, operation: str) -> str`
  - `async def ensure_labels(self, operation: str, labels: List[str]) -> List[ToolLabel]`
  - `async def ensure(self, operation: str, mapping: Optional[ColumnMapping]=None) -> ProjectBoard`
- `hscaffold.extension.adapter.pm.gitlab.client.client`: class `GitLabIssueClient(ProjectToolClient)`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `DEFAULT_SITE: ClassVar[str]`
  - `API_PATH: ClassVar[str]`
  - `TOKEN_HEADER: ClassVar[str]`
  - `PAGE_SIZE_ITEMS: ClassVar[int]`
  - `RETRY_WAIT_S: ClassVar[float]`
  - `UNREACHABLE_ACTION: ClassVar[str]`
  - `NOT_JSON_ACTION: ClassVar[str]`
  - `NO_PROJECT_CAUSE: ClassVar[str]`
  - `NO_PROJECT_ACTION: ClassVar[str]`
  - `BAD_ID_CAUSE: ClassVar[str]`
  - `BAD_ID_ACTION: ClassVar[str]`
  - `REFUSED_CAUSE: ClassVar[str]`
  - `REFUSED_ACTION: ClassVar[str]`
  - `FORBIDDEN_CAUSE: ClassVar[str]`
  - `NOT_LIST_CAUSE: ClassVar[str]`
  - `NOT_OBJECT_CAUSE: ClassVar[str]`
  - `BAD_ANSWER_CAUSE: ClassVar[str]`
  - `def __init__(self, site: Optional[str]=None, project: Optional[str]=None, store: Optional[CredentialStore]=None, retry_wait_s: Optional[float]=None, timeout_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `def project_path(self, operation: str, path: str='') -> str`
  - `def issue_path(self, operation: str, tool_id: str, path: str='') -> str`
  - `async def request(self, operation: str, method: str, path: str, answer: Type[AnswerT], query: Optional[Dict[str, str]]=None, body: Optional[Dict[str, JsonValue]]=None) -> AnswerT`
  - `async def send(self, operation: str, method: str, path: str, body: Optional[Dict[str, JsonValue]]=None) -> None`
  - `async def get_all(self, operation: str, path: str, item: Type[AnswerT], query: Optional[Dict[str, str]]=None) -> List[AnswerT]`
  - `async def details(self, operation: str) -> GitLabProject`
- `hscaffold.extension.adapter.pm.gitlab.gitlab`: class `GitLabIssueAdapter(ProjectToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[PmCapability]]`
  - `TOKEN_SCOPES: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `FINGERPRINT_MARKER: ClassVar[str]`
- … 584 more line(s) left out: read the files above.

### T9.27

Commits on `origin/develop`: `f675b1abe` T9.27: The other runnables: telemetry, the QA proxy probe and the packaging commands.

- `hscaffold.core.packaging.listing.factory.factory`: class `RegistryListingFactory(RunnableFactory[RegistryListing])`
  - `def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> RegistryListing`
- `hscaffold.core.packaging.listing.listing`: class `RegistryListing(AsyncRunnable)`
  - `def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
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
- `hscaffold.module.qa.runner.doctor.probe.factory.factory`: class `ProxyProbeFactory(RunnableFactory[ProxyProbe])`
  - `def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> ProxyProbe`
- `hscaffold.module.qa.runner.doctor.probe.probe`: class `ProxyProbe(AsyncRunnable)`
  - `def __init__(self, proxy_host: str, proxy_port: int, host: str, port: int, timeout_s: float, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.telemetry.telemetry`: class `Telemetry`
  - `SWITCH_VARIABLE: ClassVar[str]`
  - `OFF_VALUES: ClassVar[Tuple[str, ...]]`
  - `COLLECTOR_VARIABLE: ClassVar[str]`
  - `SCHEMES: ClassVar[Tuple[str, ...]]`
  - `OWN_COMMAND: ClassVar[str]`
  - `EXAMPLE_COMMAND: ClassVar[str]`
  - `def __init__(self, project: Optional[Path]=None, home: Optional[Path]=None, environment: Optional[Mapping[str, str]]=None, console: Optional[TerminalConsole]=None, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def build_event(self, command: str, code: int) -> TelemetryEvent`
  - `def collector(self) -> Optional[str]`
  - `def is_active(self) -> bool`
  - `def record_command(self, name: Optional[str]) -> None`
  - `def guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode`
  - `def turn_on(self) -> None`
  - `def turn_off(self) -> None`
- `hscaffold.module.telemetry.worker.factory.factory`: class `TelemetryWorkerFactory(RunnableFactory[TelemetryWorker])`
  - `def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float]=None, event_count: Optional[int]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> TelemetryWorker`
- `hscaffold.module.telemetry.worker.worker`: class `TelemetryWorker(Runnable)`
  - `def __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float]=None, event_count: Optional[int]=None, logger: Optional[Logger]=None) -> None`
  - `def initialize(self) -> None`
  - `def run(self) -> None`
  - `def close(self) -> None`

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `tests.convention.scanner.lifecycle.async_test.AsyncTestScanner` (`tests/convention/scanner/lifecycle/async_test.py`): `tests/convention/catalog/rule_catalog.py`
- `tests.convention.scanner.lifecycle.process.ProcessScanner` (`tests/convention/scanner/lifecycle/process.py`): `tests/convention/catalog/rule_catalog.py`
- `tests.convention.scanner.lifecycle.runnable.RunnableScanner` (`tests/convention/scanner/lifecycle/runnable.py`): `tests/convention/catalog/rule_catalog.py`
- `tests.convention.scanner.lifecycle.runnable_factory.RunnableFactoryScanner` (`tests/convention/scanner/lifecycle/runnable_factory.py`): `tests/convention/catalog/rule_catalog.py`
- `tests.convention.scanner.lifecycle.task_node.TaskNodeScanner` (`tests/convention/scanner/lifecycle/task_node.py`): `tests/convention/catalog/rule_catalog.py`
