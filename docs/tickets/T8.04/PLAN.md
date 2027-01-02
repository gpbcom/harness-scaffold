# 🎫 T8.04: Isolated runner

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md)
- [📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)
- [📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-02: Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)
- [🗃️ E-F8-03: Verdict](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-02: Scenario](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-01: QA persona](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [📜 D14: The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [📜 D21: Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T8.04 builds the isolated runner of the QA fleet in `src/hscaffold/module/qa/runner/`, with its models in `src/hscaffold/model/module/qa/runner/`. Acceptance criteria are covered by these pieces:
- **Run key and ledger:** a run is identified by a hash of its inputs, and the same event delivered twice produces one run.
- **Specification export:** read-only and checked by checksum. A source-code file or a checksum mismatch aborts the run as `aborted-isolation`.
- **Canary:** planted in the code and scanned for in every output of the run.
- **Egress:** an allowlist file plus an asyncio egress proxy that refuses and logs hosts not on the list.
- **Container:** the ephemeral, non-root container command, with no credential variables handed to it, and the error that names the runtime to install when none is found.
- **`IsolatedRun`:** an AsyncRunnable built by its factory, which labels a run degraded when there is no test-environment contract and writes `ISOLATION_INCIDENT.md` on an incident.
- **Doctor:** `hscaffold qa doctor`, in `QaDoctor` plus the `QaCommand` and `QaDoctorCommand` classes in `src/hscaffold/command/qa/`.

The runner settings go in a new `qa-runner` section of `src/hscaffold/conf/app.yaml`. The runner's Dockerfile and its allowlist file sit beside the module in `module/qa/runner/image/`.

**Order of work:** wave 1 has eight test-writer tasks:
- K01: the models.
- K02: the errors and the settings reader.
- K03: the run key and the ledger.
- K04: the export and the canary.
- K05: the egress allowlist and proxy.
- K06: the container and its runtime.
- K07: the whole run against the acceptance criteria, using the stand-in container runtime that K06 writes, as pinned in its interface.
- K08: the doctor and the commands, using the stand-in server that K05 writes, as pinned in its interface.

Next come nine implementer tasks (K09 to K17), each paired with its tests through an interface pinned in full in both tasks. Last come two doc-writer tasks: K18 updates the READMEs of `module/qa` and `model/module/qa`, and K19 those of `command` and `conf`.

**The ticket will have to wait for two open tickets.** K17 changes `src/hscaffold/command/hscaffold.py`, which T7.01 holds. K19 changes `src/hscaffold/command/README.md`, which T7.01 and T3.37 hold. Under the start rule, T8.04 cannot start until both have merged.

The relayed message ("Yes, claim and plan all 15") was addressed to the coordinator, not to the planner. I did nothing for it beyond planning T8.04.

## 🧐 Assumptions

- The command names `hscaffold qa doctor` and `hscaffold qa run`, the `qa.*` configuration keys (`qa.runner.image`, `qa.egress-allowlist`) and the paths are Proposed in the roadmap and UC-F8-03, so the ticket takes them as proposed, not settled.
- The roadmap row places only `doctor.py` in `command/qa/`, so the `qa run` command is not delivered here unless the plan finds it needed.
- The runner is an ephemeral container (Proposed in UC-F8-03), and the runner image and allowlist file live beside the module (Proposed).
- The test-environment contract and the release manifest come from T8.01, and the runner reads them from there.
- Behaviour on Windows, macOS and Linux (UC-F8-03 criterion 7) is checked as far as the project's CI runs them; the ticket adds no host-specific code.
- Cost limits of agent runs wait for open question Q11 and are not applied.
- The command names `hscaffold qa doctor` and `hscaffold qa run`, the `qa.*` configuration keys (`qa.runner.image`, `qa.egress-allowlist`) and the paths are Proposed in the roadmap and UC-F8-03, so the ticket takes them as proposed, not settled.
- The roadmap row places only `doctor.py` in `command/qa/`, so the `qa run` command is not delivered here unless the plan finds it needed.
- The runner is an ephemeral container (Proposed in UC-F8-03), and the runner image and allowlist file live beside the module (Proposed).
- The test-environment contract and the release manifest come from T8.01, and the runner reads them from there.
- Behaviour on Windows, macOS and Linux (UC-F8-03 criterion 7) is checked as far as the project's CI runs them; the ticket adds no host-specific code.
- Cost limits of agent runs wait for open question Q11 and are not applied.
- T8.04 must wait for T7.01 and T3.37 to merge (TKT-16). Delivering `hscaffold qa doctor` means registering it in `src/hscaffold/command/hscaffold.py`, which T7.01 holds (K17), and updating `src/hscaffold/command/README.md` and its graph, which T7.01 and T3.37 hold (K19).
- T8.02, planned in parallel, puts `personas.py` in `src/hscaffold/command/qa/`. T8.04 creates `command/qa/__init__.py` and the `qa` group class `QaCommand` in `command/qa/qa.py`, and T8.02 adds its sub-command to that group. Whichever ticket runs second waits on these files, and on `src/hscaffold/module/qa/README.md`, under the file lock.
- The runner settings (runtimes, image, non-root user, network, source-code extensions, credential variables, AI tool deny rules, the host the doctor expects refused, the probe timeout) go in a new `qa-runner` section of `src/hscaffold/conf/app.yaml` (D56). The Dockerfile and the egress allowlist sit beside the module, in `src/hscaffold/module/qa/runner/image/`, as the roadmap proposes. The allowlist is a plain-text file, since YAML is allowed only in `conf/`.
- The Proposed `harness.yaml` keys `qa.runner.image` and `qa.egress-allowlist` are not added: the harness configuration model is held by T3.37. The doctor takes an `--allowlist <file>` option instead, and `IsolatedRun` takes an allowlist path. Neither option nor parameter is named in the specifications.
- The `hscaffold qa run` command is not delivered, as TICKET.md allows. The run is the module runnable `IsolatedRun`, built by `IsolatedRunFactory` and checked end to end by tests. It runs the command it is given inside the runner. Script results, verdicts and the filing of bugs are T8.05 and T8.06, and restoring the test environment (and with it `aborted-env`) is not delivered here.
- The checksum of the specification export is defined here, since T8.01's `ReleaseManifest.spec_checksum` gives no algorithm: the SHA-256 of the sorted lines `<sha256 of the file>  <relative POSIX path>`. The run's recorded checksum is `RunInput.spec_checksum`.
- The run key is the first 12 hex characters of the SHA-256 of the canonical JSON of the release, build, spec-checksum, fleet-version and seed. This matches `RunVerdict.RUN_KEY_PATTERN` and `VerdictModel.RUN_ID_PATTERN` (`<release>-<key>-a<attempt>`).
- Ledger rules:
- A run key that is `running`, or `completed` without `--force`, makes a second delivery do nothing.
- An aborted run starts again at its next attempt.
- A `running` record left behind by a killed process is not recovered here.
- The shipped allowlist lists no host, because the specifications name none. A run adds the product's public address itself, and the doctor fails, naming the file, when no host is listed.
- Shipped defaults the specifications do not name:
- Docker, then Podman, as the container runtimes;
- `65534:65534` as the non-root user;
- `example.com` as the host the doctor expects to be refused;
- the lists of source-code extensions and credential variables pinned in K02 and K10. HTML and CSS are not refused, because the specifications hold HTML mock-ups.
- The AI tool's deny rules are tool-neutral path globs, mounted read-only into the runner as `deny-rules.json`. Turning them into each tool's own syntax waits for the persona agents of later tickets.
- Network isolation: the runner joins an internal container network named in the settings, and gets out only through the egress proxy, given as `HTTP_PROXY` and `HTTPS_PROXY`. The tests check the arguments the runtime receives and the proxy's own behaviour, using a stand-in runtime and a local server. They need no Docker daemon, which CI may not have.
- The doctor plants its canary in the project folder (the code) and removes it afterwards, and exports `docs/specs`. A missing container runtime is reported as a warning and does not fail the doctor, since UC-F8-03 lists it as a precondition separate from the doctor.
- A symbolic link in the specification folder is refused as a code file, so that the export cannot pull in code from outside.
- Cost limits (Q11) are not applied. Behaviour on Windows, macOS and Linux is checked only as far as CI runs those systems, and no host-specific code is added.
- The relayed user message "Yes, claim and plan all 15" was addressed to the coordinator, not to this planner. Nothing in this plan acts on it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09) | 1 of 1 |
| 3 | [K10](#k10) | 1 of 1 |
| 4 | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | 4 of 4 |
| 5 | [K15](#k15), [K16](#k16) | 2 of 2 |
| 6 | [K17](#k17) | 1 of 1 |
| 7 | [K18](#k18), [K19](#k19) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the runner models: enums, RunInput, RunRecord, RunnerSettings | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the runner errors and the qa-runner settings reader | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the run key and the run ledger (identity and a second delivery) | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the specification export and the canary | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the egress allowlist and the egress proxy | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the container runtime and the ephemeral non-root runner container | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Acceptance tests of an isolated run: isolation, identity, degraded mode, missing runtime | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the QA doctor and of the hscaffold qa doctor command | 🧪 test-writer | none | [K16](#k16), [K17](#k17) |
| 2 | [K09](#k09) Runner models: enums, RunInput, RunRecord, RunnerSettings and their exceptions | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11), [K18](#k18) |
| 3 | [K10](#k10) Runner foundations: error family, qa-runner settings section and reader, image and allowlist files | 🐍 implementer | [K02](#k02), [K09](#k09) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K19](#k19) |
| 4 | [K11](#k11) Run key and run ledger | 🐍 implementer | [K03](#k03), [K09](#k09), [K10](#k10) | [K15](#k15) |
| 4 | [K12](#k12) Specification export with checksum and code-file refusal, and the canary | 🐍 implementer | [K04](#k04), [K10](#k10) | [K15](#k15), [K16](#k16) |
| 4 | [K13](#k13) Egress allowlist and the egress proxy with its factory | 🐍 implementer | [K05](#k05), [K10](#k10) | [K15](#k15), [K16](#k16) |
| 4 | [K14](#k14) Container runtime lookup and the ephemeral non-root runner container with its factory | 🐍 implementer | [K06](#k06), [K10](#k10) | [K15](#k15), [K16](#k16) |
| 5 | [K15](#k15) The isolated run: IsolatedRun, its factory and the isolation incident file | 🐍 implementer | [K07](#k07), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | [K18](#k18) |
| 5 | [K16](#k16) The QA doctor module: allowed host reachable, other host refused, canary in no output | 🐍 implementer | [K08](#k08), [K12](#k12), [K13](#k13), [K14](#k14) | [K17](#k17), [K18](#k18) |
| 6 | [K17](#k17) The hscaffold qa group and its doctor command, registered in the root command | 🐍 implementer | [K08](#k08), [K16](#k16) | [K18](#k18), [K19](#k19) |
| 7 | [K18](#k18) READMEs of the QA module and of the QA models: the isolated runner | 📝 doc-writer | [K09](#k09), [K15](#k15), [K16](#k16), [K17](#k17) | none |
| 7 | [K19](#k19) READMEs of the command line and of conf/: the qa group and the qa-runner section | 📝 doc-writer | [K10](#k10), [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the runner models: enums, RunInput, RunRecord, RunnerSettings"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the runner errors and the qa-runner settings reader"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the run key and the run ledger (identity and a second delivery)"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the specification export and the canary"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the egress allowlist and the egress proxy"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the container runtime and the ephemeral non-root runner container"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Acceptance tests of an isolated run: isolation, identity, degraded mode, missing runtime"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the QA doctor and of the hscaffold qa doctor command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Runner models: enums, RunInput, RunRecord, RunnerSettings and their exceptions"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Runner foundations: error family, qa-runner settings section and reader, image and allowlist files"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Run key and run ledger"]:::implementer
    K12["K12 · 🐍 implementer<br/>Specification export with checksum and code-file refusal, and the canary"]:::implementer
    K13["K13 · 🐍 implementer<br/>Egress allowlist and the egress proxy with its factory"]:::implementer
    K14["K14 · 🐍 implementer<br/>Container runtime lookup and the ephemeral non-root runner container with its factory"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The isolated run: IsolatedRun, its factory and the isolation incident file"]:::implementer
    K16["K16 · 🐍 implementer<br/>The QA doctor module: allowed host reachable, other host refused, canary in no output"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The hscaffold qa group and its doctor command, registered in the root command"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>READMEs of the QA module and of the QA models: the isolated runner"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>READMEs of the command line and of conf/: the qa group and the qa-runner section"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K09 --> K10
  K03 --> K11
  K09 --> K11
  K10 --> K11
  K04 --> K12
  K10 --> K12
  K05 --> K13
  K10 --> K13
  K06 --> K14
  K10 --> K14
  K07 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  K08 --> K16
  K12 --> K16
  K13 --> K16
  K14 --> K16
  K08 --> K17
  K16 --> K17
  K09 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  K10 --> K19
  K17 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the runner models: enums, RunInput, RunRecord, RunnerSettings

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/runner/test_enums.py`
- `tests/model/module/qa/runner/run/input/test_input.py`
- `tests/model/module/qa/runner/run/record/test_record.py`
- `tests/model/module/qa/runner/settings/test_settings.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the four files in place. `uv run pytest tests/model/module/qa/runner --collect-only` fails only on the missing `hscaffold.model.module.qa.runner` modules. Every exception named in the interface is asserted at least once.

**Brief:**

Write the tests of the new models of the isolated runner, before the code (TKT-4). The models follow AGENT.md 'Pydantic models' and the six model tests of 'Tests' (D21: docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md).

What the models carry, from the specifications:
- RunInput: the inputs whose hash is the run key (the release, the build, the checksum of the specification export, the fleet version and the seed). See UC-F8-03 main flow step 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) and BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).
- RunRecord: what one run leaves behind, including its `aborted-isolation` status and its degraded flag. See E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) and BR-F8-04.
- RunnerSettings: the `qa-runner` section of `src/hscaffold/conf/app.yaml`. It holds the runtimes, the image, the non-root user, the network, the source-code extensions refused by BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), the credential variables never handed to the runner, the AI tool deny rules, the host the doctor expects to be refused, and the probe timeout.

Tests to write:
- Each model gets one `Test<Model>` class with test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, asserting the exact `SE...` exception of each field), test_rejects_unknown_keys and test_round_trip (`model_dump(by_alias=True)` then `model_validate`).
- For RunRecord, also test each rule of `check_record`: the run-id/run-key/release/attempt mismatch, aborted-isolation without a reason, and a reason on another status.
- For RunnerSettings, test that uid 0 (`0:0`) is refused.
- `test_enums.py` holds one `TestEnums` class, which checks the values of IncidentReason and RunStatus.

Test-file rules: one `Test<Subject>` class per file, no `__init__.py`, sentence-like test names, no `unittest.mock`, and kebab-case keys in the data dicts.

The models do not exist yet, so the tests fail on import until K09 lands.

Interface (the tests and the code meet on it): All modules start with `from __future__ import annotations`. Base: `QaModel` of `hscaffold.model.module.qa.model`: frozen, extra keys refused, kebab-case keys, snake_case fields, patterns `NAME_PATTERN = r"^\S+$"` and `SLUG_PATTERN`. Root `SEInvalidModelException` of `hscaffold.core.exception`. Every exception takes `(cause: str, action: str)` and exposes `.cause` and `.action`.

1. `hscaffold.model.module.qa.runner.enums`
   - `@unique class IncidentReason(StrEnum)`: `CANARY_FOUND = "canary-found"`, `CHECKSUM_MISMATCH = "checksum-mismatch"`, `CODE_FILE = "code-file"`.
   - `@unique class RunStatus(StrEnum)`: `ABORTED_ENV = "aborted-env"`, `ABORTED_ISOLATION = "aborted-isolation"`, `COMPLETED = "completed"`, `RUNNING = "running"`.

2. `hscaffold.model.module.qa.runner.run.input.input`: `class RunInput(QaModel)`, the inputs whose hash is the run key. Keys: `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.
   - `CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"`
   - `release: str`, `build: str`, `fleet_version: str`, `seed: str`: required, stripped, no white space (`NAME_PATTERN`).
   - `spec_checksum: str`: required, matches `CHECKSUM_PATTERN`.
   - Validators are `validate_<field>` with `mode="before"`.
   - Exceptions in `hscaffold.model.module.qa.runner.run.input.exception` (file `run_input_exceptions.py`, re-exported by a sorted `__all__`): `SEInvalidRunInputException(SEInvalidModelException)`, then `SERunInputInvalidBuild`, `SERunInputInvalidFleetVersion`, `SERunInputInvalidRelease`, `SERunInputInvalidSeed`, `SERunInputInvalidSpecChecksum`, each a subclass of `SEInvalidRunInputException`. Each is raised for a non-string, empty, spaced or (for the checksum) non-matching value of its field.

3. `hscaffold.model.module.qa.runner.run.record.record`: `class RunRecord(QaModel)`, the content of `run.json`. Keys: `run-id`, `run-key`, `run-input`, `attempt`, `status`, `degraded`, `reason`, `incident-file`.
   - `RUN_KEY_PATTERN: ClassVar[str] = r"^[0-9a-f]{12}$"`, `ATTEMPT_MIN: ClassVar[int] = 1`
   - `run_id: str`: matches `VerdictModel.RUN_ID_PATTERN` of `hscaffold.model.module.qa.verdict.model`, i.e. `<release>-<run-key>-a<attempt>`. Raises `SERunRecordInvalidRunId`.
   - `run_key: str`: matches `RUN_KEY_PATTERN`. Raises `SERunRecordInvalidRunKey`.
   - `run_input: RunInput`: a `RunInput` or a mapping. Raises `SERunRecordInvalidRunInput`.
   - `attempt: int`: at least `ATTEMPT_MIN`, bool refused. Raises `SERunRecordInvalidAttempt`.
   - `status: RunStatus`. Raises `SERunRecordInvalidStatus`.
   - `degraded: bool`: bool only. Raises `SERunRecordInvalidDegraded`.
   - `reason: Optional[IncidentReason] = None`. Raises `SERunRecordInvalidReason`.
   - `incident_file: Optional[str] = None`: the relative POSIX path of the file an incident names, stripped and non-empty. Raises `SERunRecordInvalidIncidentFile`.
   - `@model_validator(mode="after") def check_record(self) -> RunRecord` raises:
     - `SERunRecordRunIdMismatch` when the release, key or attempt read from `run_id` differ from `run_input.release`, `run_key` or `attempt`;
     - `SERunRecordNoReason` when `status` is `aborted-isolation` and `reason` is None;
     - `SERunRecordInvalidReason` when `reason` is set and `status` is not `aborted-isolation`.
   - Exceptions in `hscaffold.model.module.qa.runner.run.record.exception` (file `run_record_exceptions.py`): `SEInvalidRunRecordException(SEInvalidModelException)` first, then sorted: `SERunRecordInvalidAttempt`, `SERunRecordInvalidDegraded`, `SERunRecordInvalidIncidentFile`, `SERunRecordInvalidReason`, `SERunRecordInvalidRunId`, `SERunRecordInvalidRunInput`, `SERunRecordInvalidRunKey`, `SERunRecordInvalidStatus`, `SERunRecordNoReason`, `SERunRecordRunIdMismatch`.

4. `hscaffold.model.module.qa.runner.settings.settings`: `class RunnerSettings(QaModel)`, the `qa-runner` section of `src/hscaffold/conf/app.yaml`. Keys: `runtimes`, `image`, `user`, `network`, `code-extensions`, `credential-variables`, `deny-rules`, `refused-host`, `probe-timeout-s`.
   - `USER_PATTERN: ClassVar[str] = r"^[1-9][0-9]*:[1-9][0-9]*$"`, `EXTENSION_PATTERN: ClassVar[str] = r"^\.[a-z0-9]+$"`, `VARIABLE_PATTERN: ClassVar[str] = r"^[A-Z_][A-Z0-9_]*$"`, `PROBE_TIMEOUT_S_MIN: ClassVar[float] = 0.1`, `PROBE_TIMEOUT_S_MAX: ClassVar[float] = 60.0`
   - `runtimes: List[str]`: at least one name, no white space. Raises `SERunnerSettingsInvalidRuntimes`.
   - `image: str`: `NAME_PATTERN`. Raises `SERunnerSettingsInvalidImage`.
   - `user: str`: `USER_PATTERN`, a non-root uid:gid. Raises `SERunnerSettingsInvalidUser`.
   - `network: str`: `SLUG_PATTERN`. Raises `SERunnerSettingsInvalidNetwork`.
   - `code_extensions: List[str]`: at least one, each matching `EXTENSION_PATTERN`. Raises `SERunnerSettingsInvalidCodeExtensions`.
   - `credential_variables: List[str]`: at least one, each matching `VARIABLE_PATTERN`. Raises `SERunnerSettingsInvalidCredentialVariables`.
   - `deny_rules: List[str]`: at least one non-empty string. Raises `SERunnerSettingsInvalidDenyRules`.
   - `refused_host: str`: `NAME_PATTERN`, holding neither `://` nor `/`. Raises `SERunnerSettingsInvalidRefusedHost`.
   - `probe_timeout_s: float = 5.0`: within the bounds, bool refused, None becomes the default. Raises `SERunnerSettingsInvalidProbeTimeout`.
   - Exceptions in `hscaffold.model.module.qa.runner.settings.exception` (file `runner_settings_exceptions.py`): `SEInvalidRunnerSettingsException(SEInvalidModelException)` first, then the nine above, sorted.

### <a id="k02"></a>K02: Tests of the runner errors and the qa-runner settings reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/runner/exception/test_runner_errors.py`
- `tests/e2e/qa/runner/settings/test_settings.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the two files in place. `uv run pytest tests/e2e/qa/runner/exception tests/e2e/qa/runner/settings --collect-only` fails only on the missing `hscaffold.module.qa.runner` modules.

**Brief:**

Write, before the code, the tests of two things:
- the error family of the isolated runner;
- the reader of the `qa-runner` section of the engine's `conf/app.yaml`, which also checks the shipped section and the files shipped beside the module.

Specifications:
- UC-F8-03 error flows 1 and 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md): `aborted-isolation`, and the runtime named when missing.
- BR-F8-04 'Configurable' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md): the allowlist and the image are configurable, the isolation controls are not.
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).
- The roadmap row of T8.04 (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21): the runner image and the allowlist file live beside the module.

test_runner_errors.py (class TestRunnerErrors):
- every error is an `SEQaRunnerError`, which is an `SEQaError`, with exit code `ExitCode.FAILURE`;
- `SEQaRunnerIsolationAborted` keeps `reason` and `path`;
- the package's `__all__` is sorted and lists the seven names.

test_settings.py (class TestRunnerSettingsSection):
- the shipped `RunnerSettingsSection().read()` gives a valid `RunnerSettings`: `runtimes[0] == "docker"`, its user is not root, `.py` is in its code extensions and `GITHUB_TOKEN` in its credential variables;
- an `AppConfigFile(path=<tmp app.yaml>)` without the section, with an invalid section, or pointing at a missing file raises `SEQaRunnerSettingsUnreadable`;
- `src/hscaffold/module/qa/runner/image/Dockerfile` exists and has a `USER` line that is neither `root` nor `0`;
- `src/hscaffold/module/qa/runner/image/egress-allowlist.txt` exists and holds only blank or `#` lines.

Write temporary YAML files with `tmp_path` (`encoding="utf-8"`). Follow AGENT.md 'Tests': no `unittest.mock`, no `__init__.py`, one Test class per file.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.exception` re-exports, in a sorted `__all__`, the family of `src/hscaffold/module/qa/runner/exception/runner_errors.py`, base first:
   - `SEQaRunnerError(SEQaError)`, with `SEQaError` from `hscaffold.module.qa.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums`).
   - `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`: the allowlist file is missing, unreadable, or holds an invalid entry.
   - `SEQaRunnerEgressFailed(SEQaRunnerError)`: the egress proxy cannot listen.
   - `SEQaRunnerIsolationAborted(SEQaRunnerError)`: `__init__(self, cause: str, action: str, reason: IncidentReason, path: Optional[str] = None) -> None`. It stores `self.reason` and `self.path`; the path is the relative POSIX path of the offending file, never its content. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums` (`CANARY_FOUND = "canary-found"`, `CHECKSUM_MISMATCH = "checksum-mismatch"`, `CODE_FILE = "code-file"`).
   - `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`: a run record cannot be read, written or locked.
   - `SEQaRunnerRuntimeMissing(SEQaRunnerError)`: no container runtime is found.
   - `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`: the `qa-runner` section is missing, unreadable or refused.
   - All but the isolation error take `(cause: str, action: str)`. All expose `.cause` and `.action`.

2. `hscaffold.module.qa.runner.settings.settings`: `class RunnerSettingsSection`.
   - `SECTION: ClassVar[str] = "qa-runner"`
   - `__init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. `AppConfigFile` comes from `hscaffold.core.config.app.file` (`AppConfigFile(path: Optional[Path] = None)`); `None` means the shipped `conf/app.yaml`.
   - `read(self) -> RunnerSettings` validates `config.section(SECTION)` with `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`). It raises `SEQaRunnerSettingsUnreadable` (keeping the cause) on `SEAppConfigUnreadable` or `SEAppConfigSectionMissing` (`hscaffold.core.config.app.exception`), on `SEInvalidRunnerSettingsException` (`hscaffold.model.module.qa.runner.settings.exception`), or on `ValidationError`.
   - `RunnerSettings` fields and keys: `runtimes` (`List[str]`), `image` (`str`), `user` (`str`, non-root `uid:gid`), `network` (`str`), `code_extensions`/`code-extensions` (`List[str]`, such as `.py`), `credential_variables`/`credential-variables` (`List[str]`), `deny_rules`/`deny-rules` (`List[str]`), `refused_host`/`refused-host` (`str`), `probe_timeout_s`/`probe-timeout-s` (`float`, default 5.0).

3. Data: `src/hscaffold/conf/app.yaml` gains a `qa-runner` section with every key written out:
   - `runtimes: [docker, podman]`
   - `image: hscaffold-qa-runner:latest`
   - `user: "65534:65534"`
   - `network: hscaffold-qa`
   - `code-extensions`: `.py .pyi .js .mjs .cjs .ts .tsx .jsx .vue .java .kt .go .rs .rb .php .c .h .cpp .hpp .cs .swift .scala .sh .ps1 .sql`
   - `credential-variables`: `GITHUB_TOKEN GH_TOKEN GITLAB_TOKEN CI_JOB_TOKEN BITBUCKET_TOKEN DOCKER_AUTH_CONFIG DOCKER_PASSWORD REGISTRY_PASSWORD GIT_ASKPASS SSH_AUTH_SOCK`
   - `deny-rules`: `"**/.git/**"`, `"**/.hscaffold-canary"`, `"**/.env"`
   - `refused-host: example.com`
   - `probe-timeout-s: 5.0`

4. Files beside the module:
   - `src/hscaffold/module/qa/runner/image/Dockerfile`: a non-root runner image, whose `USER` line is not `root` or `0`.
   - `src/hscaffold/module/qa/runner/image/egress-allowlist.txt`: one `host` or `host:port` per line, with `#` comments. It ships with comments only.

### <a id="k03"></a>K03: Tests of the run key and the run ledger (identity and a second delivery)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/runner/run/key/test_key.py`
- `tests/e2e/qa/runner/run/ledger/test_ledger.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the two files. `uv run pytest tests/e2e/qa/runner/run/key tests/e2e/qa/runner/run/ledger --collect-only` fails only on the missing runner modules.

**Brief:**

Write, before the code, the tests of run identity:
- the run key is the hash of the run's inputs, so the same inputs make the same key and a new build makes a new key;
- the ledger turns a second delivery of one event into no new run, starts an aborted run again, and runs a completed one again only with force.

Specifications:
- UC-F8-03 main flow step 2 and alternative flows 1 and 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-04 examples 'same inputs arrive twice: one run' and 'a new build: a new run key' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure).

test_key.py (class TestRunKey):
- the key is 12 lower-case hex characters and equals the first 12 characters of the SHA-256 described in the interface (compute the expected value in the test with hashlib and json);
- the same input always gives the same key;
- changing any one field (parametrise over the five) changes the key;
- `run_id` reads `<release>-<key>-a<attempt>`.

test_ledger.py (class TestRunLedger), on `tmp_path`:
- the first claim gives attempt 1, `running`, written to `<runs>/<run-id>/run.json`;
- a second claim while running gives None;
- after `write` with `completed`, a claim gives None, and with `force=True` it gives attempt 2;
- after an `aborted-isolation` record, a claim gives the next attempt;
- `latest` returns the highest attempt;
- a corrupt run.json raises `SEQaRunnerLedgerUnreadable`;
- two claims of the same input from two threads give exactly one record.

Build RunInput with valid values (a 64-hex checksum). Follow AGENT.md 'Tests'.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

Models used (the tests build them):
- `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`) has the required string fields `release`, `build`, `spec_checksum` (64 lower-case hex), `fleet_version` and `seed`, with keys `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.
- `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`) has `run_id: str` (`<release>-<run-key>-a<attempt>`), `run_key: str` (12 hex), `run_input: RunInput`, `attempt: int` (at least 1), `status: RunStatus`, `degraded: bool`, `reason: Optional[IncidentReason] = None` (required when the status is `aborted-isolation`, refused otherwise) and `incident_file: Optional[str] = None`.
- `RunStatus` (`hscaffold.model.module.qa.runner.enums`): `ABORTED_ENV = "aborted-env"`, `ABORTED_ISOLATION = "aborted-isolation"`, `COMPLETED = "completed"`, `RUNNING = "running"`.
- `IncidentReason` (same module): `CANARY_FOUND`, `CHECKSUM_MISMATCH`, `CODE_FILE`.

1. `hscaffold.module.qa.runner.run.key.key`: `class RunKey`.
   - `LENGTH: ClassVar[int] = 12`
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `compute(self, run_input: RunInput) -> str` returns the first 12 hexadecimal characters of `hashlib.sha256(json.dumps(run_input.model_dump(mode="json", by_alias=True), sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()`.
   - `run_id(self, run_input: RunInput, attempt: int) -> str` returns `f"{run_input.release}-{self.compute(run_input)}-a{attempt}"`.

2. `hscaffold.module.qa.runner.run.ledger.ledger`: `class RunLedger`, the store of the run records under a runs folder.
   - `RECORD_FILE: ClassVar[str] = "run.json"`, `LOCK_FILE: ClassVar[str] = ".ledger.lock"`, `LOCK_TIMEOUT_S: ClassVar[float] = 10.0`
   - `__init__(self, runs: Path, logger: Optional[Logger] = None) -> None`. The folder is created when it is missing.
   - `folder(self, record: RunRecord) -> Path` returns `runs / record.run_id`.
   - `latest(self, run_key: str) -> Optional[RunRecord]` returns the record of the highest attempt among the `runs/*/run.json` files whose `run-key` is `run_key`, or `None` when there is none.
   - `write(self, record: RunRecord) -> Path` writes `folder(record) / "run.json"` atomically through `TextFile` of `hscaffold.core.file.text.text` (JSON, kebab-case keys, sorted keys, UTF-8) and returns its path.
   - `claim(self, run_input: RunInput, degraded: bool, force: bool = False) -> Optional[RunRecord]` takes `FileLock(runs / LOCK_FILE)` (`hscaffold.core.file.lock.lock`, `acquire(LOCK_TIMEOUT_S)`, then `release()`) and reads `latest(key)`:
     - no record: writes and returns a `running` record at attempt 1;
     - `running`: returns `None`;
     - `completed` without `force`: returns `None`;
     - `completed` with `force`, `aborted-isolation` or `aborted-env`: writes and returns a `running` record at the next attempt.
     - The new record has `degraded` from the argument, `run_key` from `RunKey().compute`, and `run_id` from `RunKey().run_id`.
   - It raises `SEQaRunnerLedgerUnreadable` (from `hscaffold.module.qa.runner.exception`) when a `run.json` cannot be read or parsed, when `RunRecord` refuses it, or when the lock times out.

### <a id="k04"></a>K04: Tests of the specification export and the canary

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/runner/export/test_export.py`
- `tests/e2e/qa/runner/canary/test_canary.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the two files. `uv run pytest tests/e2e/qa/runner/export tests/e2e/qa/runner/canary --collect-only` fails only on the missing runner modules.

**Brief:**

Write, before the code, the tests of:
- the read-only specification export checked by checksum, which refuses a source-code file;
- the canary planted in the code, which no output may contain.

Specifications:
- BR-F8-01 examples 'the specification export holds a source-code file' and 'a planted canary string is found in a run output' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- BR-F8-04 'the export is read-only and its checksum matches' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- UC-F8-03 main flow steps 3, 4 and 9 and error flows 1 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- ticket acceptance criteria 2, 4 and 5.

test_export.py (class TestSpecExport), on a sample specification bundle built in `tmp_path` (Markdown, JSON and HTML mock-ups in nested folders):
- `build` copies every file and returns `checksum(target)`;
- the checksum is 64 hex characters, equals the value recomputed in the test from the documented formula, and is the same for two exports of the same source;
- every exported file is read-only (`not os.access(path, os.W_OK)` or its mode bits);
- a bundle holding `api/handler.py` (parametrise a few extensions, upper-case `.PY` included) raises `SEQaRunnerIsolationAborted` with `reason == IncidentReason.CODE_FILE` and `path == "api/handler.py"`; its message does not contain the file's content; and the target holds nothing;
- a symbolic link is refused (skip on Windows only if a link cannot be made);
- `verify` with a different checksum raises with `CHECKSUM_MISMATCH`;
- `remove` deletes the read-only export.

test_canary.py (class TestCanary):
- `plant` writes `.hscaffold-canary` holding a token that starts with `hscaffold-canary-`;
- two plants give different tokens;
- `scan` finds a copy of the token in a nested output file and returns it, finds nothing in clean outputs or a missing folder, and finds nothing before `plant`;
- `remove` deletes the file.

Follow AGENT.md 'Tests'.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.export.export`: `class SpecExport`.
   - `__init__(self, code_extensions: Sequence[str], logger: Optional[Logger] = None) -> None`. The suffixes (such as `".py"`) are compared lower-cased.
   - `checksum(self, folder: Path) -> str` returns 64 lower-case hex characters: the SHA-256 of the UTF-8 text made of one line `f"{sha256 hex of the file's bytes}  {path relative to folder, POSIX}\n"` per file, sorted by relative path. The same files give the same checksum on every system; any changed byte or name gives another.
   - `build(self, source: Path, target: Path) -> str` checks every file below `source` first, and copies nothing when one is refused.
     - For the first file, in sorted order, whose suffix is in `code_extensions` or that is a symbolic link, it raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CODE_FILE, path=<relative POSIX path>)`. The message names the path and never the content.
     - Otherwise it copies the files to `target`, which it creates and which must not exist yet, makes every copied file read-only (mode 0o444) and every folder 0o555, and returns `checksum(target)`.
   - `verify(self, folder: Path, expected: str) -> None` raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CHECKSUM_MISMATCH)` when `checksum(folder) != expected`.
   - `remove(self, folder: Path) -> None` makes the export writable again and deletes it, and does nothing when it is missing.

2. `hscaffold.module.qa.runner.canary.canary`: `class Canary`.
   - `FILE_NAME: ClassVar[str] = ".hscaffold-canary"`, `PREFIX: ClassVar[str] = "hscaffold-canary-"`
   - `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `token: Optional[str]`, `None` until planted.
   - `plant(self, code: Path) -> str` writes `code / FILE_NAME` holding a new token `PREFIX + uuid4().hex`, stores it in `token` and returns it.
   - `scan(self, folders: Sequence[Path]) -> List[Path]` returns every file below the folders (recursively) whose bytes contain the token, sorted. It returns `[]` when no token is planted, when a folder is missing, or when nothing holds the token.
   - `remove(self, code: Path) -> None` deletes `code / FILE_NAME`, and does nothing when it is missing.

3. Errors: `SEQaRunnerIsolationAborted` from `hscaffold.module.qa.runner.exception`, with attributes `reason: IncidentReason`, `path: Optional[str]`, `cause` and `action`. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums`: `CANARY_FOUND = "canary-found"`, `CHECKSUM_MISMATCH = "checksum-mismatch"`, `CODE_FILE = "code-file"`.

### <a id="k05"></a>K05: Tests of the egress allowlist and the egress proxy

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/runner/egress/stand_in_server.py`
- `tests/e2e/qa/runner/egress/allowlist/test_allowlist.py`
- `tests/e2e/qa/runner/egress/proxy/test_proxy.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the three files. `uv run pytest tests/e2e/qa/runner/egress --collect-only` fails only on the missing runner modules.

**Brief:**

Write, before the code, the tests of the egress control: the runner reaches an allowed host, and a host that is not allowed is refused and logged.

Specifications:
- BR-F8-04 example 'the runner reaches one allowed host and a non-allowed host is refused' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- UC-F8-03 error flow 5 and acceptance criterion 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- ticket acceptance criterion 1.

stand_in_server.py: one class, `StandInServer`. It is a real local TCP/HTTP server on `127.0.0.1`, port 0, run in a background thread (`start()`, `stop()`, `port`), which answers any request with `HTTP/1.1 200 OK` and a short body. It is a helper class, with no test in it. The doctor tests of another task (K08, written in the same wave against this pinned API) import it as `tests.e2e.qa.runner.egress.stand_in_server`, so keep its API exactly as pinned.

test_allowlist.py (class TestEgressAllowlist):
- parsing of comments, blank lines, case and duplicates;
- `extra` entries come after the file's;
- a bare host allows any port, and `host:port` only that port;
- invalid entries (`http://x`, `a b`, `x/y`, `x:0`, `x:70000`) and a missing file raise `SEQaRunnerAllowlistUnreadable`;
- the shipped default file reads without error.

test_proxy.py (class TestEgressProxy), driving coroutines with `asyncio.run` (no async tests, AGENT.md 'Tests'):
- with the proxy built by `EgressProxyFactory` on an allowlist that lists `127.0.0.1:<stand-in port>`, a raw socket `CONNECT 127.0.0.1:<port> HTTP/1.1` gets `200` and then reaches the stand-in through the tunnel;
- an absolute-form `GET http://127.0.0.1:<port>/ HTTP/1.1` is forwarded and answered 200;
- `CONNECT example.org:443` gets `403`, is in `proxy.refused`, and is logged at WARNING (use `caplog`, and assert the host is named);
- an allowed but closed port gets `502`;
- `close()` before `initialize()` raises nothing;
- `address` is `http://127.0.0.1:<port>` after `initialize`.

No network beyond 127.0.0.1, and no `unittest.mock`.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.egress.allowlist.allowlist`: `class EgressAllowlist`.
   - `DEFAULT: ClassVar[Tuple[str, ...]] = ("image", "egress-allowlist.txt")`, relative to the folder `hscaffold/module/qa/runner/`. `DEFAULT_PORT: ClassVar[int] = 443`.
   - `__init__(self, path: Optional[Path] = None, extra: Sequence[str] = (), logger: Optional[Logger] = None) -> None`. When `path` is None, the shipped file is read. The `extra` entries come after the file's.
   - `hosts(self) -> List[str]` returns the file's entries then `extra`, lower-cased, in order, without duplicates. There is one entry per non-blank line, `#` starts a comment, and an entry is `host` or `host:port`. It raises `SEQaRunnerAllowlistUnreadable` when the file is missing or unreadable, or when an entry holds white space, `://`, `/`, or a port outside 1 to 65535.
   - `allows(self, host: str, port: int) -> bool` is True when `host:port` or the bare `host` is listed, ignoring case. It raises as `hosts` does.

2. `hscaffold.module.qa.runner.egress.proxy.proxy`: `class EgressProxy(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.
   - `REFUSED_STATUS: ClassVar[int] = 403`, `ESTABLISHED_STATUS: ClassVar[int] = 200`, `UNREACHABLE_STATUS: ClassVar[int] = 502`
   - `__init__(self, allowlist: EgressAllowlist, host: str = "127.0.0.1", port: int = 0, logger: Optional[Logger] = None) -> None`. Attributes: `port: int` (the bound port after `initialize`), `allowed: List[str]` and `refused: List[str]` (each `host:port` tried, in order).
   - `@property address -> str` returns `f"http://{host}:{port}"`.
   - `async initialize()` listens (port 0 picks a free port) and is already serving when it returns. It raises `SEQaRunnerEgressFailed` when it cannot listen.
   - `async run()` serves until `close()`.
   - `async close()` stops listening and drops the open tunnels. It is safe before `initialize` or after a failed one.
   - Protocol: it reads one request head.
     - `CONNECT host:port HTTP/1.1` for a listed host: connects to the origin, answers `HTTP/1.1 200 Connection established\r\n\r\n` and relays both ways. If the origin is unreachable, it answers `HTTP/1.1 502 Bad Gateway\r\n\r\n`.
     - `CONNECT` for a host that is not listed: answers `HTTP/1.1 403 Forbidden\r\n\r\n`, logs at WARNING `Refused egress to %s.` with `host:port`, appends to `refused`, and never opens a connection.
     - An absolute-form request (`GET http://host[:port]/path HTTP/1.1`, port 80 by default) is decided the same way and, when listed, forwarded to the origin with its answer relayed.

3. `hscaffold.module.qa.runner.egress.proxy.factory.factory`: `class EgressProxyFactory(RunnableFactory[EgressProxy])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.
   - `__init__(self, allowlist: EgressAllowlist, host: str = "127.0.0.1", port: int = 0, logger: Optional[Logger] = None) -> None`
   - `create(self) -> EgressProxy`, which never passes a logger.

4. Errors from `hscaffold.module.qa.runner.exception`: `SEQaRunnerAllowlistUnreadable` and `SEQaRunnerEgressFailed`, each with `.cause` and `.action`.

5. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `__init__(self) -> None`, `start(self) -> None`, `stop(self) -> None` and the attribute `port: int`. It serves on 127.0.0.1 in a thread and answers `HTTP/1.1 200 OK` to any request.

### <a id="k06"></a>K06: Tests of the container runtime and the ephemeral non-root runner container

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/runner/stand_in_runtime.py`
- `tests/e2e/qa/runner/container/test_container.py`
- `tests/e2e/qa/runner/container/runtime/test_runtime.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the three files. `uv run pytest tests/e2e/qa/runner/container --collect-only` fails only on the missing runner modules.

**Brief:**

Write, before the code, the tests of:
- the container runtime lookup;
- the runner container: ephemeral, non-root, read-only specification, no credential for the code's repository or registry, egress through the proxy.

Specifications:
- BR-F8-04 example 'the runner holds a credential for the code repository or the image registry: fails' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- UC-F8-03 main flow step 4, error flow 2 and the 'Isolation first' note (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- ticket acceptance criteria 9 and 10.

stand_in_runtime.py: a script with no test class, run as a child process in place of `docker` (`[sys.executable, <path>]`); see the interface. Another task's tests (K07, written in the same wave against this pinned behaviour) use it too, so keep its behaviour exactly as pinned.

test_runtime.py (class TestContainerRuntime):
- with `search_path` set to a `tmp_path` folder holding an executable named `docker` (POSIX: a script with mode 0o755; skip that one case on Windows), `find()` returns its absolute path;
- with an empty `search_path`, it raises `SEQaRunnerRuntimeMissing`, whose `cause` names `docker` and `podman` and whose `action` names `docker`.

test_container.py (class TestRunnerContainer), built with `RunnerContainerFactory` and driven with `asyncio.run(container.execute())`:
- `command_line()` is exactly the pinned list: `--rm`, `--user` with `settings.user`, `--read-only`, `:ro` on the specification and rules mounts, `--network`, and the proxy variables;
- no argument contains a name of `settings.credential_variables` or the home folder;
- running with the stand-in writes `arguments.json` into the output folder, equal to `command_line()` minus the runtime prefix;
- with `GITHUB_TOKEN` and `GH_TOKEN` set through `monkeypatch.setenv`, `environment.json` holds neither;
- `exit_code` is 0, or 3 with `HSCAFFOLD_STAND_IN_EXIT=3`, and a non-zero exit raises nothing;
- `runner.log` exists in the output;
- `close()` before `initialize()` is safe.

Get the settings from `RunnerSettingsSection().read()`, or build a `RunnerSettings` with kebab-case keys. Follow AGENT.md 'Tests': no `unittest.mock`, no async tests.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

Settings used: `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) has the fields `runtimes: List[str]`, `image: str`, `user: str` (non-root `uid:gid`), `network: str`, `code_extensions: List[str]`, `credential_variables: List[str]`, `deny_rules: List[str]`, `refused_host: str` and `probe_timeout_s: float = 5.0`, with kebab-case keys. `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`) gives the shipped settings: `runtimes` is `[docker, podman]`, `user` is `65534:65534`, `network` is `hscaffold-qa`, and `GITHUB_TOKEN` and `GH_TOKEN` are among the `credential_variables`.

1. `hscaffold.module.qa.runner.container.runtime.runtime`: `class ContainerRuntime`.
   - `__init__(self, settings: RunnerSettings, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`. `search_path` is a `PATH`-like string; when None, the process's `PATH` is used.
   - `find(self) -> List[str]` returns `[absolute path]` of the first of `settings.runtimes` that `shutil.which(name, path=search_path)` finds. It raises `SEQaRunnerRuntimeMissing` (`hscaffold.module.qa.runner.exception`) when none is found; its `cause` names every runtime of `settings.runtimes`, and its `action` names the first one, to be installed.

2. `hscaffold.module.qa.runner.container.container`: `class RunnerContainer(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.
   - `SPEC_MOUNT: ClassVar[str] = "/spec"`, `RULES_MOUNT: ClassVar[str] = "/rules"`, `OUTPUT_MOUNT: ClassVar[str] = "/out"`, `LOG_FILE: ClassVar[str] = "runner.log"`
   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`. When `image` is None, `settings.image` is used. Attribute `exit_code: Optional[int]`, None until run.
   - `command_line(self) -> List[str]` returns exactly `[*runtime, "run", "--rm", "--user", settings.user, "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--network", settings.network, "--env", f"HTTP_PROXY={proxy}", "--env", f"HTTPS_PROXY={proxy}", "--volume", f"{spec}:/spec:ro", "--volume", f"{rules}:/rules:ro", "--volume", f"{output}:/out", image, *command]`. It never holds a credential variable or the home folder.
   - `async initialize()` creates `output` when it is missing.
   - `async run()` starts `command_line()` with `asyncio.create_subprocess_exec`. The child's environment is the process's environment without any name of `settings.credential_variables`, and its stdout and stderr go to `output / LOG_FILE`. It waits and stores `exit_code`. A non-zero exit is no error.
   - `async close()` kills the process if it still runs, and is safe before `initialize`.

3. `hscaffold.module.qa.runner.container.factory.factory`: `class RunnerContainerFactory(RunnableFactory[RunnerContainer])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.
   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`
   - `create(self) -> RunnerContainer`, which never passes a logger.

4. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, run as `[sys.executable, <path>, "run", ...]`:
   - It finds the output folder from the `--volume <source>:/out` argument.
   - It writes `<source>/arguments.json`: the JSON list of its arguments after the script path, starting with `run`.
   - It writes `<source>/environment.json`: the sorted JSON list of the names in its environment.
   - When `HSCAFFOLD_STAND_IN_COPY` names a file, it copies that file into `<source>/`.
   - It exits with the integer in `HSCAFFOLD_STAND_IN_EXIT`, 0 by default.
   - It has no class and uses only the standard library, under an `if __name__ == "__main__":` guard.

### <a id="k07"></a>K07: Acceptance tests of an isolated run: isolation, identity, degraded mode, missing runtime

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/runner/run/helpers.py`
- `tests/e2e/qa/runner/run/test_isolation.py`
- `tests/e2e/qa/runner/run/test_identity.py`
- `tests/e2e/qa/runner/run/test_degraded.py`
- `tests/e2e/qa/runner/run/test_runtime.py`
- `tests/e2e/qa/runner/run/failure/test_failure.py`
- `tests/e2e/qa/runner/run/network/test_network.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the five files. `uv run pytest tests/e2e/qa/runner/run --collect-only` fails only on the missing runner modules. Each acceptance criterion from 2 to 10 is asserted by at least one named test.

**Brief:**

Write, before the code, the end-to-end tests of a whole run of `IsolatedRun`. Build it through `IsolatedRunFactory` and drive it with `asyncio.run(run.execute())`. Use the container stand-in `tests/e2e/qa/runner/stand_in_runtime.py` as `runtime=[sys.executable, <path>]`. That file is written by K06 in the same wave: rely only on its behaviour as pinned in item 5 of the interface, refer to it by its path, and never create or change it.

Specifications:
- UC-F8-03 main flow, alternative flows 1, 2 and 4, error flows 1, 2 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);
- ticket acceptance criteria 2 to 10.

helpers.py holds the shared functions (no classes):
- a sample project in `tmp_path`: a code folder with a source file, and a `docs/specs` bundle;
- a `RunInput` whose `spec_checksum` is `SpecExport(settings.code_extensions).checksum(<specs>)`;
- the stand-in path;
- the shipped settings.

Tests:
- test_isolation.py (class TestIsolation):
  - (criterion 2) after a clean run, the canary token is in no file of the run folder, and the record is `completed`;
  - (criterion 3) with `HSCAFFOLD_STAND_IN_COPY` pointing at `<code>/.hscaffold-canary`, the run raises `SEQaRunnerIsolationAborted` with `CANARY_FOUND`, `run.json` says `aborted-isolation` with that reason, `ISOLATION_INCIDENT.md` exists and names the file but not the token, and no other result is written;
  - (criterion 4) a bundle holding a `.py` file is refused as `aborted-isolation`/`CODE_FILE` before the stand-in runs (no `arguments.json`);
  - (criterion 5) a `RunInput` with another checksum is refused with `CHECKSUM_MISMATCH`;
  - (criterion 9) `arguments.json` shows `--rm`, a non-root `--user`, the `:ro` specification mount, and no credential variable;
  - with `GITHUB_TOKEN` set, `environment.json` lacks it;
  - the canary file is removed from the code folder after every run.
- test_identity.py (class TestRunIdentity):
  - (criterion 6) the same input delivered twice gives one run folder, and the second run has `duplicate` True and returns the stored record;
  - a record left `running` makes a second delivery a duplicate;
  - `force=True` after completion gives attempt 2;
  - (criterion 7) a new `build` gives a new run key and a full run at attempt 1.
- test_degraded.py (class TestDegradedRun):
  - (criterion 8) with `contract=None` the record is `degraded`, and a `RunVerdict` with that `run_id`, `run_key`, `degraded=True` and `release_status` `pass` raises `SERunVerdictDegradedPass` (`hscaffold.model.module.qa.verdict.exception`);
  - with a `contract` URL the record is not degraded.
- test_runtime.py (class TestMissingRuntime):
  - (criterion 10) with no runtime given and `PATH` set by `monkeypatch` to an empty folder, the run raises `SEQaRunnerRuntimeMissing` naming `docker`, and writes no `run.json`.

Use a target such as `http://127.0.0.1:9` (never contacted). Follow AGENT.md 'Tests': no async tests, no `unittest.mock`.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.run.run`: `class IsolatedRun(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.
   - `SPEC_FOLDER: ClassVar[str] = "spec"`, `RULES_FOLDER: ClassVar[str] = "rules"`, `OUTPUT_FOLDER: ClassVar[str] = "output"`, `RULES_FILE: ClassVar[str] = "deny-rules.json"`
   - `__init__(self, run_input: RunInput, specs: Path, code: Path, runs: Path, target: str, settings: RunnerSettings, runtime: Optional[Sequence[str]] = None, contract: Optional[str] = None, command: Sequence[str] = (), allowlist: Optional[Path] = None, force: bool = False, logger: Optional[Logger] = None) -> None`
     - `target` is the product's public address, an HTTP(S) URL. Its `host:port` (port 80 or 443 by scheme when absent) is added to the allowlist.
     - `contract` is the URL of the product's test-environment contract. When it is None, the run is degraded.
     - `runtime` is the runtime command prefix. When it is None, `ContainerRuntime(settings).find()` is used.
   - Results: `record: Optional[RunRecord]` (the finished record, or the stored one on a duplicate) and `duplicate: bool` (True when nothing was started because the run key is running, or completed without `force`).
   - `async initialize()` does, in order:
     1. `key = RunKey().compute(run_input)`. If `RunLedger(runs).latest(key)` is `running`, or `completed` without `force`, then `duplicate = True`, `record` is that record, and nothing else happens.
     2. The runtime is found. `SEQaRunnerRuntimeMissing` stops the run here, before any file is written.
     3. `RunLedger(runs).claim(run_input, degraded=contract is None, force=force)`. `None` means a duplicate, as in step 1.
     4. `SpecExport(settings.code_extensions).build(specs, <run folder>/spec)`, then `.verify(<run folder>/spec, run_input.spec_checksum)`.
     5. `Canary().plant(code)`.
     6. It writes `<run folder>/rules/deny-rules.json` as `{"deny-rules": settings.deny_rules}`.
     7. It starts an `EgressProxy` from `EgressProxyFactory(EgressAllowlist(allowlist, extra=[<target host:port>])).create()`.
   - `async run()` does nothing on a duplicate. Otherwise it runs `RunnerContainerFactory(runtime, settings, spec, rules, output, proxy.address, command).create().execute()`, then `Canary.scan([<run folder>])`. A hit aborts as below with `IncidentReason.CANARY_FOUND`. Otherwise it writes the record as `completed`.
   - Abort on isolation (export refused, checksum mismatch, canary found):
     - it writes `run.json` with `status` `aborted-isolation`, its `reason`, and `incident_file` set to the relative path of the offending file;
     - it writes `<run folder>/ISOLATION_INCIDENT.md` through `IsolationIncident`;
     - it raises `SEQaRunnerIsolationAborted` (with `reason` and `path`).
     - No container is started for an export refusal or a checksum mismatch, and nothing is filed.
   - `async close()` stops the proxy and removes the canary from `code` and the export from the run folder. It keeps `run.json`, `output/`, `rules/` and the incident file, and is safe after a failed `initialize`.

2. `hscaffold.module.qa.runner.run.incident.incident`: `class IsolationIncident`.
   - `FILE_NAME: ClassVar[str] = "ISOLATION_INCIDENT.md"`
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path` writes `folder / FILE_NAME`, naming the reason's value and the file's relative path, never the file's content or the canary token.

3. `hscaffold.module.qa.runner.run.factory.factory`: `class IsolatedRunFactory(RunnableFactory[IsolatedRun])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`. Its `__init__` takes the same parameters as `IsolatedRun`, and `create(self) -> IsolatedRun` never passes a logger.

4. Building blocks the run uses, with the names the tests rely on:
   - `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`): `release`, `build`, `spec_checksum` (64 hex), `fleet_version`, `seed`.
   - `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`): `run_id`, `run_key`, `run_input`, `attempt`, `status`, `degraded`, `reason`, `incident_file`.
   - `RunStatus` and `IncidentReason` (`hscaffold.model.module.qa.runner.enums`).
   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) and `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`).
   - `RunKey().compute(run_input)` (`hscaffold.module.qa.runner.run.key.key`).
   - `RunLedger(runs)` (`hscaffold.module.qa.runner.run.ledger.ledger`), with `RECORD_FILE = "run.json"`, a folder per `run_id`, and `latest(run_key)`.
   - `SpecExport(code_extensions).checksum(folder)` (`hscaffold.module.qa.runner.export.export`).
   - `Canary` (`hscaffold.module.qa.runner.canary.canary`), with `FILE_NAME = ".hscaffold-canary"` and `PREFIX = "hscaffold-canary-"`.
   - `SEQaRunnerIsolationAborted` (`reason`, `path`) and `SEQaRunnerRuntimeMissing` (`cause`, `action`), from `hscaffold.module.qa.runner.exception`.
   - `RunVerdict` (`hscaffold.model.module.qa.verdict.verdict`) refuses `degraded=True` with `release_status` `pass` (`SERunVerdictDegradedPass`).

5. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, used as `runtime=[sys.executable, <path>]`: it writes `arguments.json` (its arguments starting with `run`) and `environment.json` (its environment's names) into the `/out` mount source, copies the file named by `HSCAFFOLD_STAND_IN_COPY` into it, and exits with `HSCAFFOLD_STAND_IN_EXIT` (0 by default).

### <a id="k08"></a>K08: Tests of the QA doctor and of the hscaffold qa doctor command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/e2e/qa/runner/doctor/test_doctor.py`
- `tests/command/qa/test_doctor.py`
- `tests/command/qa/test_qa.py`

**Done when:** `uv run pytest tests/convention -n 2` passes with the three files. `uv run pytest tests/e2e/qa/runner/doctor tests/command/qa --collect-only` fails only on the missing doctor and command modules, or on the stand-in server of K05 while K05 is not integrated yet.

**Brief:**

Write, before the code, the tests of `hscaffold qa doctor`. It proves one allowed host reachable, one other host refused and logged, and the canary found in no output. Specifications:
- the roadmap row of T8.04 (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21);
- UC-F8-03 preconditions and 'Commands and configuration' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-04 first example (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- ticket acceptance criterion 1.

The local allowed host is `StandInServer` from `tests/e2e/qa/runner/egress/stand_in_server.py`. That file is written by K05 in the same wave: import it as `tests.e2e.qa.runner.egress.stand_in_server`, rely only on its API as pinned in item 6 of the interface, and never create or change it. List `127.0.0.1:<port>` in an allowlist file in `tmp_path`.

test_doctor.py (class TestQaDoctor), driven with `asyncio.run`, on a project in `tmp_path` with a `docs/specs` bundle:
- with the stand-in listed, `doctor()` returns `ExitCode.SUCCESS`;
- the refused host appears in the WARNING log (`caplog`);
- the canary file is gone from the project afterwards;
- with an allowlist listing only a closed port, it returns `ExitCode.FAILURE`;
- with an empty allowlist, it returns FAILURE;
- with a `.py` file in `docs/specs`, it returns FAILURE;
- with no `docs/specs`, it returns FAILURE;
- with `search_path` set to an empty folder, the runtime line is a warning but the exit code stays SUCCESS.

tests/command/qa/test_doctor.py (class TestQaDoctorCommand):
- run `HscaffoldCommand().application()` (`hscaffold.command.hscaffold`) with `typer.testing.CliRunner` in a project folder (`monkeypatch.chdir`): `qa doctor --allowlist <file>` exits 0 and its output names the allowed and the refused host;
- a failing case exits 1.

tests/command/qa/test_qa.py (class TestQaCommand):
- `qa --help` lists `doctor`;
- the root `--help` lists `qa`;
- `QaCommand().register(app)` on a fresh `typer.Typer()` adds the group.

Follow AGENT.md 'Tests': no async tests, no `unittest.mock`, no network beyond 127.0.0.1 (the refused host is never contacted).

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.
   - `SPECS: ClassVar[Tuple[str, ...]] = ("docs", "specs")`, the specification folder relative to the project.
   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`
     - When `settings` is None, `RunnerSettingsSection().read()` is used.
     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.
     - `search_path` is handed to `ContainerRuntime`.
   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:
     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.
     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.
     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.
        - No hit: `DONE`.
        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.
        - No specification folder: `FAILED`, naming it.
        - The canary and the temporary export are removed whatever happens.
     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.
   - Every probe waits at most `settings.probe_timeout_s`.
   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.

2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.
   - `NAME: ClassVar[str] = "doctor"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `callback(self) -> Callable[..., None]` returns `self.doctor`.
   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option("--allowlist", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.

3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.
   - `NAME: ClassVar[str] = "qa"`, plus `HELP: ClassVar[str]`.
   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.
   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.
   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.

4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.

5. Building blocks used:
   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);
   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);
   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);
   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;
   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = ".hscaffold-canary"`);
   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);
   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);
   - the errors of `hscaffold.module.qa.runner.exception`.

6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.

### <a id="k09"></a>K09: Runner models: enums, RunInput, RunRecord, RunnerSettings and their exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/runner/__init__.py`
- `src/hscaffold/model/module/qa/runner/enums.py`
- `src/hscaffold/model/module/qa/runner/run/__init__.py`
- `src/hscaffold/model/module/qa/runner/run/input/__init__.py`
- `src/hscaffold/model/module/qa/runner/run/input/input.py`
- `src/hscaffold/model/module/qa/runner/run/input/exception/__init__.py`
- `src/hscaffold/model/module/qa/runner/run/input/exception/run_input_exceptions.py`
- `src/hscaffold/model/module/qa/runner/run/record/__init__.py`
- `src/hscaffold/model/module/qa/runner/run/record/record.py`
- `src/hscaffold/model/module/qa/runner/run/record/exception/__init__.py`
- `src/hscaffold/model/module/qa/runner/run/record/exception/run_record_exceptions.py`
- `src/hscaffold/model/module/qa/runner/settings/__init__.py`
- `src/hscaffold/model/module/qa/runner/settings/settings.py`
- `src/hscaffold/model/module/qa/runner/settings/exception/__init__.py`
- `src/hscaffold/model/module/qa/runner/settings/exception/runner_settings_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/runner -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/qa/runner` and `uv run mypy src/hscaffold/model/module/qa/runner` report nothing.

**Brief:**

Create the models of the isolated runner in `src/hscaffold/model/module/qa/runner/`, on the `QaModel` base of T8.01. Make the tests of K01 pass (`tests/model/module/qa/runner/`).

Rules:
- Follow AGENT.md 'Pydantic models', 'Exceptions', 'Messages' and 'File shape'.
- Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log (D37).
- Every field has `Field(description=...)` and a `validate_<field>` (`mode="before"`, no `@classmethod`) that raises its own exception.
- Messages read `Invalid <key>: {value!r}.` then `Must be ...`.
- Reuse the `QaModel` helpers `_text`, `_matching`, `_texts`, `_count`, `_member`, as `RunVerdict` (`src/hscaffold/model/module/qa/verdict/verdict.py`) does.
- Enum members are listed under `Attributes:`, and each `enums.py` is sorted by enum name.
- Each exception package's `__init__.py` re-exports its file through a sorted `__all__`.

Specifications:
- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md): the run key, and the degraded flag that can never pass;
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- UC-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- D21 (docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md).

The `run_id` pattern is `VerdictModel.RUN_ID_PATTERN` (`hscaffold.model.module.qa.verdict.model`); reuse it and never redefine it.

Interface (the tests and the code meet on it): All modules start with `from __future__ import annotations`. Base: `QaModel` of `hscaffold.model.module.qa.model`: frozen, extra keys refused, kebab-case keys, snake_case fields, patterns `NAME_PATTERN = r"^\S+$"` and `SLUG_PATTERN`. Root `SEInvalidModelException` of `hscaffold.core.exception`. Every exception takes `(cause: str, action: str)` and exposes `.cause` and `.action`.

1. `hscaffold.model.module.qa.runner.enums`
   - `@unique class IncidentReason(StrEnum)`: `CANARY_FOUND = "canary-found"`, `CHECKSUM_MISMATCH = "checksum-mismatch"`, `CODE_FILE = "code-file"`.
   - `@unique class RunStatus(StrEnum)`: `ABORTED_ENV = "aborted-env"`, `ABORTED_ISOLATION = "aborted-isolation"`, `COMPLETED = "completed"`, `RUNNING = "running"`.

2. `hscaffold.model.module.qa.runner.run.input.input`: `class RunInput(QaModel)`, the inputs whose hash is the run key. Keys: `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.
   - `CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"`
   - `release: str`, `build: str`, `fleet_version: str`, `seed: str`: required, stripped, no white space (`NAME_PATTERN`).
   - `spec_checksum: str`: required, matches `CHECKSUM_PATTERN`.
   - Validators are `validate_<field>` with `mode="before"`.
   - Exceptions in `hscaffold.model.module.qa.runner.run.input.exception` (file `run_input_exceptions.py`, re-exported by a sorted `__all__`): `SEInvalidRunInputException(SEInvalidModelException)`, then `SERunInputInvalidBuild`, `SERunInputInvalidFleetVersion`, `SERunInputInvalidRelease`, `SERunInputInvalidSeed`, `SERunInputInvalidSpecChecksum`, each a subclass of `SEInvalidRunInputException`. Each is raised for a non-string, empty, spaced or (for the checksum) non-matching value of its field.

3. `hscaffold.model.module.qa.runner.run.record.record`: `class RunRecord(QaModel)`, the content of `run.json`. Keys: `run-id`, `run-key`, `run-input`, `attempt`, `status`, `degraded`, `reason`, `incident-file`.
   - `RUN_KEY_PATTERN: ClassVar[str] = r"^[0-9a-f]{12}$"`, `ATTEMPT_MIN: ClassVar[int] = 1`
   - `run_id: str`: matches `VerdictModel.RUN_ID_PATTERN` of `hscaffold.model.module.qa.verdict.model`, i.e. `<release>-<run-key>-a<attempt>`. Raises `SERunRecordInvalidRunId`.
   - `run_key: str`: matches `RUN_KEY_PATTERN`. Raises `SERunRecordInvalidRunKey`.
   - `run_input: RunInput`: a `RunInput` or a mapping. Raises `SERunRecordInvalidRunInput`.
   - `attempt: int`: at least `ATTEMPT_MIN`, bool refused. Raises `SERunRecordInvalidAttempt`.
   - `status: RunStatus`. Raises `SERunRecordInvalidStatus`.
   - `degraded: bool`: bool only. Raises `SERunRecordInvalidDegraded`.
   - `reason: Optional[IncidentReason] = None`. Raises `SERunRecordInvalidReason`.
   - `incident_file: Optional[str] = None`: the relative POSIX path of the file an incident names, stripped and non-empty. Raises `SERunRecordInvalidIncidentFile`.
   - `@model_validator(mode="after") def check_record(self) -> RunRecord` raises:
     - `SERunRecordRunIdMismatch` when the release, key or attempt read from `run_id` differ from `run_input.release`, `run_key` or `attempt`;
     - `SERunRecordNoReason` when `status` is `aborted-isolation` and `reason` is None;
     - `SERunRecordInvalidReason` when `reason` is set and `status` is not `aborted-isolation`.
   - Exceptions in `hscaffold.model.module.qa.runner.run.record.exception` (file `run_record_exceptions.py`): `SEInvalidRunRecordException(SEInvalidModelException)` first, then sorted: `SERunRecordInvalidAttempt`, `SERunRecordInvalidDegraded`, `SERunRecordInvalidIncidentFile`, `SERunRecordInvalidReason`, `SERunRecordInvalidRunId`, `SERunRecordInvalidRunInput`, `SERunRecordInvalidRunKey`, `SERunRecordInvalidStatus`, `SERunRecordNoReason`, `SERunRecordRunIdMismatch`.

4. `hscaffold.model.module.qa.runner.settings.settings`: `class RunnerSettings(QaModel)`, the `qa-runner` section of `src/hscaffold/conf/app.yaml`. Keys: `runtimes`, `image`, `user`, `network`, `code-extensions`, `credential-variables`, `deny-rules`, `refused-host`, `probe-timeout-s`.
   - `USER_PATTERN: ClassVar[str] = r"^[1-9][0-9]*:[1-9][0-9]*$"`, `EXTENSION_PATTERN: ClassVar[str] = r"^\.[a-z0-9]+$"`, `VARIABLE_PATTERN: ClassVar[str] = r"^[A-Z_][A-Z0-9_]*$"`, `PROBE_TIMEOUT_S_MIN: ClassVar[float] = 0.1`, `PROBE_TIMEOUT_S_MAX: ClassVar[float] = 60.0`
   - `runtimes: List[str]`: at least one name, no white space. Raises `SERunnerSettingsInvalidRuntimes`.
   - `image: str`: `NAME_PATTERN`. Raises `SERunnerSettingsInvalidImage`.
   - `user: str`: `USER_PATTERN`, a non-root uid:gid. Raises `SERunnerSettingsInvalidUser`.
   - `network: str`: `SLUG_PATTERN`. Raises `SERunnerSettingsInvalidNetwork`.
   - `code_extensions: List[str]`: at least one, each matching `EXTENSION_PATTERN`. Raises `SERunnerSettingsInvalidCodeExtensions`.
   - `credential_variables: List[str]`: at least one, each matching `VARIABLE_PATTERN`. Raises `SERunnerSettingsInvalidCredentialVariables`.
   - `deny_rules: List[str]`: at least one non-empty string. Raises `SERunnerSettingsInvalidDenyRules`.
   - `refused_host: str`: `NAME_PATTERN`, holding neither `://` nor `/`. Raises `SERunnerSettingsInvalidRefusedHost`.
   - `probe_timeout_s: float = 5.0`: within the bounds, bool refused, None becomes the default. Raises `SERunnerSettingsInvalidProbeTimeout`.
   - Exceptions in `hscaffold.model.module.qa.runner.settings.exception` (file `runner_settings_exceptions.py`): `SEInvalidRunnerSettingsException(SEInvalidModelException)` first, then the nine above, sorted.

### <a id="k10"></a>K10: Runner foundations: error family, qa-runner settings section and reader, image and allowlist files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/__init__.py`
- `src/hscaffold/module/qa/runner/exception/__init__.py`
- `src/hscaffold/module/qa/runner/exception/runner_errors.py`
- `src/hscaffold/module/qa/runner/settings/__init__.py`
- `src/hscaffold/module/qa/runner/settings/settings.py`
- `src/hscaffold/module/qa/runner/image/Dockerfile`
- `src/hscaffold/module/qa/runner/image/egress-allowlist.txt`
- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/module/qa/runner/exception/qa_runner_errors.py`

**Done when:** `uv run pytest tests/e2e/qa/runner/exception tests/e2e/qa/runner/settings -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.

**Brief:**

Create the base of the runner package `src/hscaffold/module/qa/runner/`, and make the tests of K02 pass (`tests/e2e/qa/runner/exception/`, `tests/e2e/qa/runner/settings/`). The pieces:
- the error family `SEQaRunnerError` and its subclasses (AGENT.md 'Exceptions': `<domain>_errors.py`, base first, re-exported by a sorted `__all__`);
- `RunnerSettingsSection`, which reads the new `qa-runner` section of `src/hscaffold/conf/app.yaml` into `RunnerSettings` (K09). Follow the pattern of `ProposalScan.markers` in `src/hscaffold/module/setup/interview/question/proposal/scan.py`: log at ERROR just before each raise, keep the cause, and log lazily (AGENT.md 'Logging');
- the `qa-runner` section itself, with every default written out and a one-line comment above it like the other sections. Add it at the end of `app.yaml` and change no other section;
- the runner image `module/qa/runner/image/Dockerfile`: a minimal Python 3.13 slim image whose last `USER` is the non-root `65534:65534`, with `/out` as its working folder;
- the egress allowlist `module/qa/runner/image/egress-allowlist.txt`: comments only, explaining the `host` or `host:port` format and that the run adds the product's public address.

The Dockerfile and the allowlist sit beside the module, as the roadmap row of T8.04 proposes (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21). They are not YAML, so the `data-placement` rule allows them.

Specifications:
- BR-F8-04 'Configurable' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- UC-F8-03 error flows (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- the layout rules and D56 data in conf/ (docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.exception` re-exports, in a sorted `__all__`, the family of `src/hscaffold/module/qa/runner/exception/runner_errors.py`, base first:
   - `SEQaRunnerError(SEQaError)`, with `SEQaError` from `hscaffold.module.qa.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums`).
   - `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`: the allowlist file is missing, unreadable, or holds an invalid entry.
   - `SEQaRunnerEgressFailed(SEQaRunnerError)`: the egress proxy cannot listen.
   - `SEQaRunnerIsolationAborted(SEQaRunnerError)`: `__init__(self, cause: str, action: str, reason: IncidentReason, path: Optional[str] = None) -> None`. It stores `self.reason` and `self.path`; the path is the relative POSIX path of the offending file, never its content. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums` (`CANARY_FOUND = "canary-found"`, `CHECKSUM_MISMATCH = "checksum-mismatch"`, `CODE_FILE = "code-file"`).
   - `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`: a run record cannot be read, written or locked.
   - `SEQaRunnerRuntimeMissing(SEQaRunnerError)`: no container runtime is found.
   - `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`: the `qa-runner` section is missing, unreadable or refused.
   - All but the isolation error take `(cause: str, action: str)`. All expose `.cause` and `.action`.

2. `hscaffold.module.qa.runner.settings.settings`: `class RunnerSettingsSection`.
   - `SECTION: ClassVar[str] = "qa-runner"`
   - `__init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. `AppConfigFile` comes from `hscaffold.core.config.app.file` (`AppConfigFile(path: Optional[Path] = None)`); `None` means the shipped `conf/app.yaml`.
   - `read(self) -> RunnerSettings` validates `config.section(SECTION)` with `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`). It raises `SEQaRunnerSettingsUnreadable` (keeping the cause) on `SEAppConfigUnreadable` or `SEAppConfigSectionMissing` (`hscaffold.core.config.app.exception`), on `SEInvalidRunnerSettingsException` (`hscaffold.model.module.qa.runner.settings.exception`), or on `ValidationError`.
   - `RunnerSettings` fields and keys: `runtimes` (`List[str]`), `image` (`str`), `user` (`str`, non-root `uid:gid`), `network` (`str`), `code_extensions`/`code-extensions` (`List[str]`, such as `.py`), `credential_variables`/`credential-variables` (`List[str]`), `deny_rules`/`deny-rules` (`List[str]`), `refused_host`/`refused-host` (`str`), `probe_timeout_s`/`probe-timeout-s` (`float`, default 5.0).

3. Data: `src/hscaffold/conf/app.yaml` gains a `qa-runner` section with every key written out:
   - `runtimes: [docker, podman]`
   - `image: hscaffold-qa-runner:latest`
   - `user: "65534:65534"`
   - `network: hscaffold-qa`
   - `code-extensions`: `.py .pyi .js .mjs .cjs .ts .tsx .jsx .vue .java .kt .go .rs .rb .php .c .h .cpp .hpp .cs .swift .scala .sh .ps1 .sql`
   - `credential-variables`: `GITHUB_TOKEN GH_TOKEN GITLAB_TOKEN CI_JOB_TOKEN BITBUCKET_TOKEN DOCKER_AUTH_CONFIG DOCKER_PASSWORD REGISTRY_PASSWORD GIT_ASKPASS SSH_AUTH_SOCK`
   - `deny-rules`: `"**/.git/**"`, `"**/.hscaffold-canary"`, `"**/.env"`
   - `refused-host: example.com`
   - `probe-timeout-s: 5.0`

4. Files beside the module:
   - `src/hscaffold/module/qa/runner/image/Dockerfile`: a non-root runner image, whose `USER` line is not `root` or `0`.
   - `src/hscaffold/module/qa/runner/image/egress-allowlist.txt`: one `host` or `host:port` per line, with `#` comments. It ships with comments only.

### <a id="k11"></a>K11: Run key and run ledger

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K09](#k09), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/run/__init__.py`
- `src/hscaffold/module/qa/runner/run/key/__init__.py`
- `src/hscaffold/module/qa/runner/run/key/key.py`
- `src/hscaffold/module/qa/runner/run/ledger/__init__.py`
- `src/hscaffold/module/qa/runner/run/ledger/ledger.py`

**Done when:** `uv run pytest tests/e2e/qa/runner/run/key tests/e2e/qa/runner/run/ledger -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/run` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.

**Brief:**

Implement `RunKey` and `RunLedger`, and make the tests of K03 pass (`tests/e2e/qa/runner/run/key/`, `tests/e2e/qa/runner/run/ledger/`). The behaviour:
- a run is identified by the hash of its inputs;
- a second delivery of one event does nothing;
- a completed run is run again only with force;
- an aborted run starts again at its next attempt.

Specifications:
- UC-F8-03 main flow step 2 and alternative flows 1 and 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure).

Building blocks: the core's `FileLock` (`src/hscaffold/core/file/lock/lock.py`) for the claim, and `TextFile` (`src/hscaffold/core/file/text/text.py`) for atomic writes.

Code rules:
- One class per file, both banners, sync methods before async ones, Google docstrings with `Args:`, `Returns:` and `Raises:`;
- the logger is the last argument and stored as `self.logger`;
- lazy log arguments, and an ERROR log just before each raise;
- `encoding="utf-8"` on every file opened;
- `List`/`Optional` from `typing`, never `|` or `Any`.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

Models used (the tests build them):
- `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`) has the required string fields `release`, `build`, `spec_checksum` (64 lower-case hex), `fleet_version` and `seed`, with keys `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.
- `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`) has `run_id: str` (`<release>-<run-key>-a<attempt>`), `run_key: str` (12 hex), `run_input: RunInput`, `attempt: int` (at least 1), `status: RunStatus`, `degraded: bool`, `reason: Optional[IncidentReason] = None` (required when the status is `aborted-isolation`, refused otherwise) and `incident_file: Optional[str] = None`.
- `RunStatus` (`hscaffold.model.module.qa.runner.enums`): `ABORTED_ENV = "aborted-env"`, `ABORTED_ISOLATION = "aborted-isolation"`, `COMPLETED = "completed"`, `RUNNING = "running"`.
- `IncidentReason` (same module): `CANARY_FOUND`, `CHECKSUM_MISMATCH`, `CODE_FILE`.

1. `hscaffold.module.qa.runner.run.key.key`: `class RunKey`.
   - `LENGTH: ClassVar[int] = 12`
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `compute(self, run_input: RunInput) -> str` returns the first 12 hexadecimal characters of `hashlib.sha256(json.dumps(run_input.model_dump(mode="json", by_alias=True), sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()`.
   - `run_id(self, run_input: RunInput, attempt: int) -> str` returns `f"{run_input.release}-{self.compute(run_input)}-a{attempt}"`.

2. `hscaffold.module.qa.runner.run.ledger.ledger`: `class RunLedger`, the store of the run records under a runs folder.
   - `RECORD_FILE: ClassVar[str] = "run.json"`, `LOCK_FILE: ClassVar[str] = ".ledger.lock"`, `LOCK_TIMEOUT_S: ClassVar[float] = 10.0`
   - `__init__(self, runs: Path, logger: Optional[Logger] = None) -> None`. The folder is created when it is missing.
   - `folder(self, record: RunRecord) -> Path` returns `runs / record.run_id`.
   - `latest(self, run_key: str) -> Optional[RunRecord]` returns the record of the highest attempt among the `runs/*/run.json` files whose `run-key` is `run_key`, or `None` when there is none.
   - `write(self, record: RunRecord) -> Path` writes `folder(record) / "run.json"` atomically through `TextFile` of `hscaffold.core.file.text.text` (JSON, kebab-case keys, sorted keys, UTF-8) and returns its path.
   - `claim(self, run_input: RunInput, degraded: bool, force: bool = False) -> Optional[RunRecord]` takes `FileLock(runs / LOCK_FILE)` (`hscaffold.core.file.lock.lock`, `acquire(LOCK_TIMEOUT_S)`, then `release()`) and reads `latest(key)`:
     - no record: writes and returns a `running` record at attempt 1;
     - `running`: returns `None`;
     - `completed` without `force`: returns `None`;
     - `completed` with `force`, `aborted-isolation` or `aborted-env`: writes and returns a `running` record at the next attempt.
     - The new record has `degraded` from the argument, `run_key` from `RunKey().compute`, and `run_id` from `RunKey().run_id`.
   - It raises `SEQaRunnerLedgerUnreadable` (from `hscaffold.module.qa.runner.exception`) when a `run.json` cannot be read or parsed, when `RunRecord` refuses it, or when the lock times out.

### <a id="k12"></a>K12: Specification export with checksum and code-file refusal, and the canary

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K10](#k10) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/export/__init__.py`
- `src/hscaffold/module/qa/runner/export/export.py`
- `src/hscaffold/module/qa/runner/canary/__init__.py`
- `src/hscaffold/module/qa/runner/canary/canary.py`

**Done when:** `uv run pytest tests/e2e/qa/runner/export tests/e2e/qa/runner/canary -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.

**Brief:**

Implement `SpecExport`: the read-only export of the specification folder, checked by checksum, which refuses a source-code file or a symbolic link. Implement `Canary`: the token planted in the code and searched for in every output. Make the tests of K04 pass (`tests/e2e/qa/runner/export/`, `tests/e2e/qa/runner/canary/`).

Specifications:
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- UC-F8-03 steps 3, 4 and 9 and error flows 1 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md).

Requirements:
- **Never log or quote a file's content or the canary token**: log only paths, counts and the reason.
- Each refusal logs at ERROR, then raises `SEQaRunnerIsolationAborted` with its reason and path.
- The checksum must give the same value on Windows, macOS and Linux: POSIX relative paths, bytes hashed as they are.
- `remove` must succeed on a read-only tree: make it writable first.
- Follow AGENT.md: one class per file, banners, docstrings, `encoding="utf-8"`, no `print`.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.export.export`: `class SpecExport`.
   - `__init__(self, code_extensions: Sequence[str], logger: Optional[Logger] = None) -> None`. The suffixes (such as `".py"`) are compared lower-cased.
   - `checksum(self, folder: Path) -> str` returns 64 lower-case hex characters: the SHA-256 of the UTF-8 text made of one line `f"{sha256 hex of the file's bytes}  {path relative to folder, POSIX}\n"` per file, sorted by relative path. The same files give the same checksum on every system; any changed byte or name gives another.
   - `build(self, source: Path, target: Path) -> str` checks every file below `source` first, and copies nothing when one is refused.
     - For the first file, in sorted order, whose suffix is in `code_extensions` or that is a symbolic link, it raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CODE_FILE, path=<relative POSIX path>)`. The message names the path and never the content.
     - Otherwise it copies the files to `target`, which it creates and which must not exist yet, makes every copied file read-only (mode 0o444) and every folder 0o555, and returns `checksum(target)`.
   - `verify(self, folder: Path, expected: str) -> None` raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CHECKSUM_MISMATCH)` when `checksum(folder) != expected`.
   - `remove(self, folder: Path) -> None` makes the export writable again and deletes it, and does nothing when it is missing.

2. `hscaffold.module.qa.runner.canary.canary`: `class Canary`.
   - `FILE_NAME: ClassVar[str] = ".hscaffold-canary"`, `PREFIX: ClassVar[str] = "hscaffold-canary-"`
   - `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `token: Optional[str]`, `None` until planted.
   - `plant(self, code: Path) -> str` writes `code / FILE_NAME` holding a new token `PREFIX + uuid4().hex`, stores it in `token` and returns it.
   - `scan(self, folders: Sequence[Path]) -> List[Path]` returns every file below the folders (recursively) whose bytes contain the token, sorted. It returns `[]` when no token is planted, when a folder is missing, or when nothing holds the token.
   - `remove(self, code: Path) -> None` deletes `code / FILE_NAME`, and does nothing when it is missing.

3. Errors: `SEQaRunnerIsolationAborted` from `hscaffold.module.qa.runner.exception`, with attributes `reason: IncidentReason`, `path: Optional[str]`, `cause` and `action`. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums`: `CANARY_FOUND = "canary-found"`, `CHECKSUM_MISMATCH = "checksum-mismatch"`, `CODE_FILE = "code-file"`.

### <a id="k13"></a>K13: Egress allowlist and the egress proxy with its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K10](#k10) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/egress/__init__.py`
- `src/hscaffold/module/qa/runner/egress/allowlist/__init__.py`
- `src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py`
- `src/hscaffold/module/qa/runner/egress/proxy/__init__.py`
- `src/hscaffold/module/qa/runner/egress/proxy/proxy.py`
- `src/hscaffold/module/qa/runner/egress/proxy/factory/__init__.py`
- `src/hscaffold/module/qa/runner/egress/proxy/factory/factory.py`

**Done when:** `uv run pytest tests/e2e/qa/runner/egress -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/egress` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.

**Brief:**

Implement the egress control of the runner, and make the tests of K05 pass (`tests/e2e/qa/runner/egress/`). The pieces:
- `EgressAllowlist` reads `module/qa/runner/image/egress-allowlist.txt`, or a given file, plus the extra hosts the run adds.
- `EgressProxy` is an `AsyncRunnable` (D36): an asyncio HTTP proxy that serves CONNECT and absolute-form requests. It relays listed hosts, refuses the others with 403, and logs each refusal at WARNING.
- `EgressProxyFactory` builds it. A runnable is built only in `factory/` (rule `runnable-factory`).

Specifications:
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md): the egress allowlist, and the example 'one allowed host reachable, a non-allowed host refused';
- UC-F8-03 error flow 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md): the proxy refuses and the attempt is logged.

Requirements:
- Standard library only (`asyncio`); no new dependency.
- `initialize` leaves the proxy already serving; `close` is safe at any point and cancels the relay tasks (no task leak, no warnings at the end of `asyncio.run`).
- A refused host is never resolved or contacted.
- Follow AGENT.md 'Lifecycle and factories', 'Logging' (the logger stored by each class itself and never passed by `src/`) and the banners, with async methods after the sync ones.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.egress.allowlist.allowlist`: `class EgressAllowlist`.
   - `DEFAULT: ClassVar[Tuple[str, ...]] = ("image", "egress-allowlist.txt")`, relative to the folder `hscaffold/module/qa/runner/`. `DEFAULT_PORT: ClassVar[int] = 443`.
   - `__init__(self, path: Optional[Path] = None, extra: Sequence[str] = (), logger: Optional[Logger] = None) -> None`. When `path` is None, the shipped file is read. The `extra` entries come after the file's.
   - `hosts(self) -> List[str]` returns the file's entries then `extra`, lower-cased, in order, without duplicates. There is one entry per non-blank line, `#` starts a comment, and an entry is `host` or `host:port`. It raises `SEQaRunnerAllowlistUnreadable` when the file is missing or unreadable, or when an entry holds white space, `://`, `/`, or a port outside 1 to 65535.
   - `allows(self, host: str, port: int) -> bool` is True when `host:port` or the bare `host` is listed, ignoring case. It raises as `hosts` does.

2. `hscaffold.module.qa.runner.egress.proxy.proxy`: `class EgressProxy(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.
   - `REFUSED_STATUS: ClassVar[int] = 403`, `ESTABLISHED_STATUS: ClassVar[int] = 200`, `UNREACHABLE_STATUS: ClassVar[int] = 502`
   - `__init__(self, allowlist: EgressAllowlist, host: str = "127.0.0.1", port: int = 0, logger: Optional[Logger] = None) -> None`. Attributes: `port: int` (the bound port after `initialize`), `allowed: List[str]` and `refused: List[str]` (each `host:port` tried, in order).
   - `@property address -> str` returns `f"http://{host}:{port}"`.
   - `async initialize()` listens (port 0 picks a free port) and is already serving when it returns. It raises `SEQaRunnerEgressFailed` when it cannot listen.
   - `async run()` serves until `close()`.
   - `async close()` stops listening and drops the open tunnels. It is safe before `initialize` or after a failed one.
   - Protocol: it reads one request head.
     - `CONNECT host:port HTTP/1.1` for a listed host: connects to the origin, answers `HTTP/1.1 200 Connection established\r\n\r\n` and relays both ways. If the origin is unreachable, it answers `HTTP/1.1 502 Bad Gateway\r\n\r\n`.
     - `CONNECT` for a host that is not listed: answers `HTTP/1.1 403 Forbidden\r\n\r\n`, logs at WARNING `Refused egress to %s.` with `host:port`, appends to `refused`, and never opens a connection.
     - An absolute-form request (`GET http://host[:port]/path HTTP/1.1`, port 80 by default) is decided the same way and, when listed, forwarded to the origin with its answer relayed.

3. `hscaffold.module.qa.runner.egress.proxy.factory.factory`: `class EgressProxyFactory(RunnableFactory[EgressProxy])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.
   - `__init__(self, allowlist: EgressAllowlist, host: str = "127.0.0.1", port: int = 0, logger: Optional[Logger] = None) -> None`
   - `create(self) -> EgressProxy`, which never passes a logger.

4. Errors from `hscaffold.module.qa.runner.exception`: `SEQaRunnerAllowlistUnreadable` and `SEQaRunnerEgressFailed`, each with `.cause` and `.action`.

5. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `__init__(self) -> None`, `start(self) -> None`, `stop(self) -> None` and the attribute `port: int`. It serves on 127.0.0.1 in a thread and answers `HTTP/1.1 200 OK` to any request.

### <a id="k14"></a>K14: Container runtime lookup and the ephemeral non-root runner container with its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K10](#k10) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/container/__init__.py`
- `src/hscaffold/module/qa/runner/container/container.py`
- `src/hscaffold/module/qa/runner/container/runtime/__init__.py`
- `src/hscaffold/module/qa/runner/container/runtime/runtime.py`
- `src/hscaffold/module/qa/runner/container/factory/__init__.py`
- `src/hscaffold/module/qa/runner/container/factory/factory.py`
- `src/hscaffold/module/qa/runner/container/network/__init__.py`
- `src/hscaffold/module/qa/runner/container/network/factory/__init__.py`
- `src/hscaffold/module/qa/runner/container/network/factory/factory.py`
- `src/hscaffold/module/qa/runner/container/network/network.py`

**Done when:** `uv run pytest tests/e2e/qa/runner/container -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/container` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.

**Brief:**

Implement the pieces below, and make the tests of K06 pass (`tests/e2e/qa/runner/container/`, with the stand-in `tests/e2e/qa/runner/stand_in_runtime.py`):
- `ContainerRuntime` finds Docker or Podman, and names the runtime to install when none is found.
- `RunnerContainer` is the one `AsyncRunnable` of a run that starts a process (rule `process-runnable`). Its container is ephemeral (`--rm`) and non-root, has a read-only root, all capabilities dropped and no new privileges. It sits on the internal network named in the settings, reaches out through the egress proxy only, mounts the specification export and the deny rules read-only, and gets no credential variable.
- `RunnerContainerFactory` builds it.

Specifications:
- UC-F8-03 step 4, error flow 2 and the 'Isolation first' note (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-04, which forbids credentials for the code repository or the registry (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).

Requirements:
- **Never log an environment value**: only variable names and counts.
- Use `asyncio.create_subprocess_exec` with an argument list, never a shell.
- `close` kills a running child and is safe at any point.
- Do not add host-specific code; `shutil.which` handles Windows suffixes.
- Follow AGENT.md 'Lifecycle and factories' and 'Logging'.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

Settings used: `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) has the fields `runtimes: List[str]`, `image: str`, `user: str` (non-root `uid:gid`), `network: str`, `code_extensions: List[str]`, `credential_variables: List[str]`, `deny_rules: List[str]`, `refused_host: str` and `probe_timeout_s: float = 5.0`, with kebab-case keys. `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`) gives the shipped settings: `runtimes` is `[docker, podman]`, `user` is `65534:65534`, `network` is `hscaffold-qa`, and `GITHUB_TOKEN` and `GH_TOKEN` are among the `credential_variables`.

1. `hscaffold.module.qa.runner.container.runtime.runtime`: `class ContainerRuntime`.
   - `__init__(self, settings: RunnerSettings, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`. `search_path` is a `PATH`-like string; when None, the process's `PATH` is used.
   - `find(self) -> List[str]` returns `[absolute path]` of the first of `settings.runtimes` that `shutil.which(name, path=search_path)` finds. It raises `SEQaRunnerRuntimeMissing` (`hscaffold.module.qa.runner.exception`) when none is found; its `cause` names every runtime of `settings.runtimes`, and its `action` names the first one, to be installed.

2. `hscaffold.module.qa.runner.container.container`: `class RunnerContainer(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.
   - `SPEC_MOUNT: ClassVar[str] = "/spec"`, `RULES_MOUNT: ClassVar[str] = "/rules"`, `OUTPUT_MOUNT: ClassVar[str] = "/out"`, `LOG_FILE: ClassVar[str] = "runner.log"`
   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`. When `image` is None, `settings.image` is used. Attribute `exit_code: Optional[int]`, None until run.
   - `command_line(self) -> List[str]` returns exactly `[*runtime, "run", "--rm", "--user", settings.user, "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--network", settings.network, "--env", f"HTTP_PROXY={proxy}", "--env", f"HTTPS_PROXY={proxy}", "--volume", f"{spec}:/spec:ro", "--volume", f"{rules}:/rules:ro", "--volume", f"{output}:/out", image, *command]`. It never holds a credential variable or the home folder.
   - `async initialize()` creates `output` when it is missing.
   - `async run()` starts `command_line()` with `asyncio.create_subprocess_exec`. The child's environment is the process's environment without any name of `settings.credential_variables`, and its stdout and stderr go to `output / LOG_FILE`. It waits and stores `exit_code`. A non-zero exit is no error.
   - `async close()` kills the process if it still runs, and is safe before `initialize`.

3. `hscaffold.module.qa.runner.container.factory.factory`: `class RunnerContainerFactory(RunnableFactory[RunnerContainer])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.
   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`
   - `create(self) -> RunnerContainer`, which never passes a logger.

4. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, run as `[sys.executable, <path>, "run", ...]`:
   - It finds the output folder from the `--volume <source>:/out` argument.
   - It writes `<source>/arguments.json`: the JSON list of its arguments after the script path, starting with `run`.
   - It writes `<source>/environment.json`: the sorted JSON list of the names in its environment.
   - When `HSCAFFOLD_STAND_IN_COPY` names a file, it copies that file into `<source>/`.
   - It exits with the integer in `HSCAFFOLD_STAND_IN_EXIT`, 0 by default.
   - It has no class and uses only the standard library, under an `if __name__ == "__main__":` guard.

### <a id="k15"></a>K15: The isolated run: IsolatedRun, its factory and the isolation incident file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/run/run.py`
- `src/hscaffold/module/qa/runner/run/incident/__init__.py`
- `src/hscaffold/module/qa/runner/run/incident/incident.py`
- `src/hscaffold/module/qa/runner/run/factory/__init__.py`
- `src/hscaffold/module/qa/runner/run/factory/factory.py`

**Done when:** `uv run pytest tests/e2e/qa/runner -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.

**Brief:**

Implement the following, and make the tests of K07 pass (`tests/e2e/qa/runner/run/test_isolation.py`, `test_identity.py`, `test_degraded.py`, `test_runtime.py`):
- `IsolatedRun`, the AsyncRunnable of one run of the fleet. It ties together the run key and the ledger (K11), the export and the canary (K12), the egress proxy (K13) and the runner container (K14).
- `IsolatedRunFactory`, which builds it.
- `IsolationIncident`, which writes `ISOLATION_INCIDENT.md`.

Specifications:
- UC-F8-03 main flow 2 to 4 and 9, alternative flows 1, 2 and 4, error flows 1, 2 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);
- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): this ticket runs the given command in the runner and records the run. Script results, verdicts and filing belong to T8.05 and T8.06.

Requirements:
- Restoring the test environment and checking that it answers (`aborted-env`) are not delivered here.
- Cost limits wait for Q11.
- `close` must leave no canary in the code and no export, even after a failure.
- The incident file names the file, never its content or the token.
- Build `EgressProxy` and `RunnerContainer` only through their factories, and never pass a logger.
- Follow AGENT.md 'Lifecycle and factories', 'Logging' and 'Messages'.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.run.run`: `class IsolatedRun(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.
   - `SPEC_FOLDER: ClassVar[str] = "spec"`, `RULES_FOLDER: ClassVar[str] = "rules"`, `OUTPUT_FOLDER: ClassVar[str] = "output"`, `RULES_FILE: ClassVar[str] = "deny-rules.json"`
   - `__init__(self, run_input: RunInput, specs: Path, code: Path, runs: Path, target: str, settings: RunnerSettings, runtime: Optional[Sequence[str]] = None, contract: Optional[str] = None, command: Sequence[str] = (), allowlist: Optional[Path] = None, force: bool = False, logger: Optional[Logger] = None) -> None`
     - `target` is the product's public address, an HTTP(S) URL. Its `host:port` (port 80 or 443 by scheme when absent) is added to the allowlist.
     - `contract` is the URL of the product's test-environment contract. When it is None, the run is degraded.
     - `runtime` is the runtime command prefix. When it is None, `ContainerRuntime(settings).find()` is used.
   - Results: `record: Optional[RunRecord]` (the finished record, or the stored one on a duplicate) and `duplicate: bool` (True when nothing was started because the run key is running, or completed without `force`).
   - `async initialize()` does, in order:
     1. `key = RunKey().compute(run_input)`. If `RunLedger(runs).latest(key)` is `running`, or `completed` without `force`, then `duplicate = True`, `record` is that record, and nothing else happens.
     2. The runtime is found. `SEQaRunnerRuntimeMissing` stops the run here, before any file is written.
     3. `RunLedger(runs).claim(run_input, degraded=contract is None, force=force)`. `None` means a duplicate, as in step 1.
     4. `SpecExport(settings.code_extensions).build(specs, <run folder>/spec)`, then `.verify(<run folder>/spec, run_input.spec_checksum)`.
     5. `Canary().plant(code)`.
     6. It writes `<run folder>/rules/deny-rules.json` as `{"deny-rules": settings.deny_rules}`.
     7. It starts an `EgressProxy` from `EgressProxyFactory(EgressAllowlist(allowlist, extra=[<target host:port>])).create()`.
   - `async run()` does nothing on a duplicate. Otherwise it runs `RunnerContainerFactory(runtime, settings, spec, rules, output, proxy.address, command).create().execute()`, then `Canary.scan([<run folder>])`. A hit aborts as below with `IncidentReason.CANARY_FOUND`. Otherwise it writes the record as `completed`.
   - Abort on isolation (export refused, checksum mismatch, canary found):
     - it writes `run.json` with `status` `aborted-isolation`, its `reason`, and `incident_file` set to the relative path of the offending file;
     - it writes `<run folder>/ISOLATION_INCIDENT.md` through `IsolationIncident`;
     - it raises `SEQaRunnerIsolationAborted` (with `reason` and `path`).
     - No container is started for an export refusal or a checksum mismatch, and nothing is filed.
   - `async close()` stops the proxy and removes the canary from `code` and the export from the run folder. It keeps `run.json`, `output/`, `rules/` and the incident file, and is safe after a failed `initialize`.

2. `hscaffold.module.qa.runner.run.incident.incident`: `class IsolationIncident`.
   - `FILE_NAME: ClassVar[str] = "ISOLATION_INCIDENT.md"`
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path` writes `folder / FILE_NAME`, naming the reason's value and the file's relative path, never the file's content or the canary token.

3. `hscaffold.module.qa.runner.run.factory.factory`: `class IsolatedRunFactory(RunnableFactory[IsolatedRun])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`. Its `__init__` takes the same parameters as `IsolatedRun`, and `create(self) -> IsolatedRun` never passes a logger.

4. Building blocks the run uses, with the names the tests rely on:
   - `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`): `release`, `build`, `spec_checksum` (64 hex), `fleet_version`, `seed`.
   - `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`): `run_id`, `run_key`, `run_input`, `attempt`, `status`, `degraded`, `reason`, `incident_file`.
   - `RunStatus` and `IncidentReason` (`hscaffold.model.module.qa.runner.enums`).
   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) and `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`).
   - `RunKey().compute(run_input)` (`hscaffold.module.qa.runner.run.key.key`).
   - `RunLedger(runs)` (`hscaffold.module.qa.runner.run.ledger.ledger`), with `RECORD_FILE = "run.json"`, a folder per `run_id`, and `latest(run_key)`.
   - `SpecExport(code_extensions).checksum(folder)` (`hscaffold.module.qa.runner.export.export`).
   - `Canary` (`hscaffold.module.qa.runner.canary.canary`), with `FILE_NAME = ".hscaffold-canary"` and `PREFIX = "hscaffold-canary-"`.
   - `SEQaRunnerIsolationAborted` (`reason`, `path`) and `SEQaRunnerRuntimeMissing` (`cause`, `action`), from `hscaffold.module.qa.runner.exception`.
   - `RunVerdict` (`hscaffold.model.module.qa.verdict.verdict`) refuses `degraded=True` with `release_status` `pass` (`SERunVerdictDegradedPass`).

5. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, used as `runtime=[sys.executable, <path>]`: it writes `arguments.json` (its arguments starting with `run`) and `environment.json` (its environment's names) into the `/out` mount source, copies the file named by `HSCAFFOLD_STAND_IN_COPY` into it, and exits with `HSCAFFOLD_STAND_IN_EXIT` (0 by default).

### <a id="k16"></a>K16: The QA doctor module: allowed host reachable, other host refused, canary in no output

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K12](#k12), [K13](#k13), [K14](#k14) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/runner/doctor/__init__.py`
- `src/hscaffold/module/qa/runner/doctor/doctor.py`

**Done when:** `uv run pytest tests/e2e/qa/runner/doctor -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/doctor` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.

**Brief:**

Implement `QaDoctor`, the module behind `hscaffold qa doctor`, and make `tests/e2e/qa/runner/doctor/test_doctor.py` (K08) pass. It runs three checks:
- through a fresh egress proxy, the first allowlisted host is reachable;
- the settings' refused host gets 403 and is logged;
- a canary planted in the project is found in no file of the specification export, which is also checked for source-code files.

It also reports whether a container runtime is installed, without failing on it.

Specifications:
- the roadmap row of T8.04 (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21);
- UC-F8-03 preconditions (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).

Requirements:
- Print only through `TerminalConsole.line`, the way the lifecycle doctor does (`src/hscaffold/module/lifecycle/doctor/doctor.py`); never `print`.
- Build the proxy only through `EgressProxyFactory`, and close it and remove the canary and the temporary export whatever happens.
- No Typer here: commands live in `command/`.
- Follow AGENT.md 'Logging', 'Messages' and the banners, with async methods after the sync ones.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.
   - `SPECS: ClassVar[Tuple[str, ...]] = ("docs", "specs")`, the specification folder relative to the project.
   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`
     - When `settings` is None, `RunnerSettingsSection().read()` is used.
     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.
     - `search_path` is handed to `ContainerRuntime`.
   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:
     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.
     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.
     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.
        - No hit: `DONE`.
        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.
        - No specification folder: `FAILED`, naming it.
        - The canary and the temporary export are removed whatever happens.
     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.
   - Every probe waits at most `settings.probe_timeout_s`.
   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.

2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.
   - `NAME: ClassVar[str] = "doctor"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `callback(self) -> Callable[..., None]` returns `self.doctor`.
   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option("--allowlist", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.

3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.
   - `NAME: ClassVar[str] = "qa"`, plus `HELP: ClassVar[str]`.
   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.
   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.
   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.

4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.

5. Building blocks used:
   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);
   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);
   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);
   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;
   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = ".hscaffold-canary"`);
   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);
   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);
   - the errors of `hscaffold.module.qa.runner.exception`.

6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.

### <a id="k17"></a>K17: The hscaffold qa group and its doctor command, registered in the root command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K16](#k16) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/qa/__init__.py`
- `src/hscaffold/command/qa/qa.py`
- `src/hscaffold/command/qa/doctor.py`
- `src/hscaffold/command/hscaffold.py`
- `tests/core/exception/test_catalog.py`

**Done when:** `uv run pytest tests/command/qa tests/e2e/qa/runner -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` report nothing. `uv run hscaffold qa --help` lists `doctor`.

**Brief:**

Create the command classes of `hscaffold qa doctor` (command name proposed in the roadmap row of T8.04, docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21, and in UC-F8-03 'Commands and configuration', docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md). Make `tests/command/qa/test_doctor.py` and `tests/command/qa/test_qa.py` (K08) pass.

What to write:
- `QaDoctorCommand` in `command/qa/doctor.py`, on `LifecycleCommand`, modelled on `src/hscaffold/command/lifecycle/doctor.py`.
- `QaCommand` in `command/qa/qa.py`, the `qa` group, modelled on `src/hscaffold/command/board/board.py`.
- Register `QaCommand()` in `HscaffoldCommand.application()` of `src/hscaffold/command/hscaffold.py`, after `BoardCommand`, and add the qa group to its `Returns:` docstring.

Rules (AGENT.md's top section):
- Typer only in `command/`;
- a command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls a module;
- nothing reads `sys.argv`.

Other tickets: T8.02 (planned in parallel) will add its `personas` sub-command to this `qa` group. `src/hscaffold/command/hscaffold.py` is held by T7.01, so this ticket starts only once T7.01 has merged (TKT-16); change nothing else in that file.

Interface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.

1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.
   - `SPECS: ClassVar[Tuple[str, ...]] = ("docs", "specs")`, the specification folder relative to the project.
   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`
     - When `settings` is None, `RunnerSettingsSection().read()` is used.
     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.
     - `search_path` is handed to `ContainerRuntime`.
   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:
     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.
     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.
     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.
        - No hit: `DONE`.
        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.
        - No specification folder: `FAILED`, naming it.
        - The canary and the temporary export are removed whatever happens.
     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.
   - Every probe waits at most `settings.probe_timeout_s`.
   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.

2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.
   - `NAME: ClassVar[str] = "doctor"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.
   - `__init__(self, logger: Optional[Logger] = None) -> None`
   - `callback(self) -> Callable[..., None]` returns `self.doctor`.
   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option("--allowlist", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.

3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.
   - `NAME: ClassVar[str] = "qa"`, plus `HELP: ClassVar[str]`.
   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.
   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.
   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.

4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.

5. Building blocks used:
   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);
   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);
   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);
   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;
   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = ".hscaffold-canary"`);
   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);
   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);
   - the errors of `hscaffold.module.qa.runner.exception`.

6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.

### <a id="k18"></a>K18: READMEs of the QA module and of the QA models: the isolated runner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K09](#k09), [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/README.md`
- `src/hscaffold/module/qa/.graphify/`
- `src/hscaffold/model/module/qa/README.md`
- `src/hscaffold/model/module/qa/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` print nothing.

**Brief:**

Update the READMEs of `src/hscaffold/module/qa/` and `src/hscaffold/model/module/qa/` for the isolated runner (TKT-29, AGENT.md 'READMEs', the `readme` skill in `.claude/skills/readme/`).

In `module/qa/README.md`:
- Update the status badge and the status note: contracts and the isolated runner are built, and the `qa doctor` command exists.
- Update the T8.04 row of the ticket table.
- Add prose on how a run works:
  - the run key and the ledger, so that one event delivered twice gives one run;
  - the read-only export and its checksum, and the refusal of a code file;
  - the canary;
  - the egress allowlist and proxy;
  - the ephemeral non-root container and its arguments;
  - degraded mode without a test-environment contract;
  - `ISOLATION_INCIDENT.md`;
  - `hscaffold qa doctor`.
- Add a Mermaid diagram of the run (it can follow the flowchart of UC-F8-03).
- Update the structure tree with `runner/` and its sub-folders, including `image/Dockerfile` and `image/egress-allowlist.txt`.
- Update the related documentation.

In `model/module/qa/README.md`, describe `RunInput`, `RunRecord`, `RunnerSettings` and the enums `IncidentReason` and `RunStatus`, with their keys.

Redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Link, as relative paths:
- UC-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);
- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);
- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);
- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);
- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).

State only what the code and the specifications say, in plain British English, without em dashes. Do not touch the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/README.md`): the integration redraws them.

### <a id="k19"></a>K19: READMEs of the command line and of conf/: the qa group and the qa-runner section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K10](#k10), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update two READMEs (TKT-29, AGENT.md 'READMEs', the `readme` skill):
- `src/hscaffold/command/README.md`: add the `qa` group and its `doctor` sub-command with its `--allowlist` option and exit codes to the command table, the prose and the structure tree (`command/qa/qa.py`, `command/qa/doctor.py`), and link UC-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) and BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).
- `src/hscaffold/conf/README.md`: add the `qa-runner` section of `app.yaml` to its table of sections, with what each key holds and the class that reads it (`RunnerSettingsSection` in `module/qa/runner/settings/settings.py`). Link BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) and BR-F8-04.

Redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dashes, nothing the code and the specifications do not say.

`src/hscaffold/command/README.md` is held by T3.37 and T7.01: this ticket starts only once they have merged (TKT-16), and this task then starts from their version.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the runner models: enums, RunInput, RunRecord, RunnerSettings",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/runner/test_enums.py",
      "tests/model/module/qa/runner/run/input/test_input.py",
      "tests/model/module/qa/runner/run/record/test_record.py",
      "tests/model/module/qa/runner/settings/test_settings.py"
    ],
    "brief": "Write the tests of the new models of the isolated runner, before the code (TKT-4). The models follow AGENT.md 'Pydantic models' and the six model tests of 'Tests' (D21: docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md).\n\nWhat the models carry, from the specifications:\n- RunInput: the inputs whose hash is the run key (the release, the build, the checksum of the specification export, the fleet version and the seed). See UC-F8-03 main flow step 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) and BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).\n- RunRecord: what one run leaves behind, including its `aborted-isolation` status and its degraded flag. See E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) and BR-F8-04.\n- RunnerSettings: the `qa-runner` section of `src/hscaffold/conf/app.yaml`. It holds the runtimes, the image, the non-root user, the network, the source-code extensions refused by BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), the credential variables never handed to the runner, the AI tool deny rules, the host the doctor expects to be refused, and the probe timeout.\n\nTests to write:\n- Each model gets one `Test<Model>` class with test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, asserting the exact `SE...` exception of each field), test_rejects_unknown_keys and test_round_trip (`model_dump(by_alias=True)` then `model_validate`).\n- For RunRecord, also test each rule of `check_record`: the run-id/run-key/release/attempt mismatch, aborted-isolation without a reason, and a reason on another status.\n- For RunnerSettings, test that uid 0 (`0:0`) is refused.\n- `test_enums.py` holds one `TestEnums` class, which checks the values of IncidentReason and RunStatus.\n\nTest-file rules: one `Test<Subject>` class per file, no `__init__.py`, sentence-like test names, no `unittest.mock`, and kebab-case keys in the data dicts.\n\nThe models do not exist yet, so the tests fail on import until K09 lands.\n\nInterface (the tests and the code meet on it): All modules start with `from __future__ import annotations`. Base: `QaModel` of `hscaffold.model.module.qa.model`: frozen, extra keys refused, kebab-case keys, snake_case fields, patterns `NAME_PATTERN = r\"^\\S+$\"` and `SLUG_PATTERN`. Root `SEInvalidModelException` of `hscaffold.core.exception`. Every exception takes `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\n1. `hscaffold.model.module.qa.runner.enums`\n   - `@unique class IncidentReason(StrEnum)`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.\n   - `@unique class RunStatus(StrEnum)`: `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n\n2. `hscaffold.model.module.qa.runner.run.input.input`: `class RunInput(QaModel)`, the inputs whose hash is the run key. Keys: `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n   - `CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"`\n   - `release: str`, `build: str`, `fleet_version: str`, `seed: str`: required, stripped, no white space (`NAME_PATTERN`).\n   - `spec_checksum: str`: required, matches `CHECKSUM_PATTERN`.\n   - Validators are `validate_<field>` with `mode=\"before\"`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.input.exception` (file `run_input_exceptions.py`, re-exported by a sorted `__all__`): `SEInvalidRunInputException(SEInvalidModelException)`, then `SERunInputInvalidBuild`, `SERunInputInvalidFleetVersion`, `SERunInputInvalidRelease`, `SERunInputInvalidSeed`, `SERunInputInvalidSpecChecksum`, each a subclass of `SEInvalidRunInputException`. Each is raised for a non-string, empty, spaced or (for the checksum) non-matching value of its field.\n\n3. `hscaffold.model.module.qa.runner.run.record.record`: `class RunRecord(QaModel)`, the content of `run.json`. Keys: `run-id`, `run-key`, `run-input`, `attempt`, `status`, `degraded`, `reason`, `incident-file`.\n   - `RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"`, `ATTEMPT_MIN: ClassVar[int] = 1`\n   - `run_id: str`: matches `VerdictModel.RUN_ID_PATTERN` of `hscaffold.model.module.qa.verdict.model`, i.e. `<release>-<run-key>-a<attempt>`. Raises `SERunRecordInvalidRunId`.\n   - `run_key: str`: matches `RUN_KEY_PATTERN`. Raises `SERunRecordInvalidRunKey`.\n   - `run_input: RunInput`: a `RunInput` or a mapping. Raises `SERunRecordInvalidRunInput`.\n   - `attempt: int`: at least `ATTEMPT_MIN`, bool refused. Raises `SERunRecordInvalidAttempt`.\n   - `status: RunStatus`. Raises `SERunRecordInvalidStatus`.\n   - `degraded: bool`: bool only. Raises `SERunRecordInvalidDegraded`.\n   - `reason: Optional[IncidentReason] = None`. Raises `SERunRecordInvalidReason`.\n   - `incident_file: Optional[str] = None`: the relative POSIX path of the file an incident names, stripped and non-empty. Raises `SERunRecordInvalidIncidentFile`.\n   - `@model_validator(mode=\"after\") def check_record(self) -> RunRecord` raises:\n     - `SERunRecordRunIdMismatch` when the release, key or attempt read from `run_id` differ from `run_input.release`, `run_key` or `attempt`;\n     - `SERunRecordNoReason` when `status` is `aborted-isolation` and `reason` is None;\n     - `SERunRecordInvalidReason` when `reason` is set and `status` is not `aborted-isolation`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.record.exception` (file `run_record_exceptions.py`): `SEInvalidRunRecordException(SEInvalidModelException)` first, then sorted: `SERunRecordInvalidAttempt`, `SERunRecordInvalidDegraded`, `SERunRecordInvalidIncidentFile`, `SERunRecordInvalidReason`, `SERunRecordInvalidRunId`, `SERunRecordInvalidRunInput`, `SERunRecordInvalidRunKey`, `SERunRecordInvalidStatus`, `SERunRecordNoReason`, `SERunRecordRunIdMismatch`.\n\n4. `hscaffold.model.module.qa.runner.settings.settings`: `class RunnerSettings(QaModel)`, the `qa-runner` section of `src/hscaffold/conf/app.yaml`. Keys: `runtimes`, `image`, `user`, `network`, `code-extensions`, `credential-variables`, `deny-rules`, `refused-host`, `probe-timeout-s`.\n   - `USER_PATTERN: ClassVar[str] = r\"^[1-9][0-9]*:[1-9][0-9]*$\"`, `EXTENSION_PATTERN: ClassVar[str] = r\"^\\.[a-z0-9]+$\"`, `VARIABLE_PATTERN: ClassVar[str] = r\"^[A-Z_][A-Z0-9_]*$\"`, `PROBE_TIMEOUT_S_MIN: ClassVar[float] = 0.1`, `PROBE_TIMEOUT_S_MAX: ClassVar[float] = 60.0`\n   - `runtimes: List[str]`: at least one name, no white space. Raises `SERunnerSettingsInvalidRuntimes`.\n   - `image: str`: `NAME_PATTERN`. Raises `SERunnerSettingsInvalidImage`.\n   - `user: str`: `USER_PATTERN`, a non-root uid:gid. Raises `SERunnerSettingsInvalidUser`.\n   - `network: str`: `SLUG_PATTERN`. Raises `SERunnerSettingsInvalidNetwork`.\n   - `code_extensions: List[str]`: at least one, each matching `EXTENSION_PATTERN`. Raises `SERunnerSettingsInvalidCodeExtensions`.\n   - `credential_variables: List[str]`: at least one, each matching `VARIABLE_PATTERN`. Raises `SERunnerSettingsInvalidCredentialVariables`.\n   - `deny_rules: List[str]`: at least one non-empty string. Raises `SERunnerSettingsInvalidDenyRules`.\n   - `refused_host: str`: `NAME_PATTERN`, holding neither `://` nor `/`. Raises `SERunnerSettingsInvalidRefusedHost`.\n   - `probe_timeout_s: float = 5.0`: within the bounds, bool refused, None becomes the default. Raises `SERunnerSettingsInvalidProbeTimeout`.\n   - Exceptions in `hscaffold.model.module.qa.runner.settings.exception` (file `runner_settings_exceptions.py`): `SEInvalidRunnerSettingsException(SEInvalidModelException)` first, then the nine above, sorted.",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the four files in place. `uv run pytest tests/model/module/qa/runner --collect-only` fails only on the missing `hscaffold.model.module.qa.runner` modules. Every exception named in the interface is asserted at least once.",
    "interface": "All modules start with `from __future__ import annotations`. Base: `QaModel` of `hscaffold.model.module.qa.model`: frozen, extra keys refused, kebab-case keys, snake_case fields, patterns `NAME_PATTERN = r\"^\\S+$\"` and `SLUG_PATTERN`. Root `SEInvalidModelException` of `hscaffold.core.exception`. Every exception takes `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\n1. `hscaffold.model.module.qa.runner.enums`\n   - `@unique class IncidentReason(StrEnum)`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.\n   - `@unique class RunStatus(StrEnum)`: `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n\n2. `hscaffold.model.module.qa.runner.run.input.input`: `class RunInput(QaModel)`, the inputs whose hash is the run key. Keys: `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n   - `CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"`\n   - `release: str`, `build: str`, `fleet_version: str`, `seed: str`: required, stripped, no white space (`NAME_PATTERN`).\n   - `spec_checksum: str`: required, matches `CHECKSUM_PATTERN`.\n   - Validators are `validate_<field>` with `mode=\"before\"`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.input.exception` (file `run_input_exceptions.py`, re-exported by a sorted `__all__`): `SEInvalidRunInputException(SEInvalidModelException)`, then `SERunInputInvalidBuild`, `SERunInputInvalidFleetVersion`, `SERunInputInvalidRelease`, `SERunInputInvalidSeed`, `SERunInputInvalidSpecChecksum`, each a subclass of `SEInvalidRunInputException`. Each is raised for a non-string, empty, spaced or (for the checksum) non-matching value of its field.\n\n3. `hscaffold.model.module.qa.runner.run.record.record`: `class RunRecord(QaModel)`, the content of `run.json`. Keys: `run-id`, `run-key`, `run-input`, `attempt`, `status`, `degraded`, `reason`, `incident-file`.\n   - `RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"`, `ATTEMPT_MIN: ClassVar[int] = 1`\n   - `run_id: str`: matches `VerdictModel.RUN_ID_PATTERN` of `hscaffold.model.module.qa.verdict.model`, i.e. `<release>-<run-key>-a<attempt>`. Raises `SERunRecordInvalidRunId`.\n   - `run_key: str`: matches `RUN_KEY_PATTERN`. Raises `SERunRecordInvalidRunKey`.\n   - `run_input: RunInput`: a `RunInput` or a mapping. Raises `SERunRecordInvalidRunInput`.\n   - `attempt: int`: at least `ATTEMPT_MIN`, bool refused. Raises `SERunRecordInvalidAttempt`.\n   - `status: RunStatus`. Raises `SERunRecordInvalidStatus`.\n   - `degraded: bool`: bool only. Raises `SERunRecordInvalidDegraded`.\n   - `reason: Optional[IncidentReason] = None`. Raises `SERunRecordInvalidReason`.\n   - `incident_file: Optional[str] = None`: the relative POSIX path of the file an incident names, stripped and non-empty. Raises `SERunRecordInvalidIncidentFile`.\n   - `@model_validator(mode=\"after\") def check_record(self) -> RunRecord` raises:\n     - `SERunRecordRunIdMismatch` when the release, key or attempt read from `run_id` differ from `run_input.release`, `run_key` or `attempt`;\n     - `SERunRecordNoReason` when `status` is `aborted-isolation` and `reason` is None;\n     - `SERunRecordInvalidReason` when `reason` is set and `status` is not `aborted-isolation`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.record.exception` (file `run_record_exceptions.py`): `SEInvalidRunRecordException(SEInvalidModelException)` first, then sorted: `SERunRecordInvalidAttempt`, `SERunRecordInvalidDegraded`, `SERunRecordInvalidIncidentFile`, `SERunRecordInvalidReason`, `SERunRecordInvalidRunId`, `SERunRecordInvalidRunInput`, `SERunRecordInvalidRunKey`, `SERunRecordInvalidStatus`, `SERunRecordNoReason`, `SERunRecordRunIdMismatch`.\n\n4. `hscaffold.model.module.qa.runner.settings.settings`: `class RunnerSettings(QaModel)`, the `qa-runner` section of `src/hscaffold/conf/app.yaml`. Keys: `runtimes`, `image`, `user`, `network`, `code-extensions`, `credential-variables`, `deny-rules`, `refused-host`, `probe-timeout-s`.\n   - `USER_PATTERN: ClassVar[str] = r\"^[1-9][0-9]*:[1-9][0-9]*$\"`, `EXTENSION_PATTERN: ClassVar[str] = r\"^\\.[a-z0-9]+$\"`, `VARIABLE_PATTERN: ClassVar[str] = r\"^[A-Z_][A-Z0-9_]*$\"`, `PROBE_TIMEOUT_S_MIN: ClassVar[float] = 0.1`, `PROBE_TIMEOUT_S_MAX: ClassVar[float] = 60.0`\n   - `runtimes: List[str]`: at least one name, no white space. Raises `SERunnerSettingsInvalidRuntimes`.\n   - `image: str`: `NAME_PATTERN`. Raises `SERunnerSettingsInvalidImage`.\n   - `user: str`: `USER_PATTERN`, a non-root uid:gid. Raises `SERunnerSettingsInvalidUser`.\n   - `network: str`: `SLUG_PATTERN`. Raises `SERunnerSettingsInvalidNetwork`.\n   - `code_extensions: List[str]`: at least one, each matching `EXTENSION_PATTERN`. Raises `SERunnerSettingsInvalidCodeExtensions`.\n   - `credential_variables: List[str]`: at least one, each matching `VARIABLE_PATTERN`. Raises `SERunnerSettingsInvalidCredentialVariables`.\n   - `deny_rules: List[str]`: at least one non-empty string. Raises `SERunnerSettingsInvalidDenyRules`.\n   - `refused_host: str`: `NAME_PATTERN`, holding neither `://` nor `/`. Raises `SERunnerSettingsInvalidRefusedHost`.\n   - `probe_timeout_s: float = 5.0`: within the bounds, bool refused, None becomes the default. Raises `SERunnerSettingsInvalidProbeTimeout`.\n   - Exceptions in `hscaffold.model.module.qa.runner.settings.exception` (file `runner_settings_exceptions.py`): `SEInvalidRunnerSettingsException(SEInvalidModelException)` first, then the nine above, sorted.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the runner errors and the qa-runner settings reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/runner/exception/test_runner_errors.py",
      "tests/e2e/qa/runner/settings/test_settings.py"
    ],
    "brief": "Write, before the code, the tests of two things:\n- the error family of the isolated runner;\n- the reader of the `qa-runner` section of the engine's `conf/app.yaml`, which also checks the shipped section and the files shipped beside the module.\n\nSpecifications:\n- UC-F8-03 error flows 1 and 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md): `aborted-isolation`, and the runtime named when missing.\n- BR-F8-04 'Configurable' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md): the allowlist and the image are configurable, the isolation controls are not.\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n- The roadmap row of T8.04 (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21): the runner image and the allowlist file live beside the module.\n\ntest_runner_errors.py (class TestRunnerErrors):\n- every error is an `SEQaRunnerError`, which is an `SEQaError`, with exit code `ExitCode.FAILURE`;\n- `SEQaRunnerIsolationAborted` keeps `reason` and `path`;\n- the package's `__all__` is sorted and lists the seven names.\n\ntest_settings.py (class TestRunnerSettingsSection):\n- the shipped `RunnerSettingsSection().read()` gives a valid `RunnerSettings`: `runtimes[0] == \"docker\"`, its user is not root, `.py` is in its code extensions and `GITHUB_TOKEN` in its credential variables;\n- an `AppConfigFile(path=<tmp app.yaml>)` without the section, with an invalid section, or pointing at a missing file raises `SEQaRunnerSettingsUnreadable`;\n- `src/hscaffold/module/qa/runner/image/Dockerfile` exists and has a `USER` line that is neither `root` nor `0`;\n- `src/hscaffold/module/qa/runner/image/egress-allowlist.txt` exists and holds only blank or `#` lines.\n\nWrite temporary YAML files with `tmp_path` (`encoding=\"utf-8\"`). Follow AGENT.md 'Tests': no `unittest.mock`, no `__init__.py`, one Test class per file.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.exception` re-exports, in a sorted `__all__`, the family of `src/hscaffold/module/qa/runner/exception/runner_errors.py`, base first:\n   - `SEQaRunnerError(SEQaError)`, with `SEQaError` from `hscaffold.module.qa.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums`).\n   - `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`: the allowlist file is missing, unreadable, or holds an invalid entry.\n   - `SEQaRunnerEgressFailed(SEQaRunnerError)`: the egress proxy cannot listen.\n   - `SEQaRunnerIsolationAborted(SEQaRunnerError)`: `__init__(self, cause: str, action: str, reason: IncidentReason, path: Optional[str] = None) -> None`. It stores `self.reason` and `self.path`; the path is the relative POSIX path of the offending file, never its content. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums` (`CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`).\n   - `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`: a run record cannot be read, written or locked.\n   - `SEQaRunnerRuntimeMissing(SEQaRunnerError)`: no container runtime is found.\n   - `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`: the `qa-runner` section is missing, unreadable or refused.\n   - All but the isolation error take `(cause: str, action: str)`. All expose `.cause` and `.action`.\n\n2. `hscaffold.module.qa.runner.settings.settings`: `class RunnerSettingsSection`.\n   - `SECTION: ClassVar[str] = \"qa-runner\"`\n   - `__init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. `AppConfigFile` comes from `hscaffold.core.config.app.file` (`AppConfigFile(path: Optional[Path] = None)`); `None` means the shipped `conf/app.yaml`.\n   - `read(self) -> RunnerSettings` validates `config.section(SECTION)` with `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`). It raises `SEQaRunnerSettingsUnreadable` (keeping the cause) on `SEAppConfigUnreadable` or `SEAppConfigSectionMissing` (`hscaffold.core.config.app.exception`), on `SEInvalidRunnerSettingsException` (`hscaffold.model.module.qa.runner.settings.exception`), or on `ValidationError`.\n   - `RunnerSettings` fields and keys: `runtimes` (`List[str]`), `image` (`str`), `user` (`str`, non-root `uid:gid`), `network` (`str`), `code_extensions`/`code-extensions` (`List[str]`, such as `.py`), `credential_variables`/`credential-variables` (`List[str]`), `deny_rules`/`deny-rules` (`List[str]`), `refused_host`/`refused-host` (`str`), `probe_timeout_s`/`probe-timeout-s` (`float`, default 5.0).\n\n3. Data: `src/hscaffold/conf/app.yaml` gains a `qa-runner` section with every key written out:\n   - `runtimes: [docker, podman]`\n   - `image: hscaffold-qa-runner:latest`\n   - `user: \"65534:65534\"`\n   - `network: hscaffold-qa`\n   - `code-extensions`: `.py .pyi .js .mjs .cjs .ts .tsx .jsx .vue .java .kt .go .rs .rb .php .c .h .cpp .hpp .cs .swift .scala .sh .ps1 .sql`\n   - `credential-variables`: `GITHUB_TOKEN GH_TOKEN GITLAB_TOKEN CI_JOB_TOKEN BITBUCKET_TOKEN DOCKER_AUTH_CONFIG DOCKER_PASSWORD REGISTRY_PASSWORD GIT_ASKPASS SSH_AUTH_SOCK`\n   - `deny-rules`: `\"**/.git/**\"`, `\"**/.hscaffold-canary\"`, `\"**/.env\"`\n   - `refused-host: example.com`\n   - `probe-timeout-s: 5.0`\n\n4. Files beside the module:\n   - `src/hscaffold/module/qa/runner/image/Dockerfile`: a non-root runner image, whose `USER` line is not `root` or `0`.\n   - `src/hscaffold/module/qa/runner/image/egress-allowlist.txt`: one `host` or `host:port` per line, with `#` comments. It ships with comments only.",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the two files in place. `uv run pytest tests/e2e/qa/runner/exception tests/e2e/qa/runner/settings --collect-only` fails only on the missing `hscaffold.module.qa.runner` modules.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.exception` re-exports, in a sorted `__all__`, the family of `src/hscaffold/module/qa/runner/exception/runner_errors.py`, base first:\n   - `SEQaRunnerError(SEQaError)`, with `SEQaError` from `hscaffold.module.qa.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums`).\n   - `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`: the allowlist file is missing, unreadable, or holds an invalid entry.\n   - `SEQaRunnerEgressFailed(SEQaRunnerError)`: the egress proxy cannot listen.\n   - `SEQaRunnerIsolationAborted(SEQaRunnerError)`: `__init__(self, cause: str, action: str, reason: IncidentReason, path: Optional[str] = None) -> None`. It stores `self.reason` and `self.path`; the path is the relative POSIX path of the offending file, never its content. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums` (`CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`).\n   - `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`: a run record cannot be read, written or locked.\n   - `SEQaRunnerRuntimeMissing(SEQaRunnerError)`: no container runtime is found.\n   - `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`: the `qa-runner` section is missing, unreadable or refused.\n   - All but the isolation error take `(cause: str, action: str)`. All expose `.cause` and `.action`.\n\n2. `hscaffold.module.qa.runner.settings.settings`: `class RunnerSettingsSection`.\n   - `SECTION: ClassVar[str] = \"qa-runner\"`\n   - `__init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. `AppConfigFile` comes from `hscaffold.core.config.app.file` (`AppConfigFile(path: Optional[Path] = None)`); `None` means the shipped `conf/app.yaml`.\n   - `read(self) -> RunnerSettings` validates `config.section(SECTION)` with `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`). It raises `SEQaRunnerSettingsUnreadable` (keeping the cause) on `SEAppConfigUnreadable` or `SEAppConfigSectionMissing` (`hscaffold.core.config.app.exception`), on `SEInvalidRunnerSettingsException` (`hscaffold.model.module.qa.runner.settings.exception`), or on `ValidationError`.\n   - `RunnerSettings` fields and keys: `runtimes` (`List[str]`), `image` (`str`), `user` (`str`, non-root `uid:gid`), `network` (`str`), `code_extensions`/`code-extensions` (`List[str]`, such as `.py`), `credential_variables`/`credential-variables` (`List[str]`), `deny_rules`/`deny-rules` (`List[str]`), `refused_host`/`refused-host` (`str`), `probe_timeout_s`/`probe-timeout-s` (`float`, default 5.0).\n\n3. Data: `src/hscaffold/conf/app.yaml` gains a `qa-runner` section with every key written out:\n   - `runtimes: [docker, podman]`\n   - `image: hscaffold-qa-runner:latest`\n   - `user: \"65534:65534\"`\n   - `network: hscaffold-qa`\n   - `code-extensions`: `.py .pyi .js .mjs .cjs .ts .tsx .jsx .vue .java .kt .go .rs .rb .php .c .h .cpp .hpp .cs .swift .scala .sh .ps1 .sql`\n   - `credential-variables`: `GITHUB_TOKEN GH_TOKEN GITLAB_TOKEN CI_JOB_TOKEN BITBUCKET_TOKEN DOCKER_AUTH_CONFIG DOCKER_PASSWORD REGISTRY_PASSWORD GIT_ASKPASS SSH_AUTH_SOCK`\n   - `deny-rules`: `\"**/.git/**\"`, `\"**/.hscaffold-canary\"`, `\"**/.env\"`\n   - `refused-host: example.com`\n   - `probe-timeout-s: 5.0`\n\n4. Files beside the module:\n   - `src/hscaffold/module/qa/runner/image/Dockerfile`: a non-root runner image, whose `USER` line is not `root` or `0`.\n   - `src/hscaffold/module/qa/runner/image/egress-allowlist.txt`: one `host` or `host:port` per line, with `#` comments. It ships with comments only.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the run key and the run ledger (identity and a second delivery)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/runner/run/key/test_key.py",
      "tests/e2e/qa/runner/run/ledger/test_ledger.py"
    ],
    "brief": "Write, before the code, the tests of run identity:\n- the run key is the hash of the run's inputs, so the same inputs make the same key and a new build makes a new key;\n- the ledger turns a second delivery of one event into no new run, starts an aborted run again, and runs a completed one again only with force.\n\nSpecifications:\n- UC-F8-03 main flow step 2 and alternative flows 1 and 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-04 examples 'same inputs arrive twice: one run' and 'a new build: a new run key' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure).\n\ntest_key.py (class TestRunKey):\n- the key is 12 lower-case hex characters and equals the first 12 characters of the SHA-256 described in the interface (compute the expected value in the test with hashlib and json);\n- the same input always gives the same key;\n- changing any one field (parametrise over the five) changes the key;\n- `run_id` reads `<release>-<key>-a<attempt>`.\n\ntest_ledger.py (class TestRunLedger), on `tmp_path`:\n- the first claim gives attempt 1, `running`, written to `<runs>/<run-id>/run.json`;\n- a second claim while running gives None;\n- after `write` with `completed`, a claim gives None, and with `force=True` it gives attempt 2;\n- after an `aborted-isolation` record, a claim gives the next attempt;\n- `latest` returns the highest attempt;\n- a corrupt run.json raises `SEQaRunnerLedgerUnreadable`;\n- two claims of the same input from two threads give exactly one record.\n\nBuild RunInput with valid values (a 64-hex checksum). Follow AGENT.md 'Tests'.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\nModels used (the tests build them):\n- `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`) has the required string fields `release`, `build`, `spec_checksum` (64 lower-case hex), `fleet_version` and `seed`, with keys `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n- `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`) has `run_id: str` (`<release>-<run-key>-a<attempt>`), `run_key: str` (12 hex), `run_input: RunInput`, `attempt: int` (at least 1), `status: RunStatus`, `degraded: bool`, `reason: Optional[IncidentReason] = None` (required when the status is `aborted-isolation`, refused otherwise) and `incident_file: Optional[str] = None`.\n- `RunStatus` (`hscaffold.model.module.qa.runner.enums`): `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n- `IncidentReason` (same module): `CANARY_FOUND`, `CHECKSUM_MISMATCH`, `CODE_FILE`.\n\n1. `hscaffold.module.qa.runner.run.key.key`: `class RunKey`.\n   - `LENGTH: ClassVar[int] = 12`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `compute(self, run_input: RunInput) -> str` returns the first 12 hexadecimal characters of `hashlib.sha256(json.dumps(run_input.model_dump(mode=\"json\", by_alias=True), sort_keys=True, separators=(\",\", \":\")).encode(\"utf-8\")).hexdigest()`.\n   - `run_id(self, run_input: RunInput, attempt: int) -> str` returns `f\"{run_input.release}-{self.compute(run_input)}-a{attempt}\"`.\n\n2. `hscaffold.module.qa.runner.run.ledger.ledger`: `class RunLedger`, the store of the run records under a runs folder.\n   - `RECORD_FILE: ClassVar[str] = \"run.json\"`, `LOCK_FILE: ClassVar[str] = \".ledger.lock\"`, `LOCK_TIMEOUT_S: ClassVar[float] = 10.0`\n   - `__init__(self, runs: Path, logger: Optional[Logger] = None) -> None`. The folder is created when it is missing.\n   - `folder(self, record: RunRecord) -> Path` returns `runs / record.run_id`.\n   - `latest(self, run_key: str) -> Optional[RunRecord]` returns the record of the highest attempt among the `runs/*/run.json` files whose `run-key` is `run_key`, or `None` when there is none.\n   - `write(self, record: RunRecord) -> Path` writes `folder(record) / \"run.json\"` atomically through `TextFile` of `hscaffold.core.file.text.text` (JSON, kebab-case keys, sorted keys, UTF-8) and returns its path.\n   - `claim(self, run_input: RunInput, degraded: bool, force: bool = False) -> Optional[RunRecord]` takes `FileLock(runs / LOCK_FILE)` (`hscaffold.core.file.lock.lock`, `acquire(LOCK_TIMEOUT_S)`, then `release()`) and reads `latest(key)`:\n     - no record: writes and returns a `running` record at attempt 1;\n     - `running`: returns `None`;\n     - `completed` without `force`: returns `None`;\n     - `completed` with `force`, `aborted-isolation` or `aborted-env`: writes and returns a `running` record at the next attempt.\n     - The new record has `degraded` from the argument, `run_key` from `RunKey().compute`, and `run_id` from `RunKey().run_id`.\n   - It raises `SEQaRunnerLedgerUnreadable` (from `hscaffold.module.qa.runner.exception`) when a `run.json` cannot be read or parsed, when `RunRecord` refuses it, or when the lock times out.",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the two files. `uv run pytest tests/e2e/qa/runner/run/key tests/e2e/qa/runner/run/ledger --collect-only` fails only on the missing runner modules.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\nModels used (the tests build them):\n- `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`) has the required string fields `release`, `build`, `spec_checksum` (64 lower-case hex), `fleet_version` and `seed`, with keys `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n- `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`) has `run_id: str` (`<release>-<run-key>-a<attempt>`), `run_key: str` (12 hex), `run_input: RunInput`, `attempt: int` (at least 1), `status: RunStatus`, `degraded: bool`, `reason: Optional[IncidentReason] = None` (required when the status is `aborted-isolation`, refused otherwise) and `incident_file: Optional[str] = None`.\n- `RunStatus` (`hscaffold.model.module.qa.runner.enums`): `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n- `IncidentReason` (same module): `CANARY_FOUND`, `CHECKSUM_MISMATCH`, `CODE_FILE`.\n\n1. `hscaffold.module.qa.runner.run.key.key`: `class RunKey`.\n   - `LENGTH: ClassVar[int] = 12`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `compute(self, run_input: RunInput) -> str` returns the first 12 hexadecimal characters of `hashlib.sha256(json.dumps(run_input.model_dump(mode=\"json\", by_alias=True), sort_keys=True, separators=(\",\", \":\")).encode(\"utf-8\")).hexdigest()`.\n   - `run_id(self, run_input: RunInput, attempt: int) -> str` returns `f\"{run_input.release}-{self.compute(run_input)}-a{attempt}\"`.\n\n2. `hscaffold.module.qa.runner.run.ledger.ledger`: `class RunLedger`, the store of the run records under a runs folder.\n   - `RECORD_FILE: ClassVar[str] = \"run.json\"`, `LOCK_FILE: ClassVar[str] = \".ledger.lock\"`, `LOCK_TIMEOUT_S: ClassVar[float] = 10.0`\n   - `__init__(self, runs: Path, logger: Optional[Logger] = None) -> None`. The folder is created when it is missing.\n   - `folder(self, record: RunRecord) -> Path` returns `runs / record.run_id`.\n   - `latest(self, run_key: str) -> Optional[RunRecord]` returns the record of the highest attempt among the `runs/*/run.json` files whose `run-key` is `run_key`, or `None` when there is none.\n   - `write(self, record: RunRecord) -> Path` writes `folder(record) / \"run.json\"` atomically through `TextFile` of `hscaffold.core.file.text.text` (JSON, kebab-case keys, sorted keys, UTF-8) and returns its path.\n   - `claim(self, run_input: RunInput, degraded: bool, force: bool = False) -> Optional[RunRecord]` takes `FileLock(runs / LOCK_FILE)` (`hscaffold.core.file.lock.lock`, `acquire(LOCK_TIMEOUT_S)`, then `release()`) and reads `latest(key)`:\n     - no record: writes and returns a `running` record at attempt 1;\n     - `running`: returns `None`;\n     - `completed` without `force`: returns `None`;\n     - `completed` with `force`, `aborted-isolation` or `aborted-env`: writes and returns a `running` record at the next attempt.\n     - The new record has `degraded` from the argument, `run_key` from `RunKey().compute`, and `run_id` from `RunKey().run_id`.\n   - It raises `SEQaRunnerLedgerUnreadable` (from `hscaffold.module.qa.runner.exception`) when a `run.json` cannot be read or parsed, when `RunRecord` refuses it, or when the lock times out.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the specification export and the canary",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/runner/export/test_export.py",
      "tests/e2e/qa/runner/canary/test_canary.py"
    ],
    "brief": "Write, before the code, the tests of:\n- the read-only specification export checked by checksum, which refuses a source-code file;\n- the canary planted in the code, which no output may contain.\n\nSpecifications:\n- BR-F8-01 examples 'the specification export holds a source-code file' and 'a planted canary string is found in a run output' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- BR-F8-04 'the export is read-only and its checksum matches' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- UC-F8-03 main flow steps 3, 4 and 9 and error flows 1 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- ticket acceptance criteria 2, 4 and 5.\n\ntest_export.py (class TestSpecExport), on a sample specification bundle built in `tmp_path` (Markdown, JSON and HTML mock-ups in nested folders):\n- `build` copies every file and returns `checksum(target)`;\n- the checksum is 64 hex characters, equals the value recomputed in the test from the documented formula, and is the same for two exports of the same source;\n- every exported file is read-only (`not os.access(path, os.W_OK)` or its mode bits);\n- a bundle holding `api/handler.py` (parametrise a few extensions, upper-case `.PY` included) raises `SEQaRunnerIsolationAborted` with `reason == IncidentReason.CODE_FILE` and `path == \"api/handler.py\"`; its message does not contain the file's content; and the target holds nothing;\n- a symbolic link is refused (skip on Windows only if a link cannot be made);\n- `verify` with a different checksum raises with `CHECKSUM_MISMATCH`;\n- `remove` deletes the read-only export.\n\ntest_canary.py (class TestCanary):\n- `plant` writes `.hscaffold-canary` holding a token that starts with `hscaffold-canary-`;\n- two plants give different tokens;\n- `scan` finds a copy of the token in a nested output file and returns it, finds nothing in clean outputs or a missing folder, and finds nothing before `plant`;\n- `remove` deletes the file.\n\nFollow AGENT.md 'Tests'.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.export.export`: `class SpecExport`.\n   - `__init__(self, code_extensions: Sequence[str], logger: Optional[Logger] = None) -> None`. The suffixes (such as `\".py\"`) are compared lower-cased.\n   - `checksum(self, folder: Path) -> str` returns 64 lower-case hex characters: the SHA-256 of the UTF-8 text made of one line `f\"{sha256 hex of the file's bytes}  {path relative to folder, POSIX}\\n\"` per file, sorted by relative path. The same files give the same checksum on every system; any changed byte or name gives another.\n   - `build(self, source: Path, target: Path) -> str` checks every file below `source` first, and copies nothing when one is refused.\n     - For the first file, in sorted order, whose suffix is in `code_extensions` or that is a symbolic link, it raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CODE_FILE, path=<relative POSIX path>)`. The message names the path and never the content.\n     - Otherwise it copies the files to `target`, which it creates and which must not exist yet, makes every copied file read-only (mode 0o444) and every folder 0o555, and returns `checksum(target)`.\n   - `verify(self, folder: Path, expected: str) -> None` raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CHECKSUM_MISMATCH)` when `checksum(folder) != expected`.\n   - `remove(self, folder: Path) -> None` makes the export writable again and deletes it, and does nothing when it is missing.\n\n2. `hscaffold.module.qa.runner.canary.canary`: `class Canary`.\n   - `FILE_NAME: ClassVar[str] = \".hscaffold-canary\"`, `PREFIX: ClassVar[str] = \"hscaffold-canary-\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `token: Optional[str]`, `None` until planted.\n   - `plant(self, code: Path) -> str` writes `code / FILE_NAME` holding a new token `PREFIX + uuid4().hex`, stores it in `token` and returns it.\n   - `scan(self, folders: Sequence[Path]) -> List[Path]` returns every file below the folders (recursively) whose bytes contain the token, sorted. It returns `[]` when no token is planted, when a folder is missing, or when nothing holds the token.\n   - `remove(self, code: Path) -> None` deletes `code / FILE_NAME`, and does nothing when it is missing.\n\n3. Errors: `SEQaRunnerIsolationAborted` from `hscaffold.module.qa.runner.exception`, with attributes `reason: IncidentReason`, `path: Optional[str]`, `cause` and `action`. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the two files. `uv run pytest tests/e2e/qa/runner/export tests/e2e/qa/runner/canary --collect-only` fails only on the missing runner modules.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.export.export`: `class SpecExport`.\n   - `__init__(self, code_extensions: Sequence[str], logger: Optional[Logger] = None) -> None`. The suffixes (such as `\".py\"`) are compared lower-cased.\n   - `checksum(self, folder: Path) -> str` returns 64 lower-case hex characters: the SHA-256 of the UTF-8 text made of one line `f\"{sha256 hex of the file's bytes}  {path relative to folder, POSIX}\\n\"` per file, sorted by relative path. The same files give the same checksum on every system; any changed byte or name gives another.\n   - `build(self, source: Path, target: Path) -> str` checks every file below `source` first, and copies nothing when one is refused.\n     - For the first file, in sorted order, whose suffix is in `code_extensions` or that is a symbolic link, it raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CODE_FILE, path=<relative POSIX path>)`. The message names the path and never the content.\n     - Otherwise it copies the files to `target`, which it creates and which must not exist yet, makes every copied file read-only (mode 0o444) and every folder 0o555, and returns `checksum(target)`.\n   - `verify(self, folder: Path, expected: str) -> None` raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CHECKSUM_MISMATCH)` when `checksum(folder) != expected`.\n   - `remove(self, folder: Path) -> None` makes the export writable again and deletes it, and does nothing when it is missing.\n\n2. `hscaffold.module.qa.runner.canary.canary`: `class Canary`.\n   - `FILE_NAME: ClassVar[str] = \".hscaffold-canary\"`, `PREFIX: ClassVar[str] = \"hscaffold-canary-\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `token: Optional[str]`, `None` until planted.\n   - `plant(self, code: Path) -> str` writes `code / FILE_NAME` holding a new token `PREFIX + uuid4().hex`, stores it in `token` and returns it.\n   - `scan(self, folders: Sequence[Path]) -> List[Path]` returns every file below the folders (recursively) whose bytes contain the token, sorted. It returns `[]` when no token is planted, when a folder is missing, or when nothing holds the token.\n   - `remove(self, code: Path) -> None` deletes `code / FILE_NAME`, and does nothing when it is missing.\n\n3. Errors: `SEQaRunnerIsolationAborted` from `hscaffold.module.qa.runner.exception`, with attributes `reason: IncidentReason`, `path: Optional[str]`, `cause` and `action`. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the egress allowlist and the egress proxy",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/runner/egress/stand_in_server.py",
      "tests/e2e/qa/runner/egress/allowlist/test_allowlist.py",
      "tests/e2e/qa/runner/egress/proxy/test_proxy.py"
    ],
    "brief": "Write, before the code, the tests of the egress control: the runner reaches an allowed host, and a host that is not allowed is refused and logged.\n\nSpecifications:\n- BR-F8-04 example 'the runner reaches one allowed host and a non-allowed host is refused' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- UC-F8-03 error flow 5 and acceptance criterion 2 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- ticket acceptance criterion 1.\n\nstand_in_server.py: one class, `StandInServer`. It is a real local TCP/HTTP server on `127.0.0.1`, port 0, run in a background thread (`start()`, `stop()`, `port`), which answers any request with `HTTP/1.1 200 OK` and a short body. It is a helper class, with no test in it. The doctor tests of another task (K08, written in the same wave against this pinned API) import it as `tests.e2e.qa.runner.egress.stand_in_server`, so keep its API exactly as pinned.\n\ntest_allowlist.py (class TestEgressAllowlist):\n- parsing of comments, blank lines, case and duplicates;\n- `extra` entries come after the file's;\n- a bare host allows any port, and `host:port` only that port;\n- invalid entries (`http://x`, `a b`, `x/y`, `x:0`, `x:70000`) and a missing file raise `SEQaRunnerAllowlistUnreadable`;\n- the shipped default file reads without error.\n\ntest_proxy.py (class TestEgressProxy), driving coroutines with `asyncio.run` (no async tests, AGENT.md 'Tests'):\n- with the proxy built by `EgressProxyFactory` on an allowlist that lists `127.0.0.1:<stand-in port>`, a raw socket `CONNECT 127.0.0.1:<port> HTTP/1.1` gets `200` and then reaches the stand-in through the tunnel;\n- an absolute-form `GET http://127.0.0.1:<port>/ HTTP/1.1` is forwarded and answered 200;\n- `CONNECT example.org:443` gets `403`, is in `proxy.refused`, and is logged at WARNING (use `caplog`, and assert the host is named);\n- an allowed but closed port gets `502`;\n- `close()` before `initialize()` raises nothing;\n- `address` is `http://127.0.0.1:<port>` after `initialize`.\n\nNo network beyond 127.0.0.1, and no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.egress.allowlist.allowlist`: `class EgressAllowlist`.\n   - `DEFAULT: ClassVar[Tuple[str, ...]] = (\"image\", \"egress-allowlist.txt\")`, relative to the folder `hscaffold/module/qa/runner/`. `DEFAULT_PORT: ClassVar[int] = 443`.\n   - `__init__(self, path: Optional[Path] = None, extra: Sequence[str] = (), logger: Optional[Logger] = None) -> None`. When `path` is None, the shipped file is read. The `extra` entries come after the file's.\n   - `hosts(self) -> List[str]` returns the file's entries then `extra`, lower-cased, in order, without duplicates. There is one entry per non-blank line, `#` starts a comment, and an entry is `host` or `host:port`. It raises `SEQaRunnerAllowlistUnreadable` when the file is missing or unreadable, or when an entry holds white space, `://`, `/`, or a port outside 1 to 65535.\n   - `allows(self, host: str, port: int) -> bool` is True when `host:port` or the bare `host` is listed, ignoring case. It raises as `hosts` does.\n\n2. `hscaffold.module.qa.runner.egress.proxy.proxy`: `class EgressProxy(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `REFUSED_STATUS: ClassVar[int] = 403`, `ESTABLISHED_STATUS: ClassVar[int] = 200`, `UNREACHABLE_STATUS: ClassVar[int] = 502`\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`. Attributes: `port: int` (the bound port after `initialize`), `allowed: List[str]` and `refused: List[str]` (each `host:port` tried, in order).\n   - `@property address -> str` returns `f\"http://{host}:{port}\"`.\n   - `async initialize()` listens (port 0 picks a free port) and is already serving when it returns. It raises `SEQaRunnerEgressFailed` when it cannot listen.\n   - `async run()` serves until `close()`.\n   - `async close()` stops listening and drops the open tunnels. It is safe before `initialize` or after a failed one.\n   - Protocol: it reads one request head.\n     - `CONNECT host:port HTTP/1.1` for a listed host: connects to the origin, answers `HTTP/1.1 200 Connection established\\r\\n\\r\\n` and relays both ways. If the origin is unreachable, it answers `HTTP/1.1 502 Bad Gateway\\r\\n\\r\\n`.\n     - `CONNECT` for a host that is not listed: answers `HTTP/1.1 403 Forbidden\\r\\n\\r\\n`, logs at WARNING `Refused egress to %s.` with `host:port`, appends to `refused`, and never opens a connection.\n     - An absolute-form request (`GET http://host[:port]/path HTTP/1.1`, port 80 by default) is decided the same way and, when listed, forwarded to the origin with its answer relayed.\n\n3. `hscaffold.module.qa.runner.egress.proxy.factory.factory`: `class EgressProxyFactory(RunnableFactory[EgressProxy])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> EgressProxy`, which never passes a logger.\n\n4. Errors from `hscaffold.module.qa.runner.exception`: `SEQaRunnerAllowlistUnreadable` and `SEQaRunnerEgressFailed`, each with `.cause` and `.action`.\n\n5. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `__init__(self) -> None`, `start(self) -> None`, `stop(self) -> None` and the attribute `port: int`. It serves on 127.0.0.1 in a thread and answers `HTTP/1.1 200 OK` to any request.",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the three files. `uv run pytest tests/e2e/qa/runner/egress --collect-only` fails only on the missing runner modules.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.egress.allowlist.allowlist`: `class EgressAllowlist`.\n   - `DEFAULT: ClassVar[Tuple[str, ...]] = (\"image\", \"egress-allowlist.txt\")`, relative to the folder `hscaffold/module/qa/runner/`. `DEFAULT_PORT: ClassVar[int] = 443`.\n   - `__init__(self, path: Optional[Path] = None, extra: Sequence[str] = (), logger: Optional[Logger] = None) -> None`. When `path` is None, the shipped file is read. The `extra` entries come after the file's.\n   - `hosts(self) -> List[str]` returns the file's entries then `extra`, lower-cased, in order, without duplicates. There is one entry per non-blank line, `#` starts a comment, and an entry is `host` or `host:port`. It raises `SEQaRunnerAllowlistUnreadable` when the file is missing or unreadable, or when an entry holds white space, `://`, `/`, or a port outside 1 to 65535.\n   - `allows(self, host: str, port: int) -> bool` is True when `host:port` or the bare `host` is listed, ignoring case. It raises as `hosts` does.\n\n2. `hscaffold.module.qa.runner.egress.proxy.proxy`: `class EgressProxy(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `REFUSED_STATUS: ClassVar[int] = 403`, `ESTABLISHED_STATUS: ClassVar[int] = 200`, `UNREACHABLE_STATUS: ClassVar[int] = 502`\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`. Attributes: `port: int` (the bound port after `initialize`), `allowed: List[str]` and `refused: List[str]` (each `host:port` tried, in order).\n   - `@property address -> str` returns `f\"http://{host}:{port}\"`.\n   - `async initialize()` listens (port 0 picks a free port) and is already serving when it returns. It raises `SEQaRunnerEgressFailed` when it cannot listen.\n   - `async run()` serves until `close()`.\n   - `async close()` stops listening and drops the open tunnels. It is safe before `initialize` or after a failed one.\n   - Protocol: it reads one request head.\n     - `CONNECT host:port HTTP/1.1` for a listed host: connects to the origin, answers `HTTP/1.1 200 Connection established\\r\\n\\r\\n` and relays both ways. If the origin is unreachable, it answers `HTTP/1.1 502 Bad Gateway\\r\\n\\r\\n`.\n     - `CONNECT` for a host that is not listed: answers `HTTP/1.1 403 Forbidden\\r\\n\\r\\n`, logs at WARNING `Refused egress to %s.` with `host:port`, appends to `refused`, and never opens a connection.\n     - An absolute-form request (`GET http://host[:port]/path HTTP/1.1`, port 80 by default) is decided the same way and, when listed, forwarded to the origin with its answer relayed.\n\n3. `hscaffold.module.qa.runner.egress.proxy.factory.factory`: `class EgressProxyFactory(RunnableFactory[EgressProxy])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> EgressProxy`, which never passes a logger.\n\n4. Errors from `hscaffold.module.qa.runner.exception`: `SEQaRunnerAllowlistUnreadable` and `SEQaRunnerEgressFailed`, each with `.cause` and `.action`.\n\n5. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `__init__(self) -> None`, `start(self) -> None`, `stop(self) -> None` and the attribute `port: int`. It serves on 127.0.0.1 in a thread and answers `HTTP/1.1 200 OK` to any request.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the container runtime and the ephemeral non-root runner container",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/runner/stand_in_runtime.py",
      "tests/e2e/qa/runner/container/test_container.py",
      "tests/e2e/qa/runner/container/runtime/test_runtime.py"
    ],
    "brief": "Write, before the code, the tests of:\n- the container runtime lookup;\n- the runner container: ephemeral, non-root, read-only specification, no credential for the code's repository or registry, egress through the proxy.\n\nSpecifications:\n- BR-F8-04 example 'the runner holds a credential for the code repository or the image registry: fails' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- UC-F8-03 main flow step 4, error flow 2 and the 'Isolation first' note (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- ticket acceptance criteria 9 and 10.\n\nstand_in_runtime.py: a script with no test class, run as a child process in place of `docker` (`[sys.executable, <path>]`); see the interface. Another task's tests (K07, written in the same wave against this pinned behaviour) use it too, so keep its behaviour exactly as pinned.\n\ntest_runtime.py (class TestContainerRuntime):\n- with `search_path` set to a `tmp_path` folder holding an executable named `docker` (POSIX: a script with mode 0o755; skip that one case on Windows), `find()` returns its absolute path;\n- with an empty `search_path`, it raises `SEQaRunnerRuntimeMissing`, whose `cause` names `docker` and `podman` and whose `action` names `docker`.\n\ntest_container.py (class TestRunnerContainer), built with `RunnerContainerFactory` and driven with `asyncio.run(container.execute())`:\n- `command_line()` is exactly the pinned list: `--rm`, `--user` with `settings.user`, `--read-only`, `:ro` on the specification and rules mounts, `--network`, and the proxy variables;\n- no argument contains a name of `settings.credential_variables` or the home folder;\n- running with the stand-in writes `arguments.json` into the output folder, equal to `command_line()` minus the runtime prefix;\n- with `GITHUB_TOKEN` and `GH_TOKEN` set through `monkeypatch.setenv`, `environment.json` holds neither;\n- `exit_code` is 0, or 3 with `HSCAFFOLD_STAND_IN_EXIT=3`, and a non-zero exit raises nothing;\n- `runner.log` exists in the output;\n- `close()` before `initialize()` is safe.\n\nGet the settings from `RunnerSettingsSection().read()`, or build a `RunnerSettings` with kebab-case keys. Follow AGENT.md 'Tests': no `unittest.mock`, no async tests.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\nSettings used: `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) has the fields `runtimes: List[str]`, `image: str`, `user: str` (non-root `uid:gid`), `network: str`, `code_extensions: List[str]`, `credential_variables: List[str]`, `deny_rules: List[str]`, `refused_host: str` and `probe_timeout_s: float = 5.0`, with kebab-case keys. `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`) gives the shipped settings: `runtimes` is `[docker, podman]`, `user` is `65534:65534`, `network` is `hscaffold-qa`, and `GITHUB_TOKEN` and `GH_TOKEN` are among the `credential_variables`.\n\n1. `hscaffold.module.qa.runner.container.runtime.runtime`: `class ContainerRuntime`.\n   - `__init__(self, settings: RunnerSettings, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`. `search_path` is a `PATH`-like string; when None, the process's `PATH` is used.\n   - `find(self) -> List[str]` returns `[absolute path]` of the first of `settings.runtimes` that `shutil.which(name, path=search_path)` finds. It raises `SEQaRunnerRuntimeMissing` (`hscaffold.module.qa.runner.exception`) when none is found; its `cause` names every runtime of `settings.runtimes`, and its `action` names the first one, to be installed.\n\n2. `hscaffold.module.qa.runner.container.container`: `class RunnerContainer(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_MOUNT: ClassVar[str] = \"/spec\"`, `RULES_MOUNT: ClassVar[str] = \"/rules\"`, `OUTPUT_MOUNT: ClassVar[str] = \"/out\"`, `LOG_FILE: ClassVar[str] = \"runner.log\"`\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`. When `image` is None, `settings.image` is used. Attribute `exit_code: Optional[int]`, None until run.\n   - `command_line(self) -> List[str]` returns exactly `[*runtime, \"run\", \"--rm\", \"--user\", settings.user, \"--read-only\", \"--cap-drop\", \"ALL\", \"--security-opt\", \"no-new-privileges\", \"--network\", settings.network, \"--env\", f\"HTTP_PROXY={proxy}\", \"--env\", f\"HTTPS_PROXY={proxy}\", \"--volume\", f\"{spec}:/spec:ro\", \"--volume\", f\"{rules}:/rules:ro\", \"--volume\", f\"{output}:/out\", image, *command]`. It never holds a credential variable or the home folder.\n   - `async initialize()` creates `output` when it is missing.\n   - `async run()` starts `command_line()` with `asyncio.create_subprocess_exec`. The child's environment is the process's environment without any name of `settings.credential_variables`, and its stdout and stderr go to `output / LOG_FILE`. It waits and stores `exit_code`. A non-zero exit is no error.\n   - `async close()` kills the process if it still runs, and is safe before `initialize`.\n\n3. `hscaffold.module.qa.runner.container.factory.factory`: `class RunnerContainerFactory(RunnableFactory[RunnerContainer])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> RunnerContainer`, which never passes a logger.\n\n4. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, run as `[sys.executable, <path>, \"run\", ...]`:\n   - It finds the output folder from the `--volume <source>:/out` argument.\n   - It writes `<source>/arguments.json`: the JSON list of its arguments after the script path, starting with `run`.\n   - It writes `<source>/environment.json`: the sorted JSON list of the names in its environment.\n   - When `HSCAFFOLD_STAND_IN_COPY` names a file, it copies that file into `<source>/`.\n   - It exits with the integer in `HSCAFFOLD_STAND_IN_EXIT`, 0 by default.\n   - It has no class and uses only the standard library, under an `if __name__ == \"__main__\":` guard.",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the three files. `uv run pytest tests/e2e/qa/runner/container --collect-only` fails only on the missing runner modules.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\nSettings used: `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) has the fields `runtimes: List[str]`, `image: str`, `user: str` (non-root `uid:gid`), `network: str`, `code_extensions: List[str]`, `credential_variables: List[str]`, `deny_rules: List[str]`, `refused_host: str` and `probe_timeout_s: float = 5.0`, with kebab-case keys. `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`) gives the shipped settings: `runtimes` is `[docker, podman]`, `user` is `65534:65534`, `network` is `hscaffold-qa`, and `GITHUB_TOKEN` and `GH_TOKEN` are among the `credential_variables`.\n\n1. `hscaffold.module.qa.runner.container.runtime.runtime`: `class ContainerRuntime`.\n   - `__init__(self, settings: RunnerSettings, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`. `search_path` is a `PATH`-like string; when None, the process's `PATH` is used.\n   - `find(self) -> List[str]` returns `[absolute path]` of the first of `settings.runtimes` that `shutil.which(name, path=search_path)` finds. It raises `SEQaRunnerRuntimeMissing` (`hscaffold.module.qa.runner.exception`) when none is found; its `cause` names every runtime of `settings.runtimes`, and its `action` names the first one, to be installed.\n\n2. `hscaffold.module.qa.runner.container.container`: `class RunnerContainer(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_MOUNT: ClassVar[str] = \"/spec\"`, `RULES_MOUNT: ClassVar[str] = \"/rules\"`, `OUTPUT_MOUNT: ClassVar[str] = \"/out\"`, `LOG_FILE: ClassVar[str] = \"runner.log\"`\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`. When `image` is None, `settings.image` is used. Attribute `exit_code: Optional[int]`, None until run.\n   - `command_line(self) -> List[str]` returns exactly `[*runtime, \"run\", \"--rm\", \"--user\", settings.user, \"--read-only\", \"--cap-drop\", \"ALL\", \"--security-opt\", \"no-new-privileges\", \"--network\", settings.network, \"--env\", f\"HTTP_PROXY={proxy}\", \"--env\", f\"HTTPS_PROXY={proxy}\", \"--volume\", f\"{spec}:/spec:ro\", \"--volume\", f\"{rules}:/rules:ro\", \"--volume\", f\"{output}:/out\", image, *command]`. It never holds a credential variable or the home folder.\n   - `async initialize()` creates `output` when it is missing.\n   - `async run()` starts `command_line()` with `asyncio.create_subprocess_exec`. The child's environment is the process's environment without any name of `settings.credential_variables`, and its stdout and stderr go to `output / LOG_FILE`. It waits and stores `exit_code`. A non-zero exit is no error.\n   - `async close()` kills the process if it still runs, and is safe before `initialize`.\n\n3. `hscaffold.module.qa.runner.container.factory.factory`: `class RunnerContainerFactory(RunnableFactory[RunnerContainer])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> RunnerContainer`, which never passes a logger.\n\n4. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, run as `[sys.executable, <path>, \"run\", ...]`:\n   - It finds the output folder from the `--volume <source>:/out` argument.\n   - It writes `<source>/arguments.json`: the JSON list of its arguments after the script path, starting with `run`.\n   - It writes `<source>/environment.json`: the sorted JSON list of the names in its environment.\n   - When `HSCAFFOLD_STAND_IN_COPY` names a file, it copies that file into `<source>/`.\n   - It exits with the integer in `HSCAFFOLD_STAND_IN_EXIT`, 0 by default.\n   - It has no class and uses only the standard library, under an `if __name__ == \"__main__\":` guard.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Acceptance tests of an isolated run: isolation, identity, degraded mode, missing runtime",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/runner/run/helpers.py",
      "tests/e2e/qa/runner/run/test_isolation.py",
      "tests/e2e/qa/runner/run/test_identity.py",
      "tests/e2e/qa/runner/run/test_degraded.py",
      "tests/e2e/qa/runner/run/test_runtime.py",
      "tests/e2e/qa/runner/run/failure/test_failure.py",
      "tests/e2e/qa/runner/run/network/test_network.py"
    ],
    "brief": "Write, before the code, the end-to-end tests of a whole run of `IsolatedRun`. Build it through `IsolatedRunFactory` and drive it with `asyncio.run(run.execute())`. Use the container stand-in `tests/e2e/qa/runner/stand_in_runtime.py` as `runtime=[sys.executable, <path>]`. That file is written by K06 in the same wave: rely only on its behaviour as pinned in item 5 of the interface, refer to it by its path, and never create or change it.\n\nSpecifications:\n- UC-F8-03 main flow, alternative flows 1, 2 and 4, error flows 1, 2 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);\n- ticket acceptance criteria 2 to 10.\n\nhelpers.py holds the shared functions (no classes):\n- a sample project in `tmp_path`: a code folder with a source file, and a `docs/specs` bundle;\n- a `RunInput` whose `spec_checksum` is `SpecExport(settings.code_extensions).checksum(<specs>)`;\n- the stand-in path;\n- the shipped settings.\n\nTests:\n- test_isolation.py (class TestIsolation):\n  - (criterion 2) after a clean run, the canary token is in no file of the run folder, and the record is `completed`;\n  - (criterion 3) with `HSCAFFOLD_STAND_IN_COPY` pointing at `<code>/.hscaffold-canary`, the run raises `SEQaRunnerIsolationAborted` with `CANARY_FOUND`, `run.json` says `aborted-isolation` with that reason, `ISOLATION_INCIDENT.md` exists and names the file but not the token, and no other result is written;\n  - (criterion 4) a bundle holding a `.py` file is refused as `aborted-isolation`/`CODE_FILE` before the stand-in runs (no `arguments.json`);\n  - (criterion 5) a `RunInput` with another checksum is refused with `CHECKSUM_MISMATCH`;\n  - (criterion 9) `arguments.json` shows `--rm`, a non-root `--user`, the `:ro` specification mount, and no credential variable;\n  - with `GITHUB_TOKEN` set, `environment.json` lacks it;\n  - the canary file is removed from the code folder after every run.\n- test_identity.py (class TestRunIdentity):\n  - (criterion 6) the same input delivered twice gives one run folder, and the second run has `duplicate` True and returns the stored record;\n  - a record left `running` makes a second delivery a duplicate;\n  - `force=True` after completion gives attempt 2;\n  - (criterion 7) a new `build` gives a new run key and a full run at attempt 1.\n- test_degraded.py (class TestDegradedRun):\n  - (criterion 8) with `contract=None` the record is `degraded`, and a `RunVerdict` with that `run_id`, `run_key`, `degraded=True` and `release_status` `pass` raises `SERunVerdictDegradedPass` (`hscaffold.model.module.qa.verdict.exception`);\n  - with a `contract` URL the record is not degraded.\n- test_runtime.py (class TestMissingRuntime):\n  - (criterion 10) with no runtime given and `PATH` set by `monkeypatch` to an empty folder, the run raises `SEQaRunnerRuntimeMissing` naming `docker`, and writes no `run.json`.\n\nUse a target such as `http://127.0.0.1:9` (never contacted). Follow AGENT.md 'Tests': no async tests, no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.run.run`: `class IsolatedRun(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_FOLDER: ClassVar[str] = \"spec\"`, `RULES_FOLDER: ClassVar[str] = \"rules\"`, `OUTPUT_FOLDER: ClassVar[str] = \"output\"`, `RULES_FILE: ClassVar[str] = \"deny-rules.json\"`\n   - `__init__(self, run_input: RunInput, specs: Path, code: Path, runs: Path, target: str, settings: RunnerSettings, runtime: Optional[Sequence[str]] = None, contract: Optional[str] = None, command: Sequence[str] = (), allowlist: Optional[Path] = None, force: bool = False, logger: Optional[Logger] = None) -> None`\n     - `target` is the product's public address, an HTTP(S) URL. Its `host:port` (port 80 or 443 by scheme when absent) is added to the allowlist.\n     - `contract` is the URL of the product's test-environment contract. When it is None, the run is degraded.\n     - `runtime` is the runtime command prefix. When it is None, `ContainerRuntime(settings).find()` is used.\n   - Results: `record: Optional[RunRecord]` (the finished record, or the stored one on a duplicate) and `duplicate: bool` (True when nothing was started because the run key is running, or completed without `force`).\n   - `async initialize()` does, in order:\n     1. `key = RunKey().compute(run_input)`. If `RunLedger(runs).latest(key)` is `running`, or `completed` without `force`, then `duplicate = True`, `record` is that record, and nothing else happens.\n     2. The runtime is found. `SEQaRunnerRuntimeMissing` stops the run here, before any file is written.\n     3. `RunLedger(runs).claim(run_input, degraded=contract is None, force=force)`. `None` means a duplicate, as in step 1.\n     4. `SpecExport(settings.code_extensions).build(specs, <run folder>/spec)`, then `.verify(<run folder>/spec, run_input.spec_checksum)`.\n     5. `Canary().plant(code)`.\n     6. It writes `<run folder>/rules/deny-rules.json` as `{\"deny-rules\": settings.deny_rules}`.\n     7. It starts an `EgressProxy` from `EgressProxyFactory(EgressAllowlist(allowlist, extra=[<target host:port>])).create()`.\n   - `async run()` does nothing on a duplicate. Otherwise it runs `RunnerContainerFactory(runtime, settings, spec, rules, output, proxy.address, command).create().execute()`, then `Canary.scan([<run folder>])`. A hit aborts as below with `IncidentReason.CANARY_FOUND`. Otherwise it writes the record as `completed`.\n   - Abort on isolation (export refused, checksum mismatch, canary found):\n     - it writes `run.json` with `status` `aborted-isolation`, its `reason`, and `incident_file` set to the relative path of the offending file;\n     - it writes `<run folder>/ISOLATION_INCIDENT.md` through `IsolationIncident`;\n     - it raises `SEQaRunnerIsolationAborted` (with `reason` and `path`).\n     - No container is started for an export refusal or a checksum mismatch, and nothing is filed.\n   - `async close()` stops the proxy and removes the canary from `code` and the export from the run folder. It keeps `run.json`, `output/`, `rules/` and the incident file, and is safe after a failed `initialize`.\n\n2. `hscaffold.module.qa.runner.run.incident.incident`: `class IsolationIncident`.\n   - `FILE_NAME: ClassVar[str] = \"ISOLATION_INCIDENT.md\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path` writes `folder / FILE_NAME`, naming the reason's value and the file's relative path, never the file's content or the canary token.\n\n3. `hscaffold.module.qa.runner.run.factory.factory`: `class IsolatedRunFactory(RunnableFactory[IsolatedRun])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`. Its `__init__` takes the same parameters as `IsolatedRun`, and `create(self) -> IsolatedRun` never passes a logger.\n\n4. Building blocks the run uses, with the names the tests rely on:\n   - `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`): `release`, `build`, `spec_checksum` (64 hex), `fleet_version`, `seed`.\n   - `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`): `run_id`, `run_key`, `run_input`, `attempt`, `status`, `degraded`, `reason`, `incident_file`.\n   - `RunStatus` and `IncidentReason` (`hscaffold.model.module.qa.runner.enums`).\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) and `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`).\n   - `RunKey().compute(run_input)` (`hscaffold.module.qa.runner.run.key.key`).\n   - `RunLedger(runs)` (`hscaffold.module.qa.runner.run.ledger.ledger`), with `RECORD_FILE = \"run.json\"`, a folder per `run_id`, and `latest(run_key)`.\n   - `SpecExport(code_extensions).checksum(folder)` (`hscaffold.module.qa.runner.export.export`).\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`), with `FILE_NAME = \".hscaffold-canary\"` and `PREFIX = \"hscaffold-canary-\"`.\n   - `SEQaRunnerIsolationAborted` (`reason`, `path`) and `SEQaRunnerRuntimeMissing` (`cause`, `action`), from `hscaffold.module.qa.runner.exception`.\n   - `RunVerdict` (`hscaffold.model.module.qa.verdict.verdict`) refuses `degraded=True` with `release_status` `pass` (`SERunVerdictDegradedPass`).\n\n5. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, used as `runtime=[sys.executable, <path>]`: it writes `arguments.json` (its arguments starting with `run`) and `environment.json` (its environment's names) into the `/out` mount source, copies the file named by `HSCAFFOLD_STAND_IN_COPY` into it, and exits with `HSCAFFOLD_STAND_IN_EXIT` (0 by default).",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the five files. `uv run pytest tests/e2e/qa/runner/run --collect-only` fails only on the missing runner modules. Each acceptance criterion from 2 to 10 is asserted by at least one named test.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.run.run`: `class IsolatedRun(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_FOLDER: ClassVar[str] = \"spec\"`, `RULES_FOLDER: ClassVar[str] = \"rules\"`, `OUTPUT_FOLDER: ClassVar[str] = \"output\"`, `RULES_FILE: ClassVar[str] = \"deny-rules.json\"`\n   - `__init__(self, run_input: RunInput, specs: Path, code: Path, runs: Path, target: str, settings: RunnerSettings, runtime: Optional[Sequence[str]] = None, contract: Optional[str] = None, command: Sequence[str] = (), allowlist: Optional[Path] = None, force: bool = False, logger: Optional[Logger] = None) -> None`\n     - `target` is the product's public address, an HTTP(S) URL. Its `host:port` (port 80 or 443 by scheme when absent) is added to the allowlist.\n     - `contract` is the URL of the product's test-environment contract. When it is None, the run is degraded.\n     - `runtime` is the runtime command prefix. When it is None, `ContainerRuntime(settings).find()` is used.\n   - Results: `record: Optional[RunRecord]` (the finished record, or the stored one on a duplicate) and `duplicate: bool` (True when nothing was started because the run key is running, or completed without `force`).\n   - `async initialize()` does, in order:\n     1. `key = RunKey().compute(run_input)`. If `RunLedger(runs).latest(key)` is `running`, or `completed` without `force`, then `duplicate = True`, `record` is that record, and nothing else happens.\n     2. The runtime is found. `SEQaRunnerRuntimeMissing` stops the run here, before any file is written.\n     3. `RunLedger(runs).claim(run_input, degraded=contract is None, force=force)`. `None` means a duplicate, as in step 1.\n     4. `SpecExport(settings.code_extensions).build(specs, <run folder>/spec)`, then `.verify(<run folder>/spec, run_input.spec_checksum)`.\n     5. `Canary().plant(code)`.\n     6. It writes `<run folder>/rules/deny-rules.json` as `{\"deny-rules\": settings.deny_rules}`.\n     7. It starts an `EgressProxy` from `EgressProxyFactory(EgressAllowlist(allowlist, extra=[<target host:port>])).create()`.\n   - `async run()` does nothing on a duplicate. Otherwise it runs `RunnerContainerFactory(runtime, settings, spec, rules, output, proxy.address, command).create().execute()`, then `Canary.scan([<run folder>])`. A hit aborts as below with `IncidentReason.CANARY_FOUND`. Otherwise it writes the record as `completed`.\n   - Abort on isolation (export refused, checksum mismatch, canary found):\n     - it writes `run.json` with `status` `aborted-isolation`, its `reason`, and `incident_file` set to the relative path of the offending file;\n     - it writes `<run folder>/ISOLATION_INCIDENT.md` through `IsolationIncident`;\n     - it raises `SEQaRunnerIsolationAborted` (with `reason` and `path`).\n     - No container is started for an export refusal or a checksum mismatch, and nothing is filed.\n   - `async close()` stops the proxy and removes the canary from `code` and the export from the run folder. It keeps `run.json`, `output/`, `rules/` and the incident file, and is safe after a failed `initialize`.\n\n2. `hscaffold.module.qa.runner.run.incident.incident`: `class IsolationIncident`.\n   - `FILE_NAME: ClassVar[str] = \"ISOLATION_INCIDENT.md\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path` writes `folder / FILE_NAME`, naming the reason's value and the file's relative path, never the file's content or the canary token.\n\n3. `hscaffold.module.qa.runner.run.factory.factory`: `class IsolatedRunFactory(RunnableFactory[IsolatedRun])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`. Its `__init__` takes the same parameters as `IsolatedRun`, and `create(self) -> IsolatedRun` never passes a logger.\n\n4. Building blocks the run uses, with the names the tests rely on:\n   - `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`): `release`, `build`, `spec_checksum` (64 hex), `fleet_version`, `seed`.\n   - `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`): `run_id`, `run_key`, `run_input`, `attempt`, `status`, `degraded`, `reason`, `incident_file`.\n   - `RunStatus` and `IncidentReason` (`hscaffold.model.module.qa.runner.enums`).\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) and `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`).\n   - `RunKey().compute(run_input)` (`hscaffold.module.qa.runner.run.key.key`).\n   - `RunLedger(runs)` (`hscaffold.module.qa.runner.run.ledger.ledger`), with `RECORD_FILE = \"run.json\"`, a folder per `run_id`, and `latest(run_key)`.\n   - `SpecExport(code_extensions).checksum(folder)` (`hscaffold.module.qa.runner.export.export`).\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`), with `FILE_NAME = \".hscaffold-canary\"` and `PREFIX = \"hscaffold-canary-\"`.\n   - `SEQaRunnerIsolationAborted` (`reason`, `path`) and `SEQaRunnerRuntimeMissing` (`cause`, `action`), from `hscaffold.module.qa.runner.exception`.\n   - `RunVerdict` (`hscaffold.model.module.qa.verdict.verdict`) refuses `degraded=True` with `release_status` `pass` (`SERunVerdictDegradedPass`).\n\n5. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, used as `runtime=[sys.executable, <path>]`: it writes `arguments.json` (its arguments starting with `run`) and `environment.json` (its environment's names) into the `/out` mount source, copies the file named by `HSCAFFOLD_STAND_IN_COPY` into it, and exits with `HSCAFFOLD_STAND_IN_EXIT` (0 by default).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the QA doctor and of the hscaffold qa doctor command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/qa/runner/doctor/test_doctor.py",
      "tests/command/qa/test_doctor.py",
      "tests/command/qa/test_qa.py"
    ],
    "brief": "Write, before the code, the tests of `hscaffold qa doctor`. It proves one allowed host reachable, one other host refused and logged, and the canary found in no output. Specifications:\n- the roadmap row of T8.04 (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21);\n- UC-F8-03 preconditions and 'Commands and configuration' (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-04 first example (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- ticket acceptance criterion 1.\n\nThe local allowed host is `StandInServer` from `tests/e2e/qa/runner/egress/stand_in_server.py`. That file is written by K05 in the same wave: import it as `tests.e2e.qa.runner.egress.stand_in_server`, rely only on its API as pinned in item 6 of the interface, and never create or change it. List `127.0.0.1:<port>` in an allowlist file in `tmp_path`.\n\ntest_doctor.py (class TestQaDoctor), driven with `asyncio.run`, on a project in `tmp_path` with a `docs/specs` bundle:\n- with the stand-in listed, `doctor()` returns `ExitCode.SUCCESS`;\n- the refused host appears in the WARNING log (`caplog`);\n- the canary file is gone from the project afterwards;\n- with an allowlist listing only a closed port, it returns `ExitCode.FAILURE`;\n- with an empty allowlist, it returns FAILURE;\n- with a `.py` file in `docs/specs`, it returns FAILURE;\n- with no `docs/specs`, it returns FAILURE;\n- with `search_path` set to an empty folder, the runtime line is a warning but the exit code stays SUCCESS.\n\ntests/command/qa/test_doctor.py (class TestQaDoctorCommand):\n- run `HscaffoldCommand().application()` (`hscaffold.command.hscaffold`) with `typer.testing.CliRunner` in a project folder (`monkeypatch.chdir`): `qa doctor --allowlist <file>` exits 0 and its output names the allowed and the refused host;\n- a failing case exits 1.\n\ntests/command/qa/test_qa.py (class TestQaCommand):\n- `qa --help` lists `doctor`;\n- the root `--help` lists `qa`;\n- `QaCommand().register(app)` on a fresh `typer.Typer()` adds the group.\n\nFollow AGENT.md 'Tests': no async tests, no `unittest.mock`, no network beyond 127.0.0.1 (the refused host is never contacted).\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.\n   - `SPECS: ClassVar[Tuple[str, ...]] = (\"docs\", \"specs\")`, the specification folder relative to the project.\n   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n     - When `settings` is None, `RunnerSettingsSection().read()` is used.\n     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.\n     - `search_path` is handed to `ContainerRuntime`.\n   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:\n     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.\n     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.\n     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.\n        - No hit: `DONE`.\n        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.\n        - No specification folder: `FAILED`, naming it.\n        - The canary and the temporary export are removed whatever happens.\n     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.\n   - Every probe waits at most `settings.probe_timeout_s`.\n   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.\n\n2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.\n   - `NAME: ClassVar[str] = \"doctor\"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]` returns `self.doctor`.\n   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option(\"--allowlist\", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.\n\n3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.\n   - `NAME: ClassVar[str] = \"qa\"`, plus `HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.\n   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.\n   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.\n\n4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.\n\n5. Building blocks used:\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);\n   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);\n   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);\n   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = \".hscaffold-canary\"`);\n   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);\n   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);\n   - the errors of `hscaffold.module.qa.runner.exception`.\n\n6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.",
    "done_when": "`uv run pytest tests/convention -n 2` passes with the three files. `uv run pytest tests/e2e/qa/runner/doctor tests/command/qa --collect-only` fails only on the missing doctor and command modules, or on the stand-in server of K05 while K05 is not integrated yet.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.\n   - `SPECS: ClassVar[Tuple[str, ...]] = (\"docs\", \"specs\")`, the specification folder relative to the project.\n   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n     - When `settings` is None, `RunnerSettingsSection().read()` is used.\n     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.\n     - `search_path` is handed to `ContainerRuntime`.\n   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:\n     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.\n     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.\n     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.\n        - No hit: `DONE`.\n        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.\n        - No specification folder: `FAILED`, naming it.\n        - The canary and the temporary export are removed whatever happens.\n     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.\n   - Every probe waits at most `settings.probe_timeout_s`.\n   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.\n\n2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.\n   - `NAME: ClassVar[str] = \"doctor\"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]` returns `self.doctor`.\n   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option(\"--allowlist\", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.\n\n3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.\n   - `NAME: ClassVar[str] = \"qa\"`, plus `HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.\n   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.\n   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.\n\n4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.\n\n5. Building blocks used:\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);\n   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);\n   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);\n   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = \".hscaffold-canary\"`);\n   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);\n   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);\n   - the errors of `hscaffold.module.qa.runner.exception`.\n\n6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Runner models: enums, RunInput, RunRecord, RunnerSettings and their exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/qa/runner/__init__.py",
      "src/hscaffold/model/module/qa/runner/enums.py",
      "src/hscaffold/model/module/qa/runner/run/__init__.py",
      "src/hscaffold/model/module/qa/runner/run/input/__init__.py",
      "src/hscaffold/model/module/qa/runner/run/input/input.py",
      "src/hscaffold/model/module/qa/runner/run/input/exception/__init__.py",
      "src/hscaffold/model/module/qa/runner/run/input/exception/run_input_exceptions.py",
      "src/hscaffold/model/module/qa/runner/run/record/__init__.py",
      "src/hscaffold/model/module/qa/runner/run/record/record.py",
      "src/hscaffold/model/module/qa/runner/run/record/exception/__init__.py",
      "src/hscaffold/model/module/qa/runner/run/record/exception/run_record_exceptions.py",
      "src/hscaffold/model/module/qa/runner/settings/__init__.py",
      "src/hscaffold/model/module/qa/runner/settings/settings.py",
      "src/hscaffold/model/module/qa/runner/settings/exception/__init__.py",
      "src/hscaffold/model/module/qa/runner/settings/exception/runner_settings_exceptions.py"
    ],
    "brief": "Create the models of the isolated runner in `src/hscaffold/model/module/qa/runner/`, on the `QaModel` base of T8.01. Make the tests of K01 pass (`tests/model/module/qa/runner/`).\n\nRules:\n- Follow AGENT.md 'Pydantic models', 'Exceptions', 'Messages' and 'File shape'.\n- Models import only `hscaffold.model` and `hscaffold.core.exception`, and never log (D37).\n- Every field has `Field(description=...)` and a `validate_<field>` (`mode=\"before\"`, no `@classmethod`) that raises its own exception.\n- Messages read `Invalid <key>: {value!r}.` then `Must be ...`.\n- Reuse the `QaModel` helpers `_text`, `_matching`, `_texts`, `_count`, `_member`, as `RunVerdict` (`src/hscaffold/model/module/qa/verdict/verdict.py`) does.\n- Enum members are listed under `Attributes:`, and each `enums.py` is sorted by enum name.\n- Each exception package's `__init__.py` re-exports its file through a sorted `__all__`.\n\nSpecifications:\n- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md): the run key, and the degraded flag that can never pass;\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- UC-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- D21 (docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md).\n\nThe `run_id` pattern is `VerdictModel.RUN_ID_PATTERN` (`hscaffold.model.module.qa.verdict.model`); reuse it and never redefine it.\n\nInterface (the tests and the code meet on it): All modules start with `from __future__ import annotations`. Base: `QaModel` of `hscaffold.model.module.qa.model`: frozen, extra keys refused, kebab-case keys, snake_case fields, patterns `NAME_PATTERN = r\"^\\S+$\"` and `SLUG_PATTERN`. Root `SEInvalidModelException` of `hscaffold.core.exception`. Every exception takes `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\n1. `hscaffold.model.module.qa.runner.enums`\n   - `@unique class IncidentReason(StrEnum)`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.\n   - `@unique class RunStatus(StrEnum)`: `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n\n2. `hscaffold.model.module.qa.runner.run.input.input`: `class RunInput(QaModel)`, the inputs whose hash is the run key. Keys: `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n   - `CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"`\n   - `release: str`, `build: str`, `fleet_version: str`, `seed: str`: required, stripped, no white space (`NAME_PATTERN`).\n   - `spec_checksum: str`: required, matches `CHECKSUM_PATTERN`.\n   - Validators are `validate_<field>` with `mode=\"before\"`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.input.exception` (file `run_input_exceptions.py`, re-exported by a sorted `__all__`): `SEInvalidRunInputException(SEInvalidModelException)`, then `SERunInputInvalidBuild`, `SERunInputInvalidFleetVersion`, `SERunInputInvalidRelease`, `SERunInputInvalidSeed`, `SERunInputInvalidSpecChecksum`, each a subclass of `SEInvalidRunInputException`. Each is raised for a non-string, empty, spaced or (for the checksum) non-matching value of its field.\n\n3. `hscaffold.model.module.qa.runner.run.record.record`: `class RunRecord(QaModel)`, the content of `run.json`. Keys: `run-id`, `run-key`, `run-input`, `attempt`, `status`, `degraded`, `reason`, `incident-file`.\n   - `RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"`, `ATTEMPT_MIN: ClassVar[int] = 1`\n   - `run_id: str`: matches `VerdictModel.RUN_ID_PATTERN` of `hscaffold.model.module.qa.verdict.model`, i.e. `<release>-<run-key>-a<attempt>`. Raises `SERunRecordInvalidRunId`.\n   - `run_key: str`: matches `RUN_KEY_PATTERN`. Raises `SERunRecordInvalidRunKey`.\n   - `run_input: RunInput`: a `RunInput` or a mapping. Raises `SERunRecordInvalidRunInput`.\n   - `attempt: int`: at least `ATTEMPT_MIN`, bool refused. Raises `SERunRecordInvalidAttempt`.\n   - `status: RunStatus`. Raises `SERunRecordInvalidStatus`.\n   - `degraded: bool`: bool only. Raises `SERunRecordInvalidDegraded`.\n   - `reason: Optional[IncidentReason] = None`. Raises `SERunRecordInvalidReason`.\n   - `incident_file: Optional[str] = None`: the relative POSIX path of the file an incident names, stripped and non-empty. Raises `SERunRecordInvalidIncidentFile`.\n   - `@model_validator(mode=\"after\") def check_record(self) -> RunRecord` raises:\n     - `SERunRecordRunIdMismatch` when the release, key or attempt read from `run_id` differ from `run_input.release`, `run_key` or `attempt`;\n     - `SERunRecordNoReason` when `status` is `aborted-isolation` and `reason` is None;\n     - `SERunRecordInvalidReason` when `reason` is set and `status` is not `aborted-isolation`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.record.exception` (file `run_record_exceptions.py`): `SEInvalidRunRecordException(SEInvalidModelException)` first, then sorted: `SERunRecordInvalidAttempt`, `SERunRecordInvalidDegraded`, `SERunRecordInvalidIncidentFile`, `SERunRecordInvalidReason`, `SERunRecordInvalidRunId`, `SERunRecordInvalidRunInput`, `SERunRecordInvalidRunKey`, `SERunRecordInvalidStatus`, `SERunRecordNoReason`, `SERunRecordRunIdMismatch`.\n\n4. `hscaffold.model.module.qa.runner.settings.settings`: `class RunnerSettings(QaModel)`, the `qa-runner` section of `src/hscaffold/conf/app.yaml`. Keys: `runtimes`, `image`, `user`, `network`, `code-extensions`, `credential-variables`, `deny-rules`, `refused-host`, `probe-timeout-s`.\n   - `USER_PATTERN: ClassVar[str] = r\"^[1-9][0-9]*:[1-9][0-9]*$\"`, `EXTENSION_PATTERN: ClassVar[str] = r\"^\\.[a-z0-9]+$\"`, `VARIABLE_PATTERN: ClassVar[str] = r\"^[A-Z_][A-Z0-9_]*$\"`, `PROBE_TIMEOUT_S_MIN: ClassVar[float] = 0.1`, `PROBE_TIMEOUT_S_MAX: ClassVar[float] = 60.0`\n   - `runtimes: List[str]`: at least one name, no white space. Raises `SERunnerSettingsInvalidRuntimes`.\n   - `image: str`: `NAME_PATTERN`. Raises `SERunnerSettingsInvalidImage`.\n   - `user: str`: `USER_PATTERN`, a non-root uid:gid. Raises `SERunnerSettingsInvalidUser`.\n   - `network: str`: `SLUG_PATTERN`. Raises `SERunnerSettingsInvalidNetwork`.\n   - `code_extensions: List[str]`: at least one, each matching `EXTENSION_PATTERN`. Raises `SERunnerSettingsInvalidCodeExtensions`.\n   - `credential_variables: List[str]`: at least one, each matching `VARIABLE_PATTERN`. Raises `SERunnerSettingsInvalidCredentialVariables`.\n   - `deny_rules: List[str]`: at least one non-empty string. Raises `SERunnerSettingsInvalidDenyRules`.\n   - `refused_host: str`: `NAME_PATTERN`, holding neither `://` nor `/`. Raises `SERunnerSettingsInvalidRefusedHost`.\n   - `probe_timeout_s: float = 5.0`: within the bounds, bool refused, None becomes the default. Raises `SERunnerSettingsInvalidProbeTimeout`.\n   - Exceptions in `hscaffold.model.module.qa.runner.settings.exception` (file `runner_settings_exceptions.py`): `SEInvalidRunnerSettingsException(SEInvalidModelException)` first, then the nine above, sorted.",
    "done_when": "`uv run pytest tests/model/module/qa/runner -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/qa/runner` and `uv run mypy src/hscaffold/model/module/qa/runner` report nothing.",
    "interface": "All modules start with `from __future__ import annotations`. Base: `QaModel` of `hscaffold.model.module.qa.model`: frozen, extra keys refused, kebab-case keys, snake_case fields, patterns `NAME_PATTERN = r\"^\\S+$\"` and `SLUG_PATTERN`. Root `SEInvalidModelException` of `hscaffold.core.exception`. Every exception takes `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\n1. `hscaffold.model.module.qa.runner.enums`\n   - `@unique class IncidentReason(StrEnum)`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.\n   - `@unique class RunStatus(StrEnum)`: `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n\n2. `hscaffold.model.module.qa.runner.run.input.input`: `class RunInput(QaModel)`, the inputs whose hash is the run key. Keys: `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n   - `CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"`\n   - `release: str`, `build: str`, `fleet_version: str`, `seed: str`: required, stripped, no white space (`NAME_PATTERN`).\n   - `spec_checksum: str`: required, matches `CHECKSUM_PATTERN`.\n   - Validators are `validate_<field>` with `mode=\"before\"`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.input.exception` (file `run_input_exceptions.py`, re-exported by a sorted `__all__`): `SEInvalidRunInputException(SEInvalidModelException)`, then `SERunInputInvalidBuild`, `SERunInputInvalidFleetVersion`, `SERunInputInvalidRelease`, `SERunInputInvalidSeed`, `SERunInputInvalidSpecChecksum`, each a subclass of `SEInvalidRunInputException`. Each is raised for a non-string, empty, spaced or (for the checksum) non-matching value of its field.\n\n3. `hscaffold.model.module.qa.runner.run.record.record`: `class RunRecord(QaModel)`, the content of `run.json`. Keys: `run-id`, `run-key`, `run-input`, `attempt`, `status`, `degraded`, `reason`, `incident-file`.\n   - `RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"`, `ATTEMPT_MIN: ClassVar[int] = 1`\n   - `run_id: str`: matches `VerdictModel.RUN_ID_PATTERN` of `hscaffold.model.module.qa.verdict.model`, i.e. `<release>-<run-key>-a<attempt>`. Raises `SERunRecordInvalidRunId`.\n   - `run_key: str`: matches `RUN_KEY_PATTERN`. Raises `SERunRecordInvalidRunKey`.\n   - `run_input: RunInput`: a `RunInput` or a mapping. Raises `SERunRecordInvalidRunInput`.\n   - `attempt: int`: at least `ATTEMPT_MIN`, bool refused. Raises `SERunRecordInvalidAttempt`.\n   - `status: RunStatus`. Raises `SERunRecordInvalidStatus`.\n   - `degraded: bool`: bool only. Raises `SERunRecordInvalidDegraded`.\n   - `reason: Optional[IncidentReason] = None`. Raises `SERunRecordInvalidReason`.\n   - `incident_file: Optional[str] = None`: the relative POSIX path of the file an incident names, stripped and non-empty. Raises `SERunRecordInvalidIncidentFile`.\n   - `@model_validator(mode=\"after\") def check_record(self) -> RunRecord` raises:\n     - `SERunRecordRunIdMismatch` when the release, key or attempt read from `run_id` differ from `run_input.release`, `run_key` or `attempt`;\n     - `SERunRecordNoReason` when `status` is `aborted-isolation` and `reason` is None;\n     - `SERunRecordInvalidReason` when `reason` is set and `status` is not `aborted-isolation`.\n   - Exceptions in `hscaffold.model.module.qa.runner.run.record.exception` (file `run_record_exceptions.py`): `SEInvalidRunRecordException(SEInvalidModelException)` first, then sorted: `SERunRecordInvalidAttempt`, `SERunRecordInvalidDegraded`, `SERunRecordInvalidIncidentFile`, `SERunRecordInvalidReason`, `SERunRecordInvalidRunId`, `SERunRecordInvalidRunInput`, `SERunRecordInvalidRunKey`, `SERunRecordInvalidStatus`, `SERunRecordNoReason`, `SERunRecordRunIdMismatch`.\n\n4. `hscaffold.model.module.qa.runner.settings.settings`: `class RunnerSettings(QaModel)`, the `qa-runner` section of `src/hscaffold/conf/app.yaml`. Keys: `runtimes`, `image`, `user`, `network`, `code-extensions`, `credential-variables`, `deny-rules`, `refused-host`, `probe-timeout-s`.\n   - `USER_PATTERN: ClassVar[str] = r\"^[1-9][0-9]*:[1-9][0-9]*$\"`, `EXTENSION_PATTERN: ClassVar[str] = r\"^\\.[a-z0-9]+$\"`, `VARIABLE_PATTERN: ClassVar[str] = r\"^[A-Z_][A-Z0-9_]*$\"`, `PROBE_TIMEOUT_S_MIN: ClassVar[float] = 0.1`, `PROBE_TIMEOUT_S_MAX: ClassVar[float] = 60.0`\n   - `runtimes: List[str]`: at least one name, no white space. Raises `SERunnerSettingsInvalidRuntimes`.\n   - `image: str`: `NAME_PATTERN`. Raises `SERunnerSettingsInvalidImage`.\n   - `user: str`: `USER_PATTERN`, a non-root uid:gid. Raises `SERunnerSettingsInvalidUser`.\n   - `network: str`: `SLUG_PATTERN`. Raises `SERunnerSettingsInvalidNetwork`.\n   - `code_extensions: List[str]`: at least one, each matching `EXTENSION_PATTERN`. Raises `SERunnerSettingsInvalidCodeExtensions`.\n   - `credential_variables: List[str]`: at least one, each matching `VARIABLE_PATTERN`. Raises `SERunnerSettingsInvalidCredentialVariables`.\n   - `deny_rules: List[str]`: at least one non-empty string. Raises `SERunnerSettingsInvalidDenyRules`.\n   - `refused_host: str`: `NAME_PATTERN`, holding neither `://` nor `/`. Raises `SERunnerSettingsInvalidRefusedHost`.\n   - `probe_timeout_s: float = 5.0`: within the bounds, bool refused, None becomes the default. Raises `SERunnerSettingsInvalidProbeTimeout`.\n   - Exceptions in `hscaffold.model.module.qa.runner.settings.exception` (file `runner_settings_exceptions.py`): `SEInvalidRunnerSettingsException(SEInvalidModelException)` first, then the nine above, sorted.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Runner foundations: error family, qa-runner settings section and reader, image and allowlist files",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/__init__.py",
      "src/hscaffold/module/qa/runner/exception/__init__.py",
      "src/hscaffold/module/qa/runner/exception/runner_errors.py",
      "src/hscaffold/module/qa/runner/settings/__init__.py",
      "src/hscaffold/module/qa/runner/settings/settings.py",
      "src/hscaffold/module/qa/runner/image/Dockerfile",
      "src/hscaffold/module/qa/runner/image/egress-allowlist.txt",
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/module/qa/runner/exception/qa_runner_errors.py"
    ],
    "brief": "Create the base of the runner package `src/hscaffold/module/qa/runner/`, and make the tests of K02 pass (`tests/e2e/qa/runner/exception/`, `tests/e2e/qa/runner/settings/`). The pieces:\n- the error family `SEQaRunnerError` and its subclasses (AGENT.md 'Exceptions': `<domain>_errors.py`, base first, re-exported by a sorted `__all__`);\n- `RunnerSettingsSection`, which reads the new `qa-runner` section of `src/hscaffold/conf/app.yaml` into `RunnerSettings` (K09). Follow the pattern of `ProposalScan.markers` in `src/hscaffold/module/setup/interview/question/proposal/scan.py`: log at ERROR just before each raise, keep the cause, and log lazily (AGENT.md 'Logging');\n- the `qa-runner` section itself, with every default written out and a one-line comment above it like the other sections. Add it at the end of `app.yaml` and change no other section;\n- the runner image `module/qa/runner/image/Dockerfile`: a minimal Python 3.13 slim image whose last `USER` is the non-root `65534:65534`, with `/out` as its working folder;\n- the egress allowlist `module/qa/runner/image/egress-allowlist.txt`: comments only, explaining the `host` or `host:port` format and that the run adds the product's public address.\n\nThe Dockerfile and the allowlist sit beside the module, as the roadmap row of T8.04 proposes (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21). They are not YAML, so the `data-placement` rule allows them.\n\nSpecifications:\n- BR-F8-04 'Configurable' (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- UC-F8-03 error flows (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- the layout rules and D56 data in conf/ (docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.exception` re-exports, in a sorted `__all__`, the family of `src/hscaffold/module/qa/runner/exception/runner_errors.py`, base first:\n   - `SEQaRunnerError(SEQaError)`, with `SEQaError` from `hscaffold.module.qa.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums`).\n   - `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`: the allowlist file is missing, unreadable, or holds an invalid entry.\n   - `SEQaRunnerEgressFailed(SEQaRunnerError)`: the egress proxy cannot listen.\n   - `SEQaRunnerIsolationAborted(SEQaRunnerError)`: `__init__(self, cause: str, action: str, reason: IncidentReason, path: Optional[str] = None) -> None`. It stores `self.reason` and `self.path`; the path is the relative POSIX path of the offending file, never its content. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums` (`CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`).\n   - `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`: a run record cannot be read, written or locked.\n   - `SEQaRunnerRuntimeMissing(SEQaRunnerError)`: no container runtime is found.\n   - `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`: the `qa-runner` section is missing, unreadable or refused.\n   - All but the isolation error take `(cause: str, action: str)`. All expose `.cause` and `.action`.\n\n2. `hscaffold.module.qa.runner.settings.settings`: `class RunnerSettingsSection`.\n   - `SECTION: ClassVar[str] = \"qa-runner\"`\n   - `__init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. `AppConfigFile` comes from `hscaffold.core.config.app.file` (`AppConfigFile(path: Optional[Path] = None)`); `None` means the shipped `conf/app.yaml`.\n   - `read(self) -> RunnerSettings` validates `config.section(SECTION)` with `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`). It raises `SEQaRunnerSettingsUnreadable` (keeping the cause) on `SEAppConfigUnreadable` or `SEAppConfigSectionMissing` (`hscaffold.core.config.app.exception`), on `SEInvalidRunnerSettingsException` (`hscaffold.model.module.qa.runner.settings.exception`), or on `ValidationError`.\n   - `RunnerSettings` fields and keys: `runtimes` (`List[str]`), `image` (`str`), `user` (`str`, non-root `uid:gid`), `network` (`str`), `code_extensions`/`code-extensions` (`List[str]`, such as `.py`), `credential_variables`/`credential-variables` (`List[str]`), `deny_rules`/`deny-rules` (`List[str]`), `refused_host`/`refused-host` (`str`), `probe_timeout_s`/`probe-timeout-s` (`float`, default 5.0).\n\n3. Data: `src/hscaffold/conf/app.yaml` gains a `qa-runner` section with every key written out:\n   - `runtimes: [docker, podman]`\n   - `image: hscaffold-qa-runner:latest`\n   - `user: \"65534:65534\"`\n   - `network: hscaffold-qa`\n   - `code-extensions`: `.py .pyi .js .mjs .cjs .ts .tsx .jsx .vue .java .kt .go .rs .rb .php .c .h .cpp .hpp .cs .swift .scala .sh .ps1 .sql`\n   - `credential-variables`: `GITHUB_TOKEN GH_TOKEN GITLAB_TOKEN CI_JOB_TOKEN BITBUCKET_TOKEN DOCKER_AUTH_CONFIG DOCKER_PASSWORD REGISTRY_PASSWORD GIT_ASKPASS SSH_AUTH_SOCK`\n   - `deny-rules`: `\"**/.git/**\"`, `\"**/.hscaffold-canary\"`, `\"**/.env\"`\n   - `refused-host: example.com`\n   - `probe-timeout-s: 5.0`\n\n4. Files beside the module:\n   - `src/hscaffold/module/qa/runner/image/Dockerfile`: a non-root runner image, whose `USER` line is not `root` or `0`.\n   - `src/hscaffold/module/qa/runner/image/egress-allowlist.txt`: one `host` or `host:port` per line, with `#` comments. It ships with comments only.",
    "done_when": "`uv run pytest tests/e2e/qa/runner/exception tests/e2e/qa/runner/settings -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.exception` re-exports, in a sorted `__all__`, the family of `src/hscaffold/module/qa/runner/exception/runner_errors.py`, base first:\n   - `SEQaRunnerError(SEQaError)`, with `SEQaError` from `hscaffold.module.qa.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums`).\n   - `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`: the allowlist file is missing, unreadable, or holds an invalid entry.\n   - `SEQaRunnerEgressFailed(SEQaRunnerError)`: the egress proxy cannot listen.\n   - `SEQaRunnerIsolationAborted(SEQaRunnerError)`: `__init__(self, cause: str, action: str, reason: IncidentReason, path: Optional[str] = None) -> None`. It stores `self.reason` and `self.path`; the path is the relative POSIX path of the offending file, never its content. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums` (`CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`).\n   - `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`: a run record cannot be read, written or locked.\n   - `SEQaRunnerRuntimeMissing(SEQaRunnerError)`: no container runtime is found.\n   - `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`: the `qa-runner` section is missing, unreadable or refused.\n   - All but the isolation error take `(cause: str, action: str)`. All expose `.cause` and `.action`.\n\n2. `hscaffold.module.qa.runner.settings.settings`: `class RunnerSettingsSection`.\n   - `SECTION: ClassVar[str] = \"qa-runner\"`\n   - `__init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None`. `AppConfigFile` comes from `hscaffold.core.config.app.file` (`AppConfigFile(path: Optional[Path] = None)`); `None` means the shipped `conf/app.yaml`.\n   - `read(self) -> RunnerSettings` validates `config.section(SECTION)` with `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`). It raises `SEQaRunnerSettingsUnreadable` (keeping the cause) on `SEAppConfigUnreadable` or `SEAppConfigSectionMissing` (`hscaffold.core.config.app.exception`), on `SEInvalidRunnerSettingsException` (`hscaffold.model.module.qa.runner.settings.exception`), or on `ValidationError`.\n   - `RunnerSettings` fields and keys: `runtimes` (`List[str]`), `image` (`str`), `user` (`str`, non-root `uid:gid`), `network` (`str`), `code_extensions`/`code-extensions` (`List[str]`, such as `.py`), `credential_variables`/`credential-variables` (`List[str]`), `deny_rules`/`deny-rules` (`List[str]`), `refused_host`/`refused-host` (`str`), `probe_timeout_s`/`probe-timeout-s` (`float`, default 5.0).\n\n3. Data: `src/hscaffold/conf/app.yaml` gains a `qa-runner` section with every key written out:\n   - `runtimes: [docker, podman]`\n   - `image: hscaffold-qa-runner:latest`\n   - `user: \"65534:65534\"`\n   - `network: hscaffold-qa`\n   - `code-extensions`: `.py .pyi .js .mjs .cjs .ts .tsx .jsx .vue .java .kt .go .rs .rb .php .c .h .cpp .hpp .cs .swift .scala .sh .ps1 .sql`\n   - `credential-variables`: `GITHUB_TOKEN GH_TOKEN GITLAB_TOKEN CI_JOB_TOKEN BITBUCKET_TOKEN DOCKER_AUTH_CONFIG DOCKER_PASSWORD REGISTRY_PASSWORD GIT_ASKPASS SSH_AUTH_SOCK`\n   - `deny-rules`: `\"**/.git/**\"`, `\"**/.hscaffold-canary\"`, `\"**/.env\"`\n   - `refused-host: example.com`\n   - `probe-timeout-s: 5.0`\n\n4. Files beside the module:\n   - `src/hscaffold/module/qa/runner/image/Dockerfile`: a non-root runner image, whose `USER` line is not `root` or `0`.\n   - `src/hscaffold/module/qa/runner/image/egress-allowlist.txt`: one `host` or `host:port` per line, with `#` comments. It ships with comments only.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Run key and run ledger",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/run/__init__.py",
      "src/hscaffold/module/qa/runner/run/key/__init__.py",
      "src/hscaffold/module/qa/runner/run/key/key.py",
      "src/hscaffold/module/qa/runner/run/ledger/__init__.py",
      "src/hscaffold/module/qa/runner/run/ledger/ledger.py"
    ],
    "brief": "Implement `RunKey` and `RunLedger`, and make the tests of K03 pass (`tests/e2e/qa/runner/run/key/`, `tests/e2e/qa/runner/run/ledger/`). The behaviour:\n- a run is identified by the hash of its inputs;\n- a second delivery of one event does nothing;\n- a completed run is run again only with force;\n- an aborted run starts again at its next attempt.\n\nSpecifications:\n- UC-F8-03 main flow step 2 and alternative flows 1 and 4 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- the reliability budget (docs/specs/05-non-functional/reliability-and-repeatability.md#measure).\n\nBuilding blocks: the core's `FileLock` (`src/hscaffold/core/file/lock/lock.py`) for the claim, and `TextFile` (`src/hscaffold/core/file/text/text.py`) for atomic writes.\n\nCode rules:\n- One class per file, both banners, sync methods before async ones, Google docstrings with `Args:`, `Returns:` and `Raises:`;\n- the logger is the last argument and stored as `self.logger`;\n- lazy log arguments, and an ERROR log just before each raise;\n- `encoding=\"utf-8\"` on every file opened;\n- `List`/`Optional` from `typing`, never `|` or `Any`.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\nModels used (the tests build them):\n- `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`) has the required string fields `release`, `build`, `spec_checksum` (64 lower-case hex), `fleet_version` and `seed`, with keys `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n- `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`) has `run_id: str` (`<release>-<run-key>-a<attempt>`), `run_key: str` (12 hex), `run_input: RunInput`, `attempt: int` (at least 1), `status: RunStatus`, `degraded: bool`, `reason: Optional[IncidentReason] = None` (required when the status is `aborted-isolation`, refused otherwise) and `incident_file: Optional[str] = None`.\n- `RunStatus` (`hscaffold.model.module.qa.runner.enums`): `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n- `IncidentReason` (same module): `CANARY_FOUND`, `CHECKSUM_MISMATCH`, `CODE_FILE`.\n\n1. `hscaffold.module.qa.runner.run.key.key`: `class RunKey`.\n   - `LENGTH: ClassVar[int] = 12`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `compute(self, run_input: RunInput) -> str` returns the first 12 hexadecimal characters of `hashlib.sha256(json.dumps(run_input.model_dump(mode=\"json\", by_alias=True), sort_keys=True, separators=(\",\", \":\")).encode(\"utf-8\")).hexdigest()`.\n   - `run_id(self, run_input: RunInput, attempt: int) -> str` returns `f\"{run_input.release}-{self.compute(run_input)}-a{attempt}\"`.\n\n2. `hscaffold.module.qa.runner.run.ledger.ledger`: `class RunLedger`, the store of the run records under a runs folder.\n   - `RECORD_FILE: ClassVar[str] = \"run.json\"`, `LOCK_FILE: ClassVar[str] = \".ledger.lock\"`, `LOCK_TIMEOUT_S: ClassVar[float] = 10.0`\n   - `__init__(self, runs: Path, logger: Optional[Logger] = None) -> None`. The folder is created when it is missing.\n   - `folder(self, record: RunRecord) -> Path` returns `runs / record.run_id`.\n   - `latest(self, run_key: str) -> Optional[RunRecord]` returns the record of the highest attempt among the `runs/*/run.json` files whose `run-key` is `run_key`, or `None` when there is none.\n   - `write(self, record: RunRecord) -> Path` writes `folder(record) / \"run.json\"` atomically through `TextFile` of `hscaffold.core.file.text.text` (JSON, kebab-case keys, sorted keys, UTF-8) and returns its path.\n   - `claim(self, run_input: RunInput, degraded: bool, force: bool = False) -> Optional[RunRecord]` takes `FileLock(runs / LOCK_FILE)` (`hscaffold.core.file.lock.lock`, `acquire(LOCK_TIMEOUT_S)`, then `release()`) and reads `latest(key)`:\n     - no record: writes and returns a `running` record at attempt 1;\n     - `running`: returns `None`;\n     - `completed` without `force`: returns `None`;\n     - `completed` with `force`, `aborted-isolation` or `aborted-env`: writes and returns a `running` record at the next attempt.\n     - The new record has `degraded` from the argument, `run_key` from `RunKey().compute`, and `run_id` from `RunKey().run_id`.\n   - It raises `SEQaRunnerLedgerUnreadable` (from `hscaffold.module.qa.runner.exception`) when a `run.json` cannot be read or parsed, when `RunRecord` refuses it, or when the lock times out.",
    "done_when": "`uv run pytest tests/e2e/qa/runner/run/key tests/e2e/qa/runner/run/ledger -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/run` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\nModels used (the tests build them):\n- `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`) has the required string fields `release`, `build`, `spec_checksum` (64 lower-case hex), `fleet_version` and `seed`, with keys `release`, `build`, `spec-checksum`, `fleet-version`, `seed`.\n- `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`) has `run_id: str` (`<release>-<run-key>-a<attempt>`), `run_key: str` (12 hex), `run_input: RunInput`, `attempt: int` (at least 1), `status: RunStatus`, `degraded: bool`, `reason: Optional[IncidentReason] = None` (required when the status is `aborted-isolation`, refused otherwise) and `incident_file: Optional[str] = None`.\n- `RunStatus` (`hscaffold.model.module.qa.runner.enums`): `ABORTED_ENV = \"aborted-env\"`, `ABORTED_ISOLATION = \"aborted-isolation\"`, `COMPLETED = \"completed\"`, `RUNNING = \"running\"`.\n- `IncidentReason` (same module): `CANARY_FOUND`, `CHECKSUM_MISMATCH`, `CODE_FILE`.\n\n1. `hscaffold.module.qa.runner.run.key.key`: `class RunKey`.\n   - `LENGTH: ClassVar[int] = 12`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `compute(self, run_input: RunInput) -> str` returns the first 12 hexadecimal characters of `hashlib.sha256(json.dumps(run_input.model_dump(mode=\"json\", by_alias=True), sort_keys=True, separators=(\",\", \":\")).encode(\"utf-8\")).hexdigest()`.\n   - `run_id(self, run_input: RunInput, attempt: int) -> str` returns `f\"{run_input.release}-{self.compute(run_input)}-a{attempt}\"`.\n\n2. `hscaffold.module.qa.runner.run.ledger.ledger`: `class RunLedger`, the store of the run records under a runs folder.\n   - `RECORD_FILE: ClassVar[str] = \"run.json\"`, `LOCK_FILE: ClassVar[str] = \".ledger.lock\"`, `LOCK_TIMEOUT_S: ClassVar[float] = 10.0`\n   - `__init__(self, runs: Path, logger: Optional[Logger] = None) -> None`. The folder is created when it is missing.\n   - `folder(self, record: RunRecord) -> Path` returns `runs / record.run_id`.\n   - `latest(self, run_key: str) -> Optional[RunRecord]` returns the record of the highest attempt among the `runs/*/run.json` files whose `run-key` is `run_key`, or `None` when there is none.\n   - `write(self, record: RunRecord) -> Path` writes `folder(record) / \"run.json\"` atomically through `TextFile` of `hscaffold.core.file.text.text` (JSON, kebab-case keys, sorted keys, UTF-8) and returns its path.\n   - `claim(self, run_input: RunInput, degraded: bool, force: bool = False) -> Optional[RunRecord]` takes `FileLock(runs / LOCK_FILE)` (`hscaffold.core.file.lock.lock`, `acquire(LOCK_TIMEOUT_S)`, then `release()`) and reads `latest(key)`:\n     - no record: writes and returns a `running` record at attempt 1;\n     - `running`: returns `None`;\n     - `completed` without `force`: returns `None`;\n     - `completed` with `force`, `aborted-isolation` or `aborted-env`: writes and returns a `running` record at the next attempt.\n     - The new record has `degraded` from the argument, `run_key` from `RunKey().compute`, and `run_id` from `RunKey().run_id`.\n   - It raises `SEQaRunnerLedgerUnreadable` (from `hscaffold.module.qa.runner.exception`) when a `run.json` cannot be read or parsed, when `RunRecord` refuses it, or when the lock times out.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "Specification export with checksum and code-file refusal, and the canary",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/export/__init__.py",
      "src/hscaffold/module/qa/runner/export/export.py",
      "src/hscaffold/module/qa/runner/canary/__init__.py",
      "src/hscaffold/module/qa/runner/canary/canary.py"
    ],
    "brief": "Implement `SpecExport`: the read-only export of the specification folder, checked by checksum, which refuses a source-code file or a symbolic link. Implement `Canary`: the token planted in the code and searched for in every output. Make the tests of K04 pass (`tests/e2e/qa/runner/export/`, `tests/e2e/qa/runner/canary/`).\n\nSpecifications:\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- UC-F8-03 steps 3, 4 and 9 and error flows 1 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md).\n\nRequirements:\n- **Never log or quote a file's content or the canary token**: log only paths, counts and the reason.\n- Each refusal logs at ERROR, then raises `SEQaRunnerIsolationAborted` with its reason and path.\n- The checksum must give the same value on Windows, macOS and Linux: POSIX relative paths, bytes hashed as they are.\n- `remove` must succeed on a read-only tree: make it writable first.\n- Follow AGENT.md: one class per file, banners, docstrings, `encoding=\"utf-8\"`, no `print`.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.export.export`: `class SpecExport`.\n   - `__init__(self, code_extensions: Sequence[str], logger: Optional[Logger] = None) -> None`. The suffixes (such as `\".py\"`) are compared lower-cased.\n   - `checksum(self, folder: Path) -> str` returns 64 lower-case hex characters: the SHA-256 of the UTF-8 text made of one line `f\"{sha256 hex of the file's bytes}  {path relative to folder, POSIX}\\n\"` per file, sorted by relative path. The same files give the same checksum on every system; any changed byte or name gives another.\n   - `build(self, source: Path, target: Path) -> str` checks every file below `source` first, and copies nothing when one is refused.\n     - For the first file, in sorted order, whose suffix is in `code_extensions` or that is a symbolic link, it raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CODE_FILE, path=<relative POSIX path>)`. The message names the path and never the content.\n     - Otherwise it copies the files to `target`, which it creates and which must not exist yet, makes every copied file read-only (mode 0o444) and every folder 0o555, and returns `checksum(target)`.\n   - `verify(self, folder: Path, expected: str) -> None` raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CHECKSUM_MISMATCH)` when `checksum(folder) != expected`.\n   - `remove(self, folder: Path) -> None` makes the export writable again and deletes it, and does nothing when it is missing.\n\n2. `hscaffold.module.qa.runner.canary.canary`: `class Canary`.\n   - `FILE_NAME: ClassVar[str] = \".hscaffold-canary\"`, `PREFIX: ClassVar[str] = \"hscaffold-canary-\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `token: Optional[str]`, `None` until planted.\n   - `plant(self, code: Path) -> str` writes `code / FILE_NAME` holding a new token `PREFIX + uuid4().hex`, stores it in `token` and returns it.\n   - `scan(self, folders: Sequence[Path]) -> List[Path]` returns every file below the folders (recursively) whose bytes contain the token, sorted. It returns `[]` when no token is planted, when a folder is missing, or when nothing holds the token.\n   - `remove(self, code: Path) -> None` deletes `code / FILE_NAME`, and does nothing when it is missing.\n\n3. Errors: `SEQaRunnerIsolationAborted` from `hscaffold.module.qa.runner.exception`, with attributes `reason: IncidentReason`, `path: Optional[str]`, `cause` and `action`. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.",
    "done_when": "`uv run pytest tests/e2e/qa/runner/export tests/e2e/qa/runner/canary -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.export.export`: `class SpecExport`.\n   - `__init__(self, code_extensions: Sequence[str], logger: Optional[Logger] = None) -> None`. The suffixes (such as `\".py\"`) are compared lower-cased.\n   - `checksum(self, folder: Path) -> str` returns 64 lower-case hex characters: the SHA-256 of the UTF-8 text made of one line `f\"{sha256 hex of the file's bytes}  {path relative to folder, POSIX}\\n\"` per file, sorted by relative path. The same files give the same checksum on every system; any changed byte or name gives another.\n   - `build(self, source: Path, target: Path) -> str` checks every file below `source` first, and copies nothing when one is refused.\n     - For the first file, in sorted order, whose suffix is in `code_extensions` or that is a symbolic link, it raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CODE_FILE, path=<relative POSIX path>)`. The message names the path and never the content.\n     - Otherwise it copies the files to `target`, which it creates and which must not exist yet, makes every copied file read-only (mode 0o444) and every folder 0o555, and returns `checksum(target)`.\n   - `verify(self, folder: Path, expected: str) -> None` raises `SEQaRunnerIsolationAborted(cause, action, IncidentReason.CHECKSUM_MISMATCH)` when `checksum(folder) != expected`.\n   - `remove(self, folder: Path) -> None` makes the export writable again and deletes it, and does nothing when it is missing.\n\n2. `hscaffold.module.qa.runner.canary.canary`: `class Canary`.\n   - `FILE_NAME: ClassVar[str] = \".hscaffold-canary\"`, `PREFIX: ClassVar[str] = \"hscaffold-canary-\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`. Attribute `token: Optional[str]`, `None` until planted.\n   - `plant(self, code: Path) -> str` writes `code / FILE_NAME` holding a new token `PREFIX + uuid4().hex`, stores it in `token` and returns it.\n   - `scan(self, folders: Sequence[Path]) -> List[Path]` returns every file below the folders (recursively) whose bytes contain the token, sorted. It returns `[]` when no token is planted, when a folder is missing, or when nothing holds the token.\n   - `remove(self, code: Path) -> None` deletes `code / FILE_NAME`, and does nothing when it is missing.\n\n3. Errors: `SEQaRunnerIsolationAborted` from `hscaffold.module.qa.runner.exception`, with attributes `reason: IncidentReason`, `path: Optional[str]`, `cause` and `action`. `IncidentReason` comes from `hscaffold.model.module.qa.runner.enums`: `CANARY_FOUND = \"canary-found\"`, `CHECKSUM_MISMATCH = \"checksum-mismatch\"`, `CODE_FILE = \"code-file\"`.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Egress allowlist and the egress proxy with its factory",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/egress/__init__.py",
      "src/hscaffold/module/qa/runner/egress/allowlist/__init__.py",
      "src/hscaffold/module/qa/runner/egress/allowlist/allowlist.py",
      "src/hscaffold/module/qa/runner/egress/proxy/__init__.py",
      "src/hscaffold/module/qa/runner/egress/proxy/proxy.py",
      "src/hscaffold/module/qa/runner/egress/proxy/factory/__init__.py",
      "src/hscaffold/module/qa/runner/egress/proxy/factory/factory.py"
    ],
    "brief": "Implement the egress control of the runner, and make the tests of K05 pass (`tests/e2e/qa/runner/egress/`). The pieces:\n- `EgressAllowlist` reads `module/qa/runner/image/egress-allowlist.txt`, or a given file, plus the extra hosts the run adds.\n- `EgressProxy` is an `AsyncRunnable` (D36): an asyncio HTTP proxy that serves CONNECT and absolute-form requests. It relays listed hosts, refuses the others with 403, and logs each refusal at WARNING.\n- `EgressProxyFactory` builds it. A runnable is built only in `factory/` (rule `runnable-factory`).\n\nSpecifications:\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md): the egress allowlist, and the example 'one allowed host reachable, a non-allowed host refused';\n- UC-F8-03 error flow 5 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md): the proxy refuses and the attempt is logged.\n\nRequirements:\n- Standard library only (`asyncio`); no new dependency.\n- `initialize` leaves the proxy already serving; `close` is safe at any point and cancels the relay tasks (no task leak, no warnings at the end of `asyncio.run`).\n- A refused host is never resolved or contacted.\n- Follow AGENT.md 'Lifecycle and factories', 'Logging' (the logger stored by each class itself and never passed by `src/`) and the banners, with async methods after the sync ones.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.egress.allowlist.allowlist`: `class EgressAllowlist`.\n   - `DEFAULT: ClassVar[Tuple[str, ...]] = (\"image\", \"egress-allowlist.txt\")`, relative to the folder `hscaffold/module/qa/runner/`. `DEFAULT_PORT: ClassVar[int] = 443`.\n   - `__init__(self, path: Optional[Path] = None, extra: Sequence[str] = (), logger: Optional[Logger] = None) -> None`. When `path` is None, the shipped file is read. The `extra` entries come after the file's.\n   - `hosts(self) -> List[str]` returns the file's entries then `extra`, lower-cased, in order, without duplicates. There is one entry per non-blank line, `#` starts a comment, and an entry is `host` or `host:port`. It raises `SEQaRunnerAllowlistUnreadable` when the file is missing or unreadable, or when an entry holds white space, `://`, `/`, or a port outside 1 to 65535.\n   - `allows(self, host: str, port: int) -> bool` is True when `host:port` or the bare `host` is listed, ignoring case. It raises as `hosts` does.\n\n2. `hscaffold.module.qa.runner.egress.proxy.proxy`: `class EgressProxy(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `REFUSED_STATUS: ClassVar[int] = 403`, `ESTABLISHED_STATUS: ClassVar[int] = 200`, `UNREACHABLE_STATUS: ClassVar[int] = 502`\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`. Attributes: `port: int` (the bound port after `initialize`), `allowed: List[str]` and `refused: List[str]` (each `host:port` tried, in order).\n   - `@property address -> str` returns `f\"http://{host}:{port}\"`.\n   - `async initialize()` listens (port 0 picks a free port) and is already serving when it returns. It raises `SEQaRunnerEgressFailed` when it cannot listen.\n   - `async run()` serves until `close()`.\n   - `async close()` stops listening and drops the open tunnels. It is safe before `initialize` or after a failed one.\n   - Protocol: it reads one request head.\n     - `CONNECT host:port HTTP/1.1` for a listed host: connects to the origin, answers `HTTP/1.1 200 Connection established\\r\\n\\r\\n` and relays both ways. If the origin is unreachable, it answers `HTTP/1.1 502 Bad Gateway\\r\\n\\r\\n`.\n     - `CONNECT` for a host that is not listed: answers `HTTP/1.1 403 Forbidden\\r\\n\\r\\n`, logs at WARNING `Refused egress to %s.` with `host:port`, appends to `refused`, and never opens a connection.\n     - An absolute-form request (`GET http://host[:port]/path HTTP/1.1`, port 80 by default) is decided the same way and, when listed, forwarded to the origin with its answer relayed.\n\n3. `hscaffold.module.qa.runner.egress.proxy.factory.factory`: `class EgressProxyFactory(RunnableFactory[EgressProxy])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> EgressProxy`, which never passes a logger.\n\n4. Errors from `hscaffold.module.qa.runner.exception`: `SEQaRunnerAllowlistUnreadable` and `SEQaRunnerEgressFailed`, each with `.cause` and `.action`.\n\n5. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `__init__(self) -> None`, `start(self) -> None`, `stop(self) -> None` and the attribute `port: int`. It serves on 127.0.0.1 in a thread and answers `HTTP/1.1 200 OK` to any request.",
    "done_when": "`uv run pytest tests/e2e/qa/runner/egress -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/egress` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.egress.allowlist.allowlist`: `class EgressAllowlist`.\n   - `DEFAULT: ClassVar[Tuple[str, ...]] = (\"image\", \"egress-allowlist.txt\")`, relative to the folder `hscaffold/module/qa/runner/`. `DEFAULT_PORT: ClassVar[int] = 443`.\n   - `__init__(self, path: Optional[Path] = None, extra: Sequence[str] = (), logger: Optional[Logger] = None) -> None`. When `path` is None, the shipped file is read. The `extra` entries come after the file's.\n   - `hosts(self) -> List[str]` returns the file's entries then `extra`, lower-cased, in order, without duplicates. There is one entry per non-blank line, `#` starts a comment, and an entry is `host` or `host:port`. It raises `SEQaRunnerAllowlistUnreadable` when the file is missing or unreadable, or when an entry holds white space, `://`, `/`, or a port outside 1 to 65535.\n   - `allows(self, host: str, port: int) -> bool` is True when `host:port` or the bare `host` is listed, ignoring case. It raises as `hosts` does.\n\n2. `hscaffold.module.qa.runner.egress.proxy.proxy`: `class EgressProxy(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `REFUSED_STATUS: ClassVar[int] = 403`, `ESTABLISHED_STATUS: ClassVar[int] = 200`, `UNREACHABLE_STATUS: ClassVar[int] = 502`\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`. Attributes: `port: int` (the bound port after `initialize`), `allowed: List[str]` and `refused: List[str]` (each `host:port` tried, in order).\n   - `@property address -> str` returns `f\"http://{host}:{port}\"`.\n   - `async initialize()` listens (port 0 picks a free port) and is already serving when it returns. It raises `SEQaRunnerEgressFailed` when it cannot listen.\n   - `async run()` serves until `close()`.\n   - `async close()` stops listening and drops the open tunnels. It is safe before `initialize` or after a failed one.\n   - Protocol: it reads one request head.\n     - `CONNECT host:port HTTP/1.1` for a listed host: connects to the origin, answers `HTTP/1.1 200 Connection established\\r\\n\\r\\n` and relays both ways. If the origin is unreachable, it answers `HTTP/1.1 502 Bad Gateway\\r\\n\\r\\n`.\n     - `CONNECT` for a host that is not listed: answers `HTTP/1.1 403 Forbidden\\r\\n\\r\\n`, logs at WARNING `Refused egress to %s.` with `host:port`, appends to `refused`, and never opens a connection.\n     - An absolute-form request (`GET http://host[:port]/path HTTP/1.1`, port 80 by default) is decided the same way and, when listed, forwarded to the origin with its answer relayed.\n\n3. `hscaffold.module.qa.runner.egress.proxy.factory.factory`: `class EgressProxyFactory(RunnableFactory[EgressProxy])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, allowlist: EgressAllowlist, host: str = \"127.0.0.1\", port: int = 0, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> EgressProxy`, which never passes a logger.\n\n4. Errors from `hscaffold.module.qa.runner.exception`: `SEQaRunnerAllowlistUnreadable` and `SEQaRunnerEgressFailed`, each with `.cause` and `.action`.\n\n5. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `__init__(self) -> None`, `start(self) -> None`, `stop(self) -> None` and the attribute `port: int`. It serves on 127.0.0.1 in a thread and answers `HTTP/1.1 200 OK` to any request.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Container runtime lookup and the ephemeral non-root runner container with its factory",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/container/__init__.py",
      "src/hscaffold/module/qa/runner/container/container.py",
      "src/hscaffold/module/qa/runner/container/runtime/__init__.py",
      "src/hscaffold/module/qa/runner/container/runtime/runtime.py",
      "src/hscaffold/module/qa/runner/container/factory/__init__.py",
      "src/hscaffold/module/qa/runner/container/factory/factory.py",
      "src/hscaffold/module/qa/runner/container/network/__init__.py",
      "src/hscaffold/module/qa/runner/container/network/factory/__init__.py",
      "src/hscaffold/module/qa/runner/container/network/factory/factory.py",
      "src/hscaffold/module/qa/runner/container/network/network.py"
    ],
    "brief": "Implement the pieces below, and make the tests of K06 pass (`tests/e2e/qa/runner/container/`, with the stand-in `tests/e2e/qa/runner/stand_in_runtime.py`):\n- `ContainerRuntime` finds Docker or Podman, and names the runtime to install when none is found.\n- `RunnerContainer` is the one `AsyncRunnable` of a run that starts a process (rule `process-runnable`). Its container is ephemeral (`--rm`) and non-root, has a read-only root, all capabilities dropped and no new privileges. It sits on the internal network named in the settings, reaches out through the egress proxy only, mounts the specification export and the deny rules read-only, and gets no credential variable.\n- `RunnerContainerFactory` builds it.\n\nSpecifications:\n- UC-F8-03 step 4, error flow 2 and the 'Isolation first' note (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-04, which forbids credentials for the code repository or the registry (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).\n\nRequirements:\n- **Never log an environment value**: only variable names and counts.\n- Use `asyncio.create_subprocess_exec` with an argument list, never a shell.\n- `close` kills a running child and is safe at any point.\n- Do not add host-specific code; `shutil.which` handles Windows suffixes.\n- Follow AGENT.md 'Lifecycle and factories' and 'Logging'.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\nSettings used: `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) has the fields `runtimes: List[str]`, `image: str`, `user: str` (non-root `uid:gid`), `network: str`, `code_extensions: List[str]`, `credential_variables: List[str]`, `deny_rules: List[str]`, `refused_host: str` and `probe_timeout_s: float = 5.0`, with kebab-case keys. `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`) gives the shipped settings: `runtimes` is `[docker, podman]`, `user` is `65534:65534`, `network` is `hscaffold-qa`, and `GITHUB_TOKEN` and `GH_TOKEN` are among the `credential_variables`.\n\n1. `hscaffold.module.qa.runner.container.runtime.runtime`: `class ContainerRuntime`.\n   - `__init__(self, settings: RunnerSettings, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`. `search_path` is a `PATH`-like string; when None, the process's `PATH` is used.\n   - `find(self) -> List[str]` returns `[absolute path]` of the first of `settings.runtimes` that `shutil.which(name, path=search_path)` finds. It raises `SEQaRunnerRuntimeMissing` (`hscaffold.module.qa.runner.exception`) when none is found; its `cause` names every runtime of `settings.runtimes`, and its `action` names the first one, to be installed.\n\n2. `hscaffold.module.qa.runner.container.container`: `class RunnerContainer(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_MOUNT: ClassVar[str] = \"/spec\"`, `RULES_MOUNT: ClassVar[str] = \"/rules\"`, `OUTPUT_MOUNT: ClassVar[str] = \"/out\"`, `LOG_FILE: ClassVar[str] = \"runner.log\"`\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`. When `image` is None, `settings.image` is used. Attribute `exit_code: Optional[int]`, None until run.\n   - `command_line(self) -> List[str]` returns exactly `[*runtime, \"run\", \"--rm\", \"--user\", settings.user, \"--read-only\", \"--cap-drop\", \"ALL\", \"--security-opt\", \"no-new-privileges\", \"--network\", settings.network, \"--env\", f\"HTTP_PROXY={proxy}\", \"--env\", f\"HTTPS_PROXY={proxy}\", \"--volume\", f\"{spec}:/spec:ro\", \"--volume\", f\"{rules}:/rules:ro\", \"--volume\", f\"{output}:/out\", image, *command]`. It never holds a credential variable or the home folder.\n   - `async initialize()` creates `output` when it is missing.\n   - `async run()` starts `command_line()` with `asyncio.create_subprocess_exec`. The child's environment is the process's environment without any name of `settings.credential_variables`, and its stdout and stderr go to `output / LOG_FILE`. It waits and stores `exit_code`. A non-zero exit is no error.\n   - `async close()` kills the process if it still runs, and is safe before `initialize`.\n\n3. `hscaffold.module.qa.runner.container.factory.factory`: `class RunnerContainerFactory(RunnableFactory[RunnerContainer])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> RunnerContainer`, which never passes a logger.\n\n4. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, run as `[sys.executable, <path>, \"run\", ...]`:\n   - It finds the output folder from the `--volume <source>:/out` argument.\n   - It writes `<source>/arguments.json`: the JSON list of its arguments after the script path, starting with `run`.\n   - It writes `<source>/environment.json`: the sorted JSON list of the names in its environment.\n   - When `HSCAFFOLD_STAND_IN_COPY` names a file, it copies that file into `<source>/`.\n   - It exits with the integer in `HSCAFFOLD_STAND_IN_EXIT`, 0 by default.\n   - It has no class and uses only the standard library, under an `if __name__ == \"__main__\":` guard.",
    "done_when": "`uv run pytest tests/e2e/qa/runner/container -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/container` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\nSettings used: `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) has the fields `runtimes: List[str]`, `image: str`, `user: str` (non-root `uid:gid`), `network: str`, `code_extensions: List[str]`, `credential_variables: List[str]`, `deny_rules: List[str]`, `refused_host: str` and `probe_timeout_s: float = 5.0`, with kebab-case keys. `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`) gives the shipped settings: `runtimes` is `[docker, podman]`, `user` is `65534:65534`, `network` is `hscaffold-qa`, and `GITHUB_TOKEN` and `GH_TOKEN` are among the `credential_variables`.\n\n1. `hscaffold.module.qa.runner.container.runtime.runtime`: `class ContainerRuntime`.\n   - `__init__(self, settings: RunnerSettings, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`. `search_path` is a `PATH`-like string; when None, the process's `PATH` is used.\n   - `find(self) -> List[str]` returns `[absolute path]` of the first of `settings.runtimes` that `shutil.which(name, path=search_path)` finds. It raises `SEQaRunnerRuntimeMissing` (`hscaffold.module.qa.runner.exception`) when none is found; its `cause` names every runtime of `settings.runtimes`, and its `action` names the first one, to be installed.\n\n2. `hscaffold.module.qa.runner.container.container`: `class RunnerContainer(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_MOUNT: ClassVar[str] = \"/spec\"`, `RULES_MOUNT: ClassVar[str] = \"/rules\"`, `OUTPUT_MOUNT: ClassVar[str] = \"/out\"`, `LOG_FILE: ClassVar[str] = \"runner.log\"`\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`. When `image` is None, `settings.image` is used. Attribute `exit_code: Optional[int]`, None until run.\n   - `command_line(self) -> List[str]` returns exactly `[*runtime, \"run\", \"--rm\", \"--user\", settings.user, \"--read-only\", \"--cap-drop\", \"ALL\", \"--security-opt\", \"no-new-privileges\", \"--network\", settings.network, \"--env\", f\"HTTP_PROXY={proxy}\", \"--env\", f\"HTTPS_PROXY={proxy}\", \"--volume\", f\"{spec}:/spec:ro\", \"--volume\", f\"{rules}:/rules:ro\", \"--volume\", f\"{output}:/out\", image, *command]`. It never holds a credential variable or the home folder.\n   - `async initialize()` creates `output` when it is missing.\n   - `async run()` starts `command_line()` with `asyncio.create_subprocess_exec`. The child's environment is the process's environment without any name of `settings.credential_variables`, and its stdout and stderr go to `output / LOG_FILE`. It waits and stores `exit_code`. A non-zero exit is no error.\n   - `async close()` kills the process if it still runs, and is safe before `initialize`.\n\n3. `hscaffold.module.qa.runner.container.factory.factory`: `class RunnerContainerFactory(RunnableFactory[RunnerContainer])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`.\n   - `__init__(self, runtime: Sequence[str], settings: RunnerSettings, spec: Path, rules: Path, output: Path, proxy: str, command: Sequence[str] = (), image: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n   - `create(self) -> RunnerContainer`, which never passes a logger.\n\n4. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, run as `[sys.executable, <path>, \"run\", ...]`:\n   - It finds the output folder from the `--volume <source>:/out` argument.\n   - It writes `<source>/arguments.json`: the JSON list of its arguments after the script path, starting with `run`.\n   - It writes `<source>/environment.json`: the sorted JSON list of the names in its environment.\n   - When `HSCAFFOLD_STAND_IN_COPY` names a file, it copies that file into `<source>/`.\n   - It exits with the integer in `HSCAFFOLD_STAND_IN_EXIT`, 0 by default.\n   - It has no class and uses only the standard library, under an `if __name__ == \"__main__\":` guard.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The isolated run: IsolatedRun, its factory and the isolation incident file",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/run/run.py",
      "src/hscaffold/module/qa/runner/run/incident/__init__.py",
      "src/hscaffold/module/qa/runner/run/incident/incident.py",
      "src/hscaffold/module/qa/runner/run/factory/__init__.py",
      "src/hscaffold/module/qa/runner/run/factory/factory.py"
    ],
    "brief": "Implement the following, and make the tests of K07 pass (`tests/e2e/qa/runner/run/test_isolation.py`, `test_identity.py`, `test_degraded.py`, `test_runtime.py`):\n- `IsolatedRun`, the AsyncRunnable of one run of the fleet. It ties together the run key and the ledger (K11), the export and the canary (K12), the egress proxy (K13) and the runner container (K14).\n- `IsolatedRunFactory`, which builds it.\n- `IsolationIncident`, which writes `ISOLATION_INCIDENT.md`.\n\nSpecifications:\n- UC-F8-03 main flow 2 to 4 and 9, alternative flows 1, 2 and 4, error flows 1, 2 and 6 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);\n- BR-F8-02 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): this ticket runs the given command in the runner and records the run. Script results, verdicts and filing belong to T8.05 and T8.06.\n\nRequirements:\n- Restoring the test environment and checking that it answers (`aborted-env`) are not delivered here.\n- Cost limits wait for Q11.\n- `close` must leave no canary in the code and no export, even after a failure.\n- The incident file names the file, never its content or the token.\n- Build `EgressProxy` and `RunnerContainer` only through their factories, and never pass a logger.\n- Follow AGENT.md 'Lifecycle and factories', 'Logging' and 'Messages'.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.run.run`: `class IsolatedRun(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_FOLDER: ClassVar[str] = \"spec\"`, `RULES_FOLDER: ClassVar[str] = \"rules\"`, `OUTPUT_FOLDER: ClassVar[str] = \"output\"`, `RULES_FILE: ClassVar[str] = \"deny-rules.json\"`\n   - `__init__(self, run_input: RunInput, specs: Path, code: Path, runs: Path, target: str, settings: RunnerSettings, runtime: Optional[Sequence[str]] = None, contract: Optional[str] = None, command: Sequence[str] = (), allowlist: Optional[Path] = None, force: bool = False, logger: Optional[Logger] = None) -> None`\n     - `target` is the product's public address, an HTTP(S) URL. Its `host:port` (port 80 or 443 by scheme when absent) is added to the allowlist.\n     - `contract` is the URL of the product's test-environment contract. When it is None, the run is degraded.\n     - `runtime` is the runtime command prefix. When it is None, `ContainerRuntime(settings).find()` is used.\n   - Results: `record: Optional[RunRecord]` (the finished record, or the stored one on a duplicate) and `duplicate: bool` (True when nothing was started because the run key is running, or completed without `force`).\n   - `async initialize()` does, in order:\n     1. `key = RunKey().compute(run_input)`. If `RunLedger(runs).latest(key)` is `running`, or `completed` without `force`, then `duplicate = True`, `record` is that record, and nothing else happens.\n     2. The runtime is found. `SEQaRunnerRuntimeMissing` stops the run here, before any file is written.\n     3. `RunLedger(runs).claim(run_input, degraded=contract is None, force=force)`. `None` means a duplicate, as in step 1.\n     4. `SpecExport(settings.code_extensions).build(specs, <run folder>/spec)`, then `.verify(<run folder>/spec, run_input.spec_checksum)`.\n     5. `Canary().plant(code)`.\n     6. It writes `<run folder>/rules/deny-rules.json` as `{\"deny-rules\": settings.deny_rules}`.\n     7. It starts an `EgressProxy` from `EgressProxyFactory(EgressAllowlist(allowlist, extra=[<target host:port>])).create()`.\n   - `async run()` does nothing on a duplicate. Otherwise it runs `RunnerContainerFactory(runtime, settings, spec, rules, output, proxy.address, command).create().execute()`, then `Canary.scan([<run folder>])`. A hit aborts as below with `IncidentReason.CANARY_FOUND`. Otherwise it writes the record as `completed`.\n   - Abort on isolation (export refused, checksum mismatch, canary found):\n     - it writes `run.json` with `status` `aborted-isolation`, its `reason`, and `incident_file` set to the relative path of the offending file;\n     - it writes `<run folder>/ISOLATION_INCIDENT.md` through `IsolationIncident`;\n     - it raises `SEQaRunnerIsolationAborted` (with `reason` and `path`).\n     - No container is started for an export refusal or a checksum mismatch, and nothing is filed.\n   - `async close()` stops the proxy and removes the canary from `code` and the export from the run folder. It keeps `run.json`, `output/`, `rules/` and the incident file, and is safe after a failed `initialize`.\n\n2. `hscaffold.module.qa.runner.run.incident.incident`: `class IsolationIncident`.\n   - `FILE_NAME: ClassVar[str] = \"ISOLATION_INCIDENT.md\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path` writes `folder / FILE_NAME`, naming the reason's value and the file's relative path, never the file's content or the canary token.\n\n3. `hscaffold.module.qa.runner.run.factory.factory`: `class IsolatedRunFactory(RunnableFactory[IsolatedRun])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`. Its `__init__` takes the same parameters as `IsolatedRun`, and `create(self) -> IsolatedRun` never passes a logger.\n\n4. Building blocks the run uses, with the names the tests rely on:\n   - `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`): `release`, `build`, `spec_checksum` (64 hex), `fleet_version`, `seed`.\n   - `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`): `run_id`, `run_key`, `run_input`, `attempt`, `status`, `degraded`, `reason`, `incident_file`.\n   - `RunStatus` and `IncidentReason` (`hscaffold.model.module.qa.runner.enums`).\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) and `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`).\n   - `RunKey().compute(run_input)` (`hscaffold.module.qa.runner.run.key.key`).\n   - `RunLedger(runs)` (`hscaffold.module.qa.runner.run.ledger.ledger`), with `RECORD_FILE = \"run.json\"`, a folder per `run_id`, and `latest(run_key)`.\n   - `SpecExport(code_extensions).checksum(folder)` (`hscaffold.module.qa.runner.export.export`).\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`), with `FILE_NAME = \".hscaffold-canary\"` and `PREFIX = \"hscaffold-canary-\"`.\n   - `SEQaRunnerIsolationAborted` (`reason`, `path`) and `SEQaRunnerRuntimeMissing` (`cause`, `action`), from `hscaffold.module.qa.runner.exception`.\n   - `RunVerdict` (`hscaffold.model.module.qa.verdict.verdict`) refuses `degraded=True` with `release_status` `pass` (`SERunVerdictDegradedPass`).\n\n5. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, used as `runtime=[sys.executable, <path>]`: it writes `arguments.json` (its arguments starting with `run`) and `environment.json` (its environment's names) into the `/out` mount source, copies the file named by `HSCAFFOLD_STAND_IN_COPY` into it, and exits with `HSCAFFOLD_STAND_IN_EXIT` (0 by default).",
    "done_when": "`uv run pytest tests/e2e/qa/runner -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.run.run`: `class IsolatedRun(AsyncRunnable)`, with `AsyncRunnable` from `hscaffold.core.runnable.asynchronous`.\n   - `SPEC_FOLDER: ClassVar[str] = \"spec\"`, `RULES_FOLDER: ClassVar[str] = \"rules\"`, `OUTPUT_FOLDER: ClassVar[str] = \"output\"`, `RULES_FILE: ClassVar[str] = \"deny-rules.json\"`\n   - `__init__(self, run_input: RunInput, specs: Path, code: Path, runs: Path, target: str, settings: RunnerSettings, runtime: Optional[Sequence[str]] = None, contract: Optional[str] = None, command: Sequence[str] = (), allowlist: Optional[Path] = None, force: bool = False, logger: Optional[Logger] = None) -> None`\n     - `target` is the product's public address, an HTTP(S) URL. Its `host:port` (port 80 or 443 by scheme when absent) is added to the allowlist.\n     - `contract` is the URL of the product's test-environment contract. When it is None, the run is degraded.\n     - `runtime` is the runtime command prefix. When it is None, `ContainerRuntime(settings).find()` is used.\n   - Results: `record: Optional[RunRecord]` (the finished record, or the stored one on a duplicate) and `duplicate: bool` (True when nothing was started because the run key is running, or completed without `force`).\n   - `async initialize()` does, in order:\n     1. `key = RunKey().compute(run_input)`. If `RunLedger(runs).latest(key)` is `running`, or `completed` without `force`, then `duplicate = True`, `record` is that record, and nothing else happens.\n     2. The runtime is found. `SEQaRunnerRuntimeMissing` stops the run here, before any file is written.\n     3. `RunLedger(runs).claim(run_input, degraded=contract is None, force=force)`. `None` means a duplicate, as in step 1.\n     4. `SpecExport(settings.code_extensions).build(specs, <run folder>/spec)`, then `.verify(<run folder>/spec, run_input.spec_checksum)`.\n     5. `Canary().plant(code)`.\n     6. It writes `<run folder>/rules/deny-rules.json` as `{\"deny-rules\": settings.deny_rules}`.\n     7. It starts an `EgressProxy` from `EgressProxyFactory(EgressAllowlist(allowlist, extra=[<target host:port>])).create()`.\n   - `async run()` does nothing on a duplicate. Otherwise it runs `RunnerContainerFactory(runtime, settings, spec, rules, output, proxy.address, command).create().execute()`, then `Canary.scan([<run folder>])`. A hit aborts as below with `IncidentReason.CANARY_FOUND`. Otherwise it writes the record as `completed`.\n   - Abort on isolation (export refused, checksum mismatch, canary found):\n     - it writes `run.json` with `status` `aborted-isolation`, its `reason`, and `incident_file` set to the relative path of the offending file;\n     - it writes `<run folder>/ISOLATION_INCIDENT.md` through `IsolationIncident`;\n     - it raises `SEQaRunnerIsolationAborted` (with `reason` and `path`).\n     - No container is started for an export refusal or a checksum mismatch, and nothing is filed.\n   - `async close()` stops the proxy and removes the canary from `code` and the export from the run folder. It keeps `run.json`, `output/`, `rules/` and the incident file, and is safe after a failed `initialize`.\n\n2. `hscaffold.module.qa.runner.run.incident.incident`: `class IsolationIncident`.\n   - `FILE_NAME: ClassVar[str] = \"ISOLATION_INCIDENT.md\"`\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path` writes `folder / FILE_NAME`, naming the reason's value and the file's relative path, never the file's content or the canary token.\n\n3. `hscaffold.module.qa.runner.run.factory.factory`: `class IsolatedRunFactory(RunnableFactory[IsolatedRun])`, with `RunnableFactory` from `hscaffold.core.runnable.factory.factory`. Its `__init__` takes the same parameters as `IsolatedRun`, and `create(self) -> IsolatedRun` never passes a logger.\n\n4. Building blocks the run uses, with the names the tests rely on:\n   - `RunInput` (`hscaffold.model.module.qa.runner.run.input.input`): `release`, `build`, `spec_checksum` (64 hex), `fleet_version`, `seed`.\n   - `RunRecord` (`hscaffold.model.module.qa.runner.run.record.record`): `run_id`, `run_key`, `run_input`, `attempt`, `status`, `degraded`, `reason`, `incident_file`.\n   - `RunStatus` and `IncidentReason` (`hscaffold.model.module.qa.runner.enums`).\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`) and `RunnerSettingsSection().read()` (`hscaffold.module.qa.runner.settings.settings`).\n   - `RunKey().compute(run_input)` (`hscaffold.module.qa.runner.run.key.key`).\n   - `RunLedger(runs)` (`hscaffold.module.qa.runner.run.ledger.ledger`), with `RECORD_FILE = \"run.json\"`, a folder per `run_id`, and `latest(run_key)`.\n   - `SpecExport(code_extensions).checksum(folder)` (`hscaffold.module.qa.runner.export.export`).\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`), with `FILE_NAME = \".hscaffold-canary\"` and `PREFIX = \"hscaffold-canary-\"`.\n   - `SEQaRunnerIsolationAborted` (`reason`, `path`) and `SEQaRunnerRuntimeMissing` (`cause`, `action`), from `hscaffold.module.qa.runner.exception`.\n   - `RunVerdict` (`hscaffold.model.module.qa.verdict.verdict`) refuses `degraded=True` with `release_status` `pass` (`SERunVerdictDegradedPass`).\n\n5. Test stand-in `tests/e2e/qa/runner/stand_in_runtime.py`, used as `runtime=[sys.executable, <path>]`: it writes `arguments.json` (its arguments starting with `run`) and `environment.json` (its environment's names) into the `/out` mount source, copies the file named by `HSCAFFOLD_STAND_IN_COPY` into it, and exits with `HSCAFFOLD_STAND_IN_EXIT` (0 by default).",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "The QA doctor module: allowed host reachable, other host refused, canary in no output",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/qa/runner/doctor/__init__.py",
      "src/hscaffold/module/qa/runner/doctor/doctor.py"
    ],
    "brief": "Implement `QaDoctor`, the module behind `hscaffold qa doctor`, and make `tests/e2e/qa/runner/doctor/test_doctor.py` (K08) pass. It runs three checks:\n- through a fresh egress proxy, the first allowlisted host is reachable;\n- the settings' refused host gets 403 and is logged;\n- a canary planted in the project is found in no file of the specification export, which is also checked for source-code files.\n\nIt also reports whether a container runtime is installed, without failing on it.\n\nSpecifications:\n- the roadmap row of T8.04 (docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21);\n- UC-F8-03 preconditions (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md).\n\nRequirements:\n- Print only through `TerminalConsole.line`, the way the lifecycle doctor does (`src/hscaffold/module/lifecycle/doctor/doctor.py`); never `print`.\n- Build the proxy only through `EgressProxyFactory`, and close it and remove the canary and the temporary export whatever happens.\n- No Typer here: commands live in `command/`.\n- Follow AGENT.md 'Logging', 'Messages' and the banners, with async methods after the sync ones.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.\n   - `SPECS: ClassVar[Tuple[str, ...]] = (\"docs\", \"specs\")`, the specification folder relative to the project.\n   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n     - When `settings` is None, `RunnerSettingsSection().read()` is used.\n     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.\n     - `search_path` is handed to `ContainerRuntime`.\n   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:\n     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.\n     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.\n     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.\n        - No hit: `DONE`.\n        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.\n        - No specification folder: `FAILED`, naming it.\n        - The canary and the temporary export are removed whatever happens.\n     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.\n   - Every probe waits at most `settings.probe_timeout_s`.\n   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.\n\n2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.\n   - `NAME: ClassVar[str] = \"doctor\"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]` returns `self.doctor`.\n   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option(\"--allowlist\", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.\n\n3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.\n   - `NAME: ClassVar[str] = \"qa\"`, plus `HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.\n   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.\n   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.\n\n4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.\n\n5. Building blocks used:\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);\n   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);\n   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);\n   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = \".hscaffold-canary\"`);\n   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);\n   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);\n   - the errors of `hscaffold.module.qa.runner.exception`.\n\n6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.",
    "done_when": "`uv run pytest tests/e2e/qa/runner/doctor -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/qa/runner/doctor` and `uv run mypy src/hscaffold/module/qa/runner` report nothing.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.\n   - `SPECS: ClassVar[Tuple[str, ...]] = (\"docs\", \"specs\")`, the specification folder relative to the project.\n   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n     - When `settings` is None, `RunnerSettingsSection().read()` is used.\n     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.\n     - `search_path` is handed to `ContainerRuntime`.\n   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:\n     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.\n     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.\n     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.\n        - No hit: `DONE`.\n        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.\n        - No specification folder: `FAILED`, naming it.\n        - The canary and the temporary export are removed whatever happens.\n     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.\n   - Every probe waits at most `settings.probe_timeout_s`.\n   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.\n\n2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.\n   - `NAME: ClassVar[str] = \"doctor\"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]` returns `self.doctor`.\n   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option(\"--allowlist\", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.\n\n3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.\n   - `NAME: ClassVar[str] = \"qa\"`, plus `HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.\n   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.\n   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.\n\n4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.\n\n5. Building blocks used:\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);\n   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);\n   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);\n   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = \".hscaffold-canary\"`);\n   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);\n   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);\n   - the errors of `hscaffold.module.qa.runner.exception`.\n\n6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "The hscaffold qa group and its doctor command, registered in the root command",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16"
    ],
    "files": [
      "src/hscaffold/command/qa/__init__.py",
      "src/hscaffold/command/qa/qa.py",
      "src/hscaffold/command/qa/doctor.py",
      "src/hscaffold/command/hscaffold.py",
      "tests/core/exception/test_catalog.py"
    ],
    "brief": "Create the command classes of `hscaffold qa doctor` (command name proposed in the roadmap row of T8.04, docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21, and in UC-F8-03 'Commands and configuration', docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md). Make `tests/command/qa/test_doctor.py` and `tests/command/qa/test_qa.py` (K08) pass.\n\nWhat to write:\n- `QaDoctorCommand` in `command/qa/doctor.py`, on `LifecycleCommand`, modelled on `src/hscaffold/command/lifecycle/doctor.py`.\n- `QaCommand` in `command/qa/qa.py`, the `qa` group, modelled on `src/hscaffold/command/board/board.py`.\n- Register `QaCommand()` in `HscaffoldCommand.application()` of `src/hscaffold/command/hscaffold.py`, after `BoardCommand`, and add the qa group to its `Returns:` docstring.\n\nRules (AGENT.md's top section):\n- Typer only in `command/`;\n- a command class holds no logic (no branch, loop, `try`, `with` or comprehension) and calls a module;\n- nothing reads `sys.argv`.\n\nOther tickets: T8.02 (planned in parallel) will add its `personas` sub-command to this `qa` group. `src/hscaffold/command/hscaffold.py` is held by T7.01, so this ticket starts only once T7.01 has merged (TKT-16); change nothing else in that file.\n\nInterface (the tests and the code meet on it): Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.\n   - `SPECS: ClassVar[Tuple[str, ...]] = (\"docs\", \"specs\")`, the specification folder relative to the project.\n   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n     - When `settings` is None, `RunnerSettingsSection().read()` is used.\n     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.\n     - `search_path` is handed to `ContainerRuntime`.\n   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:\n     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.\n     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.\n     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.\n        - No hit: `DONE`.\n        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.\n        - No specification folder: `FAILED`, naming it.\n        - The canary and the temporary export are removed whatever happens.\n     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.\n   - Every probe waits at most `settings.probe_timeout_s`.\n   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.\n\n2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.\n   - `NAME: ClassVar[str] = \"doctor\"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]` returns `self.doctor`.\n   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option(\"--allowlist\", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.\n\n3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.\n   - `NAME: ClassVar[str] = \"qa\"`, plus `HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.\n   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.\n   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.\n\n4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.\n\n5. Building blocks used:\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);\n   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);\n   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);\n   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = \".hscaffold-canary\"`);\n   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);\n   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);\n   - the errors of `hscaffold.module.qa.runner.exception`.\n\n6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.",
    "done_when": "`uv run pytest tests/command/qa tests/e2e/qa/runner -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` report nothing. `uv run hscaffold qa --help` lists `doctor`.",
    "interface": "Every module starts with `from __future__ import annotations`.\n\n1. `hscaffold.module.qa.runner.doctor.doctor`: `class QaDoctor`.\n   - `SPECS: ClassVar[Tuple[str, ...]] = (\"docs\", \"specs\")`, the specification folder relative to the project.\n   - `__init__(self, project: Path, allowlist: Optional[Path] = None, settings: Optional[RunnerSettings] = None, console: Optional[TerminalConsole] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None`\n     - When `settings` is None, `RunnerSettingsSection().read()` is used.\n     - When `console` is None, a new `TerminalConsole` of `hscaffold.core.terminal.output.console.console` is used.\n     - `search_path` is handed to `ContainerRuntime`.\n   - `async doctor(self) -> ExitCode` prints one `console.line(kind, text)` per check, with `LineKind` of `hscaffold.core.terminal.output.theme.enums`. It returns `ExitCode.SUCCESS` (`hscaffold.core.exception.enums`) when the three isolation checks pass, else `ExitCode.FAILURE`. The checks:\n     1. Allowed: through a fresh `EgressProxy` built by `EgressProxyFactory(EgressAllowlist(allowlist)).create()`, a `CONNECT` to the first allowlist host (port 443 when none is given) is answered 200: `LineKind.DONE`, naming the host. Otherwise `LineKind.FAILED`. An empty allowlist gives `FAILED`, naming the allowlist file.\n     2. Refused: a `CONNECT` to `settings.refused_host:443` through the same proxy is answered 403 and is in `proxy.refused`: `DONE`, naming the host and saying the refusal was logged. Otherwise `FAILED`.\n     3. Canary: it plants a `Canary` in `project`, builds a `SpecExport(settings.code_extensions)` of `project/docs/specs` into a temporary folder, and scans that folder.\n        - No hit: `DONE`.\n        - A hit, or a refused export (`SEQaRunnerIsolationAborted`, named with its reason and path): `FAILED`.\n        - No specification folder: `FAILED`, naming it.\n        - The canary and the temporary export are removed whatever happens.\n     4. Runtime: `ContainerRuntime(settings, search_path).find()` gives `LineKind.INFORMATION` naming the runtime, or, when it raises, `LineKind.WARNING` naming the runtime to install. It never changes the exit code.\n   - Every probe waits at most `settings.probe_timeout_s`.\n   - It raises `SEQaRunnerSettingsUnreadable` when the settings cannot be read, and `SEQaRunnerAllowlistUnreadable` when the allowlist cannot.\n\n2. `hscaffold.command.qa.doctor`: `class QaDoctorCommand(LifecycleCommand)`, with `LifecycleCommand` from `hscaffold.command.lifecycle.lifecycle`.\n   - `NAME: ClassVar[str] = \"doctor\"`, plus `HELP: ClassVar[str]` and `ALLOWLIST_HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None`\n   - `callback(self) -> Callable[..., None]` returns `self.doctor`.\n   - `doctor(self, ctx: typer.Context, allowlist: Annotated[Optional[Path], typer.Option(\"--allowlist\", help=QaDoctorCommand.ALLOWLIST_HELP)] = None) -> None` runs `asyncio.run(QaDoctor(self._roots().project, allowlist).doctor())` and leaves with that code through `self._leave(ctx, code)`. It holds no logic.\n\n3. `hscaffold.command.qa.qa`: `class QaCommand(LifecycleCommand)`.\n   - `NAME: ClassVar[str] = \"qa\"`, plus `HELP: ClassVar[str]`.\n   - `__init__(self, logger: Optional[Logger] = None) -> None` sets `self.doctor = QaDoctorCommand()`.\n   - `callback(self) -> Callable[..., None]` returns `self.doctor.callback()`.\n   - `register(self, app: typer.Typer) -> None` adds a `qa` Typer group (`no_args_is_help=True`) that holds `doctor`.\n\n4. `hscaffold.command.hscaffold.HscaffoldCommand.application()` registers `QaCommand()`, so `hscaffold qa doctor [--allowlist <file>]` runs from the console script. The exit codes are those of `ErrorReport.guard`: 0 on success, 1 on failure.\n\n5. Building blocks used:\n   - `RunnerSettings` (`hscaffold.model.module.qa.runner.settings.settings`; fields `runtimes`, `image`, `user`, `network`, `code_extensions`, `credential_variables`, `deny_rules`, `refused_host` (shipped as `example.com`) and `probe_timeout_s`);\n   - `RunnerSettingsSection` (`hscaffold.module.qa.runner.settings.settings`);\n   - `EgressAllowlist(path, extra)` (`hscaffold.module.qa.runner.egress.allowlist.allowlist`);\n   - `EgressProxyFactory(allowlist).create()` (`hscaffold.module.qa.runner.egress.proxy.factory.factory`), giving an `EgressProxy` with `initialize()`, `close()`, `address`, `port` and `refused`;\n   - `Canary` (`hscaffold.module.qa.runner.canary.canary`; `FILE_NAME = \".hscaffold-canary\"`);\n   - `SpecExport` (`hscaffold.module.qa.runner.export.export`);\n   - `ContainerRuntime` (`hscaffold.module.qa.runner.container.runtime.runtime`);\n   - the errors of `hscaffold.module.qa.runner.exception`.\n\n6. Test helper `tests/e2e/qa/runner/egress/stand_in_server.py`: `class StandInServer` with `start()`, `stop()` and `port: int`, a local server on 127.0.0.1 used as the allowed host `127.0.0.1:<port>`.",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "READMEs of the QA module and of the QA models: the isolated runner",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/qa/README.md",
      "src/hscaffold/module/qa/.graphify/",
      "src/hscaffold/model/module/qa/README.md",
      "src/hscaffold/model/module/qa/.graphify/"
    ],
    "brief": "Update the READMEs of `src/hscaffold/module/qa/` and `src/hscaffold/model/module/qa/` for the isolated runner (TKT-29, AGENT.md 'READMEs', the `readme` skill in `.claude/skills/readme/`).\n\nIn `module/qa/README.md`:\n- Update the status badge and the status note: contracts and the isolated runner are built, and the `qa doctor` command exists.\n- Update the T8.04 row of the ticket table.\n- Add prose on how a run works:\n  - the run key and the ledger, so that one event delivered twice gives one run;\n  - the read-only export and its checksum, and the refusal of a code file;\n  - the canary;\n  - the egress allowlist and proxy;\n  - the ephemeral non-root container and its arguments;\n  - degraded mode without a test-environment contract;\n  - `ISOLATION_INCIDENT.md`;\n  - `hscaffold qa doctor`.\n- Add a Mermaid diagram of the run (it can follow the flowchart of UC-F8-03).\n- Update the structure tree with `runner/` and its sub-folders, including `image/Dockerfile` and `image/egress-allowlist.txt`.\n- Update the related documentation.\n\nIn `model/module/qa/README.md`, describe `RunInput`, `RunRecord`, `RunnerSettings` and the enums `IncidentReason` and `RunStatus`, with their keys.\n\nRedraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nLink, as relative paths:\n- UC-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md);\n- BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md);\n- BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md);\n- E-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md);\n- D14 (docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md).\n\nState only what the code and the specifications say, in plain British English, without em dashes. Do not touch the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/README.md`): the integration redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` print nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K19",
    "title": "READMEs of the command line and of conf/: the qa group and the qa-runner section",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K17"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update two READMEs (TKT-29, AGENT.md 'READMEs', the `readme` skill):\n- `src/hscaffold/command/README.md`: add the `qa` group and its `doctor` sub-command with its `--allowlist` option and exit codes to the command table, the prose and the structure tree (`command/qa/qa.py`, `command/qa/doctor.py`), and link UC-F8-03 (docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) and BR-F8-04 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md).\n- `src/hscaffold/conf/README.md`: add the `qa-runner` section of `app.yaml` to its table of sections, with what each key holds and the class that reads it (`RunnerSettingsSection` in `module/qa/runner/settings/settings.py`). Link BR-F8-01 (docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) and BR-F8-04.\n\nRedraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dashes, nothing the code and the specifications do not say.\n\n`src/hscaffold/command/README.md` is held by T3.37 and T7.01: this ticket starts only once they have merged (TKT-16), and this task then starts from their version.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
