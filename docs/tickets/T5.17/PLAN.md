# 🎫 T5.17: Provider neutrality checked on every adapter

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)
- [📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📝 UC-F3-08 Update the workflow packs and model catalogues](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)
- [📝 UC-F5-12 Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [📌 REQ-T06-15 The `quick` and `thorough` packs beside the default](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.17 builds the check that a workflow pack or an agent pack names no provider, AI coding tool or model, and the contract suite that checks the agent pack and the shipped packs on every adapter (REQ-T05-09, BR-F5-13, D43). The plan has 14 tasks in three waves.

Wave 1 has seven test-writer tasks:
- K01: the finding model.
- K02: the new error family.
- K03: the neutrality check.
- K04: the capability check.
- K05: the run of a pack given an adapter.
- K06: the contract run and lack suite in tests/contract/ai/pack/.
- K07: the contract check and rendering suite.

Wave 2 has five implementer tasks:
- K08: the model PackWordFinding.
- K09: SEWorkflowPackCheckError and its two subclasses, in their own file under engine/orchestrator/pack/check/exception/. This keeps the existing test that counts the workflow pack errors unchanged (D47).
- K10: WorkflowPackCheck in engine/orchestrator/pack/check/. It reuses the vendor words of PackManifestFile and the provider catalogues, and refuses a pack naming the pack, the line and the word.
- K11: PackCapabilityCheck. It reports the lacks a pack's steps meet and refuses a headless lack.
- K12: an optional adapter for WorkflowPackRun and its factory. With no adapter given, a run behaves exactly as it does today.

Wave 3 has two doc-writer tasks for the READMEs that are not containers:
- K13: src/hscaffold/engine/orchestrator and src/hscaffold/model/engine/orchestrator/pack.
- K14: tests/contract and tests.

No task changes a file another open ticket holds (T5.26, T6.03). No task touches a container README, a .graphify folder, pyproject.toml or uv.lock. Every folder involved stays under five Python files. The relayed request "Plan the first batch" was addressed to the coordinator. I acted only on my brief, planning T5.17, and nothing else was changed.

## 🧐 Assumptions

- REQ-T05-09 and the roadmap row render and check an "agent pack" (D43: each agent kind's instructions, generic tools and hand-off format, in tool-neutral Markdown). No agent pack was found in `src/hscaffold/`, and no other roadmap row names building one, while the row's paths are only the check and the contract suite. The most conservative option is that the check and the suite cover the agents' files the adapters already render through `files()`. The owner is to confirm whether this ticket must also create the neutral agent pack.
- `hscaffold workflow check` is delivered by T5.19, which follows this ticket. This ticket builds the check that the command will call, and its tests call it directly.
- The words refused are the model names of the provider catalogues and the tools' own names (REQ-T05-09). The engine already holds a `vendor-words` section in `conf/app.yaml` and a whole-word, case-insensitive scan of installed packs (`PackManifestFile.ensure_neutral`). That list and that matching are reused, so that no second rule is invented.
- The roadmap row says a refusal gives "the pack, the line and the word" and BR-F5-13 says "the step and the word". The row and REQ-T05-09 (the line and the name) are followed.
- "Every adapter" is read as every adapter registered when the ticket is built. An adapter with no headless mode runs no pack and reports the lack. The adapter of T5.26, whose agent is still open in Q17, is covered once it is registered.
- "The same task results" is not defined. It is read as the same tasks ending in the same states on every stand-in.
- The variant of an instruction for a model family (REQ-T05-09, criterion 4) is marked "(Proposed)" and is not built. The neutral text is the one the tests run.
- "A finding is a message with the exit code unchanged for a pack that does not break the rule" does not say which findings these are. No new warning is added beyond the refusal of a pack that breaks the rule.
- REQ-T05-09, BR-F5-13, UC-F3-08, UC-F5-12, I-T05-01 and D43's command names are proposed, waiting for the owner's confirmation.
- The relayed user request 'Plan the first batch' was addressed to the coordinator. This planner acted only on its brief, planning T5.17, and changed nothing for that request (TKT-19).
- As TICKET.md assumes, no tool-neutral agent pack exists in src/hscaffold/. The agent pack the check and the suite cover is the agents' files (FileKind.AGENT) that each registered adapter renders through files(). No neutral agent pack is created.
- The neutral text of a rendered agent file is its Markdown body after the front matter, or the developer_instructions value of a TOML agent file. The front matter's model and tools are the adapter's own mapping of the tiers and generic tools, so they are not neutral text and are not checked.
- Following REQ-T05-09, which refuses 'the names the catalogues hold', the words refused are the vendor-words of app.yaml (reused through PackManifestFile.words()), plus the provider ids and the model names and tier models of every provider catalogue. Matching is whole-word and case-insensitive, as PackManifestFile.ensure_neutral matches.
- The shipped packs are entries of app.yaml, not files. The line of a finding in a shipped pack is counted in the YAML dump of its entry, starting from 1. For a pack file of a folder, it is the line of the file.
- The 'tool's own names' of REQ-T05-09 criterion 3 are, in the neutral text, the AI coding tools' names (vendor-words) and the values of every registered adapter's TOOL_NAMES. These are matched case-sensitively, leaving out those equal case-insensitively to a generic tool name (read, search, edit, write, shell).
- A pack needs the capabilities its steps list in capabilities. The shipped packs list none, so they meet no lack, and a run with no adapter behaves as today (D47).
- A lack the adapter does not list itself is reported with a fixed replacement and message naming the tool, the capability and the pack.
- The capability check is wired into WorkflowPackRun through an optional adapter. No production caller passes one yet, so the ticket flow's use of it is left to the tickets that build the workflow commands and routing (T5.19, T5.20).
- The new errors form a family of their own, SEWorkflowPackCheckError(SEWorkflowPackError), in engine/orchestrator/pack/check/exception/. This keeps tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py, which counts seven errors, passing unchanged (NFR-MAINT-10, D47).
- 'The same task results' means the same steps ending with the same statuses on every headless adapter's stand-in. An adapter with no headless mode runs no pack and reports the lack. A headless adapter that the stand-in cannot answer, or that fails a shipped pack, is reported as a defect, never worked around in an adapter by this ticket.
- 'Every adapter' means every adapter registered when the ticket is built. The adapter of T5.26 is covered once it is registered, and this plan touches none of its files.
- `hscaffold workflow check` is built by T5.19. The tests here call WorkflowPackCheck directly. No new warning is added beyond the refusal of a pack that breaks the rule (criterion 6).
- The variant of an instruction for one model family (REQ-T05-09 criterion 4, Proposed) is not built.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 4 | [K12](#k12) | 1 of 1 |
| 5 | [K13](#k13), [K14](#k14) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the model PackWordFinding | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the error family of the pack checks | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of WorkflowPackCheck, the neutrality check of a pack | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of PackCapabilityCheck, the lacks a pack meets on a tool | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of a pack run given an AI coding tool's adapter | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Contract suite: the three shipped packs run on every adapter's stand-in | 🧪 test-writer | none | [K12](#k12), [K14](#k14) |
| 1 | [K07](#k07) Contract suite: the check of the shipped packs and the neutral agent pack of every adapter | 🧪 test-writer | none | [K10](#k10), [K14](#k14) |
| 2 | [K08](#k08) The model PackWordFinding and its exceptions | 🐍 implementer | [K01](#k01) | [K10](#k10), [K13](#k13) |
| 2 | [K09](#k09) The error family of the pack checks | 🐍 implementer | [K02](#k02) | [K10](#k10), [K11](#k11), [K13](#k13) |
| 3 | [K10](#k10) WorkflowPackCheck: refuse a pack that names a provider, a tool or a model | 🐍 implementer | [K03](#k03), [K07](#k07), [K08](#k08), [K09](#k09) | [K13](#k13), [K14](#k14) |
| 3 | [K11](#k11) PackCapabilityCheck: the lacks a pack meets on a tool | 🐍 implementer | [K04](#k04), [K09](#k09) | [K12](#k12), [K13](#k13) |
| 4 | [K12](#k12) A pack run reports the lacks of its tool, and stops without headless | 🐍 implementer | [K05](#k05), [K06](#k06), [K11](#k11) | [K13](#k13), [K14](#k14) |
| 5 | [K13](#k13) READMEs of the orchestrator engine and of the pack models | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |
| 5 | [K14](#k14) READMEs of the contract suite and of the tests | 📝 doc-writer | [K06](#k06), [K07](#k07), [K10](#k10), [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the model PackWordFinding"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the error family of the pack checks"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of WorkflowPackCheck, the neutrality check of a pack"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of PackCapabilityCheck, the lacks a pack meets on a tool"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of a pack run given an AI coding tool's adapter"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Contract suite: the three shipped packs run on every adapter's stand-in"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Contract suite: the check of the shipped packs and the neutral agent pack of every adapter"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The model PackWordFinding and its exceptions"]:::implementer
    K09["K09 · 🐍 implementer<br/>The error family of the pack checks"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>WorkflowPackCheck: refuse a pack that names a provider, a tool or a model"]:::implementer
    K11["K11 · 🐍 implementer<br/>PackCapabilityCheck: the lacks a pack meets on a tool"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>A pack run reports the lacks of its tool, and stops without headless"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>READMEs of the orchestrator engine and of the pack models"]:::doc_writer
    K14["K14 · 📝 doc-writer<br/>READMEs of the contract suite and of the tests"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K07 --> K10
  K08 --> K10
  K09 --> K10
  K04 --> K11
  K09 --> K11
  K05 --> K12
  K06 --> K12
  K11 --> K12
  K08 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K06 --> K14
  K07 --> K14
  K10 --> K14
  K12 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the model PackWordFinding

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/pack/finding/test_finding.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/engine/orchestrator/pack/finding/test_finding.py` collects. The only error allowed is the import of hscaffold.model.engine.orchestrator.pack.finding, not written yet, which you report.

**Brief:**

Write the tests of the model of one word found in a pack: a provider, an AI coding tool or a model named by a workflow pack or an agent pack. Specifications: BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and REQ-T05-09 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md). A refusal gives the pack, the line and the word. Layout: D37 models in docs/specs/03-technical/repository-layout.md.

Write one class, TestPackWordFinding, in tests/model/engine/orchestrator/pack/finding/test_finding.py. It holds the six model tests AGENT.md requires (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). The three fields are required, with no default. test_defaults builds the model from the three required fields and reads them back. test_none_becomes_the_default asserts that None is refused for each field with its own exception.

Also cover these cases:
- pack and word are stripped, and word is lowered.
- An empty string or a non-string is refused, and bool is refused for line.
- A line below LINE_MIN (0, -1) is refused.
- The model is frozen.

Use pytest.raises with the exact exception and parametrize for the cases of one behaviour. No __init__.py. Follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.finding.finding

class PackWordFinding(BaseModel):
    """A word of a provider, an AI coding tool or a model found in a pack (BR-F5-13)."""
    model_config = ConfigDict(extra="forbid", frozen=True)
    LINE_MIN: ClassVar[int] = 1
    pack: str = Field(description="The name of the pack the word is in.")      # required, no default
    line: int = Field(description="The line the word is on, counted from 1.")  # required, no default
    word: str = Field(description="The word found, in lower case.")           # required, no default

    @field_validator("pack", mode="before") def validate_pack(cls, value: JsonValue) -> str
        stripped; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidPack
    @field_validator("line", mode="before") def validate_line(cls, value: JsonValue) -> int
        an int >= LINE_MIN; bool, None, a non-int or a smaller int -> raises SEPackWordFindingInvalidLine
    @field_validator("word", mode="before") def validate_word(cls, value: JsonValue) -> str
        stripped and lowered; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidWord

An unknown key raises pydantic.ValidationError (extra="forbid"). model_dump() round-trips through model_validate().

Package hscaffold.model.engine.orchestrator.pack.finding.exception: its __init__.py re-exports, in a sorted __all__, the classes of pack_word_finding_exceptions.py:
    class SEInvalidPackWordFindingException(SEInvalidModelException)   # from hscaffold.core.exception
    class SEPackWordFindingInvalidLine(SEInvalidPackWordFindingException)
    class SEPackWordFindingInvalidPack(SEInvalidPackWordFindingException)
    class SEPackWordFindingInvalidWord(SEInvalidPackWordFindingException)
Each one is built as (cause: str, action: str), like every SEInvalidModelException subclass: f"Invalid &lt;field>: {value!r}." then "Must be ...".

### <a id="k02"></a>K02: Tests of the error family of the pack checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.exception, not written yet, which you report.

**Brief:**

Write the tests of the new error family that the checks of a workflow pack raise. One error is for a pack that names a provider, a tool or a model (BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). The other is for a pack that needs a headless mode its AI coding tool lacks (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md; REQ-T05-09 criterion 6, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md).

Write one class, TestWorkflowPackCheckErrors, in tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py. Model it on tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py, which you must NOT change: D47 and NFR-MAINT-10 require it to pass unchanged, which is why these errors are a family of their own. Cover these points:
- The base subclasses SEWorkflowPackError, and so SEError.
- Each subclass belongs to the family.
- Each error exits with ExitCode.FAILURE.
- The cause and the action read back.
- The package exports exactly the three errors in a sorted __all__.

Interface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.check.exception: its __init__.py re-exports, in the sorted __all__ ["SEWorkflowPackCheckError", "SEWorkflowPackCheckHeadlessMissing", "SEWorkflowPackCheckNotNeutral"], the classes of workflow_pack_check_errors.py:

class SEWorkflowPackCheckError(SEWorkflowPackError)   # SEWorkflowPackError from hscaffold.engine.orchestrator.pack.exception
    """Base class for every error raised while checking a workflow pack."""
class SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError)
    """Raised when a pack needs a headless mode that its AI coding tool lacks."""
class SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError)
    """Raised when a pack names a provider, an AI coding tool or a model."""

Each one is built as error_class(cause: str, action: str) and exposes .cause, .action and .exit_code == ExitCode.FAILURE (hscaffold.core.exception.enums), inherited from SEError. The base class comes first in the file, then the others sorted by name.

### <a id="k03"></a>K03: Tests of WorkflowPackCheck, the neutrality check of a pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/check/test_check.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/check/test_check.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.check or of the new model and errors, not written yet, which you report.

**Brief:**

Write the unit tests of WorkflowPackCheck. It is the check that `hscaffold workflow check` (built later by T5.19) will call to refuse a workflow pack or an agent pack that names a provider, an AI coding tool or a model.

Specifications:
- REQ-T05-09 criteria 1, 2 and 7: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md
- UC-F3-08: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md
- UC-F5-12: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md
- REQ-T05-10, where the catalogues hold the model names: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Write one class, TestWorkflowPackCheck, in tests/engine/orchestrator/pack/check/test_check.py. Use real files: a WorkflowPackFile(folder=tmp_path) holding &lt;name>.yaml packs written in the test, with engine: ">=0.1" and version="0.1.0" given to WorkflowPackFile. Also use the shipped packs of app.yaml through WorkflowPackFile(). Cover these cases:
- A pack whose step line holds a model name (opus, gpt-5), a provider name (anthropic) or a tool's own name (claude-code, codex) is refused with SEWorkflowPackCheckNotNeutral. Its message holds the pack's name, the line number and the word.
- findings() gives every occurrence, sorted by line, with lines counted from 1 and the word lowered. Matching is case-insensitive (Opus, GPT) and whole-word only ("opusculum" or "gptx" is no finding, while "gpt-5" is).
- A neutral text gives [] and ensure_text raises nothing.
- check() returns the WorkflowPack and still raises WorkflowPackFile's errors (SEWorkflowPackMissing for an absent pack).
- The three shipped packs default, quick and thorough pass check(), and check_all() returns their sorted names ["default", "quick", "thorough"].
- text_of() of a shipped pack is the YAML of its app.yaml entry, and of a folder pack its file's text.
- words() holds the vendor-words of app.yaml, the provider ids and the model names of the provider catalogues, all lower case and sorted, each once.

Use pytest.raises with the exact exception and parametrize the words. No mocks. No __init__.py.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.check

class WorkflowPackCheck:
    """The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09)."""
    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead
    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None
        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None
        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None
        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None
        attributes: self.packs, self.manifests, self.catalogs, self.logger

    def words(self) -> List[str]
        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.
        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.
    def findings(self, name: str, text: str) -> List[PackWordFinding]
        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=&lt;1-based line>, word=&lt;the word, lower case>). [] for a neutral text.
        Raises SEWorkflowPackUnreadable as words() does.
    def ensure_text(self, name: str, text: str) -> None
        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f"Workflow pack {name} names {word} on line {line}." and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.
    def text_of(self, name: str) -> str
        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(&lt;the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).
        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.
    def check(self, name: str) -> WorkflowPack
        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.
        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.
    def check_all(self) -> List[str]
        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.

Model hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).
Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).

### <a id="k04"></a>K04: Tests of PackCapabilityCheck, the lacks a pack meets on a tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/check/capability/test_capability.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/check/capability/test_capability.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.capability.capability or of the new errors, not written yet, which you report.

**Brief:**

Write the unit tests of PackCapabilityCheck. It lists what an AI coding tool lacks of the capabilities a workflow pack's steps need, and refuses a run that needs headless on a tool without it. Specifications:
- REQ-T05-09 criterion 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-13, where the capabilities a step needs are headless, structured-output and hooks: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Write one class, TestPackCapabilityCheck, in tests/engine/orchestrator/pack/check/capability/test_capability.py. Build packs with WorkflowPack.model_validate, using run-agent steps that list capabilities (for example {"name": "plan", "kind": "run-agent", "agent-kind": "planner", "capabilities": ["headless", "structured-output"]}). Use real adapters: ClaudeCodeAdapter lacks nothing, GeminiAdapter lacks structured-output, and the AGENTS.md layer of hscaffold.extension.adapter.ai.common.md has no headless mode. You may also write an AiToolAdapter subclass in the test if a capability set is needed. Cover these cases:
- needs() lists each capability once, in order of first appearance.
- A shipped pack (default, quick, thorough through WorkflowPackFile().read) needs nothing and meets no lack on any adapter.
- A tool that has every needed capability gives [].
- A missing capability the adapter lists in lacks() comes back as the adapter's own Lack.
- A missing capability the adapter does not list gets a Lack with REPLACEMENT and MESSAGE filled with the display name, the capability value and the pack name.
- ensure_startable returns the lacks when headless is not among them, and raises SEWorkflowPackCheckHeadlessMissing when it is, its message naming the tool's display name and the pack.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.capability.capability

class PackCapabilityCheck:
    """The lacks a workflow pack meets on one AI coding tool (REQ-T05-07, REQ-T05-09)."""
    REPLACEMENT: ClassVar[str]   # the replacement of a lack the adapter does not list itself
    MESSAGE: ClassVar[str] = "{name} lacks {capability}, which the workflow pack {pack} needs."
    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None
        adapter: hscaffold.extension.adapter.ai.tool.AiToolAdapter; attributes self.adapter, self.logger
    def needs(self, pack: WorkflowPack) -> List[AdapterCapability]
        The capabilities the steps of pack list (WorkflowStep.capabilities), each once, in order of first appearance. [] for the shipped packs.
    def lacks(self, pack: WorkflowPack) -> List[Lack]
        One Lack per capability of needs(pack) that is not in adapter.CAPABILITIES, in the order of needs(). It is the Lack of adapter.lacks() with that capability when there is one, else Lack(capability=capability, replacement=REPLACEMENT, message=MESSAGE.format(name=adapter.DISPLAY_NAME, capability=capability.value, pack=pack.name)). Each is logged at WARNING. [] when nothing is missing.
    def ensure_startable(self, pack: WorkflowPack) -> List[Lack]
        Returns lacks(pack). Raises SEWorkflowPackCheckHeadlessMissing, logged at ERROR first, when AdapterCapability.HEADLESS is among them, its cause naming adapter.DISPLAY_NAME and pack.name.

Types: WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; AdapterCapability from hscaffold.model.extension.adapter.ai.enums (HEADLESS = "headless", STRUCTURED_OUTPUT = "structured-output", HOOKS = "hooks"); Lack(capability, replacement, message) from hscaffold.model.extension.adapter.ai.lack.lack.
Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError) and SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError), each built as (cause: str, action: str).

### <a id="k05"></a>K05: Tests of a pack run given an AI coding tool's adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/run/test_run.py`
- `tests/engine/orchestrator/pack/run/factory/test_factory.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/run/test_run.py tests/engine/orchestrator/pack/run/factory/test_factory.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.exception, not written yet, which you report. The existing tests of both files are unchanged.

**Brief:**

Add tests for the optional adapter of WorkflowPackRun and WorkflowPackRunFactory. When a pack runs on a tool that lacks a capability the pack needs, the lack is reported, and the run does not start when the lack is headless. Specifications:
- REQ-T05-09 criterion 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md
- D47, where a run with no adapter behaves as today: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Add new test methods to the existing classes TestWorkflowPackRun (tests/engine/orchestrator/pack/run/test_run.py) and TestWorkflowPackRunFactory (tests/engine/orchestrator/pack/run/factory/test_factory.py). Never change or remove an existing test, as NFR-MAINT-10 wants them to pass unchanged. Use the StandInPerformer of tests/engine/orchestrator/pack/run/stand_in_performer.py. Use real adapters: ClaudeCodeAdapter, GeminiAdapter (lacks structured-output) and the AGENTS.md layer of hscaffold.extension.adapter.ai.common.md (no headless). Cover these cases:
- Without an adapter, run.adapter is None and run.lacks stays [] after execute().
- With an adapter that has every needed capability, every step is performed and lacks is [].
- A lacking structured-output fills run.lacks and every step is still performed.
- A lacking headless raises SEWorkflowPackCheckHeadlessMissing from execute() before any step, with run.done == [].
- The performer check still comes first: a kind with no performer raises SEWorkflowPackStepUnperformed even with an adapter.
- The factory passes its adapter to each run it creates, and None by default.
Run the coroutines through asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run

class WorkflowPackRun(AsyncRunnable):
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger
    async def initialize(self) -> None
        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).
    async def run(self) -> None      # unchanged
    async def close(self) -> None    # unchanged

Module hscaffold.engine.orchestrator.pack.run.factory.factory

class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger
    def create(self) -> WorkflowPackRun
        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.

Built on these:
- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)
  - needs(pack) -> List[AdapterCapability]
  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it
  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking
- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).
- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.

### <a id="k06"></a>K06: Contract suite: the three shipped packs run on every adapter's stand-in

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/pack/conftest.py`
- `tests/contract/ai/pack/fake/tool.py`
- `tests/contract/ai/pack/fake/performer.py`
- `tests/contract/ai/pack/test_run.py`
- `tests/contract/ai/pack/test_lack.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/contract/ai/pack/test_run.py tests/contract/ai/pack/test_lack.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.exception, not written yet, which you report.

**Brief:**

Write the part of the contract suite tests/contract/ai/pack/ that runs the shipped packs default, quick and thorough on every registered AI coding tool adapter through its stand-in executable. A pack that passes on one adapter and fails on another is reported as a defect of the pack or of the adapter. A pack that needs a capability a tool lacks has the lack reported, and does not start when the lack is headless. Specifications:
- REQ-T05-09 criteria 5 and 6, and its Tests section: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- D43, which runs the three packs on each registered adapter through its stand-in executable: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md
- REQ-T06-15: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- UC-F5-12: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md
- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md

Files:
- conftest.py: fixtures that write a stand-in launcher per adapter (a .cmd launcher on Windows, as tests/contract/ai/headless/conftest.py does), the record file and the environment. Parametrise the registered adapters through hscaffold.extension.registry.registry.Registry (RegistryKind.AI_TOOL).
- fake/tool.py: class PackStandInTool, the stand-in executable. It records each call to a JSONL file and prints a canned answer in the output format of the tool named by its environment variable, for every registered adapter that has AdapterCapability.HEADLESS. Read each adapter's output reader in src/hscaffold/extension/adapter/ai/*/output/output.py, and see tests/contract/ai/headless/stand_in_tool.py.
- fake/performer.py: class StandInStepPerformer(StepPerformer). For a run-agent step it builds an AgentRequest (task_id the step's name, tier the step's tier or AgentTier.MID, reasoning, max_turns and tools from the step, a fixed prompt, a worktree under tmp_path, timeout_s 60) and runs it with AgentRunFactory(adapter, request).create().execute(), recording (step name, result status). Any other kind records (step name, "done").
- test_run.py: class TestShippedPackRun. For each headless adapter, build WorkflowPackRunFactory(pack, performers, adapter).create() for each of the three packs read by WorkflowPackFile(), run it with asyncio.run(run.execute()), and assert two things: every step is done, and the (step, status) results are the same on every adapter. The failure message names the pack and the adapter. An adapter without headless runs nothing and has its headless lack reported. A headless adapter the stand-in cannot answer fails as a defect.
- test_lack.py: class TestPackLack. A pack whose steps need headless, structured-output and hooks is run on each registered adapter. run.lacks lists exactly the needed capabilities missing from adapter.CAPABILITIES. A lacking headless raises SEWorkflowPackCheckHeadlessMissing with run.done == [] and no stand-in call recorded.

The parent tests/contract/ai/conftest.py parametrises any test that asks for adapter_class. Do not change it, nor tests/contract/ai/headless/. No __init__.py. No unittest.mock. Coroutines go through asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run

class WorkflowPackRun(AsyncRunnable):
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger
    async def initialize(self) -> None
        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).
    async def run(self) -> None      # unchanged
    async def close(self) -> None    # unchanged

Module hscaffold.engine.orchestrator.pack.run.factory.factory

class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger
    def create(self) -> WorkflowPackRun
        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.

Built on these:
- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)
  - needs(pack) -> List[AdapterCapability]
  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it
  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking
- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).
- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.

### <a id="k07"></a>K07: Contract suite: the check of the shipped packs and the neutral agent pack of every adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/pack/test_check.py`
- `tests/contract/ai/pack/test_rendering.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/contract/ai/pack/test_check.py tests/contract/ai/pack/test_rendering.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.check or of its model and errors, not written yet, which you report.

**Brief:**

Write the part of the contract suite tests/contract/ai/pack/ that runs the neutrality check. Specifications:
- REQ-T05-09 criteria 1, 2 and 3, and its Tests section: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md
- I-T05-01, where files() renders the agents' files: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md
- UC-F3-08: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md

There are two test files:
- test_check.py, class TestShippedPackCheck. WorkflowPackCheck().check_all() passes on the shipped packs and returns ["default", "quick", "thorough"]. A pack written to a tmp folder with a model name (opus), a provider name (openai) or a tool's own name (codex) on one step line is refused by WorkflowPackCheck(WorkflowPackFile(folder, version="0.1.0")).check(name) with SEWorkflowPackCheckNotNeutral. The message gives the pack, the line and the word.
- test_rendering.py, class TestAgentPackRendering. The agent pack is the agents' files (FileKind.AGENT) that each registered adapter renders through files(). Render them at each scope the adapter declares. ScopeRender of hscaffold.module.lifecycle.upgrade.render.render does this with a harness.yaml naming the adapter's ID, as tests/contract/ai/common/test_upgrade.py does. Then take the neutral text of each rendering: the Markdown body after the --- front matter, or for TOML the developer_instructions value. The front matter's model and tools are the adapter's own mapping of the tiers and generic tools, and are no neutral text. Assert two things:
  - WorkflowPackCheck().findings(path, neutral_text) == [] for each rendering.
  - The neutral text holds no tool's own tool name. Those names are the values of AiToolAdapter.TOOL_NAMES of every registered adapter, matched whole-word and case-sensitively, leaving out any equal case-insensitively to a generic AgentTool value (read, search, edit, write, shell).
  The failure message names the adapter, the file and the word. Parametrise over the registered adapters (hscaffold.extension.registry.registry.Registry, RegistryKind.AI_TOOL), and skip an adapter that renders no agent file, giving the reason.

Do not change tests/contract/ai/conftest.py. No __init__.py. No mocks.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.check

class WorkflowPackCheck:
    """The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09)."""
    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead
    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None
        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None
        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None
        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None
        attributes: self.packs, self.manifests, self.catalogs, self.logger

    def words(self) -> List[str]
        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.
        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.
    def findings(self, name: str, text: str) -> List[PackWordFinding]
        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=&lt;1-based line>, word=&lt;the word, lower case>). [] for a neutral text.
        Raises SEWorkflowPackUnreadable as words() does.
    def ensure_text(self, name: str, text: str) -> None
        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f"Workflow pack {name} names {word} on line {line}." and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.
    def text_of(self, name: str) -> str
        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(&lt;the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).
        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.
    def check(self, name: str) -> WorkflowPack
        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.
        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.
    def check_all(self) -> List[str]
        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.

Model hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).
Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).

### <a id="k08"></a>K08: The model PackWordFinding and its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/pack/finding/__init__.py`
- `src/hscaffold/model/engine/orchestrator/pack/finding/finding.py`
- `src/hscaffold/model/engine/orchestrator/pack/finding/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py`

**Done when:** These all pass:
- `uv run pytest tests/model/engine/orchestrator/pack/finding -n 2`
- `uv run pytest tests/convention -n 2`
- `uv run ruff check src/hscaffold/model/engine/orchestrator/pack/finding`
- `uv run mypy src/hscaffold`

**Brief:**

Create the Pydantic model of one word of a provider, an AI coding tool or a model found in a pack, with its exceptions. A refusal names the pack, the line and the word (BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md; REQ-T05-09, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md). Follow the Models rules (D37) of AGENT.md and docs/specs/03-technical/repository-layout.md. The model imports only hscaffold.model and hscaffold.core.exception, never logs, and has no @classmethod. Every field has a Field(description=...) and a validate_&lt;field> validator (mode="before") that raises its own exception. The exceptions are grouped in pack_word_finding_exceptions.py, base class first, and re-exported by exception/__init__.py in a sorted __all__. Use Google docstrings with Attributes listing every field and constant. Model it on src/hscaffold/model/engine/orchestrator/pack/step/step.py and its exception/ package. Make the tests of K01 pass without changing them.

Interface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.finding.finding

class PackWordFinding(BaseModel):
    """A word of a provider, an AI coding tool or a model found in a pack (BR-F5-13)."""
    model_config = ConfigDict(extra="forbid", frozen=True)
    LINE_MIN: ClassVar[int] = 1
    pack: str = Field(description="The name of the pack the word is in.")      # required, no default
    line: int = Field(description="The line the word is on, counted from 1.")  # required, no default
    word: str = Field(description="The word found, in lower case.")           # required, no default

    @field_validator("pack", mode="before") def validate_pack(cls, value: JsonValue) -> str
        stripped; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidPack
    @field_validator("line", mode="before") def validate_line(cls, value: JsonValue) -> int
        an int >= LINE_MIN; bool, None, a non-int or a smaller int -> raises SEPackWordFindingInvalidLine
    @field_validator("word", mode="before") def validate_word(cls, value: JsonValue) -> str
        stripped and lowered; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidWord

An unknown key raises pydantic.ValidationError (extra="forbid"). model_dump() round-trips through model_validate().

Package hscaffold.model.engine.orchestrator.pack.finding.exception: its __init__.py re-exports, in a sorted __all__, the classes of pack_word_finding_exceptions.py:
    class SEInvalidPackWordFindingException(SEInvalidModelException)   # from hscaffold.core.exception
    class SEPackWordFindingInvalidLine(SEInvalidPackWordFindingException)
    class SEPackWordFindingInvalidPack(SEInvalidPackWordFindingException)
    class SEPackWordFindingInvalidWord(SEInvalidPackWordFindingException)
Each one is built as (cause: str, action: str), like every SEInvalidModelException subclass: f"Invalid &lt;field>: {value!r}." then "Must be ...".

### <a id="k09"></a>K09: The error family of the pack checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K10](#k10), [K11](#k11), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/check/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/check/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py`

**Done when:** These all pass:
- `uv run pytest tests/engine/orchestrator/pack/check/exception tests/engine/orchestrator/pack/exception -n 2`
- `uv run pytest tests/convention -n 2`
- `uv run ruff check src/hscaffold/engine/orchestrator/pack/check`
- `uv run mypy src/hscaffold`

**Brief:**

Create the package src/hscaffold/engine/orchestrator/pack/check/ (an empty __init__.py) and its error family in check/exception/. One error refuses a pack that names a provider, a tool or a model (BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). The other refuses a pack that needs a headless mode its tool lacks (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md; REQ-T05-09, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md). The family lives in its own file and never in src/hscaffold/engine/orchestrator/pack/exception/: the existing test of that package counts its seven errors and must pass unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md; NFR-MAINT-10). Follow the Exceptions rules of AGENT.md: one family per file, base first then sorted by name, and a one-line docstring of the form 'Raised when ...'. The exception/__init__.py has no group comments. Model it on src/hscaffold/engine/orchestrator/pack/exception/. Make the tests of K02 pass without changing them.

Interface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.check.exception: its __init__.py re-exports, in the sorted __all__ ["SEWorkflowPackCheckError", "SEWorkflowPackCheckHeadlessMissing", "SEWorkflowPackCheckNotNeutral"], the classes of workflow_pack_check_errors.py:

class SEWorkflowPackCheckError(SEWorkflowPackError)   # SEWorkflowPackError from hscaffold.engine.orchestrator.pack.exception
    """Base class for every error raised while checking a workflow pack."""
class SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError)
    """Raised when a pack needs a headless mode that its AI coding tool lacks."""
class SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError)
    """Raised when a pack names a provider, an AI coding tool or a model."""

Each one is built as error_class(cause: str, action: str) and exposes .cause, .action and .exit_code == ExitCode.FAILURE (hscaffold.core.exception.enums), inherited from SEError. The base class comes first in the file, then the others sorted by name.

### <a id="k10"></a>K10: WorkflowPackCheck: refuse a pack that names a provider, a tool or a model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K07](#k07), [K08](#k08), [K09](#k09) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/check/check.py`

**Done when:** These all pass:
- `uv run pytest tests/engine/orchestrator/pack/check/test_check.py tests/contract/ai/pack/test_check.py tests/contract/ai/pack/test_rendering.py tests/engine/orchestrator/pack -n 2`
- `uv run pytest tests/convention -n 2`
- `uv run ruff check src/hscaffold/engine/orchestrator/pack/check`
- `uv run mypy src/hscaffold`

**Brief:**

Implement WorkflowPackCheck in src/hscaffold/engine/orchestrator/pack/check/check.py. It is the check that `hscaffold workflow check` (T5.19) will call. It refuses a workflow pack or an agent pack that names a provider, an AI coding tool or a model, and gives the pack, the line and the word. Specifications:
- REQ-T05-09: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md
- UC-F3-08: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md
- UC-F5-12: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md
- REQ-T05-10: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md
- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Reuse these and invent no second rule:
- the vendor-words of app.yaml, through PackManifestFile.words();
- the whole-word, case-insensitive matching of PackManifestFile.ensure_neutral (src/hscaffold/extension/registry/source/manifest/manifest.py);
- the provider catalogues, through ProviderCatalogFile;
- WorkflowPackFile for reading packs.
Do not change those classes, nor WorkflowPackFile, nor the shipped packs of app.yaml.

The engine layer may import extension, core and model (D54, docs/specs/03-technical/repository-layout.md). Follow AGENT.md:
- one class, banners, docstrings with Raises;
- a lazy log at each level that applies, and ERROR just before each raise;
- no content of a pack is logged, only names, lines and type names;
- messages one sentence per line;
- open files with encoding="utf-8".

Make the tests of K03 and K07 pass without changing them.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.check

class WorkflowPackCheck:
    """The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09)."""
    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead
    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None
        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None
        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None
        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None
        attributes: self.packs, self.manifests, self.catalogs, self.logger

    def words(self) -> List[str]
        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.
        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.
    def findings(self, name: str, text: str) -> List[PackWordFinding]
        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=&lt;1-based line>, word=&lt;the word, lower case>). [] for a neutral text.
        Raises SEWorkflowPackUnreadable as words() does.
    def ensure_text(self, name: str, text: str) -> None
        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f"Workflow pack {name} names {word} on line {line}." and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.
    def text_of(self, name: str) -> str
        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(&lt;the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).
        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.
    def check(self, name: str) -> WorkflowPack
        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.
        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.
    def check_all(self) -> List[str]
        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.

Model hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).
Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).

### <a id="k11"></a>K11: PackCapabilityCheck: the lacks a pack meets on a tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/check/capability/__init__.py`
- `src/hscaffold/engine/orchestrator/pack/check/capability/capability.py`

**Done when:** These all pass:
- `uv run pytest tests/engine/orchestrator/pack/check/capability -n 2`
- `uv run pytest tests/convention -n 2`
- `uv run ruff check src/hscaffold/engine/orchestrator/pack/check/capability`
- `uv run mypy src/hscaffold`

**Brief:**

Implement PackCapabilityCheck in src/hscaffold/engine/orchestrator/pack/check/capability/capability.py, with an empty __init__.py. It lists the capabilities (headless, structured-output, hooks...) that a pack's steps need and an AI coding tool lacks. Each one is reported as a Lack, the adapter's own when it lists one. A lacking headless is refused so that the run does not start. Specifications:
- REQ-T05-09 criterion 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- REQ-T05-07, where a lack is degraded and reported, never silently dropped: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

The shipped packs list no capability, so they meet no lack. Do not change AiToolAdapter or any adapter. Follow AGENT.md:
- WARNING for each lack, ERROR just before the raise;
- lazy logs;
- the message one sentence per line;
- data in ClassVars;
- match on enums where you branch.

Make the tests of K04 pass without changing them.

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.capability.capability

class PackCapabilityCheck:
    """The lacks a workflow pack meets on one AI coding tool (REQ-T05-07, REQ-T05-09)."""
    REPLACEMENT: ClassVar[str]   # the replacement of a lack the adapter does not list itself
    MESSAGE: ClassVar[str] = "{name} lacks {capability}, which the workflow pack {pack} needs."
    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None
        adapter: hscaffold.extension.adapter.ai.tool.AiToolAdapter; attributes self.adapter, self.logger
    def needs(self, pack: WorkflowPack) -> List[AdapterCapability]
        The capabilities the steps of pack list (WorkflowStep.capabilities), each once, in order of first appearance. [] for the shipped packs.
    def lacks(self, pack: WorkflowPack) -> List[Lack]
        One Lack per capability of needs(pack) that is not in adapter.CAPABILITIES, in the order of needs(). It is the Lack of adapter.lacks() with that capability when there is one, else Lack(capability=capability, replacement=REPLACEMENT, message=MESSAGE.format(name=adapter.DISPLAY_NAME, capability=capability.value, pack=pack.name)). Each is logged at WARNING. [] when nothing is missing.
    def ensure_startable(self, pack: WorkflowPack) -> List[Lack]
        Returns lacks(pack). Raises SEWorkflowPackCheckHeadlessMissing, logged at ERROR first, when AdapterCapability.HEADLESS is among them, its cause naming adapter.DISPLAY_NAME and pack.name.

Types: WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; AdapterCapability from hscaffold.model.extension.adapter.ai.enums (HEADLESS = "headless", STRUCTURED_OUTPUT = "structured-output", HOOKS = "hooks"); Lack(capability, replacement, message) from hscaffold.model.extension.adapter.ai.lack.lack.
Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError) and SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError), each built as (cause: str, action: str).

### <a id="k12"></a>K12: A pack run reports the lacks of its tool, and stops without headless

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K06](#k06), [K11](#k11) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/pack/run/run.py`
- `src/hscaffold/engine/orchestrator/pack/run/factory/factory.py`

**Done when:** These all pass:
- `uv run pytest tests/engine/orchestrator/pack tests/contract/ai/pack -n 2`
- `uv run pytest tests/convention -n 2`
- `uv run ruff check src/hscaffold/engine/orchestrator/pack/run`
- `uv run mypy src/hscaffold`

**Brief:**

Give WorkflowPackRun and WorkflowPackRunFactory an optional adapter of the AI coding tool the pack runs on. With an adapter, initialize() reports the lacks the pack meets through PackCapabilityCheck and refuses to start when headless is lacking. Specifications:
- REQ-T05-09 criteria 5 and 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md

The adapter defaults to None, and a run with no adapter behaves exactly as today (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md; NFR-MAINT-10). The parameter goes before logger, so existing calls keep working. The factory is the only place that builds the run (runnable-factory rule). Do not pass a logger when creating PackCapabilityCheck (logger-not-passed). Update the docstrings: Attributes, Args and Raises. Make the tests of K05 and the contract suite of K06 pass without changing them, and keep every existing test of tests/engine/orchestrator/pack unchanged and passing. If the contract suite finds an adapter on which a shipped pack fails, do not change the adapter, which belongs to no task of this ticket. Report it in blocked_by as a defect of that adapter (TKT-19).

Interface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run

class WorkflowPackRun(AsyncRunnable):
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger
    async def initialize(self) -> None
        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).
    async def run(self) -> None      # unchanged
    async def close(self) -> None    # unchanged

Module hscaffold.engine.orchestrator.pack.run.factory.factory

class WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):
    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger
    def create(self) -> WorkflowPackRun
        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.

Built on these:
- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)
  - needs(pack) -> List[AdapterCapability]
  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it
  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking
- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).
- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.

### <a id="k13"></a>K13: READMEs of the orchestrator engine and of the pack models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/model/engine/orchestrator/pack/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/pack` print nothing.

**Brief:**

Update two READMEs for the code of T5.17 (TKT-29, the readme skill in .claude/skills/readme/).

In src/hscaffold/engine/orchestrator/README.md, describe the new pack/check/ folder:
- WorkflowPackCheck: what it refuses (a provider, an AI coding tool or a model), the words it reads (the vendor-words of app.yaml and the provider catalogues), the whole-word, case-insensitive matching, and the refusal naming the pack, the line and the word.
- PackCapabilityCheck: the lacks a pack's steps meet on a tool, and the refusal of a lacking headless.
- The optional adapter of WorkflowPackRun and WorkflowPackRunFactory, and that a run without one behaves as before.
- The error family SEWorkflowPackCheckError.
Update the prose of how it works, the Mermaid diagram, the structure tree and the related links.

In src/hscaffold/model/engine/orchestrator/pack/README.md, add the model PackWordFinding (finding/) and its exceptions.

Link the specifications by their IDs as relative paths:
- REQ-T05-09: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md
- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md

Say that `hscaffold workflow check` will call the check once T5.19 builds it. Do not touch any .graphify/ folder, the container READMEs (src/hscaffold/engine/README.md, src/hscaffold/model/engine/orchestrator/README.md, src/hscaffold/model/README.md) or docs/specs/. Write in British English, with no em dash.

### <a id="k14"></a>K14: READMEs of the contract suite and of the tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K06](#k06), [K07](#k07), [K10](#k10), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `tests/contract/README.md`
- `tests/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` and `python3 .claude/scripts/docs/readmes.py check --folder tests` print nothing.

**Brief:**

Update two READMEs for the new contract suite tests/contract/ai/pack/ of T5.17 (TKT-29, the readme skill in .claude/skills/readme/).

In tests/contract/README.md, add the suite to the status note, the how-it-works prose, the Mermaid diagram, the structure tree, the usage and the testing sections:
- test_check.py: the shipped packs pass WorkflowPackCheck, and a pack naming a model, a provider or a tool is refused with the pack, the line and the word.
- test_rendering.py: the agent pack is rendered for every registered adapter through files(), and its neutral text holds no tool's own name, the generic tools read, search, edit, write and shell being the only ones used.
- test_run.py: default, quick and thorough run on every headless adapter's stand-in (fake/tool.py, fake/performer.py) with the same task results.
- test_lack.py: a lack is reported, and a lacking headless does not start.

In tests/README.md, update the line and the table entries that describe contract/ so they mention the pack suite.

Link the specifications by their IDs as relative paths:
- REQ-T05-09: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md
- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md
- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md

Do not touch any .graphify/ folder or docs/specs/. Write in British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the model PackWordFinding",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/pack/finding/test_finding.py"
    ],
    "brief": "Write the tests of the model of one word found in a pack: a provider, an AI coding tool or a model named by a workflow pack or an agent pack. Specifications: BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and REQ-T05-09 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md). A refusal gives the pack, the line and the word. Layout: D37 models in docs/specs/03-technical/repository-layout.md.\n\nWrite one class, TestPackWordFinding, in tests/model/engine/orchestrator/pack/finding/test_finding.py. It holds the six model tests AGENT.md requires (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). The three fields are required, with no default. test_defaults builds the model from the three required fields and reads them back. test_none_becomes_the_default asserts that None is refused for each field with its own exception.\n\nAlso cover these cases:\n- pack and word are stripped, and word is lowered.\n- An empty string or a non-string is refused, and bool is refused for line.\n- A line below LINE_MIN (0, -1) is refused.\n- The model is frozen.\n\nUse pytest.raises with the exact exception and parametrize for the cases of one behaviour. No __init__.py. Follow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.finding.finding\n\nclass PackWordFinding(BaseModel):\n    \"\"\"A word of a provider, an AI coding tool or a model found in a pack (BR-F5-13).\"\"\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    LINE_MIN: ClassVar[int] = 1\n    pack: str = Field(description=\"The name of the pack the word is in.\")      # required, no default\n    line: int = Field(description=\"The line the word is on, counted from 1.\")  # required, no default\n    word: str = Field(description=\"The word found, in lower case.\")           # required, no default\n\n    @field_validator(\"pack\", mode=\"before\") def validate_pack(cls, value: JsonValue) -> str\n        stripped; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidPack\n    @field_validator(\"line\", mode=\"before\") def validate_line(cls, value: JsonValue) -> int\n        an int >= LINE_MIN; bool, None, a non-int or a smaller int -> raises SEPackWordFindingInvalidLine\n    @field_validator(\"word\", mode=\"before\") def validate_word(cls, value: JsonValue) -> str\n        stripped and lowered; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidWord\n\nAn unknown key raises pydantic.ValidationError (extra=\"forbid\"). model_dump() round-trips through model_validate().\n\nPackage hscaffold.model.engine.orchestrator.pack.finding.exception: its __init__.py re-exports, in a sorted __all__, the classes of pack_word_finding_exceptions.py:\n    class SEInvalidPackWordFindingException(SEInvalidModelException)   # from hscaffold.core.exception\n    class SEPackWordFindingInvalidLine(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidPack(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidWord(SEInvalidPackWordFindingException)\nEach one is built as (cause: str, action: str), like every SEInvalidModelException subclass: f\"Invalid <field>: {value!r}.\" then \"Must be ...\".",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/engine/orchestrator/pack/finding/test_finding.py` collects. The only error allowed is the import of hscaffold.model.engine.orchestrator.pack.finding, not written yet, which you report.",
    "interface": "Module hscaffold.model.engine.orchestrator.pack.finding.finding\n\nclass PackWordFinding(BaseModel):\n    \"\"\"A word of a provider, an AI coding tool or a model found in a pack (BR-F5-13).\"\"\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    LINE_MIN: ClassVar[int] = 1\n    pack: str = Field(description=\"The name of the pack the word is in.\")      # required, no default\n    line: int = Field(description=\"The line the word is on, counted from 1.\")  # required, no default\n    word: str = Field(description=\"The word found, in lower case.\")           # required, no default\n\n    @field_validator(\"pack\", mode=\"before\") def validate_pack(cls, value: JsonValue) -> str\n        stripped; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidPack\n    @field_validator(\"line\", mode=\"before\") def validate_line(cls, value: JsonValue) -> int\n        an int >= LINE_MIN; bool, None, a non-int or a smaller int -> raises SEPackWordFindingInvalidLine\n    @field_validator(\"word\", mode=\"before\") def validate_word(cls, value: JsonValue) -> str\n        stripped and lowered; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidWord\n\nAn unknown key raises pydantic.ValidationError (extra=\"forbid\"). model_dump() round-trips through model_validate().\n\nPackage hscaffold.model.engine.orchestrator.pack.finding.exception: its __init__.py re-exports, in a sorted __all__, the classes of pack_word_finding_exceptions.py:\n    class SEInvalidPackWordFindingException(SEInvalidModelException)   # from hscaffold.core.exception\n    class SEPackWordFindingInvalidLine(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidPack(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidWord(SEInvalidPackWordFindingException)\nEach one is built as (cause: str, action: str), like every SEInvalidModelException subclass: f\"Invalid <field>: {value!r}.\" then \"Must be ...\".",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the error family of the pack checks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py"
    ],
    "brief": "Write the tests of the new error family that the checks of a workflow pack raise. One error is for a pack that names a provider, a tool or a model (BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). The other is for a pack that needs a headless mode its AI coding tool lacks (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md; REQ-T05-09 criterion 6, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md).\n\nWrite one class, TestWorkflowPackCheckErrors, in tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py. Model it on tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py, which you must NOT change: D47 and NFR-MAINT-10 require it to pass unchanged, which is why these errors are a family of their own. Cover these points:\n- The base subclasses SEWorkflowPackError, and so SEError.\n- Each subclass belongs to the family.\n- Each error exits with ExitCode.FAILURE.\n- The cause and the action read back.\n- The package exports exactly the three errors in a sorted __all__.\n\nInterface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.check.exception: its __init__.py re-exports, in the sorted __all__ [\"SEWorkflowPackCheckError\", \"SEWorkflowPackCheckHeadlessMissing\", \"SEWorkflowPackCheckNotNeutral\"], the classes of workflow_pack_check_errors.py:\n\nclass SEWorkflowPackCheckError(SEWorkflowPackError)   # SEWorkflowPackError from hscaffold.engine.orchestrator.pack.exception\n    \"\"\"Base class for every error raised while checking a workflow pack.\"\"\"\nclass SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack needs a headless mode that its AI coding tool lacks.\"\"\"\nclass SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack names a provider, an AI coding tool or a model.\"\"\"\n\nEach one is built as error_class(cause: str, action: str) and exposes .cause, .action and .exit_code == ExitCode.FAILURE (hscaffold.core.exception.enums), inherited from SEError. The base class comes first in the file, then the others sorted by name.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.exception, not written yet, which you report.",
    "interface": "Package hscaffold.engine.orchestrator.pack.check.exception: its __init__.py re-exports, in the sorted __all__ [\"SEWorkflowPackCheckError\", \"SEWorkflowPackCheckHeadlessMissing\", \"SEWorkflowPackCheckNotNeutral\"], the classes of workflow_pack_check_errors.py:\n\nclass SEWorkflowPackCheckError(SEWorkflowPackError)   # SEWorkflowPackError from hscaffold.engine.orchestrator.pack.exception\n    \"\"\"Base class for every error raised while checking a workflow pack.\"\"\"\nclass SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack needs a headless mode that its AI coding tool lacks.\"\"\"\nclass SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack names a provider, an AI coding tool or a model.\"\"\"\n\nEach one is built as error_class(cause: str, action: str) and exposes .cause, .action and .exit_code == ExitCode.FAILURE (hscaffold.core.exception.enums), inherited from SEError. The base class comes first in the file, then the others sorted by name.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of WorkflowPackCheck, the neutrality check of a pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/check/test_check.py"
    ],
    "brief": "Write the unit tests of WorkflowPackCheck. It is the check that `hscaffold workflow check` (built later by T5.19) will call to refuse a workflow pack or an agent pack that names a provider, an AI coding tool or a model.\n\nSpecifications:\n- REQ-T05-09 criteria 1, 2 and 7: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md\n- UC-F3-08: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md\n- UC-F5-12: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md\n- REQ-T05-10, where the catalogues hold the model names: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWrite one class, TestWorkflowPackCheck, in tests/engine/orchestrator/pack/check/test_check.py. Use real files: a WorkflowPackFile(folder=tmp_path) holding <name>.yaml packs written in the test, with engine: \">=0.1\" and version=\"0.1.0\" given to WorkflowPackFile. Also use the shipped packs of app.yaml through WorkflowPackFile(). Cover these cases:\n- A pack whose step line holds a model name (opus, gpt-5), a provider name (anthropic) or a tool's own name (claude-code, codex) is refused with SEWorkflowPackCheckNotNeutral. Its message holds the pack's name, the line number and the word.\n- findings() gives every occurrence, sorted by line, with lines counted from 1 and the word lowered. Matching is case-insensitive (Opus, GPT) and whole-word only (\"opusculum\" or \"gptx\" is no finding, while \"gpt-5\" is).\n- A neutral text gives [] and ensure_text raises nothing.\n- check() returns the WorkflowPack and still raises WorkflowPackFile's errors (SEWorkflowPackMissing for an absent pack).\n- The three shipped packs default, quick and thorough pass check(), and check_all() returns their sorted names [\"default\", \"quick\", \"thorough\"].\n- text_of() of a shipped pack is the YAML of its app.yaml entry, and of a folder pack its file's text.\n- words() holds the vendor-words of app.yaml, the provider ids and the model names of the provider catalogues, all lower case and sorted, each once.\n\nUse pytest.raises with the exact exception and parametrize the words. No mocks. No __init__.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.check\n\nclass WorkflowPackCheck:\n    \"\"\"The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09).\"\"\"\n    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None\n        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None\n        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None\n        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None\n        attributes: self.packs, self.manifests, self.catalogs, self.logger\n\n    def words(self) -> List[str]\n        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.\n        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.\n    def findings(self, name: str, text: str) -> List[PackWordFinding]\n        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=<1-based line>, word=<the word, lower case>). [] for a neutral text.\n        Raises SEWorkflowPackUnreadable as words() does.\n    def ensure_text(self, name: str, text: str) -> None\n        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f\"Workflow pack {name} names {word} on line {line}.\" and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.\n    def text_of(self, name: str) -> str\n        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(<the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).\n        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.\n    def check(self, name: str) -> WorkflowPack\n        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.\n        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.\n    def check_all(self) -> List[str]\n        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.\n\nModel hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/check/test_check.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.check or of the new model and errors, not written yet, which you report.",
    "interface": "Module hscaffold.engine.orchestrator.pack.check.check\n\nclass WorkflowPackCheck:\n    \"\"\"The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09).\"\"\"\n    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None\n        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None\n        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None\n        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None\n        attributes: self.packs, self.manifests, self.catalogs, self.logger\n\n    def words(self) -> List[str]\n        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.\n        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.\n    def findings(self, name: str, text: str) -> List[PackWordFinding]\n        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=<1-based line>, word=<the word, lower case>). [] for a neutral text.\n        Raises SEWorkflowPackUnreadable as words() does.\n    def ensure_text(self, name: str, text: str) -> None\n        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f\"Workflow pack {name} names {word} on line {line}.\" and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.\n    def text_of(self, name: str) -> str\n        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(<the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).\n        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.\n    def check(self, name: str) -> WorkflowPack\n        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.\n        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.\n    def check_all(self) -> List[str]\n        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.\n\nModel hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of PackCapabilityCheck, the lacks a pack meets on a tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/check/capability/test_capability.py"
    ],
    "brief": "Write the unit tests of PackCapabilityCheck. It lists what an AI coding tool lacks of the capabilities a workflow pack's steps need, and refuses a run that needs headless on a tool without it. Specifications:\n- REQ-T05-09 criterion 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-13, where the capabilities a step needs are headless, structured-output and hooks: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nWrite one class, TestPackCapabilityCheck, in tests/engine/orchestrator/pack/check/capability/test_capability.py. Build packs with WorkflowPack.model_validate, using run-agent steps that list capabilities (for example {\"name\": \"plan\", \"kind\": \"run-agent\", \"agent-kind\": \"planner\", \"capabilities\": [\"headless\", \"structured-output\"]}). Use real adapters: ClaudeCodeAdapter lacks nothing, GeminiAdapter lacks structured-output, and the AGENTS.md layer of hscaffold.extension.adapter.ai.common.md has no headless mode. You may also write an AiToolAdapter subclass in the test if a capability set is needed. Cover these cases:\n- needs() lists each capability once, in order of first appearance.\n- A shipped pack (default, quick, thorough through WorkflowPackFile().read) needs nothing and meets no lack on any adapter.\n- A tool that has every needed capability gives [].\n- A missing capability the adapter lists in lacks() comes back as the adapter's own Lack.\n- A missing capability the adapter does not list gets a Lack with REPLACEMENT and MESSAGE filled with the display name, the capability value and the pack name.\n- ensure_startable returns the lacks when headless is not among them, and raises SEWorkflowPackCheckHeadlessMissing when it is, its message naming the tool's display name and the pack.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.capability.capability\n\nclass PackCapabilityCheck:\n    \"\"\"The lacks a workflow pack meets on one AI coding tool (REQ-T05-07, REQ-T05-09).\"\"\"\n    REPLACEMENT: ClassVar[str]   # the replacement of a lack the adapter does not list itself\n    MESSAGE: ClassVar[str] = \"{name} lacks {capability}, which the workflow pack {pack} needs.\"\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        adapter: hscaffold.extension.adapter.ai.tool.AiToolAdapter; attributes self.adapter, self.logger\n    def needs(self, pack: WorkflowPack) -> List[AdapterCapability]\n        The capabilities the steps of pack list (WorkflowStep.capabilities), each once, in order of first appearance. [] for the shipped packs.\n    def lacks(self, pack: WorkflowPack) -> List[Lack]\n        One Lack per capability of needs(pack) that is not in adapter.CAPABILITIES, in the order of needs(). It is the Lack of adapter.lacks() with that capability when there is one, else Lack(capability=capability, replacement=REPLACEMENT, message=MESSAGE.format(name=adapter.DISPLAY_NAME, capability=capability.value, pack=pack.name)). Each is logged at WARNING. [] when nothing is missing.\n    def ensure_startable(self, pack: WorkflowPack) -> List[Lack]\n        Returns lacks(pack). Raises SEWorkflowPackCheckHeadlessMissing, logged at ERROR first, when AdapterCapability.HEADLESS is among them, its cause naming adapter.DISPLAY_NAME and pack.name.\n\nTypes: WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; AdapterCapability from hscaffold.model.extension.adapter.ai.enums (HEADLESS = \"headless\", STRUCTURED_OUTPUT = \"structured-output\", HOOKS = \"hooks\"); Lack(capability, replacement, message) from hscaffold.model.extension.adapter.ai.lack.lack.\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError) and SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/check/capability/test_capability.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.capability.capability or of the new errors, not written yet, which you report.",
    "interface": "Module hscaffold.engine.orchestrator.pack.check.capability.capability\n\nclass PackCapabilityCheck:\n    \"\"\"The lacks a workflow pack meets on one AI coding tool (REQ-T05-07, REQ-T05-09).\"\"\"\n    REPLACEMENT: ClassVar[str]   # the replacement of a lack the adapter does not list itself\n    MESSAGE: ClassVar[str] = \"{name} lacks {capability}, which the workflow pack {pack} needs.\"\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        adapter: hscaffold.extension.adapter.ai.tool.AiToolAdapter; attributes self.adapter, self.logger\n    def needs(self, pack: WorkflowPack) -> List[AdapterCapability]\n        The capabilities the steps of pack list (WorkflowStep.capabilities), each once, in order of first appearance. [] for the shipped packs.\n    def lacks(self, pack: WorkflowPack) -> List[Lack]\n        One Lack per capability of needs(pack) that is not in adapter.CAPABILITIES, in the order of needs(). It is the Lack of adapter.lacks() with that capability when there is one, else Lack(capability=capability, replacement=REPLACEMENT, message=MESSAGE.format(name=adapter.DISPLAY_NAME, capability=capability.value, pack=pack.name)). Each is logged at WARNING. [] when nothing is missing.\n    def ensure_startable(self, pack: WorkflowPack) -> List[Lack]\n        Returns lacks(pack). Raises SEWorkflowPackCheckHeadlessMissing, logged at ERROR first, when AdapterCapability.HEADLESS is among them, its cause naming adapter.DISPLAY_NAME and pack.name.\n\nTypes: WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; AdapterCapability from hscaffold.model.extension.adapter.ai.enums (HEADLESS = \"headless\", STRUCTURED_OUTPUT = \"structured-output\", HOOKS = \"hooks\"); Lack(capability, replacement, message) from hscaffold.model.extension.adapter.ai.lack.lack.\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError) and SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of a pack run given an AI coding tool's adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/run/test_run.py",
      "tests/engine/orchestrator/pack/run/factory/test_factory.py"
    ],
    "brief": "Add tests for the optional adapter of WorkflowPackRun and WorkflowPackRunFactory. When a pack runs on a tool that lacks a capability the pack needs, the lack is reported, and the run does not start when the lack is headless. Specifications:\n- REQ-T05-09 criterion 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md\n- D47, where a run with no adapter behaves as today: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nAdd new test methods to the existing classes TestWorkflowPackRun (tests/engine/orchestrator/pack/run/test_run.py) and TestWorkflowPackRunFactory (tests/engine/orchestrator/pack/run/factory/test_factory.py). Never change or remove an existing test, as NFR-MAINT-10 wants them to pass unchanged. Use the StandInPerformer of tests/engine/orchestrator/pack/run/stand_in_performer.py. Use real adapters: ClaudeCodeAdapter, GeminiAdapter (lacks structured-output) and the AGENTS.md layer of hscaffold.extension.adapter.ai.common.md (no headless). Cover these cases:\n- Without an adapter, run.adapter is None and run.lacks stays [] after execute().\n- With an adapter that has every needed capability, every step is performed and lacks is [].\n- A lacking structured-output fills run.lacks and every step is still performed.\n- A lacking headless raises SEWorkflowPackCheckHeadlessMissing from execute() before any step, with run.done == [].\n- The performer check still comes first: a kind with no performer raises SEWorkflowPackStepUnperformed even with an adapter.\n- The factory passes its adapter to each run it creates, and None by default.\nRun the coroutines through asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run\n\nclass WorkflowPackRun(AsyncRunnable):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger\n    async def initialize(self) -> None\n        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).\n    async def run(self) -> None      # unchanged\n    async def close(self) -> None    # unchanged\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory\n\nclass WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger\n    def create(self) -> WorkflowPackRun\n        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.\n\nBuilt on these:\n- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)\n  - needs(pack) -> List[AdapterCapability]\n  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it\n  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking\n- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).\n- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/engine/orchestrator/pack/run/test_run.py tests/engine/orchestrator/pack/run/factory/test_factory.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.exception, not written yet, which you report. The existing tests of both files are unchanged.",
    "interface": "Module hscaffold.engine.orchestrator.pack.run.run\n\nclass WorkflowPackRun(AsyncRunnable):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger\n    async def initialize(self) -> None\n        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).\n    async def run(self) -> None      # unchanged\n    async def close(self) -> None    # unchanged\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory\n\nclass WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger\n    def create(self) -> WorkflowPackRun\n        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.\n\nBuilt on these:\n- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)\n  - needs(pack) -> List[AdapterCapability]\n  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it\n  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking\n- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).\n- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Contract suite: the three shipped packs run on every adapter's stand-in",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/pack/conftest.py",
      "tests/contract/ai/pack/fake/tool.py",
      "tests/contract/ai/pack/fake/performer.py",
      "tests/contract/ai/pack/test_run.py",
      "tests/contract/ai/pack/test_lack.py"
    ],
    "brief": "Write the part of the contract suite tests/contract/ai/pack/ that runs the shipped packs default, quick and thorough on every registered AI coding tool adapter through its stand-in executable. A pack that passes on one adapter and fails on another is reported as a defect of the pack or of the adapter. A pack that needs a capability a tool lacks has the lack reported, and does not start when the lack is headless. Specifications:\n- REQ-T05-09 criteria 5 and 6, and its Tests section: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- D43, which runs the three packs on each registered adapter through its stand-in executable: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md\n- REQ-T06-15: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- UC-F5-12: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md\n- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md\n\nFiles:\n- conftest.py: fixtures that write a stand-in launcher per adapter (a .cmd launcher on Windows, as tests/contract/ai/headless/conftest.py does), the record file and the environment. Parametrise the registered adapters through hscaffold.extension.registry.registry.Registry (RegistryKind.AI_TOOL).\n- fake/tool.py: class PackStandInTool, the stand-in executable. It records each call to a JSONL file and prints a canned answer in the output format of the tool named by its environment variable, for every registered adapter that has AdapterCapability.HEADLESS. Read each adapter's output reader in src/hscaffold/extension/adapter/ai/*/output/output.py, and see tests/contract/ai/headless/stand_in_tool.py.\n- fake/performer.py: class StandInStepPerformer(StepPerformer). For a run-agent step it builds an AgentRequest (task_id the step's name, tier the step's tier or AgentTier.MID, reasoning, max_turns and tools from the step, a fixed prompt, a worktree under tmp_path, timeout_s 60) and runs it with AgentRunFactory(adapter, request).create().execute(), recording (step name, result status). Any other kind records (step name, \"done\").\n- test_run.py: class TestShippedPackRun. For each headless adapter, build WorkflowPackRunFactory(pack, performers, adapter).create() for each of the three packs read by WorkflowPackFile(), run it with asyncio.run(run.execute()), and assert two things: every step is done, and the (step, status) results are the same on every adapter. The failure message names the pack and the adapter. An adapter without headless runs nothing and has its headless lack reported. A headless adapter the stand-in cannot answer fails as a defect.\n- test_lack.py: class TestPackLack. A pack whose steps need headless, structured-output and hooks is run on each registered adapter. run.lacks lists exactly the needed capabilities missing from adapter.CAPABILITIES. A lacking headless raises SEWorkflowPackCheckHeadlessMissing with run.done == [] and no stand-in call recorded.\n\nThe parent tests/contract/ai/conftest.py parametrises any test that asks for adapter_class. Do not change it, nor tests/contract/ai/headless/. No __init__.py. No unittest.mock. Coroutines go through asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run\n\nclass WorkflowPackRun(AsyncRunnable):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger\n    async def initialize(self) -> None\n        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).\n    async def run(self) -> None      # unchanged\n    async def close(self) -> None    # unchanged\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory\n\nclass WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger\n    def create(self) -> WorkflowPackRun\n        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.\n\nBuilt on these:\n- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)\n  - needs(pack) -> List[AdapterCapability]\n  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it\n  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking\n- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).\n- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/contract/ai/pack/test_run.py tests/contract/ai/pack/test_lack.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.exception, not written yet, which you report.",
    "interface": "Module hscaffold.engine.orchestrator.pack.run.run\n\nclass WorkflowPackRun(AsyncRunnable):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger\n    async def initialize(self) -> None\n        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).\n    async def run(self) -> None      # unchanged\n    async def close(self) -> None    # unchanged\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory\n\nclass WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger\n    def create(self) -> WorkflowPackRun\n        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.\n\nBuilt on these:\n- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)\n  - needs(pack) -> List[AdapterCapability]\n  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it\n  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking\n- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).\n- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Contract suite: the check of the shipped packs and the neutral agent pack of every adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/pack/test_check.py",
      "tests/contract/ai/pack/test_rendering.py"
    ],
    "brief": "Write the part of the contract suite tests/contract/ai/pack/ that runs the neutrality check. Specifications:\n- REQ-T05-09 criteria 1, 2 and 3, and its Tests section: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md\n- I-T05-01, where files() renders the agents' files: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md\n- UC-F3-08: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md\n\nThere are two test files:\n- test_check.py, class TestShippedPackCheck. WorkflowPackCheck().check_all() passes on the shipped packs and returns [\"default\", \"quick\", \"thorough\"]. A pack written to a tmp folder with a model name (opus), a provider name (openai) or a tool's own name (codex) on one step line is refused by WorkflowPackCheck(WorkflowPackFile(folder, version=\"0.1.0\")).check(name) with SEWorkflowPackCheckNotNeutral. The message gives the pack, the line and the word.\n- test_rendering.py, class TestAgentPackRendering. The agent pack is the agents' files (FileKind.AGENT) that each registered adapter renders through files(). Render them at each scope the adapter declares. ScopeRender of hscaffold.module.lifecycle.upgrade.render.render does this with a harness.yaml naming the adapter's ID, as tests/contract/ai/common/test_upgrade.py does. Then take the neutral text of each rendering: the Markdown body after the --- front matter, or for TOML the developer_instructions value. The front matter's model and tools are the adapter's own mapping of the tiers and generic tools, and are no neutral text. Assert two things:\n  - WorkflowPackCheck().findings(path, neutral_text) == [] for each rendering.\n  - The neutral text holds no tool's own tool name. Those names are the values of AiToolAdapter.TOOL_NAMES of every registered adapter, matched whole-word and case-sensitively, leaving out any equal case-insensitively to a generic AgentTool value (read, search, edit, write, shell).\n  The failure message names the adapter, the file and the word. Parametrise over the registered adapters (hscaffold.extension.registry.registry.Registry, RegistryKind.AI_TOOL), and skip an adapter that renders no agent file, giving the reason.\n\nDo not change tests/contract/ai/conftest.py. No __init__.py. No mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.check\n\nclass WorkflowPackCheck:\n    \"\"\"The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09).\"\"\"\n    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None\n        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None\n        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None\n        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None\n        attributes: self.packs, self.manifests, self.catalogs, self.logger\n\n    def words(self) -> List[str]\n        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.\n        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.\n    def findings(self, name: str, text: str) -> List[PackWordFinding]\n        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=<1-based line>, word=<the word, lower case>). [] for a neutral text.\n        Raises SEWorkflowPackUnreadable as words() does.\n    def ensure_text(self, name: str, text: str) -> None\n        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f\"Workflow pack {name} names {word} on line {line}.\" and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.\n    def text_of(self, name: str) -> str\n        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(<the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).\n        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.\n    def check(self, name: str) -> WorkflowPack\n        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.\n        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.\n    def check_all(self) -> List[str]\n        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.\n\nModel hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/contract/ai/pack/test_check.py tests/contract/ai/pack/test_rendering.py` collects. The only error allowed is the import of hscaffold.engine.orchestrator.pack.check.check or of its model and errors, not written yet, which you report.",
    "interface": "Module hscaffold.engine.orchestrator.pack.check.check\n\nclass WorkflowPackCheck:\n    \"\"\"The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09).\"\"\"\n    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None\n        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None\n        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None\n        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None\n        attributes: self.packs, self.manifests, self.catalogs, self.logger\n\n    def words(self) -> List[str]\n        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.\n        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.\n    def findings(self, name: str, text: str) -> List[PackWordFinding]\n        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=<1-based line>, word=<the word, lower case>). [] for a neutral text.\n        Raises SEWorkflowPackUnreadable as words() does.\n    def ensure_text(self, name: str, text: str) -> None\n        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f\"Workflow pack {name} names {word} on line {line}.\" and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.\n    def text_of(self, name: str) -> str\n        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(<the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).\n        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.\n    def check(self, name: str) -> WorkflowPack\n        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.\n        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.\n    def check_all(self) -> List[str]\n        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.\n\nModel hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "The model PackWordFinding and its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/pack/finding/__init__.py",
      "src/hscaffold/model/engine/orchestrator/pack/finding/finding.py",
      "src/hscaffold/model/engine/orchestrator/pack/finding/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py"
    ],
    "brief": "Create the Pydantic model of one word of a provider, an AI coding tool or a model found in a pack, with its exceptions. A refusal names the pack, the line and the word (BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md; REQ-T05-09, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md). Follow the Models rules (D37) of AGENT.md and docs/specs/03-technical/repository-layout.md. The model imports only hscaffold.model and hscaffold.core.exception, never logs, and has no @classmethod. Every field has a Field(description=...) and a validate_<field> validator (mode=\"before\") that raises its own exception. The exceptions are grouped in pack_word_finding_exceptions.py, base class first, and re-exported by exception/__init__.py in a sorted __all__. Use Google docstrings with Attributes listing every field and constant. Model it on src/hscaffold/model/engine/orchestrator/pack/step/step.py and its exception/ package. Make the tests of K01 pass without changing them.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.engine.orchestrator.pack.finding.finding\n\nclass PackWordFinding(BaseModel):\n    \"\"\"A word of a provider, an AI coding tool or a model found in a pack (BR-F5-13).\"\"\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    LINE_MIN: ClassVar[int] = 1\n    pack: str = Field(description=\"The name of the pack the word is in.\")      # required, no default\n    line: int = Field(description=\"The line the word is on, counted from 1.\")  # required, no default\n    word: str = Field(description=\"The word found, in lower case.\")           # required, no default\n\n    @field_validator(\"pack\", mode=\"before\") def validate_pack(cls, value: JsonValue) -> str\n        stripped; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidPack\n    @field_validator(\"line\", mode=\"before\") def validate_line(cls, value: JsonValue) -> int\n        an int >= LINE_MIN; bool, None, a non-int or a smaller int -> raises SEPackWordFindingInvalidLine\n    @field_validator(\"word\", mode=\"before\") def validate_word(cls, value: JsonValue) -> str\n        stripped and lowered; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidWord\n\nAn unknown key raises pydantic.ValidationError (extra=\"forbid\"). model_dump() round-trips through model_validate().\n\nPackage hscaffold.model.engine.orchestrator.pack.finding.exception: its __init__.py re-exports, in a sorted __all__, the classes of pack_word_finding_exceptions.py:\n    class SEInvalidPackWordFindingException(SEInvalidModelException)   # from hscaffold.core.exception\n    class SEPackWordFindingInvalidLine(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidPack(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidWord(SEInvalidPackWordFindingException)\nEach one is built as (cause: str, action: str), like every SEInvalidModelException subclass: f\"Invalid <field>: {value!r}.\" then \"Must be ...\".",
    "done_when": "These all pass:\n- `uv run pytest tests/model/engine/orchestrator/pack/finding -n 2`\n- `uv run pytest tests/convention -n 2`\n- `uv run ruff check src/hscaffold/model/engine/orchestrator/pack/finding`\n- `uv run mypy src/hscaffold`",
    "interface": "Module hscaffold.model.engine.orchestrator.pack.finding.finding\n\nclass PackWordFinding(BaseModel):\n    \"\"\"A word of a provider, an AI coding tool or a model found in a pack (BR-F5-13).\"\"\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    LINE_MIN: ClassVar[int] = 1\n    pack: str = Field(description=\"The name of the pack the word is in.\")      # required, no default\n    line: int = Field(description=\"The line the word is on, counted from 1.\")  # required, no default\n    word: str = Field(description=\"The word found, in lower case.\")           # required, no default\n\n    @field_validator(\"pack\", mode=\"before\") def validate_pack(cls, value: JsonValue) -> str\n        stripped; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidPack\n    @field_validator(\"line\", mode=\"before\") def validate_line(cls, value: JsonValue) -> int\n        an int >= LINE_MIN; bool, None, a non-int or a smaller int -> raises SEPackWordFindingInvalidLine\n    @field_validator(\"word\", mode=\"before\") def validate_word(cls, value: JsonValue) -> str\n        stripped and lowered; a non-string or an empty string after strip, None included -> raises SEPackWordFindingInvalidWord\n\nAn unknown key raises pydantic.ValidationError (extra=\"forbid\"). model_dump() round-trips through model_validate().\n\nPackage hscaffold.model.engine.orchestrator.pack.finding.exception: its __init__.py re-exports, in a sorted __all__, the classes of pack_word_finding_exceptions.py:\n    class SEInvalidPackWordFindingException(SEInvalidModelException)   # from hscaffold.core.exception\n    class SEPackWordFindingInvalidLine(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidPack(SEInvalidPackWordFindingException)\n    class SEPackWordFindingInvalidWord(SEInvalidPackWordFindingException)\nEach one is built as (cause: str, action: str), like every SEInvalidModelException subclass: f\"Invalid <field>: {value!r}.\" then \"Must be ...\".",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The error family of the pack checks",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/check/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/check/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py"
    ],
    "brief": "Create the package src/hscaffold/engine/orchestrator/pack/check/ (an empty __init__.py) and its error family in check/exception/. One error refuses a pack that names a provider, a tool or a model (BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md). The other refuses a pack that needs a headless mode its tool lacks (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md; REQ-T05-09, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md). The family lives in its own file and never in src/hscaffold/engine/orchestrator/pack/exception/: the existing test of that package counts its seven errors and must pass unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md; NFR-MAINT-10). Follow the Exceptions rules of AGENT.md: one family per file, base first then sorted by name, and a one-line docstring of the form 'Raised when ...'. The exception/__init__.py has no group comments. Model it on src/hscaffold/engine/orchestrator/pack/exception/. Make the tests of K02 pass without changing them.\n\nInterface (the tests and the code meet on it): Package hscaffold.engine.orchestrator.pack.check.exception: its __init__.py re-exports, in the sorted __all__ [\"SEWorkflowPackCheckError\", \"SEWorkflowPackCheckHeadlessMissing\", \"SEWorkflowPackCheckNotNeutral\"], the classes of workflow_pack_check_errors.py:\n\nclass SEWorkflowPackCheckError(SEWorkflowPackError)   # SEWorkflowPackError from hscaffold.engine.orchestrator.pack.exception\n    \"\"\"Base class for every error raised while checking a workflow pack.\"\"\"\nclass SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack needs a headless mode that its AI coding tool lacks.\"\"\"\nclass SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack names a provider, an AI coding tool or a model.\"\"\"\n\nEach one is built as error_class(cause: str, action: str) and exposes .cause, .action and .exit_code == ExitCode.FAILURE (hscaffold.core.exception.enums), inherited from SEError. The base class comes first in the file, then the others sorted by name.",
    "done_when": "These all pass:\n- `uv run pytest tests/engine/orchestrator/pack/check/exception tests/engine/orchestrator/pack/exception -n 2`\n- `uv run pytest tests/convention -n 2`\n- `uv run ruff check src/hscaffold/engine/orchestrator/pack/check`\n- `uv run mypy src/hscaffold`",
    "interface": "Package hscaffold.engine.orchestrator.pack.check.exception: its __init__.py re-exports, in the sorted __all__ [\"SEWorkflowPackCheckError\", \"SEWorkflowPackCheckHeadlessMissing\", \"SEWorkflowPackCheckNotNeutral\"], the classes of workflow_pack_check_errors.py:\n\nclass SEWorkflowPackCheckError(SEWorkflowPackError)   # SEWorkflowPackError from hscaffold.engine.orchestrator.pack.exception\n    \"\"\"Base class for every error raised while checking a workflow pack.\"\"\"\nclass SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack needs a headless mode that its AI coding tool lacks.\"\"\"\nclass SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError)\n    \"\"\"Raised when a pack names a provider, an AI coding tool or a model.\"\"\"\n\nEach one is built as error_class(cause: str, action: str) and exposes .cause, .action and .exit_code == ExitCode.FAILURE (hscaffold.core.exception.enums), inherited from SEError. The base class comes first in the file, then the others sorted by name.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "WorkflowPackCheck: refuse a pack that names a provider, a tool or a model",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K07",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/check/check.py"
    ],
    "brief": "Implement WorkflowPackCheck in src/hscaffold/engine/orchestrator/pack/check/check.py. It is the check that `hscaffold workflow check` (T5.19) will call. It refuses a workflow pack or an agent pack that names a provider, an AI coding tool or a model, and gives the pack, the line and the word. Specifications:\n- REQ-T05-09: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md\n- UC-F3-08: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md\n- UC-F5-12: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md\n- REQ-T05-10: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md\n- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nReuse these and invent no second rule:\n- the vendor-words of app.yaml, through PackManifestFile.words();\n- the whole-word, case-insensitive matching of PackManifestFile.ensure_neutral (src/hscaffold/extension/registry/source/manifest/manifest.py);\n- the provider catalogues, through ProviderCatalogFile;\n- WorkflowPackFile for reading packs.\nDo not change those classes, nor WorkflowPackFile, nor the shipped packs of app.yaml.\n\nThe engine layer may import extension, core and model (D54, docs/specs/03-technical/repository-layout.md). Follow AGENT.md:\n- one class, banners, docstrings with Raises;\n- a lazy log at each level that applies, and ERROR just before each raise;\n- no content of a pack is logged, only names, lines and type names;\n- messages one sentence per line;\n- open files with encoding=\"utf-8\".\n\nMake the tests of K03 and K07 pass without changing them.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.check\n\nclass WorkflowPackCheck:\n    \"\"\"The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09).\"\"\"\n    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None\n        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None\n        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None\n        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None\n        attributes: self.packs, self.manifests, self.catalogs, self.logger\n\n    def words(self) -> List[str]\n        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.\n        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.\n    def findings(self, name: str, text: str) -> List[PackWordFinding]\n        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=<1-based line>, word=<the word, lower case>). [] for a neutral text.\n        Raises SEWorkflowPackUnreadable as words() does.\n    def ensure_text(self, name: str, text: str) -> None\n        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f\"Workflow pack {name} names {word} on line {line}.\" and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.\n    def text_of(self, name: str) -> str\n        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(<the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).\n        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.\n    def check(self, name: str) -> WorkflowPack\n        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.\n        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.\n    def check_all(self) -> List[str]\n        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.\n\nModel hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "done_when": "These all pass:\n- `uv run pytest tests/engine/orchestrator/pack/check/test_check.py tests/contract/ai/pack/test_check.py tests/contract/ai/pack/test_rendering.py tests/engine/orchestrator/pack -n 2`\n- `uv run pytest tests/convention -n 2`\n- `uv run ruff check src/hscaffold/engine/orchestrator/pack/check`\n- `uv run mypy src/hscaffold`",
    "interface": "Module hscaffold.engine.orchestrator.pack.check.check\n\nclass WorkflowPackCheck:\n    \"\"\"The check that a workflow pack or an agent pack names no provider, AI coding tool or model (BR-F5-13, REQ-T05-09).\"\"\"\n    NOT_NEUTRAL_ACTION: ClassVar[str]   # the action of the refusal: name a tier, a reasoning level or a generic tool instead\n    def __init__(self, packs: Optional[WorkflowPackFile] = None, manifests: Optional[PackManifestFile] = None, catalogs: Optional[ProviderCatalogFile] = None, logger: Optional[Logger] = None) -> None\n        packs: hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile, WorkflowPackFile() (the shipped packs of app.yaml) when None\n        manifests: hscaffold.extension.registry.source.manifest.manifest.PackManifestFile, PackManifestFile() when None\n        catalogs: hscaffold.extension.catalog.provider.provider.ProviderCatalogFile, ProviderCatalogFile() when None\n        attributes: self.packs, self.manifests, self.catalogs, self.logger\n\n    def words(self) -> List[str]\n        The words a pack may not hold: manifests.words() (section vendor-words of app.yaml), every id of catalogs.providers(), and, for each provider, the name of every entry of catalogs.read(provider).models and every value of its tiers. Lower case, each once, sorted.\n        Raises SEWorkflowPackUnreadable (hscaffold.engine.orchestrator.pack.exception) when the vendor catalogue (SEPackSourceReadError) or a provider catalogue (the SECatalog errors ProviderCatalogFile.read raises) cannot be read.\n    def findings(self, name: str, text: str) -> List[PackWordFinding]\n        Every occurrence of a word of words() in text, matched whole-word and case-insensitively, bounded by characters that are no letter and no digit (as PackManifestFile.ensure_neutral matches), the longest word first at one position. Sorted by line, then by column. Each is PackWordFinding(pack=name, line=<1-based line>, word=<the word, lower case>). [] for a neutral text.\n        Raises SEWorkflowPackUnreadable as words() does.\n    def ensure_text(self, name: str, text: str) -> None\n        Raises SEWorkflowPackCheckNotNeutral at the first finding, logged at ERROR first, with cause f\"Workflow pack {name} names {word} on line {line}.\" and action NOT_NEUTRAL_ACTION. Raises SEWorkflowPackUnreadable as words() does.\n    def text_of(self, name: str) -> str\n        For packs with a folder: the UTF-8 text of packs.path(name). For the shipped packs (folder None): yaml.safe_dump(<the entry name of section WorkflowPackFile.SECTION of app.yaml>, sort_keys=False, allow_unicode=True).\n        Raises SEWorkflowPackMissing when there is no such file or entry, and SEWorkflowPackUnreadable when it cannot be read.\n    def check(self, name: str) -> WorkflowPack\n        packs.read(name), then ensure_text(name, text_of(name)). Returns the read pack.\n        Raises every error of WorkflowPackFile.read (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded) and SEWorkflowPackCheckNotNeutral.\n    def check_all(self) -> List[str]\n        check() for every name of packs.names(), in order, stopping at the first refusal. Returns the names checked.\n\nModel hscaffold.model.engine.orchestrator.pack.finding.finding.PackWordFinding(BaseModel, frozen, extra forbid): pack: str, line: int (>= LINE_MIN = 1), word: str (lower case).\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError) and SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "PackCapabilityCheck: the lacks a pack meets on a tool",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/check/capability/__init__.py",
      "src/hscaffold/engine/orchestrator/pack/check/capability/capability.py"
    ],
    "brief": "Implement PackCapabilityCheck in src/hscaffold/engine/orchestrator/pack/check/capability/capability.py, with an empty __init__.py. It lists the capabilities (headless, structured-output, hooks...) that a pack's steps need and an AI coding tool lacks. Each one is reported as a Lack, the adapter's own when it lists one. A lacking headless is refused so that the run does not start. Specifications:\n- REQ-T05-09 criterion 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- REQ-T05-07, where a lack is degraded and reported, never silently dropped: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nThe shipped packs list no capability, so they meet no lack. Do not change AiToolAdapter or any adapter. Follow AGENT.md:\n- WARNING for each lack, ERROR just before the raise;\n- lazy logs;\n- the message one sentence per line;\n- data in ClassVars;\n- match on enums where you branch.\n\nMake the tests of K04 pass without changing them.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.check.capability.capability\n\nclass PackCapabilityCheck:\n    \"\"\"The lacks a workflow pack meets on one AI coding tool (REQ-T05-07, REQ-T05-09).\"\"\"\n    REPLACEMENT: ClassVar[str]   # the replacement of a lack the adapter does not list itself\n    MESSAGE: ClassVar[str] = \"{name} lacks {capability}, which the workflow pack {pack} needs.\"\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        adapter: hscaffold.extension.adapter.ai.tool.AiToolAdapter; attributes self.adapter, self.logger\n    def needs(self, pack: WorkflowPack) -> List[AdapterCapability]\n        The capabilities the steps of pack list (WorkflowStep.capabilities), each once, in order of first appearance. [] for the shipped packs.\n    def lacks(self, pack: WorkflowPack) -> List[Lack]\n        One Lack per capability of needs(pack) that is not in adapter.CAPABILITIES, in the order of needs(). It is the Lack of adapter.lacks() with that capability when there is one, else Lack(capability=capability, replacement=REPLACEMENT, message=MESSAGE.format(name=adapter.DISPLAY_NAME, capability=capability.value, pack=pack.name)). Each is logged at WARNING. [] when nothing is missing.\n    def ensure_startable(self, pack: WorkflowPack) -> List[Lack]\n        Returns lacks(pack). Raises SEWorkflowPackCheckHeadlessMissing, logged at ERROR first, when AdapterCapability.HEADLESS is among them, its cause naming adapter.DISPLAY_NAME and pack.name.\n\nTypes: WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; AdapterCapability from hscaffold.model.extension.adapter.ai.enums (HEADLESS = \"headless\", STRUCTURED_OUTPUT = \"structured-output\", HOOKS = \"hooks\"); Lack(capability, replacement, message) from hscaffold.model.extension.adapter.ai.lack.lack.\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError) and SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "done_when": "These all pass:\n- `uv run pytest tests/engine/orchestrator/pack/check/capability -n 2`\n- `uv run pytest tests/convention -n 2`\n- `uv run ruff check src/hscaffold/engine/orchestrator/pack/check/capability`\n- `uv run mypy src/hscaffold`",
    "interface": "Module hscaffold.engine.orchestrator.pack.check.capability.capability\n\nclass PackCapabilityCheck:\n    \"\"\"The lacks a workflow pack meets on one AI coding tool (REQ-T05-07, REQ-T05-09).\"\"\"\n    REPLACEMENT: ClassVar[str]   # the replacement of a lack the adapter does not list itself\n    MESSAGE: ClassVar[str] = \"{name} lacks {capability}, which the workflow pack {pack} needs.\"\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        adapter: hscaffold.extension.adapter.ai.tool.AiToolAdapter; attributes self.adapter, self.logger\n    def needs(self, pack: WorkflowPack) -> List[AdapterCapability]\n        The capabilities the steps of pack list (WorkflowStep.capabilities), each once, in order of first appearance. [] for the shipped packs.\n    def lacks(self, pack: WorkflowPack) -> List[Lack]\n        One Lack per capability of needs(pack) that is not in adapter.CAPABILITIES, in the order of needs(). It is the Lack of adapter.lacks() with that capability when there is one, else Lack(capability=capability, replacement=REPLACEMENT, message=MESSAGE.format(name=adapter.DISPLAY_NAME, capability=capability.value, pack=pack.name)). Each is logged at WARNING. [] when nothing is missing.\n    def ensure_startable(self, pack: WorkflowPack) -> List[Lack]\n        Returns lacks(pack). Raises SEWorkflowPackCheckHeadlessMissing, logged at ERROR first, when AdapterCapability.HEADLESS is among them, its cause naming adapter.DISPLAY_NAME and pack.name.\n\nTypes: WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; AdapterCapability from hscaffold.model.extension.adapter.ai.enums (HEADLESS = \"headless\", STRUCTURED_OUTPUT = \"structured-output\", HOOKS = \"hooks\"); Lack(capability, replacement, message) from hscaffold.model.extension.adapter.ai.lack.lack.\nErrors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing(SEWorkflowPackCheckError) and SEWorkflowPackCheckNotNeutral(SEWorkflowPackCheckError), each built as (cause: str, action: str).",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "A pack run reports the lacks of its tool, and stops without headless",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06",
      "K11"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/pack/run/run.py",
      "src/hscaffold/engine/orchestrator/pack/run/factory/factory.py"
    ],
    "brief": "Give WorkflowPackRun and WorkflowPackRunFactory an optional adapter of the AI coding tool the pack runs on. With an adapter, initialize() reports the lacks the pack meets through PackCapabilityCheck and refuses to start when headless is lacking. Specifications:\n- REQ-T05-09 criteria 5 and 6: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md\n\nThe adapter defaults to None, and a run with no adapter behaves exactly as today (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md; NFR-MAINT-10). The parameter goes before logger, so existing calls keep working. The factory is the only place that builds the run (runnable-factory rule). Do not pass a logger when creating PackCapabilityCheck (logger-not-passed). Update the docstrings: Attributes, Args and Raises. Make the tests of K05 and the contract suite of K06 pass without changing them, and keep every existing test of tests/engine/orchestrator/pack unchanged and passing. If the contract suite finds an adapter on which a shipped pack fails, do not change the adapter, which belongs to no task of this ticket. Report it in blocked_by as a defect of that adapter (TKT-19).\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.orchestrator.pack.run.run\n\nclass WorkflowPackRun(AsyncRunnable):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger\n    async def initialize(self) -> None\n        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).\n    async def run(self) -> None      # unchanged\n    async def close(self) -> None    # unchanged\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory\n\nclass WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger\n    def create(self) -> WorkflowPackRun\n        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.\n\nBuilt on these:\n- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)\n  - needs(pack) -> List[AdapterCapability]\n  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it\n  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking\n- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).\n- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.",
    "done_when": "These all pass:\n- `uv run pytest tests/engine/orchestrator/pack tests/contract/ai/pack -n 2`\n- `uv run pytest tests/convention -n 2`\n- `uv run ruff check src/hscaffold/engine/orchestrator/pack/run`\n- `uv run mypy src/hscaffold`",
    "interface": "Module hscaffold.engine.orchestrator.pack.run.run\n\nclass WorkflowPackRun(AsyncRunnable):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers (a dict copy), adapter: Optional[AiToolAdapter], lacks: List[Lack] ([] until initialize()), done: List[str], logger\n    async def initialize(self) -> None\n        First, unchanged: raises SEWorkflowPackStepUnperformed for a kind of the pack with no performer. Then, only when adapter is not None: self.lacks = PackCapabilityCheck(self.adapter).ensure_startable(self.pack), which raises SEWorkflowPackCheckHeadlessMissing before any step is performed. With adapter None there is no capability check and lacks stays [], as today (D47).\n    async def run(self) -> None      # unchanged\n    async def close(self) -> None    # unchanged\n\nModule hscaffold.engine.orchestrator.pack.run.factory.factory\n\nclass WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun]):\n    def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n        attributes: pack, performers, adapter: Optional[AiToolAdapter], logger\n    def create(self) -> WorkflowPackRun\n        A new WorkflowPackRun(self.pack, self.performers, self.adapter), not initialised.\n\nBuilt on these:\n- hscaffold.engine.orchestrator.pack.check.capability.capability.PackCapabilityCheck(adapter: AiToolAdapter, logger: Optional[Logger] = None)\n  - needs(pack) -> List[AdapterCapability]\n  - lacks(pack) -> List[Lack]: one per needed capability not in adapter.CAPABILITIES, the adapter's own Lack when adapter.lacks() lists it\n  - ensure_startable(pack) -> List[Lack]: raises SEWorkflowPackCheckHeadlessMissing when headless is lacking\n- Errors from package hscaffold.engine.orchestrator.pack.check.exception: SEWorkflowPackCheckError(SEWorkflowPackError), SEWorkflowPackCheckHeadlessMissing and SEWorkflowPackCheckNotNeutral, each built as (cause: str, action: str).\n- AiToolAdapter from hscaffold.extension.adapter.ai.tool; Lack from hscaffold.model.extension.adapter.ai.lack.lack; WorkflowPack from hscaffold.model.engine.orchestrator.pack.pack; StepKind from hscaffold.model.engine.orchestrator.pack.enums; StepPerformer from hscaffold.engine.orchestrator.pack.kind.performer.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "READMEs of the orchestrator engine and of the pack models",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/model/engine/orchestrator/pack/README.md"
    ],
    "brief": "Update two READMEs for the code of T5.17 (TKT-29, the readme skill in .claude/skills/readme/).\n\nIn src/hscaffold/engine/orchestrator/README.md, describe the new pack/check/ folder:\n- WorkflowPackCheck: what it refuses (a provider, an AI coding tool or a model), the words it reads (the vendor-words of app.yaml and the provider catalogues), the whole-word, case-insensitive matching, and the refusal naming the pack, the line and the word.\n- PackCapabilityCheck: the lacks a pack's steps meet on a tool, and the refusal of a lacking headless.\n- The optional adapter of WorkflowPackRun and WorkflowPackRunFactory, and that a run without one behaves as before.\n- The error family SEWorkflowPackCheckError.\nUpdate the prose of how it works, the Mermaid diagram, the structure tree and the related links.\n\nIn src/hscaffold/model/engine/orchestrator/pack/README.md, add the model PackWordFinding (finding/) and its exceptions.\n\nLink the specifications by their IDs as relative paths:\n- REQ-T05-09: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md\n- D47: docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md\n\nSay that `hscaffold workflow check` will call the check once T5.19 builds it. Do not touch any .graphify/ folder, the container READMEs (src/hscaffold/engine/README.md, src/hscaffold/model/engine/orchestrator/README.md, src/hscaffold/model/README.md) or docs/specs/. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/orchestrator/pack` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "READMEs of the contract suite and of the tests",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07",
      "K10",
      "K12"
    ],
    "files": [
      "tests/contract/README.md",
      "tests/README.md"
    ],
    "brief": "Update two READMEs for the new contract suite tests/contract/ai/pack/ of T5.17 (TKT-29, the readme skill in .claude/skills/readme/).\n\nIn tests/contract/README.md, add the suite to the status note, the how-it-works prose, the Mermaid diagram, the structure tree, the usage and the testing sections:\n- test_check.py: the shipped packs pass WorkflowPackCheck, and a pack naming a model, a provider or a tool is refused with the pack, the line and the word.\n- test_rendering.py: the agent pack is rendered for every registered adapter through files(), and its neutral text holds no tool's own name, the generic tools read, search, edit, write and shell being the only ones used.\n- test_run.py: default, quick and thorough run on every headless adapter's stand-in (fake/tool.py, fake/performer.py) with the same task results.\n- test_lack.py: a lack is reported, and a lacking headless does not start.\n\nIn tests/README.md, update the line and the table entries that describe contract/ so they mention the pack suite.\n\nLink the specifications by their IDs as relative paths:\n- REQ-T05-09: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md\n- D43: docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md\n- BR-F5-13: docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n\nDo not touch any .graphify/ folder or docs/specs/. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/contract` and `python3 .claude/scripts/docs/readmes.py check --folder tests` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
