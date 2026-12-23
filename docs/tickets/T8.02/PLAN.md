# 🎫 T8.02: Personas from the specifications

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F8-01](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)
- [📏 BR-F8-01 The fleet never sees the code](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-03 Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📜 D14 The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T8.02 adds `hscaffold qa personas [--dry-run]`. It starts one read-only agent through the AI coding tool adapter. The agent runs on an exported copy of the specifications and returns E-F8-01 persona records as YAML. The engine validates each record against the IDs of the specifications, using T8.01's FleetContract and QaPersona. It keeps ids stable, writes `qa/personas/<id>.yaml` and `index.yaml` (the specification checksum and the persona ids), and prints a plain table. The work is split into small single-class pieces:
- the inventory model, in `model/module/qa/persona/inventory/`
- an error family of its own, in `module/qa/persona/exception/`
- `SpecBundle`: the specification IDs, the checksum and the export
- `PersonaStore`: reading and writing the records and the index
- `PersonaRoster`: validation, id keeping, added and retired personas
- `PersonaTable`: the printed table
- `PersonaAgent`: the headless run, the one retry, `agent-output-invalid` and logging the denied reads
- `PersonaFlow`: puts the pieces together
- the `qa` command group, with its `personas` command, registered in `hscaffold.py`

All ten test-writer tasks run first, in wave 1: the model, the errors, the bundle, the store, the roster, the table, a stand-in adapter that runs as a real child process, and the tests of the agent, the flow and the command, which import that stand-in by its pinned path and only need it once they run. The implementers of the agent and the flow also depend on the stand-in task. Each implementer task depends on its tests. A doc-writer task last updates the READMEs and graphs of `module/qa`, `model/module/qa` and `command`. One file lock cannot be avoided: registering the command needs `src/hscaffold/command/hscaffold.py`, which T7.01 holds, and the `src/hscaffold/command/README.md` that T3.37 and T7.01 hold. So this ticket starts once both merge.

## 🧐 Assumptions

- The roadmap row names the use case UC-F8-01 and the entity E-F8-01; the business rules cited are those the use case lists, as the row names none.
- The command name `hscaffold qa personas`, `--dry-run`, `qa.personas-dir` (default `qa/personas`), `index.yaml`, the indirect personas played by a stand-in and the `agent-output-invalid` report are "(Proposed)" in the pages and are not fixed by this ticket. The stand-in play of indirect personas is not run here.
- The model of E-F8-01 is T8.01's; this ticket uses it and does not redefine it.
- A tool with no headless mode (Cursor, Q9 open) stops the command with the degradation reported, the most conservative option.
- Platforms is linked as a budget because the use case states plain YAML identical on the three systems; no other measure is given.
- The roadmap row names the use case UC-F8-01 and the entity E-F8-01; the business rules cited are those the use case lists, as the row names none.
- The command name `hscaffold qa personas`, `--dry-run`, `qa.personas-dir` (default `qa/personas`), `index.yaml`, the indirect personas played by a stand-in and the `agent-output-invalid` report are "(Proposed)" in the pages and are not fixed by this ticket. The stand-in play of indirect personas is not run here.
- The model of E-F8-01 is T8.01's; this ticket uses it and does not redefine it.
- A tool with no headless mode (Cursor, Q9 open) stops the command with the degradation reported, the most conservative option.
- Platforms is linked as a budget because the use case states plain YAML identical on the three systems; no other measure is given.
- Registering the command needs src/hscaffold/command/hscaffold.py, which the open ticket T7.01 holds. It also needs src/hscaffold/command/README.md and its .graphify/, which T3.37 and T7.01 hold. No other path makes `hscaffold qa personas` exist, so the ticket starts once T7.01 and T3.37 have merged (TKT-16). Both are in their last rounds.
- The `qa` command group is created by this ticket in src/hscaffold/command/qa/qa.py (QaCommand), with `personas` as its first sub-command. The roadmap names only command/qa/personas.py, but a group is needed. The sibling tickets T8.04 (`qa doctor`) and T8.07 (`qa replay`) add their commands to it.
- The specifications folder is `docs/specs` (SpecFlow.DEFAULT_FOLDER), and the personas folder is `qa/personas`, the Proposed default of `qa.personas-dir`. No `qa` configuration section and no `specs.root` key are added: both keys are Proposed, and the config model (model/core/config/harness/config/config.py) is held by T3.37.
- The adapter's AgentOutput carries no permission denials. BR-F8-01 and AC6 are therefore met as follows: the agent runs on an export of the specification files alone, in a temporary folder outside the project, with the read and search tools only. Each read the tool reports as denied, in the answer's `denied` list, is logged at WARNING with its path. Container isolation is T8.04's isolated runner.
- Byte-identical files on a second run with unchanged specifications (AC5) come from the specification bundle checksum in index.yaml. When it matches and records exist, no agent is started and nothing is written. When writing, the serialisation is deterministic, and a file whose bytes are unchanged is not rewritten.
- index.yaml holds a new model, PersonaInventory, with `checksum` (SHA-256 of the specification files, line ends normalised) and `personas` (the sorted ids). The specifications only say it is the inventory with the specification bundle checksum (Proposed). The model is placed in model/module/qa/persona/inventory/ (D37).
- On a later run, an id is kept by matching the spec-name (case-folded), else the id. New personas are written as draft, whatever the agent says. A previously approved persona stays approved. A persona no longer drawn is kept with status retired, so its id is never reused (E-F8-01 lifecycle, Proposed).
- When some records are refused, the valid ones are still written. Each refusal is printed, naming the persona and the ID, and the command exits with ExitCode.FAILURE (1), as the UC's failure postcondition requires.
- The agent answers with one YAML mapping (`personas`, `denied`) in its text output. An answer that is not that shape counts as invalid YAML: it is retried once with the parse error, then reported as `agent-output-invalid` (SEPersonaOutputInvalid), and the previous records are kept.
- A tool with no headless mode (Cursor, Q9) stops the command with the engine's SEAgentUnavailable, reported as it is. This is the conservative option TICKET.md records. When harness.yaml lists no AI tool, SEPersonaToolMissing is raised.
- The persona errors are a family of their own, in module/qa/persona/exception/persona_errors.py, deriving from SEQaError. qa_errors.py is not changed, so the sibling tickets T8.03 and T8.04 can extend it without sharing a file with this one.
- The prompt is a ClassVar of PersonaAgent, as HeadlessProposalAgent's is, rather than a template under conf/templates/, which would change conf/ and its README.
- The relayed message 'Yes, claim and plan all 15' is addressed to the coordinator, not to this planner (TKT-19). This plan does nothing for it beyond planning T8.02.
- The tests of the agent, the flow and the command (K08, K09, K10) are in wave 1 with the stand-in adapter (K04), as test-writers must be (TKT-4). They import the stand-in by its pinned path, `tests.module.qa.persona.fake.adapter.StandInPersonaAdapter`, so they can be written before it lands. The implementers that run them (K17, K18, and K19 through K18) depend on K04.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 10 |
| 2 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 3 | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | 5 of 5 |
| 4 | [K18](#k18) | 1 of 1 |
| 5 | [K19](#k19) | 1 of 1 |
| 6 | [K20](#k20) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the PersonaInventory model (index.yaml) | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Tests of the persona error family | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Tests of SpecBundle: specification IDs, checksum and export | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K04](#k04) Stand-in AI tool adapter for the persona tests | 🧪 test-writer | none | [K17](#k17), [K18](#k18) |
| 1 | [K05](#k05) Tests of PersonaStore: records, index and byte-identical writes | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of PersonaRoster: validation, refusals, stable ids, added and retired | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of PersonaTable: the plain inventory table | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests of PersonaAgent: read-only headless run, retry, agent-output-invalid, denied reads | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K09](#k09) Tests of PersonaFlow: the whole of UC-F8-01 on a sample project | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K10](#k10) Tests of the qa command group and hscaffold qa personas | 🧪 test-writer | none | [K19](#k19) |
| 2 | [K11](#k11) PersonaInventory model and its exceptions | 🐍 implementer | [K01](#k01) | [K14](#k14), [K18](#k18), [K20](#k20) |
| 2 | [K12](#k12) The persona package and its error family | 🐍 implementer | [K02](#k02) | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K20](#k20) |
| 3 | [K13](#k13) SpecBundle: specification IDs, checksum and the export the agent reads | 🐍 implementer | [K03](#k03), [K12](#k12) | [K18](#k18), [K20](#k20) |
| 3 | [K14](#k14) PersonaStore: read and write the records and index.yaml | 🐍 implementer | [K05](#k05), [K11](#k11), [K12](#k12) | [K18](#k18), [K20](#k20) |
| 3 | [K15](#k15) PersonaRoster: validate against the specification IDs and keep ids stable | 🐍 implementer | [K06](#k06), [K12](#k12) | [K18](#k18), [K20](#k20) |
| 3 | [K16](#k16) PersonaTable: the plain table of personas and specification counts | 🐍 implementer | [K07](#k07), [K12](#k12) | [K18](#k18), [K20](#k20) |
| 3 | [K17](#k17) PersonaAgent: the read-only headless agent, its retry and its denied reads | 🐍 implementer | [K04](#k04), [K08](#k08), [K12](#k12) | [K18](#k18), [K20](#k20) |
| 4 | [K18](#k18) PersonaFlow: draw, validate, write and print the personas | 🐍 implementer | [K04](#k04), [K09](#k09), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | [K19](#k19), [K20](#k20) |
| 5 | [K19](#k19) The qa command group, hscaffold qa personas, and its registration | 🐍 implementer | [K10](#k10), [K18](#k18) | [K20](#k20) |
| 6 | [K20](#k20) READMEs and graphs of module/qa, model/module/qa and command | 📝 doc-writer | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the PersonaInventory model (index.yaml)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the persona error family"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of SpecBundle: specification IDs, checksum and export"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Stand-in AI tool adapter for the persona tests"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of PersonaStore: records, index and byte-identical writes"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of PersonaRoster: validation, refusals, stable ids, added and retired"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of PersonaTable: the plain inventory table"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of PersonaAgent: read-only headless run, retry, agent-output-invalid, denied reads"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of PersonaFlow: the whole of UC-F8-01 on a sample project"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the qa command group and hscaffold qa personas"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K11["K11 · 🐍 implementer<br/>PersonaInventory model and its exceptions"]:::implementer
    K12["K12 · 🐍 implementer<br/>The persona package and its error family"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>SpecBundle: specification IDs, checksum and the export the agent reads"]:::implementer
    K14["K14 · 🐍 implementer<br/>PersonaStore: read and write the records and index.yaml"]:::implementer
    K15["K15 · 🐍 implementer<br/>PersonaRoster: validate against the specification IDs and keep ids stable"]:::implementer
    K16["K16 · 🐍 implementer<br/>PersonaTable: the plain table of personas and specification counts"]:::implementer
    K17["K17 · 🐍 implementer<br/>PersonaAgent: the read-only headless agent, its retry and its denied reads"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K18["K18 · 🐍 implementer<br/>PersonaFlow: draw, validate, write and print the personas"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 🐍 implementer<br/>The qa command group, hscaffold qa personas, and its registration"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>READMEs and graphs of module/qa, model/module/qa and command"]:::doc_writer
  end
  K01 --> K11
  K02 --> K12
  K03 --> K13
  K12 --> K13
  K05 --> K14
  K11 --> K14
  K12 --> K14
  K06 --> K15
  K12 --> K15
  K07 --> K16
  K12 --> K16
  K04 --> K17
  K08 --> K17
  K12 --> K17
  K04 --> K18
  K09 --> K18
  K11 --> K18
  K13 --> K18
  K14 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  K10 --> K19
  K18 --> K19
  K11 --> K20
  K12 --> K20
  K13 --> K20
  K14 --> K20
  K15 --> K20
  K16 --> K20
  K17 --> K20
  K18 --> K20
  K19 --> K20
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the PersonaInventory model (index.yaml)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/persona/inventory/test_inventory.py`

**Done when:** `uv run pytest tests/model/module/qa/persona/inventory --collect-only -q` collects the six tests of TestPersonaInventory, failing only on the import of the module K11 creates. `uv run ruff check tests/model/module/qa/persona/inventory` passes.

**Brief:**

Write the tests of the new model `PersonaInventory`, which holds `<qa.personas-dir>/index.yaml`: the inventory of the personas and the checksum of the specification bundle they were drawn from. Specifications: UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md, 'Files written': index.yaml with the specification bundle checksum, Proposed) and E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md, 'Where it is stored'). Layout: docs/specs/03-technical/repository-layout.md. Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): plain UTF-8 YAML.

Write one class `TestPersonaInventory` in tests/model/module/qa/persona/inventory/test_inventory.py with the six tests AGENT.md requires of every model:
- `test_defaults`: personas defaults to [].
- `test_full_valid_construction`: build it from kebab-case keys.
- `test_none_becomes_the_default`: personas None becomes [].
- `test_rejects_bad_values`: parametrised. Each case asserts the exact exception (`SEPersonaInventoryInvalidChecksum` or `SEPersonaInventoryInvalidPersonas`). Cover an upper-case checksum, a short one, None, an int, a bool, an empty string, a non-list personas value, a non-slug id, a bool item and a duplicate id.
- `test_rejects_unknown_keys`: pydantic ValidationError.
- `test_round_trip`: model_dump(by_alias=True) then model_validate gives an equal model.

Also assert that personas comes back sorted. Use real values: a checksum is 64 lower-case hex characters, for example hashlib.sha256(b'x').hexdigest(). No unittest.mock, no __init__.py, no docstrings needed. Follow AGENT.md 'Tests'.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.qa.persona.inventory.inventory` (package `src/hscaffold/model/module/qa/persona/inventory/`):

class PersonaInventory(QaModel)  # QaModel of hscaffold.model.module.qa.model: extra="forbid", frozen=True, validate_default=True, kebab-case aliases, serialize_by_alias
    CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
    checksum: str = Field(description="The SHA-256 checksum, in lower-case hexadecimal, of the specification bundle the personas were drawn from.")
    personas: List[str] = Field(default_factory=list, description="The ids of the personas of the inventory, sorted.")

    @field_validator("checksum", mode="before")
    def validate_checksum(cls, value: JsonValue) -> str
        # A string, stripped, that matches CHECKSUM_PATTERN. Anything else (None, bool, int, empty, upper case, wrong length) raises
        # SEPersonaInventoryInvalidChecksum("Invalid checksum: {value!r}.", "Must be a SHA-256 checksum in lower-case hexadecimal.")
    @field_validator("personas", mode="before")
    def validate_personas(cls, value: JsonValue) -> List[str]
        # None becomes []. A list (or tuple) of distinct strings matching QaModel.SLUG_PATTERN is returned sorted.
        # A non-list, a non-slug item, a bool item or a duplicate raises
        # SEPersonaInventoryInvalidPersonas("Invalid personas: {value!r}.", "Must be a list of distinct persona ids.")

YAML and JSON keys: `checksum`, `personas`.

Module `hscaffold.model.module.qa.persona.inventory.exception` re-exports, in a sorted `__all__`, the classes of `persona_inventory_exceptions.py`:
class SEInvalidPersonaInventoryException(SEInvalidModelException)  # SEInvalidModelException of hscaffold.core.exception
class SEPersonaInventoryInvalidChecksum(SEInvalidPersonaInventoryException)
class SEPersonaInventoryInvalidPersonas(SEInvalidPersonaInventoryException)
Each is raised as SEXxx(cause: str, action: str), like the other QA model exceptions.

### <a id="k02"></a>K02: Tests of the persona error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/exception/test_persona_errors.py`

**Done when:** `uv run pytest tests/module/qa/persona/exception --collect-only -q` collects TestPersonaErrors, failing only on the import of the package K12 creates. `uv run ruff check tests/module/qa/persona/exception` passes.

**Brief:**

Write the tests of the new error family of drawing the personas, `SEPersonaError` and its subclasses, in tests/module/qa/persona/exception/test_persona_errors.py. Model them on tests/module/qa/exception/test_qa_errors.py. Specifications: UC-F8-01, error flows and alternative flow 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).

Write one class `TestPersonaErrors`. It checks that every class is re-exported by `hscaffold.module.qa.persona.exception` with a sorted `__all__`, and that each subclass derives from `SEPersonaError`, which derives from `SEQaError`. Check that each has `EXIT_CODE == ExitCode.FAILURE`, and that `cause` and `action` are kept as given. Use pytest.mark.parametrize over the six subclasses. No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.exception.persona_errors`, re-exported by `hscaffold.module.qa.persona.exception` in a sorted `__all__`. The package `hscaffold.module.qa.persona` is created with an empty `__init__.py`.

class SEPersonaError(SEQaError)  # SEQaError of hscaffold.module.qa.exception; base of every error of drawing the personas
    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE   # ExitCode of hscaffold.core.exception.enums
class SEPersonaModuleOff(SEPersonaError)        # EXIT_CODE = ExitCode.FAILURE; the qa module is not on under modules in harness.yaml
class SEPersonaOutputInvalid(SEPersonaError)    # EXIT_CODE = ExitCode.FAILURE; the agent's answer is still not valid YAML after its retry (agent-output-invalid)
class SEPersonaSpecsMissing(SEPersonaError)     # EXIT_CODE = ExitCode.FAILURE; the specifications folder is missing
class SEPersonaStoreUnreadable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; an existing persona record or index.yaml cannot be read, parsed or validated
class SEPersonaStoreUnwritable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; a persona record or index.yaml cannot be written
class SEPersonaToolMissing(SEPersonaError)      # EXIT_CODE = ExitCode.FAILURE; harness.yaml lists no AI coding tool
Each is raised as SEXxx(cause: str, action: str) and keeps `.cause` and `.action`, as SEQaContractInvalid does.

### <a id="k03"></a>K03: Tests of SpecBundle: specification IDs, checksum and export

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/bundle/test_bundle.py`

**Done when:** `uv run pytest tests/module/qa/persona/bundle --collect-only -q` collects TestSpecBundle, failing only on the import of the module K13 creates. `uv run ruff check tests/module/qa/persona/bundle` passes.

**Brief:**

Write the tests of `SpecBundle`. It lists the specification IDs of a project, computes the checksum of the specification bundle and exports the specification files, and only them, to the folder the read-only agent reads. Specifications:
- UC-F8-01, main flow steps 2 and 3 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- BR-F8-01, the fleet never sees the code (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): the same checksum whatever the line ends.

In tmp_path, build a small specifications folder whose pages SpecTree recognises: a user persona page such as `01-users/personas/u01-field-technician.md`, a use case such as `02-functional/f01-orders/use-cases/uc-f1-01-place-an-order.md`, a README and a hidden `.cache/` file. Read the patterns of src/hscaffold/module/spec/tree/tree.py and the existing tests of tests/module/spec/ for valid page names and contents.

Write one class `TestSpecBundle` covering:
- `ids()` returns the sorted distinct IDs (U01, UC-F1-01).
- `files()` leaves out the hidden folder and is sorted.
- `checksum()` is 64 lower-case hex characters and stable across two calls.
- The checksum is unchanged when a file's `\n` are written as `\r\n`, and changes when a page's text or name changes.
- `export(target)` copies exactly `files()` at the same relative paths and returns target.
- Each method raises `SEPersonaSpecsMissing` for a missing folder.

No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.bundle.bundle`:

class SpecBundle
    HIDDEN: ClassVar[str] = "."
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # attributes: folder (Path), logger (Logger)
    def files(self) -> List[Path]
        # Every regular file below folder, sorted by its path relative to folder in POSIX form. Files below a folder whose name starts with HIDDEN are left out.
        # Raises SEPersonaSpecsMissing (hscaffold.module.qa.persona.exception) when folder is not a directory.
    def ids(self) -> List[str]
        # The sorted, distinct specification IDs of the folder: a SpecTree(folder) (hscaffold.module.spec.tree.tree.SpecTree)
        # with every path of tree.paths() added through tree.add(path), then the keys of tree.by_id.
        # Raises SEPersonaSpecsMissing when folder is not a directory.
    def checksum(self) -> str
        # Lower-case hexadecimal SHA-256. For each file of files() in order, it hashes the relative POSIX path encoded in UTF-8, b"\0",
        # the file's bytes with every b"\r\n" turned into b"\n", then b"\0".
        # The same files give the same checksum on Windows, macOS and Linux. Any change of a path or a content changes it.
        # Raises SEPersonaSpecsMissing.
    def export(self, target: Path) -> Path
        # Copies every file of files() below target at the same relative path, creating target and its folders, and returns target.
        # Nothing else of the project is copied. Raises SEPersonaSpecsMissing.

### <a id="k04"></a>K04: Stand-in AI tool adapter for the persona tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/fake/adapter.py`

**Done when:** `uv run python -c "import sys; sys.path.insert(0, '.'); from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter"` succeeds. `uv run ruff check tests/module/qa/persona/fake` passes. `uv run pytest tests/convention -n 2` passes for the new file.

**Brief:**

Write the test helper `StandInPersonaAdapter`, a real `AiToolAdapter` subclass. It lets the tests of the persona agent, the flow and the command run the headless path of REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) without a real AI tool and without unittest.mock. It serves UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), main flow step 3 and error flows 2 and 5.

The tests of the agent, the flow and the command are written in the same wave as this helper, against the interface below, so keep it exactly: module path, class name, constructor and methods.

Model it on tests/module/lifecycle/echo.py (EchoAdapter) and on how `AgentRun` (src/hscaffold/engine/orchestrator/run/agent/agent.py) uses an adapter: check_available, lacks, headless_command, read_output.

Each run must be a real child process, `[sys.executable, "-c", <code held in a ClassVar>, <folder>]`, started in `request.worktree`. The child process:
- reads the prompt on stdin;
- appends the prompt and its working folder to files of `folder`;
- increments a run counter there;
- prints the next answer of `answers`, the last one repeated.

Override `read_output` to return `AgentOutput(text=stdout)`. Override `check_available` to report the tool installed, with the headless mode given. Keep everything in one class in one file (AGENT.md: one class per file, nothing at module level but imports, the class and `__all__`). The helper holds no test. tests/ has no __init__.py.

Interface (the tests and the code meet on it): Module `tests.module.qa.persona.fake.adapter` (test helper, no test in it):

class StandInPersonaAdapter(AiToolAdapter)  # hscaffold.extension.adapter.ai.tool.AiToolAdapter, a real adapter subclass
    ID: ClassVar[str] = "claude-code"
    DISPLAY_NAME: ClassVar[str] = "Stand-in"
    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None
        # answers: the texts the tool prints, one per run, the last one repeated.
        # folder: a folder of the test where the stand-in keeps its answers, its run count, and the prompts and working folders it received.
        # headless: False makes check_available report a tool without headless mode.
    def calls(self) -> int          # the number of runs so far
    def prompts(self) -> List[str]  # the prompts received on standard input, in run order
    def worktrees(self) -> List[str]  # the working folders of the runs, in run order
    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  # AgentOutput(text=stdout)
    async def check_available(self) -> ToolAvailability  # installed, with the headless mode given
Each run is a real child process, [sys.executable, "-c", &lt;code>, &lt;folder>], built by headless_command and started by AgentRun in request.worktree. It records its prompt and working folder in folder, then prints the next answer.

### <a id="k05"></a>K05: Tests of PersonaStore: records, index and byte-identical writes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/store/test_store.py`

**Done when:** `uv run pytest tests/module/qa/persona/store --collect-only -q` collects TestPersonaStore, failing only on the imports of the modules K11, K12 and K14 create. `uv run ruff check tests/module/qa/persona/store` passes.

**Brief:**

Write the tests of `PersonaStore`, which reads and writes the persona records `<qa.personas-dir>/<id>.yaml` and `index.yaml`. Specifications:
- UC-F8-01, 'Files written', alternative flow 3 and acceptance criteria 1 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- E-F8-01, format and storage (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): UTF-8 with `\n` line ends, identical on the three systems.

Build real `QaPersona` models (hscaffold.model.module.qa.persona.persona) from kebab-case dicts. Use the T8.01 example src/hscaffold/module/qa/contract/example/persona.json as a template. Build a real `PersonaInventory`.

Write one class `TestPersonaStore` covering:
- `dump` gives kebab-case keys in field order and the same text twice.
- `write` creates the folder, writes `<id>.yaml` per persona and `index.yaml`, with no `\r` in the bytes, and returns the written paths sorted.
- A second `write` of the same data writes nothing (returns []), and the files' bytes and mtimes are unchanged.
- `write` leaves an extra existing record alone.
- `records()` reads them back sorted by id, ignores index.yaml, and returns [] for a missing folder.
- `inventory()` reads index.yaml back, and returns None when it is missing.
- `records()` raises `SEPersonaStoreUnreadable` for a record that is no YAML and for one the model refuses.
- `inventory()` raises it for an invalid index.
- `write` raises `SEPersonaStoreUnwritable` when the folder path is a file.

No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.store.store`:

class PersonaStore
    INDEX_FILE: ClassVar[str] = "index.yaml"
    SUFFIX: ClassVar[str] = ".yaml"
    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None
        # Attributes: folder (Path, the personas folder), logger, and contract (FleetContract, FleetContract(ContractName.PERSONA) when None;
        # FleetContract of hscaffold.module.qa.contract.contract, ContractName of hscaffold.model.module.qa.enums).
    def dump(self, model: QaModel) -> str
        # The YAML text of a model: yaml.safe_dump(model.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=False, allow_unicode=True, default_flow_style=False).
        # Kebab-case keys in field order, "\n" line ends, the same text for the same model.
    def records(self) -> List[QaPersona]
        # Every *.yaml file of folder but INDEX_FILE, read with contract.read(path) (IDs not checked), sorted by id. [] when folder does not exist.
        # Raises SEPersonaStoreUnreadable (from SEQaContractUnreadable or SEQaContractInvalid, naming the file) when one cannot be used.
    def inventory(self) -> Optional[PersonaInventory]
        # INDEX_FILE read as UTF-8 YAML into PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory). None when it does not exist.
        # Raises SEPersonaStoreUnreadable when it cannot be read, parsed or validated.
    def write(self, personas: Sequence[QaPersona], inventory: PersonaInventory) -> List[Path]
        # Creates folder, then writes each persona to "&lt;id>.yaml" and the inventory to INDEX_FILE, as the UTF-8 bytes of dump(...) with "\n" line ends
        # (Path.write_bytes, never text mode). A file whose bytes are already the same is skipped.
        # Returns the paths actually written, sorted. Other files of the folder are left alone.
        # Raises SEPersonaStoreUnwritable on an OSError.
Errors come from hscaffold.module.qa.persona.exception.

### <a id="k06"></a>K06: Tests of PersonaRoster: validation, refusals, stable ids, added and retired

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/roster/test_roster.py`

**Done when:** `uv run pytest tests/module/qa/persona/roster --collect-only -q` collects TestPersonaRoster, failing only on the import of the module K15 creates. `uv run ruff check tests/module/qa/persona/roster` passes.

**Brief:**

Write the tests of `PersonaRoster`, which validates the agent's records against the specification IDs and merges them with the records already written. Specifications:
- UC-F8-01, main flow step 6, alternative flow 3, error flows 3 and 4, and acceptance criteria 2, 3 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- E-F8-01, fields and lifecycle (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).

Use raw kebab-case dict records, as the agent would send them, and real `QaPersona` models.

Write one class `TestPersonaRoster` covering validate:
- A valid record passes.
- A record citing `UC-X9-99`, absent from known_ids, is refused. Its message names both the persona's id and `UC-X9-99`, and the valid records of the same batch are still returned.
- A record with `spec-refs: []` is refused.
- A record with no id is named by its spec-name, and one with neither by `#<position>`.
- A non-mapping record is refused.
- A duplicate id is refused.
- validate never raises.

And covering merge:
- New personas are added and written as draft, even if the agent said approved.
- A drawn persona with the same spec-name (any case or spacing) as a previous one keeps the previous id.
- A previous approved persona stays approved.
- A previous persona no longer drawn is kept with status retired and listed as retired.
- An already retired one is not listed again.
- The returned personas are sorted by id, and added and retired are sorted.

No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.roster.roster`:

class PersonaRoster
    def __init__(self, known_ids: Sequence[str], contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None
        # Attributes: known_ids (List[str]), contract (FleetContract(ContractName.PERSONA) when None; hscaffold.module.qa.contract.contract), logger
    def validate(self, records: Sequence[Dict[str, JsonValue]]) -> Tuple[List[QaPersona], List[str]]
        # Validates each record with contract.load(record, source, known_ids). source is "persona &lt;name>", where name is the record's "id",
        # else its "spec-name", else "#&lt;position>" (1-based).
        # Returns (the valid personas in input order, one refusal message per refused record in input order).
        # A record the model refuses (SEQaContractInvalid: no spec-refs, an unknown ID such as UC-X9-99, any invalid field) is refused.
        # Its message is the error's cause, which names the persona and the refused ID.
        # A record that is not a mapping, or whose id repeats the id of an earlier valid record, is refused with a message that names it.
        # Logs one WARNING per refusal, and never raises for a refused record.
    def merge(self, drawn: Sequence[QaPersona], previous: Sequence[QaPersona]) -> Tuple[List[QaPersona], List[str], List[str]]
        # Returns (the personas to write, sorted by id; the added ids, sorted; the retired ids, sorted).
        # A drawn persona whose spec-name equals a previous persona's spec-name (compared stripped and case-folded), else whose id equals
        # a previous id, takes that previous id: an id never changes once written.
        # A matched drawn persona keeps the previous status when it is approved. Every other drawn persona is written as draft, whatever the agent wrote.
        # A previous persona that no drawn persona matches is kept with status retired. Its id is listed as retired unless it was already retired.
        # added lists the ids of the drawn personas that match no previous one.
        # The personas are rebuilt with model_copy(update=...), never mutated.
QaPersona of hscaffold.model.module.qa.persona.persona, PersonaStatus of hscaffold.model.module.qa.persona.enums.

### <a id="k07"></a>K07: Tests of PersonaTable: the plain inventory table

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/table/test_table.py`

**Done when:** `uv run pytest tests/module/qa/persona/table --collect-only -q` collects TestPersonaTable, failing only on the import of the module K16 creates. `uv run ruff check tests/module/qa/persona/table` passes.

**Brief:**

Write the tests of `PersonaTable`, which renders the plain table of personas and their specification counts that `hscaffold qa personas` prints. Specifications: UC-F8-01, main flow step 7 and 'Terminal screens': a plain table of personas and specification counts (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).

Write one class `TestPersonaTable` covering:
- The first line holds the headers in order.
- One line per persona, in the given order, with its id, spec-name, kind value, status value and the number of its spec-refs.
- Columns are aligned: each column starts at the same character offset on every line.
- No line ends with a space.
- No ANSI escape or box-drawing character.
- An empty list gives only the header line.

Build real QaPersona models. No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.table.table`:

class PersonaTable
    HEADERS: ClassVar[Tuple[str, str, str, str, str]] = ("id", "spec-name", "kind", "status", "specs")
    SEPARATOR: ClassVar[str] = "  "
    def __init__(self, logger: Optional[Logger] = None) -> None
    def lines(self, personas: Sequence[QaPersona]) -> List[str]
        # A header line made of HEADERS, then one line per persona in the given order: id, spec-name, kind value, status value,
        # and the count of its spec-refs.
        # Each cell is left-aligned and padded to the widest cell of its column, the cells are joined by SEPARATOR, and trailing spaces are stripped.
        # Plain text, with no colour or box characters. Only the header line when personas is empty.
QaPersona of hscaffold.model.module.qa.persona.persona.

### <a id="k08"></a>K08: Tests of PersonaAgent: read-only headless run, retry, agent-output-invalid, denied reads

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/agent/test_agent.py`

**Done when:** `uv run pytest tests/module/qa/persona/agent --collect-only -q` collects TestPersonaAgent, failing only on the imports of the stand-in helper K04 writes and of the module K17 creates. `uv run ruff check tests/module/qa/persona/agent` passes.

**Brief:**

Write the tests of `PersonaAgent`, which starts the read-only agent through the AI coding tool adapter and reads its YAML answer. Specifications:
- UC-F8-01, main flow steps 3 to 5, alternative flow 2, error flows 2 and 5, and acceptance criteria 6 and 8 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).

Use the stand-in adapter that task K04 writes in this same wave: `from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter`, built as `StandInPersonaAdapter(answers, folder, headless=True)`. Its methods: calls() -> int, prompts() -> List[str], worktrees() -> List[str]. Each of its runs is a real child process that prints the next answer. Do not write or change that helper: it is K04's file. Write against this interface; the import resolves once K04 is integrated.

Run coroutines with asyncio.run inside plain test functions (no async test, no pytest-asyncio: the async-test convention).

Write one class `TestPersonaAgent` covering:
- A valid YAML answer `{personas: [...], denied: []}` returns the records after one run, from a worktree equal to the folder given.
- The run's request asks only read and search tools. Check through the prompt and calls; the request itself is built in the class.
- An invalid first answer followed by a valid one gives the records after two runs, and the second prompt contains the parse error.
- Two invalid answers raise `SEPersonaOutputInvalid` whose cause contains `agent-output-invalid`, after exactly ATTEMPTS_MAX runs.
- An answer whose `personas` is missing or not a list counts as invalid.
- A `denied: ["../src/app.py"]` entry is kept in `agent.denied`, and caplog holds a WARNING naming `../src/app.py`.
- A stand-in built with headless=False makes draw raise the engine's `SEAgentUnavailable` (hscaffold.engine.orchestrator.run.agent.exception).
- `parse` directly: a non-YAML text raises SEPersonaOutputInvalid without quoting the text.

No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.agent.agent`:

class PersonaAgent
    TASK_ID: ClassVar[str] = "qa-personas"
    TIER: ClassVar[AgentTier] = AgentTier.MID          # hscaffold.model.extension.adapter.ai.run.enums
    TIMEOUT_S: ClassVar[int] = 1800
    ATTEMPTS_MAX: ClassVar[int] = 2
    PERSONAS_KEY: ClassVar[str] = "personas"
    DENIED_KEY: ClassVar[str] = "denied"
    INVALID_REPORT: ClassVar[str] = "agent-output-invalid"
    PROMPT: ClassVar[str]   # Read only the specification files of the working folder. Never read code, never invent a role the specifications
                            # do not state, never search the web. Answer with one YAML mapping: "personas", a list of E-F8-01 records with
                            # kebab-case keys (id, spec-name, spec-refs, kind, surfaces, skill, language, device, vocabulary, never-does,
                            # habits, priority, status), indirect personas marked kind: indirect; and "denied", the paths of every read that was refused.
    RETRY: ClassVar[str]    # PROMPT followed by the parse error of the previous answer, through an {error} placeholder
    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None
        # Attributes: adapter (AiToolAdapter of hscaffold.extension.adapter.ai.tool), attempts (int, 0), denied (List[str], []), logger
    def parse(self, text: str) -> List[Dict[str, JsonValue]]
        # Reads the answer: a YAML mapping whose "personas" is a list of mappings (missing or not a list: refused), and an optional "denied" list of strings.
        # "denied" is stored in self.denied and logged, one WARNING per path, naming the path ("Denied a read outside the specifications: %s.").
        # Raises SEPersonaOutputInvalid (hscaffold.module.qa.persona.exception) when the text is not YAML or not that shape.
        # Its cause names the parse error and never quotes the text.
    async def draw(self, folder: Path) -> List[Dict[str, JsonValue]]
        # Runs one AgentRun: AgentRunFactory(adapter, request).create() (hscaffold.engine.orchestrator.run.agent.factory.factory), then await run.execute().
        # The request is AgentRequest(task_id=TASK_ID, tier=TIER, prompt=PROMPT, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S).
        # It parses run.result.output.text. A run whose result is None, or whose status is not AgentStatus.DONE, counts as an invalid answer.
        # On an invalid answer it runs once more, with RETRY filled with the parse error.
        # After ATTEMPTS_MAX invalid answers it logs ERROR and raises SEPersonaOutputInvalid, whose cause contains INVALID_REPORT.
        # The engine's errors (SEAgentUnavailable for a tool without headless mode, SEAgentTimeout, SEAgentOutputUnreadable) propagate unchanged.
        # The prompt and the answer are never logged.

Test helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:
class StandInPersonaAdapter(AiToolAdapter)
    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None
    def calls(self) -> int
    def prompts(self) -> List[str]
    def worktrees(self) -> List[str]

### <a id="k09"></a>K09: Tests of PersonaFlow: the whole of UC-F8-01 on a sample project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/persona/flow/test_flow.py`
- `tests/module/qa/persona/flow/test_refusal.py`
- `tests/module/qa/persona/flow/test_rerun.py`
- `tests/module/qa/persona/flow/helpers.py`
- `tests/module/qa/persona/flow/conftest.py`

**Done when:** `uv run pytest tests/module/qa/persona/flow --collect-only -q` collects TestPersonaFlow, TestPersonaRefusal and TestPersonaRerun, failing only on the imports of the stand-in helper K04 writes and of the module K18 creates. `uv run ruff check tests/module/qa/persona/flow` passes.

**Brief:**

Write the end-to-end tests of `PersonaFlow`, which runs UC-F8-01 on a sample project: all eight acceptance criteria of docs/tickets/T8.02/TICKET.md. Specifications:
- UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).
- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).
- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md).

The sample project lives in tmp_path:
- A valid `harness.yaml` with `modules: qa: true` (or false). Reuse how tests/module/spec/ or tests/command/spec/ write one.
- A `docs/specs/` folder with a user persona page and a use case page that SpecTree recognises, plus a `src/app.py` file of code.
- Put the builders in helpers.py and the fixtures in conftest.py.

Inject the stand-in adapter that task K04 writes in this same wave, `StandInPersonaAdapter(answers, folder)` of tests.module.qa.persona.fake.adapter, through `adapter=`. Its methods: calls() -> int, prompts() -> List[str], worktrees() -> List[str]. Do not write or change that helper: it is K04's file. Write against this interface; the import resolves once K04 is integrated. Inject a TerminalConsole whose output the test can read: see tests that build TerminalConsole in tests/module/lifecycle or tests/module/spec. Call `flow.personas()` synchronously.

The test classes, one per file:
- `TestPersonaFlow` (test_flow.py):
  - AC1: one `<id>.yaml` per persona under `qa/personas/`, each citing an existing ID, plus index.yaml with the bundle checksum and the ids; returns ExitCode.SUCCESS; the printed table lists each persona with its spec count.
  - AC4: `dry_run=True` writes nothing, not even the folder, and prints the inventory.
  - AC6: the agent's worktree is outside the project and holds only the specification files (no `src/app.py`). A `denied` path in the answer is named by a WARNING log.
  - AC7: modules.qa false raises SEPersonaModuleOff, whose cause or action names `qa: true`, starts no agent (calls() == 0) and writes nothing.
  - A missing docs/specs raises SEPersonaSpecsMissing.
- `TestPersonaRefusal` (test_refusal.py):
  - AC2: an answer with one valid record and one citing `UC-X9-99` writes the valid record only, prints a refusal naming the persona and `UC-X9-99`, and returns ExitCode.FAILURE.
  - AC3: a record with `spec-refs: []` is refused.
  - AC8: two non-YAML answers raise SEPersonaOutputInvalid containing `agent-output-invalid`, and the previously written records and index are byte-identical.
- `TestPersonaRerun` (test_rerun.py):
  - AC5: a second run on unchanged specifications starts no agent (calls() stays 1), keeps every id and leaves every file byte-identical.
  - After a specification changes, a run keeps the id of a persona whose spec-name is unchanged, and marks as retired a persona no longer drawn.

No unittest.mock. Coroutines only through the flow's own asyncio.run.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.flow`:

class PersonaFlow(LifecycleFlow)   # LifecycleFlow of hscaffold.module.lifecycle.flow
    COMMAND: ClassVar[str] = "qa personas"
    MODULE_KEY: ClassVar[str] = "modules.qa"
    MODULE_LINE: ClassVar[str] = "qa: true"
    SPECS_FOLDER: ClassVar[str] = "docs/specs"
    PERSONAS_FOLDER: ClassVar[str] = "qa/personas"
    def __init__(self, roots: ScopeRoots, dry_run: bool = False, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
        # Calls super().__init__(roots, AiToolScope.PROJECT, console).
        # Attributes: root (roots.project), dry_run, adapter, lookup (AdapterLookup() when None), console, logger.
        # Imports: ScopeRoots of hscaffold.model.module.lifecycle.root.roots, AdapterLookup of hscaffold.extension.adapter.lookup.lookup,
        # TerminalConsole of hscaffold.core.terminal.output.console.console, AiToolScope of hscaffold.model.core.config.ai.tool.enums.
    def personas(self) -> ExitCode
        # 1. config = self._load_config(). When config.modules.qa is false: log ERROR and raise SEPersonaModuleOff(cause naming MODULE_KEY and harness.yaml,
        #    action naming the line MODULE_LINE to add under modules). No agent runs and nothing is written.
        # 2. bundle = SpecBundle(root / SPECS_FOLDER): ids = bundle.ids(), checksum = bundle.checksum(). Raises SEPersonaSpecsMissing.
        # 3. store = PersonaStore(root / PERSONAS_FOLDER): previous = store.records(), index = store.inventory().
        # 4. When index is not None, index.checksum == checksum and previous is not empty: print PersonaTable().lines(previous) and a line saying
        #    the specifications are unchanged, start no agent, write nothing, and return ExitCode.SUCCESS.
        # 5. The adapter is the one given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT).
        #    When there is none, raise SEPersonaToolMissing.
        # 6. bundle.export(...) into a tempfile.TemporaryDirectory outside the project (always removed), then
        #    records = asyncio.run(PersonaAgent(adapter).draw(export)).
        #    SEPersonaOutputInvalid and the engine's agent errors propagate, and the previous records are left untouched.
        # 7. valid, refusals = PersonaRoster(ids).validate(records), then personas, added, retired = roster.merge(valid, previous).
        # 8. Print through self.console.write(...) each line of PersonaTable().lines(personas), then the added and the retired ids.
        # 9. When not dry_run: store.write(personas, PersonaInventory(checksum=checksum, personas=[p.id for p in personas])).
        #    When dry_run: write nothing and print that nothing was written.
        # 10. Print each refusal. Return ExitCode.FAILURE when there is at least one refusal, else ExitCode.SUCCESS.
It uses SpecBundle (hscaffold.module.qa.persona.bundle.bundle), PersonaStore (hscaffold.module.qa.persona.store.store), PersonaAgent (hscaffold.module.qa.persona.agent.agent),
PersonaRoster (hscaffold.module.qa.persona.roster.roster), PersonaTable (hscaffold.module.qa.persona.table.table), PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory),
the errors of hscaffold.module.qa.persona.exception, and ExitCode of hscaffold.core.exception.enums.

Test helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:
class StandInPersonaAdapter(AiToolAdapter)
    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None
    def calls(self) -> int
    def prompts(self) -> List[str]
    def worktrees(self) -> List[str]

### <a id="k10"></a>K10: Tests of the qa command group and hscaffold qa personas

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/command/qa/test_qa.py`
- `tests/command/qa/test_personas.py`

**Done when:** `uv run pytest tests/command/qa --collect-only -q` collects TestQaCommand and TestQaPersonasCommand, failing only on the modules K19 creates (and, if imported, the stand-in helper K04 writes). `uv run ruff check tests/command/qa` passes.

**Brief:**

Write the tests of the command line `hscaffold qa personas [--dry-run]`. Specifications:
- UC-F8-01, 'Commands and configuration', error flow 1, alternative flow 4, and acceptance criteria 4 and 7 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- Repository layout (docs/specs/03-technical/repository-layout.md): the command layer holds no logic.

Run the real application, `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [...])` (hscaffold.command.hscaffold). Use monkeypatch.chdir into a tmp_path project, since the command takes the current folder as the project root. Model the tests on tests/command/telemetry/ and tests/command/spec/.

Write these classes:
- `TestQaCommand` (test_qa.py): the application registers a `qa` group with a help text, and `qa --help` lists `personas`.
- `TestQaPersonasCommand` (test_personas.py):
  - `qa personas --help` lists `--dry-run`.
  - AC7: with `modules: qa: false` in harness.yaml, the exit code is 1, the output names `qa: true`, and no `qa/personas` folder is created.
  - With records and an index.yaml already written whose checksum is that of the current specifications: `qa personas` exits 0, prints the table of personas, and leaves every file byte-identical.
  - The same project with `--dry-run` exits 0 and prints the inventory.

For the third and fourth tests, compute the checksum with `SpecBundle(folder).checksum()` and write the records and index with `PersonaStore(folder).write(...)` (no agent is started on that path). A run that needs the agent is covered by the flow tests (K09). If a test needs a stand-in adapter, StandInPersonaAdapter of tests.module.qa.persona.fake.adapter, written by K04 in this same wave, is available; do not write or change it. No unittest.mock, no __init__.py.

Interface (the tests and the code meet on it): Module `hscaffold.command.qa.qa`:

class QaCommand
    NAME: ClassVar[str] = "qa"
    HELP: ClassVar[str] = "Run the QA persona fleet of this project."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def register(self, app: typer.Typer) -> None
        # Creates group = typer.Typer(name=NAME, help=HELP, no_args_is_help=True), calls QaPersonasCommand().register(group),
        # then app.add_typer(group, name=NAME, help=HELP). Holds no logic.

Module `hscaffold.command.qa.personas`:

class QaPersonasCommand(LifecycleCommand)   # LifecycleCommand of hscaffold.command.lifecycle.lifecycle (register(app), _roots(), _leave(ctx, code))
    NAME: ClassVar[str] = "personas"
    HELP: ClassVar[str] = "Draw the personas of the product from its specifications."
    DRY_RUN_HELP: ClassVar[str] = "Print the inventory and write nothing."
    def callback(self) -> Callable[..., None]   # returns self.personas
    def personas(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=QaPersonasCommand.DRY_RUN_HELP)] = False) -> None
        # self._leave(ctx, PersonaFlow(self._roots(), dry_run=dry_run).personas()). No branch, loop, try, with or comprehension.

`hscaffold.command.hscaffold.HscaffoldCommand.application()` calls `QaCommand().register(app)` after the telemetry group, and its docstring's Returns names the qa group.
The SE errors of PersonaFlow (hscaffold.module.qa.persona.flow) reach ErrorReport, which exits with 1 and prints the cause and the action.

### <a id="k11"></a>K11: PersonaInventory model and its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K14](#k14), [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/persona/inventory/__init__.py`
- `src/hscaffold/model/module/qa/persona/inventory/inventory.py`
- `src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py`
- `src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/persona/inventory -n 2` passes. `uv run ruff check src/hscaffold/model/module/qa/persona/inventory` and `uv run mypy src/hscaffold/model/module/qa/persona/inventory` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the Pydantic model `PersonaInventory`, the content of `<qa.personas-dir>/index.yaml`: the persona ids and the checksum of the specification bundle they were drawn from. Specifications:
- UC-F8-01, 'Files written' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- E-F8-01, 'Where it is stored' (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md).
- D37, models in model/&lt;layer>/&lt;folder>/&lt;entity>/, as AGENT.md states.

Subclass `QaModel` (src/hscaffold/model/module/qa/model.py) and reuse its helpers (`_matching` and the like) as src/hscaffold/model/module/qa/persona/persona.py does.

Rules:
- Every field has Field(description=...) and a `validate_<field>` mode="before" validator that raises its own exception.
- No @classmethod, no logging. Import only hscaffold.model and hscaffold.core.exception.
- The exceptions are grouped in `exception/persona_inventory_exceptions.py`, base first, re-exported by `exception/__init__.py` in a sorted `__all__`.
- Messages: `Invalid <field>: {value!r}.` then `Must be ...`.
- Google docstrings listing every attribute, British English, no em dash.

The tests of K01 must pass.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.qa.persona.inventory.inventory` (package `src/hscaffold/model/module/qa/persona/inventory/`):

class PersonaInventory(QaModel)  # QaModel of hscaffold.model.module.qa.model: extra="forbid", frozen=True, validate_default=True, kebab-case aliases, serialize_by_alias
    CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
    checksum: str = Field(description="The SHA-256 checksum, in lower-case hexadecimal, of the specification bundle the personas were drawn from.")
    personas: List[str] = Field(default_factory=list, description="The ids of the personas of the inventory, sorted.")

    @field_validator("checksum", mode="before")
    def validate_checksum(cls, value: JsonValue) -> str
        # A string, stripped, that matches CHECKSUM_PATTERN. Anything else (None, bool, int, empty, upper case, wrong length) raises
        # SEPersonaInventoryInvalidChecksum("Invalid checksum: {value!r}.", "Must be a SHA-256 checksum in lower-case hexadecimal.")
    @field_validator("personas", mode="before")
    def validate_personas(cls, value: JsonValue) -> List[str]
        # None becomes []. A list (or tuple) of distinct strings matching QaModel.SLUG_PATTERN is returned sorted.
        # A non-list, a non-slug item, a bool item or a duplicate raises
        # SEPersonaInventoryInvalidPersonas("Invalid personas: {value!r}.", "Must be a list of distinct persona ids.")

YAML and JSON keys: `checksum`, `personas`.

Module `hscaffold.model.module.qa.persona.inventory.exception` re-exports, in a sorted `__all__`, the classes of `persona_inventory_exceptions.py`:
class SEInvalidPersonaInventoryException(SEInvalidModelException)  # SEInvalidModelException of hscaffold.core.exception
class SEPersonaInventoryInvalidChecksum(SEInvalidPersonaInventoryException)
class SEPersonaInventoryInvalidPersonas(SEInvalidPersonaInventoryException)
Each is raised as SEXxx(cause: str, action: str), like the other QA model exceptions.

### <a id="k12"></a>K12: The persona package and its error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/__init__.py`
- `src/hscaffold/module/qa/persona/exception/__init__.py`
- `src/hscaffold/module/qa/persona/exception/persona_errors.py`

**Done when:** `uv run pytest tests/module/qa/persona/exception -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona` and `uv run mypy src/hscaffold/module/qa/persona` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the package `src/hscaffold/module/qa/persona/` (an empty `__init__.py`) and its error family `SEPersonaError`, in `exception/persona_errors.py`, re-exported by `exception/__init__.py` in a sorted `__all__`. Model it on src/hscaffold/module/qa/exception/qa_errors.py, base first, then the others sorted by name, each with its `EXIT_CODE` ClassVar and a docstring that starts `Raised when ...`. Specifications: UC-F8-01, error flows and alternative flow 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md). Layout: docs/specs/03-technical/repository-layout.md. The family has a file of its own so that qa_errors.py, which the sibling tickets T8.03 and T8.04 may extend, is not changed. The tests of K02 must pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.exception.persona_errors`, re-exported by `hscaffold.module.qa.persona.exception` in a sorted `__all__`. The package `hscaffold.module.qa.persona` is created with an empty `__init__.py`.

class SEPersonaError(SEQaError)  # SEQaError of hscaffold.module.qa.exception; base of every error of drawing the personas
    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE   # ExitCode of hscaffold.core.exception.enums
class SEPersonaModuleOff(SEPersonaError)        # EXIT_CODE = ExitCode.FAILURE; the qa module is not on under modules in harness.yaml
class SEPersonaOutputInvalid(SEPersonaError)    # EXIT_CODE = ExitCode.FAILURE; the agent's answer is still not valid YAML after its retry (agent-output-invalid)
class SEPersonaSpecsMissing(SEPersonaError)     # EXIT_CODE = ExitCode.FAILURE; the specifications folder is missing
class SEPersonaStoreUnreadable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; an existing persona record or index.yaml cannot be read, parsed or validated
class SEPersonaStoreUnwritable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; a persona record or index.yaml cannot be written
class SEPersonaToolMissing(SEPersonaError)      # EXIT_CODE = ExitCode.FAILURE; harness.yaml lists no AI coding tool
Each is raised as SEXxx(cause: str, action: str) and keeps `.cause` and `.action`, as SEQaContractInvalid does.

### <a id="k13"></a>K13: SpecBundle: specification IDs, checksum and the export the agent reads

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K12](#k12) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/bundle/__init__.py`
- `src/hscaffold/module/qa/persona/bundle/bundle.py`

**Done when:** `uv run pytest tests/module/qa/persona/bundle -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/bundle` and `uv run mypy src/hscaffold/module/qa/persona/bundle` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Implement `SpecBundle`. It indexes the specification IDs of the project, computes the checksum of the specification bundle written to index.yaml, and exports the specification files, and nothing else, to the folder the read-only agent works in. Specifications:
- UC-F8-01, main flow steps 2 and 3 and 'Files written' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md).

List the IDs with the existing `SpecTree` (src/hscaffold/module/spec/tree/tree.py) by import only, never changing it. Its document module is held by T3.37.

Follow AGENT.md:
- The logger is the last constructor argument, stored as `self.logger = logger if logger else getLogger(__name__)`.
- Lazy log arguments. Log at ERROR before each raise.
- Open files with encoding="utf-8", or in bytes.
- Banners, Google docstrings, `List`/`Optional` from typing.

The tests of K03 must pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.bundle.bundle`:

class SpecBundle
    HIDDEN: ClassVar[str] = "."
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # attributes: folder (Path), logger (Logger)
    def files(self) -> List[Path]
        # Every regular file below folder, sorted by its path relative to folder in POSIX form. Files below a folder whose name starts with HIDDEN are left out.
        # Raises SEPersonaSpecsMissing (hscaffold.module.qa.persona.exception) when folder is not a directory.
    def ids(self) -> List[str]
        # The sorted, distinct specification IDs of the folder: a SpecTree(folder) (hscaffold.module.spec.tree.tree.SpecTree)
        # with every path of tree.paths() added through tree.add(path), then the keys of tree.by_id.
        # Raises SEPersonaSpecsMissing when folder is not a directory.
    def checksum(self) -> str
        # Lower-case hexadecimal SHA-256. For each file of files() in order, it hashes the relative POSIX path encoded in UTF-8, b"\0",
        # the file's bytes with every b"\r\n" turned into b"\n", then b"\0".
        # The same files give the same checksum on Windows, macOS and Linux. Any change of a path or a content changes it.
        # Raises SEPersonaSpecsMissing.
    def export(self, target: Path) -> Path
        # Copies every file of files() below target at the same relative path, creating target and its folders, and returns target.
        # Nothing else of the project is copied. Raises SEPersonaSpecsMissing.

### <a id="k14"></a>K14: PersonaStore: read and write the records and index.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K11](#k11), [K12](#k12) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/store/__init__.py`
- `src/hscaffold/module/qa/persona/store/store.py`

**Done when:** `uv run pytest tests/module/qa/persona/store -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/store` and `uv run mypy src/hscaffold/module/qa/persona/store` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Implement `PersonaStore`, the one class that reads and writes the persona records `<qa.personas-dir>/<id>.yaml` and `index.yaml` (AGENT.md: one class per entity, never a loader beside a writer). Specifications:
- UC-F8-01, 'Files written', alternative flow 3, and acceptance criteria 1 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): UTF-8, `\n` line ends, identical bytes on the three systems, so write bytes, never text mode.

Read records through T8.01's `FleetContract(ContractName.PERSONA).read` (src/hscaffold/module/qa/contract/contract.py). Wrap its SEQaContractUnreadable and SEQaContractInvalid into SEPersonaStoreUnreadable with `from error`, after an ERROR log. Never log or quote a record's values: name only files and counts.

The tests of K05 must pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.store.store`:

class PersonaStore
    INDEX_FILE: ClassVar[str] = "index.yaml"
    SUFFIX: ClassVar[str] = ".yaml"
    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None
        # Attributes: folder (Path, the personas folder), logger, and contract (FleetContract, FleetContract(ContractName.PERSONA) when None;
        # FleetContract of hscaffold.module.qa.contract.contract, ContractName of hscaffold.model.module.qa.enums).
    def dump(self, model: QaModel) -> str
        # The YAML text of a model: yaml.safe_dump(model.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=False, allow_unicode=True, default_flow_style=False).
        # Kebab-case keys in field order, "\n" line ends, the same text for the same model.
    def records(self) -> List[QaPersona]
        # Every *.yaml file of folder but INDEX_FILE, read with contract.read(path) (IDs not checked), sorted by id. [] when folder does not exist.
        # Raises SEPersonaStoreUnreadable (from SEQaContractUnreadable or SEQaContractInvalid, naming the file) when one cannot be used.
    def inventory(self) -> Optional[PersonaInventory]
        # INDEX_FILE read as UTF-8 YAML into PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory). None when it does not exist.
        # Raises SEPersonaStoreUnreadable when it cannot be read, parsed or validated.
    def write(self, personas: Sequence[QaPersona], inventory: PersonaInventory) -> List[Path]
        # Creates folder, then writes each persona to "&lt;id>.yaml" and the inventory to INDEX_FILE, as the UTF-8 bytes of dump(...) with "\n" line ends
        # (Path.write_bytes, never text mode). A file whose bytes are already the same is skipped.
        # Returns the paths actually written, sorted. Other files of the folder are left alone.
        # Raises SEPersonaStoreUnwritable on an OSError.
Errors come from hscaffold.module.qa.persona.exception.

### <a id="k15"></a>K15: PersonaRoster: validate against the specification IDs and keep ids stable

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K12](#k12) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/roster/__init__.py`
- `src/hscaffold/module/qa/persona/roster/roster.py`

**Done when:** `uv run pytest tests/module/qa/persona/roster -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/roster` and `uv run mypy src/hscaffold/module/qa/persona/roster` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Implement `PersonaRoster`. It validates the agent's raw records against E-F8-01 and the existing specification IDs, refusing each bad one by name while keeping the valid ones. It merges them with the records already written: ids never change, new personas are drafts, and vanished ones are retired. Specifications:
- UC-F8-01, main flow step 6, alternative flow 3, error flows 3 and 4, and acceptance criteria 2, 3 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- E-F8-01, fields and lifecycle (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).

Validate through T8.01's `FleetContract.load(data, source, known_ids)` (src/hscaffold/module/qa/contract/contract.py). QaPersona already raises SEQaPersonaUnknownSpecRef, which FleetContract turns into SEQaContractInvalid. Never redefine the model.

Log one WARNING per refusal, naming the persona and the count, never a value. Log an INFO line for the counts of valid, refused, added and retired. Follow AGENT.md: data in ClassVars, banners, docstrings.

The tests of K06 must pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.roster.roster`:

class PersonaRoster
    def __init__(self, known_ids: Sequence[str], contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None
        # Attributes: known_ids (List[str]), contract (FleetContract(ContractName.PERSONA) when None; hscaffold.module.qa.contract.contract), logger
    def validate(self, records: Sequence[Dict[str, JsonValue]]) -> Tuple[List[QaPersona], List[str]]
        # Validates each record with contract.load(record, source, known_ids). source is "persona &lt;name>", where name is the record's "id",
        # else its "spec-name", else "#&lt;position>" (1-based).
        # Returns (the valid personas in input order, one refusal message per refused record in input order).
        # A record the model refuses (SEQaContractInvalid: no spec-refs, an unknown ID such as UC-X9-99, any invalid field) is refused.
        # Its message is the error's cause, which names the persona and the refused ID.
        # A record that is not a mapping, or whose id repeats the id of an earlier valid record, is refused with a message that names it.
        # Logs one WARNING per refusal, and never raises for a refused record.
    def merge(self, drawn: Sequence[QaPersona], previous: Sequence[QaPersona]) -> Tuple[List[QaPersona], List[str], List[str]]
        # Returns (the personas to write, sorted by id; the added ids, sorted; the retired ids, sorted).
        # A drawn persona whose spec-name equals a previous persona's spec-name (compared stripped and case-folded), else whose id equals
        # a previous id, takes that previous id: an id never changes once written.
        # A matched drawn persona keeps the previous status when it is approved. Every other drawn persona is written as draft, whatever the agent wrote.
        # A previous persona that no drawn persona matches is kept with status retired. Its id is listed as retired unless it was already retired.
        # added lists the ids of the drawn personas that match no previous one.
        # The personas are rebuilt with model_copy(update=...), never mutated.
QaPersona of hscaffold.model.module.qa.persona.persona, PersonaStatus of hscaffold.model.module.qa.persona.enums.

### <a id="k16"></a>K16: PersonaTable: the plain table of personas and specification counts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K12](#k12) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/table/__init__.py`
- `src/hscaffold/module/qa/persona/table/table.py`

**Done when:** `uv run pytest tests/module/qa/persona/table -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/table` and `uv run mypy src/hscaffold/module/qa/persona/table` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Implement `PersonaTable`, which renders the plain table that `hscaffold qa personas` prints: one row per persona with its specification count. Specifications: UC-F8-01, main flow step 7 and 'Terminal screens' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md). Plain text only, no colour, since the full report screen is T8.06's. Follow AGENT.md (logger argument, a DEBUG line with the row count, banners, docstrings). The tests of K07 must pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.table.table`:

class PersonaTable
    HEADERS: ClassVar[Tuple[str, str, str, str, str]] = ("id", "spec-name", "kind", "status", "specs")
    SEPARATOR: ClassVar[str] = "  "
    def __init__(self, logger: Optional[Logger] = None) -> None
    def lines(self, personas: Sequence[QaPersona]) -> List[str]
        # A header line made of HEADERS, then one line per persona in the given order: id, spec-name, kind value, status value,
        # and the count of its spec-refs.
        # Each cell is left-aligned and padded to the widest cell of its column, the cells are joined by SEPARATOR, and trailing spaces are stripped.
        # Plain text, with no colour or box characters. Only the header line when personas is empty.
QaPersona of hscaffold.model.module.qa.persona.persona.

### <a id="k17"></a>K17: PersonaAgent: the read-only headless agent, its retry and its denied reads

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K08](#k08), [K12](#k12) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/agent/__init__.py`
- `src/hscaffold/module/qa/persona/agent/agent.py`

**Done when:** `uv run pytest tests/module/qa/persona/agent -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/agent` and `uv run mypy src/hscaffold/module/qa/persona/agent` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Implement `PersonaAgent`. It starts the read-only agent through the AI coding tool adapter's headless mode on the exported specifications, and reads its YAML answer. On an invalid answer it retries once with the parse error, then reports `agent-output-invalid`. It logs each read the tool denied. Specifications:
- UC-F8-01, main flow steps 3 to 5, alternative flow 2, error flows 2 and 5, 'AI involvement', and acceptance criteria 6 and 8 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).

Model it on TicketAgent (src/hscaffold/module/ticket/agent/agent.py) and HeadlessProposalAgent (src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py). Build the run only through `AgentRunFactory` and run it with `await run.execute()`. Never construct AgentRun directly (runnable-factory convention).

The prompt lives in a ClassVar, like HeadlessProposalAgent's. It says to:
- read only the working folder's specification files;
- never read code, invent a role or search the web;
- list the indirect personas with kind: indirect;
- answer with one YAML mapping `personas` plus `denied`.

Never log the prompt or the answer. Log a WARNING per denied path, an ERROR before raising, and an INFO line when done.

The tests of K08 must pass; they use the stand-in adapter of K04 (tests/module/qa/persona/fake/adapter.py).

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.agent.agent`:

class PersonaAgent
    TASK_ID: ClassVar[str] = "qa-personas"
    TIER: ClassVar[AgentTier] = AgentTier.MID          # hscaffold.model.extension.adapter.ai.run.enums
    TIMEOUT_S: ClassVar[int] = 1800
    ATTEMPTS_MAX: ClassVar[int] = 2
    PERSONAS_KEY: ClassVar[str] = "personas"
    DENIED_KEY: ClassVar[str] = "denied"
    INVALID_REPORT: ClassVar[str] = "agent-output-invalid"
    PROMPT: ClassVar[str]   # Read only the specification files of the working folder. Never read code, never invent a role the specifications
                            # do not state, never search the web. Answer with one YAML mapping: "personas", a list of E-F8-01 records with
                            # kebab-case keys (id, spec-name, spec-refs, kind, surfaces, skill, language, device, vocabulary, never-does,
                            # habits, priority, status), indirect personas marked kind: indirect; and "denied", the paths of every read that was refused.
    RETRY: ClassVar[str]    # PROMPT followed by the parse error of the previous answer, through an {error} placeholder
    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None
        # Attributes: adapter (AiToolAdapter of hscaffold.extension.adapter.ai.tool), attempts (int, 0), denied (List[str], []), logger
    def parse(self, text: str) -> List[Dict[str, JsonValue]]
        # Reads the answer: a YAML mapping whose "personas" is a list of mappings (missing or not a list: refused), and an optional "denied" list of strings.
        # "denied" is stored in self.denied and logged, one WARNING per path, naming the path ("Denied a read outside the specifications: %s.").
        # Raises SEPersonaOutputInvalid (hscaffold.module.qa.persona.exception) when the text is not YAML or not that shape.
        # Its cause names the parse error and never quotes the text.
    async def draw(self, folder: Path) -> List[Dict[str, JsonValue]]
        # Runs one AgentRun: AgentRunFactory(adapter, request).create() (hscaffold.engine.orchestrator.run.agent.factory.factory), then await run.execute().
        # The request is AgentRequest(task_id=TASK_ID, tier=TIER, prompt=PROMPT, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S).
        # It parses run.result.output.text. A run whose result is None, or whose status is not AgentStatus.DONE, counts as an invalid answer.
        # On an invalid answer it runs once more, with RETRY filled with the parse error.
        # After ATTEMPTS_MAX invalid answers it logs ERROR and raises SEPersonaOutputInvalid, whose cause contains INVALID_REPORT.
        # The engine's errors (SEAgentUnavailable for a tool without headless mode, SEAgentTimeout, SEAgentOutputUnreadable) propagate unchanged.
        # The prompt and the answer are never logged.

Test helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:
class StandInPersonaAdapter(AiToolAdapter)
    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None
    def calls(self) -> int
    def prompts(self) -> List[str]
    def worktrees(self) -> List[str]

### <a id="k18"></a>K18: PersonaFlow: draw, validate, write and print the personas

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K09](#k09), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/persona/flow.py`

**Done when:** `uv run pytest tests/module/qa/persona -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona` and `uv run mypy src/hscaffold/module/qa/persona` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Implement `PersonaFlow`, the module entry point of UC-F8-01, which puts together SpecBundle, PersonaStore, PersonaAgent, PersonaRoster and PersonaTable. Specifications:
- UC-F8-01, all flows and the eight acceptance criteria of docs/tickets/T8.02/TICKET.md (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).
- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).
- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).
- Platforms (docs/specs/05-non-functional/platforms.md).

Subclass LifecycleFlow (src/hscaffold/module/lifecycle/flow.py) as SpecFlow does (src/hscaffold/module/spec/flow.py). Use its `_load_config()` and `self.console.write(...)`. Pick the adapter as TicketAgent.adapter_for does, with AdapterLookup.

The agent's coroutine runs through `asyncio.run` inside a private helper; `personas()` stays sync. The temporary export is a `tempfile.TemporaryDirectory`, removed even on failure.

The specifications folder is fixed at `docs/specs` (SpecFlow.DEFAULT_FOLDER) and the personas folder at `qa/personas`, the Proposed default of `qa.personas-dir`. No configuration key is added, because the config model is held by T3.37.

Never log a record's values or the prompt. Log INFO for what was written, DEBUG for decisions, and ERROR before raising.

The tests of K09 must pass, and the tests of K03 to K08 must still pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.flow`:

class PersonaFlow(LifecycleFlow)   # LifecycleFlow of hscaffold.module.lifecycle.flow
    COMMAND: ClassVar[str] = "qa personas"
    MODULE_KEY: ClassVar[str] = "modules.qa"
    MODULE_LINE: ClassVar[str] = "qa: true"
    SPECS_FOLDER: ClassVar[str] = "docs/specs"
    PERSONAS_FOLDER: ClassVar[str] = "qa/personas"
    def __init__(self, roots: ScopeRoots, dry_run: bool = False, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
        # Calls super().__init__(roots, AiToolScope.PROJECT, console).
        # Attributes: root (roots.project), dry_run, adapter, lookup (AdapterLookup() when None), console, logger.
        # Imports: ScopeRoots of hscaffold.model.module.lifecycle.root.roots, AdapterLookup of hscaffold.extension.adapter.lookup.lookup,
        # TerminalConsole of hscaffold.core.terminal.output.console.console, AiToolScope of hscaffold.model.core.config.ai.tool.enums.
    def personas(self) -> ExitCode
        # 1. config = self._load_config(). When config.modules.qa is false: log ERROR and raise SEPersonaModuleOff(cause naming MODULE_KEY and harness.yaml,
        #    action naming the line MODULE_LINE to add under modules). No agent runs and nothing is written.
        # 2. bundle = SpecBundle(root / SPECS_FOLDER): ids = bundle.ids(), checksum = bundle.checksum(). Raises SEPersonaSpecsMissing.
        # 3. store = PersonaStore(root / PERSONAS_FOLDER): previous = store.records(), index = store.inventory().
        # 4. When index is not None, index.checksum == checksum and previous is not empty: print PersonaTable().lines(previous) and a line saying
        #    the specifications are unchanged, start no agent, write nothing, and return ExitCode.SUCCESS.
        # 5. The adapter is the one given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT).
        #    When there is none, raise SEPersonaToolMissing.
        # 6. bundle.export(...) into a tempfile.TemporaryDirectory outside the project (always removed), then
        #    records = asyncio.run(PersonaAgent(adapter).draw(export)).
        #    SEPersonaOutputInvalid and the engine's agent errors propagate, and the previous records are left untouched.
        # 7. valid, refusals = PersonaRoster(ids).validate(records), then personas, added, retired = roster.merge(valid, previous).
        # 8. Print through self.console.write(...) each line of PersonaTable().lines(personas), then the added and the retired ids.
        # 9. When not dry_run: store.write(personas, PersonaInventory(checksum=checksum, personas=[p.id for p in personas])).
        #    When dry_run: write nothing and print that nothing was written.
        # 10. Print each refusal. Return ExitCode.FAILURE when there is at least one refusal, else ExitCode.SUCCESS.
It uses SpecBundle (hscaffold.module.qa.persona.bundle.bundle), PersonaStore (hscaffold.module.qa.persona.store.store), PersonaAgent (hscaffold.module.qa.persona.agent.agent),
PersonaRoster (hscaffold.module.qa.persona.roster.roster), PersonaTable (hscaffold.module.qa.persona.table.table), PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory),
the errors of hscaffold.module.qa.persona.exception, and ExitCode of hscaffold.core.exception.enums.

Test helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:
class StandInPersonaAdapter(AiToolAdapter)
    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None
    def calls(self) -> int
    def prompts(self) -> List[str]
    def worktrees(self) -> List[str]

### <a id="k19"></a>K19: The qa command group, hscaffold qa personas, and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K10](#k10), [K18](#k18) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/qa/__init__.py`
- `src/hscaffold/command/qa/qa.py`
- `src/hscaffold/command/qa/personas.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command/qa tests/command/test_hscaffold.py -n 2` passes. `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the command line `hscaffold qa personas [--dry-run]`. Specifications:
- UC-F8-01, 'Trigger' and 'Commands and configuration': the command name is Proposed (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- Repository layout (docs/specs/03-technical/repository-layout.md).

AGENT.md's reversed rule applies: Typer only in `command/`, and a command class holds no logic (no branch, loop, try, with or comprehension) and calls a module.

What to build:
- `QaCommand` in `command/qa/qa.py`: the `qa` group, built like TelemetryCommand (src/hscaffold/command/telemetry/telemetry.py). The sibling tickets T8.04 (`qa doctor`) and T8.07 (`qa replay`) will add their commands to it.
- `QaPersonasCommand` in `command/qa/personas.py`: subclass LifecycleCommand (src/hscaffold/command/lifecycle/lifecycle.py), as the spec and lifecycle commands do.
- In src/hscaffold/command/hscaffold.py: import QaCommand, call `QaCommand().register(app)` after the telemetry group, and add the qa group to the Returns docstring of `application()`.

That file is held by the open ticket T7.01: this task starts only once T7.01 has merged (the start rule of TKT-16). Change nothing else in it.

The tests of K10 must pass, and tests/command/test_hscaffold.py must still pass.

Interface (the tests and the code meet on it): Module `hscaffold.command.qa.qa`:

class QaCommand
    NAME: ClassVar[str] = "qa"
    HELP: ClassVar[str] = "Run the QA persona fleet of this project."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def register(self, app: typer.Typer) -> None
        # Creates group = typer.Typer(name=NAME, help=HELP, no_args_is_help=True), calls QaPersonasCommand().register(group),
        # then app.add_typer(group, name=NAME, help=HELP). Holds no logic.

Module `hscaffold.command.qa.personas`:

class QaPersonasCommand(LifecycleCommand)   # LifecycleCommand of hscaffold.command.lifecycle.lifecycle (register(app), _roots(), _leave(ctx, code))
    NAME: ClassVar[str] = "personas"
    HELP: ClassVar[str] = "Draw the personas of the product from its specifications."
    DRY_RUN_HELP: ClassVar[str] = "Print the inventory and write nothing."
    def callback(self) -> Callable[..., None]   # returns self.personas
    def personas(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=QaPersonasCommand.DRY_RUN_HELP)] = False) -> None
        # self._leave(ctx, PersonaFlow(self._roots(), dry_run=dry_run).personas()). No branch, loop, try, with or comprehension.

`hscaffold.command.hscaffold.HscaffoldCommand.application()` calls `QaCommand().register(app)` after the telemetry group, and its docstring's Returns names the qa group.
The SE errors of PersonaFlow (hscaffold.module.qa.persona.flow) reach ErrorReport, which exits with 1 and prints the cause and the action.

### <a id="k20"></a>K20: READMEs and graphs of module/qa, model/module/qa and command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/README.md`
- `src/hscaffold/module/qa/.graphify/`
- `src/hscaffold/model/module/qa/README.md`
- `src/hscaffold/model/module/qa/.graphify/`
- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.

**Brief:**

Update the READMEs of the three folders whose code this ticket changes, following TKT-29 and the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, a Mermaid diagram, and a fresh graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

1. src/hscaffold/module/qa/README.md:
   - Mark T8.02 as built in the roadmap table, and update the status note and badges.
   - Add a section on how the personas are drawn: the module-off check; SpecBundle's IDs, checksum and export; PersonaAgent's read-only headless run, its one retry and `agent-output-invalid`; the logging of denied reads; PersonaRoster's refusals and stable ids (draft, approved kept, retired); PersonaStore's byte-identical writes of `qa/personas/<id>.yaml` and `index.yaml`; the unchanged-checksum path; the dry run; the exit codes.
   - Add a Mermaid flowchart that follows UC-F8-01's, and the persona/ tree in Structure.
2. src/hscaffold/model/module/qa/README.md: add PersonaInventory (index.yaml) and its exceptions.
3. src/hscaffold/command/README.md: add the `qa` group and `hscaffold qa personas [--dry-run]`, with its exit codes. This file and its .graphify/ are held by the open tickets T3.37 and T7.01, so this task runs only after both have merged.

Cite, as links from each README:
- UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)
- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)

State the Proposed items as Proposed: the command name, `qa.personas-dir` defaulting to `qa/personas`, index.yaml and agent-output-invalid. Leave the container READMEs (src/hscaffold/README.md, src/hscaffold/module/README.md, src/hscaffold/model/README.md) alone: `ticket_tree.py integrate` redraws them. British English, no em dash. Never edit docs/specs/.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the PersonaInventory model (index.yaml)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/persona/inventory/test_inventory.py"
    ],
    "brief": "Write the tests of the new model `PersonaInventory`, which holds `<qa.personas-dir>/index.yaml`: the inventory of the personas and the checksum of the specification bundle they were drawn from. Specifications: UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md, 'Files written': index.yaml with the specification bundle checksum, Proposed) and E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md, 'Where it is stored'). Layout: docs/specs/03-technical/repository-layout.md. Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): plain UTF-8 YAML.\n\nWrite one class `TestPersonaInventory` in tests/model/module/qa/persona/inventory/test_inventory.py with the six tests AGENT.md requires of every model:\n- `test_defaults`: personas defaults to [].\n- `test_full_valid_construction`: build it from kebab-case keys.\n- `test_none_becomes_the_default`: personas None becomes [].\n- `test_rejects_bad_values`: parametrised. Each case asserts the exact exception (`SEPersonaInventoryInvalidChecksum` or `SEPersonaInventoryInvalidPersonas`). Cover an upper-case checksum, a short one, None, an int, a bool, an empty string, a non-list personas value, a non-slug id, a bool item and a duplicate id.\n- `test_rejects_unknown_keys`: pydantic ValidationError.\n- `test_round_trip`: model_dump(by_alias=True) then model_validate gives an equal model.\n\nAlso assert that personas comes back sorted. Use real values: a checksum is 64 lower-case hex characters, for example hashlib.sha256(b'x').hexdigest(). No unittest.mock, no __init__.py, no docstrings needed. Follow AGENT.md 'Tests'.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.qa.persona.inventory.inventory` (package `src/hscaffold/model/module/qa/persona/inventory/`):\n\nclass PersonaInventory(QaModel)  # QaModel of hscaffold.model.module.qa.model: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, serialize_by_alias\n    CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    checksum: str = Field(description=\"The SHA-256 checksum, in lower-case hexadecimal, of the specification bundle the personas were drawn from.\")\n    personas: List[str] = Field(default_factory=list, description=\"The ids of the personas of the inventory, sorted.\")\n\n    @field_validator(\"checksum\", mode=\"before\")\n    def validate_checksum(cls, value: JsonValue) -> str\n        # A string, stripped, that matches CHECKSUM_PATTERN. Anything else (None, bool, int, empty, upper case, wrong length) raises\n        # SEPersonaInventoryInvalidChecksum(\"Invalid checksum: {value!r}.\", \"Must be a SHA-256 checksum in lower-case hexadecimal.\")\n    @field_validator(\"personas\", mode=\"before\")\n    def validate_personas(cls, value: JsonValue) -> List[str]\n        # None becomes []. A list (or tuple) of distinct strings matching QaModel.SLUG_PATTERN is returned sorted.\n        # A non-list, a non-slug item, a bool item or a duplicate raises\n        # SEPersonaInventoryInvalidPersonas(\"Invalid personas: {value!r}.\", \"Must be a list of distinct persona ids.\")\n\nYAML and JSON keys: `checksum`, `personas`.\n\nModule `hscaffold.model.module.qa.persona.inventory.exception` re-exports, in a sorted `__all__`, the classes of `persona_inventory_exceptions.py`:\nclass SEInvalidPersonaInventoryException(SEInvalidModelException)  # SEInvalidModelException of hscaffold.core.exception\nclass SEPersonaInventoryInvalidChecksum(SEInvalidPersonaInventoryException)\nclass SEPersonaInventoryInvalidPersonas(SEInvalidPersonaInventoryException)\nEach is raised as SEXxx(cause: str, action: str), like the other QA model exceptions.",
    "done_when": "`uv run pytest tests/model/module/qa/persona/inventory --collect-only -q` collects the six tests of TestPersonaInventory, failing only on the import of the module K11 creates. `uv run ruff check tests/model/module/qa/persona/inventory` passes.",
    "interface": "Module `hscaffold.model.module.qa.persona.inventory.inventory` (package `src/hscaffold/model/module/qa/persona/inventory/`):\n\nclass PersonaInventory(QaModel)  # QaModel of hscaffold.model.module.qa.model: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, serialize_by_alias\n    CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    checksum: str = Field(description=\"The SHA-256 checksum, in lower-case hexadecimal, of the specification bundle the personas were drawn from.\")\n    personas: List[str] = Field(default_factory=list, description=\"The ids of the personas of the inventory, sorted.\")\n\n    @field_validator(\"checksum\", mode=\"before\")\n    def validate_checksum(cls, value: JsonValue) -> str\n        # A string, stripped, that matches CHECKSUM_PATTERN. Anything else (None, bool, int, empty, upper case, wrong length) raises\n        # SEPersonaInventoryInvalidChecksum(\"Invalid checksum: {value!r}.\", \"Must be a SHA-256 checksum in lower-case hexadecimal.\")\n    @field_validator(\"personas\", mode=\"before\")\n    def validate_personas(cls, value: JsonValue) -> List[str]\n        # None becomes []. A list (or tuple) of distinct strings matching QaModel.SLUG_PATTERN is returned sorted.\n        # A non-list, a non-slug item, a bool item or a duplicate raises\n        # SEPersonaInventoryInvalidPersonas(\"Invalid personas: {value!r}.\", \"Must be a list of distinct persona ids.\")\n\nYAML and JSON keys: `checksum`, `personas`.\n\nModule `hscaffold.model.module.qa.persona.inventory.exception` re-exports, in a sorted `__all__`, the classes of `persona_inventory_exceptions.py`:\nclass SEInvalidPersonaInventoryException(SEInvalidModelException)  # SEInvalidModelException of hscaffold.core.exception\nclass SEPersonaInventoryInvalidChecksum(SEInvalidPersonaInventoryException)\nclass SEPersonaInventoryInvalidPersonas(SEInvalidPersonaInventoryException)\nEach is raised as SEXxx(cause: str, action: str), like the other QA model exceptions.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the persona error family",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/exception/test_persona_errors.py"
    ],
    "brief": "Write the tests of the new error family of drawing the personas, `SEPersonaError` and its subclasses, in tests/module/qa/persona/exception/test_persona_errors.py. Model them on tests/module/qa/exception/test_qa_errors.py. Specifications: UC-F8-01, error flows and alternative flow 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n\nWrite one class `TestPersonaErrors`. It checks that every class is re-exported by `hscaffold.module.qa.persona.exception` with a sorted `__all__`, and that each subclass derives from `SEPersonaError`, which derives from `SEQaError`. Check that each has `EXIT_CODE == ExitCode.FAILURE`, and that `cause` and `action` are kept as given. Use pytest.mark.parametrize over the six subclasses. No unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.exception.persona_errors`, re-exported by `hscaffold.module.qa.persona.exception` in a sorted `__all__`. The package `hscaffold.module.qa.persona` is created with an empty `__init__.py`.\n\nclass SEPersonaError(SEQaError)  # SEQaError of hscaffold.module.qa.exception; base of every error of drawing the personas\n    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE   # ExitCode of hscaffold.core.exception.enums\nclass SEPersonaModuleOff(SEPersonaError)        # EXIT_CODE = ExitCode.FAILURE; the qa module is not on under modules in harness.yaml\nclass SEPersonaOutputInvalid(SEPersonaError)    # EXIT_CODE = ExitCode.FAILURE; the agent's answer is still not valid YAML after its retry (agent-output-invalid)\nclass SEPersonaSpecsMissing(SEPersonaError)     # EXIT_CODE = ExitCode.FAILURE; the specifications folder is missing\nclass SEPersonaStoreUnreadable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; an existing persona record or index.yaml cannot be read, parsed or validated\nclass SEPersonaStoreUnwritable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; a persona record or index.yaml cannot be written\nclass SEPersonaToolMissing(SEPersonaError)      # EXIT_CODE = ExitCode.FAILURE; harness.yaml lists no AI coding tool\nEach is raised as SEXxx(cause: str, action: str) and keeps `.cause` and `.action`, as SEQaContractInvalid does.",
    "done_when": "`uv run pytest tests/module/qa/persona/exception --collect-only -q` collects TestPersonaErrors, failing only on the import of the package K12 creates. `uv run ruff check tests/module/qa/persona/exception` passes.",
    "interface": "Module `hscaffold.module.qa.persona.exception.persona_errors`, re-exported by `hscaffold.module.qa.persona.exception` in a sorted `__all__`. The package `hscaffold.module.qa.persona` is created with an empty `__init__.py`.\n\nclass SEPersonaError(SEQaError)  # SEQaError of hscaffold.module.qa.exception; base of every error of drawing the personas\n    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE   # ExitCode of hscaffold.core.exception.enums\nclass SEPersonaModuleOff(SEPersonaError)        # EXIT_CODE = ExitCode.FAILURE; the qa module is not on under modules in harness.yaml\nclass SEPersonaOutputInvalid(SEPersonaError)    # EXIT_CODE = ExitCode.FAILURE; the agent's answer is still not valid YAML after its retry (agent-output-invalid)\nclass SEPersonaSpecsMissing(SEPersonaError)     # EXIT_CODE = ExitCode.FAILURE; the specifications folder is missing\nclass SEPersonaStoreUnreadable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; an existing persona record or index.yaml cannot be read, parsed or validated\nclass SEPersonaStoreUnwritable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; a persona record or index.yaml cannot be written\nclass SEPersonaToolMissing(SEPersonaError)      # EXIT_CODE = ExitCode.FAILURE; harness.yaml lists no AI coding tool\nEach is raised as SEXxx(cause: str, action: str) and keeps `.cause` and `.action`, as SEQaContractInvalid does.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of SpecBundle: specification IDs, checksum and export",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/bundle/test_bundle.py"
    ],
    "brief": "Write the tests of `SpecBundle`. It lists the specification IDs of a project, computes the checksum of the specification bundle and exports the specification files, and only them, to the folder the read-only agent reads. Specifications:\n- UC-F8-01, main flow steps 2 and 3 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- BR-F8-01, the fleet never sees the code (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): the same checksum whatever the line ends.\n\nIn tmp_path, build a small specifications folder whose pages SpecTree recognises: a user persona page such as `01-users/personas/u01-field-technician.md`, a use case such as `02-functional/f01-orders/use-cases/uc-f1-01-place-an-order.md`, a README and a hidden `.cache/` file. Read the patterns of src/hscaffold/module/spec/tree/tree.py and the existing tests of tests/module/spec/ for valid page names and contents.\n\nWrite one class `TestSpecBundle` covering:\n- `ids()` returns the sorted distinct IDs (U01, UC-F1-01).\n- `files()` leaves out the hidden folder and is sorted.\n- `checksum()` is 64 lower-case hex characters and stable across two calls.\n- The checksum is unchanged when a file's `\\n` are written as `\\r\\n`, and changes when a page's text or name changes.\n- `export(target)` copies exactly `files()` at the same relative paths and returns target.\n- Each method raises `SEPersonaSpecsMissing` for a missing folder.\n\nNo unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.bundle.bundle`:\n\nclass SpecBundle\n    HIDDEN: ClassVar[str] = \".\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # attributes: folder (Path), logger (Logger)\n    def files(self) -> List[Path]\n        # Every regular file below folder, sorted by its path relative to folder in POSIX form. Files below a folder whose name starts with HIDDEN are left out.\n        # Raises SEPersonaSpecsMissing (hscaffold.module.qa.persona.exception) when folder is not a directory.\n    def ids(self) -> List[str]\n        # The sorted, distinct specification IDs of the folder: a SpecTree(folder) (hscaffold.module.spec.tree.tree.SpecTree)\n        # with every path of tree.paths() added through tree.add(path), then the keys of tree.by_id.\n        # Raises SEPersonaSpecsMissing when folder is not a directory.\n    def checksum(self) -> str\n        # Lower-case hexadecimal SHA-256. For each file of files() in order, it hashes the relative POSIX path encoded in UTF-8, b\"\\0\",\n        # the file's bytes with every b\"\\r\\n\" turned into b\"\\n\", then b\"\\0\".\n        # The same files give the same checksum on Windows, macOS and Linux. Any change of a path or a content changes it.\n        # Raises SEPersonaSpecsMissing.\n    def export(self, target: Path) -> Path\n        # Copies every file of files() below target at the same relative path, creating target and its folders, and returns target.\n        # Nothing else of the project is copied. Raises SEPersonaSpecsMissing.",
    "done_when": "`uv run pytest tests/module/qa/persona/bundle --collect-only -q` collects TestSpecBundle, failing only on the import of the module K13 creates. `uv run ruff check tests/module/qa/persona/bundle` passes.",
    "interface": "Module `hscaffold.module.qa.persona.bundle.bundle`:\n\nclass SpecBundle\n    HIDDEN: ClassVar[str] = \".\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # attributes: folder (Path), logger (Logger)\n    def files(self) -> List[Path]\n        # Every regular file below folder, sorted by its path relative to folder in POSIX form. Files below a folder whose name starts with HIDDEN are left out.\n        # Raises SEPersonaSpecsMissing (hscaffold.module.qa.persona.exception) when folder is not a directory.\n    def ids(self) -> List[str]\n        # The sorted, distinct specification IDs of the folder: a SpecTree(folder) (hscaffold.module.spec.tree.tree.SpecTree)\n        # with every path of tree.paths() added through tree.add(path), then the keys of tree.by_id.\n        # Raises SEPersonaSpecsMissing when folder is not a directory.\n    def checksum(self) -> str\n        # Lower-case hexadecimal SHA-256. For each file of files() in order, it hashes the relative POSIX path encoded in UTF-8, b\"\\0\",\n        # the file's bytes with every b\"\\r\\n\" turned into b\"\\n\", then b\"\\0\".\n        # The same files give the same checksum on Windows, macOS and Linux. Any change of a path or a content changes it.\n        # Raises SEPersonaSpecsMissing.\n    def export(self, target: Path) -> Path\n        # Copies every file of files() below target at the same relative path, creating target and its folders, and returns target.\n        # Nothing else of the project is copied. Raises SEPersonaSpecsMissing.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Stand-in AI tool adapter for the persona tests",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/fake/adapter.py"
    ],
    "brief": "Write the test helper `StandInPersonaAdapter`, a real `AiToolAdapter` subclass. It lets the tests of the persona agent, the flow and the command run the headless path of REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) without a real AI tool and without unittest.mock. It serves UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md), main flow step 3 and error flows 2 and 5.\n\nThe tests of the agent, the flow and the command are written in the same wave as this helper, against the interface below, so keep it exactly: module path, class name, constructor and methods.\n\nModel it on tests/module/lifecycle/echo.py (EchoAdapter) and on how `AgentRun` (src/hscaffold/engine/orchestrator/run/agent/agent.py) uses an adapter: check_available, lacks, headless_command, read_output.\n\nEach run must be a real child process, `[sys.executable, \"-c\", <code held in a ClassVar>, <folder>]`, started in `request.worktree`. The child process:\n- reads the prompt on stdin;\n- appends the prompt and its working folder to files of `folder`;\n- increments a run counter there;\n- prints the next answer of `answers`, the last one repeated.\n\nOverride `read_output` to return `AgentOutput(text=stdout)`. Override `check_available` to report the tool installed, with the headless mode given. Keep everything in one class in one file (AGENT.md: one class per file, nothing at module level but imports, the class and `__all__`). The helper holds no test. tests/ has no __init__.py.\n\nInterface (the tests and the code meet on it): Module `tests.module.qa.persona.fake.adapter` (test helper, no test in it):\n\nclass StandInPersonaAdapter(AiToolAdapter)  # hscaffold.extension.adapter.ai.tool.AiToolAdapter, a real adapter subclass\n    ID: ClassVar[str] = \"claude-code\"\n    DISPLAY_NAME: ClassVar[str] = \"Stand-in\"\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n        # answers: the texts the tool prints, one per run, the last one repeated.\n        # folder: a folder of the test where the stand-in keeps its answers, its run count, and the prompts and working folders it received.\n        # headless: False makes check_available report a tool without headless mode.\n    def calls(self) -> int          # the number of runs so far\n    def prompts(self) -> List[str]  # the prompts received on standard input, in run order\n    def worktrees(self) -> List[str]  # the working folders of the runs, in run order\n    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  # AgentOutput(text=stdout)\n    async def check_available(self) -> ToolAvailability  # installed, with the headless mode given\nEach run is a real child process, [sys.executable, \"-c\", <code>, <folder>], built by headless_command and started by AgentRun in request.worktree. It records its prompt and working folder in folder, then prints the next answer.",
    "done_when": "`uv run python -c \"import sys; sys.path.insert(0, '.'); from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter\"` succeeds. `uv run ruff check tests/module/qa/persona/fake` passes. `uv run pytest tests/convention -n 2` passes for the new file.",
    "interface": "Module `tests.module.qa.persona.fake.adapter` (test helper, no test in it):\n\nclass StandInPersonaAdapter(AiToolAdapter)  # hscaffold.extension.adapter.ai.tool.AiToolAdapter, a real adapter subclass\n    ID: ClassVar[str] = \"claude-code\"\n    DISPLAY_NAME: ClassVar[str] = \"Stand-in\"\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n        # answers: the texts the tool prints, one per run, the last one repeated.\n        # folder: a folder of the test where the stand-in keeps its answers, its run count, and the prompts and working folders it received.\n        # headless: False makes check_available report a tool without headless mode.\n    def calls(self) -> int          # the number of runs so far\n    def prompts(self) -> List[str]  # the prompts received on standard input, in run order\n    def worktrees(self) -> List[str]  # the working folders of the runs, in run order\n    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput  # AgentOutput(text=stdout)\n    async def check_available(self) -> ToolAvailability  # installed, with the headless mode given\nEach run is a real child process, [sys.executable, \"-c\", <code>, <folder>], built by headless_command and started by AgentRun in request.worktree. It records its prompt and working folder in folder, then prints the next answer.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of PersonaStore: records, index and byte-identical writes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/store/test_store.py"
    ],
    "brief": "Write the tests of `PersonaStore`, which reads and writes the persona records `<qa.personas-dir>/<id>.yaml` and `index.yaml`. Specifications:\n- UC-F8-01, 'Files written', alternative flow 3 and acceptance criteria 1 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- E-F8-01, format and storage (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): UTF-8 with `\\n` line ends, identical on the three systems.\n\nBuild real `QaPersona` models (hscaffold.model.module.qa.persona.persona) from kebab-case dicts. Use the T8.01 example src/hscaffold/module/qa/contract/example/persona.json as a template. Build a real `PersonaInventory`.\n\nWrite one class `TestPersonaStore` covering:\n- `dump` gives kebab-case keys in field order and the same text twice.\n- `write` creates the folder, writes `<id>.yaml` per persona and `index.yaml`, with no `\\r` in the bytes, and returns the written paths sorted.\n- A second `write` of the same data writes nothing (returns []), and the files' bytes and mtimes are unchanged.\n- `write` leaves an extra existing record alone.\n- `records()` reads them back sorted by id, ignores index.yaml, and returns [] for a missing folder.\n- `inventory()` reads index.yaml back, and returns None when it is missing.\n- `records()` raises `SEPersonaStoreUnreadable` for a record that is no YAML and for one the model refuses.\n- `inventory()` raises it for an invalid index.\n- `write` raises `SEPersonaStoreUnwritable` when the folder path is a file.\n\nNo unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.store.store`:\n\nclass PersonaStore\n    INDEX_FILE: ClassVar[str] = \"index.yaml\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: folder (Path, the personas folder), logger, and contract (FleetContract, FleetContract(ContractName.PERSONA) when None;\n        # FleetContract of hscaffold.module.qa.contract.contract, ContractName of hscaffold.model.module.qa.enums).\n    def dump(self, model: QaModel) -> str\n        # The YAML text of a model: yaml.safe_dump(model.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=False, allow_unicode=True, default_flow_style=False).\n        # Kebab-case keys in field order, \"\\n\" line ends, the same text for the same model.\n    def records(self) -> List[QaPersona]\n        # Every *.yaml file of folder but INDEX_FILE, read with contract.read(path) (IDs not checked), sorted by id. [] when folder does not exist.\n        # Raises SEPersonaStoreUnreadable (from SEQaContractUnreadable or SEQaContractInvalid, naming the file) when one cannot be used.\n    def inventory(self) -> Optional[PersonaInventory]\n        # INDEX_FILE read as UTF-8 YAML into PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory). None when it does not exist.\n        # Raises SEPersonaStoreUnreadable when it cannot be read, parsed or validated.\n    def write(self, personas: Sequence[QaPersona], inventory: PersonaInventory) -> List[Path]\n        # Creates folder, then writes each persona to \"<id>.yaml\" and the inventory to INDEX_FILE, as the UTF-8 bytes of dump(...) with \"\\n\" line ends\n        # (Path.write_bytes, never text mode). A file whose bytes are already the same is skipped.\n        # Returns the paths actually written, sorted. Other files of the folder are left alone.\n        # Raises SEPersonaStoreUnwritable on an OSError.\nErrors come from hscaffold.module.qa.persona.exception.",
    "done_when": "`uv run pytest tests/module/qa/persona/store --collect-only -q` collects TestPersonaStore, failing only on the imports of the modules K11, K12 and K14 create. `uv run ruff check tests/module/qa/persona/store` passes.",
    "interface": "Module `hscaffold.module.qa.persona.store.store`:\n\nclass PersonaStore\n    INDEX_FILE: ClassVar[str] = \"index.yaml\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: folder (Path, the personas folder), logger, and contract (FleetContract, FleetContract(ContractName.PERSONA) when None;\n        # FleetContract of hscaffold.module.qa.contract.contract, ContractName of hscaffold.model.module.qa.enums).\n    def dump(self, model: QaModel) -> str\n        # The YAML text of a model: yaml.safe_dump(model.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=False, allow_unicode=True, default_flow_style=False).\n        # Kebab-case keys in field order, \"\\n\" line ends, the same text for the same model.\n    def records(self) -> List[QaPersona]\n        # Every *.yaml file of folder but INDEX_FILE, read with contract.read(path) (IDs not checked), sorted by id. [] when folder does not exist.\n        # Raises SEPersonaStoreUnreadable (from SEQaContractUnreadable or SEQaContractInvalid, naming the file) when one cannot be used.\n    def inventory(self) -> Optional[PersonaInventory]\n        # INDEX_FILE read as UTF-8 YAML into PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory). None when it does not exist.\n        # Raises SEPersonaStoreUnreadable when it cannot be read, parsed or validated.\n    def write(self, personas: Sequence[QaPersona], inventory: PersonaInventory) -> List[Path]\n        # Creates folder, then writes each persona to \"<id>.yaml\" and the inventory to INDEX_FILE, as the UTF-8 bytes of dump(...) with \"\\n\" line ends\n        # (Path.write_bytes, never text mode). A file whose bytes are already the same is skipped.\n        # Returns the paths actually written, sorted. Other files of the folder are left alone.\n        # Raises SEPersonaStoreUnwritable on an OSError.\nErrors come from hscaffold.module.qa.persona.exception.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of PersonaRoster: validation, refusals, stable ids, added and retired",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/roster/test_roster.py"
    ],
    "brief": "Write the tests of `PersonaRoster`, which validates the agent's records against the specification IDs and merges them with the records already written. Specifications:\n- UC-F8-01, main flow step 6, alternative flow 3, error flows 3 and 4, and acceptance criteria 2, 3 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- E-F8-01, fields and lifecycle (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n\nUse raw kebab-case dict records, as the agent would send them, and real `QaPersona` models.\n\nWrite one class `TestPersonaRoster` covering validate:\n- A valid record passes.\n- A record citing `UC-X9-99`, absent from known_ids, is refused. Its message names both the persona's id and `UC-X9-99`, and the valid records of the same batch are still returned.\n- A record with `spec-refs: []` is refused.\n- A record with no id is named by its spec-name, and one with neither by `#<position>`.\n- A non-mapping record is refused.\n- A duplicate id is refused.\n- validate never raises.\n\nAnd covering merge:\n- New personas are added and written as draft, even if the agent said approved.\n- A drawn persona with the same spec-name (any case or spacing) as a previous one keeps the previous id.\n- A previous approved persona stays approved.\n- A previous persona no longer drawn is kept with status retired and listed as retired.\n- An already retired one is not listed again.\n- The returned personas are sorted by id, and added and retired are sorted.\n\nNo unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.roster.roster`:\n\nclass PersonaRoster\n    def __init__(self, known_ids: Sequence[str], contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: known_ids (List[str]), contract (FleetContract(ContractName.PERSONA) when None; hscaffold.module.qa.contract.contract), logger\n    def validate(self, records: Sequence[Dict[str, JsonValue]]) -> Tuple[List[QaPersona], List[str]]\n        # Validates each record with contract.load(record, source, known_ids). source is \"persona <name>\", where name is the record's \"id\",\n        # else its \"spec-name\", else \"#<position>\" (1-based).\n        # Returns (the valid personas in input order, one refusal message per refused record in input order).\n        # A record the model refuses (SEQaContractInvalid: no spec-refs, an unknown ID such as UC-X9-99, any invalid field) is refused.\n        # Its message is the error's cause, which names the persona and the refused ID.\n        # A record that is not a mapping, or whose id repeats the id of an earlier valid record, is refused with a message that names it.\n        # Logs one WARNING per refusal, and never raises for a refused record.\n    def merge(self, drawn: Sequence[QaPersona], previous: Sequence[QaPersona]) -> Tuple[List[QaPersona], List[str], List[str]]\n        # Returns (the personas to write, sorted by id; the added ids, sorted; the retired ids, sorted).\n        # A drawn persona whose spec-name equals a previous persona's spec-name (compared stripped and case-folded), else whose id equals\n        # a previous id, takes that previous id: an id never changes once written.\n        # A matched drawn persona keeps the previous status when it is approved. Every other drawn persona is written as draft, whatever the agent wrote.\n        # A previous persona that no drawn persona matches is kept with status retired. Its id is listed as retired unless it was already retired.\n        # added lists the ids of the drawn personas that match no previous one.\n        # The personas are rebuilt with model_copy(update=...), never mutated.\nQaPersona of hscaffold.model.module.qa.persona.persona, PersonaStatus of hscaffold.model.module.qa.persona.enums.",
    "done_when": "`uv run pytest tests/module/qa/persona/roster --collect-only -q` collects TestPersonaRoster, failing only on the import of the module K15 creates. `uv run ruff check tests/module/qa/persona/roster` passes.",
    "interface": "Module `hscaffold.module.qa.persona.roster.roster`:\n\nclass PersonaRoster\n    def __init__(self, known_ids: Sequence[str], contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: known_ids (List[str]), contract (FleetContract(ContractName.PERSONA) when None; hscaffold.module.qa.contract.contract), logger\n    def validate(self, records: Sequence[Dict[str, JsonValue]]) -> Tuple[List[QaPersona], List[str]]\n        # Validates each record with contract.load(record, source, known_ids). source is \"persona <name>\", where name is the record's \"id\",\n        # else its \"spec-name\", else \"#<position>\" (1-based).\n        # Returns (the valid personas in input order, one refusal message per refused record in input order).\n        # A record the model refuses (SEQaContractInvalid: no spec-refs, an unknown ID such as UC-X9-99, any invalid field) is refused.\n        # Its message is the error's cause, which names the persona and the refused ID.\n        # A record that is not a mapping, or whose id repeats the id of an earlier valid record, is refused with a message that names it.\n        # Logs one WARNING per refusal, and never raises for a refused record.\n    def merge(self, drawn: Sequence[QaPersona], previous: Sequence[QaPersona]) -> Tuple[List[QaPersona], List[str], List[str]]\n        # Returns (the personas to write, sorted by id; the added ids, sorted; the retired ids, sorted).\n        # A drawn persona whose spec-name equals a previous persona's spec-name (compared stripped and case-folded), else whose id equals\n        # a previous id, takes that previous id: an id never changes once written.\n        # A matched drawn persona keeps the previous status when it is approved. Every other drawn persona is written as draft, whatever the agent wrote.\n        # A previous persona that no drawn persona matches is kept with status retired. Its id is listed as retired unless it was already retired.\n        # added lists the ids of the drawn personas that match no previous one.\n        # The personas are rebuilt with model_copy(update=...), never mutated.\nQaPersona of hscaffold.model.module.qa.persona.persona, PersonaStatus of hscaffold.model.module.qa.persona.enums.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of PersonaTable: the plain inventory table",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/table/test_table.py"
    ],
    "brief": "Write the tests of `PersonaTable`, which renders the plain table of personas and their specification counts that `hscaffold qa personas` prints. Specifications: UC-F8-01, main flow step 7 and 'Terminal screens': a plain table of personas and specification counts (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n\nWrite one class `TestPersonaTable` covering:\n- The first line holds the headers in order.\n- One line per persona, in the given order, with its id, spec-name, kind value, status value and the number of its spec-refs.\n- Columns are aligned: each column starts at the same character offset on every line.\n- No line ends with a space.\n- No ANSI escape or box-drawing character.\n- An empty list gives only the header line.\n\nBuild real QaPersona models. No unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.table.table`:\n\nclass PersonaTable\n    HEADERS: ClassVar[Tuple[str, str, str, str, str]] = (\"id\", \"spec-name\", \"kind\", \"status\", \"specs\")\n    SEPARATOR: ClassVar[str] = \"  \"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def lines(self, personas: Sequence[QaPersona]) -> List[str]\n        # A header line made of HEADERS, then one line per persona in the given order: id, spec-name, kind value, status value,\n        # and the count of its spec-refs.\n        # Each cell is left-aligned and padded to the widest cell of its column, the cells are joined by SEPARATOR, and trailing spaces are stripped.\n        # Plain text, with no colour or box characters. Only the header line when personas is empty.\nQaPersona of hscaffold.model.module.qa.persona.persona.",
    "done_when": "`uv run pytest tests/module/qa/persona/table --collect-only -q` collects TestPersonaTable, failing only on the import of the module K16 creates. `uv run ruff check tests/module/qa/persona/table` passes.",
    "interface": "Module `hscaffold.module.qa.persona.table.table`:\n\nclass PersonaTable\n    HEADERS: ClassVar[Tuple[str, str, str, str, str]] = (\"id\", \"spec-name\", \"kind\", \"status\", \"specs\")\n    SEPARATOR: ClassVar[str] = \"  \"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def lines(self, personas: Sequence[QaPersona]) -> List[str]\n        # A header line made of HEADERS, then one line per persona in the given order: id, spec-name, kind value, status value,\n        # and the count of its spec-refs.\n        # Each cell is left-aligned and padded to the widest cell of its column, the cells are joined by SEPARATOR, and trailing spaces are stripped.\n        # Plain text, with no colour or box characters. Only the header line when personas is empty.\nQaPersona of hscaffold.model.module.qa.persona.persona.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of PersonaAgent: read-only headless run, retry, agent-output-invalid, denied reads",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/agent/test_agent.py"
    ],
    "brief": "Write the tests of `PersonaAgent`, which starts the read-only agent through the AI coding tool adapter and reads its YAML answer. Specifications:\n- UC-F8-01, main flow steps 3 to 5, alternative flow 2, error flows 2 and 5, and acceptance criteria 6 and 8 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).\n\nUse the stand-in adapter that task K04 writes in this same wave: `from tests.module.qa.persona.fake.adapter import StandInPersonaAdapter`, built as `StandInPersonaAdapter(answers, folder, headless=True)`. Its methods: calls() -> int, prompts() -> List[str], worktrees() -> List[str]. Each of its runs is a real child process that prints the next answer. Do not write or change that helper: it is K04's file. Write against this interface; the import resolves once K04 is integrated.\n\nRun coroutines with asyncio.run inside plain test functions (no async test, no pytest-asyncio: the async-test convention).\n\nWrite one class `TestPersonaAgent` covering:\n- A valid YAML answer `{personas: [...], denied: []}` returns the records after one run, from a worktree equal to the folder given.\n- The run's request asks only read and search tools. Check through the prompt and calls; the request itself is built in the class.\n- An invalid first answer followed by a valid one gives the records after two runs, and the second prompt contains the parse error.\n- Two invalid answers raise `SEPersonaOutputInvalid` whose cause contains `agent-output-invalid`, after exactly ATTEMPTS_MAX runs.\n- An answer whose `personas` is missing or not a list counts as invalid.\n- A `denied: [\"../src/app.py\"]` entry is kept in `agent.denied`, and caplog holds a WARNING naming `../src/app.py`.\n- A stand-in built with headless=False makes draw raise the engine's `SEAgentUnavailable` (hscaffold.engine.orchestrator.run.agent.exception).\n- `parse` directly: a non-YAML text raises SEPersonaOutputInvalid without quoting the text.\n\nNo unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.agent.agent`:\n\nclass PersonaAgent\n    TASK_ID: ClassVar[str] = \"qa-personas\"\n    TIER: ClassVar[AgentTier] = AgentTier.MID          # hscaffold.model.extension.adapter.ai.run.enums\n    TIMEOUT_S: ClassVar[int] = 1800\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    PERSONAS_KEY: ClassVar[str] = \"personas\"\n    DENIED_KEY: ClassVar[str] = \"denied\"\n    INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\"\n    PROMPT: ClassVar[str]   # Read only the specification files of the working folder. Never read code, never invent a role the specifications\n                            # do not state, never search the web. Answer with one YAML mapping: \"personas\", a list of E-F8-01 records with\n                            # kebab-case keys (id, spec-name, spec-refs, kind, surfaces, skill, language, device, vocabulary, never-does,\n                            # habits, priority, status), indirect personas marked kind: indirect; and \"denied\", the paths of every read that was refused.\n    RETRY: ClassVar[str]    # PROMPT followed by the parse error of the previous answer, through an {error} placeholder\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        # Attributes: adapter (AiToolAdapter of hscaffold.extension.adapter.ai.tool), attempts (int, 0), denied (List[str], []), logger\n    def parse(self, text: str) -> List[Dict[str, JsonValue]]\n        # Reads the answer: a YAML mapping whose \"personas\" is a list of mappings (missing or not a list: refused), and an optional \"denied\" list of strings.\n        # \"denied\" is stored in self.denied and logged, one WARNING per path, naming the path (\"Denied a read outside the specifications: %s.\").\n        # Raises SEPersonaOutputInvalid (hscaffold.module.qa.persona.exception) when the text is not YAML or not that shape.\n        # Its cause names the parse error and never quotes the text.\n    async def draw(self, folder: Path) -> List[Dict[str, JsonValue]]\n        # Runs one AgentRun: AgentRunFactory(adapter, request).create() (hscaffold.engine.orchestrator.run.agent.factory.factory), then await run.execute().\n        # The request is AgentRequest(task_id=TASK_ID, tier=TIER, prompt=PROMPT, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S).\n        # It parses run.result.output.text. A run whose result is None, or whose status is not AgentStatus.DONE, counts as an invalid answer.\n        # On an invalid answer it runs once more, with RETRY filled with the parse error.\n        # After ATTEMPTS_MAX invalid answers it logs ERROR and raises SEPersonaOutputInvalid, whose cause contains INVALID_REPORT.\n        # The engine's errors (SEAgentUnavailable for a tool without headless mode, SEAgentTimeout, SEAgentOutputUnreadable) propagate unchanged.\n        # The prompt and the answer are never logged.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "done_when": "`uv run pytest tests/module/qa/persona/agent --collect-only -q` collects TestPersonaAgent, failing only on the imports of the stand-in helper K04 writes and of the module K17 creates. `uv run ruff check tests/module/qa/persona/agent` passes.",
    "interface": "Module `hscaffold.module.qa.persona.agent.agent`:\n\nclass PersonaAgent\n    TASK_ID: ClassVar[str] = \"qa-personas\"\n    TIER: ClassVar[AgentTier] = AgentTier.MID          # hscaffold.model.extension.adapter.ai.run.enums\n    TIMEOUT_S: ClassVar[int] = 1800\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    PERSONAS_KEY: ClassVar[str] = \"personas\"\n    DENIED_KEY: ClassVar[str] = \"denied\"\n    INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\"\n    PROMPT: ClassVar[str]   # Read only the specification files of the working folder. Never read code, never invent a role the specifications\n                            # do not state, never search the web. Answer with one YAML mapping: \"personas\", a list of E-F8-01 records with\n                            # kebab-case keys (id, spec-name, spec-refs, kind, surfaces, skill, language, device, vocabulary, never-does,\n                            # habits, priority, status), indirect personas marked kind: indirect; and \"denied\", the paths of every read that was refused.\n    RETRY: ClassVar[str]    # PROMPT followed by the parse error of the previous answer, through an {error} placeholder\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        # Attributes: adapter (AiToolAdapter of hscaffold.extension.adapter.ai.tool), attempts (int, 0), denied (List[str], []), logger\n    def parse(self, text: str) -> List[Dict[str, JsonValue]]\n        # Reads the answer: a YAML mapping whose \"personas\" is a list of mappings (missing or not a list: refused), and an optional \"denied\" list of strings.\n        # \"denied\" is stored in self.denied and logged, one WARNING per path, naming the path (\"Denied a read outside the specifications: %s.\").\n        # Raises SEPersonaOutputInvalid (hscaffold.module.qa.persona.exception) when the text is not YAML or not that shape.\n        # Its cause names the parse error and never quotes the text.\n    async def draw(self, folder: Path) -> List[Dict[str, JsonValue]]\n        # Runs one AgentRun: AgentRunFactory(adapter, request).create() (hscaffold.engine.orchestrator.run.agent.factory.factory), then await run.execute().\n        # The request is AgentRequest(task_id=TASK_ID, tier=TIER, prompt=PROMPT, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S).\n        # It parses run.result.output.text. A run whose result is None, or whose status is not AgentStatus.DONE, counts as an invalid answer.\n        # On an invalid answer it runs once more, with RETRY filled with the parse error.\n        # After ATTEMPTS_MAX invalid answers it logs ERROR and raises SEPersonaOutputInvalid, whose cause contains INVALID_REPORT.\n        # The engine's errors (SEAgentUnavailable for a tool without headless mode, SEAgentTimeout, SEAgentOutputUnreadable) propagate unchanged.\n        # The prompt and the answer are never logged.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of PersonaFlow: the whole of UC-F8-01 on a sample project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/persona/flow/test_flow.py",
      "tests/module/qa/persona/flow/test_refusal.py",
      "tests/module/qa/persona/flow/test_rerun.py",
      "tests/module/qa/persona/flow/helpers.py",
      "tests/module/qa/persona/flow/conftest.py"
    ],
    "brief": "Write the end-to-end tests of `PersonaFlow`, which runs UC-F8-01 on a sample project: all eight acceptance criteria of docs/tickets/T8.02/TICKET.md. Specifications:\n- UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).\n- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).\n- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md).\n\nThe sample project lives in tmp_path:\n- A valid `harness.yaml` with `modules: qa: true` (or false). Reuse how tests/module/spec/ or tests/command/spec/ write one.\n- A `docs/specs/` folder with a user persona page and a use case page that SpecTree recognises, plus a `src/app.py` file of code.\n- Put the builders in helpers.py and the fixtures in conftest.py.\n\nInject the stand-in adapter that task K04 writes in this same wave, `StandInPersonaAdapter(answers, folder)` of tests.module.qa.persona.fake.adapter, through `adapter=`. Its methods: calls() -> int, prompts() -> List[str], worktrees() -> List[str]. Do not write or change that helper: it is K04's file. Write against this interface; the import resolves once K04 is integrated. Inject a TerminalConsole whose output the test can read: see tests that build TerminalConsole in tests/module/lifecycle or tests/module/spec. Call `flow.personas()` synchronously.\n\nThe test classes, one per file:\n- `TestPersonaFlow` (test_flow.py):\n  - AC1: one `<id>.yaml` per persona under `qa/personas/`, each citing an existing ID, plus index.yaml with the bundle checksum and the ids; returns ExitCode.SUCCESS; the printed table lists each persona with its spec count.\n  - AC4: `dry_run=True` writes nothing, not even the folder, and prints the inventory.\n  - AC6: the agent's worktree is outside the project and holds only the specification files (no `src/app.py`). A `denied` path in the answer is named by a WARNING log.\n  - AC7: modules.qa false raises SEPersonaModuleOff, whose cause or action names `qa: true`, starts no agent (calls() == 0) and writes nothing.\n  - A missing docs/specs raises SEPersonaSpecsMissing.\n- `TestPersonaRefusal` (test_refusal.py):\n  - AC2: an answer with one valid record and one citing `UC-X9-99` writes the valid record only, prints a refusal naming the persona and `UC-X9-99`, and returns ExitCode.FAILURE.\n  - AC3: a record with `spec-refs: []` is refused.\n  - AC8: two non-YAML answers raise SEPersonaOutputInvalid containing `agent-output-invalid`, and the previously written records and index are byte-identical.\n- `TestPersonaRerun` (test_rerun.py):\n  - AC5: a second run on unchanged specifications starts no agent (calls() stays 1), keeps every id and leaves every file byte-identical.\n  - After a specification changes, a run keeps the id of a persona whose spec-name is unchanged, and marks as retired a persona no longer drawn.\n\nNo unittest.mock. Coroutines only through the flow's own asyncio.run.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.flow`:\n\nclass PersonaFlow(LifecycleFlow)   # LifecycleFlow of hscaffold.module.lifecycle.flow\n    COMMAND: ClassVar[str] = \"qa personas\"\n    MODULE_KEY: ClassVar[str] = \"modules.qa\"\n    MODULE_LINE: ClassVar[str] = \"qa: true\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    PERSONAS_FOLDER: ClassVar[str] = \"qa/personas\"\n    def __init__(self, roots: ScopeRoots, dry_run: bool = False, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n        # Calls super().__init__(roots, AiToolScope.PROJECT, console).\n        # Attributes: root (roots.project), dry_run, adapter, lookup (AdapterLookup() when None), console, logger.\n        # Imports: ScopeRoots of hscaffold.model.module.lifecycle.root.roots, AdapterLookup of hscaffold.extension.adapter.lookup.lookup,\n        # TerminalConsole of hscaffold.core.terminal.output.console.console, AiToolScope of hscaffold.model.core.config.ai.tool.enums.\n    def personas(self) -> ExitCode\n        # 1. config = self._load_config(). When config.modules.qa is false: log ERROR and raise SEPersonaModuleOff(cause naming MODULE_KEY and harness.yaml,\n        #    action naming the line MODULE_LINE to add under modules). No agent runs and nothing is written.\n        # 2. bundle = SpecBundle(root / SPECS_FOLDER): ids = bundle.ids(), checksum = bundle.checksum(). Raises SEPersonaSpecsMissing.\n        # 3. store = PersonaStore(root / PERSONAS_FOLDER): previous = store.records(), index = store.inventory().\n        # 4. When index is not None, index.checksum == checksum and previous is not empty: print PersonaTable().lines(previous) and a line saying\n        #    the specifications are unchanged, start no agent, write nothing, and return ExitCode.SUCCESS.\n        # 5. The adapter is the one given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT).\n        #    When there is none, raise SEPersonaToolMissing.\n        # 6. bundle.export(...) into a tempfile.TemporaryDirectory outside the project (always removed), then\n        #    records = asyncio.run(PersonaAgent(adapter).draw(export)).\n        #    SEPersonaOutputInvalid and the engine's agent errors propagate, and the previous records are left untouched.\n        # 7. valid, refusals = PersonaRoster(ids).validate(records), then personas, added, retired = roster.merge(valid, previous).\n        # 8. Print through self.console.write(...) each line of PersonaTable().lines(personas), then the added and the retired ids.\n        # 9. When not dry_run: store.write(personas, PersonaInventory(checksum=checksum, personas=[p.id for p in personas])).\n        #    When dry_run: write nothing and print that nothing was written.\n        # 10. Print each refusal. Return ExitCode.FAILURE when there is at least one refusal, else ExitCode.SUCCESS.\nIt uses SpecBundle (hscaffold.module.qa.persona.bundle.bundle), PersonaStore (hscaffold.module.qa.persona.store.store), PersonaAgent (hscaffold.module.qa.persona.agent.agent),\nPersonaRoster (hscaffold.module.qa.persona.roster.roster), PersonaTable (hscaffold.module.qa.persona.table.table), PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory),\nthe errors of hscaffold.module.qa.persona.exception, and ExitCode of hscaffold.core.exception.enums.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "done_when": "`uv run pytest tests/module/qa/persona/flow --collect-only -q` collects TestPersonaFlow, TestPersonaRefusal and TestPersonaRerun, failing only on the imports of the stand-in helper K04 writes and of the module K18 creates. `uv run ruff check tests/module/qa/persona/flow` passes.",
    "interface": "Module `hscaffold.module.qa.persona.flow`:\n\nclass PersonaFlow(LifecycleFlow)   # LifecycleFlow of hscaffold.module.lifecycle.flow\n    COMMAND: ClassVar[str] = \"qa personas\"\n    MODULE_KEY: ClassVar[str] = \"modules.qa\"\n    MODULE_LINE: ClassVar[str] = \"qa: true\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    PERSONAS_FOLDER: ClassVar[str] = \"qa/personas\"\n    def __init__(self, roots: ScopeRoots, dry_run: bool = False, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n        # Calls super().__init__(roots, AiToolScope.PROJECT, console).\n        # Attributes: root (roots.project), dry_run, adapter, lookup (AdapterLookup() when None), console, logger.\n        # Imports: ScopeRoots of hscaffold.model.module.lifecycle.root.roots, AdapterLookup of hscaffold.extension.adapter.lookup.lookup,\n        # TerminalConsole of hscaffold.core.terminal.output.console.console, AiToolScope of hscaffold.model.core.config.ai.tool.enums.\n    def personas(self) -> ExitCode\n        # 1. config = self._load_config(). When config.modules.qa is false: log ERROR and raise SEPersonaModuleOff(cause naming MODULE_KEY and harness.yaml,\n        #    action naming the line MODULE_LINE to add under modules). No agent runs and nothing is written.\n        # 2. bundle = SpecBundle(root / SPECS_FOLDER): ids = bundle.ids(), checksum = bundle.checksum(). Raises SEPersonaSpecsMissing.\n        # 3. store = PersonaStore(root / PERSONAS_FOLDER): previous = store.records(), index = store.inventory().\n        # 4. When index is not None, index.checksum == checksum and previous is not empty: print PersonaTable().lines(previous) and a line saying\n        #    the specifications are unchanged, start no agent, write nothing, and return ExitCode.SUCCESS.\n        # 5. The adapter is the one given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT).\n        #    When there is none, raise SEPersonaToolMissing.\n        # 6. bundle.export(...) into a tempfile.TemporaryDirectory outside the project (always removed), then\n        #    records = asyncio.run(PersonaAgent(adapter).draw(export)).\n        #    SEPersonaOutputInvalid and the engine's agent errors propagate, and the previous records are left untouched.\n        # 7. valid, refusals = PersonaRoster(ids).validate(records), then personas, added, retired = roster.merge(valid, previous).\n        # 8. Print through self.console.write(...) each line of PersonaTable().lines(personas), then the added and the retired ids.\n        # 9. When not dry_run: store.write(personas, PersonaInventory(checksum=checksum, personas=[p.id for p in personas])).\n        #    When dry_run: write nothing and print that nothing was written.\n        # 10. Print each refusal. Return ExitCode.FAILURE when there is at least one refusal, else ExitCode.SUCCESS.\nIt uses SpecBundle (hscaffold.module.qa.persona.bundle.bundle), PersonaStore (hscaffold.module.qa.persona.store.store), PersonaAgent (hscaffold.module.qa.persona.agent.agent),\nPersonaRoster (hscaffold.module.qa.persona.roster.roster), PersonaTable (hscaffold.module.qa.persona.table.table), PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory),\nthe errors of hscaffold.module.qa.persona.exception, and ExitCode of hscaffold.core.exception.enums.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the qa command group and hscaffold qa personas",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/qa/test_qa.py",
      "tests/command/qa/test_personas.py"
    ],
    "brief": "Write the tests of the command line `hscaffold qa personas [--dry-run]`. Specifications:\n- UC-F8-01, 'Commands and configuration', error flow 1, alternative flow 4, and acceptance criteria 4 and 7 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md): the command layer holds no logic.\n\nRun the real application, `typer.testing.CliRunner().invoke(HscaffoldCommand().application(), [...])` (hscaffold.command.hscaffold). Use monkeypatch.chdir into a tmp_path project, since the command takes the current folder as the project root. Model the tests on tests/command/telemetry/ and tests/command/spec/.\n\nWrite these classes:\n- `TestQaCommand` (test_qa.py): the application registers a `qa` group with a help text, and `qa --help` lists `personas`.\n- `TestQaPersonasCommand` (test_personas.py):\n  - `qa personas --help` lists `--dry-run`.\n  - AC7: with `modules: qa: false` in harness.yaml, the exit code is 1, the output names `qa: true`, and no `qa/personas` folder is created.\n  - With records and an index.yaml already written whose checksum is that of the current specifications: `qa personas` exits 0, prints the table of personas, and leaves every file byte-identical.\n  - The same project with `--dry-run` exits 0 and prints the inventory.\n\nFor the third and fourth tests, compute the checksum with `SpecBundle(folder).checksum()` and write the records and index with `PersonaStore(folder).write(...)` (no agent is started on that path). A run that needs the agent is covered by the flow tests (K09). If a test needs a stand-in adapter, StandInPersonaAdapter of tests.module.qa.persona.fake.adapter, written by K04 in this same wave, is available; do not write or change it. No unittest.mock, no __init__.py.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.qa.qa`:\n\nclass QaCommand\n    NAME: ClassVar[str] = \"qa\"\n    HELP: ClassVar[str] = \"Run the QA persona fleet of this project.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def register(self, app: typer.Typer) -> None\n        # Creates group = typer.Typer(name=NAME, help=HELP, no_args_is_help=True), calls QaPersonasCommand().register(group),\n        # then app.add_typer(group, name=NAME, help=HELP). Holds no logic.\n\nModule `hscaffold.command.qa.personas`:\n\nclass QaPersonasCommand(LifecycleCommand)   # LifecycleCommand of hscaffold.command.lifecycle.lifecycle (register(app), _roots(), _leave(ctx, code))\n    NAME: ClassVar[str] = \"personas\"\n    HELP: ClassVar[str] = \"Draw the personas of the product from its specifications.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Print the inventory and write nothing.\"\n    def callback(self) -> Callable[..., None]   # returns self.personas\n    def personas(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=QaPersonasCommand.DRY_RUN_HELP)] = False) -> None\n        # self._leave(ctx, PersonaFlow(self._roots(), dry_run=dry_run).personas()). No branch, loop, try, with or comprehension.\n\n`hscaffold.command.hscaffold.HscaffoldCommand.application()` calls `QaCommand().register(app)` after the telemetry group, and its docstring's Returns names the qa group.\nThe SE errors of PersonaFlow (hscaffold.module.qa.persona.flow) reach ErrorReport, which exits with 1 and prints the cause and the action.",
    "done_when": "`uv run pytest tests/command/qa --collect-only -q` collects TestQaCommand and TestQaPersonasCommand, failing only on the modules K19 creates (and, if imported, the stand-in helper K04 writes). `uv run ruff check tests/command/qa` passes.",
    "interface": "Module `hscaffold.command.qa.qa`:\n\nclass QaCommand\n    NAME: ClassVar[str] = \"qa\"\n    HELP: ClassVar[str] = \"Run the QA persona fleet of this project.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def register(self, app: typer.Typer) -> None\n        # Creates group = typer.Typer(name=NAME, help=HELP, no_args_is_help=True), calls QaPersonasCommand().register(group),\n        # then app.add_typer(group, name=NAME, help=HELP). Holds no logic.\n\nModule `hscaffold.command.qa.personas`:\n\nclass QaPersonasCommand(LifecycleCommand)   # LifecycleCommand of hscaffold.command.lifecycle.lifecycle (register(app), _roots(), _leave(ctx, code))\n    NAME: ClassVar[str] = \"personas\"\n    HELP: ClassVar[str] = \"Draw the personas of the product from its specifications.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Print the inventory and write nothing.\"\n    def callback(self) -> Callable[..., None]   # returns self.personas\n    def personas(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=QaPersonasCommand.DRY_RUN_HELP)] = False) -> None\n        # self._leave(ctx, PersonaFlow(self._roots(), dry_run=dry_run).personas()). No branch, loop, try, with or comprehension.\n\n`hscaffold.command.hscaffold.HscaffoldCommand.application()` calls `QaCommand().register(app)` after the telemetry group, and its docstring's Returns names the qa group.\nThe SE errors of PersonaFlow (hscaffold.module.qa.persona.flow) reach ErrorReport, which exits with 1 and prints the cause and the action.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "PersonaInventory model and its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/qa/persona/inventory/__init__.py",
      "src/hscaffold/model/module/qa/persona/inventory/inventory.py",
      "src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py",
      "src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py"
    ],
    "brief": "Create the Pydantic model `PersonaInventory`, the content of `<qa.personas-dir>/index.yaml`: the persona ids and the checksum of the specification bundle they were drawn from. Specifications:\n- UC-F8-01, 'Files written' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- E-F8-01, 'Where it is stored' (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md).\n- D37, models in model/<layer>/<folder>/<entity>/, as AGENT.md states.\n\nSubclass `QaModel` (src/hscaffold/model/module/qa/model.py) and reuse its helpers (`_matching` and the like) as src/hscaffold/model/module/qa/persona/persona.py does.\n\nRules:\n- Every field has Field(description=...) and a `validate_<field>` mode=\"before\" validator that raises its own exception.\n- No @classmethod, no logging. Import only hscaffold.model and hscaffold.core.exception.\n- The exceptions are grouped in `exception/persona_inventory_exceptions.py`, base first, re-exported by `exception/__init__.py` in a sorted `__all__`.\n- Messages: `Invalid <field>: {value!r}.` then `Must be ...`.\n- Google docstrings listing every attribute, British English, no em dash.\n\nThe tests of K01 must pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.qa.persona.inventory.inventory` (package `src/hscaffold/model/module/qa/persona/inventory/`):\n\nclass PersonaInventory(QaModel)  # QaModel of hscaffold.model.module.qa.model: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, serialize_by_alias\n    CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    checksum: str = Field(description=\"The SHA-256 checksum, in lower-case hexadecimal, of the specification bundle the personas were drawn from.\")\n    personas: List[str] = Field(default_factory=list, description=\"The ids of the personas of the inventory, sorted.\")\n\n    @field_validator(\"checksum\", mode=\"before\")\n    def validate_checksum(cls, value: JsonValue) -> str\n        # A string, stripped, that matches CHECKSUM_PATTERN. Anything else (None, bool, int, empty, upper case, wrong length) raises\n        # SEPersonaInventoryInvalidChecksum(\"Invalid checksum: {value!r}.\", \"Must be a SHA-256 checksum in lower-case hexadecimal.\")\n    @field_validator(\"personas\", mode=\"before\")\n    def validate_personas(cls, value: JsonValue) -> List[str]\n        # None becomes []. A list (or tuple) of distinct strings matching QaModel.SLUG_PATTERN is returned sorted.\n        # A non-list, a non-slug item, a bool item or a duplicate raises\n        # SEPersonaInventoryInvalidPersonas(\"Invalid personas: {value!r}.\", \"Must be a list of distinct persona ids.\")\n\nYAML and JSON keys: `checksum`, `personas`.\n\nModule `hscaffold.model.module.qa.persona.inventory.exception` re-exports, in a sorted `__all__`, the classes of `persona_inventory_exceptions.py`:\nclass SEInvalidPersonaInventoryException(SEInvalidModelException)  # SEInvalidModelException of hscaffold.core.exception\nclass SEPersonaInventoryInvalidChecksum(SEInvalidPersonaInventoryException)\nclass SEPersonaInventoryInvalidPersonas(SEInvalidPersonaInventoryException)\nEach is raised as SEXxx(cause: str, action: str), like the other QA model exceptions.",
    "done_when": "`uv run pytest tests/model/module/qa/persona/inventory -n 2` passes. `uv run ruff check src/hscaffold/model/module/qa/persona/inventory` and `uv run mypy src/hscaffold/model/module/qa/persona/inventory` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.model.module.qa.persona.inventory.inventory` (package `src/hscaffold/model/module/qa/persona/inventory/`):\n\nclass PersonaInventory(QaModel)  # QaModel of hscaffold.model.module.qa.model: extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases, serialize_by_alias\n    CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    checksum: str = Field(description=\"The SHA-256 checksum, in lower-case hexadecimal, of the specification bundle the personas were drawn from.\")\n    personas: List[str] = Field(default_factory=list, description=\"The ids of the personas of the inventory, sorted.\")\n\n    @field_validator(\"checksum\", mode=\"before\")\n    def validate_checksum(cls, value: JsonValue) -> str\n        # A string, stripped, that matches CHECKSUM_PATTERN. Anything else (None, bool, int, empty, upper case, wrong length) raises\n        # SEPersonaInventoryInvalidChecksum(\"Invalid checksum: {value!r}.\", \"Must be a SHA-256 checksum in lower-case hexadecimal.\")\n    @field_validator(\"personas\", mode=\"before\")\n    def validate_personas(cls, value: JsonValue) -> List[str]\n        # None becomes []. A list (or tuple) of distinct strings matching QaModel.SLUG_PATTERN is returned sorted.\n        # A non-list, a non-slug item, a bool item or a duplicate raises\n        # SEPersonaInventoryInvalidPersonas(\"Invalid personas: {value!r}.\", \"Must be a list of distinct persona ids.\")\n\nYAML and JSON keys: `checksum`, `personas`.\n\nModule `hscaffold.model.module.qa.persona.inventory.exception` re-exports, in a sorted `__all__`, the classes of `persona_inventory_exceptions.py`:\nclass SEInvalidPersonaInventoryException(SEInvalidModelException)  # SEInvalidModelException of hscaffold.core.exception\nclass SEPersonaInventoryInvalidChecksum(SEInvalidPersonaInventoryException)\nclass SEPersonaInventoryInvalidPersonas(SEInvalidPersonaInventoryException)\nEach is raised as SEXxx(cause: str, action: str), like the other QA model exceptions.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The persona package and its error family",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/__init__.py",
      "src/hscaffold/module/qa/persona/exception/__init__.py",
      "src/hscaffold/module/qa/persona/exception/persona_errors.py"
    ],
    "brief": "Create the package `src/hscaffold/module/qa/persona/` (an empty `__init__.py`) and its error family `SEPersonaError`, in `exception/persona_errors.py`, re-exported by `exception/__init__.py` in a sorted `__all__`. Model it on src/hscaffold/module/qa/exception/qa_errors.py, base first, then the others sorted by name, each with its `EXIT_CODE` ClassVar and a docstring that starts `Raised when ...`. Specifications: UC-F8-01, error flows and alternative flow 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md). Layout: docs/specs/03-technical/repository-layout.md. The family has a file of its own so that qa_errors.py, which the sibling tickets T8.03 and T8.04 may extend, is not changed. The tests of K02 must pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.exception.persona_errors`, re-exported by `hscaffold.module.qa.persona.exception` in a sorted `__all__`. The package `hscaffold.module.qa.persona` is created with an empty `__init__.py`.\n\nclass SEPersonaError(SEQaError)  # SEQaError of hscaffold.module.qa.exception; base of every error of drawing the personas\n    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE   # ExitCode of hscaffold.core.exception.enums\nclass SEPersonaModuleOff(SEPersonaError)        # EXIT_CODE = ExitCode.FAILURE; the qa module is not on under modules in harness.yaml\nclass SEPersonaOutputInvalid(SEPersonaError)    # EXIT_CODE = ExitCode.FAILURE; the agent's answer is still not valid YAML after its retry (agent-output-invalid)\nclass SEPersonaSpecsMissing(SEPersonaError)     # EXIT_CODE = ExitCode.FAILURE; the specifications folder is missing\nclass SEPersonaStoreUnreadable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; an existing persona record or index.yaml cannot be read, parsed or validated\nclass SEPersonaStoreUnwritable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; a persona record or index.yaml cannot be written\nclass SEPersonaToolMissing(SEPersonaError)      # EXIT_CODE = ExitCode.FAILURE; harness.yaml lists no AI coding tool\nEach is raised as SEXxx(cause: str, action: str) and keeps `.cause` and `.action`, as SEQaContractInvalid does.",
    "done_when": "`uv run pytest tests/module/qa/persona/exception -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona` and `uv run mypy src/hscaffold/module/qa/persona` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.qa.persona.exception.persona_errors`, re-exported by `hscaffold.module.qa.persona.exception` in a sorted `__all__`. The package `hscaffold.module.qa.persona` is created with an empty `__init__.py`.\n\nclass SEPersonaError(SEQaError)  # SEQaError of hscaffold.module.qa.exception; base of every error of drawing the personas\n    EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE   # ExitCode of hscaffold.core.exception.enums\nclass SEPersonaModuleOff(SEPersonaError)        # EXIT_CODE = ExitCode.FAILURE; the qa module is not on under modules in harness.yaml\nclass SEPersonaOutputInvalid(SEPersonaError)    # EXIT_CODE = ExitCode.FAILURE; the agent's answer is still not valid YAML after its retry (agent-output-invalid)\nclass SEPersonaSpecsMissing(SEPersonaError)     # EXIT_CODE = ExitCode.FAILURE; the specifications folder is missing\nclass SEPersonaStoreUnreadable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; an existing persona record or index.yaml cannot be read, parsed or validated\nclass SEPersonaStoreUnwritable(SEPersonaError)  # EXIT_CODE = ExitCode.FAILURE; a persona record or index.yaml cannot be written\nclass SEPersonaToolMissing(SEPersonaError)      # EXIT_CODE = ExitCode.FAILURE; harness.yaml lists no AI coding tool\nEach is raised as SEXxx(cause: str, action: str) and keeps `.cause` and `.action`, as SEQaContractInvalid does.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "SpecBundle: specification IDs, checksum and the export the agent reads",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/bundle/__init__.py",
      "src/hscaffold/module/qa/persona/bundle/bundle.py"
    ],
    "brief": "Implement `SpecBundle`. It indexes the specification IDs of the project, computes the checksum of the specification bundle written to index.yaml, and exports the specification files, and nothing else, to the folder the read-only agent works in. Specifications:\n- UC-F8-01, main flow steps 2 and 3 and 'Files written' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md).\n\nList the IDs with the existing `SpecTree` (src/hscaffold/module/spec/tree/tree.py) by import only, never changing it. Its document module is held by T3.37.\n\nFollow AGENT.md:\n- The logger is the last constructor argument, stored as `self.logger = logger if logger else getLogger(__name__)`.\n- Lazy log arguments. Log at ERROR before each raise.\n- Open files with encoding=\"utf-8\", or in bytes.\n- Banners, Google docstrings, `List`/`Optional` from typing.\n\nThe tests of K03 must pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.bundle.bundle`:\n\nclass SpecBundle\n    HIDDEN: ClassVar[str] = \".\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # attributes: folder (Path), logger (Logger)\n    def files(self) -> List[Path]\n        # Every regular file below folder, sorted by its path relative to folder in POSIX form. Files below a folder whose name starts with HIDDEN are left out.\n        # Raises SEPersonaSpecsMissing (hscaffold.module.qa.persona.exception) when folder is not a directory.\n    def ids(self) -> List[str]\n        # The sorted, distinct specification IDs of the folder: a SpecTree(folder) (hscaffold.module.spec.tree.tree.SpecTree)\n        # with every path of tree.paths() added through tree.add(path), then the keys of tree.by_id.\n        # Raises SEPersonaSpecsMissing when folder is not a directory.\n    def checksum(self) -> str\n        # Lower-case hexadecimal SHA-256. For each file of files() in order, it hashes the relative POSIX path encoded in UTF-8, b\"\\0\",\n        # the file's bytes with every b\"\\r\\n\" turned into b\"\\n\", then b\"\\0\".\n        # The same files give the same checksum on Windows, macOS and Linux. Any change of a path or a content changes it.\n        # Raises SEPersonaSpecsMissing.\n    def export(self, target: Path) -> Path\n        # Copies every file of files() below target at the same relative path, creating target and its folders, and returns target.\n        # Nothing else of the project is copied. Raises SEPersonaSpecsMissing.",
    "done_when": "`uv run pytest tests/module/qa/persona/bundle -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/bundle` and `uv run mypy src/hscaffold/module/qa/persona/bundle` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.qa.persona.bundle.bundle`:\n\nclass SpecBundle\n    HIDDEN: ClassVar[str] = \".\"\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None   # attributes: folder (Path), logger (Logger)\n    def files(self) -> List[Path]\n        # Every regular file below folder, sorted by its path relative to folder in POSIX form. Files below a folder whose name starts with HIDDEN are left out.\n        # Raises SEPersonaSpecsMissing (hscaffold.module.qa.persona.exception) when folder is not a directory.\n    def ids(self) -> List[str]\n        # The sorted, distinct specification IDs of the folder: a SpecTree(folder) (hscaffold.module.spec.tree.tree.SpecTree)\n        # with every path of tree.paths() added through tree.add(path), then the keys of tree.by_id.\n        # Raises SEPersonaSpecsMissing when folder is not a directory.\n    def checksum(self) -> str\n        # Lower-case hexadecimal SHA-256. For each file of files() in order, it hashes the relative POSIX path encoded in UTF-8, b\"\\0\",\n        # the file's bytes with every b\"\\r\\n\" turned into b\"\\n\", then b\"\\0\".\n        # The same files give the same checksum on Windows, macOS and Linux. Any change of a path or a content changes it.\n        # Raises SEPersonaSpecsMissing.\n    def export(self, target: Path) -> Path\n        # Copies every file of files() below target at the same relative path, creating target and its folders, and returns target.\n        # Nothing else of the project is copied. Raises SEPersonaSpecsMissing.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "PersonaStore: read and write the records and index.yaml",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/store/__init__.py",
      "src/hscaffold/module/qa/persona/store/store.py"
    ],
    "brief": "Implement `PersonaStore`, the one class that reads and writes the persona records `<qa.personas-dir>/<id>.yaml` and `index.yaml` (AGENT.md: one class per entity, never a loader beside a writer). Specifications:\n- UC-F8-01, 'Files written', alternative flow 3, and acceptance criteria 1 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n- Platforms NFR-PLAT-01 and NFR-PLAT-04 (docs/specs/05-non-functional/platforms.md): UTF-8, `\\n` line ends, identical bytes on the three systems, so write bytes, never text mode.\n\nRead records through T8.01's `FleetContract(ContractName.PERSONA).read` (src/hscaffold/module/qa/contract/contract.py). Wrap its SEQaContractUnreadable and SEQaContractInvalid into SEPersonaStoreUnreadable with `from error`, after an ERROR log. Never log or quote a record's values: name only files and counts.\n\nThe tests of K05 must pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.store.store`:\n\nclass PersonaStore\n    INDEX_FILE: ClassVar[str] = \"index.yaml\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: folder (Path, the personas folder), logger, and contract (FleetContract, FleetContract(ContractName.PERSONA) when None;\n        # FleetContract of hscaffold.module.qa.contract.contract, ContractName of hscaffold.model.module.qa.enums).\n    def dump(self, model: QaModel) -> str\n        # The YAML text of a model: yaml.safe_dump(model.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=False, allow_unicode=True, default_flow_style=False).\n        # Kebab-case keys in field order, \"\\n\" line ends, the same text for the same model.\n    def records(self) -> List[QaPersona]\n        # Every *.yaml file of folder but INDEX_FILE, read with contract.read(path) (IDs not checked), sorted by id. [] when folder does not exist.\n        # Raises SEPersonaStoreUnreadable (from SEQaContractUnreadable or SEQaContractInvalid, naming the file) when one cannot be used.\n    def inventory(self) -> Optional[PersonaInventory]\n        # INDEX_FILE read as UTF-8 YAML into PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory). None when it does not exist.\n        # Raises SEPersonaStoreUnreadable when it cannot be read, parsed or validated.\n    def write(self, personas: Sequence[QaPersona], inventory: PersonaInventory) -> List[Path]\n        # Creates folder, then writes each persona to \"<id>.yaml\" and the inventory to INDEX_FILE, as the UTF-8 bytes of dump(...) with \"\\n\" line ends\n        # (Path.write_bytes, never text mode). A file whose bytes are already the same is skipped.\n        # Returns the paths actually written, sorted. Other files of the folder are left alone.\n        # Raises SEPersonaStoreUnwritable on an OSError.\nErrors come from hscaffold.module.qa.persona.exception.",
    "done_when": "`uv run pytest tests/module/qa/persona/store -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/store` and `uv run mypy src/hscaffold/module/qa/persona/store` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.qa.persona.store.store`:\n\nclass PersonaStore\n    INDEX_FILE: ClassVar[str] = \"index.yaml\"\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, folder: Path, contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: folder (Path, the personas folder), logger, and contract (FleetContract, FleetContract(ContractName.PERSONA) when None;\n        # FleetContract of hscaffold.module.qa.contract.contract, ContractName of hscaffold.model.module.qa.enums).\n    def dump(self, model: QaModel) -> str\n        # The YAML text of a model: yaml.safe_dump(model.model_dump(mode=\"json\", by_alias=True, exclude_none=True), sort_keys=False, allow_unicode=True, default_flow_style=False).\n        # Kebab-case keys in field order, \"\\n\" line ends, the same text for the same model.\n    def records(self) -> List[QaPersona]\n        # Every *.yaml file of folder but INDEX_FILE, read with contract.read(path) (IDs not checked), sorted by id. [] when folder does not exist.\n        # Raises SEPersonaStoreUnreadable (from SEQaContractUnreadable or SEQaContractInvalid, naming the file) when one cannot be used.\n    def inventory(self) -> Optional[PersonaInventory]\n        # INDEX_FILE read as UTF-8 YAML into PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory). None when it does not exist.\n        # Raises SEPersonaStoreUnreadable when it cannot be read, parsed or validated.\n    def write(self, personas: Sequence[QaPersona], inventory: PersonaInventory) -> List[Path]\n        # Creates folder, then writes each persona to \"<id>.yaml\" and the inventory to INDEX_FILE, as the UTF-8 bytes of dump(...) with \"\\n\" line ends\n        # (Path.write_bytes, never text mode). A file whose bytes are already the same is skipped.\n        # Returns the paths actually written, sorted. Other files of the folder are left alone.\n        # Raises SEPersonaStoreUnwritable on an OSError.\nErrors come from hscaffold.module.qa.persona.exception.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "PersonaRoster: validate against the specification IDs and keep ids stable",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/roster/__init__.py",
      "src/hscaffold/module/qa/persona/roster/roster.py"
    ],
    "brief": "Implement `PersonaRoster`. It validates the agent's raw records against E-F8-01 and the existing specification IDs, refusing each bad one by name while keeping the valid ones. It merges them with the records already written: ids never change, new personas are drafts, and vanished ones are retired. Specifications:\n- UC-F8-01, main flow step 6, alternative flow 3, error flows 3 and 4, and acceptance criteria 2, 3 and 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- E-F8-01, fields and lifecycle (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n\nValidate through T8.01's `FleetContract.load(data, source, known_ids)` (src/hscaffold/module/qa/contract/contract.py). QaPersona already raises SEQaPersonaUnknownSpecRef, which FleetContract turns into SEQaContractInvalid. Never redefine the model.\n\nLog one WARNING per refusal, naming the persona and the count, never a value. Log an INFO line for the counts of valid, refused, added and retired. Follow AGENT.md: data in ClassVars, banners, docstrings.\n\nThe tests of K06 must pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.roster.roster`:\n\nclass PersonaRoster\n    def __init__(self, known_ids: Sequence[str], contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: known_ids (List[str]), contract (FleetContract(ContractName.PERSONA) when None; hscaffold.module.qa.contract.contract), logger\n    def validate(self, records: Sequence[Dict[str, JsonValue]]) -> Tuple[List[QaPersona], List[str]]\n        # Validates each record with contract.load(record, source, known_ids). source is \"persona <name>\", where name is the record's \"id\",\n        # else its \"spec-name\", else \"#<position>\" (1-based).\n        # Returns (the valid personas in input order, one refusal message per refused record in input order).\n        # A record the model refuses (SEQaContractInvalid: no spec-refs, an unknown ID such as UC-X9-99, any invalid field) is refused.\n        # Its message is the error's cause, which names the persona and the refused ID.\n        # A record that is not a mapping, or whose id repeats the id of an earlier valid record, is refused with a message that names it.\n        # Logs one WARNING per refusal, and never raises for a refused record.\n    def merge(self, drawn: Sequence[QaPersona], previous: Sequence[QaPersona]) -> Tuple[List[QaPersona], List[str], List[str]]\n        # Returns (the personas to write, sorted by id; the added ids, sorted; the retired ids, sorted).\n        # A drawn persona whose spec-name equals a previous persona's spec-name (compared stripped and case-folded), else whose id equals\n        # a previous id, takes that previous id: an id never changes once written.\n        # A matched drawn persona keeps the previous status when it is approved. Every other drawn persona is written as draft, whatever the agent wrote.\n        # A previous persona that no drawn persona matches is kept with status retired. Its id is listed as retired unless it was already retired.\n        # added lists the ids of the drawn personas that match no previous one.\n        # The personas are rebuilt with model_copy(update=...), never mutated.\nQaPersona of hscaffold.model.module.qa.persona.persona, PersonaStatus of hscaffold.model.module.qa.persona.enums.",
    "done_when": "`uv run pytest tests/module/qa/persona/roster -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/roster` and `uv run mypy src/hscaffold/module/qa/persona/roster` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.qa.persona.roster.roster`:\n\nclass PersonaRoster\n    def __init__(self, known_ids: Sequence[str], contract: Optional[FleetContract] = None, logger: Optional[Logger] = None) -> None\n        # Attributes: known_ids (List[str]), contract (FleetContract(ContractName.PERSONA) when None; hscaffold.module.qa.contract.contract), logger\n    def validate(self, records: Sequence[Dict[str, JsonValue]]) -> Tuple[List[QaPersona], List[str]]\n        # Validates each record with contract.load(record, source, known_ids). source is \"persona <name>\", where name is the record's \"id\",\n        # else its \"spec-name\", else \"#<position>\" (1-based).\n        # Returns (the valid personas in input order, one refusal message per refused record in input order).\n        # A record the model refuses (SEQaContractInvalid: no spec-refs, an unknown ID such as UC-X9-99, any invalid field) is refused.\n        # Its message is the error's cause, which names the persona and the refused ID.\n        # A record that is not a mapping, or whose id repeats the id of an earlier valid record, is refused with a message that names it.\n        # Logs one WARNING per refusal, and never raises for a refused record.\n    def merge(self, drawn: Sequence[QaPersona], previous: Sequence[QaPersona]) -> Tuple[List[QaPersona], List[str], List[str]]\n        # Returns (the personas to write, sorted by id; the added ids, sorted; the retired ids, sorted).\n        # A drawn persona whose spec-name equals a previous persona's spec-name (compared stripped and case-folded), else whose id equals\n        # a previous id, takes that previous id: an id never changes once written.\n        # A matched drawn persona keeps the previous status when it is approved. Every other drawn persona is written as draft, whatever the agent wrote.\n        # A previous persona that no drawn persona matches is kept with status retired. Its id is listed as retired unless it was already retired.\n        # added lists the ids of the drawn personas that match no previous one.\n        # The personas are rebuilt with model_copy(update=...), never mutated.\nQaPersona of hscaffold.model.module.qa.persona.persona, PersonaStatus of hscaffold.model.module.qa.persona.enums.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "PersonaTable: the plain table of personas and specification counts",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/table/__init__.py",
      "src/hscaffold/module/qa/persona/table/table.py"
    ],
    "brief": "Implement `PersonaTable`, which renders the plain table that `hscaffold qa personas` prints: one row per persona with its specification count. Specifications: UC-F8-01, main flow step 7 and 'Terminal screens' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md). E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md). Plain text only, no colour, since the full report screen is T8.06's. Follow AGENT.md (logger argument, a DEBUG line with the row count, banners, docstrings). The tests of K07 must pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.table.table`:\n\nclass PersonaTable\n    HEADERS: ClassVar[Tuple[str, str, str, str, str]] = (\"id\", \"spec-name\", \"kind\", \"status\", \"specs\")\n    SEPARATOR: ClassVar[str] = \"  \"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def lines(self, personas: Sequence[QaPersona]) -> List[str]\n        # A header line made of HEADERS, then one line per persona in the given order: id, spec-name, kind value, status value,\n        # and the count of its spec-refs.\n        # Each cell is left-aligned and padded to the widest cell of its column, the cells are joined by SEPARATOR, and trailing spaces are stripped.\n        # Plain text, with no colour or box characters. Only the header line when personas is empty.\nQaPersona of hscaffold.model.module.qa.persona.persona.",
    "done_when": "`uv run pytest tests/module/qa/persona/table -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/table` and `uv run mypy src/hscaffold/module/qa/persona/table` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.qa.persona.table.table`:\n\nclass PersonaTable\n    HEADERS: ClassVar[Tuple[str, str, str, str, str]] = (\"id\", \"spec-name\", \"kind\", \"status\", \"specs\")\n    SEPARATOR: ClassVar[str] = \"  \"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def lines(self, personas: Sequence[QaPersona]) -> List[str]\n        # A header line made of HEADERS, then one line per persona in the given order: id, spec-name, kind value, status value,\n        # and the count of its spec-refs.\n        # Each cell is left-aligned and padded to the widest cell of its column, the cells are joined by SEPARATOR, and trailing spaces are stripped.\n        # Plain text, with no colour or box characters. Only the header line when personas is empty.\nQaPersona of hscaffold.model.module.qa.persona.persona.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "PersonaAgent: the read-only headless agent, its retry and its denied reads",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/agent/__init__.py",
      "src/hscaffold/module/qa/persona/agent/agent.py"
    ],
    "brief": "Implement `PersonaAgent`. It starts the read-only agent through the AI coding tool adapter's headless mode on the exported specifications, and reads its YAML answer. On an invalid answer it retries once with the parse error, then reports `agent-output-invalid`. It logs each read the tool denied. Specifications:\n- UC-F8-01, main flow steps 3 to 5, alternative flow 2, error flows 2 and 5, 'AI involvement', and acceptance criteria 6 and 8 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).\n\nModel it on TicketAgent (src/hscaffold/module/ticket/agent/agent.py) and HeadlessProposalAgent (src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py). Build the run only through `AgentRunFactory` and run it with `await run.execute()`. Never construct AgentRun directly (runnable-factory convention).\n\nThe prompt lives in a ClassVar, like HeadlessProposalAgent's. It says to:\n- read only the working folder's specification files;\n- never read code, invent a role or search the web;\n- list the indirect personas with kind: indirect;\n- answer with one YAML mapping `personas` plus `denied`.\n\nNever log the prompt or the answer. Log a WARNING per denied path, an ERROR before raising, and an INFO line when done.\n\nThe tests of K08 must pass; they use the stand-in adapter of K04 (tests/module/qa/persona/fake/adapter.py).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.agent.agent`:\n\nclass PersonaAgent\n    TASK_ID: ClassVar[str] = \"qa-personas\"\n    TIER: ClassVar[AgentTier] = AgentTier.MID          # hscaffold.model.extension.adapter.ai.run.enums\n    TIMEOUT_S: ClassVar[int] = 1800\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    PERSONAS_KEY: ClassVar[str] = \"personas\"\n    DENIED_KEY: ClassVar[str] = \"denied\"\n    INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\"\n    PROMPT: ClassVar[str]   # Read only the specification files of the working folder. Never read code, never invent a role the specifications\n                            # do not state, never search the web. Answer with one YAML mapping: \"personas\", a list of E-F8-01 records with\n                            # kebab-case keys (id, spec-name, spec-refs, kind, surfaces, skill, language, device, vocabulary, never-does,\n                            # habits, priority, status), indirect personas marked kind: indirect; and \"denied\", the paths of every read that was refused.\n    RETRY: ClassVar[str]    # PROMPT followed by the parse error of the previous answer, through an {error} placeholder\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        # Attributes: adapter (AiToolAdapter of hscaffold.extension.adapter.ai.tool), attempts (int, 0), denied (List[str], []), logger\n    def parse(self, text: str) -> List[Dict[str, JsonValue]]\n        # Reads the answer: a YAML mapping whose \"personas\" is a list of mappings (missing or not a list: refused), and an optional \"denied\" list of strings.\n        # \"denied\" is stored in self.denied and logged, one WARNING per path, naming the path (\"Denied a read outside the specifications: %s.\").\n        # Raises SEPersonaOutputInvalid (hscaffold.module.qa.persona.exception) when the text is not YAML or not that shape.\n        # Its cause names the parse error and never quotes the text.\n    async def draw(self, folder: Path) -> List[Dict[str, JsonValue]]\n        # Runs one AgentRun: AgentRunFactory(adapter, request).create() (hscaffold.engine.orchestrator.run.agent.factory.factory), then await run.execute().\n        # The request is AgentRequest(task_id=TASK_ID, tier=TIER, prompt=PROMPT, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S).\n        # It parses run.result.output.text. A run whose result is None, or whose status is not AgentStatus.DONE, counts as an invalid answer.\n        # On an invalid answer it runs once more, with RETRY filled with the parse error.\n        # After ATTEMPTS_MAX invalid answers it logs ERROR and raises SEPersonaOutputInvalid, whose cause contains INVALID_REPORT.\n        # The engine's errors (SEAgentUnavailable for a tool without headless mode, SEAgentTimeout, SEAgentOutputUnreadable) propagate unchanged.\n        # The prompt and the answer are never logged.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "done_when": "`uv run pytest tests/module/qa/persona/agent -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona/agent` and `uv run mypy src/hscaffold/module/qa/persona/agent` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.qa.persona.agent.agent`:\n\nclass PersonaAgent\n    TASK_ID: ClassVar[str] = \"qa-personas\"\n    TIER: ClassVar[AgentTier] = AgentTier.MID          # hscaffold.model.extension.adapter.ai.run.enums\n    TIMEOUT_S: ClassVar[int] = 1800\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    PERSONAS_KEY: ClassVar[str] = \"personas\"\n    DENIED_KEY: ClassVar[str] = \"denied\"\n    INVALID_REPORT: ClassVar[str] = \"agent-output-invalid\"\n    PROMPT: ClassVar[str]   # Read only the specification files of the working folder. Never read code, never invent a role the specifications\n                            # do not state, never search the web. Answer with one YAML mapping: \"personas\", a list of E-F8-01 records with\n                            # kebab-case keys (id, spec-name, spec-refs, kind, surfaces, skill, language, device, vocabulary, never-does,\n                            # habits, priority, status), indirect personas marked kind: indirect; and \"denied\", the paths of every read that was refused.\n    RETRY: ClassVar[str]    # PROMPT followed by the parse error of the previous answer, through an {error} placeholder\n    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n        # Attributes: adapter (AiToolAdapter of hscaffold.extension.adapter.ai.tool), attempts (int, 0), denied (List[str], []), logger\n    def parse(self, text: str) -> List[Dict[str, JsonValue]]\n        # Reads the answer: a YAML mapping whose \"personas\" is a list of mappings (missing or not a list: refused), and an optional \"denied\" list of strings.\n        # \"denied\" is stored in self.denied and logged, one WARNING per path, naming the path (\"Denied a read outside the specifications: %s.\").\n        # Raises SEPersonaOutputInvalid (hscaffold.module.qa.persona.exception) when the text is not YAML or not that shape.\n        # Its cause names the parse error and never quotes the text.\n    async def draw(self, folder: Path) -> List[Dict[str, JsonValue]]\n        # Runs one AgentRun: AgentRunFactory(adapter, request).create() (hscaffold.engine.orchestrator.run.agent.factory.factory), then await run.execute().\n        # The request is AgentRequest(task_id=TASK_ID, tier=TIER, prompt=PROMPT, tools=[AgentTool.READ, AgentTool.SEARCH], worktree=str(folder), timeout_s=TIMEOUT_S).\n        # It parses run.result.output.text. A run whose result is None, or whose status is not AgentStatus.DONE, counts as an invalid answer.\n        # On an invalid answer it runs once more, with RETRY filled with the parse error.\n        # After ATTEMPTS_MAX invalid answers it logs ERROR and raises SEPersonaOutputInvalid, whose cause contains INVALID_REPORT.\n        # The engine's errors (SEAgentUnavailable for a tool without headless mode, SEAgentTimeout, SEAgentOutputUnreadable) propagate unchanged.\n        # The prompt and the answer are never logged.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "PersonaFlow: draw, validate, write and print the personas",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K11",
      "K13",
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/qa/persona/flow.py"
    ],
    "brief": "Implement `PersonaFlow`, the module entry point of UC-F8-01, which puts together SpecBundle, PersonaStore, PersonaAgent, PersonaRoster and PersonaTable. Specifications:\n- UC-F8-01, all flows and the eight acceptance criteria of docs/tickets/T8.02/TICKET.md (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md).\n- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md).\n- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).\n- Platforms (docs/specs/05-non-functional/platforms.md).\n\nSubclass LifecycleFlow (src/hscaffold/module/lifecycle/flow.py) as SpecFlow does (src/hscaffold/module/spec/flow.py). Use its `_load_config()` and `self.console.write(...)`. Pick the adapter as TicketAgent.adapter_for does, with AdapterLookup.\n\nThe agent's coroutine runs through `asyncio.run` inside a private helper; `personas()` stays sync. The temporary export is a `tempfile.TemporaryDirectory`, removed even on failure.\n\nThe specifications folder is fixed at `docs/specs` (SpecFlow.DEFAULT_FOLDER) and the personas folder at `qa/personas`, the Proposed default of `qa.personas-dir`. No configuration key is added, because the config model is held by T3.37.\n\nNever log a record's values or the prompt. Log INFO for what was written, DEBUG for decisions, and ERROR before raising.\n\nThe tests of K09 must pass, and the tests of K03 to K08 must still pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.qa.persona.flow`:\n\nclass PersonaFlow(LifecycleFlow)   # LifecycleFlow of hscaffold.module.lifecycle.flow\n    COMMAND: ClassVar[str] = \"qa personas\"\n    MODULE_KEY: ClassVar[str] = \"modules.qa\"\n    MODULE_LINE: ClassVar[str] = \"qa: true\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    PERSONAS_FOLDER: ClassVar[str] = \"qa/personas\"\n    def __init__(self, roots: ScopeRoots, dry_run: bool = False, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n        # Calls super().__init__(roots, AiToolScope.PROJECT, console).\n        # Attributes: root (roots.project), dry_run, adapter, lookup (AdapterLookup() when None), console, logger.\n        # Imports: ScopeRoots of hscaffold.model.module.lifecycle.root.roots, AdapterLookup of hscaffold.extension.adapter.lookup.lookup,\n        # TerminalConsole of hscaffold.core.terminal.output.console.console, AiToolScope of hscaffold.model.core.config.ai.tool.enums.\n    def personas(self) -> ExitCode\n        # 1. config = self._load_config(). When config.modules.qa is false: log ERROR and raise SEPersonaModuleOff(cause naming MODULE_KEY and harness.yaml,\n        #    action naming the line MODULE_LINE to add under modules). No agent runs and nothing is written.\n        # 2. bundle = SpecBundle(root / SPECS_FOLDER): ids = bundle.ids(), checksum = bundle.checksum(). Raises SEPersonaSpecsMissing.\n        # 3. store = PersonaStore(root / PERSONAS_FOLDER): previous = store.records(), index = store.inventory().\n        # 4. When index is not None, index.checksum == checksum and previous is not empty: print PersonaTable().lines(previous) and a line saying\n        #    the specifications are unchanged, start no agent, write nothing, and return ExitCode.SUCCESS.\n        # 5. The adapter is the one given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT).\n        #    When there is none, raise SEPersonaToolMissing.\n        # 6. bundle.export(...) into a tempfile.TemporaryDirectory outside the project (always removed), then\n        #    records = asyncio.run(PersonaAgent(adapter).draw(export)).\n        #    SEPersonaOutputInvalid and the engine's agent errors propagate, and the previous records are left untouched.\n        # 7. valid, refusals = PersonaRoster(ids).validate(records), then personas, added, retired = roster.merge(valid, previous).\n        # 8. Print through self.console.write(...) each line of PersonaTable().lines(personas), then the added and the retired ids.\n        # 9. When not dry_run: store.write(personas, PersonaInventory(checksum=checksum, personas=[p.id for p in personas])).\n        #    When dry_run: write nothing and print that nothing was written.\n        # 10. Print each refusal. Return ExitCode.FAILURE when there is at least one refusal, else ExitCode.SUCCESS.\nIt uses SpecBundle (hscaffold.module.qa.persona.bundle.bundle), PersonaStore (hscaffold.module.qa.persona.store.store), PersonaAgent (hscaffold.module.qa.persona.agent.agent),\nPersonaRoster (hscaffold.module.qa.persona.roster.roster), PersonaTable (hscaffold.module.qa.persona.table.table), PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory),\nthe errors of hscaffold.module.qa.persona.exception, and ExitCode of hscaffold.core.exception.enums.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "done_when": "`uv run pytest tests/module/qa/persona -n 2` passes. `uv run ruff check src/hscaffold/module/qa/persona` and `uv run mypy src/hscaffold/module/qa/persona` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.qa.persona.flow`:\n\nclass PersonaFlow(LifecycleFlow)   # LifecycleFlow of hscaffold.module.lifecycle.flow\n    COMMAND: ClassVar[str] = \"qa personas\"\n    MODULE_KEY: ClassVar[str] = \"modules.qa\"\n    MODULE_LINE: ClassVar[str] = \"qa: true\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    PERSONAS_FOLDER: ClassVar[str] = \"qa/personas\"\n    def __init__(self, roots: ScopeRoots, dry_run: bool = False, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n        # Calls super().__init__(roots, AiToolScope.PROJECT, console).\n        # Attributes: root (roots.project), dry_run, adapter, lookup (AdapterLookup() when None), console, logger.\n        # Imports: ScopeRoots of hscaffold.model.module.lifecycle.root.roots, AdapterLookup of hscaffold.extension.adapter.lookup.lookup,\n        # TerminalConsole of hscaffold.core.terminal.output.console.console, AiToolScope of hscaffold.model.core.config.ai.tool.enums.\n    def personas(self) -> ExitCode\n        # 1. config = self._load_config(). When config.modules.qa is false: log ERROR and raise SEPersonaModuleOff(cause naming MODULE_KEY and harness.yaml,\n        #    action naming the line MODULE_LINE to add under modules). No agent runs and nothing is written.\n        # 2. bundle = SpecBundle(root / SPECS_FOLDER): ids = bundle.ids(), checksum = bundle.checksum(). Raises SEPersonaSpecsMissing.\n        # 3. store = PersonaStore(root / PERSONAS_FOLDER): previous = store.records(), index = store.inventory().\n        # 4. When index is not None, index.checksum == checksum and previous is not empty: print PersonaTable().lines(previous) and a line saying\n        #    the specifications are unchanged, start no agent, write nothing, and return ExitCode.SUCCESS.\n        # 5. The adapter is the one given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT).\n        #    When there is none, raise SEPersonaToolMissing.\n        # 6. bundle.export(...) into a tempfile.TemporaryDirectory outside the project (always removed), then\n        #    records = asyncio.run(PersonaAgent(adapter).draw(export)).\n        #    SEPersonaOutputInvalid and the engine's agent errors propagate, and the previous records are left untouched.\n        # 7. valid, refusals = PersonaRoster(ids).validate(records), then personas, added, retired = roster.merge(valid, previous).\n        # 8. Print through self.console.write(...) each line of PersonaTable().lines(personas), then the added and the retired ids.\n        # 9. When not dry_run: store.write(personas, PersonaInventory(checksum=checksum, personas=[p.id for p in personas])).\n        #    When dry_run: write nothing and print that nothing was written.\n        # 10. Print each refusal. Return ExitCode.FAILURE when there is at least one refusal, else ExitCode.SUCCESS.\nIt uses SpecBundle (hscaffold.module.qa.persona.bundle.bundle), PersonaStore (hscaffold.module.qa.persona.store.store), PersonaAgent (hscaffold.module.qa.persona.agent.agent),\nPersonaRoster (hscaffold.module.qa.persona.roster.roster), PersonaTable (hscaffold.module.qa.persona.table.table), PersonaInventory (hscaffold.model.module.qa.persona.inventory.inventory),\nthe errors of hscaffold.module.qa.persona.exception, and ExitCode of hscaffold.core.exception.enums.\n\nTest helper used by the tests (written by K04), module `tests.module.qa.persona.fake.adapter`:\nclass StandInPersonaAdapter(AiToolAdapter)\n    def __init__(self, answers: Sequence[str], folder: Path, headless: bool = True) -> None\n    def calls(self) -> int\n    def prompts(self) -> List[str]\n    def worktrees(self) -> List[str]",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "The qa command group, hscaffold qa personas, and its registration",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K18"
    ],
    "files": [
      "src/hscaffold/command/qa/__init__.py",
      "src/hscaffold/command/qa/qa.py",
      "src/hscaffold/command/qa/personas.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Add the command line `hscaffold qa personas [--dry-run]`. Specifications:\n- UC-F8-01, 'Trigger' and 'Commands and configuration': the command name is Proposed (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md).\n\nAGENT.md's reversed rule applies: Typer only in `command/`, and a command class holds no logic (no branch, loop, try, with or comprehension) and calls a module.\n\nWhat to build:\n- `QaCommand` in `command/qa/qa.py`: the `qa` group, built like TelemetryCommand (src/hscaffold/command/telemetry/telemetry.py). The sibling tickets T8.04 (`qa doctor`) and T8.07 (`qa replay`) will add their commands to it.\n- `QaPersonasCommand` in `command/qa/personas.py`: subclass LifecycleCommand (src/hscaffold/command/lifecycle/lifecycle.py), as the spec and lifecycle commands do.\n- In src/hscaffold/command/hscaffold.py: import QaCommand, call `QaCommand().register(app)` after the telemetry group, and add the qa group to the Returns docstring of `application()`.\n\nThat file is held by the open ticket T7.01: this task starts only once T7.01 has merged (the start rule of TKT-16). Change nothing else in it.\n\nThe tests of K10 must pass, and tests/command/test_hscaffold.py must still pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.qa.qa`:\n\nclass QaCommand\n    NAME: ClassVar[str] = \"qa\"\n    HELP: ClassVar[str] = \"Run the QA persona fleet of this project.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def register(self, app: typer.Typer) -> None\n        # Creates group = typer.Typer(name=NAME, help=HELP, no_args_is_help=True), calls QaPersonasCommand().register(group),\n        # then app.add_typer(group, name=NAME, help=HELP). Holds no logic.\n\nModule `hscaffold.command.qa.personas`:\n\nclass QaPersonasCommand(LifecycleCommand)   # LifecycleCommand of hscaffold.command.lifecycle.lifecycle (register(app), _roots(), _leave(ctx, code))\n    NAME: ClassVar[str] = \"personas\"\n    HELP: ClassVar[str] = \"Draw the personas of the product from its specifications.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Print the inventory and write nothing.\"\n    def callback(self) -> Callable[..., None]   # returns self.personas\n    def personas(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=QaPersonasCommand.DRY_RUN_HELP)] = False) -> None\n        # self._leave(ctx, PersonaFlow(self._roots(), dry_run=dry_run).personas()). No branch, loop, try, with or comprehension.\n\n`hscaffold.command.hscaffold.HscaffoldCommand.application()` calls `QaCommand().register(app)` after the telemetry group, and its docstring's Returns names the qa group.\nThe SE errors of PersonaFlow (hscaffold.module.qa.persona.flow) reach ErrorReport, which exits with 1 and prints the cause and the action.",
    "done_when": "`uv run pytest tests/command/qa tests/command/test_hscaffold.py -n 2` passes. `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.command.qa.qa`:\n\nclass QaCommand\n    NAME: ClassVar[str] = \"qa\"\n    HELP: ClassVar[str] = \"Run the QA persona fleet of this project.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def register(self, app: typer.Typer) -> None\n        # Creates group = typer.Typer(name=NAME, help=HELP, no_args_is_help=True), calls QaPersonasCommand().register(group),\n        # then app.add_typer(group, name=NAME, help=HELP). Holds no logic.\n\nModule `hscaffold.command.qa.personas`:\n\nclass QaPersonasCommand(LifecycleCommand)   # LifecycleCommand of hscaffold.command.lifecycle.lifecycle (register(app), _roots(), _leave(ctx, code))\n    NAME: ClassVar[str] = \"personas\"\n    HELP: ClassVar[str] = \"Draw the personas of the product from its specifications.\"\n    DRY_RUN_HELP: ClassVar[str] = \"Print the inventory and write nothing.\"\n    def callback(self) -> Callable[..., None]   # returns self.personas\n    def personas(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=QaPersonasCommand.DRY_RUN_HELP)] = False) -> None\n        # self._leave(ctx, PersonaFlow(self._roots(), dry_run=dry_run).personas()). No branch, loop, try, with or comprehension.\n\n`hscaffold.command.hscaffold.HscaffoldCommand.application()` calls `QaCommand().register(app)` after the telemetry group, and its docstring's Returns names the qa group.\nThe SE errors of PersonaFlow (hscaffold.module.qa.persona.flow) reach ErrorReport, which exits with 1 and prints the cause and the action.",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "READMEs and graphs of module/qa, model/module/qa and command",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K16",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/qa/README.md",
      "src/hscaffold/module/qa/.graphify/",
      "src/hscaffold/model/module/qa/README.md",
      "src/hscaffold/model/module/qa/.graphify/",
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update the READMEs of the three folders whose code this ticket changes, following TKT-29 and the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, a Mermaid diagram, and a fresh graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\n1. src/hscaffold/module/qa/README.md:\n   - Mark T8.02 as built in the roadmap table, and update the status note and badges.\n   - Add a section on how the personas are drawn: the module-off check; SpecBundle's IDs, checksum and export; PersonaAgent's read-only headless run, its one retry and `agent-output-invalid`; the logging of denied reads; PersonaRoster's refusals and stable ids (draft, approved kept, retired); PersonaStore's byte-identical writes of `qa/personas/<id>.yaml` and `index.yaml`; the unchanged-checksum path; the dry run; the exit codes.\n   - Add a Mermaid flowchart that follows UC-F8-01's, and the persona/ tree in Structure.\n2. src/hscaffold/model/module/qa/README.md: add PersonaInventory (index.yaml) and its exceptions.\n3. src/hscaffold/command/README.md: add the `qa` group and `hscaffold qa personas [--dry-run]`, with its exit codes. This file and its .graphify/ are held by the open tickets T3.37 and T7.01, so this task runs only after both have merged.\n\nCite, as links from each README:\n- UC-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)\n- E-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)\n- BR-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)\n- BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)\n- REQ-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)\n- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)\n\nState the Proposed items as Proposed: the command name, `qa.personas-dir` defaulting to `qa/personas`, index.yaml and agent-output-invalid. Leave the container READMEs (src/hscaffold/README.md, src/hscaffold/module/README.md, src/hscaffold/model/README.md) alone: `ticket_tree.py integrate` redraws them. British English, no em dash. Never edit docs/specs/.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
