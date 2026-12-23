# 🎫 T9.14: Telemetry, opt-in and off by default

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-08](../../specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md)
- [📜 D50](../../specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)
- [🔌 I-T01-02: `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md)
- [🕶️ Privacy](../../specs/05-non-functional/privacy.md#measure)
- [Privacy](../../specs/05-non-functional/privacy.md)
<!-- /ticket:specs -->

## 📑 Summary

Adds opt-in telemetry, off by default, as REQ-T01-08 and D50 ask. An optional `telemetry` key of harness.yaml and a consent recorded on the person's machine must both be there before anything is queued or sent. `hscaffold telemetry on` prints every field with an example and asks for a confirmation, and `hscaffold telemetry off` writes the key and deletes the queue. An event holds only the command name, the outcome class, the engine's version and the system family. Events go to a local queue when a command ends, and a daemon thread of the next command delivers them, so a slow or unreachable collector changes neither the duration, the output nor the exit code.

The code sits in the layers of D54 (`model/module/telemetry/`, `module/telemetry/`, `command/telemetry/`), because the `layer-imports` test refuses a folder beside the layers. The acceptance tests are in `tests/telemetry/` with a local collector.

Wave 1 holds nine independent test tasks. The eight implementation tasks and the three README tasks follow. The files shared with open tickets are only READMEs and graphs, which are mergeable under TKT-16.

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the requirement and the decision that state them.
- The `telemetry` key, the name `HSCAFFOLD_TELEMETRY`, the outcome classes and the operating system family are Proposed in the specifications; the ticket keeps them as written there.
- [Privacy](../../specs/05-non-functional/privacy.md) NFR-PRIV-01 still says "no telemetry" (Proposed, before D50); the ticket follows the later decision D50 and treats the budget as zero calls with telemetry off.
- The address of the collector is not stated in the specifications; tests use a local stand-in and the ticket sets no production address.
- The ticket graph gives T9.14 no prerequisite ticket.
- TICKET.md and the ticket graph place the code in `src/hscaffold/telemetry/`. D54, the repository layout and the `layer-imports` test refuse a folder beside the layers, so the code goes in `model/module/telemetry/`, `module/telemetry/` and `command/telemetry/`. The acceptance tests stay in `tests/telemetry/`, and the unit tests mirror the source folders.
- harness.yaml is shared by a team through Git, so its key alone cannot mean that each person agreed. Nothing is queued or sent unless the key is true and the person agreed on this machine. The specifications say only 'a project and a machine that never turned it on'.
- The `telemetry` key is a plain boolean. Its default in the model is absent rather than false, so the files written today keep the same bytes.
- Acceptance criterion 8 says the existing tests pass as they are. One of them, `test_the_fields_follow_the_order_of_the_file`, lists every key of the schema, so the new key must be added to its list. No other existing test is changed by this plan.
- No specification gives the collector's address. It is read from a new variable, `HSCAFFOLD_TELEMETRY_COLLECTOR` (Proposed name), with no default. Until one is set, telemetry that is turned on sends and queues nothing, and the statement says so.
- The specifications name 'the command that turns it on' without its name. The plan adds `hscaffold telemetry on` and `hscaffold telemetry off` (Proposed names).
- `hscaffold telemetry on` and `off` write harness.yaml through the existing `HarnessConfigFile.write_keys`, which rewrites the YAML and so loses the file's comments, as it already does for the interview.
- The command name is the top-level one (`ticket`, not `ticket plan`), since it always comes from the registered commands and never from what the person typed. `--version`, the bare help and an unknown command are not counted.
- Outcome classes: exit code 0 is `ok`, 2 (invalid input) and 130 (cancelled by the person) are `refused`, and every other code or a crash is `failed`.
- D50 also mentions 'the adapters in use'. REQ-T01-08 and the ticket's criterion 3 say the event holds only four fields, so the adapters are left out.
- 'A CI run with no terminal' is read widely: nothing is queued or sent whenever `CI` is set or the input is no terminal. Commands run by an AI coding tool without a terminal are therefore not counted.
- An event is queued when its command ends and sent by the next command, in a daemon thread that nobody waits for. The last events of a person who stops using the engine are never sent, and an event may rarely be sent twice if the process ends between the answer and the removal from the queue.
- The consent and the queue are kept per project in `~/.hscaffold/telemetry/`, in a folder named by a digest of the project's path, with at most 500 events. The specifications state neither the place nor a limit.
- With `HSCAFFOLD_TELEMETRY` off, the queued events are deleted as well, and the values `false`, `no` and `0` count as `off`. The specifications state only `off`, and only that nothing is sent.
- `src/hscaffold/core/config/README.md` and `src/hscaffold/command/README.md`, with their graphs, are also held by T5.28 and by T5.07 and are owned here, because `check_plan.py` requires an owner. TKT-16 lists READMEs and graphs as mergeable files that hold nothing, so the ticket can run in its own worktree. No other file of this plan is held by an open ticket.
- NFR-PRIV-01 still says that no telemetry is sent. As TICKET.md says, the later decision D50 is followed, and the specification pages are not changed.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09) | 8 of 9 |
| 2 | [K10](#k10), [K12](#k12) | 2 of 2 |
| 3 | [K11](#k11), [K13](#k13) | 2 of 2 |
| 4 | [K14](#k14), [K15](#k15), [K18](#k18) | 3 of 3 |
| 5 | [K16](#k16) | 1 of 1 |
| 6 | [K17](#k17), [K19](#k19) | 2 of 2 |
| 7 | [K20](#k20) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the telemetry key of HarnessConfig | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K02](#k02) Tests of the quiet reading of the telemetry key | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests of the telemetry models | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of the telemetry queue and its errors | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of the delivery to the collector | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of the statement and the consent | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the telemetry around a command | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests of the telemetry command and its wiring | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K09](#k09) Acceptance tests with a local collector | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K10](#k10) The telemetry key of HarnessConfig | 🐍 implementer | [K01](#k01) | [K11](#k11), [K18](#k18) |
| 2 | [K12](#k12) The telemetry models | 🐍 implementer | [K03](#k03) | [K13](#k13), [K19](#k19) |
| 3 | [K11](#k11) The quiet reading of the telemetry key | 🐍 implementer | [K02](#k02), [K10](#k10) | [K15](#k15), [K18](#k18) |
| 3 | [K13](#k13) The telemetry queue and its errors | 🐍 implementer | [K04](#k04), [K12](#k12) | [K14](#k14), [K15](#k15) |
| 4 | [K14](#k14) The delivery to the collector and its factory | 🐍 implementer | [K05](#k05), [K13](#k13) | [K16](#k16) |
| 4 | [K15](#k15) The statement and the consent | 🐍 implementer | [K06](#k06), [K11](#k11), [K13](#k13) | [K16](#k16) |
| 4 | [K18](#k18) READMEs of the configuration folders | 📝 doc-writer | [K10](#k10), [K11](#k11) | none |
| 5 | [K16](#k16) The telemetry around a command | 🐍 implementer | [K07](#k07), [K14](#k14), [K15](#k15) | [K17](#k17), [K19](#k19) |
| 6 | [K17](#k17) The telemetry command and the wiring of every command | 🐍 implementer | [K08](#k08), [K09](#k09), [K16](#k16) | [K20](#k20) |
| 6 | [K19](#k19) READMEs of the telemetry module and its models | 📝 doc-writer | [K12](#k12), [K16](#k16) | none |
| 7 | [K20](#k20) README of the command folder | 📝 doc-writer | [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the telemetry key of HarnessConfig"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the quiet reading of the telemetry key"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the telemetry models"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the telemetry queue and its errors"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the delivery to the collector"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the statement and the consent"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the telemetry around a command"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the telemetry command and its wiring"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Acceptance tests with a local collector"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The telemetry key of HarnessConfig"]:::implementer
    K12["K12 · 🐍 implementer<br/>The telemetry models"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The quiet reading of the telemetry key"]:::implementer
    K13["K13 · 🐍 implementer<br/>The telemetry queue and its errors"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The delivery to the collector and its factory"]:::implementer
    K15["K15 · 🐍 implementer<br/>The statement and the consent"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs of the configuration folders"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The telemetry around a command"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The telemetry command and the wiring of every command"]:::implementer
    K19["K19 · 📝 doc-writer<br/>READMEs of the telemetry module and its models"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>README of the command folder"]:::doc_writer
  end
  K01 --> K10
  K03 --> K12
  K02 --> K11
  K10 --> K11
  K04 --> K13
  K12 --> K13
  K05 --> K14
  K13 --> K14
  K06 --> K15
  K11 --> K15
  K13 --> K15
  K10 --> K18
  K11 --> K18
  K07 --> K16
  K14 --> K16
  K15 --> K16
  K08 --> K17
  K09 --> K17
  K16 --> K17
  K12 --> K19
  K16 --> K19
  K17 --> K20
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the telemetry key of HarnessConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config/harness/config/test_config.py` passes, and `uv run pytest tests/model/core/config/harness/config/test_config.py` fails only because the key and its exception do not exist yet.

**Brief:**

Write the tests of the new optional top-level key `telemetry` of harness.yaml, in the existing class `TestHarnessConfig`.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: `AGENT.md`, Tests.

Cover:
- a file without the key is valid and `config.telemetry` is `None`;
- `true` and `false` are kept as booleans, and `None` stays `None`;
- a string, a number (0 and 1 included), a list and a mapping raise `SEHarnessConfigInvalidTelemetry`, whose cause names `telemetry` and whose action says true or false;
- `model_dump(mode="json", exclude_none=True)` of a config without the key holds no `telemetry`, so the files written today keep the same bytes;
- a round trip with `telemetry: true`.

The existing test `test_the_fields_follow_the_order_of_the_file` lists the whole schema: add `"telemetry"` after `"rules"` there. This is the only existing assertion you may change. Every other existing test stays as it is.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.harness.config.config`:
  class HarnessConfig(HarnessSection)
    new last field, after `rules`: `telemetry: Optional[bool] = Field(default=None, description=...)`
    `validate_telemetry(cls, value: JsonValue) -> Optional[bool]`, a `@field_validator("telemetry", mode="before")`: `None` gives `None`, a `bool` is returned, anything else (0 and 1 included) raises SEHarnessConfigInvalidTelemetry(f"Invalid telemetry: {value!r}.", "Must be true or false.").
Module `hscaffold.model.core.config.harness.config.exception` (defined in harness_config_exceptions.py, re-exported):
  class SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException)

### <a id="k02"></a>K02: Tests of the quiet reading of the telemetry key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/core/config/test_telemetry_key.py`

**Done when:** `uv run ruff check tests/core/config/test_telemetry_key.py` passes, and `uv run pytest tests/core/config/test_telemetry_key.py` fails only because the method and the key do not exist yet.

**Brief:**

Write `TestTelemetryKey`, the tests of `HarnessConfigFile.is_telemetry_on`, and of `write_keys` with the key `telemetry`.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 8, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

Every command will call this method, so it must never change today's output: it never raises and never logs above INFO.

Cover:
- `telemetry: true` and the YAML form `telemetry: on` give `True`;
- `False` for: the key absent, `false`, a string `"true"`, 1, an empty file, a file that is a list, a missing file, a folder, bytes that are not UTF-8, invalid YAML;
- each of those cases raises nothing and leaves no record above INFO in `caplog` (set the level to DEBUG);
- the file is never changed, and no value of it is logged;
- `write_keys({"telemetry": True}, path)` on a valid file adds the key at the end, keeps the other keys and returns `True`, and a second call returns `False`;
- `write_keys({"telemetry": "yes"}, path)` raises `SEHarnessFileKeyInvalid` and writes nothing.

The file name does not start with the name of a folder it sits in, as `AGENT.md` asks.

Interface (the tests and the code meet on it): Module `hscaffold.core.config.file`:
  class HarnessConfigFile
    `is_telemetry_on(self, path: Path) -> bool`: True only when the file is a readable UTF-8 YAML mapping whose top-level key `telemetry` is exactly the boolean true. False in every other case. Never raises, never writes, never logs above INFO, never logs a value.
    existing `write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`, which accepts `{"telemetry": True}` and `{"telemetry": False}` once HarnessConfig has the field, and raises the existing SEHarnessFileKeyInvalid (from `hscaffold.core.config.exception`) for any other value.

### <a id="k03"></a>K03: Tests of the telemetry models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/module/telemetry/test_enums.py`
- `tests/model/module/telemetry/event/test_event.py`
- `tests/model/module/telemetry/record/test_record.py`

**Done when:** `uv run ruff check tests/model/module/telemetry` passes, and `uv run pytest tests/model/module/telemetry` fails only because the modules do not exist yet.

**Brief:**

Write the tests of the telemetry enums (`TestEnums`), of the event (`TestTelemetryEvent`) and of the machine record (`TestTelemetryRecord`).

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3 and 4 and its Measure, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md). Rules: `AGENT.md`, Tests (the six tests of every model) and Pydantic models.

Cover for each model: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. For the event, which has no default, the first and third tests check that a missing field and `None` are refused.

Also cover, for the event:
- its fields are exactly `command`, `outcome`, `version`, `system`, in that order, and each has a description;
- a command that is a path, holds a space, a slash, a dot, an upper-case letter or a line break is refused, and so are one that is too long and an empty one;
- a version that is a path or holds a space is refused, while `0.1.0.dev0` and `1.2.3+local.1` are accepted;
- no exception message repeats the refused value.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.telemetry.enums` (StrEnum, @unique, sorted by name):
  class CommandOutcome: FAILED="failed", OK="ok", REFUSED="refused"
  class SystemFamily: LINUX="linux", MACOS="macos", OTHER="other", WINDOWS="windows"
  class TelemetryConsent: GRANTED="granted", REFUSED="refused"
Module `hscaffold.model.module.telemetry.event.event`:
  class TelemetryEvent(BaseModel), model_config extra="forbid", frozen=True
    ClassVars: COMMAND_PATTERN: re.Pattern[str] = ^[a-z][a-z0-9-]{0,31}$ (fullmatch), VERSION_PATTERN: re.Pattern[str] = ^[0-9A-Za-z.+!-]{1,64}$ (fullmatch)
    fields, all required, in this order: command: str, outcome: CommandOutcome, version: str, system: SystemFamily
    validators validate_command, validate_outcome, validate_version, validate_system (mode="before")
Module `hscaffold.model.module.telemetry.event.exception` (telemetry_event_exceptions.py, re-exported with a sorted __all__):
  SEInvalidTelemetryEventException(SEInvalidModelException), and its subclasses SETelemetryEventInvalidCommand, SETelemetryEventInvalidOutcome, SETelemetryEventInvalidSystem, SETelemetryEventInvalidVersion. Their messages never quote the refused value. A missing or unknown key raises pydantic.ValidationError.
Module `hscaffold.model.module.telemetry.record.record`:
  class TelemetryRecord(BaseModel), model_config extra="forbid", frozen=True
    fields: consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = [] (default_factory=list)
    validators validate_consent, validate_events (mode="before"): `None` gives the default, a list of mappings or of TelemetryEvent is accepted
Module `hscaffold.model.module.telemetry.record.exception` (telemetry_record_exceptions.py, re-exported with a sorted __all__):
  SEInvalidTelemetryRecordException(SEInvalidModelException), and its subclasses SETelemetryRecordInvalidConsent, SETelemetryRecordInvalidEvents (the value is not a list). An invalid event of the list raises its own SETelemetryEvent exception.

### <a id="k04"></a>K04: Tests of the telemetry queue and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/telemetry/queue/test_queue.py`
- `tests/module/telemetry/exception/test_telemetry_errors.py`

**Done when:** `uv run ruff check tests/module/telemetry/queue tests/module/telemetry/exception` passes, and `uv run pytest tests/module/telemetry/queue tests/module/telemetry/exception` fails only because the modules do not exist yet.

**Brief:**

Write `TestTelemetryQueue` and `TestTelemetryErrors`. The queue is the one file that holds, for one project on one machine, the person's consent and the events not sent yet.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 7, [privacy](docs/specs/05-non-functional/privacy.md#measure).

Use real files under `tmp_path`, with `home` and `project` as two folders of it. Cover:
- building a queue, `read`, `clear_events` and `remove` on a machine with no record create no file and no folder;
- `add` before any consent, or after a refused one, returns `False` and queues nothing;
- after `set_consent(GRANTED)`, `add` appends in order and a second instance reads the same events;
- `set_consent(REFUSED)` empties the events;
- at `EVENTS_MAX` events `add` returns `False` and the queue keeps its first events;
- `drop(n)` removes the first n events and keeps those added since, and is safe with n above the length;
- `clear_events` keeps the consent, and `remove` deletes the record, consent included, and may run twice;
- a record that is not JSON, or that the model refuses, reads as an empty record, with no log above INFO;
- two projects have two folders, whose names hold nothing of the project's path;
- while another `FileLock` holds the record's lock, `add` gives up quickly and returns `False`, and `set_consent` raises `SETelemetryBusyError`;
- the exit code of each error of the family.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.exception` (telemetry_errors.py, re-exported with a sorted __all__):
  class SETelemetryError(SEError)
  class SETelemetryBusyError(SETelemetryError): another process holds the record, exit code 1
  class SETelemetryProjectMissingError(SETelemetryError): no harness.yaml in the folder, EXIT_CODE = ExitCode.USAGE
  class SETelemetryUnattendedError(SETelemetryError): nobody can confirm, EXIT_CODE = ExitCode.USAGE
Module `hscaffold.module.telemetry.queue.queue`:
  class TelemetryQueue
    ClassVars: FOLDER_PARTS: Tuple[str, ...] = (".hscaffold", "telemetry"), RECORD_NAME: str = "record.json", LOCK_NAME: str = "record.lock", DIGEST_LENGTH: int = 16, EVENTS_MAX: int = 500, LOCK_TRIES: int = 10, LOCK_POLL_INTERVAL_S: float = 0.02
    __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None   (home is Path.home() when None; touches no file)
    @property folder -> Path: &lt;home>/.hscaffold/telemetry/&lt;first DIGEST_LENGTH hexadecimal characters of the SHA-256 of the resolved project path>
    @property path -> Path: folder / RECORD_NAME
    read(self) -> TelemetryRecord: an empty TelemetryRecord() when the file is missing, unreadable or invalid; never raises, never logs above INFO
    set_consent(self, consent: TelemetryConsent) -> None: GRANTED keeps the events, REFUSED empties them; raises SETelemetryBusyError when the lock is held by another
    add(self, event: TelemetryEvent) -> bool: False, with nothing written, when the consent is not GRANTED, the queue is full or the lock is held
    drop(self, count: int) -> None: removes the first count events; does nothing when the lock is held
    clear_events(self) -> None: removes the events and keeps the consent; touches nothing when there is no record or no event
    remove(self) -> None: deletes the record file when it exists, and creates nothing
Used models: hscaffold.model.module.telemetry.enums.TelemetryConsent (GRANTED, REFUSED), CommandOutcome (OK, REFUSED, FAILED), SystemFamily (LINUX, MACOS, WINDOWS, OTHER); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome, version: str, system); hscaffold.model.module.telemetry.record.record.TelemetryRecord(consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = []).

### <a id="k05"></a>K05: Tests of the delivery to the collector

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/telemetry/delivery/test_delivery.py`
- `tests/module/telemetry/delivery/factory/test_factory.py`

**Done when:** `uv run ruff check tests/module/telemetry/delivery` passes, and `uv run pytest tests/module/telemetry/delivery` fails only because the modules do not exist yet.

**Brief:**

Write `TestTelemetryDelivery` and `TestTelemetryDeliveryFactory`: one run that posts the queued events to the collector.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3, 4 and 6, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).

Use a real local HTTP server: reuse `tests/extension/adapter/http/scripted_server.py` if its interface lets you read the body and the headers received, and otherwise serve from a fixture inside the test class with `http.server`. Never use `unittest.mock`. Run the coroutine with `asyncio.run(delivery.execute())`. Cover:
- the queued events are sent in one POST whose JSON body is `{"events": [...]}`, each event with exactly the four fields, and the User-Agent is `hscaffold`, since the default one of Python would tell its version;
- an answer 2xx drops the events sent and sets `delivered_count`, and the next run sends nothing;
- an event added while the request is in flight stays in the queue;
- an empty queue makes no request;
- a 500, a closed port and a server slower than `timeout_s` raise nothing, keep the events and log nothing above INFO;
- while another holder has the delivery lock, nothing is sent;
- the lock is released after a success and after a failure;
- the factory builds a new `TelemetryDelivery` each time, with its inputs.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.delivery.delivery`:
  class TelemetryDelivery(AsyncRunnable)   (hscaffold.core.runnable.asynchronous)
    ClassVars: LOCK_NAME: str = "delivery.lock", TIMEOUT_S: float = 5.0, USER_AGENT: str = "hscaffold"
    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None   (TIMEOUT_S when None)
    attributes: queue, address, timeout_s, delivered_count: int = 0
    async initialize(self) -> None: tries the FileLock queue.folder / LOCK_NAME once, without waiting
    async run(self) -> None: without the lock or without events, returns; else one POST of {"events": [event.model_dump(mode="json"), ...]} with Content-Type application/json and the User-Agent USER_AGENT; on 2xx, queue.drop(number sent) and delivered_count = number sent; any failure of the network or any other status is logged at INFO by its type or status only and never raised
    async close(self) -> None: releases the lock, safely after a failed initialize
Module `hscaffold.module.telemetry.delivery.factory.factory`:
  class TelemetryDeliveryFactory(RunnableFactory[TelemetryDelivery])
    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None
    create(self) -> TelemetryDelivery
Used: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with folder: Path, read() -> TelemetryRecord (events: List[TelemetryEvent]), set_consent(TelemetryConsent), add(TelemetryEvent) -> bool, drop(count: int); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.file.lock.lock.FileLock(path) with try_acquire() -> bool and release().

### <a id="k06"></a>K06: Tests of the statement and the consent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/telemetry/statement/test_statement.py`
- `tests/module/telemetry/consent/test_consent.py`

**Done when:** `uv run ruff check tests/module/telemetry/statement tests/module/telemetry/consent` passes, and `uv run pytest tests/module/telemetry/statement tests/module/telemetry/consent` fails only because the modules do not exist yet.

**Brief:**

Write `TestTelemetryStatement` and `TestTelemetryConsentFlow`.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 2 and 7, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).

Stand-in terminal: a `TerminalConsole(ModeProbe(environment={}, stdout=out, stdin=keys))` whose `io.StringIO` streams answer `True` to `isatty`, as in `tests/core/terminal/prompt/conftest.py`.

Cover the statement:
- every name of `TelemetryEvent.model_fields` is printed, with its description, read from the model so that a new field cannot be left out;
- the example is printed, with its four values;
- it says that no code, path, name or content is sent;
- the collector's address is printed, or that none is set and nothing is sent yet.

Cover the flow:
- `turn_on` prints the statement before the question, and writes nothing before the answer;
- yes writes `telemetry: true` in harness.yaml and records the consent;
- no, and an empty line, leave harness.yaml and the home folder as they were when the key was not on;
- no with the key already `true` in the file records a refusal;
- without a terminal, `turn_on` raises `SETelemetryUnattendedError` and writes nothing;
- without harness.yaml, `turn_on` raises `SETelemetryProjectMissingError`;
- `turn_off` writes `telemetry: false` when the key was on, removes the record and its events, changes nothing in a file without the key, and may run twice;
- `request` gives `True` and records the consent on yes, `False` and a refusal on no, and `False` with nothing written when nobody can answer. It never writes harness.yaml.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.statement.statement`:
  class TelemetryStatement(TerminalView[TelemetryEvent])   (hscaffold.core.terminal.output.view.view)
    __init__(self, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    display(self, shown: TelemetryEvent) -> None: prints every field of TelemetryEvent.model_fields with its description, the given event as the example, what is never sent, and the address or that none is set
Module `hscaffold.module.telemetry.consent.consent`:
  class TelemetryConsentFlow
    ClassVars: CONFIG_NAME: str = "harness.yaml", KEY: str = "telemetry", QUESTION: str = "Turn telemetry on?", ANSWER_FROM: str = "hscaffold telemetry on"
    __init__(self, project: Path, queue: TelemetryQueue, example: TelemetryEvent, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    request(self) -> bool: for a key already on in the file: statement, then question; yes -> queue.set_consent(GRANTED) and True; no -> queue.set_consent(REFUSED) and False; unattended -> False, nothing printed nor written
    turn_on(self) -> None: raises SETelemetryProjectMissingError without harness.yaml and SETelemetryUnattendedError without a terminal, both before anything is printed; statement, then question (default no); yes -> HarnessConfigFile.write_keys({KEY: True}) then queue.set_consent(GRANTED); no -> nothing written, but queue.set_consent(REFUSED) when the key is already on
    turn_off(self) -> None: HarnessConfigFile.write_keys({KEY: False}) only when the key is on in the file, then queue.remove()
Module `hscaffold.module.telemetry.exception`: SETelemetryProjectMissingError, SETelemetryUnattendedError (exit code USAGE)
Used: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent, add, remove; HarnessConfigFile.is_telemetry_on(path: Path) -> bool; hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.terminal.prompt.confirm.ConfirmPrompt(console, question, answer_from, default) with ask() -> ConfirmAnswer.

### <a id="k07"></a>K07: Tests of the telemetry around a command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/telemetry/telemetry/test_decision.py`
- `tests/module/telemetry/telemetry/test_guard.py`

**Done when:** `uv run ruff check tests/module/telemetry/telemetry` passes, and `uv run pytest tests/module/telemetry/telemetry` fails only because the modules do not exist yet.

**Brief:**

Write `TestTelemetryDecision` (when telemetry applies, and what an event holds) and `TestTelemetryGuard` (what happens around a command).

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 to 8, [privacy](docs/specs/05-non-functional/privacy.md#measure).

Build `Telemetry` with folders of `tmp_path`, a given environment and a stand-in terminal whose streams answer `True` to `isatty` (see `tests/core/terminal/prompt/conftest.py`). The application given to `guard` is a small callable taking `prog_name`, which returns, calls `sys.exit` or raises.

Cover the decision:
- `is_active` is true only with the key on, the consent granted, a terminal, and the variable not off;
- `off`, `OFF`, `false`, `no` and `0` turn it off, and `HSCAFFOLD_TELEMETRY=on` alone never turns it on;
- `CI` set, or an input that is no terminal, turns it off;
- `collector` gives the address for http and https, and `None` when the variable is unset, empty, `file:///x` or has no host;
- `build_event`: code 0 is `ok`, 2 and 130 are `refused`, 1 and any other are `failed`.

Cover the guard:
- the returned code, the `SystemExit` with its code, and any other exception reach the caller unchanged;
- one event is queued per named command, and none when the command has no name;
- an exception that is neither an SE exception nor an exit counts as `failed`;
- with no key, no file is created in the home folder;
- with the key removed or `false`, the record of an earlier run is deleted, also without a terminal;
- with the variable off, the queued events are deleted and nothing is queued;
- without a collector address, nothing is queued;
- a key put on by hand with no consent shows the statement and asks before the command's output, once, and never for the command `telemetry`, nor when the output is no terminal;
- an end of input at that question does not stop the command;
- a home folder that cannot be written changes neither the code nor the result.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry`:
  class Telemetry
    ClassVars: SWITCH_VARIABLE: str = "HSCAFFOLD_TELEMETRY", OFF_VALUES: Tuple[str, ...] = ("0", "false", "no", "off"), COLLECTOR_VARIABLE: str = "HSCAFFOLD_TELEMETRY_COLLECTOR", SCHEMES: Tuple[str, ...] = ("http", "https"), OWN_COMMAND: str = "telemetry", EXAMPLE_COMMAND: str = "doctor"
    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None   (touches no file and never reads the working folder: Path.cwd() and Path.home() are read at each call when None; environment is os.environ when None)
    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (the daemon thread of this run, which a test may join)
    build_event(self, command: str, code: int) -> TelemetryEvent: 0 -> OK; 2 and 130 -> REFUSED; any other -> FAILED; version from PackageVersion.read(); system from platform.system()
    collector(self) -> Optional[str]: the address of COLLECTOR_VARIABLE when it is http or https with a host, else None
    is_active(self) -> bool: the key is on in &lt;project>/harness.yaml, SWITCH_VARIABLE is not in OFF_VALUES (case ignored), console.probe.is_interactive(), and the recorded consent is GRANTED
    record_command(self, name: Optional[str]) -> None: keeps the name; when the key is on, the switch is not off, the terminal is interactive with an output that is a terminal, no consent is recorded and the name is neither None nor OWN_COMMAND, calls TelemetryConsentFlow.request(); raises no Exception
    guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode: begins, calls report.guard(application, name), ends whatever happens; returns its code, and lets SystemExit and every other exception through unchanged
    turn_on(self) -> None and turn_off(self) -> None: call TelemetryConsentFlow, and raise what it raises
  begin: key not on -> queue.remove(); switch off -> queue.clear_events(); active, with a collector and queued events -> a daemon thread executes one TelemetryDelivery, never joined
  end: active, with a collector and a named command -> queue.add(build_event(command, code))
Used: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent(TelemetryConsent), add, clear_events, remove; hscaffold.core.terminal.error.report.ErrorReport().guard(application: Callable[..., None], name: str) -> ExitCode.

### <a id="k08"></a>K08: Tests of the telemetry command and its wiring

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/command/telemetry/test_telemetry.py`
- `tests/command/telemetry/test_main.py`

**Done when:** `uv run ruff check tests/command/telemetry` passes, and `uv run pytest tests/command/telemetry` fails only because the modules do not exist yet.

**Brief:**

Write `TestTelemetryCommand` and `TestTelemetryMain`.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 2, 7 and 8, [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Cover the command:
- the group `telemetry` is registered with its help, and has exactly the commands `on` and `off`, each with a help;
- `on` then yes, on a stand-in terminal, turns telemetry on, and `off` turns it off (the key in harness.yaml and the record in the given home folder);
- `on` without a terminal ends with exit code 2 and writes nothing, through `ErrorReport().guard`.

Cover the wiring:
- `HscaffoldCommand(telemetry=...)` gives the name of the command called to `Telemetry.record_command`: after `doctor --help`, `telemetry.command` is `doctor`;
- after `--version`, and after an unknown command such as `/home/someone/secret`, it stays `None`, so a text the person typed is never taken as a command name;
- `HscaffoldCommand.main()`, with `sys.argv` set by `monkeypatch` to `--version`, exits 0 in a folder with no harness.yaml and creates nothing in that folder nor in a `.hscaffold` folder of the home folder.

Set `HOME` and `USERPROFILE` to a folder of `tmp_path`. Typer reads `sys.argv`, so set it with `monkeypatch` when you go through `guard` or `main`.

Interface (the tests and the code meet on it): Module `hscaffold.command.telemetry.telemetry`:
  class TelemetryCommand
    ClassVars: NAME: str = "telemetry", HELP: str, ON_HELP: str, OFF_HELP: str
    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None
    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`
    turn_on(self) -> None: calls telemetry.turn_on()
    turn_off(self) -> None: calls telemetry.turn_off()
Module `hscaffold.command.hscaffold`:
  class HscaffoldCommand
    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry
    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled
    application(): also registers TelemetryCommand(self.telemetry)
    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))
Module `hscaffold.module.telemetry.telemetry`:
  class Telemetry
    ClassVars: SWITCH_VARIABLE: str = "HSCAFFOLD_TELEMETRY", COLLECTOR_VARIABLE: str = "HSCAFFOLD_TELEMETRY_COLLECTOR"
    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)
    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]
Each project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).
Exit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).
The body received by the collector is {"events": [{"command", "outcome", "version", "system"}, ...]}, sent as a POST by the command that follows the one counted.

### <a id="k09"></a>K09: Acceptance tests with a local collector

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/telemetry/conftest.py`
- `tests/telemetry/collector/server.py`
- `tests/telemetry/run/session.py`
- `tests/telemetry/test_default.py`
- `tests/telemetry/test_agreement.py`
- `tests/telemetry/test_content.py`
- `tests/telemetry/test_silence.py`
- `tests/telemetry/test_trouble.py`

**Done when:** `uv run ruff check tests/telemetry` passes, and `uv run pytest tests/telemetry` fails only because the modules of `src/` do not exist yet.

**Brief:**

Write the acceptance tests of [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), one file per group of criteria, with [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md) and the budget of [privacy](docs/specs/05-non-functional/privacy.md#measure) (telemetry calls with telemetry off: 0). They run on Linux, macOS and Windows, so use no pseudo-terminal.

Two stand-ins, yours:
- `tests/telemetry/collector/server.py`, class `StandInCollector`: an HTTP server on 127.0.0.1 in a thread, which keeps the body and the headers of each request, and can answer late or with a given status;
- `tests/telemetry/run/session.py`, class `CommandSession`: one project folder, one home folder and an environment. It runs the real application in the process: it sets `sys.argv`, the working folder, `HOME` and `USERPROFILE` with `monkeypatch`, builds `HscaffoldCommand(telemetry=Telemetry(...))` with a console whose streams answer `True` to `isatty`, calls `guard`, and returns the exit code, the output and the duration. It can join `telemetry.delivery` to make a delivery certain.

Tests:
- `test_default.py` (criteria 1 and 8): for each registered command with `--help`, and for real runs of `doctor` and `spec check`, with no key: no connection is opened (make `socket.socket.connect` record and refuse) and no file appears under `.hscaffold` of the home folder;
- `test_agreement.py` (criterion 2): the four fields and an example are printed before the question, nothing is sent or queued before yes nor after no, and the same holds for a key put on by hand;
- `test_content.py` (criteria 3 and 4): with a project whose folder, name, description, files and typed arguments hold planted texts, and with commands that succeed, are refused and fail, the body holds exactly the four keys with the expected values, and no planted text, user name or path is in the body or the headers;
- `test_silence.py` (criteria 5 and 7): nothing is sent with the variable off, with `CI` set and no terminal, and after `telemetry off`, whose next command leaves no queued event;
- `test_trouble.py` (criterion 6): with a closed port and with a collector that answers after several seconds, the exit code and the output equal those of the same command with telemetry off, and the command ends well before the collector answers. Use a wide margin, so that a slow CI machine does not fail it.

No file name starts with the name of a folder it sits in, and there is no `__init__.py` in tests, as `AGENT.md` asks.

Interface (the tests and the code meet on it): Module `hscaffold.command.telemetry.telemetry`:
  class TelemetryCommand
    ClassVars: NAME: str = "telemetry", HELP: str, ON_HELP: str, OFF_HELP: str
    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None
    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`
    turn_on(self) -> None: calls telemetry.turn_on()
    turn_off(self) -> None: calls telemetry.turn_off()
Module `hscaffold.command.hscaffold`:
  class HscaffoldCommand
    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry
    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled
    application(): also registers TelemetryCommand(self.telemetry)
    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))
Module `hscaffold.module.telemetry.telemetry`:
  class Telemetry
    ClassVars: SWITCH_VARIABLE: str = "HSCAFFOLD_TELEMETRY", COLLECTOR_VARIABLE: str = "HSCAFFOLD_TELEMETRY_COLLECTOR"
    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)
    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]
Each project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).
Exit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).
The body received by the collector is {"events": [{"command", "outcome", "version", "system"}, ...]}, sent as a POST by the command that follows the one counted.

### <a id="k10"></a>K10: The telemetry key of HarnessConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/harness/config/config.py`
- `src/hscaffold/model/core/config/harness/config/exception/__init__.py`
- `src/hscaffold/model/core/config/harness/config/exception/harness_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config tests/core/config -n 2` (but for the tests of `is_telemetry_on`), `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src/hscaffold/model/core/config` pass.

**Brief:**

Add the optional top-level key `telemetry` to `HarnessConfig`, with its validator and its exception.

Specifications: [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

- The default is `None`, never `False`: `HarnessConfigFile.dump` leaves `None` out, so the files written today keep the same bytes.
- Follow the field `rules` and its validator in the same file. List the field under `Attributes:`.
- Keep the exceptions sorted by name after their base, and `__all__` sorted.
- The model never logs.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.harness.config.config`:
  class HarnessConfig(HarnessSection)
    new last field, after `rules`: `telemetry: Optional[bool] = Field(default=None, description=...)`
    `validate_telemetry(cls, value: JsonValue) -> Optional[bool]`, a `@field_validator("telemetry", mode="before")`: `None` gives `None`, a `bool` is returned, anything else (0 and 1 included) raises SEHarnessConfigInvalidTelemetry(f"Invalid telemetry: {value!r}.", "Must be true or false.").
Module `hscaffold.model.core.config.harness.config.exception` (defined in harness_config_exceptions.py, re-exported):
  class SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException)

### <a id="k12"></a>K12: The telemetry models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/telemetry/__init__.py`
- `src/hscaffold/model/module/telemetry/enums.py`
- `src/hscaffold/model/module/telemetry/event/__init__.py`
- `src/hscaffold/model/module/telemetry/event/event.py`
- `src/hscaffold/model/module/telemetry/event/exception/__init__.py`
- `src/hscaffold/model/module/telemetry/event/exception/telemetry_event_exceptions.py`
- `src/hscaffold/model/module/telemetry/record/__init__.py`
- `src/hscaffold/model/module/telemetry/record/record.py`
- `src/hscaffold/model/module/telemetry/record/exception/__init__.py`
- `src/hscaffold/model/module/telemetry/record/exception/telemetry_record_exceptions.py`

**Done when:** `uv run pytest tests/model/module/telemetry`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/telemetry` and `uv run mypy src/hscaffold/model/module/telemetry` pass.

**Brief:**

Write the enums, the event and the machine record of telemetry.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3 and 4, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

- **The event is the privacy boundary**: extra fields are forbidden, and the patterns refuse anything that could be a path, a sentence or a name. No message quotes the refused value.
- The description of each field is shown to the person before they agree, so write it as a plain sentence that says what the field holds.
- Models never log, import only `hscaffold.model` and `hscaffold.core.exception`, and use no `@classmethod`. Look at `src/hscaffold/model/core/config/git/config.py` for the style of a validator.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.telemetry.enums` (StrEnum, @unique, sorted by name):
  class CommandOutcome: FAILED="failed", OK="ok", REFUSED="refused"
  class SystemFamily: LINUX="linux", MACOS="macos", OTHER="other", WINDOWS="windows"
  class TelemetryConsent: GRANTED="granted", REFUSED="refused"
Module `hscaffold.model.module.telemetry.event.event`:
  class TelemetryEvent(BaseModel), model_config extra="forbid", frozen=True
    ClassVars: COMMAND_PATTERN: re.Pattern[str] = ^[a-z][a-z0-9-]{0,31}$ (fullmatch), VERSION_PATTERN: re.Pattern[str] = ^[0-9A-Za-z.+!-]{1,64}$ (fullmatch)
    fields, all required, in this order: command: str, outcome: CommandOutcome, version: str, system: SystemFamily
    validators validate_command, validate_outcome, validate_version, validate_system (mode="before")
Module `hscaffold.model.module.telemetry.event.exception` (telemetry_event_exceptions.py, re-exported with a sorted __all__):
  SEInvalidTelemetryEventException(SEInvalidModelException), and its subclasses SETelemetryEventInvalidCommand, SETelemetryEventInvalidOutcome, SETelemetryEventInvalidSystem, SETelemetryEventInvalidVersion. Their messages never quote the refused value. A missing or unknown key raises pydantic.ValidationError.
Module `hscaffold.model.module.telemetry.record.record`:
  class TelemetryRecord(BaseModel), model_config extra="forbid", frozen=True
    fields: consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = [] (default_factory=list)
    validators validate_consent, validate_events (mode="before"): `None` gives the default, a list of mappings or of TelemetryEvent is accepted
Module `hscaffold.model.module.telemetry.record.exception` (telemetry_record_exceptions.py, re-exported with a sorted __all__):
  SEInvalidTelemetryRecordException(SEInvalidModelException), and its subclasses SETelemetryRecordInvalidConsent, SETelemetryRecordInvalidEvents (the value is not a list). An invalid event of the list raises its own SETelemetryEvent exception.

### <a id="k11"></a>K11: The quiet reading of the telemetry key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K10](#k10) | [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/file.py`

**Done when:** `uv run pytest tests/core/config -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/config` and `uv run mypy src/hscaffold/core/config` pass.

**Brief:**

Add `HarnessConfigFile.is_telemetry_on`. `HarnessConfigFile` is the only class that reads harness.yaml, so the method goes there.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 8, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

**Every command will call it, on files that may be missing or broken, and today's output must not change.** The helpers `_read` and `_parse` log at ERROR, which reaches stderr, so do not call them: read the bytes as UTF-8, parse with `yaml.safe_load`, and catch `OSError`, `UnicodeDecodeError` and `yaml.YAMLError` with a DEBUG log of the type name only. Never log a value. Change no other method.

Interface (the tests and the code meet on it): Module `hscaffold.core.config.file`:
  class HarnessConfigFile
    `is_telemetry_on(self, path: Path) -> bool`: True only when the file is a readable UTF-8 YAML mapping whose top-level key `telemetry` is exactly the boolean true. False in every other case. Never raises, never writes, never logs above INFO, never logs a value.
    existing `write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`, which accepts `{"telemetry": True}` and `{"telemetry": False}` once HarnessConfig has the field, and raises the existing SEHarnessFileKeyInvalid (from `hscaffold.core.config.exception`) for any other value.

### <a id="k13"></a>K13: The telemetry queue and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K12](#k12) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/__init__.py`
- `src/hscaffold/module/telemetry/exception/__init__.py`
- `src/hscaffold/module/telemetry/exception/telemetry_errors.py`
- `src/hscaffold/module/telemetry/queue/__init__.py`
- `src/hscaffold/module/telemetry/queue/queue.py`

**Done when:** `uv run pytest tests/module/telemetry/queue tests/module/telemetry/exception`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.

**Brief:**

Write the error family and `TelemetryQueue`, the one class that reads and writes the record of a project on this machine.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 7, [D54](docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).

- Write through `TextFile.replace_text` (`src/hscaffold/core/file/text/text.py`), which is atomic, and lock with `FileLock.try_acquire` (`src/hscaffold/core/file/lock/lock.py`) in a short loop of `LOCK_TRIES`. Do not use `FileLock.acquire`: it logs an ERROR on a timeout, which would reach stderr, and a command must not wait.
- Check that the record exists before taking the lock in `clear_events` and `remove`, so that a machine that never turned telemetry on gets no file and no folder.
- `remove` deletes the file without the lock. `add` reads the consent again under the lock.
- A full queue refuses the new event and keeps the old ones, so that `drop` always removes the events that were sent.
- The folder's name is a digest of the project's path. The path itself is written nowhere.
- Nothing above INFO in the quiet paths, and an ERROR log just before each `raise`.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.exception` (telemetry_errors.py, re-exported with a sorted __all__):
  class SETelemetryError(SEError)
  class SETelemetryBusyError(SETelemetryError): another process holds the record, exit code 1
  class SETelemetryProjectMissingError(SETelemetryError): no harness.yaml in the folder, EXIT_CODE = ExitCode.USAGE
  class SETelemetryUnattendedError(SETelemetryError): nobody can confirm, EXIT_CODE = ExitCode.USAGE
Module `hscaffold.module.telemetry.queue.queue`:
  class TelemetryQueue
    ClassVars: FOLDER_PARTS: Tuple[str, ...] = (".hscaffold", "telemetry"), RECORD_NAME: str = "record.json", LOCK_NAME: str = "record.lock", DIGEST_LENGTH: int = 16, EVENTS_MAX: int = 500, LOCK_TRIES: int = 10, LOCK_POLL_INTERVAL_S: float = 0.02
    __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None   (home is Path.home() when None; touches no file)
    @property folder -> Path: &lt;home>/.hscaffold/telemetry/&lt;first DIGEST_LENGTH hexadecimal characters of the SHA-256 of the resolved project path>
    @property path -> Path: folder / RECORD_NAME
    read(self) -> TelemetryRecord: an empty TelemetryRecord() when the file is missing, unreadable or invalid; never raises, never logs above INFO
    set_consent(self, consent: TelemetryConsent) -> None: GRANTED keeps the events, REFUSED empties them; raises SETelemetryBusyError when the lock is held by another
    add(self, event: TelemetryEvent) -> bool: False, with nothing written, when the consent is not GRANTED, the queue is full or the lock is held
    drop(self, count: int) -> None: removes the first count events; does nothing when the lock is held
    clear_events(self) -> None: removes the events and keeps the consent; touches nothing when there is no record or no event
    remove(self) -> None: deletes the record file when it exists, and creates nothing
Used models: hscaffold.model.module.telemetry.enums.TelemetryConsent (GRANTED, REFUSED), CommandOutcome (OK, REFUSED, FAILED), SystemFamily (LINUX, MACOS, WINDOWS, OTHER); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome, version: str, system); hscaffold.model.module.telemetry.record.record.TelemetryRecord(consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = []).

### <a id="k14"></a>K14: The delivery to the collector and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K13](#k13) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/delivery/__init__.py`
- `src/hscaffold/module/telemetry/delivery/delivery.py`
- `src/hscaffold/module/telemetry/delivery/factory/__init__.py`
- `src/hscaffold/module/telemetry/delivery/factory/factory.py`

**Done when:** `uv run pytest tests/module/telemetry/delivery`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.

**Brief:**

Write `TelemetryDelivery`, an `AsyncRunnable` that posts the queued events once, and its factory.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3, 4 and 6, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).

- Use `urllib.request` of the standard library: no new dependency.
- **Call `urlopen` directly in `run`, never through `asyncio.to_thread` or an executor.** The delivery runs alone in its own event loop, in a daemon thread. The threads of an executor are joined when Python exits, which would make the command wait for a slow collector.
- `AsyncRunnable.execute` logs an ERROR when `run` raises, which would reach stderr: catch `OSError` and `HTTPException` in `run`, and log the type name at INFO. `initialize` must not raise either when the lock file cannot be opened.
- Set the User-Agent, so that the Python version is not sent.
- Never log the address or the body.
- The delivery lock stops two commands that run at once from sending the same events twice.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.delivery.delivery`:
  class TelemetryDelivery(AsyncRunnable)   (hscaffold.core.runnable.asynchronous)
    ClassVars: LOCK_NAME: str = "delivery.lock", TIMEOUT_S: float = 5.0, USER_AGENT: str = "hscaffold"
    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None   (TIMEOUT_S when None)
    attributes: queue, address, timeout_s, delivered_count: int = 0
    async initialize(self) -> None: tries the FileLock queue.folder / LOCK_NAME once, without waiting
    async run(self) -> None: without the lock or without events, returns; else one POST of {"events": [event.model_dump(mode="json"), ...]} with Content-Type application/json and the User-Agent USER_AGENT; on 2xx, queue.drop(number sent) and delivered_count = number sent; any failure of the network or any other status is logged at INFO by its type or status only and never raised
    async close(self) -> None: releases the lock, safely after a failed initialize
Module `hscaffold.module.telemetry.delivery.factory.factory`:
  class TelemetryDeliveryFactory(RunnableFactory[TelemetryDelivery])
    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None
    create(self) -> TelemetryDelivery
Used: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with folder: Path, read() -> TelemetryRecord (events: List[TelemetryEvent]), set_consent(TelemetryConsent), add(TelemetryEvent) -> bool, drop(count: int); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.file.lock.lock.FileLock(path) with try_acquire() -> bool and release().

### <a id="k15"></a>K15: The statement and the consent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K11](#k11), [K13](#k13) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/statement/__init__.py`
- `src/hscaffold/module/telemetry/statement/statement.py`
- `src/hscaffold/module/telemetry/consent/__init__.py`
- `src/hscaffold/module/telemetry/consent/consent.py`

**Done when:** `uv run pytest tests/module/telemetry/statement tests/module/telemetry/consent`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.

**Brief:**

Write `TelemetryStatement`, which shows every field telemetry would send, and `TelemetryConsentFlow`, which turns telemetry on and off.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 2 and 7, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).

- The statement reads the fields and their descriptions from `TelemetryEvent.model_fields`: never a second list, which could drift from what is sent.
- **Nothing is written before the person says yes.** The question is a `ConfirmPrompt` with `default=False`. Check `console.probe.is_interactive()` before printing.
- Write harness.yaml only through `HarnessConfigFile.write_keys`, and the consent only through `TelemetryQueue`. On yes, write the key first, then the consent.
- End each flow with one line on the console that says what is now true: on, still off, or off with the queued events deleted. When no collector address is set, say that nothing is sent or queued yet.
- Print only through `TerminalConsole`. Look at `src/hscaffold/module/setup/interview/mode/report/report.py` for a `TerminalView`.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.statement.statement`:
  class TelemetryStatement(TerminalView[TelemetryEvent])   (hscaffold.core.terminal.output.view.view)
    __init__(self, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    display(self, shown: TelemetryEvent) -> None: prints every field of TelemetryEvent.model_fields with its description, the given event as the example, what is never sent, and the address or that none is set
Module `hscaffold.module.telemetry.consent.consent`:
  class TelemetryConsentFlow
    ClassVars: CONFIG_NAME: str = "harness.yaml", KEY: str = "telemetry", QUESTION: str = "Turn telemetry on?", ANSWER_FROM: str = "hscaffold telemetry on"
    __init__(self, project: Path, queue: TelemetryQueue, example: TelemetryEvent, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    request(self) -> bool: for a key already on in the file: statement, then question; yes -> queue.set_consent(GRANTED) and True; no -> queue.set_consent(REFUSED) and False; unattended -> False, nothing printed nor written
    turn_on(self) -> None: raises SETelemetryProjectMissingError without harness.yaml and SETelemetryUnattendedError without a terminal, both before anything is printed; statement, then question (default no); yes -> HarnessConfigFile.write_keys({KEY: True}) then queue.set_consent(GRANTED); no -> nothing written, but queue.set_consent(REFUSED) when the key is already on
    turn_off(self) -> None: HarnessConfigFile.write_keys({KEY: False}) only when the key is on in the file, then queue.remove()
Module `hscaffold.module.telemetry.exception`: SETelemetryProjectMissingError, SETelemetryUnattendedError (exit code USAGE)
Used: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent, add, remove; HarnessConfigFile.is_telemetry_on(path: Path) -> bool; hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.terminal.prompt.confirm.ConfirmPrompt(console, question, answer_from, default) with ask() -> ConfirmAnswer.

### <a id="k18"></a>K18: READMEs of the configuration folders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`
- `src/hscaffold/core/config/README.md`
- `src/hscaffold/core/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config` print nothing.

**Brief:**

Update the READMEs of the two folders whose code changed, and redraw their graphs, with the `readme` skill (TKT-29, `docs/harness/rules/tkt-29.md`).

Specifications: [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md).

- `src/hscaffold/model/core/config/README.md`: the optional key `telemetry` of the root (true or false, absent unless the file writes it, Proposed key), and `SEHarnessConfigInvalidTelemetry`.
- `src/hscaffold/core/config/README.md`: `HarnessConfigFile.is_telemetry_on`, which reads one key quietly, and why it never raises nor logs an error.

Another open ticket changes `src/hscaffold/core/config/README.md`: add your own lines and rewrite none of the others, so that the two merge (TKT-16). Plain British English, no em dash.

### <a id="k16"></a>K16: The telemetry around a command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K14](#k14), [K15](#k15) | [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/telemetry.py`
- `tests/core/credential/leak/test_token_leaks.py`

**Done when:** `uv run pytest tests/module/telemetry -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.

**Brief:**

Write `Telemetry`, the one class the command layer calls: it decides whether telemetry applies, builds the event, and works around a command without changing it.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 to 8, [privacy](docs/specs/05-non-functional/privacy.md#measure), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- **Telemetry never changes a command.** The steps before and after it, and `record_command`, catch every `Exception`, and log its type name at INFO: a WARNING would reach stderr. This is the one broad `except` `AGENT.md` allows, so say why under `Notes:`. `KeyboardInterrupt` and `SystemExit` go through.
- Typer ends a command with `SystemExit`, whose code may be `None` (success), an integer or a text (failure). `ErrorReport.guard` returns the code of an SE exception. Any other exception counts as a failure.
- The delivery runs in `Thread(daemon=True)`, which executes `TelemetryDeliveryFactory(...).create()` with `asyncio.run`, is kept in `delivery` and is never joined. Catch everything inside the thread, since an uncaught error there prints a traceback.
- An event is queued when the command ends, and the next command delivers it.
- The constructor reads neither the working folder nor the home folder, so that `hscaffold --version` still works in a folder that was deleted.
- Use `match` on the exit codes and on the system's name.

Interface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry`:
  class Telemetry
    ClassVars: SWITCH_VARIABLE: str = "HSCAFFOLD_TELEMETRY", OFF_VALUES: Tuple[str, ...] = ("0", "false", "no", "off"), COLLECTOR_VARIABLE: str = "HSCAFFOLD_TELEMETRY_COLLECTOR", SCHEMES: Tuple[str, ...] = ("http", "https"), OWN_COMMAND: str = "telemetry", EXAMPLE_COMMAND: str = "doctor"
    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None   (touches no file and never reads the working folder: Path.cwd() and Path.home() are read at each call when None; environment is os.environ when None)
    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (the daemon thread of this run, which a test may join)
    build_event(self, command: str, code: int) -> TelemetryEvent: 0 -> OK; 2 and 130 -> REFUSED; any other -> FAILED; version from PackageVersion.read(); system from platform.system()
    collector(self) -> Optional[str]: the address of COLLECTOR_VARIABLE when it is http or https with a host, else None
    is_active(self) -> bool: the key is on in &lt;project>/harness.yaml, SWITCH_VARIABLE is not in OFF_VALUES (case ignored), console.probe.is_interactive(), and the recorded consent is GRANTED
    record_command(self, name: Optional[str]) -> None: keeps the name; when the key is on, the switch is not off, the terminal is interactive with an output that is a terminal, no consent is recorded and the name is neither None nor OWN_COMMAND, calls TelemetryConsentFlow.request(); raises no Exception
    guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode: begins, calls report.guard(application, name), ends whatever happens; returns its code, and lets SystemExit and every other exception through unchanged
    turn_on(self) -> None and turn_off(self) -> None: call TelemetryConsentFlow, and raise what it raises
  begin: key not on -> queue.remove(); switch off -> queue.clear_events(); active, with a collector and queued events -> a daemon thread executes one TelemetryDelivery, never joined
  end: active, with a collector and a named command -> queue.add(build_event(command, code))
Used: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent(TelemetryConsent), add, clear_events, remove; hscaffold.core.terminal.error.report.ErrorReport().guard(application: Callable[..., None], name: str) -> ExitCode.

### <a id="k17"></a>K17: The telemetry command and the wiring of every command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K09](#k09), [K16](#k16) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/telemetry/__init__.py`
- `src/hscaffold/command/telemetry/telemetry.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command tests/telemetry -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass.

**Brief:**

Add the group `hscaffold telemetry on|off`, and run every command through `Telemetry.guard`.

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [D54](docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).

- A command class holds no logic (no branch, loop, `try`, `with` or comprehension). Follow `src/hscaffold/command/credential/credential.py` for the group.
- `ctx.invoked_subcommand` is a name Typer found among the registered commands, so it never holds a text the person typed. Never read `sys.argv`.
- Keep the logger as the last argument of `HscaffoldCommand`, and build `Telemetry(version=self.version)` by default. Update the docstrings of the class, of `application` and of `main`.
- The icons of the theme stay as they are.
- The acceptance tests of `tests/telemetry/` must pass now. If one fails because of another task's file, report it in `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.command.telemetry.telemetry`:
  class TelemetryCommand
    ClassVars: NAME: str = "telemetry", HELP: str, ON_HELP: str, OFF_HELP: str
    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None
    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`
    turn_on(self) -> None: calls telemetry.turn_on()
    turn_off(self) -> None: calls telemetry.turn_off()
Module `hscaffold.command.hscaffold`:
  class HscaffoldCommand
    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry
    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled
    application(): also registers TelemetryCommand(self.telemetry)
    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))
Module `hscaffold.module.telemetry.telemetry`:
  class Telemetry
    ClassVars: SWITCH_VARIABLE: str = "HSCAFFOLD_TELEMETRY", COLLECTOR_VARIABLE: str = "HSCAFFOLD_TELEMETRY_COLLECTOR"
    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)
    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]
Each project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).
Exit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).
The body received by the collector is {"events": [{"command", "outcome", "version", "system"}, ...]}, sent as a POST by the command that follows the one counted.

### <a id="k19"></a>K19: READMEs of the telemetry module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K12](#k12), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/telemetry/README.md`
- `src/hscaffold/module/telemetry/.graphify/`
- `src/hscaffold/model/module/telemetry/README.md`
- `src/hscaffold/model/module/telemetry/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/telemetry` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/telemetry` print nothing.

**Brief:**

Write the READMEs of the two new folders, with their graphs, with the `readme` skill (TKT-29, `docs/harness/rules/tkt-29.md`).

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [privacy](docs/specs/05-non-functional/privacy.md).

Say in the module's README, from the code:
- that nothing is sent unless the key is on in harness.yaml and the person agreed on this machine;
- the four fields of an event, and what is never sent;
- where the consent and the queued events are kept, and when they are deleted;
- that an event is sent by the command after the one it counts, in a thread nobody waits for;
- the variables `HSCAFFOLD_TELEMETRY` and `HSCAFFOLD_TELEMETRY_COLLECTOR`, and that the engine ships no collector address, so nothing is sent until one is set;
- a Mermaid diagram of the path from the command to the collector.

The models' README describes the enums, the event, the record and their exceptions. Mark as Proposed what the specifications mark so. Plain British English, no em dash.

### <a id="k20"></a>K20: README of the command folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update the README of the command folder and redraw its graph, with the `readme` skill (TKT-29, `docs/harness/rules/tkt-29.md`).

Specifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).

Add the group `hscaffold telemetry on|off` (what each does, and its exit codes), and that `HscaffoldCommand.main` runs every command through `Telemetry.guard`, which changes neither its output nor its exit code.

Another open ticket changes this README: add your own lines and rewrite none of the others, so that the two merge (TKT-16). Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the telemetry key of HarnessConfig",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Write the tests of the new optional top-level key `telemetry` of harness.yaml, in the existing class `TestHarnessConfig`.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: `AGENT.md`, Tests.\n\nCover:\n- a file without the key is valid and `config.telemetry` is `None`;\n- `true` and `false` are kept as booleans, and `None` stays `None`;\n- a string, a number (0 and 1 included), a list and a mapping raise `SEHarnessConfigInvalidTelemetry`, whose cause names `telemetry` and whose action says true or false;\n- `model_dump(mode=\"json\", exclude_none=True)` of a config without the key holds no `telemetry`, so the files written today keep the same bytes;\n- a round trip with `telemetry: true`.\n\nThe existing test `test_the_fields_follow_the_order_of_the_file` lists the whole schema: add `\"telemetry\"` after `\"rules\"` there. This is the only existing assertion you may change. Every other existing test stays as it is.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.harness.config.config`:\n  class HarnessConfig(HarnessSection)\n    new last field, after `rules`: `telemetry: Optional[bool] = Field(default=None, description=...)`\n    `validate_telemetry(cls, value: JsonValue) -> Optional[bool]`, a `@field_validator(\"telemetry\", mode=\"before\")`: `None` gives `None`, a `bool` is returned, anything else (0 and 1 included) raises SEHarnessConfigInvalidTelemetry(f\"Invalid telemetry: {value!r}.\", \"Must be true or false.\").\nModule `hscaffold.model.core.config.harness.config.exception` (defined in harness_config_exceptions.py, re-exported):\n  class SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException)",
    "done_when": "`uv run ruff check tests/model/core/config/harness/config/test_config.py` passes, and `uv run pytest tests/model/core/config/harness/config/test_config.py` fails only because the key and its exception do not exist yet.",
    "interface": "Module `hscaffold.model.core.config.harness.config.config`:\n  class HarnessConfig(HarnessSection)\n    new last field, after `rules`: `telemetry: Optional[bool] = Field(default=None, description=...)`\n    `validate_telemetry(cls, value: JsonValue) -> Optional[bool]`, a `@field_validator(\"telemetry\", mode=\"before\")`: `None` gives `None`, a `bool` is returned, anything else (0 and 1 included) raises SEHarnessConfigInvalidTelemetry(f\"Invalid telemetry: {value!r}.\", \"Must be true or false.\").\nModule `hscaffold.model.core.config.harness.config.exception` (defined in harness_config_exceptions.py, re-exported):\n  class SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException)",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the quiet reading of the telemetry key",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/config/test_telemetry_key.py"
    ],
    "brief": "Write `TestTelemetryKey`, the tests of `HarnessConfigFile.is_telemetry_on`, and of `write_keys` with the key `telemetry`.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 8, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\nEvery command will call this method, so it must never change today's output: it never raises and never logs above INFO.\n\nCover:\n- `telemetry: true` and the YAML form `telemetry: on` give `True`;\n- `False` for: the key absent, `false`, a string `\"true\"`, 1, an empty file, a file that is a list, a missing file, a folder, bytes that are not UTF-8, invalid YAML;\n- each of those cases raises nothing and leaves no record above INFO in `caplog` (set the level to DEBUG);\n- the file is never changed, and no value of it is logged;\n- `write_keys({\"telemetry\": True}, path)` on a valid file adds the key at the end, keeps the other keys and returns `True`, and a second call returns `False`;\n- `write_keys({\"telemetry\": \"yes\"}, path)` raises `SEHarnessFileKeyInvalid` and writes nothing.\n\nThe file name does not start with the name of a folder it sits in, as `AGENT.md` asks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.config.file`:\n  class HarnessConfigFile\n    `is_telemetry_on(self, path: Path) -> bool`: True only when the file is a readable UTF-8 YAML mapping whose top-level key `telemetry` is exactly the boolean true. False in every other case. Never raises, never writes, never logs above INFO, never logs a value.\n    existing `write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`, which accepts `{\"telemetry\": True}` and `{\"telemetry\": False}` once HarnessConfig has the field, and raises the existing SEHarnessFileKeyInvalid (from `hscaffold.core.config.exception`) for any other value.",
    "done_when": "`uv run ruff check tests/core/config/test_telemetry_key.py` passes, and `uv run pytest tests/core/config/test_telemetry_key.py` fails only because the method and the key do not exist yet.",
    "interface": "Module `hscaffold.core.config.file`:\n  class HarnessConfigFile\n    `is_telemetry_on(self, path: Path) -> bool`: True only when the file is a readable UTF-8 YAML mapping whose top-level key `telemetry` is exactly the boolean true. False in every other case. Never raises, never writes, never logs above INFO, never logs a value.\n    existing `write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`, which accepts `{\"telemetry\": True}` and `{\"telemetry\": False}` once HarnessConfig has the field, and raises the existing SEHarnessFileKeyInvalid (from `hscaffold.core.config.exception`) for any other value.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the telemetry models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/telemetry/test_enums.py",
      "tests/model/module/telemetry/event/test_event.py",
      "tests/model/module/telemetry/record/test_record.py"
    ],
    "brief": "Write the tests of the telemetry enums (`TestEnums`), of the event (`TestTelemetryEvent`) and of the machine record (`TestTelemetryRecord`).\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3 and 4 and its Measure, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md). Rules: `AGENT.md`, Tests (the six tests of every model) and Pydantic models.\n\nCover for each model: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. For the event, which has no default, the first and third tests check that a missing field and `None` are refused.\n\nAlso cover, for the event:\n- its fields are exactly `command`, `outcome`, `version`, `system`, in that order, and each has a description;\n- a command that is a path, holds a space, a slash, a dot, an upper-case letter or a line break is refused, and so are one that is too long and an empty one;\n- a version that is a path or holds a space is refused, while `0.1.0.dev0` and `1.2.3+local.1` are accepted;\n- no exception message repeats the refused value.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.telemetry.enums` (StrEnum, @unique, sorted by name):\n  class CommandOutcome: FAILED=\"failed\", OK=\"ok\", REFUSED=\"refused\"\n  class SystemFamily: LINUX=\"linux\", MACOS=\"macos\", OTHER=\"other\", WINDOWS=\"windows\"\n  class TelemetryConsent: GRANTED=\"granted\", REFUSED=\"refused\"\nModule `hscaffold.model.module.telemetry.event.event`:\n  class TelemetryEvent(BaseModel), model_config extra=\"forbid\", frozen=True\n    ClassVars: COMMAND_PATTERN: re.Pattern[str] = ^[a-z][a-z0-9-]{0,31}$ (fullmatch), VERSION_PATTERN: re.Pattern[str] = ^[0-9A-Za-z.+!-]{1,64}$ (fullmatch)\n    fields, all required, in this order: command: str, outcome: CommandOutcome, version: str, system: SystemFamily\n    validators validate_command, validate_outcome, validate_version, validate_system (mode=\"before\")\nModule `hscaffold.model.module.telemetry.event.exception` (telemetry_event_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryEventException(SEInvalidModelException), and its subclasses SETelemetryEventInvalidCommand, SETelemetryEventInvalidOutcome, SETelemetryEventInvalidSystem, SETelemetryEventInvalidVersion. Their messages never quote the refused value. A missing or unknown key raises pydantic.ValidationError.\nModule `hscaffold.model.module.telemetry.record.record`:\n  class TelemetryRecord(BaseModel), model_config extra=\"forbid\", frozen=True\n    fields: consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = [] (default_factory=list)\n    validators validate_consent, validate_events (mode=\"before\"): `None` gives the default, a list of mappings or of TelemetryEvent is accepted\nModule `hscaffold.model.module.telemetry.record.exception` (telemetry_record_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryRecordException(SEInvalidModelException), and its subclasses SETelemetryRecordInvalidConsent, SETelemetryRecordInvalidEvents (the value is not a list). An invalid event of the list raises its own SETelemetryEvent exception.",
    "done_when": "`uv run ruff check tests/model/module/telemetry` passes, and `uv run pytest tests/model/module/telemetry` fails only because the modules do not exist yet.",
    "interface": "Module `hscaffold.model.module.telemetry.enums` (StrEnum, @unique, sorted by name):\n  class CommandOutcome: FAILED=\"failed\", OK=\"ok\", REFUSED=\"refused\"\n  class SystemFamily: LINUX=\"linux\", MACOS=\"macos\", OTHER=\"other\", WINDOWS=\"windows\"\n  class TelemetryConsent: GRANTED=\"granted\", REFUSED=\"refused\"\nModule `hscaffold.model.module.telemetry.event.event`:\n  class TelemetryEvent(BaseModel), model_config extra=\"forbid\", frozen=True\n    ClassVars: COMMAND_PATTERN: re.Pattern[str] = ^[a-z][a-z0-9-]{0,31}$ (fullmatch), VERSION_PATTERN: re.Pattern[str] = ^[0-9A-Za-z.+!-]{1,64}$ (fullmatch)\n    fields, all required, in this order: command: str, outcome: CommandOutcome, version: str, system: SystemFamily\n    validators validate_command, validate_outcome, validate_version, validate_system (mode=\"before\")\nModule `hscaffold.model.module.telemetry.event.exception` (telemetry_event_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryEventException(SEInvalidModelException), and its subclasses SETelemetryEventInvalidCommand, SETelemetryEventInvalidOutcome, SETelemetryEventInvalidSystem, SETelemetryEventInvalidVersion. Their messages never quote the refused value. A missing or unknown key raises pydantic.ValidationError.\nModule `hscaffold.model.module.telemetry.record.record`:\n  class TelemetryRecord(BaseModel), model_config extra=\"forbid\", frozen=True\n    fields: consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = [] (default_factory=list)\n    validators validate_consent, validate_events (mode=\"before\"): `None` gives the default, a list of mappings or of TelemetryEvent is accepted\nModule `hscaffold.model.module.telemetry.record.exception` (telemetry_record_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryRecordException(SEInvalidModelException), and its subclasses SETelemetryRecordInvalidConsent, SETelemetryRecordInvalidEvents (the value is not a list). An invalid event of the list raises its own SETelemetryEvent exception.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the telemetry queue and its errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/telemetry/queue/test_queue.py",
      "tests/module/telemetry/exception/test_telemetry_errors.py"
    ],
    "brief": "Write `TestTelemetryQueue` and `TestTelemetryErrors`. The queue is the one file that holds, for one project on one machine, the person's consent and the events not sent yet.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 7, [privacy](docs/specs/05-non-functional/privacy.md#measure).\n\nUse real files under `tmp_path`, with `home` and `project` as two folders of it. Cover:\n- building a queue, `read`, `clear_events` and `remove` on a machine with no record create no file and no folder;\n- `add` before any consent, or after a refused one, returns `False` and queues nothing;\n- after `set_consent(GRANTED)`, `add` appends in order and a second instance reads the same events;\n- `set_consent(REFUSED)` empties the events;\n- at `EVENTS_MAX` events `add` returns `False` and the queue keeps its first events;\n- `drop(n)` removes the first n events and keeps those added since, and is safe with n above the length;\n- `clear_events` keeps the consent, and `remove` deletes the record, consent included, and may run twice;\n- a record that is not JSON, or that the model refuses, reads as an empty record, with no log above INFO;\n- two projects have two folders, whose names hold nothing of the project's path;\n- while another `FileLock` holds the record's lock, `add` gives up quickly and returns `False`, and `set_consent` raises `SETelemetryBusyError`;\n- the exit code of each error of the family.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.exception` (telemetry_errors.py, re-exported with a sorted __all__):\n  class SETelemetryError(SEError)\n  class SETelemetryBusyError(SETelemetryError): another process holds the record, exit code 1\n  class SETelemetryProjectMissingError(SETelemetryError): no harness.yaml in the folder, EXIT_CODE = ExitCode.USAGE\n  class SETelemetryUnattendedError(SETelemetryError): nobody can confirm, EXIT_CODE = ExitCode.USAGE\nModule `hscaffold.module.telemetry.queue.queue`:\n  class TelemetryQueue\n    ClassVars: FOLDER_PARTS: Tuple[str, ...] = (\".hscaffold\", \"telemetry\"), RECORD_NAME: str = \"record.json\", LOCK_NAME: str = \"record.lock\", DIGEST_LENGTH: int = 16, EVENTS_MAX: int = 500, LOCK_TRIES: int = 10, LOCK_POLL_INTERVAL_S: float = 0.02\n    __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None   (home is Path.home() when None; touches no file)\n    @property folder -> Path: <home>/.hscaffold/telemetry/<first DIGEST_LENGTH hexadecimal characters of the SHA-256 of the resolved project path>\n    @property path -> Path: folder / RECORD_NAME\n    read(self) -> TelemetryRecord: an empty TelemetryRecord() when the file is missing, unreadable or invalid; never raises, never logs above INFO\n    set_consent(self, consent: TelemetryConsent) -> None: GRANTED keeps the events, REFUSED empties them; raises SETelemetryBusyError when the lock is held by another\n    add(self, event: TelemetryEvent) -> bool: False, with nothing written, when the consent is not GRANTED, the queue is full or the lock is held\n    drop(self, count: int) -> None: removes the first count events; does nothing when the lock is held\n    clear_events(self) -> None: removes the events and keeps the consent; touches nothing when there is no record or no event\n    remove(self) -> None: deletes the record file when it exists, and creates nothing\nUsed models: hscaffold.model.module.telemetry.enums.TelemetryConsent (GRANTED, REFUSED), CommandOutcome (OK, REFUSED, FAILED), SystemFamily (LINUX, MACOS, WINDOWS, OTHER); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome, version: str, system); hscaffold.model.module.telemetry.record.record.TelemetryRecord(consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = []).",
    "done_when": "`uv run ruff check tests/module/telemetry/queue tests/module/telemetry/exception` passes, and `uv run pytest tests/module/telemetry/queue tests/module/telemetry/exception` fails only because the modules do not exist yet.",
    "interface": "Module `hscaffold.module.telemetry.exception` (telemetry_errors.py, re-exported with a sorted __all__):\n  class SETelemetryError(SEError)\n  class SETelemetryBusyError(SETelemetryError): another process holds the record, exit code 1\n  class SETelemetryProjectMissingError(SETelemetryError): no harness.yaml in the folder, EXIT_CODE = ExitCode.USAGE\n  class SETelemetryUnattendedError(SETelemetryError): nobody can confirm, EXIT_CODE = ExitCode.USAGE\nModule `hscaffold.module.telemetry.queue.queue`:\n  class TelemetryQueue\n    ClassVars: FOLDER_PARTS: Tuple[str, ...] = (\".hscaffold\", \"telemetry\"), RECORD_NAME: str = \"record.json\", LOCK_NAME: str = \"record.lock\", DIGEST_LENGTH: int = 16, EVENTS_MAX: int = 500, LOCK_TRIES: int = 10, LOCK_POLL_INTERVAL_S: float = 0.02\n    __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None   (home is Path.home() when None; touches no file)\n    @property folder -> Path: <home>/.hscaffold/telemetry/<first DIGEST_LENGTH hexadecimal characters of the SHA-256 of the resolved project path>\n    @property path -> Path: folder / RECORD_NAME\n    read(self) -> TelemetryRecord: an empty TelemetryRecord() when the file is missing, unreadable or invalid; never raises, never logs above INFO\n    set_consent(self, consent: TelemetryConsent) -> None: GRANTED keeps the events, REFUSED empties them; raises SETelemetryBusyError when the lock is held by another\n    add(self, event: TelemetryEvent) -> bool: False, with nothing written, when the consent is not GRANTED, the queue is full or the lock is held\n    drop(self, count: int) -> None: removes the first count events; does nothing when the lock is held\n    clear_events(self) -> None: removes the events and keeps the consent; touches nothing when there is no record or no event\n    remove(self) -> None: deletes the record file when it exists, and creates nothing\nUsed models: hscaffold.model.module.telemetry.enums.TelemetryConsent (GRANTED, REFUSED), CommandOutcome (OK, REFUSED, FAILED), SystemFamily (LINUX, MACOS, WINDOWS, OTHER); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome, version: str, system); hscaffold.model.module.telemetry.record.record.TelemetryRecord(consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = []).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the delivery to the collector",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/telemetry/delivery/test_delivery.py",
      "tests/module/telemetry/delivery/factory/test_factory.py"
    ],
    "brief": "Write `TestTelemetryDelivery` and `TestTelemetryDeliveryFactory`: one run that posts the queued events to the collector.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3, 4 and 6, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).\n\nUse a real local HTTP server: reuse `tests/extension/adapter/http/scripted_server.py` if its interface lets you read the body and the headers received, and otherwise serve from a fixture inside the test class with `http.server`. Never use `unittest.mock`. Run the coroutine with `asyncio.run(delivery.execute())`. Cover:\n- the queued events are sent in one POST whose JSON body is `{\"events\": [...]}`, each event with exactly the four fields, and the User-Agent is `hscaffold`, since the default one of Python would tell its version;\n- an answer 2xx drops the events sent and sets `delivered_count`, and the next run sends nothing;\n- an event added while the request is in flight stays in the queue;\n- an empty queue makes no request;\n- a 500, a closed port and a server slower than `timeout_s` raise nothing, keep the events and log nothing above INFO;\n- while another holder has the delivery lock, nothing is sent;\n- the lock is released after a success and after a failure;\n- the factory builds a new `TelemetryDelivery` each time, with its inputs.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.delivery.delivery`:\n  class TelemetryDelivery(AsyncRunnable)   (hscaffold.core.runnable.asynchronous)\n    ClassVars: LOCK_NAME: str = \"delivery.lock\", TIMEOUT_S: float = 5.0, USER_AGENT: str = \"hscaffold\"\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None   (TIMEOUT_S when None)\n    attributes: queue, address, timeout_s, delivered_count: int = 0\n    async initialize(self) -> None: tries the FileLock queue.folder / LOCK_NAME once, without waiting\n    async run(self) -> None: without the lock or without events, returns; else one POST of {\"events\": [event.model_dump(mode=\"json\"), ...]} with Content-Type application/json and the User-Agent USER_AGENT; on 2xx, queue.drop(number sent) and delivered_count = number sent; any failure of the network or any other status is logged at INFO by its type or status only and never raised\n    async close(self) -> None: releases the lock, safely after a failed initialize\nModule `hscaffold.module.telemetry.delivery.factory.factory`:\n  class TelemetryDeliveryFactory(RunnableFactory[TelemetryDelivery])\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n    create(self) -> TelemetryDelivery\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with folder: Path, read() -> TelemetryRecord (events: List[TelemetryEvent]), set_consent(TelemetryConsent), add(TelemetryEvent) -> bool, drop(count: int); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.file.lock.lock.FileLock(path) with try_acquire() -> bool and release().",
    "done_when": "`uv run ruff check tests/module/telemetry/delivery` passes, and `uv run pytest tests/module/telemetry/delivery` fails only because the modules do not exist yet.",
    "interface": "Module `hscaffold.module.telemetry.delivery.delivery`:\n  class TelemetryDelivery(AsyncRunnable)   (hscaffold.core.runnable.asynchronous)\n    ClassVars: LOCK_NAME: str = \"delivery.lock\", TIMEOUT_S: float = 5.0, USER_AGENT: str = \"hscaffold\"\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None   (TIMEOUT_S when None)\n    attributes: queue, address, timeout_s, delivered_count: int = 0\n    async initialize(self) -> None: tries the FileLock queue.folder / LOCK_NAME once, without waiting\n    async run(self) -> None: without the lock or without events, returns; else one POST of {\"events\": [event.model_dump(mode=\"json\"), ...]} with Content-Type application/json and the User-Agent USER_AGENT; on 2xx, queue.drop(number sent) and delivered_count = number sent; any failure of the network or any other status is logged at INFO by its type or status only and never raised\n    async close(self) -> None: releases the lock, safely after a failed initialize\nModule `hscaffold.module.telemetry.delivery.factory.factory`:\n  class TelemetryDeliveryFactory(RunnableFactory[TelemetryDelivery])\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n    create(self) -> TelemetryDelivery\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with folder: Path, read() -> TelemetryRecord (events: List[TelemetryEvent]), set_consent(TelemetryConsent), add(TelemetryEvent) -> bool, drop(count: int); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.file.lock.lock.FileLock(path) with try_acquire() -> bool and release().",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the statement and the consent",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/telemetry/statement/test_statement.py",
      "tests/module/telemetry/consent/test_consent.py"
    ],
    "brief": "Write `TestTelemetryStatement` and `TestTelemetryConsentFlow`.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 2 and 7, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).\n\nStand-in terminal: a `TerminalConsole(ModeProbe(environment={}, stdout=out, stdin=keys))` whose `io.StringIO` streams answer `True` to `isatty`, as in `tests/core/terminal/prompt/conftest.py`.\n\nCover the statement:\n- every name of `TelemetryEvent.model_fields` is printed, with its description, read from the model so that a new field cannot be left out;\n- the example is printed, with its four values;\n- it says that no code, path, name or content is sent;\n- the collector's address is printed, or that none is set and nothing is sent yet.\n\nCover the flow:\n- `turn_on` prints the statement before the question, and writes nothing before the answer;\n- yes writes `telemetry: true` in harness.yaml and records the consent;\n- no, and an empty line, leave harness.yaml and the home folder as they were when the key was not on;\n- no with the key already `true` in the file records a refusal;\n- without a terminal, `turn_on` raises `SETelemetryUnattendedError` and writes nothing;\n- without harness.yaml, `turn_on` raises `SETelemetryProjectMissingError`;\n- `turn_off` writes `telemetry: false` when the key was on, removes the record and its events, changes nothing in a file without the key, and may run twice;\n- `request` gives `True` and records the consent on yes, `False` and a refusal on no, and `False` with nothing written when nobody can answer. It never writes harness.yaml.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.statement.statement`:\n  class TelemetryStatement(TerminalView[TelemetryEvent])   (hscaffold.core.terminal.output.view.view)\n    __init__(self, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    display(self, shown: TelemetryEvent) -> None: prints every field of TelemetryEvent.model_fields with its description, the given event as the example, what is never sent, and the address or that none is set\nModule `hscaffold.module.telemetry.consent.consent`:\n  class TelemetryConsentFlow\n    ClassVars: CONFIG_NAME: str = \"harness.yaml\", KEY: str = \"telemetry\", QUESTION: str = \"Turn telemetry on?\", ANSWER_FROM: str = \"hscaffold telemetry on\"\n    __init__(self, project: Path, queue: TelemetryQueue, example: TelemetryEvent, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    request(self) -> bool: for a key already on in the file: statement, then question; yes -> queue.set_consent(GRANTED) and True; no -> queue.set_consent(REFUSED) and False; unattended -> False, nothing printed nor written\n    turn_on(self) -> None: raises SETelemetryProjectMissingError without harness.yaml and SETelemetryUnattendedError without a terminal, both before anything is printed; statement, then question (default no); yes -> HarnessConfigFile.write_keys({KEY: True}) then queue.set_consent(GRANTED); no -> nothing written, but queue.set_consent(REFUSED) when the key is already on\n    turn_off(self) -> None: HarnessConfigFile.write_keys({KEY: False}) only when the key is on in the file, then queue.remove()\nModule `hscaffold.module.telemetry.exception`: SETelemetryProjectMissingError, SETelemetryUnattendedError (exit code USAGE)\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent, add, remove; HarnessConfigFile.is_telemetry_on(path: Path) -> bool; hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.terminal.prompt.confirm.ConfirmPrompt(console, question, answer_from, default) with ask() -> ConfirmAnswer.",
    "done_when": "`uv run ruff check tests/module/telemetry/statement tests/module/telemetry/consent` passes, and `uv run pytest tests/module/telemetry/statement tests/module/telemetry/consent` fails only because the modules do not exist yet.",
    "interface": "Module `hscaffold.module.telemetry.statement.statement`:\n  class TelemetryStatement(TerminalView[TelemetryEvent])   (hscaffold.core.terminal.output.view.view)\n    __init__(self, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    display(self, shown: TelemetryEvent) -> None: prints every field of TelemetryEvent.model_fields with its description, the given event as the example, what is never sent, and the address or that none is set\nModule `hscaffold.module.telemetry.consent.consent`:\n  class TelemetryConsentFlow\n    ClassVars: CONFIG_NAME: str = \"harness.yaml\", KEY: str = \"telemetry\", QUESTION: str = \"Turn telemetry on?\", ANSWER_FROM: str = \"hscaffold telemetry on\"\n    __init__(self, project: Path, queue: TelemetryQueue, example: TelemetryEvent, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    request(self) -> bool: for a key already on in the file: statement, then question; yes -> queue.set_consent(GRANTED) and True; no -> queue.set_consent(REFUSED) and False; unattended -> False, nothing printed nor written\n    turn_on(self) -> None: raises SETelemetryProjectMissingError without harness.yaml and SETelemetryUnattendedError without a terminal, both before anything is printed; statement, then question (default no); yes -> HarnessConfigFile.write_keys({KEY: True}) then queue.set_consent(GRANTED); no -> nothing written, but queue.set_consent(REFUSED) when the key is already on\n    turn_off(self) -> None: HarnessConfigFile.write_keys({KEY: False}) only when the key is on in the file, then queue.remove()\nModule `hscaffold.module.telemetry.exception`: SETelemetryProjectMissingError, SETelemetryUnattendedError (exit code USAGE)\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent, add, remove; HarnessConfigFile.is_telemetry_on(path: Path) -> bool; hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.terminal.prompt.confirm.ConfirmPrompt(console, question, answer_from, default) with ask() -> ConfirmAnswer.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the telemetry around a command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/telemetry/telemetry/test_decision.py",
      "tests/module/telemetry/telemetry/test_guard.py"
    ],
    "brief": "Write `TestTelemetryDecision` (when telemetry applies, and what an event holds) and `TestTelemetryGuard` (what happens around a command).\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 to 8, [privacy](docs/specs/05-non-functional/privacy.md#measure).\n\nBuild `Telemetry` with folders of `tmp_path`, a given environment and a stand-in terminal whose streams answer `True` to `isatty` (see `tests/core/terminal/prompt/conftest.py`). The application given to `guard` is a small callable taking `prog_name`, which returns, calls `sys.exit` or raises.\n\nCover the decision:\n- `is_active` is true only with the key on, the consent granted, a terminal, and the variable not off;\n- `off`, `OFF`, `false`, `no` and `0` turn it off, and `HSCAFFOLD_TELEMETRY=on` alone never turns it on;\n- `CI` set, or an input that is no terminal, turns it off;\n- `collector` gives the address for http and https, and `None` when the variable is unset, empty, `file:///x` or has no host;\n- `build_event`: code 0 is `ok`, 2 and 130 are `refused`, 1 and any other are `failed`.\n\nCover the guard:\n- the returned code, the `SystemExit` with its code, and any other exception reach the caller unchanged;\n- one event is queued per named command, and none when the command has no name;\n- an exception that is neither an SE exception nor an exit counts as `failed`;\n- with no key, no file is created in the home folder;\n- with the key removed or `false`, the record of an earlier run is deleted, also without a terminal;\n- with the variable off, the queued events are deleted and nothing is queued;\n- without a collector address, nothing is queued;\n- a key put on by hand with no consent shows the statement and asks before the command's output, once, and never for the command `telemetry`, nor when the output is no terminal;\n- an end of input at that question does not stop the command;\n- a home folder that cannot be written changes neither the code nor the result.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", OFF_VALUES: Tuple[str, ...] = (\"0\", \"false\", \"no\", \"off\"), COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\", SCHEMES: Tuple[str, ...] = (\"http\", \"https\"), OWN_COMMAND: str = \"telemetry\", EXAMPLE_COMMAND: str = \"doctor\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None   (touches no file and never reads the working folder: Path.cwd() and Path.home() are read at each call when None; environment is os.environ when None)\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (the daemon thread of this run, which a test may join)\n    build_event(self, command: str, code: int) -> TelemetryEvent: 0 -> OK; 2 and 130 -> REFUSED; any other -> FAILED; version from PackageVersion.read(); system from platform.system()\n    collector(self) -> Optional[str]: the address of COLLECTOR_VARIABLE when it is http or https with a host, else None\n    is_active(self) -> bool: the key is on in <project>/harness.yaml, SWITCH_VARIABLE is not in OFF_VALUES (case ignored), console.probe.is_interactive(), and the recorded consent is GRANTED\n    record_command(self, name: Optional[str]) -> None: keeps the name; when the key is on, the switch is not off, the terminal is interactive with an output that is a terminal, no consent is recorded and the name is neither None nor OWN_COMMAND, calls TelemetryConsentFlow.request(); raises no Exception\n    guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode: begins, calls report.guard(application, name), ends whatever happens; returns its code, and lets SystemExit and every other exception through unchanged\n    turn_on(self) -> None and turn_off(self) -> None: call TelemetryConsentFlow, and raise what it raises\n  begin: key not on -> queue.remove(); switch off -> queue.clear_events(); active, with a collector and queued events -> a daemon thread executes one TelemetryDelivery, never joined\n  end: active, with a collector and a named command -> queue.add(build_event(command, code))\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent(TelemetryConsent), add, clear_events, remove; hscaffold.core.terminal.error.report.ErrorReport().guard(application: Callable[..., None], name: str) -> ExitCode.",
    "done_when": "`uv run ruff check tests/module/telemetry/telemetry` passes, and `uv run pytest tests/module/telemetry/telemetry` fails only because the modules do not exist yet.",
    "interface": "Module `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", OFF_VALUES: Tuple[str, ...] = (\"0\", \"false\", \"no\", \"off\"), COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\", SCHEMES: Tuple[str, ...] = (\"http\", \"https\"), OWN_COMMAND: str = \"telemetry\", EXAMPLE_COMMAND: str = \"doctor\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None   (touches no file and never reads the working folder: Path.cwd() and Path.home() are read at each call when None; environment is os.environ when None)\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (the daemon thread of this run, which a test may join)\n    build_event(self, command: str, code: int) -> TelemetryEvent: 0 -> OK; 2 and 130 -> REFUSED; any other -> FAILED; version from PackageVersion.read(); system from platform.system()\n    collector(self) -> Optional[str]: the address of COLLECTOR_VARIABLE when it is http or https with a host, else None\n    is_active(self) -> bool: the key is on in <project>/harness.yaml, SWITCH_VARIABLE is not in OFF_VALUES (case ignored), console.probe.is_interactive(), and the recorded consent is GRANTED\n    record_command(self, name: Optional[str]) -> None: keeps the name; when the key is on, the switch is not off, the terminal is interactive with an output that is a terminal, no consent is recorded and the name is neither None nor OWN_COMMAND, calls TelemetryConsentFlow.request(); raises no Exception\n    guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode: begins, calls report.guard(application, name), ends whatever happens; returns its code, and lets SystemExit and every other exception through unchanged\n    turn_on(self) -> None and turn_off(self) -> None: call TelemetryConsentFlow, and raise what it raises\n  begin: key not on -> queue.remove(); switch off -> queue.clear_events(); active, with a collector and queued events -> a daemon thread executes one TelemetryDelivery, never joined\n  end: active, with a collector and a named command -> queue.add(build_event(command, code))\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent(TelemetryConsent), add, clear_events, remove; hscaffold.core.terminal.error.report.ErrorReport().guard(application: Callable[..., None], name: str) -> ExitCode.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the telemetry command and its wiring",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/telemetry/test_telemetry.py",
      "tests/command/telemetry/test_main.py"
    ],
    "brief": "Write `TestTelemetryCommand` and `TestTelemetryMain`.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 2, 7 and 8, [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nCover the command:\n- the group `telemetry` is registered with its help, and has exactly the commands `on` and `off`, each with a help;\n- `on` then yes, on a stand-in terminal, turns telemetry on, and `off` turns it off (the key in harness.yaml and the record in the given home folder);\n- `on` without a terminal ends with exit code 2 and writes nothing, through `ErrorReport().guard`.\n\nCover the wiring:\n- `HscaffoldCommand(telemetry=...)` gives the name of the command called to `Telemetry.record_command`: after `doctor --help`, `telemetry.command` is `doctor`;\n- after `--version`, and after an unknown command such as `/home/someone/secret`, it stays `None`, so a text the person typed is never taken as a command name;\n- `HscaffoldCommand.main()`, with `sys.argv` set by `monkeypatch` to `--version`, exits 0 in a folder with no harness.yaml and creates nothing in that folder nor in a `.hscaffold` folder of the home folder.\n\nSet `HOME` and `USERPROFILE` to a folder of `tmp_path`. Typer reads `sys.argv`, so set it with `monkeypatch` when you go through `guard` or `main`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.telemetry.telemetry`:\n  class TelemetryCommand\n    ClassVars: NAME: str = \"telemetry\", HELP: str, ON_HELP: str, OFF_HELP: str\n    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None\n    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`\n    turn_on(self) -> None: calls telemetry.turn_on()\n    turn_off(self) -> None: calls telemetry.turn_off()\nModule `hscaffold.command.hscaffold`:\n  class HscaffoldCommand\n    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry\n    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled\n    application(): also registers TelemetryCommand(self.telemetry)\n    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))\nModule `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)\n    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]\nEach project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).\nExit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).\nThe body received by the collector is {\"events\": [{\"command\", \"outcome\", \"version\", \"system\"}, ...]}, sent as a POST by the command that follows the one counted.",
    "done_when": "`uv run ruff check tests/command/telemetry` passes, and `uv run pytest tests/command/telemetry` fails only because the modules do not exist yet.",
    "interface": "Module `hscaffold.command.telemetry.telemetry`:\n  class TelemetryCommand\n    ClassVars: NAME: str = \"telemetry\", HELP: str, ON_HELP: str, OFF_HELP: str\n    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None\n    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`\n    turn_on(self) -> None: calls telemetry.turn_on()\n    turn_off(self) -> None: calls telemetry.turn_off()\nModule `hscaffold.command.hscaffold`:\n  class HscaffoldCommand\n    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry\n    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled\n    application(): also registers TelemetryCommand(self.telemetry)\n    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))\nModule `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)\n    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]\nEach project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).\nExit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).\nThe body received by the collector is {\"events\": [{\"command\", \"outcome\", \"version\", \"system\"}, ...]}, sent as a POST by the command that follows the one counted.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Acceptance tests with a local collector",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/telemetry/conftest.py",
      "tests/telemetry/collector/server.py",
      "tests/telemetry/run/session.py",
      "tests/telemetry/test_default.py",
      "tests/telemetry/test_agreement.py",
      "tests/telemetry/test_content.py",
      "tests/telemetry/test_silence.py",
      "tests/telemetry/test_trouble.py"
    ],
    "brief": "Write the acceptance tests of [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), one file per group of criteria, with [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md) and the budget of [privacy](docs/specs/05-non-functional/privacy.md#measure) (telemetry calls with telemetry off: 0). They run on Linux, macOS and Windows, so use no pseudo-terminal.\n\nTwo stand-ins, yours:\n- `tests/telemetry/collector/server.py`, class `StandInCollector`: an HTTP server on 127.0.0.1 in a thread, which keeps the body and the headers of each request, and can answer late or with a given status;\n- `tests/telemetry/run/session.py`, class `CommandSession`: one project folder, one home folder and an environment. It runs the real application in the process: it sets `sys.argv`, the working folder, `HOME` and `USERPROFILE` with `monkeypatch`, builds `HscaffoldCommand(telemetry=Telemetry(...))` with a console whose streams answer `True` to `isatty`, calls `guard`, and returns the exit code, the output and the duration. It can join `telemetry.delivery` to make a delivery certain.\n\nTests:\n- `test_default.py` (criteria 1 and 8): for each registered command with `--help`, and for real runs of `doctor` and `spec check`, with no key: no connection is opened (make `socket.socket.connect` record and refuse) and no file appears under `.hscaffold` of the home folder;\n- `test_agreement.py` (criterion 2): the four fields and an example are printed before the question, nothing is sent or queued before yes nor after no, and the same holds for a key put on by hand;\n- `test_content.py` (criteria 3 and 4): with a project whose folder, name, description, files and typed arguments hold planted texts, and with commands that succeed, are refused and fail, the body holds exactly the four keys with the expected values, and no planted text, user name or path is in the body or the headers;\n- `test_silence.py` (criteria 5 and 7): nothing is sent with the variable off, with `CI` set and no terminal, and after `telemetry off`, whose next command leaves no queued event;\n- `test_trouble.py` (criterion 6): with a closed port and with a collector that answers after several seconds, the exit code and the output equal those of the same command with telemetry off, and the command ends well before the collector answers. Use a wide margin, so that a slow CI machine does not fail it.\n\nNo file name starts with the name of a folder it sits in, and there is no `__init__.py` in tests, as `AGENT.md` asks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.telemetry.telemetry`:\n  class TelemetryCommand\n    ClassVars: NAME: str = \"telemetry\", HELP: str, ON_HELP: str, OFF_HELP: str\n    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None\n    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`\n    turn_on(self) -> None: calls telemetry.turn_on()\n    turn_off(self) -> None: calls telemetry.turn_off()\nModule `hscaffold.command.hscaffold`:\n  class HscaffoldCommand\n    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry\n    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled\n    application(): also registers TelemetryCommand(self.telemetry)\n    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))\nModule `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)\n    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]\nEach project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).\nExit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).\nThe body received by the collector is {\"events\": [{\"command\", \"outcome\", \"version\", \"system\"}, ...]}, sent as a POST by the command that follows the one counted.",
    "done_when": "`uv run ruff check tests/telemetry` passes, and `uv run pytest tests/telemetry` fails only because the modules of `src/` do not exist yet.",
    "interface": "Module `hscaffold.command.telemetry.telemetry`:\n  class TelemetryCommand\n    ClassVars: NAME: str = \"telemetry\", HELP: str, ON_HELP: str, OFF_HELP: str\n    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None\n    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`\n    turn_on(self) -> None: calls telemetry.turn_on()\n    turn_off(self) -> None: calls telemetry.turn_off()\nModule `hscaffold.command.hscaffold`:\n  class HscaffoldCommand\n    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry\n    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled\n    application(): also registers TelemetryCommand(self.telemetry)\n    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))\nModule `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)\n    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]\nEach project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).\nExit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).\nThe body received by the collector is {\"events\": [{\"command\", \"outcome\", \"version\", \"system\"}, ...]}, sent as a POST by the command that follows the one counted.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "The telemetry key of HarnessConfig",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/harness/config/config.py",
      "src/hscaffold/model/core/config/harness/config/exception/__init__.py",
      "src/hscaffold/model/core/config/harness/config/exception/harness_config_exceptions.py"
    ],
    "brief": "Add the optional top-level key `telemetry` to `HarnessConfig`, with its validator and its exception.\n\nSpecifications: [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).\n\n- The default is `None`, never `False`: `HarnessConfigFile.dump` leaves `None` out, so the files written today keep the same bytes.\n- Follow the field `rules` and its validator in the same file. List the field under `Attributes:`.\n- Keep the exceptions sorted by name after their base, and `__all__` sorted.\n- The model never logs.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.harness.config.config`:\n  class HarnessConfig(HarnessSection)\n    new last field, after `rules`: `telemetry: Optional[bool] = Field(default=None, description=...)`\n    `validate_telemetry(cls, value: JsonValue) -> Optional[bool]`, a `@field_validator(\"telemetry\", mode=\"before\")`: `None` gives `None`, a `bool` is returned, anything else (0 and 1 included) raises SEHarnessConfigInvalidTelemetry(f\"Invalid telemetry: {value!r}.\", \"Must be true or false.\").\nModule `hscaffold.model.core.config.harness.config.exception` (defined in harness_config_exceptions.py, re-exported):\n  class SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException)",
    "done_when": "`uv run pytest tests/model/core/config tests/core/config -n 2` (but for the tests of `is_telemetry_on`), `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src/hscaffold/model/core/config` pass.",
    "interface": "Module `hscaffold.model.core.config.harness.config.config`:\n  class HarnessConfig(HarnessSection)\n    new last field, after `rules`: `telemetry: Optional[bool] = Field(default=None, description=...)`\n    `validate_telemetry(cls, value: JsonValue) -> Optional[bool]`, a `@field_validator(\"telemetry\", mode=\"before\")`: `None` gives `None`, a `bool` is returned, anything else (0 and 1 included) raises SEHarnessConfigInvalidTelemetry(f\"Invalid telemetry: {value!r}.\", \"Must be true or false.\").\nModule `hscaffold.model.core.config.harness.config.exception` (defined in harness_config_exceptions.py, re-exported):\n  class SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException)",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The telemetry models",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/telemetry/__init__.py",
      "src/hscaffold/model/module/telemetry/enums.py",
      "src/hscaffold/model/module/telemetry/event/__init__.py",
      "src/hscaffold/model/module/telemetry/event/event.py",
      "src/hscaffold/model/module/telemetry/event/exception/__init__.py",
      "src/hscaffold/model/module/telemetry/event/exception/telemetry_event_exceptions.py",
      "src/hscaffold/model/module/telemetry/record/__init__.py",
      "src/hscaffold/model/module/telemetry/record/record.py",
      "src/hscaffold/model/module/telemetry/record/exception/__init__.py",
      "src/hscaffold/model/module/telemetry/record/exception/telemetry_record_exceptions.py"
    ],
    "brief": "Write the enums, the event and the machine record of telemetry.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3 and 4, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).\n\n- **The event is the privacy boundary**: extra fields are forbidden, and the patterns refuse anything that could be a path, a sentence or a name. No message quotes the refused value.\n- The description of each field is shown to the person before they agree, so write it as a plain sentence that says what the field holds.\n- Models never log, import only `hscaffold.model` and `hscaffold.core.exception`, and use no `@classmethod`. Look at `src/hscaffold/model/core/config/git/config.py` for the style of a validator.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.telemetry.enums` (StrEnum, @unique, sorted by name):\n  class CommandOutcome: FAILED=\"failed\", OK=\"ok\", REFUSED=\"refused\"\n  class SystemFamily: LINUX=\"linux\", MACOS=\"macos\", OTHER=\"other\", WINDOWS=\"windows\"\n  class TelemetryConsent: GRANTED=\"granted\", REFUSED=\"refused\"\nModule `hscaffold.model.module.telemetry.event.event`:\n  class TelemetryEvent(BaseModel), model_config extra=\"forbid\", frozen=True\n    ClassVars: COMMAND_PATTERN: re.Pattern[str] = ^[a-z][a-z0-9-]{0,31}$ (fullmatch), VERSION_PATTERN: re.Pattern[str] = ^[0-9A-Za-z.+!-]{1,64}$ (fullmatch)\n    fields, all required, in this order: command: str, outcome: CommandOutcome, version: str, system: SystemFamily\n    validators validate_command, validate_outcome, validate_version, validate_system (mode=\"before\")\nModule `hscaffold.model.module.telemetry.event.exception` (telemetry_event_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryEventException(SEInvalidModelException), and its subclasses SETelemetryEventInvalidCommand, SETelemetryEventInvalidOutcome, SETelemetryEventInvalidSystem, SETelemetryEventInvalidVersion. Their messages never quote the refused value. A missing or unknown key raises pydantic.ValidationError.\nModule `hscaffold.model.module.telemetry.record.record`:\n  class TelemetryRecord(BaseModel), model_config extra=\"forbid\", frozen=True\n    fields: consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = [] (default_factory=list)\n    validators validate_consent, validate_events (mode=\"before\"): `None` gives the default, a list of mappings or of TelemetryEvent is accepted\nModule `hscaffold.model.module.telemetry.record.exception` (telemetry_record_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryRecordException(SEInvalidModelException), and its subclasses SETelemetryRecordInvalidConsent, SETelemetryRecordInvalidEvents (the value is not a list). An invalid event of the list raises its own SETelemetryEvent exception.",
    "done_when": "`uv run pytest tests/model/module/telemetry`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/telemetry` and `uv run mypy src/hscaffold/model/module/telemetry` pass.",
    "interface": "Module `hscaffold.model.module.telemetry.enums` (StrEnum, @unique, sorted by name):\n  class CommandOutcome: FAILED=\"failed\", OK=\"ok\", REFUSED=\"refused\"\n  class SystemFamily: LINUX=\"linux\", MACOS=\"macos\", OTHER=\"other\", WINDOWS=\"windows\"\n  class TelemetryConsent: GRANTED=\"granted\", REFUSED=\"refused\"\nModule `hscaffold.model.module.telemetry.event.event`:\n  class TelemetryEvent(BaseModel), model_config extra=\"forbid\", frozen=True\n    ClassVars: COMMAND_PATTERN: re.Pattern[str] = ^[a-z][a-z0-9-]{0,31}$ (fullmatch), VERSION_PATTERN: re.Pattern[str] = ^[0-9A-Za-z.+!-]{1,64}$ (fullmatch)\n    fields, all required, in this order: command: str, outcome: CommandOutcome, version: str, system: SystemFamily\n    validators validate_command, validate_outcome, validate_version, validate_system (mode=\"before\")\nModule `hscaffold.model.module.telemetry.event.exception` (telemetry_event_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryEventException(SEInvalidModelException), and its subclasses SETelemetryEventInvalidCommand, SETelemetryEventInvalidOutcome, SETelemetryEventInvalidSystem, SETelemetryEventInvalidVersion. Their messages never quote the refused value. A missing or unknown key raises pydantic.ValidationError.\nModule `hscaffold.model.module.telemetry.record.record`:\n  class TelemetryRecord(BaseModel), model_config extra=\"forbid\", frozen=True\n    fields: consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = [] (default_factory=list)\n    validators validate_consent, validate_events (mode=\"before\"): `None` gives the default, a list of mappings or of TelemetryEvent is accepted\nModule `hscaffold.model.module.telemetry.record.exception` (telemetry_record_exceptions.py, re-exported with a sorted __all__):\n  SEInvalidTelemetryRecordException(SEInvalidModelException), and its subclasses SETelemetryRecordInvalidConsent, SETelemetryRecordInvalidEvents (the value is not a list). An invalid event of the list raises its own SETelemetryEvent exception.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The quiet reading of the telemetry key",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K10"
    ],
    "files": [
      "src/hscaffold/core/config/file.py"
    ],
    "brief": "Add `HarnessConfigFile.is_telemetry_on`. `HarnessConfigFile` is the only class that reads harness.yaml, so the method goes there.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 8, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\n**Every command will call it, on files that may be missing or broken, and today's output must not change.** The helpers `_read` and `_parse` log at ERROR, which reaches stderr, so do not call them: read the bytes as UTF-8, parse with `yaml.safe_load`, and catch `OSError`, `UnicodeDecodeError` and `yaml.YAMLError` with a DEBUG log of the type name only. Never log a value. Change no other method.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.config.file`:\n  class HarnessConfigFile\n    `is_telemetry_on(self, path: Path) -> bool`: True only when the file is a readable UTF-8 YAML mapping whose top-level key `telemetry` is exactly the boolean true. False in every other case. Never raises, never writes, never logs above INFO, never logs a value.\n    existing `write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`, which accepts `{\"telemetry\": True}` and `{\"telemetry\": False}` once HarnessConfig has the field, and raises the existing SEHarnessFileKeyInvalid (from `hscaffold.core.config.exception`) for any other value.",
    "done_when": "`uv run pytest tests/core/config -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/core/config` and `uv run mypy src/hscaffold/core/config` pass.",
    "interface": "Module `hscaffold.core.config.file`:\n  class HarnessConfigFile\n    `is_telemetry_on(self, path: Path) -> bool`: True only when the file is a readable UTF-8 YAML mapping whose top-level key `telemetry` is exactly the boolean true. False in every other case. Never raises, never writes, never logs above INFO, never logs a value.\n    existing `write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`, which accepts `{\"telemetry\": True}` and `{\"telemetry\": False}` once HarnessConfig has the field, and raises the existing SEHarnessFileKeyInvalid (from `hscaffold.core.config.exception`) for any other value.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The telemetry queue and its errors",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/telemetry/__init__.py",
      "src/hscaffold/module/telemetry/exception/__init__.py",
      "src/hscaffold/module/telemetry/exception/telemetry_errors.py",
      "src/hscaffold/module/telemetry/queue/__init__.py",
      "src/hscaffold/module/telemetry/queue/queue.py"
    ],
    "brief": "Write the error family and `TelemetryQueue`, the one class that reads and writes the record of a project on this machine.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 and 7, [D54](docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).\n\n- Write through `TextFile.replace_text` (`src/hscaffold/core/file/text/text.py`), which is atomic, and lock with `FileLock.try_acquire` (`src/hscaffold/core/file/lock/lock.py`) in a short loop of `LOCK_TRIES`. Do not use `FileLock.acquire`: it logs an ERROR on a timeout, which would reach stderr, and a command must not wait.\n- Check that the record exists before taking the lock in `clear_events` and `remove`, so that a machine that never turned telemetry on gets no file and no folder.\n- `remove` deletes the file without the lock. `add` reads the consent again under the lock.\n- A full queue refuses the new event and keeps the old ones, so that `drop` always removes the events that were sent.\n- The folder's name is a digest of the project's path. The path itself is written nowhere.\n- Nothing above INFO in the quiet paths, and an ERROR log just before each `raise`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.exception` (telemetry_errors.py, re-exported with a sorted __all__):\n  class SETelemetryError(SEError)\n  class SETelemetryBusyError(SETelemetryError): another process holds the record, exit code 1\n  class SETelemetryProjectMissingError(SETelemetryError): no harness.yaml in the folder, EXIT_CODE = ExitCode.USAGE\n  class SETelemetryUnattendedError(SETelemetryError): nobody can confirm, EXIT_CODE = ExitCode.USAGE\nModule `hscaffold.module.telemetry.queue.queue`:\n  class TelemetryQueue\n    ClassVars: FOLDER_PARTS: Tuple[str, ...] = (\".hscaffold\", \"telemetry\"), RECORD_NAME: str = \"record.json\", LOCK_NAME: str = \"record.lock\", DIGEST_LENGTH: int = 16, EVENTS_MAX: int = 500, LOCK_TRIES: int = 10, LOCK_POLL_INTERVAL_S: float = 0.02\n    __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None   (home is Path.home() when None; touches no file)\n    @property folder -> Path: <home>/.hscaffold/telemetry/<first DIGEST_LENGTH hexadecimal characters of the SHA-256 of the resolved project path>\n    @property path -> Path: folder / RECORD_NAME\n    read(self) -> TelemetryRecord: an empty TelemetryRecord() when the file is missing, unreadable or invalid; never raises, never logs above INFO\n    set_consent(self, consent: TelemetryConsent) -> None: GRANTED keeps the events, REFUSED empties them; raises SETelemetryBusyError when the lock is held by another\n    add(self, event: TelemetryEvent) -> bool: False, with nothing written, when the consent is not GRANTED, the queue is full or the lock is held\n    drop(self, count: int) -> None: removes the first count events; does nothing when the lock is held\n    clear_events(self) -> None: removes the events and keeps the consent; touches nothing when there is no record or no event\n    remove(self) -> None: deletes the record file when it exists, and creates nothing\nUsed models: hscaffold.model.module.telemetry.enums.TelemetryConsent (GRANTED, REFUSED), CommandOutcome (OK, REFUSED, FAILED), SystemFamily (LINUX, MACOS, WINDOWS, OTHER); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome, version: str, system); hscaffold.model.module.telemetry.record.record.TelemetryRecord(consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = []).",
    "done_when": "`uv run pytest tests/module/telemetry/queue tests/module/telemetry/exception`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.",
    "interface": "Module `hscaffold.module.telemetry.exception` (telemetry_errors.py, re-exported with a sorted __all__):\n  class SETelemetryError(SEError)\n  class SETelemetryBusyError(SETelemetryError): another process holds the record, exit code 1\n  class SETelemetryProjectMissingError(SETelemetryError): no harness.yaml in the folder, EXIT_CODE = ExitCode.USAGE\n  class SETelemetryUnattendedError(SETelemetryError): nobody can confirm, EXIT_CODE = ExitCode.USAGE\nModule `hscaffold.module.telemetry.queue.queue`:\n  class TelemetryQueue\n    ClassVars: FOLDER_PARTS: Tuple[str, ...] = (\".hscaffold\", \"telemetry\"), RECORD_NAME: str = \"record.json\", LOCK_NAME: str = \"record.lock\", DIGEST_LENGTH: int = 16, EVENTS_MAX: int = 500, LOCK_TRIES: int = 10, LOCK_POLL_INTERVAL_S: float = 0.02\n    __init__(self, project: Path, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None   (home is Path.home() when None; touches no file)\n    @property folder -> Path: <home>/.hscaffold/telemetry/<first DIGEST_LENGTH hexadecimal characters of the SHA-256 of the resolved project path>\n    @property path -> Path: folder / RECORD_NAME\n    read(self) -> TelemetryRecord: an empty TelemetryRecord() when the file is missing, unreadable or invalid; never raises, never logs above INFO\n    set_consent(self, consent: TelemetryConsent) -> None: GRANTED keeps the events, REFUSED empties them; raises SETelemetryBusyError when the lock is held by another\n    add(self, event: TelemetryEvent) -> bool: False, with nothing written, when the consent is not GRANTED, the queue is full or the lock is held\n    drop(self, count: int) -> None: removes the first count events; does nothing when the lock is held\n    clear_events(self) -> None: removes the events and keeps the consent; touches nothing when there is no record or no event\n    remove(self) -> None: deletes the record file when it exists, and creates nothing\nUsed models: hscaffold.model.module.telemetry.enums.TelemetryConsent (GRANTED, REFUSED), CommandOutcome (OK, REFUSED, FAILED), SystemFamily (LINUX, MACOS, WINDOWS, OTHER); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome, version: str, system); hscaffold.model.module.telemetry.record.record.TelemetryRecord(consent: Optional[TelemetryConsent] = None, events: List[TelemetryEvent] = []).",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "The delivery to the collector and its factory",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/telemetry/delivery/__init__.py",
      "src/hscaffold/module/telemetry/delivery/delivery.py",
      "src/hscaffold/module/telemetry/delivery/factory/__init__.py",
      "src/hscaffold/module/telemetry/delivery/factory/factory.py"
    ],
    "brief": "Write `TelemetryDelivery`, an `AsyncRunnable` that posts the queued events once, and its factory.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 3, 4 and 6, [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).\n\n- Use `urllib.request` of the standard library: no new dependency.\n- **Call `urlopen` directly in `run`, never through `asyncio.to_thread` or an executor.** The delivery runs alone in its own event loop, in a daemon thread. The threads of an executor are joined when Python exits, which would make the command wait for a slow collector.\n- `AsyncRunnable.execute` logs an ERROR when `run` raises, which would reach stderr: catch `OSError` and `HTTPException` in `run`, and log the type name at INFO. `initialize` must not raise either when the lock file cannot be opened.\n- Set the User-Agent, so that the Python version is not sent.\n- Never log the address or the body.\n- The delivery lock stops two commands that run at once from sending the same events twice.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.delivery.delivery`:\n  class TelemetryDelivery(AsyncRunnable)   (hscaffold.core.runnable.asynchronous)\n    ClassVars: LOCK_NAME: str = \"delivery.lock\", TIMEOUT_S: float = 5.0, USER_AGENT: str = \"hscaffold\"\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None   (TIMEOUT_S when None)\n    attributes: queue, address, timeout_s, delivered_count: int = 0\n    async initialize(self) -> None: tries the FileLock queue.folder / LOCK_NAME once, without waiting\n    async run(self) -> None: without the lock or without events, returns; else one POST of {\"events\": [event.model_dump(mode=\"json\"), ...]} with Content-Type application/json and the User-Agent USER_AGENT; on 2xx, queue.drop(number sent) and delivered_count = number sent; any failure of the network or any other status is logged at INFO by its type or status only and never raised\n    async close(self) -> None: releases the lock, safely after a failed initialize\nModule `hscaffold.module.telemetry.delivery.factory.factory`:\n  class TelemetryDeliveryFactory(RunnableFactory[TelemetryDelivery])\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n    create(self) -> TelemetryDelivery\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with folder: Path, read() -> TelemetryRecord (events: List[TelemetryEvent]), set_consent(TelemetryConsent), add(TelemetryEvent) -> bool, drop(count: int); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.file.lock.lock.FileLock(path) with try_acquire() -> bool and release().",
    "done_when": "`uv run pytest tests/module/telemetry/delivery`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.",
    "interface": "Module `hscaffold.module.telemetry.delivery.delivery`:\n  class TelemetryDelivery(AsyncRunnable)   (hscaffold.core.runnable.asynchronous)\n    ClassVars: LOCK_NAME: str = \"delivery.lock\", TIMEOUT_S: float = 5.0, USER_AGENT: str = \"hscaffold\"\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None   (TIMEOUT_S when None)\n    attributes: queue, address, timeout_s, delivered_count: int = 0\n    async initialize(self) -> None: tries the FileLock queue.folder / LOCK_NAME once, without waiting\n    async run(self) -> None: without the lock or without events, returns; else one POST of {\"events\": [event.model_dump(mode=\"json\"), ...]} with Content-Type application/json and the User-Agent USER_AGENT; on 2xx, queue.drop(number sent) and delivered_count = number sent; any failure of the network or any other status is logged at INFO by its type or status only and never raised\n    async close(self) -> None: releases the lock, safely after a failed initialize\nModule `hscaffold.module.telemetry.delivery.factory.factory`:\n  class TelemetryDeliveryFactory(RunnableFactory[TelemetryDelivery])\n    __init__(self, queue: TelemetryQueue, address: str, timeout_s: Optional[float] = None, logger: Optional[Logger] = None) -> None\n    create(self) -> TelemetryDelivery\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with folder: Path, read() -> TelemetryRecord (events: List[TelemetryEvent]), set_consent(TelemetryConsent), add(TelemetryEvent) -> bool, drop(count: int); hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.file.lock.lock.FileLock(path) with try_acquire() -> bool and release().",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The statement and the consent",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/telemetry/statement/__init__.py",
      "src/hscaffold/module/telemetry/statement/statement.py",
      "src/hscaffold/module/telemetry/consent/__init__.py",
      "src/hscaffold/module/telemetry/consent/consent.py"
    ],
    "brief": "Write `TelemetryStatement`, which shows every field telemetry would send, and `TelemetryConsentFlow`, which turns telemetry on and off.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 2 and 7, [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).\n\n- The statement reads the fields and their descriptions from `TelemetryEvent.model_fields`: never a second list, which could drift from what is sent.\n- **Nothing is written before the person says yes.** The question is a `ConfirmPrompt` with `default=False`. Check `console.probe.is_interactive()` before printing.\n- Write harness.yaml only through `HarnessConfigFile.write_keys`, and the consent only through `TelemetryQueue`. On yes, write the key first, then the consent.\n- End each flow with one line on the console that says what is now true: on, still off, or off with the queued events deleted. When no collector address is set, say that nothing is sent or queued yet.\n- Print only through `TerminalConsole`. Look at `src/hscaffold/module/setup/interview/mode/report/report.py` for a `TerminalView`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.statement.statement`:\n  class TelemetryStatement(TerminalView[TelemetryEvent])   (hscaffold.core.terminal.output.view.view)\n    __init__(self, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    display(self, shown: TelemetryEvent) -> None: prints every field of TelemetryEvent.model_fields with its description, the given event as the example, what is never sent, and the address or that none is set\nModule `hscaffold.module.telemetry.consent.consent`:\n  class TelemetryConsentFlow\n    ClassVars: CONFIG_NAME: str = \"harness.yaml\", KEY: str = \"telemetry\", QUESTION: str = \"Turn telemetry on?\", ANSWER_FROM: str = \"hscaffold telemetry on\"\n    __init__(self, project: Path, queue: TelemetryQueue, example: TelemetryEvent, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    request(self) -> bool: for a key already on in the file: statement, then question; yes -> queue.set_consent(GRANTED) and True; no -> queue.set_consent(REFUSED) and False; unattended -> False, nothing printed nor written\n    turn_on(self) -> None: raises SETelemetryProjectMissingError without harness.yaml and SETelemetryUnattendedError without a terminal, both before anything is printed; statement, then question (default no); yes -> HarnessConfigFile.write_keys({KEY: True}) then queue.set_consent(GRANTED); no -> nothing written, but queue.set_consent(REFUSED) when the key is already on\n    turn_off(self) -> None: HarnessConfigFile.write_keys({KEY: False}) only when the key is on in the file, then queue.remove()\nModule `hscaffold.module.telemetry.exception`: SETelemetryProjectMissingError, SETelemetryUnattendedError (exit code USAGE)\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent, add, remove; HarnessConfigFile.is_telemetry_on(path: Path) -> bool; hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.terminal.prompt.confirm.ConfirmPrompt(console, question, answer_from, default) with ask() -> ConfirmAnswer.",
    "done_when": "`uv run pytest tests/module/telemetry/statement tests/module/telemetry/consent`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.",
    "interface": "Module `hscaffold.module.telemetry.statement.statement`:\n  class TelemetryStatement(TerminalView[TelemetryEvent])   (hscaffold.core.terminal.output.view.view)\n    __init__(self, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    display(self, shown: TelemetryEvent) -> None: prints every field of TelemetryEvent.model_fields with its description, the given event as the example, what is never sent, and the address or that none is set\nModule `hscaffold.module.telemetry.consent.consent`:\n  class TelemetryConsentFlow\n    ClassVars: CONFIG_NAME: str = \"harness.yaml\", KEY: str = \"telemetry\", QUESTION: str = \"Turn telemetry on?\", ANSWER_FROM: str = \"hscaffold telemetry on\"\n    __init__(self, project: Path, queue: TelemetryQueue, example: TelemetryEvent, address: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    request(self) -> bool: for a key already on in the file: statement, then question; yes -> queue.set_consent(GRANTED) and True; no -> queue.set_consent(REFUSED) and False; unattended -> False, nothing printed nor written\n    turn_on(self) -> None: raises SETelemetryProjectMissingError without harness.yaml and SETelemetryUnattendedError without a terminal, both before anything is printed; statement, then question (default no); yes -> HarnessConfigFile.write_keys({KEY: True}) then queue.set_consent(GRANTED); no -> nothing written, but queue.set_consent(REFUSED) when the key is already on\n    turn_off(self) -> None: HarnessConfigFile.write_keys({KEY: False}) only when the key is on in the file, then queue.remove()\nModule `hscaffold.module.telemetry.exception`: SETelemetryProjectMissingError, SETelemetryUnattendedError (exit code USAGE)\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent, add, remove; HarnessConfigFile.is_telemetry_on(path: Path) -> bool; hscaffold.model.module.telemetry.event.event.TelemetryEvent(command: str, outcome: CommandOutcome, version: str, system: SystemFamily); hscaffold.core.terminal.prompt.confirm.ConfirmPrompt(console, question, answer_from, default) with ask() -> ConfirmAnswer.",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "READMEs of the configuration folders",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/",
      "src/hscaffold/core/config/README.md",
      "src/hscaffold/core/config/.graphify/"
    ],
    "brief": "Update the READMEs of the two folders whose code changed, and redraw their graphs, with the `readme` skill (TKT-29, `docs/harness/rules/tkt-29.md`).\n\nSpecifications: [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md).\n\n- `src/hscaffold/model/core/config/README.md`: the optional key `telemetry` of the root (true or false, absent unless the file writes it, Proposed key), and `SEHarnessConfigInvalidTelemetry`.\n- `src/hscaffold/core/config/README.md`: `HarnessConfigFile.is_telemetry_on`, which reads one key quietly, and why it never raises nor logs an error.\n\nAnother open ticket changes `src/hscaffold/core/config/README.md`: add your own lines and rewrite none of the others, so that the two merge (TKT-16). Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The telemetry around a command",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/telemetry/telemetry.py",
      "tests/core/credential/leak/test_token_leaks.py"
    ],
    "brief": "Write `Telemetry`, the one class the command layer calls: it decides whether telemetry applies, builds the event, and works around a command without changing it.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) criteria 1 to 8, [privacy](docs/specs/05-non-functional/privacy.md#measure), [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- **Telemetry never changes a command.** The steps before and after it, and `record_command`, catch every `Exception`, and log its type name at INFO: a WARNING would reach stderr. This is the one broad `except` `AGENT.md` allows, so say why under `Notes:`. `KeyboardInterrupt` and `SystemExit` go through.\n- Typer ends a command with `SystemExit`, whose code may be `None` (success), an integer or a text (failure). `ErrorReport.guard` returns the code of an SE exception. Any other exception counts as a failure.\n- The delivery runs in `Thread(daemon=True)`, which executes `TelemetryDeliveryFactory(...).create()` with `asyncio.run`, is kept in `delivery` and is never joined. Catch everything inside the thread, since an uncaught error there prints a traceback.\n- An event is queued when the command ends, and the next command delivers it.\n- The constructor reads neither the working folder nor the home folder, so that `hscaffold --version` still works in a folder that was deleted.\n- Use `match` on the exit codes and on the system's name.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", OFF_VALUES: Tuple[str, ...] = (\"0\", \"false\", \"no\", \"off\"), COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\", SCHEMES: Tuple[str, ...] = (\"http\", \"https\"), OWN_COMMAND: str = \"telemetry\", EXAMPLE_COMMAND: str = \"doctor\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None   (touches no file and never reads the working folder: Path.cwd() and Path.home() are read at each call when None; environment is os.environ when None)\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (the daemon thread of this run, which a test may join)\n    build_event(self, command: str, code: int) -> TelemetryEvent: 0 -> OK; 2 and 130 -> REFUSED; any other -> FAILED; version from PackageVersion.read(); system from platform.system()\n    collector(self) -> Optional[str]: the address of COLLECTOR_VARIABLE when it is http or https with a host, else None\n    is_active(self) -> bool: the key is on in <project>/harness.yaml, SWITCH_VARIABLE is not in OFF_VALUES (case ignored), console.probe.is_interactive(), and the recorded consent is GRANTED\n    record_command(self, name: Optional[str]) -> None: keeps the name; when the key is on, the switch is not off, the terminal is interactive with an output that is a terminal, no consent is recorded and the name is neither None nor OWN_COMMAND, calls TelemetryConsentFlow.request(); raises no Exception\n    guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode: begins, calls report.guard(application, name), ends whatever happens; returns its code, and lets SystemExit and every other exception through unchanged\n    turn_on(self) -> None and turn_off(self) -> None: call TelemetryConsentFlow, and raise what it raises\n  begin: key not on -> queue.remove(); switch off -> queue.clear_events(); active, with a collector and queued events -> a daemon thread executes one TelemetryDelivery, never joined\n  end: active, with a collector and a named command -> queue.add(build_event(command, code))\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent(TelemetryConsent), add, clear_events, remove; hscaffold.core.terminal.error.report.ErrorReport().guard(application: Callable[..., None], name: str) -> ExitCode.",
    "done_when": "`uv run pytest tests/module/telemetry -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/telemetry` and `uv run mypy src/hscaffold/module/telemetry` pass.",
    "interface": "Module `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", OFF_VALUES: Tuple[str, ...] = (\"0\", \"false\", \"no\", \"off\"), COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\", SCHEMES: Tuple[str, ...] = (\"http\", \"https\"), OWN_COMMAND: str = \"telemetry\", EXAMPLE_COMMAND: str = \"doctor\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None   (touches no file and never reads the working folder: Path.cwd() and Path.home() are read at each call when None; environment is os.environ when None)\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (the daemon thread of this run, which a test may join)\n    build_event(self, command: str, code: int) -> TelemetryEvent: 0 -> OK; 2 and 130 -> REFUSED; any other -> FAILED; version from PackageVersion.read(); system from platform.system()\n    collector(self) -> Optional[str]: the address of COLLECTOR_VARIABLE when it is http or https with a host, else None\n    is_active(self) -> bool: the key is on in <project>/harness.yaml, SWITCH_VARIABLE is not in OFF_VALUES (case ignored), console.probe.is_interactive(), and the recorded consent is GRANTED\n    record_command(self, name: Optional[str]) -> None: keeps the name; when the key is on, the switch is not off, the terminal is interactive with an output that is a terminal, no consent is recorded and the name is neither None nor OWN_COMMAND, calls TelemetryConsentFlow.request(); raises no Exception\n    guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode: begins, calls report.guard(application, name), ends whatever happens; returns its code, and lets SystemExit and every other exception through unchanged\n    turn_on(self) -> None and turn_off(self) -> None: call TelemetryConsentFlow, and raise what it raises\n  begin: key not on -> queue.remove(); switch off -> queue.clear_events(); active, with a collector and queued events -> a daemon thread executes one TelemetryDelivery, never joined\n  end: active, with a collector and a named command -> queue.add(build_event(command, code))\nUsed: hscaffold.module.telemetry.queue.queue.TelemetryQueue(project: Path, home: Optional[Path] = None) with path: Path, read() -> TelemetryRecord (consent, events), set_consent(TelemetryConsent), add, clear_events, remove; hscaffold.core.terminal.error.report.ErrorReport().guard(application: Callable[..., None], name: str) -> ExitCode.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "The telemetry command and the wiring of every command",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K09",
      "K16"
    ],
    "files": [
      "src/hscaffold/command/telemetry/__init__.py",
      "src/hscaffold/command/telemetry/telemetry.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Add the group `hscaffold telemetry on|off`, and run every command through `Telemetry.guard`.\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [D54](docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).\n\n- A command class holds no logic (no branch, loop, `try`, `with` or comprehension). Follow `src/hscaffold/command/credential/credential.py` for the group.\n- `ctx.invoked_subcommand` is a name Typer found among the registered commands, so it never holds a text the person typed. Never read `sys.argv`.\n- Keep the logger as the last argument of `HscaffoldCommand`, and build `Telemetry(version=self.version)` by default. Update the docstrings of the class, of `application` and of `main`.\n- The icons of the theme stay as they are.\n- The acceptance tests of `tests/telemetry/` must pass now. If one fails because of another task's file, report it in `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.telemetry.telemetry`:\n  class TelemetryCommand\n    ClassVars: NAME: str = \"telemetry\", HELP: str, ON_HELP: str, OFF_HELP: str\n    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None\n    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`\n    turn_on(self) -> None: calls telemetry.turn_on()\n    turn_off(self) -> None: calls telemetry.turn_off()\nModule `hscaffold.command.hscaffold`:\n  class HscaffoldCommand\n    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry\n    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled\n    application(): also registers TelemetryCommand(self.telemetry)\n    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))\nModule `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)\n    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]\nEach project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).\nExit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).\nThe body received by the collector is {\"events\": [{\"command\", \"outcome\", \"version\", \"system\"}, ...]}, sent as a POST by the command that follows the one counted.",
    "done_when": "`uv run pytest tests/command tests/telemetry -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass.",
    "interface": "Module `hscaffold.command.telemetry.telemetry`:\n  class TelemetryCommand\n    ClassVars: NAME: str = \"telemetry\", HELP: str, ON_HELP: str, OFF_HELP: str\n    __init__(self, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None\n    register(self, app: typer.Typer) -> None: adds the group NAME with the commands `on` and `off`\n    turn_on(self) -> None: calls telemetry.turn_on()\n    turn_off(self) -> None: calls telemetry.turn_off()\nModule `hscaffold.command.hscaffold`:\n  class HscaffoldCommand\n    __init__(self, version: Optional[PackageVersion] = None, probe: Optional[ModeProbe] = None, telemetry: Optional[Telemetry] = None, logger: Optional[Logger] = None) -> None, with the attribute telemetry: Telemetry\n    _root(ctx, version): calls self.telemetry.record_command(ctx.invoked_subcommand) after the version flag is handled\n    application(): also registers TelemetryCommand(self.telemetry)\n    static main(): sys.exit(command.telemetry.guard(ErrorReport(mask), command.application(), command.NAME))\nModule `hscaffold.module.telemetry.telemetry`:\n  class Telemetry\n    ClassVars: SWITCH_VARIABLE: str = \"HSCAFFOLD_TELEMETRY\", COLLECTOR_VARIABLE: str = \"HSCAFFOLD_TELEMETRY_COLLECTOR\"\n    __init__(self, project: Optional[Path] = None, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, console: Optional[TerminalConsole] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    attributes: command: Optional[str] = None, delivery: Optional[Thread] = None (a daemon thread a test may join)\n    record_command(self, name: Optional[str]) -> None; guard(self, report: ErrorReport, application: Callable[..., None], name: str) -> ExitCode (SystemExit goes through unchanged); turn_on(self) -> None; turn_off(self) -> None; is_active(self) -> bool; collector(self) -> Optional[str]\nEach project's record is TelemetryQueue(project, home).path, from hscaffold.module.telemetry.queue.queue, read with read() -> TelemetryRecord (consent, events).\nExit code 2: SETelemetryUnattendedError, SETelemetryProjectMissingError (hscaffold.module.telemetry.exception).\nThe body received by the collector is {\"events\": [{\"command\", \"outcome\", \"version\", \"system\"}, ...]}, sent as a POST by the command that follows the one counted.",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "READMEs of the telemetry module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/telemetry/README.md",
      "src/hscaffold/module/telemetry/.graphify/",
      "src/hscaffold/model/module/telemetry/README.md",
      "src/hscaffold/model/module/telemetry/.graphify/"
    ],
    "brief": "Write the READMEs of the two new folders, with their graphs, with the `readme` skill (TKT-29, `docs/harness/rules/tkt-29.md`).\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md), [privacy](docs/specs/05-non-functional/privacy.md).\n\nSay in the module's README, from the code:\n- that nothing is sent unless the key is on in harness.yaml and the person agreed on this machine;\n- the four fields of an event, and what is never sent;\n- where the consent and the queued events are kept, and when they are deleted;\n- that an event is sent by the command after the one it counts, in a thread nobody waits for;\n- the variables `HSCAFFOLD_TELEMETRY` and `HSCAFFOLD_TELEMETRY_COLLECTOR`, and that the engine ships no collector address, so nothing is sent until one is set;\n- a Mermaid diagram of the path from the command to the collector.\n\nThe models' README describes the enums, the event, the record and their exceptions. Mark as Proposed what the specifications mark so. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/telemetry` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/telemetry` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "README of the command folder",
    "agent": "doc-writer",
    "depends_on": [
      "K17"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update the README of the command folder and redraw its graph, with the `readme` skill (TKT-29, `docs/harness/rules/tkt-29.md`).\n\nSpecifications: [REQ-T01-08](docs/specs/03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md).\n\nAdd the group `hscaffold telemetry on|off` (what each does, and its exit codes), and that `HscaffoldCommand.main` runs every command through `Telemetry.guard`, which changes neither its output nor its exit code.\n\nAnother open ticket changes this README: add your own lines and rewrite none of the others, so that the two merge (TKT-16). Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
