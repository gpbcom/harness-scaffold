# 🎫 T8.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A replay runs the stored script, starts no agent and uses the isolation of a run, or says it is degraded or refused ([`docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md`](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [TICKET.md](TICKET.md), criteria 8 and 9).
- The script alone decides the verdict ([`docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md`](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md)).
- The project tool is only read ([`docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md`](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).
- A command class holds no logic, layers only use the ones below, and only an `AsyncRunnable` starts a process ([`AGENT.md`](../../../AGENT.md)).
- The output and exit code are the same on the three systems, apart from path separators ([`docs/specs/05-non-functional/platforms.md`](../../../docs/specs/05-non-functional/platforms.md)).
- No fact the specifications do not state (TKT-8); the command and its options are Proposed in [`docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md:74`](../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md#L74).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a replay is isolated | Refuse without `--local` | Play inside T8.04's container | No replay is usable without `--local`, and isolated replay is missing |
| [📜 D2](#d2) | How a stored script is run | A child process behind the `ScriptRunner` interface, answering with one JSON line | Import and call the script inside the engine | A protocol the specifications do not set |
| [📜 D3](#d3) | Shape of the dated replay entry | A `BugReplay` model in `BugReport.replays` | A separate replay file per finding | Every ledger file now carries `"replays": []` |
| [📜 D4](#d4) | What happens when the build is not named | Record `unknown` | Refuse a replay without a build | A passing replay can be recorded against an unknown build |
| [📜 D5](#d5) | Where the isolation refusal sits | In `QaReplayRun`, where the default host runner is built | In the command class | Code building `ProcessScriptRunner` directly is not gated |
| [📜 D6](#d6) | When the warning is printed | Before the run starts | Add it to the result lines | It also shows when no script is played |
| [📜 D7](#d7) | How the fingerprint of an item is found | The `qa-fp-` label, else the first word of the title | Add an operation to the adapter | Relies on the shape T8.06 files |
| [📜 D8](#d8) | Exit codes of the outcome | 1 reproduced, 0 not reproduced | 0 for any replay that ran | A reproduced bug and a replay failure both exit 1 |
| [📜 D9](#d9) | Where the ledger, scenarios and runs live | `ClassVar` folders `qa/ledger`, `qa/scenarios`, `qa/runs` | Read settings from `harness.yaml` | The folders cannot be changed |
| [📜 D10](#d10) | Quarantine of a script | The history is an argument, empty from the command line | Keep a flaky history store | A command-line replay is never quarantined |
| [📜 D11](#d11) | Which scenario file is used | The first in sorted order among the releases | Use the latest release | No stated reason for the order |
| [📜 D12](#d12) | Readers of what a sample script saw, in the tests | Three typed readers | A `TypedDict` for the file | Each reader parses the file again |

## <a id="d1"></a>📜 D1: How a replay is isolated

**Chosen:** Refuse without `--local` · **Where:** [`src/hscaffold/module/qa/replay/run/run.py:152-173`](../../../src/hscaffold/module/qa/replay/run/run.py#L152-L173) · **Source:** fix task FIX-K13+K14+K15+K12+K16+K05+K06+K07+K08+K17, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse a replay without `--local`, then play on the host | No script runs unisolated by accident. [`docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md:35`](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md#L35) allows `--local` with a warning (Proposed). Nothing outside the ticket's files changes. | A replay needs `--local` today. With it, the script runs as this user, with the project's files and the network; only the credential variables are removed. |
| A `ContainerScriptRunner` built from `RunnerNetwork`, `EgressProxy` and [`src/hscaffold/module/qa/runner/container/container.py`](../../../src/hscaffold/module/qa/runner/container/container.py), copying the script into the output folder and passing variables through `env` | Real isolation, as acceptance criterion 8 and BR-F8-04 describe. | The runner mounts no script and has no per-script timeout, so no image can play one stored script yet. |
| Play on the host by default (the first round of the work) | Works without any option. | The round-1 review made it a blocking finding: a replay must never be silently unisolated. |

**Trade-off:** isolation of acceptance criterion 8 is met only through the `--local` exception. It is the conservative option of TKT-8 until the runner can play one script.

**Revisit when:** the runner can mount one script and stop it after a timeout. Then the container runner becomes the default and `--local` the exception.

## <a id="d2"></a>📜 D2: How a stored script is run

**Chosen:** A child process behind the `ScriptRunner` interface, answering with one JSON line · **Where:** [`src/hscaffold/module/qa/replay/script/run/run.py:131-181`](../../../src/hscaffold/module/qa/replay/script/run/run.py#L131-L181) · **Source:** plan (Assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ A `ScriptPlayRun` child process, variables `HSCAFFOLD_QA_*`, a `ScriptAttempt` as the last stdout line | The script of the E-F8-02 example is a `.py` file and runs with the engine's interpreter. It reuses the abstract `ScriptRunner` of T8.05. Only an `AsyncRunnable` may start a process (rule `process-runnable`). A timeout can kill the whole process group. | Every script must follow a protocol that no specification states. The environment is rebuilt for each play. |
| Import the script and call a function in the engine process | No output to parse. | A script could crash or block the engine, and it would see every variable of the engine, credentials included. |

**Trade-off:** the protocol is ours, not the specifications'. A later specification may change it, and stored scripts with it.

**Revisit when:** a specification or T8.05 sets how a stored script is executed.

## <a id="d3"></a>📜 D3: Shape of the dated replay entry

**Chosen:** A `BugReplay` model in `BugReport.replays` · **Where:** [`src/hscaffold/model/module/qa/bug/replay/replay.py:24-46`](../../../src/hscaffold/model/module/qa/bug/replay/replay.py#L24-L46) · **Source:** plan (Assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ A list of `BugReplay` (date, build, outcome, degraded, failed-then, evidence) on the report | No existing field changes. The history travels with the finding, and the JSON contract gains one optional property. | E-F8-04 lists no such field, so the shape is chosen here. The file is rewritten at each replay. |
| A separate file of replays beside the ledger | The ledger record would stay exactly as before. | UC-F8-06 adds the entry to the finding, and a second file means a second format and contract. |

**Trade-off:** ledger files are slightly longer, and `BugState` does not change: proposing to close an item is the next run's report.

**Revisit when:** E-F8-04 defines a field for replays, or the history of a finding grows too long to keep in one file.

## <a id="d4"></a>📜 D4: What happens when the build is not named

**Chosen:** Record `unknown` · **Where:** [`src/hscaffold/module/qa/replay/replay.py:61`](../../../src/hscaffold/module/qa/replay/replay.py#L61) · **Source:** plan (Assumptions), review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `--build <name>`, `unknown` by default | Nothing gives the build of the target, and a replay stays usable without the option. | The entry may count towards closing an item without saying which build passed. |
| Refuse a replay without `--build` | Every entry names a real build. | An extra required option that UC-F8-06 does not list in its Proposed command line. |
| Read the build from the target | No option to type. | No contract gives the build of a target yet. |

**Trade-off:** the entry is honest about not knowing the build, at the cost of weaker evidence.

**Revisit when:** a test-environment contract gives the build, or a follow-up decides to require it.

## <a id="d5"></a>📜 D5: Where the isolation refusal sits

**Chosen:** In `QaReplayRun`, where the default host runner is built · **Where:** [`src/hscaffold/module/qa/replay/run/run.py:152-173`](../../../src/hscaffold/module/qa/replay/run/run.py#L152-L173) · **Source:** fix task

| Option | For | Against |
| --- | --- | --- |
| ✅ Gate in `QaReplayRun`; an injected runner is not gated | Every module caller that relies on the default is covered. The refusal comes after the finding, script and scenario checks, so their errors stay precise. | Direct builders of `ProcessScriptRunner` are not gated; its docstring says so. |
| Gate in the command class | Refuses earliest. | A command class holds no logic (rule `command-logic`). |
| Gate in `ProcessScriptRunner` or `ScriptPlayRun` | No way round it. | The refusal would come once the run has started, after the restore step, and the runner would need to know about `--local`. |

**Trade-off:** the guard is on the default path, not on the runner class.

**Revisit when:** another caller of `ProcessScriptRunner` appears.

## <a id="d6"></a>📜 D6: When the warning is printed

**Chosen:** Before the run starts · **Where:** [`src/hscaffold/module/qa/replay/replay.py:173-175`](../../../src/hscaffold/module/qa/replay/replay.py#L173-L175) · **Source:** fix task, review follow-up 3

| Option | For | Against |
| --- | --- | --- |
| ✅ Print `ReplayText.LOCAL` before `run.execute()` | It shows even when the script output is unreadable, and before the script runs, as BR-F8-04 asks. | It also prints for an unknown fingerprint or a missing script. |
| Add it to `ReplayText.lines` | All text of a replay in one place. | It would come after the play, and not at all when the output cannot be read. |
| Print it once `initialize` has accepted the finding | Only when a script really runs. | Not built; it is a follow-up of the review. |

**Trade-off:** a sometimes needless warning, in return for never missing it.

**Revisit when:** the follow-up is taken.

## <a id="d7"></a>📜 D7: How the fingerprint of an item is found

**Chosen:** The `qa-fp-` label, else the first word of the title · **Where:** [`src/hscaffold/module/qa/replay/item/item.py:81-109`](../../../src/hscaffold/module/qa/replay/item/item.py#L81-L109) · **Source:** plan (Assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ `read_item`, then label, then title | Only reads the tool (BR-F8-05) and needs no new adapter operation. Both shapes are the ones `BugBody` of T8.06 files. | An item edited by hand, or filed by something else, may carry neither. |
| A new adapter operation or a write that stores the fingerprint | A dedicated field. | Every adapter would have to implement it, and the plan allows no write or new operation. |

**Trade-off:** an item without the label or the title word cannot be replayed; the person gives the fingerprint instead.

**Revisit when:** the project-management interface gains a field for the fingerprint.

## <a id="d8"></a>📜 D8: Exit codes of the outcome

**Chosen:** 1 reproduced, 0 not reproduced · **Where:** [`src/hscaffold/module/qa/replay/replay.py:180`](../../../src/hscaffold/module/qa/replay/replay.py#L180) · **Source:** plan (Assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ 1 reproduced, 0 not reproduced, 2 wrong arguments or missing `--local` | A script or CI job can tell a fixed bug from a present one without reading the lines. | An unknown fingerprint or a failed restore also gives 1, so only the message tells them apart. |
| 0 whenever the replay ran | 1 would mean only that the replay failed. | The outcome would be readable from the text alone. |

**Trade-off:** exit code 1 has two meanings.

**Revisit when:** a caller needs to tell a reproduced bug from a failed replay by exit code.

## <a id="d9"></a>📜 D9: Where the ledger, scenarios and runs live

**Chosen:** `ClassVar` folders `qa/ledger`, `qa/scenarios`, `qa/runs` · **Where:** [`src/hscaffold/module/qa/replay/replay.py:57-59`](../../../src/hscaffold/module/qa/replay/replay.py#L57-L59) · **Source:** plan (Assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ Constants standing for the Proposed settings | The settings `qa.ledger-dir`, `qa.scenarios-dir` and `qa.runs-dir` are Proposed only, and `PersonaFlow` does the same with `qa/personas`. | A project with other folders cannot replay. |
| New settings in `harness.yaml` | Configurable. | The roadmap row asks for none of them. |

**Trade-off:** fixed folders in exchange for not inventing settings.

**Revisit when:** the settings are accepted in the specifications.

## <a id="d10"></a>📜 D10: Quarantine of a script

**Chosen:** The history is an argument, empty from the command line · **Where:** [`src/hscaffold/module/qa/replay/run/run.py:215`](../../../src/hscaffold/module/qa/replay/run/run.py#L215) · **Source:** plan (Assumptions), review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `flaky_history` passed to `QaReplayRun` | Acceptance criterion 7 is met through the module API, with `ScriptQuarantine` of T8.05. | From the command line a quarantined script is treated as healthy and its replay is recorded. |
| A store of flaky history, read by the replay | Works from the command line. | No such store exists, and writing it belongs with T8.05. |

**Trade-off:** criterion 7 is proven only through the module, not the command.

**Revisit when:** T8.05 stores the flaky history of a script.

## <a id="d11"></a>📜 D11: Which scenario file is used

**Chosen:** The first in sorted order among the releases · **Where:** [`src/hscaffold/module/qa/replay/finding/finding.py:120`](../../../src/hscaffold/module/qa/replay/finding/finding.py#L120) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ First of `*/<scenario>.yaml` in sorted order | Deterministic on every system. | With the same scenario in two releases, the release folder that sorts first wins. Why that one should win is not recorded: an open point. |
| The latest release folder | Follows the newest wording of the scenario. | Release folder names have no stated order. |

**Trade-off:** a possibly older scenario is read for its `then` lines and fixtures.

**Revisit when:** the specifications say which release a finding is replayed against.

## <a id="d12"></a>📜 D12: Readers of what a sample script saw, in the tests

**Chosen:** Three typed readers · **Where:** [`tests/e2e/qa/replay/script/run/helpers.py:102-114`](../../../tests/e2e/qa/replay/script/run/helpers.py#L102-L114) · **Source:** task K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `variables_seen`, `names_seen`, `folder_seen` | Short tests that pass mypy without casts, and no `Any` or `object` (D577). | `environment.json` is parsed once per reader and its keys are not checked at run time. |
| A `TypedDict` for what the script saw | One typed read. | Adds a class to the test helpers, which needs a file of its own. |
| Narrow with `isinstance` or `cast` at each use | No new function. | Repeated noise in every test. |

**Trade-off:** repeated parsing of a small test file.

**Revisit when:** more keys are read and the readers multiply.

## 🧐 Assumptions behind the choices

- The fallback of BR-F8-04: no runner image can play one stored script yet, so a replay is refused with exit 2 unless `--local` is given, and with `--local` it plays on the host without the `credential-variables`, after a warning line: supports [D1](#d1), [D5](#d5) and [D6](#d6). It still has to be recorded in PROGRESS.md (follow-up).
