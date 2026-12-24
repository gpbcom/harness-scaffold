# T7.05: Code conventions inferred by an agent

**Status:** ✅ Done

## Roadmap

- **Ticket:** [T7.05](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S20](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20), no fixed dates (sprints are ordering groups): the inference, the review, the installation, the screen specifications and the importers
- **Epic:** [E7.1 Extraction](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the scan, then one extractor per source of D11, all producing the same extracted-rule model with its sources

## What it delivers

- A read-only agent, started through the AI coding tool adapter, that proposes the conventions the code follows without a written rule, in `src/hscaffold/module/adoption/inference/` with tests in `tests/module/adoption/inference/`, as [UC-F2-05 Infer the code conventions with an agent](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md) states.
- Each inferred convention becomes a rule of status `proposed`, marked "(Proposed)", with at least one existing file and line as evidence, as [BR-F2-03 An inferred convention stays "(Proposed)" until confirmed](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md) states.
- The agent run has only read, search and list tools, a write attempt fails the run, and the folder is checked unchanged by its hash afterwards, as [BR-F2-06 The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md) states.
- The agent is started through the adapter of the project's AI coding tool in its headless mode, and no code of the module names a tool, as [REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) states and as [AI coding tool interface](../../technical/interfaces/ai-tool.md#operations) provides with `headless_command` and `read_output`.
- The engine, not the agent, creates the rules; a convention that restates an extracted rule adds its evidence as a source of that rule, as [UC-F2-05 Infer the code conventions with an agent](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md) states in its main flow, steps 5 to 7.

### Added on 2026-12-21: no raw dictionary returned by a public method

- The person added this deliverable to T7.05 on 2026-12-21: "Returning raw dictionaries (example: Dict[str, JsonValue]) is forbidden in publicly exposed methods. Create Pydantic models for this. Add these tasks to an ongoing ticket. It MUST be enforced project wide."
- **Scope of the rule:** a public method (its name does not start with `_`; dunders are public) of any class in `src/hscaffold/`, sync or async, `@property` and `@staticmethod` included, whose return annotation holds `Dict`, `dict`, `Mapping`, `MutableMapping`, `DefaultDict` or `OrderedDict` anywhere: inside `Optional`, `List`, `Tuple` or `Union`, in a string annotation, and as a dictionary of models (`Dict[str, CreditBudget]`). Pydantic's `field_validator`, `model_validator`, `field_serializer` and `model_serializer` methods, and the names of `FORCED_ANNOTATIONS` in `tests/convention/helpers.py`, are exempt. Parameters, fields and private methods may still hold a dictionary. `tests/` and the bootstrap harness are not covered, as for `no-classmethod` and `print-call`.
- **Enforcement:** the convention rule `public-raw-dict`, its scanner `tests/convention/scanner/annotation/raw_dict.py`, its broken fixture `tests/convention/fixtures/public-raw-dict/`, its row in the rules table of `AGENT.md` and of `tests/convention/README.md`.
- **The methods that return a dictionary today** (52 public methods in 33 files of `origin/develop` on 2026-12-21, and `FolderDigest.snapshot` of this ticket's own K10) return Pydantic models, lists of models or a value of an existing model instead, with their callers and their tests. A request body is built where it is sent, by a private helper of the adapter that sends it. The three generic transports, `GitHubApiClient.graphql` (with its `rest` call), `LinearGraphqlClient.execute` and `GitLabIssueClient.get_all` (with its `request`), are included: each becomes generic over the answer model it is given (`AnswerT` bound to a Pydantic base), with one answer model per GraphQL document or REST resource kind, and every caller reads the model. No method is hidden behind a private name while another class still calls it, and no model only wraps a dictionary.


### Added on 2026-12-22: six newer public methods return models

- The person asked on 2026-12-22, while reviewing T8.05: "No dictionary returned for Publicly exposed methods (example: Dict[FindingKind, Dict[str, int]]). Create Pydantic Models instead."
- `VerdictTally.counts`, `SpecSource.texts`, `CitingPairs.citations`, `TeamApprovers.by_kind`, `ReviewAgent.values` and `ReviewFixRound.owners`, written after this ticket was planned, return Pydantic models or lists of them, with their callers and their tests. The verdict file and the review prompt do not change.

### Added on 2026-12-23: packaging/ too, and the sixteen newer public methods

- The person asked on 2026-12-23: "No raw dictionnaries returns are allowed in publicly exposed methods (example herre: packaging/release/summary.py). MAke sure this rule is enforced project wise. Take a ticket which is still in implementation phase to add this task."
- Asked the same day, the person chose Pydantic models in `packaging/` too, the packaging scripts made able to import them, with the workflow changes this needs and the pull request merged by the person; `tests/` and the bootstrap harness stay outside the rule.
- **Scope of the rule:** `public-raw-dict` reads `packaging/` beside `src/hscaffold/`.
- **The methods that return a dictionary today:** `ReleaseSummary.states`, `HomebrewFormula.archives`, `WingetManifest.files`, `ScoopManifest.data`, `DistributionMetadata.headers` and `scripts`, `RegistryListingEntry.listing`, `ToolEnvironment.listing`, `ScreenCoverage.items`, `DataModelPages.sections`, `ApprovalGuard.holders`, `TicketTimings.totals`, `AgentRouting.routes`, `DeadlockFinder.partners` and `IssueFormRender.render` return Pydantic models or lists of them, with their callers and their tests. The files the packaging scripts write do not change.

## Features, use cases and business rules

- [📝 UC-F2-05 Infer the code conventions with an agent](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md)
- [📏 BR-F2-03 An inferred convention stays "(Proposed)" until confirmed](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)
- [📏 BR-F2-06 The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [🗃️ E-F2-01 Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02 Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)
- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)

## Technical pages it builds on

- [AI coding tool interface](../../technical/interfaces/ai-tool.md#operations): `headless_command`, `read_output` and `check_available` are the calls through which the agent is started, read back and found available.
- [Architecture](../../technical/architecture.md#the-six-layers): the `module` layer holds the `adoption` feature and uses only the layers below it.
- [Repository layout](../../technical/layout.md): `src/hscaffold/module/adoption/` and `tests/module/adoption/` are where the inference module and its tests sit.

## Screens touched

- ➖ No screen: the roadmap row names none, and UC-F2-05 only shows the notice on S-F2-01 and the proposed rules on S-F2-02, which T7.01 and T7.06 build.

## Budgets touched

- [🔐 Security](../../specs/05-non-functional/security.md#statement): NFR-SEC-06 says what reads must not run, and the planner and the reviewer have read-only tools; the inference agent has read-only tools too, and files that match known secret files are excluded from its reading.

## Acceptance criteria

1. **Given** a sample whose code follows a naming habit no rule states, **when** the step runs, **then** a rule marked "(Proposed)" exists with at least one existing file as evidence. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
2. **Given** an agent forced to write a file, **when** the step runs, **then** the run fails, the folder hash is unchanged and no inferred rule is created. ([📏 BR-F2-06](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
3. **Given** an agent run, **when** its command is built, **then** its tool limits allow only reading, searching and listing, and a write or shell tool is refused before the run starts. ([📏 BR-F2-06](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
4. **Given** an answer that names a file or a line which does not exist, **when** the step runs, **then** that convention is dropped and logged. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
5. **Given** an answer that claims a rule is "confirmed", **when** the rule is created, **then** its status is still `proposed`. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
6. **Given** a convention that restates an extracted rule, **when** the step runs, **then** one rule exists with both sources. ([📏 BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
7. **Given** inference switched off, or no AI coding tool available or signed in, **when** `hscaffold adopt` runs, **then** no agent starts, the report says why, and the three other sources are kept. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
8. **Given** an answer that is not structured data, **when** the step runs, **then** it is retried once and then skipped with the reason. ([📏 BR-F2-06](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
9. **Given** a run with no terminal, **when** the step runs, **then** the inferred rules are created as `proposed` and none is installed without confirmation. ([📏 BR-F2-03](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [📝 UC-F2-05](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md))
10. **Given** every file of `src/hscaffold/`, **when** `uv run pytest tests/convention -n 2` runs with the rule `public-raw-dict`, **then** no public method returns a dictionary, the rule's broken fixture fails it exactly once and `fixtures/clean/` passes it. (The person's request of 2026-12-21, recorded under "What it delivers".)

## Out of scope

- The scan and the extracted-rule and rule-source models, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of the three deterministic sources, see [T7.02](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), [T7.03](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) and [T7.04](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The review screen, the merging of rules found by several sources and non-interactive mode, see [T7.06](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The installation with backups and the adoption report, see [T7.07](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- Cost limits of the run, which wait for [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md).

## Assumptions

- The keys `rules.adoption.inference.enabled` and `rules.adoption.inference.ai-tool` are Proposed in UC-F2-05; the ticket takes their defaults (`true`, and the first AI coding tool that supports headless runs).
- The cost limits of the run wait for Q11, so only the AI tool's own limits and the orchestrator's time limit apply.
- The exclusion of secret files (`.env`, key files) from the agent's reading is Proposed in UC-F2-05 and BR-F2-06; it is built as the most conservative option.
- One agent run per top-level folder of a large repository is Proposed in UC-F2-05 and is not built here; one run reads the whole project.
- The roadmap row names the agent's tool limits only as "no write tool"; the read, search and list tools are those of UC-F2-05, step 2.
- The orchestrator's timeout key `orchestrator.agent-timeout-s` is Proposed in REQ-T06-02, and is used as it stands.
- The rule `public-raw-dict` covers only `src/hscaffold/` and only the return annotations of public methods, the narrowest reading of the person's request of 2026-12-21 that still covers every publicly exposed method; Pydantic validators and serializers are exempt, since Pydantic sets what they return.
- A settings file of an AI coding tool (`SettingsFile`) and a JSON Schema (`FleetContract.schema`) are open JSON documents: `SettingsFile` keeps only its file-level public methods, and `FleetContract.schema` returns the schema's JSON text, since a model of an open document would only wrap a dictionary.
- The person decided on 2026-12-21 that the three generic transports, `GitHubApiClient.graphql`, `LinearGraphqlClient.execute` and `GitLabIssueClient.get_all`, are fixed in this ticket with no exemption: each becomes generic over the answer model it is given, with one Pydantic answer model per GraphQL document or REST resource kind.
