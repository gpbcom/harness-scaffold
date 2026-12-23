# 🎫 T5.16: One model catalogue per provider, and generic reasoning levels

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.16 turns the hard-coded TIER_MODELS of the four T5.02 adapters into one model catalogue per provider, and adds generic reasoning levels. The plan has 15 tasks.

What gets built:
- **Models:** `ModelEntry`, `ReasoningSetting`, `ProviderCatalog` and the `ReasoningKind`/`ReasoningLevel` enums go in `src/hscaffold/model/catalog/`.
- **Reader and data:** `ProviderCatalogFile` reads the catalogues, kept as YAML in `src/hscaffold/catalog/data/`: anthropic, openai, google and cursor. Every turn limit, context and price is `not-known`.
- **Adapter base:** in `tool.py`, `model_for_tier` now reads the catalogue, and the base gains `catalog()`, `setting_for_reasoning()` and `lacks_for(request)`. It also reports `reasoning-levels` and `turn-limit` as lacks for any adapter that declares neither capability.
- **The four adapters:** they keep today's models. Claude Code passes `--effort` and `--max-turns`; Codex passes `-c model_reasoning_effort=...`. Gemini CLI and Cursor report both lacks.
- **Request:** `AgentRequest` gains the optional `reasoning` and `max_turns` that I-T06-01 lists, so the contract suite can build a command for every tier and level. A request without them builds today's command (D47).

Waves:
- **Wave 1 (7 test-writers, K01 to K07):** the model tests; the `AdapterCapability` and `AgentRequest` changes; the reader and data; the adapter base, including the updated Antigravity lack list; the new contract suite in `tests/contract/ai/catalog/`; the per-adapter tests for Claude Code and Codex; then Gemini and Cursor.
- **Wave 2 (K08):** the models.
- **Wave 3 (K09, K10):** the enum and request changes; the reader and data.
- **Wave 4 (K11):** `tool.py`.
- **Wave 5 (K12, K13):** Claude Code and Codex; Gemini and Cursor.
- **Wave 6 (K14, K15, doc-writers):** the four adapter READMEs; the new catalog READMEs and `tests/contract/README.md`.

The container READMEs are left to `integrate`. No other ticket holds a file this plan uses, and `pyproject.toml` and `uv.lock` are not touched.

## 🧐 Assumptions

- The `catalogues` pin in `harness.yaml` and `ai-tools[].tiers` are Proposed in REQ-T05-10 and BR-F5-10; the roadmap row does not list them, so this ticket does not build the pin and keeps today's per-tool tier override as it is.
- Fetching and previewing a newer catalogue (criterion 6 of REQ-T05-10) belongs to the `workflow update` command of T5.19, not to this ticket.
- The settings each provider's reasoning level maps to (values of the effort, reasoning effort or thinking budget) are not stated by the specifications; the most conservative choice is taken, to be confirmed by the owner.
- Prices and contexts of models the specifications do not give are `not known`, none is invented.
- The new packages are named catalog (src/hscaffold/catalog/, src/hscaffold/model/catalog/, tests/contract/ai/catalog/), not catalogue as TICKET.md writes it. This matches AGENT.md (identifiers use catalog, folder names are one word) and the ticket areas in planner-facts.md. Prose still writes catalogue.
- The catalogues are YAML data in src/hscaffold/catalog/data/<provider>.yaml, shipped by uv_build as package data like the adapter templates, so pyproject.toml and uv.lock do not change.
- Providers per adapter: claude-code -> anthropic, codex -> openai, gemini -> google, cursor -> cursor. Cursor's catalogue has its single model 'default' and no reasoning setting.
- Reasoning values, the most conservative choice as TICKET.md allows, to be confirmed by the owner: Anthropic effort low/medium/high; OpenAI reasoning effort low/medium/high; Google thinking budget 1024/8192/24576 tokens.
- How the command line carries the new settings is not stated by the specifications. The plan assumes Claude Code takes '--effort <value>' and '--max-turns <n>', and Codex takes '-c model_reasoning_effort=<value>' with no turn option. Gemini CLI and Cursor pass neither and report the lacks reasoning-levels and turn-limit. These arguments only appear when a request sets reasoning or max_turns, so today's runs are unchanged (D47).
- Gemini's setting_for_reasoning still returns the Google thinking budget from the catalogue (acceptance criterion 2), even though the Gemini CLI cannot pass it. lacks() therefore lists reasoning-levels for the tool.
- Every turn limit, context and price in the first catalogues is not-known (TICKET.md assumption): none is invented.
- AgentRequest gains the optional reasoning and max_turns fields of I-T06-01. These files are outside the ticket's listed areas, but acceptance criterion 5 needs a request per level, and planner-facts.md shows no open ticket holding them.
- AdapterCapability gains reasoning-levels and turn-limit (the names REQ-T05-07 proposes). The base class derives these two lacks for any adapter that declares neither capability, as the Versioning section of I-T05-01 describes. So Antigravity lists them without a source change. Its test, the Codex, Gemini and Cursor lack tests and the AdapterCapability enum test are updated. The T5.02 contract suite in tests/contract/ai/ stays unchanged, because AgentRun reports only its RUN_CAPABILITIES.
- Antigravity keeps its own TIER_MODELS: TICKET.md names only the four T5.02 adapters for catalogues.
- AgentRun does not yet add lacks_for(request) to AgentResult. The adapter reports and logs the degradation (acceptance criterion 4); feeding it into the run journal is left to the orchestrator tickets.
- The 'catalogues' pin in harness.yaml, ai-tools[].tiers and 'hscaffold workflow update' are not built (TICKET.md assumptions, T5.19).
- Container READMEs (src/hscaffold/README.md, src/hscaffold/adapter/README.md, src/hscaffold/adapter/ai/README.md, src/hscaffold/model/README.md, tests/README.md) belong to no task: ticket_tree.py integrate redraws them (TKT-29). The new src/hscaffold/model/catalog/ gets a README as a new package, although src/hscaffold/model/ai/ has none.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08) | 1 of 1 |
| 3 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 4 | [K11](#k11) | 1 of 1 |
| 5 | [K12](#k12), [K13](#k13) | 2 of 2 |
| 6 | [K14](#k14), [K15](#k15) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests for the catalogue models (enums, ModelEntry, ReasoningSetting, ProviderCatalog) | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests for the new capabilities and the reasoning and turn fields of AgentRequest | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests for ProviderCatalogFile and the packaged catalogues | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests for the catalogue, reasoning and lack methods of the AiToolAdapter base | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Contract suite over every catalogue tier and reasoning level | 🧪 test-writer | none | [K12](#k12), [K13](#k13), [K15](#k15) |
| 1 | [K06](#k06) Tests for the Claude Code and Codex adapters on their catalogues | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K07](#k07) Tests for the Gemini CLI and Cursor adapters on their catalogues | 🧪 test-writer | none | [K13](#k13) |
| 2 | [K08](#k08) Catalogue models: ReasoningKind, ReasoningLevel, ModelEntry, ReasoningSetting, ProviderCatalog | 🐍 implementer | [K01](#k01) | [K09](#k09), [K10](#k10), [K15](#k15) |
| 3 | [K09](#k09) AdapterCapability reasoning-levels and turn-limit, and AgentRequest reasoning and max_turns | 🐍 implementer | [K02](#k02), [K08](#k08) | [K11](#k11) |
| 3 | [K10](#k10) ProviderCatalogFile and the four first catalogues as data | 🐍 implementer | [K03](#k03), [K08](#k08) | [K11](#k11), [K15](#k15) |
| 4 | [K11](#k11) AiToolAdapter reads the catalogue, gives the reasoning setting and reports the lacks | 🐍 implementer | [K04](#k04), [K09](#k09), [K10](#k10) | [K12](#k12), [K13](#k13), [K15](#k15) |
| 5 | [K12](#k12) Claude Code and Codex adapters on the anthropic and openai catalogues | 🐍 implementer | [K05](#k05), [K06](#k06), [K11](#k11) | [K14](#k14), [K15](#k15) |
| 5 | [K13](#k13) Gemini CLI and Cursor adapters on the google and cursor catalogues | 🐍 implementer | [K05](#k05), [K07](#k07), [K11](#k11) | [K14](#k14), [K15](#k15) |
| 6 | [K14](#k14) READMEs of the Claude Code, Codex, Gemini CLI and Cursor adapters | 📝 doc-writer | [K12](#k12), [K13](#k13) | none |
| 6 | [K15](#k15) READMEs of the catalog packages and of the contract suite | 📝 doc-writer | [K05](#k05), [K08](#k08), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests for the catalogue models (enums, ModelEntry, ReasoningSetting, ProviderCatalog)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests for the new capabilities and the reasoning and turn fields of AgentRequest"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests for ProviderCatalogFile and the packaged catalogues"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests for the catalogue, reasoning and lack methods of the AiToolAdapter base"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Contract suite over every catalogue tier and reasoning level"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests for the Claude Code and Codex adapters on their catalogues"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests for the Gemini CLI and Cursor adapters on their catalogues"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Catalogue models: ReasoningKind, ReasoningLevel, ModelEntry, ReasoningSetting, ProviderCatalog"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>AdapterCapability reasoning-levels and turn-limit, and AgentRequest reasoning and max_turns"]:::implementer
    K10["K10 · 🐍 implementer<br/>ProviderCatalogFile and the four first catalogues as data"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>AiToolAdapter reads the catalogue, gives the reasoning setting and reports the lacks"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Claude Code and Codex adapters on the anthropic and openai catalogues"]:::implementer
    K13["K13 · 🐍 implementer<br/>Gemini CLI and Cursor adapters on the google and cursor catalogues"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>READMEs of the Claude Code, Codex, Gemini CLI and Cursor adapters"]:::doc_writer
    K15["K15 · 📝 doc-writer<br/>READMEs of the catalog packages and of the contract suite"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K08 --> K09
  K03 --> K10
  K08 --> K10
  K04 --> K11
  K09 --> K11
  K10 --> K11
  K05 --> K12
  K06 --> K12
  K11 --> K12
  K05 --> K13
  K07 --> K13
  K11 --> K13
  K12 --> K14
  K13 --> K14
  K05 --> K15
  K08 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests for the catalogue models (enums, ModelEntry, ReasoningSetting, ProviderCatalog)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/catalog/test_enums.py`
- `tests/model/catalog/entry/test_entry.py`
- `tests/model/catalog/setting/test_setting.py`
- `tests/model/catalog/provider/test_provider.py`

**Done when:** `uv run ruff check tests/model/catalog` and `uv run ruff format --check tests/model/catalog` pass, and `uv run pytest tests/model/catalog -n 2` collects every test file and fails only because the hscaffold.model.catalog modules of K08 do not exist yet.

**Brief:**

Write the tests, first, of the new Pydantic models of one provider's model catalogue in src/hscaffold/model/catalog/, exactly as the interface pins them. Specification: REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 and 2: a catalogue maps each tier (strong, mid, light) to a model and each reasoning level (low, medium, high) to the provider's own setting (an effort, a reasoning effort or a thinking budget), and holds each model's turn limit, context and price per token, a figure it does not know being `not known`. Also BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): tiers and levels are generic words, and a catalogue is data.

What to write:
- tests/model/catalog/test_enums.py: one TestEnums class: every member of ReasoningKind and ReasoningLevel with its kebab-case value, @unique, values without underscore, and the enums of the file sorted by name.
- tests/model/catalog/entry/test_entry.py: TestModelEntry with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also check that "not-known" becomes None for every figure, that kebab-case keys (turn-limit, context-tokens, input-usd-per-token, output-usd-per-token) and field names are both accepted, that a bool, a negative price, a turn limit or context below 1, and an empty name are refused with their own exception (parametrize), and that the model is frozen.
- tests/model/catalog/setting/test_setting.py: TestReasoningSetting with the six model tests, members and values accepted, bad level, kind or value refused with their exceptions.
- tests/model/catalog/provider/test_provider.py: TestProviderCatalog with the six model tests, plus the cross-field rules: reasoning without a reasoning-kind, a reasoning-kind with fewer than three levels -> SEProviderCatalogReasoningMismatch; a tier whose model has no models entry -> SEProviderCatalogTierWithoutModel; duplicate model names -> SEProviderCatalogInvalidModels; a missing tier -> SEProviderCatalogInvalidTiers; a non-kebab provider -> SEProviderCatalogInvalidProvider; an int reasoning value 1024 becomes "1024"; a numeric version is refused.

Rules: AGENT.md "Tests" (one Test&lt;Subject> class per file, no __init__.py, sentence-named tests, pytest.raises with the specific exception, no mocks), British English. Import the exceptions from their exception packages. The tests fail until K08 creates the modules: that is expected.

Interface (the tests and the code meet on it): Module src/hscaffold/model/catalog/enums.py (new):
- @unique class ReasoningKind(StrEnum): EFFORT = "effort", REASONING_EFFORT = "reasoning-effort", THINKING_BUDGET = "thinking-budget".
- @unique class ReasoningLevel(StrEnum): LOW = "low", MEDIUM = "medium", HIGH = "high".
(ReasoningKind comes first: the enums of the file are sorted by name.)

Module src/hscaffold/model/catalog/entry/entry.py (new):
- class ModelEntry(pydantic.BaseModel): one model of a provider's catalogue.
  model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_name=True)
  ClassVars: NOT_KNOWN: ClassVar[str] = "not-known"; TURN_LIMIT_MIN: ClassVar[int] = 1; CONTEXT_TOKENS_MIN: ClassVar[int] = 1; PRICE_MIN: ClassVar[float] = 0.0
  Fields (YAML key in brackets), each with Field(description=...) and a validate_&lt;field> mode="before" validator:
  - name: str [name]: required, a stripped non-empty string, else SEModelEntryInvalidName
  - turn_limit: Optional[int] = None [turn-limit]: an int >= TURN_LIMIT_MIN, never a bool; None or "not-known" give None; else SEModelEntryInvalidTurnLimit
  - context_tokens: Optional[int] = None [context-tokens]: an int >= CONTEXT_TOKENS_MIN, never a bool; None or "not-known" give None; else SEModelEntryInvalidContextTokens
  - input_usd_per_token: Optional[float] = None [input-usd-per-token]: an int or float >= PRICE_MIN, never a bool, returned as a float; None or "not-known" give None; else SEModelEntryInvalidPrice
  - output_usd_per_token: Optional[float] = None [output-usd-per-token]: same rule, else SEModelEntryInvalidPrice
  None means the figure is not known.
- Exceptions in src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py, re-exported by src/hscaffold/model/catalog/entry/exception/__init__.py in a sorted __all__: SEInvalidModelEntryException(SEInvalidModelException of hscaffold.exception) first, then SEModelEntryInvalidContextTokens, SEModelEntryInvalidName, SEModelEntryInvalidPrice, SEModelEntryInvalidTurnLimit, each a subclass of SEInvalidModelEntryException built with (cause: str, action: str).

Module src/hscaffold/model/catalog/setting/setting.py (new):
- class ReasoningSetting(BaseModel): the provider's own setting for one reasoning level. model_config = ConfigDict(extra="forbid", frozen=True)
  - level: ReasoningLevel: a member or its value, else SEReasoningSettingInvalidLevel
  - kind: ReasoningKind: a member or its value, else SEReasoningSettingInvalidKind
  - value: str: a stripped non-empty string, else SEReasoningSettingInvalidValue
- Exceptions in src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidReasoningSettingException(SEInvalidModelException), SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue, built with (cause: str, action: str).

Module src/hscaffold/model/catalog/provider/provider.py (new):
- class ProviderCatalog(BaseModel): the model catalogue of one provider. model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_name=True)
  - provider: str [provider]: a non-empty kebab-case id (lowercase letters, digits and single hyphens), else SEProviderCatalogInvalidProvider
  - version: str [version]: a stripped non-empty string, a number refused, else SEProviderCatalogInvalidVersion
  - reasoning_kind: Optional[ReasoningKind] = None [reasoning-kind]: a member, its value or None, else SEProviderCatalogInvalidReasoningKind
  - tiers: Dict[AgentTier, str] [tiers]: AgentTier of hscaffold.model.run.agent.enums (STRONG "strong", MID "mid", LIGHT "light"), members or values as keys; exactly the three tiers, each a stripped non-empty model name; else SEProviderCatalogInvalidTiers
  - reasoning: Dict[ReasoningLevel, str] = {} (default_factory=dict) [reasoning]: None gives {}; keys ReasoningLevel members or values; values non-empty strings or ints (an int, never a bool, becomes its decimal string: 1024 gives "1024"); else SEProviderCatalogInvalidReasoning
  - models: List[ModelEntry] [models]: a list of ModelEntry or mappings validated by ModelEntry, with unique names, else SEProviderCatalogInvalidModels
  - @model_validator(mode="after"): reasoning_kind None with a non-empty reasoning, or reasoning_kind set with reasoning not holding exactly the three levels, raises SEProviderCatalogReasoningMismatch; a model named in tiers with no entry in models raises SEProviderCatalogTierWithoutModel.
- Exceptions in src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidProviderCatalogException(SEInvalidModelException) first, then SEProviderCatalogInvalidModels, SEProviderCatalogInvalidProvider, SEProviderCatalogInvalidReasoning, SEProviderCatalogInvalidReasoningKind, SEProviderCatalogInvalidTiers, SEProviderCatalogInvalidVersion, SEProviderCatalogReasoningMismatch, SEProviderCatalogTierWithoutModel, built with (cause: str, action: str).

### <a id="k02"></a>K02: Tests for the new capabilities and the reasoning and turn fields of AgentRequest

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/ai/test_enums.py`
- `tests/model/run/agent/request/test_request.py`

**Done when:** `uv run ruff check tests/model/ai/test_enums.py tests/model/run/agent/request/test_request.py` passes, and `uv run pytest tests/model/ai/test_enums.py tests/model/run/agent/request/test_request.py -n 2` fails only on the new members and fields K09 adds.

**Brief:**

Update two existing test files, first, for the model changes the interface pins.

1. tests/model/ai/test_enums.py: AdapterCapability gains REASONING_LEVELS = "reasoning-levels" and TURN_LIMIT = "turn-limit", the capability names REQ-T05-07 criterion 1 gives (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md). Extend the table of the existing class to the 12 members and keep every other test as it is.
2. tests/model/run/agent/request/test_request.py: AgentRequest gains the optional reasoning and max_turns that I-T06-01 lists (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) turns these into the provider's setting. Add to the existing TestAgentRequest class:
   - both default to None, and a request built without them equals today's (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md);
   - a ReasoningLevel member or its value is accepted;
   - a bad level gives SEAgentRequestInvalidReasoning;
   - max_turns of 1 or more is accepted, and 0, a negative number, a bool, a float or a string give SEAgentRequestInvalidMaxTurns (parametrize);
   - the six model tests still cover the new fields: extend the full construction and the round trip.

Keep every existing test unchanged. Rules: AGENT.md "Tests". The new tests fail until K09 lands; the ReasoningLevel import needs K08.

Interface (the tests and the code meet on it): src/hscaffold/model/ai/enums.py: AdapterCapability gains two members after STRUCTURED_OUTPUT: REASONING_LEVELS = "reasoning-levels" and TURN_LIMIT = "turn-limit" (12 members in all, each listed under Attributes:). FileKind is unchanged.

src/hscaffold/model/run/agent/request/request.py: AgentRequest (extra="forbid", frozen=True; fields task_id, tier, prompt, tools, worktree and timeout_s unchanged) gains, after timeout_s:
- TURNS_MIN: ClassVar[int] = 1
- reasoning: Optional[ReasoningLevel] = Field(default=None, description=...): ReasoningLevel of hscaffold.model.catalog.enums (LOW "low", MEDIUM "medium", HIGH "high"). A member or its value is accepted and None stays None; anything else raises SEAgentRequestInvalidReasoning (validator validate_reasoning, mode="before").
- max_turns: Optional[int] = Field(default=None, description=...): an int >= TURNS_MIN, never a bool. None stays None; anything else raises SEAgentRequestInvalidMaxTurns (validator validate_max_turns, mode="before").
A request built without them equals today's request (D47).
Exceptions: src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py gains SEAgentRequestInvalidMaxTurns and SEAgentRequestInvalidReasoning, subclasses of SEInvalidAgentRequestException built with (cause: str, action: str), placed in name order after the base. src/hscaffold/model/run/agent/request/exception/__init__.py re-exports them in its sorted __all__.

### <a id="k03"></a>K03: Tests for ProviderCatalogFile and the packaged catalogues

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/catalog/provider/test_file.py`

**Done when:** `uv run ruff check tests/catalog` passes and `uv run pytest tests/catalog -n 2` collects the tests and fails only because hscaffold.catalog of K10 does not exist yet.

**Brief:**

Write the tests, first, of the reader of the provider catalogues and of the four packaged catalogues, as the interface pins them. Specification: REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 to 3: each adapter's TIER_MODELS becomes the first catalogue of its provider, with the same models, and a figure it does not know is not-known. Also D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): a catalogue is data, one per provider.

Write one TestProviderCatalogFile class in tests/catalog/provider/test_file.py:
- path() joins the folder and &lt;provider>.yaml.
- providers() lists the sorted stems, and [] for a missing folder.
- A valid YAML written to tmp_path is read into a ProviderCatalog, with kebab-case keys and not-known figures giving None.
- Refusals, each with its own exception (parametrize where one behaviour): a missing file gives SECatalogMissing; a folder in place of the file, or bytes that are not UTF-8, give SECatalogUnreadable; broken YAML gives SECatalogUnparsable; data refused by ProviderCatalog gives SECatalogInvalid; a provider key different from the file name gives SECatalogInvalid.
- The packaged folder (ProviderCatalogFile() with no folder) gives providers() == ["anthropic", "cursor", "google", "openai"]. Each of the four reads with the exact tiers, reasoning-kind and reasoning values of the interface. Every model of each tier has an entry. Every turn_limit, context_tokens, input_usd_per_token and output_usd_per_token is None (not known, as the ticket's assumptions say).
- Nothing is written to the packaged folder.

Rules: AGENT.md "Tests" (real files in tmp_path, no mocks, specific exceptions, sentence names). The tests fail until K10 lands.

Interface (the tests and the code meet on it): Uses ProviderCatalog of src/hscaffold/model/catalog/provider/provider.py. Its fields are provider: str, version: str, reasoning_kind: Optional[ReasoningKind], tiers: Dict[AgentTier, str], reasoning: Dict[ReasoningLevel, str] and models: List[ModelEntry], with the kebab-case YAML keys provider, version, reasoning-kind, tiers, reasoning and models. ModelEntry's keys are name, turn-limit, context-tokens, input-usd-per-token and output-usd-per-token, each figure a number or "not-known" (None in the model). ReasoningKind (EFFORT "effort", REASONING_EFFORT "reasoning-effort", THINKING_BUDGET "thinking-budget") and ReasoningLevel (LOW "low", MEDIUM "medium", HIGH "high") are in src/hscaffold/model/catalog/enums.py.

Module src/hscaffold/catalog/provider/file.py (new; src/hscaffold/catalog/__init__.py and src/hscaffold/catalog/provider/__init__.py are empty):
- class ProviderCatalogFile: reads the model catalogue of one provider, one YAML file per provider named &lt;provider>.yaml.
  - SUFFIX: ClassVar[str] = ".yaml"; DATA_FOLDER: ClassVar[str] = "data"
  - def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None: self.folder is folder when given, else the packaged folder src/hscaffold/catalog/data (Path(__file__).resolve().parents[1] / DATA_FOLDER); self.logger = logger if logger else getLogger(__name__)
  - def path(self, provider: str) -> Path: self.folder / f"{provider}{SUFFIX}"
  - def providers(self) -> List[str]: the stems of the *.yaml files of the folder, sorted; [] when the folder does not exist
  - def read(self, provider: str) -> ProviderCatalog: reads path(provider) as UTF-8, parses it with yaml.safe_load and validates it with ProviderCatalog.model_validate. It raises SECatalogMissing when the file does not exist; SECatalogUnreadable for a folder, an unreadable file or text that is not UTF-8; SECatalogUnparsable for text that is not YAML; and SECatalogInvalid when ProviderCatalog refuses the data (its SEInvalidModelException or a pydantic ValidationError) or when its provider key differs from the provider asked for. It logs INFO once read and ERROR before each raise, and never logs a value of the file.
- Exceptions in src/hscaffold/catalog/exception/catalog_errors.py, re-exported by src/hscaffold/catalog/exception/__init__.py in a sorted __all__: SECatalogError(SEError of hscaffold.exception), the family base, first, then SECatalogInvalid, SECatalogMissing, SECatalogUnparsable and SECatalogUnreadable, each built with (cause: str, action: str).

Packaged data in src/hscaffold/catalog/data/. Each file has version "1" and one models entry per distinct model of its tiers, with turn-limit, context-tokens, input-usd-per-token and output-usd-per-token all "not-known":
- anthropic.yaml: provider anthropic; reasoning-kind effort; tiers strong opus, mid sonnet, light haiku; reasoning low "low", medium "medium", high "high".
- openai.yaml: provider openai; reasoning-kind reasoning-effort; tiers strong gpt-5-codex, mid gpt-5, light gpt-5-codex-mini; reasoning low "low", medium "medium", high "high".
- google.yaml: provider google; reasoning-kind thinking-budget; tiers strong gemini-2.5-pro, mid gemini-2.5-flash, light gemini-2.5-flash-lite; reasoning low "1024", medium "8192", high "24576".
- cursor.yaml: provider cursor; no reasoning-kind and no reasoning; tiers strong default, mid default, light default.
ProviderCatalogFile().providers() == ["anthropic", "cursor", "google", "openai"].

### <a id="k04"></a>K04: Tests for the catalogue, reasoning and lack methods of the AiToolAdapter base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/adapter/ai/tool/catalog_ai_tool.py`
- `tests/adapter/ai/tool/test_catalog.py`
- `tests/adapter/ai/tool/test_reasoning.py`
- `tests/adapter/ai/tool/test_lack.py`
- `tests/adapter/ai/antigravity/test_lacks.py`

**Done when:** `uv run ruff check tests/adapter/ai/tool tests/adapter/ai/antigravity/test_lacks.py` passes, and `uv run pytest tests/adapter/ai/tool tests/adapter/ai/antigravity/test_lacks.py -n 2` collects every test and fails only on what K08 to K11 add.

**Brief:**

Write the tests, first, of what the AiToolAdapter base of src/hscaffold/adapter/ai/tool.py gains, as the interface pins it. Specifications:
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): model_for_tier reads the provider's catalogue, and setting_for_reasoning(level) returns the provider's own setting, or no setting with reasoning-levels in lacks(). Its "Versioning" section says an adapter without the operation lists the lack by the engine's default.
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5 and 8.
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 7 and 8: an ignored level and a missing turn limit are reported, and the engine's time limit (timeout_s) stands in for the turns.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a request without the new keys behaves as today.

Files:
- tests/adapter/ai/tool/catalog_ai_tool.py: one helper class, CatalogAiTool(AiToolAdapter). Make it concrete like tests/adapter/ai/stub_ai_tool.py, with CATALOG_PROVIDER = "anthropic", REASONING_ARGUMENTS = ("--effort", "{value}"), TURN_ARGUMENTS = ("--max-turns", "{value}"), CAPABILITIES = frozenset(AdapterCapability), and a _headless_command that returns the executable, "--model", the model, then self._reasoning_arguments(request) and self._turn_arguments(request). Tests change its ClassVars with monkeypatch.setattr: CATALOG_PROVIDER = "cursor" or None, CATALOG_FOLDER = tmp_path, CAPABILITIES without a member.
- test_catalog.py (TestCatalog):
  - catalog() reads the packaged anthropic catalogue once per instance.
  - catalog() is None without CATALOG_PROVIDER, and then model_for_tier uses TIER_MODELS.
  - model_for_tier gives opus, sonnet and haiku from the catalogue.
  - A broken catalogue in CATALOG_FOLDER raises the SECatalog* error.
  - A tier missing from TIER_MODELS still raises SEAdapterTierUnknown.
- test_reasoning.py (TestReasoning):
  - setting_for_reasoning gives ReasoningSetting(level, kind=EFFORT, value) for each level.
  - It gives None, logged at WARNING (caplog), for a catalogue with no reasoning (cursor) or no catalogue.
  - _reasoning_arguments and _turn_arguments, seen through headless_command with sys.executable as the executable: the arguments appear with the values; they are empty when the request has no reasoning or max_turns, and when the capability is not in CAPABILITIES.
- test_lack.py (TestLack):
  - lacks() appends the reasoning-levels and turn-limit lacks, with the exact REASONING_LACK and TURN_LACK texts and the DISPLAY_NAME, only for a capability neither in CAPABILITIES nor in LACKS. An existing LACKS row of that capability is not doubled.
  - capability_gaps() stays [] for such an adapter.
  - lacks_for(request) gives [] for a request without reasoning and max_turns. It gives the reasoning lack when the level cannot be passed and the turn lack when max_turns is set but TURN_LIMIT is missing, each logged at WARNING. The turn lack's replacement names timeout_s.
- tests/adapter/ai/antigravity/test_lacks.py: the AntigravityAdapter source is not changed, but it now gets the two derived lacks. Update test_the_four_lacks_are_listed_in_order_with_their_texts: rename it for six lacks and append, after the four existing ones, Lack(capability=AdapterCapability.REASONING_LEVELS, replacement="The tier's model alone, with the provider's default reasoning.", message="Antigravity CLI has no setting for a reasoning level, so the level is ignored.") and Lack(capability=AdapterCapability.TURN_LIMIT, replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.", message="Antigravity CLI has no turn limit, so the engine's time limit stands in for it."). Keep its other tests; adjust only the assertions that the two new lacks change.

The tests/adapter/ai/tool/ folder holds four Python files at most, and test_tool.py beside it stays. Rules: AGENT.md "Tests", one Test class per file, the helper class in its own file, no mocks but monkeypatch of ClassVars. The tests fail until K11 lands.

Interface (the tests and the code meet on it): src/hscaffold/adapter/ai/tool.py, class AiToolAdapter(ABC, Generic[OutputReaderT]): every existing member keeps its signature and behaviour. It gains the following.
ClassVars:
- CATALOG_PROVIDER: ClassVar[Optional[str]] = None: the provider whose catalogue the adapter reads; None keeps the adapter's own TIER_MODELS.
- CATALOG_FOLDER: ClassVar[Optional[Path]] = None: the folder of the catalogues; None for the packaged ones of ProviderCatalogFile.
- TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {}: now defaulted, so only an adapter with no catalogue sets it.
- REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass a reasoning setting, "{value}" replaced by ReasoningSetting.value.
- TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass the turn limit, "{value}" replaced by str(request.max_turns).
- REASONING_LACK: ClassVar[Tuple[str, str]] = ("The tier's model alone, with the provider's default reasoning.", "{name} has no setting for a reasoning level, so the level is ignored.")
- TURN_LACK: ClassVar[Tuple[str, str]] = ("The engine's time limit, the timeout_s of the request, stands in for the turns.", "{name} has no turn limit, so the engine's time limit stands in for it.")
  Each is (replacement, message), with "{name}" replaced by DISPLAY_NAME.
Internal helpers (sync):
- def _tier_models(self) -> Dict[AgentTier, str]: dict(self.catalog().tiers) when catalog() is not None, else dict(self.TIER_MODELS). Subclasses may still override it, as the contract fakes do.
- def _reasoning_arguments(self, request: AgentRequest) -> List[str]: [] when request.reasoning is None, when AdapterCapability.REASONING_LEVELS is not in CAPABILITIES, or when setting_for_reasoning(request.reasoning) is None; else [template.format(value=setting.value) for template in REASONING_ARGUMENTS].
- def _turn_arguments(self, request: AgentRequest) -> List[str]: [] when request.max_turns is None or AdapterCapability.TURN_LIMIT is not in CAPABILITIES; else [template.format(value=str(request.max_turns)) for template in TURN_ARGUMENTS].
Public methods (sync, declared before the async check_available):
- def catalog(self) -> Optional[ProviderCatalog]: None when CATALOG_PROVIDER is None; else ProviderCatalogFile(self.CATALOG_FOLDER).read(self.CATALOG_PROVIDER), read once per instance and kept. Raises SECatalogMissing, SECatalogUnreadable, SECatalogUnparsable and SECatalogInvalid (hscaffold.catalog.exception).
- def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]: ReasoningSetting(level=level, kind=catalog.reasoning_kind, value=catalog.reasoning[level]) when the catalogue has a reasoning_kind and that level; else None, logged at WARNING. Never raises for a lack (I-T05-01).
- def lacks(self) -> List[Lack]: the LACKS rows in order; then Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=REASONING_LACK[0], message=REASONING_LACK[1].format(name=DISPLAY_NAME)) when REASONING_LEVELS is neither in CAPABILITIES nor a LACKS row; then Lack(capability=AdapterCapability.TURN_LIMIT, replacement=TURN_LACK[0], message=TURN_LACK[1].format(name=DISPLAY_NAME)) on the same rule.
- def lacks_for(self, request: AgentRequest) -> List[Lack]: the lacks one request meets, each logged at WARNING. First a reasoning-levels lack, when request.reasoning is set and either REASONING_LEVELS is not in CAPABILITIES or setting_for_reasoning(request.reasoning) is None. Then a turn-limit lack, when request.max_turns is set and TURN_LIMIT is not in CAPABILITIES. The texts are those of lacks(); a request with neither gives [] (D47).
- model_for_tier(self, tier: AgentTier) -> str: signature unchanged; reads _tier_models() and raises SEAdapterTierUnknown as today.
- capability_gaps(), describe() and headless_command(request) are unchanged; headless_command still passes model_for_tier(request.tier) to _headless_command(executable, request, model).
What it uses:
- ProviderCatalogFile from hscaffold.catalog.provider.file, and ProviderCatalog from hscaffold.model.catalog.provider.provider (tiers: Dict[AgentTier, str], reasoning_kind: Optional[ReasoningKind], reasoning: Dict[ReasoningLevel, str]).
- ReasoningSetting (level, kind, value: str) from hscaffold.model.catalog.setting.setting, and ReasoningLevel and ReasoningKind from hscaffold.model.catalog.enums.
- AdapterCapability.REASONING_LEVELS ("reasoning-levels") and TURN_LIMIT ("turn-limit") of hscaffold.model.ai.enums.
- AgentRequest.reasoning: Optional[ReasoningLevel] = None and AgentRequest.max_turns: Optional[int] = None.
Packaged anthropic catalogue: tiers opus, sonnet and haiku; reasoning-kind effort; reasoning "low", "medium" and "high". The cursor catalogue has no reasoning.
An adapter this ticket leaves unchanged, AntigravityAdapter (DISPLAY_NAME "Antigravity CLI", explicit CAPABILITIES without the two new members), gets lacks() == its four LACKS rows, then the reasoning-levels lack, then the turn-limit lack, with the texts above.

### <a id="k05"></a>K05: Contract suite over every catalogue tier and reasoning level

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/catalog/conftest.py`
- `tests/contract/ai/catalog/test_catalog.py`
- `tests/contract/ai/catalog/test_reasoning.py`
- `tests/contract/ai/catalog/test_command.py`
- `tests/contract/ai/catalog/test_lack.py`

**Done when:** `uv run ruff check tests/contract/ai/catalog` passes, and `uv run pytest tests/contract/ai/catalog -n 2` collects every test and fails only on what K08 to K13 add.

**Brief:**

Write the contract suite of the ticket in tests/contract/ai/catalog/, first, over the four first-party adapters (ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter), as the interface pins them. It covers the six acceptance criteria of TICKET.md (docs/tickets/T5.16/TICKET.md). Specifications:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 2, 3, 5, 7 and 8.
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), "Tests": the headless command is built for each tier and each reasoning level of the catalogue, against a stand-in executable.
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 7 and 8.
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Files:
- conftest.py: a parametrised adapter-case fixture (ids claude-code, codex, gemini, cursor) holding each adapter's expected models, reasoning kind and values, and expected lacks from the interface. Add a stand-in executable fixture built like tests/contract/ai/headless/conftest.py: a launcher in tmp_path that runs tests.contract.ai.headless.stand_in_tool.StandInTool, with the same environment variables, so it works on Windows, macOS and Linux. Executables: claude, codex, gemini, and grok for Cursor. Add a request builder that makes an AgentRequest for a tier, a level, max_turns and tools.
- test_catalog.py (TestCatalog): AC1 and AC3. catalog() is not None and its provider is the expected one. model_for_tier gives, for every tier, today's T5.02 model; write the table literally in the test. Every tier's model has a catalogue entry with turn_limit, context_tokens and both prices present as fields and None (not known).
- test_reasoning.py (TestReasoning): AC2. For each level, setting_for_reasoning gives the expected kind and value. Cursor gives None for every level.
- test_command.py (TestCommand): AC5 and AC6.
  - For every tier and every level of the adapter's catalogue (every ReasoningLevel), and for the read-only ([read, search]) and the editing (all tools) agent, headless_command builds a HeadlessCommand against the stand-in executable.
  - Where the adapter passes reasoning, the expected arguments carry the setting's value at the place the interface pins.
  - With max_turns set, Claude Code carries "--max-turns" and the number.
  - A request without reasoning and max_turns has none of "--effort", "--max-turns" or "model_reasoning_effort=..." in its arguments: today's command.
- test_lack.py (TestLack): AC4. The capabilities of lacks() equal the expected lists of the interface. capability_gaps() == []. lacks_for gives [] for a request without the new keys, the reasoning-levels lack for Gemini and Cursor when a level is asked, and the turn-limit lack for Codex, Gemini and Cursor when max_turns is set, whose replacement names timeout_s. Claude Code gives [] in both cases.

Do not change any existing file of tests/contract/ai/: the T5.02 suite must pass unchanged (AC1). Rules: AGENT.md "Tests", one Test class per file, no __init__.py, no mocks. The tests fail until K12 and K13 land.

Interface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.
Its public methods:
- describe()
- lacks() -> List[Lack]
- capability_gaps() -> List[AdapterCapability]
- catalog() -> Optional[ProviderCatalog]
- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown
- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack
- lacks_for(request: AgentRequest) -> List[Lack]
- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable
Its ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with "{value}".
Derived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:
- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement="The tier's model alone, with the provider's default reasoning.", message="&lt;DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.")
- Lack(capability=AdapterCapability.TURN_LIMIT, replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.", message="&lt;DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.")
lacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].
Types it uses:
- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.
- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW "low", MEDIUM "medium", HIGH "high") and ReasoningKind (EFFORT "effort", REASONING_EFFORT "reasoning-effort", THINKING_BUDGET "thinking-budget").
- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.
- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).
- AdapterCapability gains REASONING_LEVELS "reasoning-levels" and TURN_LIMIT "turn-limit".

The adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.
- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:
  - CATALOG_PROVIDER = "anthropic"; CAPABILITIES = frozenset(AdapterCapability), unchanged.
  - REASONING_ARGUMENTS = ("--effort", "{value}"); TURN_ARGUMENTS = ("--max-turns", "{value}").
  - model_for_tier: strong "opus", mid "sonnet", light "haiku".
  - setting_for_reasoning: kind EFFORT, values "low", "medium", "high".
  - Command: [executable, "-p", "--model", model, "--output-format", "json", then the reasoning arguments, then the turn arguments, then "--allowedTools" and the comma-joined names when there are names], with the prompt on stdin.
  - lacks() == [].
- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:
  - CATALOG_PROVIDER = "openai"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.
  - REASONING_ARGUMENTS = ("-c", "model_reasoning_effort={value}"); TURN_ARGUMENTS = ().
  - model_for_tier: strong "gpt-5-codex", mid "gpt-5", light "gpt-5-codex-mini".
  - setting_for_reasoning: kind REASONING_EFFORT, values "low", "medium", "high".
  - Command: [executable, "exec", "--model", model, "--sandbox", sandbox, "--json", then the reasoning arguments, "-"].
  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].
- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:
  - CATALOG_PROVIDER = "google"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.
  - No reasoning or turn arguments: the Gemini CLI has no option for them.
  - model_for_tier: strong "gemini-2.5-pro", mid "gemini-2.5-flash", light "gemini-2.5-flash-lite".
  - setting_for_reasoning: kind THINKING_BUDGET, values "1024", "8192", "24576".
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].
- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:
  - CATALOG_PROVIDER = "cursor"; CAPABILITIES unchanged.
  - No reasoning or turn arguments.
  - model_for_tier: "default" for every tier.
  - setting_for_reasoning: None for every level.
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].
A request without reasoning and max_turns builds exactly today's command on every adapter (D47).

### <a id="k06"></a>K06: Tests for the Claude Code and Codex adapters on their catalogues

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/adapter/ai/claude/code/test_headless.py`
- `tests/adapter/ai/claude/code/test_tool.py`
- `tests/adapter/ai/codex/test_headless.py`
- `tests/adapter/ai/codex/test_lacks.py`

**Done when:** `uv run ruff check tests/adapter/ai/claude/code tests/adapter/ai/codex` passes, and `uv run pytest tests/adapter/ai/claude/code tests/adapter/ai/codex -n 2` fails only on the new assertions that K08 to K12 satisfy.

**Brief:**

Extend, first, the existing unit tests of the Claude Code and Codex adapters for what the interface pins. Add tests to the existing Test classes and keep every existing test unchanged, except the Codex lack list below. Specifications:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3 and 7.
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): model_for_tier and setting_for_reasoning.
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 7 and 8.
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to add:
- Claude Code, test_tool.py:
  - CATALOG_PROVIDER is "anthropic", and the class no longer defines TIER_MODELS in its own __dict__.
  - model_for_tier gives opus, sonnet and haiku.
  - setting_for_reasoning gives kind EFFORT with "low", "medium" and "high".
  - lacks() stays [], and lacks_for a request with reasoning and max_turns is [].
- Claude Code, test_headless.py:
  - A request with reasoning HIGH carries "--effort", "high" after "--output-format", "json".
  - max_turns 5 carries "--max-turns", "5".
  - Both come before "--allowedTools".
  - Without them, the arguments are exactly today's.
- Codex, test_lacks.py:
  - Change test_what_codex_lacks_is_listed_in_order to [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].
  - The turn-limit lack has the replacement "The engine's time limit, the timeout_s of the request, stands in for the turns." and the message "Codex has no turn limit, so the engine's time limit stands in for it.".
  - REASONING_LEVELS is in CAPABILITIES. Keep the coverage test.
  - CATALOG_PROVIDER is "openai"; model_for_tier gives gpt-5-codex, gpt-5 and gpt-5-codex-mini; setting_for_reasoning gives kind REASONING_EFFORT.
- Codex, test_headless.py:
  - Reasoning MEDIUM carries "-c", "model_reasoning_effort=medium" just before the final "-".
  - max_turns adds no argument, and lacks_for names TURN_LIMIT.
  - Without the keys, the command is today's.

Build requests with AgentRequest(task_id, tier, prompt, tools, worktree, timeout_s, reasoning=..., max_turns=...), and use sys.executable as the executable, as the existing headless tests do. The folder tests/adapter/ai/codex already holds 5 Python files: add no file there. Rules: AGENT.md "Tests". The new tests fail until K12 lands.

Interface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.
Its public methods:
- describe()
- lacks() -> List[Lack]
- capability_gaps() -> List[AdapterCapability]
- catalog() -> Optional[ProviderCatalog]
- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown
- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack
- lacks_for(request: AgentRequest) -> List[Lack]
- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable
Its ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with "{value}".
Derived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:
- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement="The tier's model alone, with the provider's default reasoning.", message="&lt;DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.")
- Lack(capability=AdapterCapability.TURN_LIMIT, replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.", message="&lt;DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.")
lacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].
Types it uses:
- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.
- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW "low", MEDIUM "medium", HIGH "high") and ReasoningKind (EFFORT "effort", REASONING_EFFORT "reasoning-effort", THINKING_BUDGET "thinking-budget").
- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.
- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).
- AdapterCapability gains REASONING_LEVELS "reasoning-levels" and TURN_LIMIT "turn-limit".

The adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.
- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:
  - CATALOG_PROVIDER = "anthropic"; CAPABILITIES = frozenset(AdapterCapability), unchanged.
  - REASONING_ARGUMENTS = ("--effort", "{value}"); TURN_ARGUMENTS = ("--max-turns", "{value}").
  - model_for_tier: strong "opus", mid "sonnet", light "haiku".
  - setting_for_reasoning: kind EFFORT, values "low", "medium", "high".
  - Command: [executable, "-p", "--model", model, "--output-format", "json", then the reasoning arguments, then the turn arguments, then "--allowedTools" and the comma-joined names when there are names], with the prompt on stdin.
  - lacks() == [].
- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:
  - CATALOG_PROVIDER = "openai"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.
  - REASONING_ARGUMENTS = ("-c", "model_reasoning_effort={value}"); TURN_ARGUMENTS = ().
  - model_for_tier: strong "gpt-5-codex", mid "gpt-5", light "gpt-5-codex-mini".
  - setting_for_reasoning: kind REASONING_EFFORT, values "low", "medium", "high".
  - Command: [executable, "exec", "--model", model, "--sandbox", sandbox, "--json", then the reasoning arguments, "-"].
  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].
- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:
  - CATALOG_PROVIDER = "google"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.
  - No reasoning or turn arguments: the Gemini CLI has no option for them.
  - model_for_tier: strong "gemini-2.5-pro", mid "gemini-2.5-flash", light "gemini-2.5-flash-lite".
  - setting_for_reasoning: kind THINKING_BUDGET, values "1024", "8192", "24576".
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].
- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:
  - CATALOG_PROVIDER = "cursor"; CAPABILITIES unchanged.
  - No reasoning or turn arguments.
  - model_for_tier: "default" for every tier.
  - setting_for_reasoning: None for every level.
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].
A request without reasoning and max_turns builds exactly today's command on every adapter (D47).

### <a id="k07"></a>K07: Tests for the Gemini CLI and Cursor adapters on their catalogues

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/adapter/ai/gemini/test_headless.py`
- `tests/adapter/ai/gemini/test_lacks.py`
- `tests/adapter/ai/cursor/test_headless.py`
- `tests/adapter/ai/cursor/test_lacks.py`

**Done when:** `uv run ruff check tests/adapter/ai/gemini tests/adapter/ai/cursor` passes, and `uv run pytest tests/adapter/ai/gemini tests/adapter/ai/cursor -n 2` fails only on the new assertions that K08 to K13 satisfy.

**Brief:**

Extend, first, the existing unit tests of the Gemini CLI and Cursor adapters for what the interface pins. Add tests to the existing Test classes and change only the assertions the new lacks change. Specifications:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5 and 7.
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 4, 7 and 8: a tool with one model maps every tier to it, and a missing setting is reported.
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to change and add:
- Gemini, test_lacks.py:
  - test_gemini_lacks_only_structured_output... becomes the list [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT]; rename it to say so.
  - The expected CAPABILITIES becomes frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.
  - The two derived lacks have the exact texts of the interface, with "Gemini CLI".
  - CATALOG_PROVIDER is "google"; model_for_tier gives the three gemini-2.5 models.
  - setting_for_reasoning gives kind THINKING_BUDGET with "1024", "8192" and "24576": the provider has the setting even though the CLI cannot pass it.
- Gemini, test_headless.py:
  - A request with reasoning and max_turns builds the same arguments as without them.
  - lacks_for names REASONING_LEVELS then TURN_LIMIT.
- Cursor, test_lacks.py:
  - The list becomes [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT]; every message still names "Cursor". CAPABILITIES is unchanged.
  - CATALOG_PROVIDER is "cursor"; model_for_tier gives "default" for every tier.
  - setting_for_reasoning is None for every level.
- Cursor, test_headless.py:
  - The command with reasoning and max_turns equals the command without them.
  - lacks_for names both.

Use sys.executable as the executable and AgentRequest(..., reasoning=..., max_turns=...), as the existing tests do. Both folders already hold 5 Python files: add no file. Rules: AGENT.md "Tests". The new tests fail until K13 lands.

Interface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.
Its public methods:
- describe()
- lacks() -> List[Lack]
- capability_gaps() -> List[AdapterCapability]
- catalog() -> Optional[ProviderCatalog]
- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown
- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack
- lacks_for(request: AgentRequest) -> List[Lack]
- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable
Its ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with "{value}".
Derived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:
- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement="The tier's model alone, with the provider's default reasoning.", message="&lt;DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.")
- Lack(capability=AdapterCapability.TURN_LIMIT, replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.", message="&lt;DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.")
lacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].
Types it uses:
- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.
- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW "low", MEDIUM "medium", HIGH "high") and ReasoningKind (EFFORT "effort", REASONING_EFFORT "reasoning-effort", THINKING_BUDGET "thinking-budget").
- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.
- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).
- AdapterCapability gains REASONING_LEVELS "reasoning-levels" and TURN_LIMIT "turn-limit".

The adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.
- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:
  - CATALOG_PROVIDER = "anthropic"; CAPABILITIES = frozenset(AdapterCapability), unchanged.
  - REASONING_ARGUMENTS = ("--effort", "{value}"); TURN_ARGUMENTS = ("--max-turns", "{value}").
  - model_for_tier: strong "opus", mid "sonnet", light "haiku".
  - setting_for_reasoning: kind EFFORT, values "low", "medium", "high".
  - Command: [executable, "-p", "--model", model, "--output-format", "json", then the reasoning arguments, then the turn arguments, then "--allowedTools" and the comma-joined names when there are names], with the prompt on stdin.
  - lacks() == [].
- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:
  - CATALOG_PROVIDER = "openai"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.
  - REASONING_ARGUMENTS = ("-c", "model_reasoning_effort={value}"); TURN_ARGUMENTS = ().
  - model_for_tier: strong "gpt-5-codex", mid "gpt-5", light "gpt-5-codex-mini".
  - setting_for_reasoning: kind REASONING_EFFORT, values "low", "medium", "high".
  - Command: [executable, "exec", "--model", model, "--sandbox", sandbox, "--json", then the reasoning arguments, "-"].
  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].
- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:
  - CATALOG_PROVIDER = "google"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.
  - No reasoning or turn arguments: the Gemini CLI has no option for them.
  - model_for_tier: strong "gemini-2.5-pro", mid "gemini-2.5-flash", light "gemini-2.5-flash-lite".
  - setting_for_reasoning: kind THINKING_BUDGET, values "1024", "8192", "24576".
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].
- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:
  - CATALOG_PROVIDER = "cursor"; CAPABILITIES unchanged.
  - No reasoning or turn arguments.
  - model_for_tier: "default" for every tier.
  - setting_for_reasoning: None for every level.
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].
A request without reasoning and max_turns builds exactly today's command on every adapter (D47).

### <a id="k08"></a>K08: Catalogue models: ReasoningKind, ReasoningLevel, ModelEntry, ReasoningSetting, ProviderCatalog

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K10](#k10), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/catalog/__init__.py`
- `src/hscaffold/model/catalog/enums.py`
- `src/hscaffold/model/catalog/entry/__init__.py`
- `src/hscaffold/model/catalog/entry/entry.py`
- `src/hscaffold/model/catalog/entry/exception/__init__.py`
- `src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py`
- `src/hscaffold/model/catalog/setting/__init__.py`
- `src/hscaffold/model/catalog/setting/setting.py`
- `src/hscaffold/model/catalog/setting/exception/__init__.py`
- `src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py`
- `src/hscaffold/model/catalog/provider/__init__.py`
- `src/hscaffold/model/catalog/provider/provider.py`
- `src/hscaffold/model/catalog/provider/exception/__init__.py`
- `src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py`

**Done when:** `uv run pytest tests/model/catalog -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/catalog` and `uv run mypy src/hscaffold/model/catalog` report nothing.

**Brief:**

Create the Pydantic models of one provider's model catalogue in src/hscaffold/model/catalog/, exactly as the interface pins them, so that the tests of K01 (tests/model/catalog/) pass. Specifications:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 and 2: the tier to model, the reasoning level to the provider's own setting, and each model's turn limit, context and price per token, a figure not known being `not known`.
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).

Follow AGENT.md "Pydantic models", "Models (D37)", "Exceptions", "File shape" and "Data names (D38)":
- Every field has Field(description=...) and a validate_&lt;field> mode="before" validator that raises its own exception, without @classmethod.
- bool is refused for numbers; strings are stripped and empty ones refused.
- extra="forbid", frozen=True, and kebab-case aliases as in src/hscaffold/model/credit/grant/grant.py.
- The model layer imports only hscaffold.model and hscaffold.exception, and never logs.
- Google docstrings with Attributes: listing every field and ClassVar, British English, messages as "Invalid &lt;field>: {value!r}." then "Must be ..." on two lines, the first ending with # noqa: E501.
- Grouped exception files follow src/hscaffold/model/run/agent/request/exception/: the base first, the others sorted, re-exported by the package's __init__.py in a sorted __all__.
Keep every folder at five Python files or fewer.

Interface (the tests and the code meet on it): Module src/hscaffold/model/catalog/enums.py (new):
- @unique class ReasoningKind(StrEnum): EFFORT = "effort", REASONING_EFFORT = "reasoning-effort", THINKING_BUDGET = "thinking-budget".
- @unique class ReasoningLevel(StrEnum): LOW = "low", MEDIUM = "medium", HIGH = "high".
(ReasoningKind comes first: the enums of the file are sorted by name.)

Module src/hscaffold/model/catalog/entry/entry.py (new):
- class ModelEntry(pydantic.BaseModel): one model of a provider's catalogue.
  model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_name=True)
  ClassVars: NOT_KNOWN: ClassVar[str] = "not-known"; TURN_LIMIT_MIN: ClassVar[int] = 1; CONTEXT_TOKENS_MIN: ClassVar[int] = 1; PRICE_MIN: ClassVar[float] = 0.0
  Fields (YAML key in brackets), each with Field(description=...) and a validate_&lt;field> mode="before" validator:
  - name: str [name]: required, a stripped non-empty string, else SEModelEntryInvalidName
  - turn_limit: Optional[int] = None [turn-limit]: an int >= TURN_LIMIT_MIN, never a bool; None or "not-known" give None; else SEModelEntryInvalidTurnLimit
  - context_tokens: Optional[int] = None [context-tokens]: an int >= CONTEXT_TOKENS_MIN, never a bool; None or "not-known" give None; else SEModelEntryInvalidContextTokens
  - input_usd_per_token: Optional[float] = None [input-usd-per-token]: an int or float >= PRICE_MIN, never a bool, returned as a float; None or "not-known" give None; else SEModelEntryInvalidPrice
  - output_usd_per_token: Optional[float] = None [output-usd-per-token]: same rule, else SEModelEntryInvalidPrice
  None means the figure is not known.
- Exceptions in src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py, re-exported by src/hscaffold/model/catalog/entry/exception/__init__.py in a sorted __all__: SEInvalidModelEntryException(SEInvalidModelException of hscaffold.exception) first, then SEModelEntryInvalidContextTokens, SEModelEntryInvalidName, SEModelEntryInvalidPrice, SEModelEntryInvalidTurnLimit, each a subclass of SEInvalidModelEntryException built with (cause: str, action: str).

Module src/hscaffold/model/catalog/setting/setting.py (new):
- class ReasoningSetting(BaseModel): the provider's own setting for one reasoning level. model_config = ConfigDict(extra="forbid", frozen=True)
  - level: ReasoningLevel: a member or its value, else SEReasoningSettingInvalidLevel
  - kind: ReasoningKind: a member or its value, else SEReasoningSettingInvalidKind
  - value: str: a stripped non-empty string, else SEReasoningSettingInvalidValue
- Exceptions in src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidReasoningSettingException(SEInvalidModelException), SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue, built with (cause: str, action: str).

Module src/hscaffold/model/catalog/provider/provider.py (new):
- class ProviderCatalog(BaseModel): the model catalogue of one provider. model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_name=True)
  - provider: str [provider]: a non-empty kebab-case id (lowercase letters, digits and single hyphens), else SEProviderCatalogInvalidProvider
  - version: str [version]: a stripped non-empty string, a number refused, else SEProviderCatalogInvalidVersion
  - reasoning_kind: Optional[ReasoningKind] = None [reasoning-kind]: a member, its value or None, else SEProviderCatalogInvalidReasoningKind
  - tiers: Dict[AgentTier, str] [tiers]: AgentTier of hscaffold.model.run.agent.enums (STRONG "strong", MID "mid", LIGHT "light"), members or values as keys; exactly the three tiers, each a stripped non-empty model name; else SEProviderCatalogInvalidTiers
  - reasoning: Dict[ReasoningLevel, str] = {} (default_factory=dict) [reasoning]: None gives {}; keys ReasoningLevel members or values; values non-empty strings or ints (an int, never a bool, becomes its decimal string: 1024 gives "1024"); else SEProviderCatalogInvalidReasoning
  - models: List[ModelEntry] [models]: a list of ModelEntry or mappings validated by ModelEntry, with unique names, else SEProviderCatalogInvalidModels
  - @model_validator(mode="after"): reasoning_kind None with a non-empty reasoning, or reasoning_kind set with reasoning not holding exactly the three levels, raises SEProviderCatalogReasoningMismatch; a model named in tiers with no entry in models raises SEProviderCatalogTierWithoutModel.
- Exceptions in src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidProviderCatalogException(SEInvalidModelException) first, then SEProviderCatalogInvalidModels, SEProviderCatalogInvalidProvider, SEProviderCatalogInvalidReasoning, SEProviderCatalogInvalidReasoningKind, SEProviderCatalogInvalidTiers, SEProviderCatalogInvalidVersion, SEProviderCatalogReasoningMismatch, SEProviderCatalogTierWithoutModel, built with (cause: str, action: str).

### <a id="k09"></a>K09: AdapterCapability reasoning-levels and turn-limit, and AgentRequest reasoning and max_turns

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/ai/enums.py`
- `src/hscaffold/model/run/agent/request/request.py`
- `src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py`
- `src/hscaffold/model/run/agent/request/exception/__init__.py`

**Done when:** `uv run pytest tests/model/ai tests/model/run/agent/request -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/ai src/hscaffold/model/run/agent/request` and `uv run mypy src/hscaffold/model` report nothing.

**Brief:**

Make the two model changes the interface pins, so that the tests K02 updated pass:
1. Add REASONING_LEVELS and TURN_LIMIT to AdapterCapability, with their Attributes: lines. These are the capability names of REQ-T05-07 criterion 1 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
2. Add the optional reasoning and max_turns fields to AgentRequest, as I-T06-01 lists them (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) turns them into the provider's setting. Both default to None, so a request built as today is unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). ReasoningLevel comes from hscaffold.model.catalog.enums (K08).

Follow AGENT.md "Pydantic models": a Field with a description, validate_&lt;field> mode="before" raising its own exception, bool refused, a TURNS_MIN ClassVar, Attributes: updated. Remove the Notes: bullet saying only a subset of I-T06-01 is built only if it becomes false; keep it otherwise. Exceptions go in name order after the base, and __all__ stays sorted.

Adding enum members makes adapters with explicit capability sets lack the two new capabilities until K11 lands, and Gemini claims them until K13: tests outside tests/model may fail in between. Do not touch them.

Interface (the tests and the code meet on it): src/hscaffold/model/ai/enums.py: AdapterCapability gains two members after STRUCTURED_OUTPUT: REASONING_LEVELS = "reasoning-levels" and TURN_LIMIT = "turn-limit" (12 members in all, each listed under Attributes:). FileKind is unchanged.

src/hscaffold/model/run/agent/request/request.py: AgentRequest (extra="forbid", frozen=True; fields task_id, tier, prompt, tools, worktree and timeout_s unchanged) gains, after timeout_s:
- TURNS_MIN: ClassVar[int] = 1
- reasoning: Optional[ReasoningLevel] = Field(default=None, description=...): ReasoningLevel of hscaffold.model.catalog.enums (LOW "low", MEDIUM "medium", HIGH "high"). A member or its value is accepted and None stays None; anything else raises SEAgentRequestInvalidReasoning (validator validate_reasoning, mode="before").
- max_turns: Optional[int] = Field(default=None, description=...): an int >= TURNS_MIN, never a bool. None stays None; anything else raises SEAgentRequestInvalidMaxTurns (validator validate_max_turns, mode="before").
A request built without them equals today's request (D47).
Exceptions: src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py gains SEAgentRequestInvalidMaxTurns and SEAgentRequestInvalidReasoning, subclasses of SEInvalidAgentRequestException built with (cause: str, action: str), placed in name order after the base. src/hscaffold/model/run/agent/request/exception/__init__.py re-exports them in its sorted __all__.

### <a id="k10"></a>K10: ProviderCatalogFile and the four first catalogues as data

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/catalog/__init__.py`
- `src/hscaffold/catalog/provider/__init__.py`
- `src/hscaffold/catalog/provider/file.py`
- `src/hscaffold/catalog/exception/__init__.py`
- `src/hscaffold/catalog/exception/catalog_errors.py`
- `src/hscaffold/catalog/data/anthropic.yaml`
- `src/hscaffold/catalog/data/openai.yaml`
- `src/hscaffold/catalog/data/google.yaml`
- `src/hscaffold/catalog/data/cursor.yaml`

**Done when:** `uv run pytest tests/catalog -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/catalog` and `uv run mypy src/hscaffold/catalog` report nothing.

**Brief:**

Create the catalog feature of the engine: ProviderCatalogFile, its SECatalogError family, and the first catalogue of each provider as YAML data, exactly as the interface pins them, so that the tests of K03 (tests/catalog/provider/test_file.py) pass. Specifications:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 to 3: each adapter's TIER_MODELS becomes the first catalogue of its provider with the same models, so a project that sets nothing runs on today's models. The measure is zero model names in the engine's code outside the catalogues.
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): catalogues are data.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
The reasoning values are the conservative choice the ticket's assumptions record, to be confirmed by the owner. No turn limit, context or price is invented: all are not-known.

Write ProviderCatalogFile in the shape of InterviewFile (src/hscaffold/module/setup/interview/file.py): _read, _parse and _validate helpers, then the public path, providers and read methods. Follow these AGENT.md sections:
- One class per entity: one class reads the catalogue file.
- Logging: the logger is the last constructor argument and stored by the class itself; lazy arguments; ERROR before each raise; INFO once read; no value of the file logged.
- Exceptions: the SECatalogError family in catalog/exception/catalog_errors.py, re-exported with a sorted __all__, raised with `from error`.
- Data names (D38): kebab-case keys and file names.
- Imports: group comments.
- Docstrings: Google style.
- Open files with encoding="utf-8".
The YAML files are package data under src/hscaffold/; uv_build ships them with no change to pyproject.toml.

Interface (the tests and the code meet on it): Uses ProviderCatalog of src/hscaffold/model/catalog/provider/provider.py. Its fields are provider: str, version: str, reasoning_kind: Optional[ReasoningKind], tiers: Dict[AgentTier, str], reasoning: Dict[ReasoningLevel, str] and models: List[ModelEntry], with the kebab-case YAML keys provider, version, reasoning-kind, tiers, reasoning and models. ModelEntry's keys are name, turn-limit, context-tokens, input-usd-per-token and output-usd-per-token, each figure a number or "not-known" (None in the model). ReasoningKind (EFFORT "effort", REASONING_EFFORT "reasoning-effort", THINKING_BUDGET "thinking-budget") and ReasoningLevel (LOW "low", MEDIUM "medium", HIGH "high") are in src/hscaffold/model/catalog/enums.py.

Module src/hscaffold/catalog/provider/file.py (new; src/hscaffold/catalog/__init__.py and src/hscaffold/catalog/provider/__init__.py are empty):
- class ProviderCatalogFile: reads the model catalogue of one provider, one YAML file per provider named &lt;provider>.yaml.
  - SUFFIX: ClassVar[str] = ".yaml"; DATA_FOLDER: ClassVar[str] = "data"
  - def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None: self.folder is folder when given, else the packaged folder src/hscaffold/catalog/data (Path(__file__).resolve().parents[1] / DATA_FOLDER); self.logger = logger if logger else getLogger(__name__)
  - def path(self, provider: str) -> Path: self.folder / f"{provider}{SUFFIX}"
  - def providers(self) -> List[str]: the stems of the *.yaml files of the folder, sorted; [] when the folder does not exist
  - def read(self, provider: str) -> ProviderCatalog: reads path(provider) as UTF-8, parses it with yaml.safe_load and validates it with ProviderCatalog.model_validate. It raises SECatalogMissing when the file does not exist; SECatalogUnreadable for a folder, an unreadable file or text that is not UTF-8; SECatalogUnparsable for text that is not YAML; and SECatalogInvalid when ProviderCatalog refuses the data (its SEInvalidModelException or a pydantic ValidationError) or when its provider key differs from the provider asked for. It logs INFO once read and ERROR before each raise, and never logs a value of the file.
- Exceptions in src/hscaffold/catalog/exception/catalog_errors.py, re-exported by src/hscaffold/catalog/exception/__init__.py in a sorted __all__: SECatalogError(SEError of hscaffold.exception), the family base, first, then SECatalogInvalid, SECatalogMissing, SECatalogUnparsable and SECatalogUnreadable, each built with (cause: str, action: str).

Packaged data in src/hscaffold/catalog/data/. Each file has version "1" and one models entry per distinct model of its tiers, with turn-limit, context-tokens, input-usd-per-token and output-usd-per-token all "not-known":
- anthropic.yaml: provider anthropic; reasoning-kind effort; tiers strong opus, mid sonnet, light haiku; reasoning low "low", medium "medium", high "high".
- openai.yaml: provider openai; reasoning-kind reasoning-effort; tiers strong gpt-5-codex, mid gpt-5, light gpt-5-codex-mini; reasoning low "low", medium "medium", high "high".
- google.yaml: provider google; reasoning-kind thinking-budget; tiers strong gemini-2.5-pro, mid gemini-2.5-flash, light gemini-2.5-flash-lite; reasoning low "1024", medium "8192", high "24576".
- cursor.yaml: provider cursor; no reasoning-kind and no reasoning; tiers strong default, mid default, light default.
ProviderCatalogFile().providers() == ["anthropic", "cursor", "google", "openai"].

### <a id="k11"></a>K11: AiToolAdapter reads the catalogue, gives the reasoning setting and reports the lacks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K09](#k09), [K10](#k10) | [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapter/ai/tool.py`

**Done when:** `uv run pytest tests/adapter/ai/tool tests/adapter/ai/antigravity tests/adapter/ai/test_tool.py tests/contract/ai/test_contract.py tests/contract/ai/test_failures.py tests/contract/ai/headless tests/orchestrator -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/adapter/ai/tool.py` and `uv run mypy src/hscaffold/adapter/ai` report nothing.

**Brief:**

Extend the AiToolAdapter base exactly as the interface pins it, so that the tests of K04 pass: tests/adapter/ai/tool/ and the updated tests/adapter/ai/antigravity/test_lacks.py. Specifications:
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): model_for_tier reads the catalogue pinned for the provider. setting_for_reasoning(level) gives the provider's own setting, or none with reasoning-levels in lacks(). The Versioning section says an adapter without the operation gets the engine's default and lists the lack.
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5 and 8.
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 1, 2, 7 and 8: nothing silently dropped, and timeout_s stands in for the turns.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Keep every existing method's signature and behaviour. The contract fakes override _tier_models, and Antigravity keeps its own TIER_MODELS, so both paths must work.

Follow AGENT.md and CLAUDE.md:
- The banners, sync before async in each section, private helpers starting with an underscore.
- Docstrings: Attributes: listing the new ClassVars and the kept catalogue, Args/Returns/Raises.
- Logging: DEBUG for decisions, WARNING for each lack met, ERROR before raise.
- No logger passed when creating ProviderCatalogFile.
- match/case on enums where you branch.
- The adapter imports the engine's interfaces only, never another adapter.

Run the whole tests/adapter/ai, tests/contract/ai (the T5.02 suite must still pass unchanged), tests/orchestrator and tests/setup suites. If a test file no task of this plan owns fails because of the new lacks, report it in blocked_by instead of changing it.

Interface (the tests and the code meet on it): src/hscaffold/adapter/ai/tool.py, class AiToolAdapter(ABC, Generic[OutputReaderT]): every existing member keeps its signature and behaviour. It gains the following.
ClassVars:
- CATALOG_PROVIDER: ClassVar[Optional[str]] = None: the provider whose catalogue the adapter reads; None keeps the adapter's own TIER_MODELS.
- CATALOG_FOLDER: ClassVar[Optional[Path]] = None: the folder of the catalogues; None for the packaged ones of ProviderCatalogFile.
- TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {}: now defaulted, so only an adapter with no catalogue sets it.
- REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass a reasoning setting, "{value}" replaced by ReasoningSetting.value.
- TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass the turn limit, "{value}" replaced by str(request.max_turns).
- REASONING_LACK: ClassVar[Tuple[str, str]] = ("The tier's model alone, with the provider's default reasoning.", "{name} has no setting for a reasoning level, so the level is ignored.")
- TURN_LACK: ClassVar[Tuple[str, str]] = ("The engine's time limit, the timeout_s of the request, stands in for the turns.", "{name} has no turn limit, so the engine's time limit stands in for it.")
  Each is (replacement, message), with "{name}" replaced by DISPLAY_NAME.
Internal helpers (sync):
- def _tier_models(self) -> Dict[AgentTier, str]: dict(self.catalog().tiers) when catalog() is not None, else dict(self.TIER_MODELS). Subclasses may still override it, as the contract fakes do.
- def _reasoning_arguments(self, request: AgentRequest) -> List[str]: [] when request.reasoning is None, when AdapterCapability.REASONING_LEVELS is not in CAPABILITIES, or when setting_for_reasoning(request.reasoning) is None; else [template.format(value=setting.value) for template in REASONING_ARGUMENTS].
- def _turn_arguments(self, request: AgentRequest) -> List[str]: [] when request.max_turns is None or AdapterCapability.TURN_LIMIT is not in CAPABILITIES; else [template.format(value=str(request.max_turns)) for template in TURN_ARGUMENTS].
Public methods (sync, declared before the async check_available):
- def catalog(self) -> Optional[ProviderCatalog]: None when CATALOG_PROVIDER is None; else ProviderCatalogFile(self.CATALOG_FOLDER).read(self.CATALOG_PROVIDER), read once per instance and kept. Raises SECatalogMissing, SECatalogUnreadable, SECatalogUnparsable and SECatalogInvalid (hscaffold.catalog.exception).
- def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]: ReasoningSetting(level=level, kind=catalog.reasoning_kind, value=catalog.reasoning[level]) when the catalogue has a reasoning_kind and that level; else None, logged at WARNING. Never raises for a lack (I-T05-01).
- def lacks(self) -> List[Lack]: the LACKS rows in order; then Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=REASONING_LACK[0], message=REASONING_LACK[1].format(name=DISPLAY_NAME)) when REASONING_LEVELS is neither in CAPABILITIES nor a LACKS row; then Lack(capability=AdapterCapability.TURN_LIMIT, replacement=TURN_LACK[0], message=TURN_LACK[1].format(name=DISPLAY_NAME)) on the same rule.
- def lacks_for(self, request: AgentRequest) -> List[Lack]: the lacks one request meets, each logged at WARNING. First a reasoning-levels lack, when request.reasoning is set and either REASONING_LEVELS is not in CAPABILITIES or setting_for_reasoning(request.reasoning) is None. Then a turn-limit lack, when request.max_turns is set and TURN_LIMIT is not in CAPABILITIES. The texts are those of lacks(); a request with neither gives [] (D47).
- model_for_tier(self, tier: AgentTier) -> str: signature unchanged; reads _tier_models() and raises SEAdapterTierUnknown as today.
- capability_gaps(), describe() and headless_command(request) are unchanged; headless_command still passes model_for_tier(request.tier) to _headless_command(executable, request, model).
What it uses:
- ProviderCatalogFile from hscaffold.catalog.provider.file, and ProviderCatalog from hscaffold.model.catalog.provider.provider (tiers: Dict[AgentTier, str], reasoning_kind: Optional[ReasoningKind], reasoning: Dict[ReasoningLevel, str]).
- ReasoningSetting (level, kind, value: str) from hscaffold.model.catalog.setting.setting, and ReasoningLevel and ReasoningKind from hscaffold.model.catalog.enums.
- AdapterCapability.REASONING_LEVELS ("reasoning-levels") and TURN_LIMIT ("turn-limit") of hscaffold.model.ai.enums.
- AgentRequest.reasoning: Optional[ReasoningLevel] = None and AgentRequest.max_turns: Optional[int] = None.
Packaged anthropic catalogue: tiers opus, sonnet and haiku; reasoning-kind effort; reasoning "low", "medium" and "high". The cursor catalogue has no reasoning.
An adapter this ticket leaves unchanged, AntigravityAdapter (DISPLAY_NAME "Antigravity CLI", explicit CAPABILITIES without the two new members), gets lacks() == its four LACKS rows, then the reasoning-levels lack, then the turn-limit lack, with the texts above.

### <a id="k12"></a>K12: Claude Code and Codex adapters on the anthropic and openai catalogues

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K06](#k06), [K11](#k11) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapter/ai/claude/code.py`
- `src/hscaffold/adapter/ai/codex/codex.py`
- `tests/adapter/ai/codex/test_files.py`

**Done when:** `uv run pytest tests/adapter/ai/claude tests/adapter/ai/codex tests/contract/ai -n 2 -k "not gemini and not cursor"` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/adapter/ai/claude src/hscaffold/adapter/ai/codex` and `uv run mypy src/hscaffold/adapter/ai` report nothing.

**Brief:**

Move the Claude Code and Codex adapters onto their providers' catalogues and the reasoning and turn arguments, exactly as the interface pins them. The tests of K06 must pass (tests/adapter/ai/claude/code/, tests/adapter/ai/codex/), and so must the Claude Code and Codex cases of the contract suite of K05 (tests/contract/ai/catalog/). Specifications:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 7 and 8: TIER_MODELS becomes the provider's first catalogue with the same models, so no model name is left in the adapter.
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): Codex lists turn-limit, derived by the base.
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a request without reasoning and max_turns builds today's command.

In each adapter:
- Remove TIER_MODELS and set CATALOG_PROVIDER, REASONING_ARGUMENTS and TURN_ARGUMENTS.
- For Codex, add AdapterCapability.REASONING_LEVELS to CAPABILITIES.
- Splice self._reasoning_arguments(request) and self._turn_arguments(request) into _headless_command at the places pinned.
- Update the Attributes: and Notes: of each class docstring.
The choice of --effort and --max-turns for Claude Code, and of -c model_reasoning_effort=&lt;value> for Codex, is an assumption of the plan, to be confirmed by the owner. Do not touch the templates or the output readers. Rules: AGENT.md file shape, docstrings, logging (DEBUG for the arguments added), and imports.

Interface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.
Its public methods:
- describe()
- lacks() -> List[Lack]
- capability_gaps() -> List[AdapterCapability]
- catalog() -> Optional[ProviderCatalog]
- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown
- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack
- lacks_for(request: AgentRequest) -> List[Lack]
- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable
Its ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with "{value}".
Derived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:
- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement="The tier's model alone, with the provider's default reasoning.", message="&lt;DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.")
- Lack(capability=AdapterCapability.TURN_LIMIT, replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.", message="&lt;DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.")
lacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].
Types it uses:
- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.
- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW "low", MEDIUM "medium", HIGH "high") and ReasoningKind (EFFORT "effort", REASONING_EFFORT "reasoning-effort", THINKING_BUDGET "thinking-budget").
- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.
- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).
- AdapterCapability gains REASONING_LEVELS "reasoning-levels" and TURN_LIMIT "turn-limit".

The adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.
- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:
  - CATALOG_PROVIDER = "anthropic"; CAPABILITIES = frozenset(AdapterCapability), unchanged.
  - REASONING_ARGUMENTS = ("--effort", "{value}"); TURN_ARGUMENTS = ("--max-turns", "{value}").
  - model_for_tier: strong "opus", mid "sonnet", light "haiku".
  - setting_for_reasoning: kind EFFORT, values "low", "medium", "high".
  - Command: [executable, "-p", "--model", model, "--output-format", "json", then the reasoning arguments, then the turn arguments, then "--allowedTools" and the comma-joined names when there are names], with the prompt on stdin.
  - lacks() == [].
- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:
  - CATALOG_PROVIDER = "openai"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.
  - REASONING_ARGUMENTS = ("-c", "model_reasoning_effort={value}"); TURN_ARGUMENTS = ().
  - model_for_tier: strong "gpt-5-codex", mid "gpt-5", light "gpt-5-codex-mini".
  - setting_for_reasoning: kind REASONING_EFFORT, values "low", "medium", "high".
  - Command: [executable, "exec", "--model", model, "--sandbox", sandbox, "--json", then the reasoning arguments, "-"].
  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].
- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:
  - CATALOG_PROVIDER = "google"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.
  - No reasoning or turn arguments: the Gemini CLI has no option for them.
  - model_for_tier: strong "gemini-2.5-pro", mid "gemini-2.5-flash", light "gemini-2.5-flash-lite".
  - setting_for_reasoning: kind THINKING_BUDGET, values "1024", "8192", "24576".
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].
- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:
  - CATALOG_PROVIDER = "cursor"; CAPABILITIES unchanged.
  - No reasoning or turn arguments.
  - model_for_tier: "default" for every tier.
  - setting_for_reasoning: None for every level.
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].
A request without reasoning and max_turns builds exactly today's command on every adapter (D47).

### <a id="k13"></a>K13: Gemini CLI and Cursor adapters on the google and cursor catalogues

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K07](#k07), [K11](#k11) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapter/ai/gemini/gemini.py`
- `src/hscaffold/adapter/ai/cursor/cursor.py`
- `tests/adapter/ai/gemini/templates/test_catalog.py`
- `tests/adapter/ai/gemini/test_scopes.py`

**Done when:** `uv run pytest tests/adapter/ai/gemini tests/adapter/ai/cursor tests/contract/ai -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/adapter/ai/gemini src/hscaffold/adapter/ai/cursor` and `uv run mypy src/hscaffold/adapter/ai` report nothing.

**Brief:**

Move the Gemini CLI and Cursor adapters onto their providers' catalogues, exactly as the interface pins them. The tests of K07 must pass (tests/adapter/ai/gemini/, tests/adapter/ai/cursor/), and so must the Gemini and Cursor cases of the contract suite of K05 (tests/contract/ai/catalog/). Specifications:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5, 7 and 8.
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 4, 7 and 8: neither CLI can pass a reasoning setting or a turn limit, so both report reasoning-levels and turn-limit, derived by the base from CAPABILITIES.
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): a tool with one model maps every tier to it.
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

In each adapter:
- Remove TIER_MODELS and set CATALOG_PROVIDER.
- For Gemini, take REASONING_LEVELS and TURN_LIMIT out of CAPABILITIES. Cursor's explicit set already lacks them.
- Leave _headless_command unchanged: no reasoning or turn argument.
- Update the Attributes: and Notes: of each class docstring: say the provider's thinking budget is in the catalogue but the Gemini CLI has no option to pass it.
Do not touch the templates or the output readers. Rules: AGENT.md file shape, docstrings, logging and imports.

Interface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.
Its public methods:
- describe()
- lacks() -> List[Lack]
- capability_gaps() -> List[AdapterCapability]
- catalog() -> Optional[ProviderCatalog]
- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown
- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack
- lacks_for(request: AgentRequest) -> List[Lack]
- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable
Its ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with "{value}".
Derived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:
- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement="The tier's model alone, with the provider's default reasoning.", message="&lt;DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.")
- Lack(capability=AdapterCapability.TURN_LIMIT, replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.", message="&lt;DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.")
lacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].
Types it uses:
- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.
- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW "low", MEDIUM "medium", HIGH "high") and ReasoningKind (EFFORT "effort", REASONING_EFFORT "reasoning-effort", THINKING_BUDGET "thinking-budget").
- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.
- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).
- AdapterCapability gains REASONING_LEVELS "reasoning-levels" and TURN_LIMIT "turn-limit".

The adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.
- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:
  - CATALOG_PROVIDER = "anthropic"; CAPABILITIES = frozenset(AdapterCapability), unchanged.
  - REASONING_ARGUMENTS = ("--effort", "{value}"); TURN_ARGUMENTS = ("--max-turns", "{value}").
  - model_for_tier: strong "opus", mid "sonnet", light "haiku".
  - setting_for_reasoning: kind EFFORT, values "low", "medium", "high".
  - Command: [executable, "-p", "--model", model, "--output-format", "json", then the reasoning arguments, then the turn arguments, then "--allowedTools" and the comma-joined names when there are names], with the prompt on stdin.
  - lacks() == [].
- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:
  - CATALOG_PROVIDER = "openai"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.
  - REASONING_ARGUMENTS = ("-c", "model_reasoning_effort={value}"); TURN_ARGUMENTS = ().
  - model_for_tier: strong "gpt-5-codex", mid "gpt-5", light "gpt-5-codex-mini".
  - setting_for_reasoning: kind REASONING_EFFORT, values "low", "medium", "high".
  - Command: [executable, "exec", "--model", model, "--sandbox", sandbox, "--json", then the reasoning arguments, "-"].
  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].
- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:
  - CATALOG_PROVIDER = "google"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.
  - No reasoning or turn arguments: the Gemini CLI has no option for them.
  - model_for_tier: strong "gemini-2.5-pro", mid "gemini-2.5-flash", light "gemini-2.5-flash-lite".
  - setting_for_reasoning: kind THINKING_BUDGET, values "1024", "8192", "24576".
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].
- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:
  - CATALOG_PROVIDER = "cursor"; CAPABILITIES unchanged.
  - No reasoning or turn arguments.
  - model_for_tier: "default" for every tier.
  - setting_for_reasoning: None for every level.
  - Command unchanged.
  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].
A request without reasoning and max_turns builds exactly today's command on every adapter (D47).

### <a id="k14"></a>K14: READMEs of the Claude Code, Codex, Gemini CLI and Cursor adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapter/ai/claude/README.md`
- `src/hscaffold/adapter/ai/claude/.graphify/graph.svg`
- `src/hscaffold/adapter/ai/claude/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapter/ai/codex/README.md`
- `src/hscaffold/adapter/ai/codex/.graphify/graph.svg`
- `src/hscaffold/adapter/ai/codex/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapter/ai/gemini/README.md`
- `src/hscaffold/adapter/ai/gemini/.graphify/graph.svg`
- `src/hscaffold/adapter/ai/gemini/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapter/ai/cursor/README.md`
- `src/hscaffold/adapter/ai/cursor/.graphify/graph.svg`
- `src/hscaffold/adapter/ai/cursor/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapter/ai/README.md`
- `src/hscaffold/adapter/ai/antigravity/README.md`
- `src/hscaffold/adapter/ai/antigravity/.graphify/graph.svg`
- `src/hscaffold/adapter/ai/antigravity/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/claude`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/codex`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/gemini` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/cursor` each print nothing.

**Brief:**

Update the README of each of the four adapter folders, and redraw each one's graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Each README should say:
- that the adapter's models now come from its provider's catalogue: anthropic, openai, google, cursor in src/hscaffold/catalog/data/;
- the tier-to-model table, unchanged from T5.02;
- the reasoning setting of each level and how the command passes it: Claude Code --effort and --max-turns; Codex -c model_reasoning_effort=&lt;value>;
- the lacks the adapter reports: Codex turn-limit; Gemini CLI and Cursor reasoning-levels and turn-limit, with the engine's time limit (timeout_s) standing in for the turns.
Update the Mermaid diagram where the flow changes (adapter -> catalogue -> model and setting).

Link the pages that apply, as relative paths:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
State as fact only what the code and the specifications say; the reasoning values and options are assumptions the owner confirms. Plain British English, no em dash. Do not edit src/hscaffold/adapter/ai/README.md or any other container README: the integration redraws them.

### <a id="k15"></a>K15: READMEs of the catalog packages and of the contract suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K05](#k05), [K08](#k08), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/catalog/README.md`
- `src/hscaffold/catalog/.graphify/graph.svg`
- `src/hscaffold/catalog/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/model/catalog/README.md`
- `src/hscaffold/model/catalog/.graphify/graph.svg`
- `src/hscaffold/model/catalog/.graphify/GRAPH_REPORT.md`
- `tests/contract/README.md`
- `tests/contract/.graphify/graph.svg`
- `tests/contract/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/catalog`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/catalog` and `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` each print nothing.

**Brief:**

Write the READMEs of the two new packages and update the README of the contract suite, each with its graph redrawn by `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).
- src/hscaffold/catalog/README.md (new): what a provider catalogue is (one YAML per provider in data/) and how ProviderCatalogFile reads, parses and validates it, with its SECatalogError family. Give the four first catalogues as a table of tier to model and level to setting. Say that every turn limit, context and price is not-known for now, and that the catalogues pin and `hscaffold workflow update` come later (T5.19). Include a Mermaid diagram adapter -> ProviderCatalogFile -> ProviderCatalog.
- src/hscaffold/model/catalog/README.md (new): the models ProviderCatalog, ModelEntry and ReasoningSetting, the enums ReasoningKind and ReasoningLevel, and their validation rules and exceptions.
- tests/contract/README.md: add the catalog suite of tests/contract/ai/catalog/. It builds the headless command of each adapter for every tier and level against the stand-in executable, and checks the models, the settings and the lacks.

Link, as relative paths:
- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
Plain British English, no em dash. Do not edit the container READMEs (src/hscaffold/README.md, src/hscaffold/model/README.md, tests/README.md): the integration redraws them.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests for the catalogue models (enums, ModelEntry, ReasoningSetting, ProviderCatalog)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/catalog/test_enums.py",
      "tests/model/catalog/entry/test_entry.py",
      "tests/model/catalog/setting/test_setting.py",
      "tests/model/catalog/provider/test_provider.py"
    ],
    "brief": "Write the tests, first, of the new Pydantic models of one provider's model catalogue in src/hscaffold/model/catalog/, exactly as the interface pins them. Specification: REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 and 2: a catalogue maps each tier (strong, mid, light) to a model and each reasoning level (low, medium, high) to the provider's own setting (an effort, a reasoning effort or a thinking budget), and holds each model's turn limit, context and price per token, a figure it does not know being `not known`. Also BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) and D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): tiers and levels are generic words, and a catalogue is data.\n\nWhat to write:\n- tests/model/catalog/test_enums.py: one TestEnums class: every member of ReasoningKind and ReasoningLevel with its kebab-case value, @unique, values without underscore, and the enums of the file sorted by name.\n- tests/model/catalog/entry/test_entry.py: TestModelEntry with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also check that \"not-known\" becomes None for every figure, that kebab-case keys (turn-limit, context-tokens, input-usd-per-token, output-usd-per-token) and field names are both accepted, that a bool, a negative price, a turn limit or context below 1, and an empty name are refused with their own exception (parametrize), and that the model is frozen.\n- tests/model/catalog/setting/test_setting.py: TestReasoningSetting with the six model tests, members and values accepted, bad level, kind or value refused with their exceptions.\n- tests/model/catalog/provider/test_provider.py: TestProviderCatalog with the six model tests, plus the cross-field rules: reasoning without a reasoning-kind, a reasoning-kind with fewer than three levels -> SEProviderCatalogReasoningMismatch; a tier whose model has no models entry -> SEProviderCatalogTierWithoutModel; duplicate model names -> SEProviderCatalogInvalidModels; a missing tier -> SEProviderCatalogInvalidTiers; a non-kebab provider -> SEProviderCatalogInvalidProvider; an int reasoning value 1024 becomes \"1024\"; a numeric version is refused.\n\nRules: AGENT.md \"Tests\" (one Test<Subject> class per file, no __init__.py, sentence-named tests, pytest.raises with the specific exception, no mocks), British English. Import the exceptions from their exception packages. The tests fail until K08 creates the modules: that is expected.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/catalog/enums.py (new):\n- @unique class ReasoningKind(StrEnum): EFFORT = \"effort\", REASONING_EFFORT = \"reasoning-effort\", THINKING_BUDGET = \"thinking-budget\".\n- @unique class ReasoningLevel(StrEnum): LOW = \"low\", MEDIUM = \"medium\", HIGH = \"high\".\n(ReasoningKind comes first: the enums of the file are sorted by name.)\n\nModule src/hscaffold/model/catalog/entry/entry.py (new):\n- class ModelEntry(pydantic.BaseModel): one model of a provider's catalogue.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  ClassVars: NOT_KNOWN: ClassVar[str] = \"not-known\"; TURN_LIMIT_MIN: ClassVar[int] = 1; CONTEXT_TOKENS_MIN: ClassVar[int] = 1; PRICE_MIN: ClassVar[float] = 0.0\n  Fields (YAML key in brackets), each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - name: str [name]: required, a stripped non-empty string, else SEModelEntryInvalidName\n  - turn_limit: Optional[int] = None [turn-limit]: an int >= TURN_LIMIT_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidTurnLimit\n  - context_tokens: Optional[int] = None [context-tokens]: an int >= CONTEXT_TOKENS_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidContextTokens\n  - input_usd_per_token: Optional[float] = None [input-usd-per-token]: an int or float >= PRICE_MIN, never a bool, returned as a float; None or \"not-known\" give None; else SEModelEntryInvalidPrice\n  - output_usd_per_token: Optional[float] = None [output-usd-per-token]: same rule, else SEModelEntryInvalidPrice\n  None means the figure is not known.\n- Exceptions in src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py, re-exported by src/hscaffold/model/catalog/entry/exception/__init__.py in a sorted __all__: SEInvalidModelEntryException(SEInvalidModelException of hscaffold.exception) first, then SEModelEntryInvalidContextTokens, SEModelEntryInvalidName, SEModelEntryInvalidPrice, SEModelEntryInvalidTurnLimit, each a subclass of SEInvalidModelEntryException built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/setting/setting.py (new):\n- class ReasoningSetting(BaseModel): the provider's own setting for one reasoning level. model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - level: ReasoningLevel: a member or its value, else SEReasoningSettingInvalidLevel\n  - kind: ReasoningKind: a member or its value, else SEReasoningSettingInvalidKind\n  - value: str: a stripped non-empty string, else SEReasoningSettingInvalidValue\n- Exceptions in src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidReasoningSettingException(SEInvalidModelException), SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue, built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/provider/provider.py (new):\n- class ProviderCatalog(BaseModel): the model catalogue of one provider. model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  - provider: str [provider]: a non-empty kebab-case id (lowercase letters, digits and single hyphens), else SEProviderCatalogInvalidProvider\n  - version: str [version]: a stripped non-empty string, a number refused, else SEProviderCatalogInvalidVersion\n  - reasoning_kind: Optional[ReasoningKind] = None [reasoning-kind]: a member, its value or None, else SEProviderCatalogInvalidReasoningKind\n  - tiers: Dict[AgentTier, str] [tiers]: AgentTier of hscaffold.model.run.agent.enums (STRONG \"strong\", MID \"mid\", LIGHT \"light\"), members or values as keys; exactly the three tiers, each a stripped non-empty model name; else SEProviderCatalogInvalidTiers\n  - reasoning: Dict[ReasoningLevel, str] = {} (default_factory=dict) [reasoning]: None gives {}; keys ReasoningLevel members or values; values non-empty strings or ints (an int, never a bool, becomes its decimal string: 1024 gives \"1024\"); else SEProviderCatalogInvalidReasoning\n  - models: List[ModelEntry] [models]: a list of ModelEntry or mappings validated by ModelEntry, with unique names, else SEProviderCatalogInvalidModels\n  - @model_validator(mode=\"after\"): reasoning_kind None with a non-empty reasoning, or reasoning_kind set with reasoning not holding exactly the three levels, raises SEProviderCatalogReasoningMismatch; a model named in tiers with no entry in models raises SEProviderCatalogTierWithoutModel.\n- Exceptions in src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidProviderCatalogException(SEInvalidModelException) first, then SEProviderCatalogInvalidModels, SEProviderCatalogInvalidProvider, SEProviderCatalogInvalidReasoning, SEProviderCatalogInvalidReasoningKind, SEProviderCatalogInvalidTiers, SEProviderCatalogInvalidVersion, SEProviderCatalogReasoningMismatch, SEProviderCatalogTierWithoutModel, built with (cause: str, action: str).",
    "done_when": "`uv run ruff check tests/model/catalog` and `uv run ruff format --check tests/model/catalog` pass, and `uv run pytest tests/model/catalog -n 2` collects every test file and fails only because the hscaffold.model.catalog modules of K08 do not exist yet.",
    "interface": "Module src/hscaffold/model/catalog/enums.py (new):\n- @unique class ReasoningKind(StrEnum): EFFORT = \"effort\", REASONING_EFFORT = \"reasoning-effort\", THINKING_BUDGET = \"thinking-budget\".\n- @unique class ReasoningLevel(StrEnum): LOW = \"low\", MEDIUM = \"medium\", HIGH = \"high\".\n(ReasoningKind comes first: the enums of the file are sorted by name.)\n\nModule src/hscaffold/model/catalog/entry/entry.py (new):\n- class ModelEntry(pydantic.BaseModel): one model of a provider's catalogue.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  ClassVars: NOT_KNOWN: ClassVar[str] = \"not-known\"; TURN_LIMIT_MIN: ClassVar[int] = 1; CONTEXT_TOKENS_MIN: ClassVar[int] = 1; PRICE_MIN: ClassVar[float] = 0.0\n  Fields (YAML key in brackets), each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - name: str [name]: required, a stripped non-empty string, else SEModelEntryInvalidName\n  - turn_limit: Optional[int] = None [turn-limit]: an int >= TURN_LIMIT_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidTurnLimit\n  - context_tokens: Optional[int] = None [context-tokens]: an int >= CONTEXT_TOKENS_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidContextTokens\n  - input_usd_per_token: Optional[float] = None [input-usd-per-token]: an int or float >= PRICE_MIN, never a bool, returned as a float; None or \"not-known\" give None; else SEModelEntryInvalidPrice\n  - output_usd_per_token: Optional[float] = None [output-usd-per-token]: same rule, else SEModelEntryInvalidPrice\n  None means the figure is not known.\n- Exceptions in src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py, re-exported by src/hscaffold/model/catalog/entry/exception/__init__.py in a sorted __all__: SEInvalidModelEntryException(SEInvalidModelException of hscaffold.exception) first, then SEModelEntryInvalidContextTokens, SEModelEntryInvalidName, SEModelEntryInvalidPrice, SEModelEntryInvalidTurnLimit, each a subclass of SEInvalidModelEntryException built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/setting/setting.py (new):\n- class ReasoningSetting(BaseModel): the provider's own setting for one reasoning level. model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - level: ReasoningLevel: a member or its value, else SEReasoningSettingInvalidLevel\n  - kind: ReasoningKind: a member or its value, else SEReasoningSettingInvalidKind\n  - value: str: a stripped non-empty string, else SEReasoningSettingInvalidValue\n- Exceptions in src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidReasoningSettingException(SEInvalidModelException), SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue, built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/provider/provider.py (new):\n- class ProviderCatalog(BaseModel): the model catalogue of one provider. model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  - provider: str [provider]: a non-empty kebab-case id (lowercase letters, digits and single hyphens), else SEProviderCatalogInvalidProvider\n  - version: str [version]: a stripped non-empty string, a number refused, else SEProviderCatalogInvalidVersion\n  - reasoning_kind: Optional[ReasoningKind] = None [reasoning-kind]: a member, its value or None, else SEProviderCatalogInvalidReasoningKind\n  - tiers: Dict[AgentTier, str] [tiers]: AgentTier of hscaffold.model.run.agent.enums (STRONG \"strong\", MID \"mid\", LIGHT \"light\"), members or values as keys; exactly the three tiers, each a stripped non-empty model name; else SEProviderCatalogInvalidTiers\n  - reasoning: Dict[ReasoningLevel, str] = {} (default_factory=dict) [reasoning]: None gives {}; keys ReasoningLevel members or values; values non-empty strings or ints (an int, never a bool, becomes its decimal string: 1024 gives \"1024\"); else SEProviderCatalogInvalidReasoning\n  - models: List[ModelEntry] [models]: a list of ModelEntry or mappings validated by ModelEntry, with unique names, else SEProviderCatalogInvalidModels\n  - @model_validator(mode=\"after\"): reasoning_kind None with a non-empty reasoning, or reasoning_kind set with reasoning not holding exactly the three levels, raises SEProviderCatalogReasoningMismatch; a model named in tiers with no entry in models raises SEProviderCatalogTierWithoutModel.\n- Exceptions in src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidProviderCatalogException(SEInvalidModelException) first, then SEProviderCatalogInvalidModels, SEProviderCatalogInvalidProvider, SEProviderCatalogInvalidReasoning, SEProviderCatalogInvalidReasoningKind, SEProviderCatalogInvalidTiers, SEProviderCatalogInvalidVersion, SEProviderCatalogReasoningMismatch, SEProviderCatalogTierWithoutModel, built with (cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests for the new capabilities and the reasoning and turn fields of AgentRequest",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/ai/test_enums.py",
      "tests/model/run/agent/request/test_request.py"
    ],
    "brief": "Update two existing test files, first, for the model changes the interface pins.\n\n1. tests/model/ai/test_enums.py: AdapterCapability gains REASONING_LEVELS = \"reasoning-levels\" and TURN_LIMIT = \"turn-limit\", the capability names REQ-T05-07 criterion 1 gives (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md). Extend the table of the existing class to the 12 members and keep every other test as it is.\n2. tests/model/run/agent/request/test_request.py: AgentRequest gains the optional reasoning and max_turns that I-T06-01 lists (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) turns these into the provider's setting. Add to the existing TestAgentRequest class:\n   - both default to None, and a request built without them equals today's (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md);\n   - a ReasoningLevel member or its value is accepted;\n   - a bad level gives SEAgentRequestInvalidReasoning;\n   - max_turns of 1 or more is accepted, and 0, a negative number, a bool, a float or a string give SEAgentRequestInvalidMaxTurns (parametrize);\n   - the six model tests still cover the new fields: extend the full construction and the round trip.\n\nKeep every existing test unchanged. Rules: AGENT.md \"Tests\". The new tests fail until K09 lands; the ReasoningLevel import needs K08.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/ai/enums.py: AdapterCapability gains two members after STRUCTURED_OUTPUT: REASONING_LEVELS = \"reasoning-levels\" and TURN_LIMIT = \"turn-limit\" (12 members in all, each listed under Attributes:). FileKind is unchanged.\n\nsrc/hscaffold/model/run/agent/request/request.py: AgentRequest (extra=\"forbid\", frozen=True; fields task_id, tier, prompt, tools, worktree and timeout_s unchanged) gains, after timeout_s:\n- TURNS_MIN: ClassVar[int] = 1\n- reasoning: Optional[ReasoningLevel] = Field(default=None, description=...): ReasoningLevel of hscaffold.model.catalog.enums (LOW \"low\", MEDIUM \"medium\", HIGH \"high\"). A member or its value is accepted and None stays None; anything else raises SEAgentRequestInvalidReasoning (validator validate_reasoning, mode=\"before\").\n- max_turns: Optional[int] = Field(default=None, description=...): an int >= TURNS_MIN, never a bool. None stays None; anything else raises SEAgentRequestInvalidMaxTurns (validator validate_max_turns, mode=\"before\").\nA request built without them equals today's request (D47).\nExceptions: src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py gains SEAgentRequestInvalidMaxTurns and SEAgentRequestInvalidReasoning, subclasses of SEInvalidAgentRequestException built with (cause: str, action: str), placed in name order after the base. src/hscaffold/model/run/agent/request/exception/__init__.py re-exports them in its sorted __all__.",
    "done_when": "`uv run ruff check tests/model/ai/test_enums.py tests/model/run/agent/request/test_request.py` passes, and `uv run pytest tests/model/ai/test_enums.py tests/model/run/agent/request/test_request.py -n 2` fails only on the new members and fields K09 adds.",
    "interface": "src/hscaffold/model/ai/enums.py: AdapterCapability gains two members after STRUCTURED_OUTPUT: REASONING_LEVELS = \"reasoning-levels\" and TURN_LIMIT = \"turn-limit\" (12 members in all, each listed under Attributes:). FileKind is unchanged.\n\nsrc/hscaffold/model/run/agent/request/request.py: AgentRequest (extra=\"forbid\", frozen=True; fields task_id, tier, prompt, tools, worktree and timeout_s unchanged) gains, after timeout_s:\n- TURNS_MIN: ClassVar[int] = 1\n- reasoning: Optional[ReasoningLevel] = Field(default=None, description=...): ReasoningLevel of hscaffold.model.catalog.enums (LOW \"low\", MEDIUM \"medium\", HIGH \"high\"). A member or its value is accepted and None stays None; anything else raises SEAgentRequestInvalidReasoning (validator validate_reasoning, mode=\"before\").\n- max_turns: Optional[int] = Field(default=None, description=...): an int >= TURNS_MIN, never a bool. None stays None; anything else raises SEAgentRequestInvalidMaxTurns (validator validate_max_turns, mode=\"before\").\nA request built without them equals today's request (D47).\nExceptions: src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py gains SEAgentRequestInvalidMaxTurns and SEAgentRequestInvalidReasoning, subclasses of SEInvalidAgentRequestException built with (cause: str, action: str), placed in name order after the base. src/hscaffold/model/run/agent/request/exception/__init__.py re-exports them in its sorted __all__.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests for ProviderCatalogFile and the packaged catalogues",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/catalog/provider/test_file.py"
    ],
    "brief": "Write the tests, first, of the reader of the provider catalogues and of the four packaged catalogues, as the interface pins them. Specification: REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 to 3: each adapter's TIER_MODELS becomes the first catalogue of its provider, with the same models, and a figure it does not know is not-known. Also D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): a catalogue is data, one per provider.\n\nWrite one TestProviderCatalogFile class in tests/catalog/provider/test_file.py:\n- path() joins the folder and <provider>.yaml.\n- providers() lists the sorted stems, and [] for a missing folder.\n- A valid YAML written to tmp_path is read into a ProviderCatalog, with kebab-case keys and not-known figures giving None.\n- Refusals, each with its own exception (parametrize where one behaviour): a missing file gives SECatalogMissing; a folder in place of the file, or bytes that are not UTF-8, give SECatalogUnreadable; broken YAML gives SECatalogUnparsable; data refused by ProviderCatalog gives SECatalogInvalid; a provider key different from the file name gives SECatalogInvalid.\n- The packaged folder (ProviderCatalogFile() with no folder) gives providers() == [\"anthropic\", \"cursor\", \"google\", \"openai\"]. Each of the four reads with the exact tiers, reasoning-kind and reasoning values of the interface. Every model of each tier has an entry. Every turn_limit, context_tokens, input_usd_per_token and output_usd_per_token is None (not known, as the ticket's assumptions say).\n- Nothing is written to the packaged folder.\n\nRules: AGENT.md \"Tests\" (real files in tmp_path, no mocks, specific exceptions, sentence names). The tests fail until K10 lands.\n\nInterface (the tests and the code meet on it): Uses ProviderCatalog of src/hscaffold/model/catalog/provider/provider.py. Its fields are provider: str, version: str, reasoning_kind: Optional[ReasoningKind], tiers: Dict[AgentTier, str], reasoning: Dict[ReasoningLevel, str] and models: List[ModelEntry], with the kebab-case YAML keys provider, version, reasoning-kind, tiers, reasoning and models. ModelEntry's keys are name, turn-limit, context-tokens, input-usd-per-token and output-usd-per-token, each figure a number or \"not-known\" (None in the model). ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\") and ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") are in src/hscaffold/model/catalog/enums.py.\n\nModule src/hscaffold/catalog/provider/file.py (new; src/hscaffold/catalog/__init__.py and src/hscaffold/catalog/provider/__init__.py are empty):\n- class ProviderCatalogFile: reads the model catalogue of one provider, one YAML file per provider named <provider>.yaml.\n  - SUFFIX: ClassVar[str] = \".yaml\"; DATA_FOLDER: ClassVar[str] = \"data\"\n  - def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None: self.folder is folder when given, else the packaged folder src/hscaffold/catalog/data (Path(__file__).resolve().parents[1] / DATA_FOLDER); self.logger = logger if logger else getLogger(__name__)\n  - def path(self, provider: str) -> Path: self.folder / f\"{provider}{SUFFIX}\"\n  - def providers(self) -> List[str]: the stems of the *.yaml files of the folder, sorted; [] when the folder does not exist\n  - def read(self, provider: str) -> ProviderCatalog: reads path(provider) as UTF-8, parses it with yaml.safe_load and validates it with ProviderCatalog.model_validate. It raises SECatalogMissing when the file does not exist; SECatalogUnreadable for a folder, an unreadable file or text that is not UTF-8; SECatalogUnparsable for text that is not YAML; and SECatalogInvalid when ProviderCatalog refuses the data (its SEInvalidModelException or a pydantic ValidationError) or when its provider key differs from the provider asked for. It logs INFO once read and ERROR before each raise, and never logs a value of the file.\n- Exceptions in src/hscaffold/catalog/exception/catalog_errors.py, re-exported by src/hscaffold/catalog/exception/__init__.py in a sorted __all__: SECatalogError(SEError of hscaffold.exception), the family base, first, then SECatalogInvalid, SECatalogMissing, SECatalogUnparsable and SECatalogUnreadable, each built with (cause: str, action: str).\n\nPackaged data in src/hscaffold/catalog/data/. Each file has version \"1\" and one models entry per distinct model of its tiers, with turn-limit, context-tokens, input-usd-per-token and output-usd-per-token all \"not-known\":\n- anthropic.yaml: provider anthropic; reasoning-kind effort; tiers strong opus, mid sonnet, light haiku; reasoning low \"low\", medium \"medium\", high \"high\".\n- openai.yaml: provider openai; reasoning-kind reasoning-effort; tiers strong gpt-5-codex, mid gpt-5, light gpt-5-codex-mini; reasoning low \"low\", medium \"medium\", high \"high\".\n- google.yaml: provider google; reasoning-kind thinking-budget; tiers strong gemini-2.5-pro, mid gemini-2.5-flash, light gemini-2.5-flash-lite; reasoning low \"1024\", medium \"8192\", high \"24576\".\n- cursor.yaml: provider cursor; no reasoning-kind and no reasoning; tiers strong default, mid default, light default.\nProviderCatalogFile().providers() == [\"anthropic\", \"cursor\", \"google\", \"openai\"].",
    "done_when": "`uv run ruff check tests/catalog` passes and `uv run pytest tests/catalog -n 2` collects the tests and fails only because hscaffold.catalog of K10 does not exist yet.",
    "interface": "Uses ProviderCatalog of src/hscaffold/model/catalog/provider/provider.py. Its fields are provider: str, version: str, reasoning_kind: Optional[ReasoningKind], tiers: Dict[AgentTier, str], reasoning: Dict[ReasoningLevel, str] and models: List[ModelEntry], with the kebab-case YAML keys provider, version, reasoning-kind, tiers, reasoning and models. ModelEntry's keys are name, turn-limit, context-tokens, input-usd-per-token and output-usd-per-token, each figure a number or \"not-known\" (None in the model). ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\") and ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") are in src/hscaffold/model/catalog/enums.py.\n\nModule src/hscaffold/catalog/provider/file.py (new; src/hscaffold/catalog/__init__.py and src/hscaffold/catalog/provider/__init__.py are empty):\n- class ProviderCatalogFile: reads the model catalogue of one provider, one YAML file per provider named <provider>.yaml.\n  - SUFFIX: ClassVar[str] = \".yaml\"; DATA_FOLDER: ClassVar[str] = \"data\"\n  - def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None: self.folder is folder when given, else the packaged folder src/hscaffold/catalog/data (Path(__file__).resolve().parents[1] / DATA_FOLDER); self.logger = logger if logger else getLogger(__name__)\n  - def path(self, provider: str) -> Path: self.folder / f\"{provider}{SUFFIX}\"\n  - def providers(self) -> List[str]: the stems of the *.yaml files of the folder, sorted; [] when the folder does not exist\n  - def read(self, provider: str) -> ProviderCatalog: reads path(provider) as UTF-8, parses it with yaml.safe_load and validates it with ProviderCatalog.model_validate. It raises SECatalogMissing when the file does not exist; SECatalogUnreadable for a folder, an unreadable file or text that is not UTF-8; SECatalogUnparsable for text that is not YAML; and SECatalogInvalid when ProviderCatalog refuses the data (its SEInvalidModelException or a pydantic ValidationError) or when its provider key differs from the provider asked for. It logs INFO once read and ERROR before each raise, and never logs a value of the file.\n- Exceptions in src/hscaffold/catalog/exception/catalog_errors.py, re-exported by src/hscaffold/catalog/exception/__init__.py in a sorted __all__: SECatalogError(SEError of hscaffold.exception), the family base, first, then SECatalogInvalid, SECatalogMissing, SECatalogUnparsable and SECatalogUnreadable, each built with (cause: str, action: str).\n\nPackaged data in src/hscaffold/catalog/data/. Each file has version \"1\" and one models entry per distinct model of its tiers, with turn-limit, context-tokens, input-usd-per-token and output-usd-per-token all \"not-known\":\n- anthropic.yaml: provider anthropic; reasoning-kind effort; tiers strong opus, mid sonnet, light haiku; reasoning low \"low\", medium \"medium\", high \"high\".\n- openai.yaml: provider openai; reasoning-kind reasoning-effort; tiers strong gpt-5-codex, mid gpt-5, light gpt-5-codex-mini; reasoning low \"low\", medium \"medium\", high \"high\".\n- google.yaml: provider google; reasoning-kind thinking-budget; tiers strong gemini-2.5-pro, mid gemini-2.5-flash, light gemini-2.5-flash-lite; reasoning low \"1024\", medium \"8192\", high \"24576\".\n- cursor.yaml: provider cursor; no reasoning-kind and no reasoning; tiers strong default, mid default, light default.\nProviderCatalogFile().providers() == [\"anthropic\", \"cursor\", \"google\", \"openai\"].",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests for the catalogue, reasoning and lack methods of the AiToolAdapter base",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapter/ai/tool/catalog_ai_tool.py",
      "tests/adapter/ai/tool/test_catalog.py",
      "tests/adapter/ai/tool/test_reasoning.py",
      "tests/adapter/ai/tool/test_lack.py",
      "tests/adapter/ai/antigravity/test_lacks.py"
    ],
    "brief": "Write the tests, first, of what the AiToolAdapter base of src/hscaffold/adapter/ai/tool.py gains, as the interface pins it. Specifications:\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): model_for_tier reads the provider's catalogue, and setting_for_reasoning(level) returns the provider's own setting, or no setting with reasoning-levels in lacks(). Its \"Versioning\" section says an adapter without the operation lists the lack by the engine's default.\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5 and 8.\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 7 and 8: an ignored level and a missing turn limit are reported, and the engine's time limit (timeout_s) stands in for the turns.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a request without the new keys behaves as today.\n\nFiles:\n- tests/adapter/ai/tool/catalog_ai_tool.py: one helper class, CatalogAiTool(AiToolAdapter). Make it concrete like tests/adapter/ai/stub_ai_tool.py, with CATALOG_PROVIDER = \"anthropic\", REASONING_ARGUMENTS = (\"--effort\", \"{value}\"), TURN_ARGUMENTS = (\"--max-turns\", \"{value}\"), CAPABILITIES = frozenset(AdapterCapability), and a _headless_command that returns the executable, \"--model\", the model, then self._reasoning_arguments(request) and self._turn_arguments(request). Tests change its ClassVars with monkeypatch.setattr: CATALOG_PROVIDER = \"cursor\" or None, CATALOG_FOLDER = tmp_path, CAPABILITIES without a member.\n- test_catalog.py (TestCatalog):\n  - catalog() reads the packaged anthropic catalogue once per instance.\n  - catalog() is None without CATALOG_PROVIDER, and then model_for_tier uses TIER_MODELS.\n  - model_for_tier gives opus, sonnet and haiku from the catalogue.\n  - A broken catalogue in CATALOG_FOLDER raises the SECatalog* error.\n  - A tier missing from TIER_MODELS still raises SEAdapterTierUnknown.\n- test_reasoning.py (TestReasoning):\n  - setting_for_reasoning gives ReasoningSetting(level, kind=EFFORT, value) for each level.\n  - It gives None, logged at WARNING (caplog), for a catalogue with no reasoning (cursor) or no catalogue.\n  - _reasoning_arguments and _turn_arguments, seen through headless_command with sys.executable as the executable: the arguments appear with the values; they are empty when the request has no reasoning or max_turns, and when the capability is not in CAPABILITIES.\n- test_lack.py (TestLack):\n  - lacks() appends the reasoning-levels and turn-limit lacks, with the exact REASONING_LACK and TURN_LACK texts and the DISPLAY_NAME, only for a capability neither in CAPABILITIES nor in LACKS. An existing LACKS row of that capability is not doubled.\n  - capability_gaps() stays [] for such an adapter.\n  - lacks_for(request) gives [] for a request without reasoning and max_turns. It gives the reasoning lack when the level cannot be passed and the turn lack when max_turns is set but TURN_LIMIT is missing, each logged at WARNING. The turn lack's replacement names timeout_s.\n- tests/adapter/ai/antigravity/test_lacks.py: the AntigravityAdapter source is not changed, but it now gets the two derived lacks. Update test_the_four_lacks_are_listed_in_order_with_their_texts: rename it for six lacks and append, after the four existing ones, Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"Antigravity CLI has no setting for a reasoning level, so the level is ignored.\") and Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"Antigravity CLI has no turn limit, so the engine's time limit stands in for it.\"). Keep its other tests; adjust only the assertions that the two new lacks change.\n\nThe tests/adapter/ai/tool/ folder holds four Python files at most, and test_tool.py beside it stays. Rules: AGENT.md \"Tests\", one Test class per file, the helper class in its own file, no mocks but monkeypatch of ClassVars. The tests fail until K11 lands.\n\nInterface (the tests and the code meet on it): src/hscaffold/adapter/ai/tool.py, class AiToolAdapter(ABC, Generic[OutputReaderT]): every existing member keeps its signature and behaviour. It gains the following.\nClassVars:\n- CATALOG_PROVIDER: ClassVar[Optional[str]] = None: the provider whose catalogue the adapter reads; None keeps the adapter's own TIER_MODELS.\n- CATALOG_FOLDER: ClassVar[Optional[Path]] = None: the folder of the catalogues; None for the packaged ones of ProviderCatalogFile.\n- TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {}: now defaulted, so only an adapter with no catalogue sets it.\n- REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass a reasoning setting, \"{value}\" replaced by ReasoningSetting.value.\n- TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass the turn limit, \"{value}\" replaced by str(request.max_turns).\n- REASONING_LACK: ClassVar[Tuple[str, str]] = (\"The tier's model alone, with the provider's default reasoning.\", \"{name} has no setting for a reasoning level, so the level is ignored.\")\n- TURN_LACK: ClassVar[Tuple[str, str]] = (\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", \"{name} has no turn limit, so the engine's time limit stands in for it.\")\n  Each is (replacement, message), with \"{name}\" replaced by DISPLAY_NAME.\nInternal helpers (sync):\n- def _tier_models(self) -> Dict[AgentTier, str]: dict(self.catalog().tiers) when catalog() is not None, else dict(self.TIER_MODELS). Subclasses may still override it, as the contract fakes do.\n- def _reasoning_arguments(self, request: AgentRequest) -> List[str]: [] when request.reasoning is None, when AdapterCapability.REASONING_LEVELS is not in CAPABILITIES, or when setting_for_reasoning(request.reasoning) is None; else [template.format(value=setting.value) for template in REASONING_ARGUMENTS].\n- def _turn_arguments(self, request: AgentRequest) -> List[str]: [] when request.max_turns is None or AdapterCapability.TURN_LIMIT is not in CAPABILITIES; else [template.format(value=str(request.max_turns)) for template in TURN_ARGUMENTS].\nPublic methods (sync, declared before the async check_available):\n- def catalog(self) -> Optional[ProviderCatalog]: None when CATALOG_PROVIDER is None; else ProviderCatalogFile(self.CATALOG_FOLDER).read(self.CATALOG_PROVIDER), read once per instance and kept. Raises SECatalogMissing, SECatalogUnreadable, SECatalogUnparsable and SECatalogInvalid (hscaffold.catalog.exception).\n- def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]: ReasoningSetting(level=level, kind=catalog.reasoning_kind, value=catalog.reasoning[level]) when the catalogue has a reasoning_kind and that level; else None, logged at WARNING. Never raises for a lack (I-T05-01).\n- def lacks(self) -> List[Lack]: the LACKS rows in order; then Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=REASONING_LACK[0], message=REASONING_LACK[1].format(name=DISPLAY_NAME)) when REASONING_LEVELS is neither in CAPABILITIES nor a LACKS row; then Lack(capability=AdapterCapability.TURN_LIMIT, replacement=TURN_LACK[0], message=TURN_LACK[1].format(name=DISPLAY_NAME)) on the same rule.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: the lacks one request meets, each logged at WARNING. First a reasoning-levels lack, when request.reasoning is set and either REASONING_LEVELS is not in CAPABILITIES or setting_for_reasoning(request.reasoning) is None. Then a turn-limit lack, when request.max_turns is set and TURN_LIMIT is not in CAPABILITIES. The texts are those of lacks(); a request with neither gives [] (D47).\n- model_for_tier(self, tier: AgentTier) -> str: signature unchanged; reads _tier_models() and raises SEAdapterTierUnknown as today.\n- capability_gaps(), describe() and headless_command(request) are unchanged; headless_command still passes model_for_tier(request.tier) to _headless_command(executable, request, model).\nWhat it uses:\n- ProviderCatalogFile from hscaffold.catalog.provider.file, and ProviderCatalog from hscaffold.model.catalog.provider.provider (tiers: Dict[AgentTier, str], reasoning_kind: Optional[ReasoningKind], reasoning: Dict[ReasoningLevel, str]).\n- ReasoningSetting (level, kind, value: str) from hscaffold.model.catalog.setting.setting, and ReasoningLevel and ReasoningKind from hscaffold.model.catalog.enums.\n- AdapterCapability.REASONING_LEVELS (\"reasoning-levels\") and TURN_LIMIT (\"turn-limit\") of hscaffold.model.ai.enums.\n- AgentRequest.reasoning: Optional[ReasoningLevel] = None and AgentRequest.max_turns: Optional[int] = None.\nPackaged anthropic catalogue: tiers opus, sonnet and haiku; reasoning-kind effort; reasoning \"low\", \"medium\" and \"high\". The cursor catalogue has no reasoning.\nAn adapter this ticket leaves unchanged, AntigravityAdapter (DISPLAY_NAME \"Antigravity CLI\", explicit CAPABILITIES without the two new members), gets lacks() == its four LACKS rows, then the reasoning-levels lack, then the turn-limit lack, with the texts above.",
    "done_when": "`uv run ruff check tests/adapter/ai/tool tests/adapter/ai/antigravity/test_lacks.py` passes, and `uv run pytest tests/adapter/ai/tool tests/adapter/ai/antigravity/test_lacks.py -n 2` collects every test and fails only on what K08 to K11 add.",
    "interface": "src/hscaffold/adapter/ai/tool.py, class AiToolAdapter(ABC, Generic[OutputReaderT]): every existing member keeps its signature and behaviour. It gains the following.\nClassVars:\n- CATALOG_PROVIDER: ClassVar[Optional[str]] = None: the provider whose catalogue the adapter reads; None keeps the adapter's own TIER_MODELS.\n- CATALOG_FOLDER: ClassVar[Optional[Path]] = None: the folder of the catalogues; None for the packaged ones of ProviderCatalogFile.\n- TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {}: now defaulted, so only an adapter with no catalogue sets it.\n- REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass a reasoning setting, \"{value}\" replaced by ReasoningSetting.value.\n- TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass the turn limit, \"{value}\" replaced by str(request.max_turns).\n- REASONING_LACK: ClassVar[Tuple[str, str]] = (\"The tier's model alone, with the provider's default reasoning.\", \"{name} has no setting for a reasoning level, so the level is ignored.\")\n- TURN_LACK: ClassVar[Tuple[str, str]] = (\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", \"{name} has no turn limit, so the engine's time limit stands in for it.\")\n  Each is (replacement, message), with \"{name}\" replaced by DISPLAY_NAME.\nInternal helpers (sync):\n- def _tier_models(self) -> Dict[AgentTier, str]: dict(self.catalog().tiers) when catalog() is not None, else dict(self.TIER_MODELS). Subclasses may still override it, as the contract fakes do.\n- def _reasoning_arguments(self, request: AgentRequest) -> List[str]: [] when request.reasoning is None, when AdapterCapability.REASONING_LEVELS is not in CAPABILITIES, or when setting_for_reasoning(request.reasoning) is None; else [template.format(value=setting.value) for template in REASONING_ARGUMENTS].\n- def _turn_arguments(self, request: AgentRequest) -> List[str]: [] when request.max_turns is None or AdapterCapability.TURN_LIMIT is not in CAPABILITIES; else [template.format(value=str(request.max_turns)) for template in TURN_ARGUMENTS].\nPublic methods (sync, declared before the async check_available):\n- def catalog(self) -> Optional[ProviderCatalog]: None when CATALOG_PROVIDER is None; else ProviderCatalogFile(self.CATALOG_FOLDER).read(self.CATALOG_PROVIDER), read once per instance and kept. Raises SECatalogMissing, SECatalogUnreadable, SECatalogUnparsable and SECatalogInvalid (hscaffold.catalog.exception).\n- def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]: ReasoningSetting(level=level, kind=catalog.reasoning_kind, value=catalog.reasoning[level]) when the catalogue has a reasoning_kind and that level; else None, logged at WARNING. Never raises for a lack (I-T05-01).\n- def lacks(self) -> List[Lack]: the LACKS rows in order; then Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=REASONING_LACK[0], message=REASONING_LACK[1].format(name=DISPLAY_NAME)) when REASONING_LEVELS is neither in CAPABILITIES nor a LACKS row; then Lack(capability=AdapterCapability.TURN_LIMIT, replacement=TURN_LACK[0], message=TURN_LACK[1].format(name=DISPLAY_NAME)) on the same rule.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: the lacks one request meets, each logged at WARNING. First a reasoning-levels lack, when request.reasoning is set and either REASONING_LEVELS is not in CAPABILITIES or setting_for_reasoning(request.reasoning) is None. Then a turn-limit lack, when request.max_turns is set and TURN_LIMIT is not in CAPABILITIES. The texts are those of lacks(); a request with neither gives [] (D47).\n- model_for_tier(self, tier: AgentTier) -> str: signature unchanged; reads _tier_models() and raises SEAdapterTierUnknown as today.\n- capability_gaps(), describe() and headless_command(request) are unchanged; headless_command still passes model_for_tier(request.tier) to _headless_command(executable, request, model).\nWhat it uses:\n- ProviderCatalogFile from hscaffold.catalog.provider.file, and ProviderCatalog from hscaffold.model.catalog.provider.provider (tiers: Dict[AgentTier, str], reasoning_kind: Optional[ReasoningKind], reasoning: Dict[ReasoningLevel, str]).\n- ReasoningSetting (level, kind, value: str) from hscaffold.model.catalog.setting.setting, and ReasoningLevel and ReasoningKind from hscaffold.model.catalog.enums.\n- AdapterCapability.REASONING_LEVELS (\"reasoning-levels\") and TURN_LIMIT (\"turn-limit\") of hscaffold.model.ai.enums.\n- AgentRequest.reasoning: Optional[ReasoningLevel] = None and AgentRequest.max_turns: Optional[int] = None.\nPackaged anthropic catalogue: tiers opus, sonnet and haiku; reasoning-kind effort; reasoning \"low\", \"medium\" and \"high\". The cursor catalogue has no reasoning.\nAn adapter this ticket leaves unchanged, AntigravityAdapter (DISPLAY_NAME \"Antigravity CLI\", explicit CAPABILITIES without the two new members), gets lacks() == its four LACKS rows, then the reasoning-levels lack, then the turn-limit lack, with the texts above.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Contract suite over every catalogue tier and reasoning level",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/catalog/conftest.py",
      "tests/contract/ai/catalog/test_catalog.py",
      "tests/contract/ai/catalog/test_reasoning.py",
      "tests/contract/ai/catalog/test_command.py",
      "tests/contract/ai/catalog/test_lack.py"
    ],
    "brief": "Write the contract suite of the ticket in tests/contract/ai/catalog/, first, over the four first-party adapters (ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter), as the interface pins them. It covers the six acceptance criteria of TICKET.md (docs/tickets/T5.16/TICKET.md). Specifications:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 2, 3, 5, 7 and 8.\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), \"Tests\": the headless command is built for each tier and each reasoning level of the catalogue, against a stand-in executable.\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 7 and 8.\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFiles:\n- conftest.py: a parametrised adapter-case fixture (ids claude-code, codex, gemini, cursor) holding each adapter's expected models, reasoning kind and values, and expected lacks from the interface. Add a stand-in executable fixture built like tests/contract/ai/headless/conftest.py: a launcher in tmp_path that runs tests.contract.ai.headless.stand_in_tool.StandInTool, with the same environment variables, so it works on Windows, macOS and Linux. Executables: claude, codex, gemini, and grok for Cursor. Add a request builder that makes an AgentRequest for a tier, a level, max_turns and tools.\n- test_catalog.py (TestCatalog): AC1 and AC3. catalog() is not None and its provider is the expected one. model_for_tier gives, for every tier, today's T5.02 model; write the table literally in the test. Every tier's model has a catalogue entry with turn_limit, context_tokens and both prices present as fields and None (not known).\n- test_reasoning.py (TestReasoning): AC2. For each level, setting_for_reasoning gives the expected kind and value. Cursor gives None for every level.\n- test_command.py (TestCommand): AC5 and AC6.\n  - For every tier and every level of the adapter's catalogue (every ReasoningLevel), and for the read-only ([read, search]) and the editing (all tools) agent, headless_command builds a HeadlessCommand against the stand-in executable.\n  - Where the adapter passes reasoning, the expected arguments carry the setting's value at the place the interface pins.\n  - With max_turns set, Claude Code carries \"--max-turns\" and the number.\n  - A request without reasoning and max_turns has none of \"--effort\", \"--max-turns\" or \"model_reasoning_effort=...\" in its arguments: today's command.\n- test_lack.py (TestLack): AC4. The capabilities of lacks() equal the expected lists of the interface. capability_gaps() == []. lacks_for gives [] for a request without the new keys, the reasoning-levels lack for Gemini and Cursor when a level is asked, and the turn-limit lack for Codex, Gemini and Cursor when max_turns is set, whose replacement names timeout_s. Claude Code gives [] in both cases.\n\nDo not change any existing file of tests/contract/ai/: the T5.02 suite must pass unchanged (AC1). Rules: AGENT.md \"Tests\", one Test class per file, no __init__.py, no mocks. The tests fail until K12 and K13 land.\n\nInterface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "done_when": "`uv run ruff check tests/contract/ai/catalog` passes, and `uv run pytest tests/contract/ai/catalog -n 2` collects every test and fails only on what K08 to K13 add.",
    "interface": "Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests for the Claude Code and Codex adapters on their catalogues",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapter/ai/claude/code/test_headless.py",
      "tests/adapter/ai/claude/code/test_tool.py",
      "tests/adapter/ai/codex/test_headless.py",
      "tests/adapter/ai/codex/test_lacks.py"
    ],
    "brief": "Extend, first, the existing unit tests of the Claude Code and Codex adapters for what the interface pins. Add tests to the existing Test classes and keep every existing test unchanged, except the Codex lack list below. Specifications:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3 and 7.\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): model_for_tier and setting_for_reasoning.\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 7 and 8.\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to add:\n- Claude Code, test_tool.py:\n  - CATALOG_PROVIDER is \"anthropic\", and the class no longer defines TIER_MODELS in its own __dict__.\n  - model_for_tier gives opus, sonnet and haiku.\n  - setting_for_reasoning gives kind EFFORT with \"low\", \"medium\" and \"high\".\n  - lacks() stays [], and lacks_for a request with reasoning and max_turns is [].\n- Claude Code, test_headless.py:\n  - A request with reasoning HIGH carries \"--effort\", \"high\" after \"--output-format\", \"json\".\n  - max_turns 5 carries \"--max-turns\", \"5\".\n  - Both come before \"--allowedTools\".\n  - Without them, the arguments are exactly today's.\n- Codex, test_lacks.py:\n  - Change test_what_codex_lacks_is_listed_in_order to [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n  - The turn-limit lack has the replacement \"The engine's time limit, the timeout_s of the request, stands in for the turns.\" and the message \"Codex has no turn limit, so the engine's time limit stands in for it.\".\n  - REASONING_LEVELS is in CAPABILITIES. Keep the coverage test.\n  - CATALOG_PROVIDER is \"openai\"; model_for_tier gives gpt-5-codex, gpt-5 and gpt-5-codex-mini; setting_for_reasoning gives kind REASONING_EFFORT.\n- Codex, test_headless.py:\n  - Reasoning MEDIUM carries \"-c\", \"model_reasoning_effort=medium\" just before the final \"-\".\n  - max_turns adds no argument, and lacks_for names TURN_LIMIT.\n  - Without the keys, the command is today's.\n\nBuild requests with AgentRequest(task_id, tier, prompt, tools, worktree, timeout_s, reasoning=..., max_turns=...), and use sys.executable as the executable, as the existing headless tests do. The folder tests/adapter/ai/codex already holds 5 Python files: add no file there. Rules: AGENT.md \"Tests\". The new tests fail until K12 lands.\n\nInterface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "done_when": "`uv run ruff check tests/adapter/ai/claude/code tests/adapter/ai/codex` passes, and `uv run pytest tests/adapter/ai/claude/code tests/adapter/ai/codex -n 2` fails only on the new assertions that K08 to K12 satisfy.",
    "interface": "Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests for the Gemini CLI and Cursor adapters on their catalogues",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapter/ai/gemini/test_headless.py",
      "tests/adapter/ai/gemini/test_lacks.py",
      "tests/adapter/ai/cursor/test_headless.py",
      "tests/adapter/ai/cursor/test_lacks.py"
    ],
    "brief": "Extend, first, the existing unit tests of the Gemini CLI and Cursor adapters for what the interface pins. Add tests to the existing Test classes and change only the assertions the new lacks change. Specifications:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5 and 7.\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 4, 7 and 8: a tool with one model maps every tier to it, and a missing setting is reported.\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to change and add:\n- Gemini, test_lacks.py:\n  - test_gemini_lacks_only_structured_output... becomes the list [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT]; rename it to say so.\n  - The expected CAPABILITIES becomes frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - The two derived lacks have the exact texts of the interface, with \"Gemini CLI\".\n  - CATALOG_PROVIDER is \"google\"; model_for_tier gives the three gemini-2.5 models.\n  - setting_for_reasoning gives kind THINKING_BUDGET with \"1024\", \"8192\" and \"24576\": the provider has the setting even though the CLI cannot pass it.\n- Gemini, test_headless.py:\n  - A request with reasoning and max_turns builds the same arguments as without them.\n  - lacks_for names REASONING_LEVELS then TURN_LIMIT.\n- Cursor, test_lacks.py:\n  - The list becomes [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT]; every message still names \"Cursor\". CAPABILITIES is unchanged.\n  - CATALOG_PROVIDER is \"cursor\"; model_for_tier gives \"default\" for every tier.\n  - setting_for_reasoning is None for every level.\n- Cursor, test_headless.py:\n  - The command with reasoning and max_turns equals the command without them.\n  - lacks_for names both.\n\nUse sys.executable as the executable and AgentRequest(..., reasoning=..., max_turns=...), as the existing tests do. Both folders already hold 5 Python files: add no file. Rules: AGENT.md \"Tests\". The new tests fail until K13 lands.\n\nInterface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "done_when": "`uv run ruff check tests/adapter/ai/gemini tests/adapter/ai/cursor` passes, and `uv run pytest tests/adapter/ai/gemini tests/adapter/ai/cursor -n 2` fails only on the new assertions that K08 to K13 satisfy.",
    "interface": "Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Catalogue models: ReasoningKind, ReasoningLevel, ModelEntry, ReasoningSetting, ProviderCatalog",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/catalog/__init__.py",
      "src/hscaffold/model/catalog/enums.py",
      "src/hscaffold/model/catalog/entry/__init__.py",
      "src/hscaffold/model/catalog/entry/entry.py",
      "src/hscaffold/model/catalog/entry/exception/__init__.py",
      "src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py",
      "src/hscaffold/model/catalog/setting/__init__.py",
      "src/hscaffold/model/catalog/setting/setting.py",
      "src/hscaffold/model/catalog/setting/exception/__init__.py",
      "src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py",
      "src/hscaffold/model/catalog/provider/__init__.py",
      "src/hscaffold/model/catalog/provider/provider.py",
      "src/hscaffold/model/catalog/provider/exception/__init__.py",
      "src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py"
    ],
    "brief": "Create the Pydantic models of one provider's model catalogue in src/hscaffold/model/catalog/, exactly as the interface pins them, so that the tests of K01 (tests/model/catalog/) pass. Specifications:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 and 2: the tier to model, the reasoning level to the provider's own setting, and each model's turn limit, context and price per token, a figure not known being `not known`.\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).\n\nFollow AGENT.md \"Pydantic models\", \"Models (D37)\", \"Exceptions\", \"File shape\" and \"Data names (D38)\":\n- Every field has Field(description=...) and a validate_<field> mode=\"before\" validator that raises its own exception, without @classmethod.\n- bool is refused for numbers; strings are stripped and empty ones refused.\n- extra=\"forbid\", frozen=True, and kebab-case aliases as in src/hscaffold/model/credit/grant/grant.py.\n- The model layer imports only hscaffold.model and hscaffold.exception, and never logs.\n- Google docstrings with Attributes: listing every field and ClassVar, British English, messages as \"Invalid <field>: {value!r}.\" then \"Must be ...\" on two lines, the first ending with # noqa: E501.\n- Grouped exception files follow src/hscaffold/model/run/agent/request/exception/: the base first, the others sorted, re-exported by the package's __init__.py in a sorted __all__.\nKeep every folder at five Python files or fewer.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/catalog/enums.py (new):\n- @unique class ReasoningKind(StrEnum): EFFORT = \"effort\", REASONING_EFFORT = \"reasoning-effort\", THINKING_BUDGET = \"thinking-budget\".\n- @unique class ReasoningLevel(StrEnum): LOW = \"low\", MEDIUM = \"medium\", HIGH = \"high\".\n(ReasoningKind comes first: the enums of the file are sorted by name.)\n\nModule src/hscaffold/model/catalog/entry/entry.py (new):\n- class ModelEntry(pydantic.BaseModel): one model of a provider's catalogue.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  ClassVars: NOT_KNOWN: ClassVar[str] = \"not-known\"; TURN_LIMIT_MIN: ClassVar[int] = 1; CONTEXT_TOKENS_MIN: ClassVar[int] = 1; PRICE_MIN: ClassVar[float] = 0.0\n  Fields (YAML key in brackets), each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - name: str [name]: required, a stripped non-empty string, else SEModelEntryInvalidName\n  - turn_limit: Optional[int] = None [turn-limit]: an int >= TURN_LIMIT_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidTurnLimit\n  - context_tokens: Optional[int] = None [context-tokens]: an int >= CONTEXT_TOKENS_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidContextTokens\n  - input_usd_per_token: Optional[float] = None [input-usd-per-token]: an int or float >= PRICE_MIN, never a bool, returned as a float; None or \"not-known\" give None; else SEModelEntryInvalidPrice\n  - output_usd_per_token: Optional[float] = None [output-usd-per-token]: same rule, else SEModelEntryInvalidPrice\n  None means the figure is not known.\n- Exceptions in src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py, re-exported by src/hscaffold/model/catalog/entry/exception/__init__.py in a sorted __all__: SEInvalidModelEntryException(SEInvalidModelException of hscaffold.exception) first, then SEModelEntryInvalidContextTokens, SEModelEntryInvalidName, SEModelEntryInvalidPrice, SEModelEntryInvalidTurnLimit, each a subclass of SEInvalidModelEntryException built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/setting/setting.py (new):\n- class ReasoningSetting(BaseModel): the provider's own setting for one reasoning level. model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - level: ReasoningLevel: a member or its value, else SEReasoningSettingInvalidLevel\n  - kind: ReasoningKind: a member or its value, else SEReasoningSettingInvalidKind\n  - value: str: a stripped non-empty string, else SEReasoningSettingInvalidValue\n- Exceptions in src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidReasoningSettingException(SEInvalidModelException), SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue, built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/provider/provider.py (new):\n- class ProviderCatalog(BaseModel): the model catalogue of one provider. model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  - provider: str [provider]: a non-empty kebab-case id (lowercase letters, digits and single hyphens), else SEProviderCatalogInvalidProvider\n  - version: str [version]: a stripped non-empty string, a number refused, else SEProviderCatalogInvalidVersion\n  - reasoning_kind: Optional[ReasoningKind] = None [reasoning-kind]: a member, its value or None, else SEProviderCatalogInvalidReasoningKind\n  - tiers: Dict[AgentTier, str] [tiers]: AgentTier of hscaffold.model.run.agent.enums (STRONG \"strong\", MID \"mid\", LIGHT \"light\"), members or values as keys; exactly the three tiers, each a stripped non-empty model name; else SEProviderCatalogInvalidTiers\n  - reasoning: Dict[ReasoningLevel, str] = {} (default_factory=dict) [reasoning]: None gives {}; keys ReasoningLevel members or values; values non-empty strings or ints (an int, never a bool, becomes its decimal string: 1024 gives \"1024\"); else SEProviderCatalogInvalidReasoning\n  - models: List[ModelEntry] [models]: a list of ModelEntry or mappings validated by ModelEntry, with unique names, else SEProviderCatalogInvalidModels\n  - @model_validator(mode=\"after\"): reasoning_kind None with a non-empty reasoning, or reasoning_kind set with reasoning not holding exactly the three levels, raises SEProviderCatalogReasoningMismatch; a model named in tiers with no entry in models raises SEProviderCatalogTierWithoutModel.\n- Exceptions in src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidProviderCatalogException(SEInvalidModelException) first, then SEProviderCatalogInvalidModels, SEProviderCatalogInvalidProvider, SEProviderCatalogInvalidReasoning, SEProviderCatalogInvalidReasoningKind, SEProviderCatalogInvalidTiers, SEProviderCatalogInvalidVersion, SEProviderCatalogReasoningMismatch, SEProviderCatalogTierWithoutModel, built with (cause: str, action: str).",
    "done_when": "`uv run pytest tests/model/catalog -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/catalog` and `uv run mypy src/hscaffold/model/catalog` report nothing.",
    "interface": "Module src/hscaffold/model/catalog/enums.py (new):\n- @unique class ReasoningKind(StrEnum): EFFORT = \"effort\", REASONING_EFFORT = \"reasoning-effort\", THINKING_BUDGET = \"thinking-budget\".\n- @unique class ReasoningLevel(StrEnum): LOW = \"low\", MEDIUM = \"medium\", HIGH = \"high\".\n(ReasoningKind comes first: the enums of the file are sorted by name.)\n\nModule src/hscaffold/model/catalog/entry/entry.py (new):\n- class ModelEntry(pydantic.BaseModel): one model of a provider's catalogue.\n  model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  ClassVars: NOT_KNOWN: ClassVar[str] = \"not-known\"; TURN_LIMIT_MIN: ClassVar[int] = 1; CONTEXT_TOKENS_MIN: ClassVar[int] = 1; PRICE_MIN: ClassVar[float] = 0.0\n  Fields (YAML key in brackets), each with Field(description=...) and a validate_<field> mode=\"before\" validator:\n  - name: str [name]: required, a stripped non-empty string, else SEModelEntryInvalidName\n  - turn_limit: Optional[int] = None [turn-limit]: an int >= TURN_LIMIT_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidTurnLimit\n  - context_tokens: Optional[int] = None [context-tokens]: an int >= CONTEXT_TOKENS_MIN, never a bool; None or \"not-known\" give None; else SEModelEntryInvalidContextTokens\n  - input_usd_per_token: Optional[float] = None [input-usd-per-token]: an int or float >= PRICE_MIN, never a bool, returned as a float; None or \"not-known\" give None; else SEModelEntryInvalidPrice\n  - output_usd_per_token: Optional[float] = None [output-usd-per-token]: same rule, else SEModelEntryInvalidPrice\n  None means the figure is not known.\n- Exceptions in src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py, re-exported by src/hscaffold/model/catalog/entry/exception/__init__.py in a sorted __all__: SEInvalidModelEntryException(SEInvalidModelException of hscaffold.exception) first, then SEModelEntryInvalidContextTokens, SEModelEntryInvalidName, SEModelEntryInvalidPrice, SEModelEntryInvalidTurnLimit, each a subclass of SEInvalidModelEntryException built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/setting/setting.py (new):\n- class ReasoningSetting(BaseModel): the provider's own setting for one reasoning level. model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - level: ReasoningLevel: a member or its value, else SEReasoningSettingInvalidLevel\n  - kind: ReasoningKind: a member or its value, else SEReasoningSettingInvalidKind\n  - value: str: a stripped non-empty string, else SEReasoningSettingInvalidValue\n- Exceptions in src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidReasoningSettingException(SEInvalidModelException), SEReasoningSettingInvalidKind, SEReasoningSettingInvalidLevel, SEReasoningSettingInvalidValue, built with (cause: str, action: str).\n\nModule src/hscaffold/model/catalog/provider/provider.py (new):\n- class ProviderCatalog(BaseModel): the model catalogue of one provider. model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_name=True)\n  - provider: str [provider]: a non-empty kebab-case id (lowercase letters, digits and single hyphens), else SEProviderCatalogInvalidProvider\n  - version: str [version]: a stripped non-empty string, a number refused, else SEProviderCatalogInvalidVersion\n  - reasoning_kind: Optional[ReasoningKind] = None [reasoning-kind]: a member, its value or None, else SEProviderCatalogInvalidReasoningKind\n  - tiers: Dict[AgentTier, str] [tiers]: AgentTier of hscaffold.model.run.agent.enums (STRONG \"strong\", MID \"mid\", LIGHT \"light\"), members or values as keys; exactly the three tiers, each a stripped non-empty model name; else SEProviderCatalogInvalidTiers\n  - reasoning: Dict[ReasoningLevel, str] = {} (default_factory=dict) [reasoning]: None gives {}; keys ReasoningLevel members or values; values non-empty strings or ints (an int, never a bool, becomes its decimal string: 1024 gives \"1024\"); else SEProviderCatalogInvalidReasoning\n  - models: List[ModelEntry] [models]: a list of ModelEntry or mappings validated by ModelEntry, with unique names, else SEProviderCatalogInvalidModels\n  - @model_validator(mode=\"after\"): reasoning_kind None with a non-empty reasoning, or reasoning_kind set with reasoning not holding exactly the three levels, raises SEProviderCatalogReasoningMismatch; a model named in tiers with no entry in models raises SEProviderCatalogTierWithoutModel.\n- Exceptions in src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py, re-exported by its __init__.py in a sorted __all__: SEInvalidProviderCatalogException(SEInvalidModelException) first, then SEProviderCatalogInvalidModels, SEProviderCatalogInvalidProvider, SEProviderCatalogInvalidReasoning, SEProviderCatalogInvalidReasoningKind, SEProviderCatalogInvalidTiers, SEProviderCatalogInvalidVersion, SEProviderCatalogReasoningMismatch, SEProviderCatalogTierWithoutModel, built with (cause: str, action: str).",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "AdapterCapability reasoning-levels and turn-limit, and AgentRequest reasoning and max_turns",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/model/ai/enums.py",
      "src/hscaffold/model/run/agent/request/request.py",
      "src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py",
      "src/hscaffold/model/run/agent/request/exception/__init__.py"
    ],
    "brief": "Make the two model changes the interface pins, so that the tests K02 updated pass:\n1. Add REASONING_LEVELS and TURN_LIMIT to AdapterCapability, with their Attributes: lines. These are the capability names of REQ-T05-07 criterion 1 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n2. Add the optional reasoning and max_turns fields to AgentRequest, as I-T06-01 lists them (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) turns them into the provider's setting. Both default to None, so a request built as today is unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). ReasoningLevel comes from hscaffold.model.catalog.enums (K08).\n\nFollow AGENT.md \"Pydantic models\": a Field with a description, validate_<field> mode=\"before\" raising its own exception, bool refused, a TURNS_MIN ClassVar, Attributes: updated. Remove the Notes: bullet saying only a subset of I-T06-01 is built only if it becomes false; keep it otherwise. Exceptions go in name order after the base, and __all__ stays sorted.\n\nAdding enum members makes adapters with explicit capability sets lack the two new capabilities until K11 lands, and Gemini claims them until K13: tests outside tests/model may fail in between. Do not touch them.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/ai/enums.py: AdapterCapability gains two members after STRUCTURED_OUTPUT: REASONING_LEVELS = \"reasoning-levels\" and TURN_LIMIT = \"turn-limit\" (12 members in all, each listed under Attributes:). FileKind is unchanged.\n\nsrc/hscaffold/model/run/agent/request/request.py: AgentRequest (extra=\"forbid\", frozen=True; fields task_id, tier, prompt, tools, worktree and timeout_s unchanged) gains, after timeout_s:\n- TURNS_MIN: ClassVar[int] = 1\n- reasoning: Optional[ReasoningLevel] = Field(default=None, description=...): ReasoningLevel of hscaffold.model.catalog.enums (LOW \"low\", MEDIUM \"medium\", HIGH \"high\"). A member or its value is accepted and None stays None; anything else raises SEAgentRequestInvalidReasoning (validator validate_reasoning, mode=\"before\").\n- max_turns: Optional[int] = Field(default=None, description=...): an int >= TURNS_MIN, never a bool. None stays None; anything else raises SEAgentRequestInvalidMaxTurns (validator validate_max_turns, mode=\"before\").\nA request built without them equals today's request (D47).\nExceptions: src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py gains SEAgentRequestInvalidMaxTurns and SEAgentRequestInvalidReasoning, subclasses of SEInvalidAgentRequestException built with (cause: str, action: str), placed in name order after the base. src/hscaffold/model/run/agent/request/exception/__init__.py re-exports them in its sorted __all__.",
    "done_when": "`uv run pytest tests/model/ai tests/model/run/agent/request -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/model/ai src/hscaffold/model/run/agent/request` and `uv run mypy src/hscaffold/model` report nothing.",
    "interface": "src/hscaffold/model/ai/enums.py: AdapterCapability gains two members after STRUCTURED_OUTPUT: REASONING_LEVELS = \"reasoning-levels\" and TURN_LIMIT = \"turn-limit\" (12 members in all, each listed under Attributes:). FileKind is unchanged.\n\nsrc/hscaffold/model/run/agent/request/request.py: AgentRequest (extra=\"forbid\", frozen=True; fields task_id, tier, prompt, tools, worktree and timeout_s unchanged) gains, after timeout_s:\n- TURNS_MIN: ClassVar[int] = 1\n- reasoning: Optional[ReasoningLevel] = Field(default=None, description=...): ReasoningLevel of hscaffold.model.catalog.enums (LOW \"low\", MEDIUM \"medium\", HIGH \"high\"). A member or its value is accepted and None stays None; anything else raises SEAgentRequestInvalidReasoning (validator validate_reasoning, mode=\"before\").\n- max_turns: Optional[int] = Field(default=None, description=...): an int >= TURNS_MIN, never a bool. None stays None; anything else raises SEAgentRequestInvalidMaxTurns (validator validate_max_turns, mode=\"before\").\nA request built without them equals today's request (D47).\nExceptions: src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py gains SEAgentRequestInvalidMaxTurns and SEAgentRequestInvalidReasoning, subclasses of SEInvalidAgentRequestException built with (cause: str, action: str), placed in name order after the base. src/hscaffold/model/run/agent/request/exception/__init__.py re-exports them in its sorted __all__.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "ProviderCatalogFile and the four first catalogues as data",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/catalog/__init__.py",
      "src/hscaffold/catalog/provider/__init__.py",
      "src/hscaffold/catalog/provider/file.py",
      "src/hscaffold/catalog/exception/__init__.py",
      "src/hscaffold/catalog/exception/catalog_errors.py",
      "src/hscaffold/catalog/data/anthropic.yaml",
      "src/hscaffold/catalog/data/openai.yaml",
      "src/hscaffold/catalog/data/google.yaml",
      "src/hscaffold/catalog/data/cursor.yaml"
    ],
    "brief": "Create the catalog feature of the engine: ProviderCatalogFile, its SECatalogError family, and the first catalogue of each provider as YAML data, exactly as the interface pins them, so that the tests of K03 (tests/catalog/provider/test_file.py) pass. Specifications:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1 to 3: each adapter's TIER_MODELS becomes the first catalogue of its provider with the same models, so a project that sets nothing runs on today's models. The measure is zero model names in the engine's code outside the catalogues.\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): catalogues are data.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\nThe reasoning values are the conservative choice the ticket's assumptions record, to be confirmed by the owner. No turn limit, context or price is invented: all are not-known.\n\nWrite ProviderCatalogFile in the shape of InterviewFile (src/hscaffold/module/setup/interview/file.py): _read, _parse and _validate helpers, then the public path, providers and read methods. Follow these AGENT.md sections:\n- One class per entity: one class reads the catalogue file.\n- Logging: the logger is the last constructor argument and stored by the class itself; lazy arguments; ERROR before each raise; INFO once read; no value of the file logged.\n- Exceptions: the SECatalogError family in catalog/exception/catalog_errors.py, re-exported with a sorted __all__, raised with `from error`.\n- Data names (D38): kebab-case keys and file names.\n- Imports: group comments.\n- Docstrings: Google style.\n- Open files with encoding=\"utf-8\".\nThe YAML files are package data under src/hscaffold/; uv_build ships them with no change to pyproject.toml.\n\nInterface (the tests and the code meet on it): Uses ProviderCatalog of src/hscaffold/model/catalog/provider/provider.py. Its fields are provider: str, version: str, reasoning_kind: Optional[ReasoningKind], tiers: Dict[AgentTier, str], reasoning: Dict[ReasoningLevel, str] and models: List[ModelEntry], with the kebab-case YAML keys provider, version, reasoning-kind, tiers, reasoning and models. ModelEntry's keys are name, turn-limit, context-tokens, input-usd-per-token and output-usd-per-token, each figure a number or \"not-known\" (None in the model). ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\") and ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") are in src/hscaffold/model/catalog/enums.py.\n\nModule src/hscaffold/catalog/provider/file.py (new; src/hscaffold/catalog/__init__.py and src/hscaffold/catalog/provider/__init__.py are empty):\n- class ProviderCatalogFile: reads the model catalogue of one provider, one YAML file per provider named <provider>.yaml.\n  - SUFFIX: ClassVar[str] = \".yaml\"; DATA_FOLDER: ClassVar[str] = \"data\"\n  - def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None: self.folder is folder when given, else the packaged folder src/hscaffold/catalog/data (Path(__file__).resolve().parents[1] / DATA_FOLDER); self.logger = logger if logger else getLogger(__name__)\n  - def path(self, provider: str) -> Path: self.folder / f\"{provider}{SUFFIX}\"\n  - def providers(self) -> List[str]: the stems of the *.yaml files of the folder, sorted; [] when the folder does not exist\n  - def read(self, provider: str) -> ProviderCatalog: reads path(provider) as UTF-8, parses it with yaml.safe_load and validates it with ProviderCatalog.model_validate. It raises SECatalogMissing when the file does not exist; SECatalogUnreadable for a folder, an unreadable file or text that is not UTF-8; SECatalogUnparsable for text that is not YAML; and SECatalogInvalid when ProviderCatalog refuses the data (its SEInvalidModelException or a pydantic ValidationError) or when its provider key differs from the provider asked for. It logs INFO once read and ERROR before each raise, and never logs a value of the file.\n- Exceptions in src/hscaffold/catalog/exception/catalog_errors.py, re-exported by src/hscaffold/catalog/exception/__init__.py in a sorted __all__: SECatalogError(SEError of hscaffold.exception), the family base, first, then SECatalogInvalid, SECatalogMissing, SECatalogUnparsable and SECatalogUnreadable, each built with (cause: str, action: str).\n\nPackaged data in src/hscaffold/catalog/data/. Each file has version \"1\" and one models entry per distinct model of its tiers, with turn-limit, context-tokens, input-usd-per-token and output-usd-per-token all \"not-known\":\n- anthropic.yaml: provider anthropic; reasoning-kind effort; tiers strong opus, mid sonnet, light haiku; reasoning low \"low\", medium \"medium\", high \"high\".\n- openai.yaml: provider openai; reasoning-kind reasoning-effort; tiers strong gpt-5-codex, mid gpt-5, light gpt-5-codex-mini; reasoning low \"low\", medium \"medium\", high \"high\".\n- google.yaml: provider google; reasoning-kind thinking-budget; tiers strong gemini-2.5-pro, mid gemini-2.5-flash, light gemini-2.5-flash-lite; reasoning low \"1024\", medium \"8192\", high \"24576\".\n- cursor.yaml: provider cursor; no reasoning-kind and no reasoning; tiers strong default, mid default, light default.\nProviderCatalogFile().providers() == [\"anthropic\", \"cursor\", \"google\", \"openai\"].",
    "done_when": "`uv run pytest tests/catalog -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/catalog` and `uv run mypy src/hscaffold/catalog` report nothing.",
    "interface": "Uses ProviderCatalog of src/hscaffold/model/catalog/provider/provider.py. Its fields are provider: str, version: str, reasoning_kind: Optional[ReasoningKind], tiers: Dict[AgentTier, str], reasoning: Dict[ReasoningLevel, str] and models: List[ModelEntry], with the kebab-case YAML keys provider, version, reasoning-kind, tiers, reasoning and models. ModelEntry's keys are name, turn-limit, context-tokens, input-usd-per-token and output-usd-per-token, each figure a number or \"not-known\" (None in the model). ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\") and ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") are in src/hscaffold/model/catalog/enums.py.\n\nModule src/hscaffold/catalog/provider/file.py (new; src/hscaffold/catalog/__init__.py and src/hscaffold/catalog/provider/__init__.py are empty):\n- class ProviderCatalogFile: reads the model catalogue of one provider, one YAML file per provider named <provider>.yaml.\n  - SUFFIX: ClassVar[str] = \".yaml\"; DATA_FOLDER: ClassVar[str] = \"data\"\n  - def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None: self.folder is folder when given, else the packaged folder src/hscaffold/catalog/data (Path(__file__).resolve().parents[1] / DATA_FOLDER); self.logger = logger if logger else getLogger(__name__)\n  - def path(self, provider: str) -> Path: self.folder / f\"{provider}{SUFFIX}\"\n  - def providers(self) -> List[str]: the stems of the *.yaml files of the folder, sorted; [] when the folder does not exist\n  - def read(self, provider: str) -> ProviderCatalog: reads path(provider) as UTF-8, parses it with yaml.safe_load and validates it with ProviderCatalog.model_validate. It raises SECatalogMissing when the file does not exist; SECatalogUnreadable for a folder, an unreadable file or text that is not UTF-8; SECatalogUnparsable for text that is not YAML; and SECatalogInvalid when ProviderCatalog refuses the data (its SEInvalidModelException or a pydantic ValidationError) or when its provider key differs from the provider asked for. It logs INFO once read and ERROR before each raise, and never logs a value of the file.\n- Exceptions in src/hscaffold/catalog/exception/catalog_errors.py, re-exported by src/hscaffold/catalog/exception/__init__.py in a sorted __all__: SECatalogError(SEError of hscaffold.exception), the family base, first, then SECatalogInvalid, SECatalogMissing, SECatalogUnparsable and SECatalogUnreadable, each built with (cause: str, action: str).\n\nPackaged data in src/hscaffold/catalog/data/. Each file has version \"1\" and one models entry per distinct model of its tiers, with turn-limit, context-tokens, input-usd-per-token and output-usd-per-token all \"not-known\":\n- anthropic.yaml: provider anthropic; reasoning-kind effort; tiers strong opus, mid sonnet, light haiku; reasoning low \"low\", medium \"medium\", high \"high\".\n- openai.yaml: provider openai; reasoning-kind reasoning-effort; tiers strong gpt-5-codex, mid gpt-5, light gpt-5-codex-mini; reasoning low \"low\", medium \"medium\", high \"high\".\n- google.yaml: provider google; reasoning-kind thinking-budget; tiers strong gemini-2.5-pro, mid gemini-2.5-flash, light gemini-2.5-flash-lite; reasoning low \"1024\", medium \"8192\", high \"24576\".\n- cursor.yaml: provider cursor; no reasoning-kind and no reasoning; tiers strong default, mid default, light default.\nProviderCatalogFile().providers() == [\"anthropic\", \"cursor\", \"google\", \"openai\"].",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "AiToolAdapter reads the catalogue, gives the reasoning setting and reports the lacks",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/adapter/ai/tool.py"
    ],
    "brief": "Extend the AiToolAdapter base exactly as the interface pins it, so that the tests of K04 pass: tests/adapter/ai/tool/ and the updated tests/adapter/ai/antigravity/test_lacks.py. Specifications:\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): model_for_tier reads the catalogue pinned for the provider. setting_for_reasoning(level) gives the provider's own setting, or none with reasoning-levels in lacks(). The Versioning section says an adapter without the operation gets the engine's default and lists the lack.\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5 and 8.\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 1, 2, 7 and 8: nothing silently dropped, and timeout_s stands in for the turns.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nKeep every existing method's signature and behaviour. The contract fakes override _tier_models, and Antigravity keeps its own TIER_MODELS, so both paths must work.\n\nFollow AGENT.md and CLAUDE.md:\n- The banners, sync before async in each section, private helpers starting with an underscore.\n- Docstrings: Attributes: listing the new ClassVars and the kept catalogue, Args/Returns/Raises.\n- Logging: DEBUG for decisions, WARNING for each lack met, ERROR before raise.\n- No logger passed when creating ProviderCatalogFile.\n- match/case on enums where you branch.\n- The adapter imports the engine's interfaces only, never another adapter.\n\nRun the whole tests/adapter/ai, tests/contract/ai (the T5.02 suite must still pass unchanged), tests/orchestrator and tests/setup suites. If a test file no task of this plan owns fails because of the new lacks, report it in blocked_by instead of changing it.\n\nInterface (the tests and the code meet on it): src/hscaffold/adapter/ai/tool.py, class AiToolAdapter(ABC, Generic[OutputReaderT]): every existing member keeps its signature and behaviour. It gains the following.\nClassVars:\n- CATALOG_PROVIDER: ClassVar[Optional[str]] = None: the provider whose catalogue the adapter reads; None keeps the adapter's own TIER_MODELS.\n- CATALOG_FOLDER: ClassVar[Optional[Path]] = None: the folder of the catalogues; None for the packaged ones of ProviderCatalogFile.\n- TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {}: now defaulted, so only an adapter with no catalogue sets it.\n- REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass a reasoning setting, \"{value}\" replaced by ReasoningSetting.value.\n- TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass the turn limit, \"{value}\" replaced by str(request.max_turns).\n- REASONING_LACK: ClassVar[Tuple[str, str]] = (\"The tier's model alone, with the provider's default reasoning.\", \"{name} has no setting for a reasoning level, so the level is ignored.\")\n- TURN_LACK: ClassVar[Tuple[str, str]] = (\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", \"{name} has no turn limit, so the engine's time limit stands in for it.\")\n  Each is (replacement, message), with \"{name}\" replaced by DISPLAY_NAME.\nInternal helpers (sync):\n- def _tier_models(self) -> Dict[AgentTier, str]: dict(self.catalog().tiers) when catalog() is not None, else dict(self.TIER_MODELS). Subclasses may still override it, as the contract fakes do.\n- def _reasoning_arguments(self, request: AgentRequest) -> List[str]: [] when request.reasoning is None, when AdapterCapability.REASONING_LEVELS is not in CAPABILITIES, or when setting_for_reasoning(request.reasoning) is None; else [template.format(value=setting.value) for template in REASONING_ARGUMENTS].\n- def _turn_arguments(self, request: AgentRequest) -> List[str]: [] when request.max_turns is None or AdapterCapability.TURN_LIMIT is not in CAPABILITIES; else [template.format(value=str(request.max_turns)) for template in TURN_ARGUMENTS].\nPublic methods (sync, declared before the async check_available):\n- def catalog(self) -> Optional[ProviderCatalog]: None when CATALOG_PROVIDER is None; else ProviderCatalogFile(self.CATALOG_FOLDER).read(self.CATALOG_PROVIDER), read once per instance and kept. Raises SECatalogMissing, SECatalogUnreadable, SECatalogUnparsable and SECatalogInvalid (hscaffold.catalog.exception).\n- def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]: ReasoningSetting(level=level, kind=catalog.reasoning_kind, value=catalog.reasoning[level]) when the catalogue has a reasoning_kind and that level; else None, logged at WARNING. Never raises for a lack (I-T05-01).\n- def lacks(self) -> List[Lack]: the LACKS rows in order; then Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=REASONING_LACK[0], message=REASONING_LACK[1].format(name=DISPLAY_NAME)) when REASONING_LEVELS is neither in CAPABILITIES nor a LACKS row; then Lack(capability=AdapterCapability.TURN_LIMIT, replacement=TURN_LACK[0], message=TURN_LACK[1].format(name=DISPLAY_NAME)) on the same rule.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: the lacks one request meets, each logged at WARNING. First a reasoning-levels lack, when request.reasoning is set and either REASONING_LEVELS is not in CAPABILITIES or setting_for_reasoning(request.reasoning) is None. Then a turn-limit lack, when request.max_turns is set and TURN_LIMIT is not in CAPABILITIES. The texts are those of lacks(); a request with neither gives [] (D47).\n- model_for_tier(self, tier: AgentTier) -> str: signature unchanged; reads _tier_models() and raises SEAdapterTierUnknown as today.\n- capability_gaps(), describe() and headless_command(request) are unchanged; headless_command still passes model_for_tier(request.tier) to _headless_command(executable, request, model).\nWhat it uses:\n- ProviderCatalogFile from hscaffold.catalog.provider.file, and ProviderCatalog from hscaffold.model.catalog.provider.provider (tiers: Dict[AgentTier, str], reasoning_kind: Optional[ReasoningKind], reasoning: Dict[ReasoningLevel, str]).\n- ReasoningSetting (level, kind, value: str) from hscaffold.model.catalog.setting.setting, and ReasoningLevel and ReasoningKind from hscaffold.model.catalog.enums.\n- AdapterCapability.REASONING_LEVELS (\"reasoning-levels\") and TURN_LIMIT (\"turn-limit\") of hscaffold.model.ai.enums.\n- AgentRequest.reasoning: Optional[ReasoningLevel] = None and AgentRequest.max_turns: Optional[int] = None.\nPackaged anthropic catalogue: tiers opus, sonnet and haiku; reasoning-kind effort; reasoning \"low\", \"medium\" and \"high\". The cursor catalogue has no reasoning.\nAn adapter this ticket leaves unchanged, AntigravityAdapter (DISPLAY_NAME \"Antigravity CLI\", explicit CAPABILITIES without the two new members), gets lacks() == its four LACKS rows, then the reasoning-levels lack, then the turn-limit lack, with the texts above.",
    "done_when": "`uv run pytest tests/adapter/ai/tool tests/adapter/ai/antigravity tests/adapter/ai/test_tool.py tests/contract/ai/test_contract.py tests/contract/ai/test_failures.py tests/contract/ai/headless tests/orchestrator -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/adapter/ai/tool.py` and `uv run mypy src/hscaffold/adapter/ai` report nothing.",
    "interface": "src/hscaffold/adapter/ai/tool.py, class AiToolAdapter(ABC, Generic[OutputReaderT]): every existing member keeps its signature and behaviour. It gains the following.\nClassVars:\n- CATALOG_PROVIDER: ClassVar[Optional[str]] = None: the provider whose catalogue the adapter reads; None keeps the adapter's own TIER_MODELS.\n- CATALOG_FOLDER: ClassVar[Optional[Path]] = None: the folder of the catalogues; None for the packaged ones of ProviderCatalogFile.\n- TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {}: now defaulted, so only an adapter with no catalogue sets it.\n- REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass a reasoning setting, \"{value}\" replaced by ReasoningSetting.value.\n- TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = (): templates of the arguments that pass the turn limit, \"{value}\" replaced by str(request.max_turns).\n- REASONING_LACK: ClassVar[Tuple[str, str]] = (\"The tier's model alone, with the provider's default reasoning.\", \"{name} has no setting for a reasoning level, so the level is ignored.\")\n- TURN_LACK: ClassVar[Tuple[str, str]] = (\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", \"{name} has no turn limit, so the engine's time limit stands in for it.\")\n  Each is (replacement, message), with \"{name}\" replaced by DISPLAY_NAME.\nInternal helpers (sync):\n- def _tier_models(self) -> Dict[AgentTier, str]: dict(self.catalog().tiers) when catalog() is not None, else dict(self.TIER_MODELS). Subclasses may still override it, as the contract fakes do.\n- def _reasoning_arguments(self, request: AgentRequest) -> List[str]: [] when request.reasoning is None, when AdapterCapability.REASONING_LEVELS is not in CAPABILITIES, or when setting_for_reasoning(request.reasoning) is None; else [template.format(value=setting.value) for template in REASONING_ARGUMENTS].\n- def _turn_arguments(self, request: AgentRequest) -> List[str]: [] when request.max_turns is None or AdapterCapability.TURN_LIMIT is not in CAPABILITIES; else [template.format(value=str(request.max_turns)) for template in TURN_ARGUMENTS].\nPublic methods (sync, declared before the async check_available):\n- def catalog(self) -> Optional[ProviderCatalog]: None when CATALOG_PROVIDER is None; else ProviderCatalogFile(self.CATALOG_FOLDER).read(self.CATALOG_PROVIDER), read once per instance and kept. Raises SECatalogMissing, SECatalogUnreadable, SECatalogUnparsable and SECatalogInvalid (hscaffold.catalog.exception).\n- def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]: ReasoningSetting(level=level, kind=catalog.reasoning_kind, value=catalog.reasoning[level]) when the catalogue has a reasoning_kind and that level; else None, logged at WARNING. Never raises for a lack (I-T05-01).\n- def lacks(self) -> List[Lack]: the LACKS rows in order; then Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=REASONING_LACK[0], message=REASONING_LACK[1].format(name=DISPLAY_NAME)) when REASONING_LEVELS is neither in CAPABILITIES nor a LACKS row; then Lack(capability=AdapterCapability.TURN_LIMIT, replacement=TURN_LACK[0], message=TURN_LACK[1].format(name=DISPLAY_NAME)) on the same rule.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: the lacks one request meets, each logged at WARNING. First a reasoning-levels lack, when request.reasoning is set and either REASONING_LEVELS is not in CAPABILITIES or setting_for_reasoning(request.reasoning) is None. Then a turn-limit lack, when request.max_turns is set and TURN_LIMIT is not in CAPABILITIES. The texts are those of lacks(); a request with neither gives [] (D47).\n- model_for_tier(self, tier: AgentTier) -> str: signature unchanged; reads _tier_models() and raises SEAdapterTierUnknown as today.\n- capability_gaps(), describe() and headless_command(request) are unchanged; headless_command still passes model_for_tier(request.tier) to _headless_command(executable, request, model).\nWhat it uses:\n- ProviderCatalogFile from hscaffold.catalog.provider.file, and ProviderCatalog from hscaffold.model.catalog.provider.provider (tiers: Dict[AgentTier, str], reasoning_kind: Optional[ReasoningKind], reasoning: Dict[ReasoningLevel, str]).\n- ReasoningSetting (level, kind, value: str) from hscaffold.model.catalog.setting.setting, and ReasoningLevel and ReasoningKind from hscaffold.model.catalog.enums.\n- AdapterCapability.REASONING_LEVELS (\"reasoning-levels\") and TURN_LIMIT (\"turn-limit\") of hscaffold.model.ai.enums.\n- AgentRequest.reasoning: Optional[ReasoningLevel] = None and AgentRequest.max_turns: Optional[int] = None.\nPackaged anthropic catalogue: tiers opus, sonnet and haiku; reasoning-kind effort; reasoning \"low\", \"medium\" and \"high\". The cursor catalogue has no reasoning.\nAn adapter this ticket leaves unchanged, AntigravityAdapter (DISPLAY_NAME \"Antigravity CLI\", explicit CAPABILITIES without the two new members), gets lacks() == its four LACKS rows, then the reasoning-levels lack, then the turn-limit lack, with the texts above.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "Claude Code and Codex adapters on the anthropic and openai catalogues",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06",
      "K11"
    ],
    "files": [
      "src/hscaffold/adapter/ai/claude/code.py",
      "src/hscaffold/adapter/ai/codex/codex.py",
      "tests/adapter/ai/codex/test_files.py"
    ],
    "brief": "Move the Claude Code and Codex adapters onto their providers' catalogues and the reasoning and turn arguments, exactly as the interface pins them. The tests of K06 must pass (tests/adapter/ai/claude/code/, tests/adapter/ai/codex/), and so must the Claude Code and Codex cases of the contract suite of K05 (tests/contract/ai/catalog/). Specifications:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 7 and 8: TIER_MODELS becomes the provider's first catalogue with the same models, so no model name is left in the adapter.\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): Codex lists turn-limit, derived by the base.\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md).\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a request without reasoning and max_turns builds today's command.\n\nIn each adapter:\n- Remove TIER_MODELS and set CATALOG_PROVIDER, REASONING_ARGUMENTS and TURN_ARGUMENTS.\n- For Codex, add AdapterCapability.REASONING_LEVELS to CAPABILITIES.\n- Splice self._reasoning_arguments(request) and self._turn_arguments(request) into _headless_command at the places pinned.\n- Update the Attributes: and Notes: of each class docstring.\nThe choice of --effort and --max-turns for Claude Code, and of -c model_reasoning_effort=<value> for Codex, is an assumption of the plan, to be confirmed by the owner. Do not touch the templates or the output readers. Rules: AGENT.md file shape, docstrings, logging (DEBUG for the arguments added), and imports.\n\nInterface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "done_when": "`uv run pytest tests/adapter/ai/claude tests/adapter/ai/codex tests/contract/ai -n 2 -k \"not gemini and not cursor\"` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/adapter/ai/claude src/hscaffold/adapter/ai/codex` and `uv run mypy src/hscaffold/adapter/ai` report nothing.",
    "interface": "Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "Gemini CLI and Cursor adapters on the google and cursor catalogues",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07",
      "K11"
    ],
    "files": [
      "src/hscaffold/adapter/ai/gemini/gemini.py",
      "src/hscaffold/adapter/ai/cursor/cursor.py",
      "tests/adapter/ai/gemini/templates/test_catalog.py",
      "tests/adapter/ai/gemini/test_scopes.py"
    ],
    "brief": "Move the Gemini CLI and Cursor adapters onto their providers' catalogues, exactly as the interface pins them. The tests of K07 must pass (tests/adapter/ai/gemini/, tests/adapter/ai/cursor/), and so must the Gemini and Cursor cases of the contract suite of K05 (tests/contract/ai/catalog/). Specifications:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), criteria 1, 3, 5, 7 and 8.\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 4, 7 and 8: neither CLI can pass a reasoning setting or a turn limit, so both report reasoning-levels and turn-limit, derived by the base from CAPABILITIES.\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): a tool with one model maps every tier to it.\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nIn each adapter:\n- Remove TIER_MODELS and set CATALOG_PROVIDER.\n- For Gemini, take REASONING_LEVELS and TURN_LIMIT out of CAPABILITIES. Cursor's explicit set already lacks them.\n- Leave _headless_command unchanged: no reasoning or turn argument.\n- Update the Attributes: and Notes: of each class docstring: say the provider's thinking budget is in the catalogue but the Gemini CLI has no option to pass it.\nDo not touch the templates or the output readers. Rules: AGENT.md file shape, docstrings, logging and imports.\n\nInterface (the tests and the code meet on it): Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "done_when": "`uv run pytest tests/adapter/ai/gemini tests/adapter/ai/cursor tests/contract/ai -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/adapter/ai/gemini src/hscaffold/adapter/ai/cursor` and `uv run mypy src/hscaffold/adapter/ai` report nothing.",
    "interface": "Base: AiToolAdapter of src/hscaffold/adapter/ai/tool.py.\nIts public methods:\n- describe()\n- lacks() -> List[Lack]\n- capability_gaps() -> List[AdapterCapability]\n- catalog() -> Optional[ProviderCatalog]\n- model_for_tier(tier: AgentTier) -> str, which raises SEAdapterTierUnknown\n- setting_for_reasoning(level: ReasoningLevel) -> Optional[ReasoningSetting], which never raises for a lack\n- lacks_for(request: AgentRequest) -> List[Lack]\n- headless_command(request: AgentRequest) -> HeadlessCommand, which raises SEAdapterHeadlessUnavailable\nIts ClassVars CATALOG_PROVIDER: Optional[str], REASONING_ARGUMENTS: Tuple[str, ...] and TURN_ARGUMENTS: Tuple[str, ...] hold templates with \"{value}\".\nDerived lacks: when REASONING_LEVELS or TURN_LIMIT is neither in CAPABILITIES nor a LACKS row, lacks() appends, after the LACKS rows and reasoning first:\n- Lack(capability=AdapterCapability.REASONING_LEVELS, replacement=\"The tier's model alone, with the provider's default reasoning.\", message=\"<DISPLAY_NAME> has no setting for a reasoning level, so the level is ignored.\")\n- Lack(capability=AdapterCapability.TURN_LIMIT, replacement=\"The engine's time limit, the timeout_s of the request, stands in for the turns.\", message=\"<DISPLAY_NAME> has no turn limit, so the engine's time limit stands in for it.\")\nlacks_for(request) gives those same lacks only when the request asks for a reasoning level (request.reasoning) the tool cannot pass, or for a turn limit (request.max_turns) it lacks; a request with neither gives [].\nTypes it uses:\n- ReasoningSetting (src/hscaffold/model/catalog/setting/setting.py) has level: ReasoningLevel, kind: ReasoningKind and value: str.\n- src/hscaffold/model/catalog/enums.py holds ReasoningLevel (LOW \"low\", MEDIUM \"medium\", HIGH \"high\") and ReasoningKind (EFFORT \"effort\", REASONING_EFFORT \"reasoning-effort\", THINKING_BUDGET \"thinking-budget\").\n- ProviderCatalog (src/hscaffold/model/catalog/provider/provider.py) has provider, version, reasoning_kind, tiers, reasoning and models: List[ModelEntry]. ModelEntry has name, and turn_limit, context_tokens, input_usd_per_token and output_usd_per_token, each Optional with None meaning not known.\n- AgentRequest (src/hscaffold/model/run/agent/request/request.py) gains reasoning: Optional[ReasoningLevel] = None and max_turns: Optional[int] = None (>= 1).\n- AdapterCapability gains REASONING_LEVELS \"reasoning-levels\" and TURN_LIMIT \"turn-limit\".\n\nThe adapters no longer hold TIER_MODELS: their models come from their provider's catalogue in src/hscaffold/catalog/data/.\n- ClaudeCodeAdapter, src/hscaffold/adapter/ai/claude/code.py:\n  - CATALOG_PROVIDER = \"anthropic\"; CAPABILITIES = frozenset(AdapterCapability), unchanged.\n  - REASONING_ARGUMENTS = (\"--effort\", \"{value}\"); TURN_ARGUMENTS = (\"--max-turns\", \"{value}\").\n  - model_for_tier: strong \"opus\", mid \"sonnet\", light \"haiku\".\n  - setting_for_reasoning: kind EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"-p\", \"--model\", model, \"--output-format\", \"json\", then the reasoning arguments, then the turn arguments, then \"--allowedTools\" and the comma-joined names when there are names], with the prompt on stdin.\n  - lacks() == [].\n- CodexAdapter, src/hscaffold/adapter/ai/codex/codex.py:\n  - CATALOG_PROVIDER = \"openai\"; CAPABILITIES gains AdapterCapability.REASONING_LEVELS, not TURN_LIMIT.\n  - REASONING_ARGUMENTS = (\"-c\", \"model_reasoning_effort={value}\"); TURN_ARGUMENTS = ().\n  - model_for_tier: strong \"gpt-5-codex\", mid \"gpt-5\", light \"gpt-5-codex-mini\".\n  - setting_for_reasoning: kind REASONING_EFFORT, values \"low\", \"medium\", \"high\".\n  - Command: [executable, \"exec\", \"--model\", model, \"--sandbox\", sandbox, \"--json\", then the reasoning arguments, \"-\"].\n  - The capabilities of lacks() are [COMMANDS, STRUCTURED_OUTPUT, TOOL_LIMITS, TURN_LIMIT].\n- GeminiAdapter, src/hscaffold/adapter/ai/gemini/gemini.py:\n  - CATALOG_PROVIDER = \"google\"; CAPABILITIES = frozenset(AdapterCapability) - {STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT}.\n  - No reasoning or turn arguments: the Gemini CLI has no option for them.\n  - model_for_tier: strong \"gemini-2.5-pro\", mid \"gemini-2.5-flash\", light \"gemini-2.5-flash-lite\".\n  - setting_for_reasoning: kind THINKING_BUDGET, values \"1024\", \"8192\", \"24576\".\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT].\n- CursorAdapter, src/hscaffold/adapter/ai/cursor/cursor.py:\n  - CATALOG_PROVIDER = \"cursor\"; CAPABILITIES unchanged.\n  - No reasoning or turn arguments.\n  - model_for_tier: \"default\" for every tier.\n  - setting_for_reasoning: None for every level.\n  - Command unchanged.\n  - The capabilities of lacks() are [STRUCTURED_OUTPUT, TIERS, TOOL_LIMITS, REASONING_LEVELS, TURN_LIMIT].\nA request without reasoning and max_turns builds exactly today's command on every adapter (D47).",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "READMEs of the Claude Code, Codex, Gemini CLI and Cursor adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/adapter/ai/claude/README.md",
      "src/hscaffold/adapter/ai/claude/.graphify/graph.svg",
      "src/hscaffold/adapter/ai/claude/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapter/ai/codex/README.md",
      "src/hscaffold/adapter/ai/codex/.graphify/graph.svg",
      "src/hscaffold/adapter/ai/codex/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapter/ai/gemini/README.md",
      "src/hscaffold/adapter/ai/gemini/.graphify/graph.svg",
      "src/hscaffold/adapter/ai/gemini/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapter/ai/cursor/README.md",
      "src/hscaffold/adapter/ai/cursor/.graphify/graph.svg",
      "src/hscaffold/adapter/ai/cursor/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapter/ai/README.md",
      "src/hscaffold/adapter/ai/antigravity/README.md",
      "src/hscaffold/adapter/ai/antigravity/.graphify/graph.svg",
      "src/hscaffold/adapter/ai/antigravity/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update the README of each of the four adapter folders, and redraw each one's graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Each README should say:\n- that the adapter's models now come from its provider's catalogue: anthropic, openai, google, cursor in src/hscaffold/catalog/data/;\n- the tier-to-model table, unchanged from T5.02;\n- the reasoning setting of each level and how the command passes it: Claude Code --effort and --max-turns; Codex -c model_reasoning_effort=<value>;\n- the lacks the adapter reports: Codex turn-limit; Gemini CLI and Cursor reasoning-levels and turn-limit, with the engine's time limit (timeout_s) standing in for the turns.\nUpdate the Mermaid diagram where the flow changes (adapter -> catalogue -> model and setting).\n\nLink the pages that apply, as relative paths:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)\nState as fact only what the code and the specifications say; the reasoning values and options are assumptions the owner confirms. Plain British English, no em dash. Do not edit src/hscaffold/adapter/ai/README.md or any other container README: the integration redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/claude`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/codex`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/gemini` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapter/ai/cursor` each print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K15",
    "title": "READMEs of the catalog packages and of the contract suite",
    "agent": "doc-writer",
    "depends_on": [
      "K05",
      "K08",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/catalog/README.md",
      "src/hscaffold/catalog/.graphify/graph.svg",
      "src/hscaffold/catalog/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/model/catalog/README.md",
      "src/hscaffold/model/catalog/.graphify/graph.svg",
      "src/hscaffold/model/catalog/.graphify/GRAPH_REPORT.md",
      "tests/contract/README.md",
      "tests/contract/.graphify/graph.svg",
      "tests/contract/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Write the READMEs of the two new packages and update the README of the contract suite, each with its graph redrawn by `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).\n- src/hscaffold/catalog/README.md (new): what a provider catalogue is (one YAML per provider in data/) and how ProviderCatalogFile reads, parses and validates it, with its SECatalogError family. Give the four first catalogues as a table of tier to model and level to setting. Say that every turn limit, context and price is not-known for now, and that the catalogues pin and `hscaffold workflow update` come later (T5.19). Include a Mermaid diagram adapter -> ProviderCatalogFile -> ProviderCatalog.\n- src/hscaffold/model/catalog/README.md (new): the models ProviderCatalog, ModelEntry and ReasoningSetting, the enums ReasoningKind and ReasoningLevel, and their validation rules and exceptions.\n- tests/contract/README.md: add the catalog suite of tests/contract/ai/catalog/. It builds the headless command of each adapter for every tier and level against the stand-in executable, and checks the models, the settings and the lacks.\n\nLink, as relative paths:\n- REQ-T05-10 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)\n- I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)\n- BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)\nPlain British English, no em dash. Do not edit the container READMEs (src/hscaffold/README.md, src/hscaffold/model/README.md, tests/README.md): the integration redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/catalog`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/catalog` and `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` each print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
