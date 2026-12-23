# 🎫 T8.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The seven acceptance criteria of [TICKET.md](TICKET.md): coverage of exactly the delta, uncited `then` refused, byte-identical runs, no scenario for undelivered items, ambiguity findings, negative scenarios, no code seen by the agent.
- AGENT.md: one class per file, no module-level code, a docstring everywhere, a log before each `raise`, no `@classmethod`, async after sync, models never log.
- A run is an `AsyncRunnable` built by its factory ([`run.py`](../../../src/hscaffold/module/qa/scenario/run/run.py#L40)).
- Nothing is invented (TKT-8); the specification text is never logged.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Agent calls | One per specification item | One per rule | The agent finds the rules itself |
| [📜 D2](#d2) | Concurrency | `gather` under a semaphore | `TaskGroup` | Other agents are not cancelled on the first error |
| [📜 D3](#d3) | Writing | Write valid files after all items finish | Write as each finishes | All results held in memory |
| [📜 D4](#d4) | Retry | Retry inside one slot, agent failures included | Re-acquire the slot, or end the run | A retrying item holds its slot |
| [📜 D5](#d5) | Prompt keys | The template asks for every field the engine does not set | The engine sets `rule-refs` | Relies on the agent following the prompt |
| [📜 D6](#d6) | Store write | Skip the write when bytes are equal | Always rewrite, or temp file and rename | Not atomic |
| [📜 D7](#d7) | Nested models | Field validators build and wrap nested models | Let pydantic build them | More code |
| [📜 D8](#d8) | Logging | Counts and exception names only | Log IDs or texts | Less debug detail |
| [📜 D9](#d9) | Test helpers | Repeated in each test file, stand-ins in the folder | Shared `helpers.py` | Some duplication |

## <a id="d1"></a>📜 D1: One agent call per item or per rule

**Chosen:** one call per specification item · **Where:** [`run.py:221`](../../../src/hscaffold/module/qa/scenario/run/run.py#L221) · **Source:** read from the diff, raised by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ One call per item | The engine cannot know the rules before an agent reads the text | The use case says one call per rule |
| One call per rule | Matches UC-F8-02 | Needs the rules first, which only the agent finds |

**Trade-off:** the wording of the use case is not followed to the letter. **Revisit when:** the specifications expose their rules as data. Open point: PROGRESS.md does not record it yet.

## <a id="d2"></a>📜 D2: How the agents run at once

**Chosen:** `asyncio.gather` under a `Semaphore`, results zipped back to the sorted ID list · **Where:** [`run.py:274`](../../../src/hscaffold/module/qa/scenario/run/run.py#L274) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `gather` | Results in ID order, output never depends on finish order; `SEScenarioToolMissing` propagates as itself | Does not cancel the other agents on the first error |
| `TaskGroup` | Cancels the rest on an error | Wraps the error in an `ExceptionGroup`, breaking propagation |
| `as_completed` | Earliest results first | Order depends on timing |

**Trade-off:** wasted agent work after a fatal error. **Revisit when:** agent runs become costly enough to cancel.

## <a id="d3"></a>📜 D3: When the files are written

**Chosen:** write after every item is compiled, then raise if over the limit · **Where:** [`run.py:274`](../../../src/hscaffold/module/qa/scenario/run/run.py#L274) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ After all items | Writes in ID order, deterministic; valid files stay on disk when the limit error is raised | Holds all results in memory |
| As each finishes | Lower memory | Order depends on timing |

**Trade-off:** memory, negligible here. **Revisit when:** a release delivers thousands of items.

## <a id="d4"></a>📜 D4: Retry and its slot

**Chosen:** the retry loop runs inside one semaphore slot, with `ask` inside the `try`, so a failed or malformed agent run is retried and then compile-failed · **Where:** [`run.py:221-250`](../../../src/hscaffold/module/qa/scenario/run/run.py#L221-L250) · **Source:** K16 and the review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Retry in one slot, agent errors included | Bounds agents at `max_agents`; keeps the UC-F8-02 retry and the 20 percent limit for agent failures | A retrying item holds its slot |
| Re-acquire per attempt | Fairer to other items | More code |
| Catch around the whole loop, no retry | Simple | One agent failure ended the whole compile (the review's blocking finding) |

`SEScenarioToolMissing` and a missing template placeholder still end the run, since retrying cannot fix them. **Revisit when:** slow items starve others.

## <a id="d5"></a>📜 D5: Who sets `rule-refs` and the other scenario fields

**Chosen:** the template asks for `kind`, `spec-refs`, `rule-refs`, `fixtures` and `clock` · **Where:** [`scenario-compiler.md:19-22`](../../../src/hscaffold/conf/templates/qa/scenario-compiler.md#L19) · **Source:** the review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Ask the agent | Engine mapping stays unchanged | Relies on the agent following the prompt; a refused scenario is retried |
| `_mappings` sets `rule-refs` from `rule.rule` and adds the item ID to `spec-refs` | Cannot cite another rule | Changes [`_mappings`](../../../src/hscaffold/module/qa/scenario/run/run.py#L149) |

**Trade-off:** `rule-refs` is not checked (a follow-up). **Revisit when:** the follow-up is done.

## <a id="d6"></a>📜 D6: Writing a scenario file

**Chosen:** compare the existing bytes, skip the write when equal, else `Path.write_bytes` · **Where:** [`store.py:83`](../../../src/hscaffold/module/qa/scenario/store/store.py#L83) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare then write | Keeps the mtime of an unchanged file, as tested | Not atomic against a crash mid-write |
| Always rewrite | Simplest | Changes the mtime |
| Temporary file and rename | Atomic | The specification does not require it |

**Revisit when:** a crash mid-write is seen in practice.

## <a id="d7"></a>📜 D7: Nested models in validators

**Chosen:** the field validators of the ambiguity and the findings build the nested model and re-raise any failure as the field's own exception · **Where:** [`answer.py:61`](../../../src/hscaffold/model/module/qa/scenario/answer/answer.py#L61), [`compilation.py:218`](../../../src/hscaffold/model/module/qa/scenario/compilation/compilation.py#L218) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Build and wrap | The tests require the field's `SE` exception | More code |
| Return the raw mapping, as `QaScenario.validate_ambiguity` does | Shorter | Raises a generic nested `ValidationError` |

Local `@staticmethod` helpers ([`_names`](../../../src/hscaffold/model/module/qa/scenario/compilation/compilation.py#L51), [`_mapping`](../../../src/hscaffold/model/module/qa/scenario/answer/rule/rule.py#L40)) were kept out of `QaModel`, which was not in the ticket's files. Likewise [`ReleaseDelta`](../../../src/hscaffold/model/module/qa/release/delta/delta.py#L97) has one validator per list field, and its overlap check ([line 186](../../../src/hscaffold/model/module/qa/release/delta/delta.py#L186)) is one pass over the concatenated lists with a `seen` list (quadratic, negligible for ID lists). **Revisit when:** a shared helper is added to `QaModel`.

## <a id="d8"></a>📜 D8: What the logs hold

**Chosen:** counts at INFO, exception type names only, no text · **Where:** [`delta.py`](../../../src/hscaffold/module/qa/scenario/delta/delta.py), [`agent.py:146`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L146) · **Source:** K12, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Counts and type names | The answer can hold specification-derived text that must never be logged | Less detail when debugging |
| IDs, texts or error messages | Easier debugging | Leaks specification text |

An ERROR log is written inline before each `raise` in [`check`](../../../src/hscaffold/module/qa/scenario/check/check.py#L58), as the raise-log scanner wants it in the same function. **Revisit when:** a debug mode with a safe text policy exists.

## <a id="d9"></a>📜 D9: Test helpers and stand-ins

**Chosen:** scenario-building helpers repeated inside each test file; a recording adapter and a stand-in agent in their own files; real files in `tmp_path` and the real contract examples, no mocks · **Where:** [`stand_in_adapter.py:14`](../../../tests/module/qa/scenario/agent/stand_in_adapter.py#L14), [`stand_in_agent.py`](../../../tests/module/qa/scenario/run/stand_in_agent.py) · **Source:** K02, K06, K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline helpers, small stand-ins | One class per file, five files per folder, only the task's files | A few lines repeated |
| Shared `helpers.py` | No repetition | Outside the tasks' file lists |
| Stand-in agent answering from the contract example | Simple | It hid the missing template keys, which the review found |

A full-flow test now sends only the template's keys through the real `ask` ([`test_answer.py`](../../../tests/module/qa/scenario/run/run/test_answer.py)), and the stand-in has a `fail_first` mode. Model tests are parametrised over the list fields and all six overlapping pairs. **Revisit when:** a third file needs the same helper.

## 🧐 Assumptions behind the choices

- The command name, the `qa.*` keys and the file paths are Proposed in UC-F8-02: supports [D5](#d5) and [D1](#d1).
