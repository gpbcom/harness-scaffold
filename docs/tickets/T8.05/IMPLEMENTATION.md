# 🎫 T8.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every Pydantic model is in `model/`, never beside the module that uses it (D37, [`AGENT.md`](../../../AGENT.md)). The T8.01 models are used unchanged.
- A runnable subclasses `AsyncRunnable` and is built only by its factory ([`AGENT.md`](../../../AGENT.md), [`JudgeRunFactory`](../../../src/hscaffold/module/qa/verdict/run/factory/factory.py#L23)).
- One class per file, at most five Python files per folder, every function of several statements logs, and tests run coroutines through `asyncio.run` ([`AGENT.md`](../../../AGENT.md) convention table).
- Same inputs give the same verdicts and the same bytes (acceptance criterion 2, BR-F8-02).
- A bug with no specification line is refused, and an agent finding with no script is never a bug (criteria 3 and 4, BR-F8-03).
- `qa.retries` and `qa.quarantine-after` are Proposed, so they are not read from `harness.yaml` ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the judging data holders live | New `model/module/qa/judge/` package | Next to the module | Outside the roadmap row's two areas |
| [📜 D2](#d2) | How the environment is restored and played | Abstract `ScriptRunner`, stood in for in tests | A concrete runner now | No real transport until the contract sets one |
| [📜 D3](#d3) | Re-run policy | Always `1 + retries` attempts, sequential | Stop after the first pass | Always runs every retry |
| [📜 D4](#d4) | Quarantine thresholds | `ClassVar`s, history as input | Read `harness.yaml` | Not configurable yet |
| [📜 D5](#d5) | Who classifies | Tree with hard rules over an agent answer | Trust the agent | Some deviations from UC-F8-04 (follow-up) |
| [📜 D6](#d6) | A bad agent answer | One retry naming the refusal class, then `triage-failed` | Put the message in the retry | Less detail in the retry |
| [📜 D7](#d7) | Writing `verdicts.json` | `json.dumps` and `write_bytes`, skipped when equal | `model_dump_json`, or atomic rename | Not atomic (follow-up) |
| [📜 D8](#d8) | Judging run structure | Private helpers, collaborators built in `initialize` | One long `run`, or build in `__init__` | Asserts in helpers |
| [📜 D9](#d9) | Model validation style | Mirror `BugReport`, one `SE` exception per field | Plain pydantic constraints | Repeated validator code |
| [📜 D10](#d10) | Test builders | Per-file helpers, one shared `helpers.py` for the run tests | One shared module or fixtures | Some duplication |
| [📜 D11](#d11) | READMEs | New sections in the two existing READMEs | Separate verdict README | Longer READMEs |

## <a id="d1"></a>📜 D1: Where the judging data holders live

**Chosen:** a new package · **Where:** [`enums.py`](../../../src/hscaffold/model/module/qa/judge/enums.py) · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ `model/module/qa/judge/` | D37 puts data holders in `model/`. | Outside the roadmap row, which lists only `module/qa/verdict/`. |
| Models in `module/qa/verdict/` | Matches the roadmap row. | Breaks D37. |

**Trade-off:** one extra area to review, to keep the layer rule.

**Revisit when:** the roadmap row is corrected.

## <a id="d2"></a>📜 D2: How the environment is restored and played

**Chosen:** an abstract [`ScriptRunner`](../../../src/hscaffold/module/qa/verdict/runner/runner.py#L10) with `restore` and `play` · **Source:** [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Abstract runner | The test-environment contract says its transport is not set (open point in the module README). Tests use a scripted stand-in. | A real runner must still be written. |
| Concrete runner now | Would run end to end. | Would invent a transport nobody specified (TKT-8). |

**Trade-off:** judging is complete but cannot yet run against a real environment.

**Revisit when:** the contract sets its transport.

## <a id="d3"></a>📜 D3: Re-run policy

**Chosen:** [`rerun`](../../../src/hscaffold/module/qa/verdict/rerun/rerun.py#L93) replays sequentially, restoring before each play, and builds the result from every attempt · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Always `1 + retries` attempts | Intermittent and flaky need every outcome seen (BR-F8-02). | A passing script is still replayed. |
| Stop after the first pass | Fewer plays. | Could not tell flaky from intermittent. |

**Trade-off:** a few more plays of a failing script.

**Revisit when:** play time becomes a cost against [reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md).

## <a id="d4"></a>📜 D4: Quarantine thresholds

**Chosen:** [`FLAKY_RUNS` and `WINDOW_RUNS`](../../../src/hscaffold/module/qa/verdict/quarantine/quarantine.py#L20) as `ClassVar`s, the history passed in, counted by a slice · **Source:** K10, [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ ClassVars, stateless | `qa.quarantine-after` is Proposed. Pure and easy to test. | Not configurable. |
| Read `harness.yaml` | Configurable. | Reads a Proposed name. |
| State in the object | None. | The specifications set no store for the history. |

**Trade-off:** changing the default is a code change.

**Revisit when:** `qa.quarantine-after` is settled.

## <a id="d5"></a>📜 D5: Who classifies a finding

**Chosen:** [`TriageTree`](../../../src/hscaffold/module/qa/verdict/triage/tree/tree.py#L107) applies hard rules over the agent's answer, with one private `_outcome` builder and `match`/`case` on the kind · **Source:** K11, [PLAN.md](PLAN.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Tree plus hard rules | Criteria 1 and 3: no script is never a bug, and the rules are testable. | Two deviations from UC-F8-04 found by the review (see follow-ups in [EXPLAIN.md](EXPLAIN.md)). |
| One construction per rule, `if`/`elif` | Explicit. | Severity and intermittence would be set in several places. |
| Trust the agent | Simple. | Breaks BR-F8-02. |

**Trade-off:** the guard case must stay before the plain ambiguity case.

**Revisit when:** the follow-up on intermittent candidates is settled.

## <a id="d6"></a>📜 D6: A bad agent answer

**Chosen:** [`_refusal`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L93) names the exception class of the cause in the retry, and [`TriageStep`](../../../src/hscaffold/module/qa/verdict/triage/triage.py#L44) sorts candidates before asking · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Class name | Names the broken rule without quoting the answer. | Less detail. |
| Message in the retry | More detail. | Can quote the answer back. |

**Trade-off:** the retry carries less than a message would.

**Revisit when:** retries often fail for the same reason.

## <a id="d7"></a>📜 D7: Writing `verdicts.json`

**Chosen:** [`dump`](../../../src/hscaffold/module/qa/verdict/store/store.py#L39) with `json.dumps(sort_keys=True, indent=2, ensure_ascii=False)` and [`write`](../../../src/hscaffold/module/qa/verdict/store/store.py#L53) with `write_bytes`, skipped when the bytes are equal · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `json.dumps`, `write_bytes` | Sorted keys, exact bytes, LF on every system, mirrors `ScenarioStore`. | A crash mid-write can leave a partial file. |
| `model_dump_json` | Shorter. | Cannot sort keys. |
| Temporary file and rename | Atomic. | Not chosen by the worker; the review lists it as a follow-up. |

**Trade-off:** no atomicity.

**Revisit when:** the follow-up is taken.

## <a id="d8"></a>📜 D8: Structure of the judging run

**Chosen:** [`run`](../../../src/hscaffold/module/qa/verdict/run/run.py#L315) chooses between private `_replay`, `_judge` and `_aborted`. Collaborators are built in [`initialize`](../../../src/hscaffold/module/qa/verdict/run/run.py#L292), and inputs are copied in the constructor · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers, build in `initialize` | Fits the runnable lifecycle, shares the write step, inputs never change (abort and determinism tests). | Optional attributes need asserts. |
| One long `run`, build in `__init__` | Fewer attributes. | Longer method, off the lifecycle. |

**Trade-off:** a small copy cost and several attributes.

**Revisit when:** the factory and run parameters grow ([`JudgeRunFactory`](../../../src/hscaffold/module/qa/verdict/run/factory/factory.py#L106) already repeats them, as `ScenarioCompileRunFactory` does).

## <a id="d9"></a>📜 D9: Model validation style

**Chosen:** the models mirror `BugReport`: before-validators on `QaModel` helpers, nested models wrapped in the field's own `SE` exception, `# noqa: N804` on after-validators. `TriageAnswer` checks unknown specification IDs for every kind, `BugReport` only for bugs · **Source:** K08, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Mirror `BugReport` | Same pattern, specific exceptions the tests expect. | Repeated validator code. |
| Plain pydantic constraints | Less code. | Raises `ValidationError`, not an `SE` exception. |

**Trade-off:** more code for the right exceptions. [`ScriptRerun`](../../../src/hscaffold/model/module/qa/judge/rerun/rerun.py#L26) checks the outcome against the attempts in one validator, giving the attempts mismatch priority.

**Revisit when:** `BugReport` checks IDs for every kind too.

## <a id="d10"></a>📜 D10: Test builders

**Chosen:** per-file helpers, a shared [`helpers.py`](../../../tests/module/qa/verdict/run/run/helpers.py) only for the run tests, and `asyncio.run` around `execute()` · **Source:** K01 to K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Per-file helpers | One class per file, no cross-folder imports. | Duplicated in a few files. |
| Fixtures or one `helpers.py` | Less duplication. | The run tests need a whole world, so only they share one. |
| `pytest-asyncio` | Shorter. | Banned by the async-test rule. |

**Trade-off:** duplication. Also, the unwritable case uses a file where the folder should be, not `chmod`, so it works as root.

**Revisit when:** a fourth file needs the same builder.

## <a id="d11"></a>📜 D11: READMEs

**Chosen:** a new section in [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) and a "Judging" sub-section in [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing READMEs | One README per folder (TKT-29). The example calls only `ScriptQuarantine`, which is pure, so it runs as written. | Longer READMEs. |
| Separate verdict README | Shorter files. | Against one README per folder. |

**Trade-off:** length. The review left a wording follow-up on the Proposed path of `verdicts.json`.

**Revisit when:** the QA README outgrows one page.

## 🧐 Assumptions behind the choices

- `qa.retries` and `qa.quarantine-after` used as specified, and no command built: supports [D3](#d3) and [D4](#d4).
- The triage agent stood in for by a fixed fake in tests: supports [D6](#d6) and [D10](#d10).
