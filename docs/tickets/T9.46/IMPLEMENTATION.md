# 🎫 T9.46: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The journal holds what shaped each step, never content, and a run recorded earlier reads with the new fields `not known` ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md), criteria 1, 2 and 6; [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Instructions end with the turn and time limits of the settings (criterion 3), and telemetry never sends a personal variant's path or an override's text (criterion 5).
- A field added to a result has a default ([I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).
- Pydantic models, no dataclass, kebab-case data keys, layers and one class per file ([`AGENT.md`](../../../AGENT.md)).
- The run path under [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py) was held by another ticket when the plan was written ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the record lives | Optional `shaping` key on the journal task | Put it on the call record | One record per task, the last step's |
| [📜 D2](#d2) | Whether to wire the live run path | Recorder and builder only | Wire it in this ticket | Real runs record nothing yet |
| [📜 D3](#d3) | What real adapters report | `not known` from the base reader | Parse each tool's output | No real figures yet |
| [📜 D4](#d4) | What telemetry may hold | No path at all, no company source | Drop only personal variant paths | Override paths are not sent either |
| [📜 D5](#d5) | How a file path is written | Relative inside the root, else absolute | Keep only the hash | An absolute path can reach a report |
| [📜 D6](#d6) | How inputs are compared | Only when every other input is equal | Group by one input alone | Some steps are left out |
| [📜 D7](#d7) | Where the variant section goes | A string from `VariantComparison` | Add it in `EfficiencyCollection` | The phase report lacks it |
| [📜 D8](#d8) | How the time limit reads | A second line after the turn limit | Another wording or place | The wording is now pinned by tests |
| [📜 D9](#d9) | Where the value checks live | Each model has its own validators | A shared generic base | Similar rules written more than once |
| [📜 D10](#d10) | Wording "generic tool" in code | "agent tool" | Change the guard test | Differs from the specification's words |
| [📜 D11](#d11) | How the stand-in reader types raw values | `AgentOutput.model_validate` per field | `typing.cast` | Relies on the model's validators |
| [📜 D12](#d12) | How one test mixes a model and a dictionary | `AgentOutput.model_validate` | `# type: ignore` | The keyword constructor is not used there |
| [📜 D13](#d13) | Typing the own-files list in a test | `[*self.OWN_FILES]` | `typing.cast` | None of substance |
| [📜 D14](#d14) | Parametrising exception tests | Declared order | `sorted(key=str)` | Not alphabetical |
| [📜 D15](#d15) | How existing tests expect the new line | Exact or near-exact assertions, per file | Prefix checks only | Some break if the wording changes |
| [📜 D16](#d16) | What the README claims | A step can keep the record | Claim it is wired, or drop the section | A sentence to remove later |

## <a id="d1"></a>📜 D1: Where the record of a step lives

**Chosen:** an optional `shaping` key on `JournalTask` · **Where:** [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py:77-79`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L77-L79) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Key on the journal task | Criterion 1 asks for the journal; an old journal has no key, so it reads unchanged and is written back as before | A task started again holds none, and a retried task keeps only its last step's record |
| Key on the call record of the one-shot agent calls, in [`src/hscaffold/model/engine/orchestrator/run/journal`](../../../src/hscaffold/model/engine/orchestrator/run/journal) | That record already holds usage per call | The plan does not discuss it; the reason against it is an open point |

**Trade-off:** history per task is not kept, only the latest record.

**Revisit when:** a report must compare retries of one task.

## <a id="d2"></a>📜 D2: Whether to wire the live run path

**Chosen:** recorder, builder and a stand-in run only · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:729-735`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L729-L735) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave the run path | Its files were held by T9.54 ([PLAN.md](PLAN.md)); the roadmap row's paths stop at the recorder, builder, readers and report | Real runs record nothing, so criteria 1 and 2 are met only at the recorder and builder |
| Gather pins, overrides and variants in [`src/hscaffold/module/ticket/run/wave/wave.py:378-385`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L378-L385) | Criteria met on real runs | Changes files outside the ticket's area while another ticket held them |

**Trade-off:** the Measure of REQ-T06-27 (no step without versions and hashes) is not met on live runs.

**Revisit when:** a ticket is named to close the gap. None is named today.

## <a id="d3"></a>📜 D3: What a real adapter reports

**Chosen:** the base reader returns `None` for tool calls and refusals, and no real adapter overrides it · **Where:** [`src/hscaffold/extension/adapter/ai/output.py:161-182`](../../../src/hscaffold/extension/adapter/ai/output.py#L161-L182) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `not known` by default | The specifications give no format for how a tool reports these ([PLAN.md](PLAN.md)), and TKT-8 forbids inventing one; criterion 2 allows `not known` | Every real run's counts are unknown |
| Parse each adapter's output | Real figures | Needs a format nobody has specified; some readers were held by T9.39 |

**Trade-off:** criterion 2 is shown with a stand-in reader only.

**Revisit when:** a tool is known to report tool calls or refusals.

## <a id="d4"></a>📜 D4: What the telemetry form keeps

**Chosen:** no path at all and no company source · **Where:** [`src/hscaffold/model/engine/orchestrator/run/shaping/shaping.py:191-198`](../../../src/hscaffold/model/engine/orchestrator/run/shaping/shaping.py#L191-L198) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop every path and the company source | The most conservative reading of criterion 5 | A receiver cannot tell which override file, only its hash |
| Drop only personal variant paths | Criterion 5 names those paths | An override path could still leak a folder name |

**Trade-off:** less detail for safety. No sender sends step records yet.

**Revisit when:** a telemetry sender is written and needs override paths.

## <a id="d5"></a>📜 D5: How the path of a file is written

**Chosen:** POSIX, relative to the root when inside it, else absolute · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py:51-64`](../../../src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py#L51-L64) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Relative inside, absolute outside | Criterion 1 asks for the path of each override and variant | An absolute path under a home folder can reach a variant report, which the review lists as a follow-up |
| Record only the hash for personal variants | No personal path anywhere | Criterion 1 asks for the path in the journal |

**Trade-off:** the journal is complete, the report is exposed until the follow-up is done.

**Revisit when:** the variant section is written into a committed report.

## <a id="d6"></a>📜 D6: How steps are compared by one input

**Chosen:** group by the context (other inputs and company version) and compare only contexts with two or more values · **Where:** [`src/hscaffold/module/rule/efficiency/report/variant/variant.py:155-181`](../../../src/hscaffold/module/rule/efficiency/report/variant/variant.py#L155-L181) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Same context only | Follows "one input changing at a time" of criterion 4 | Steps whose context has a single value drop out of the section |
| Group by the chosen input alone | Keeps every step | Mixes the effect of other inputs |

**Trade-off:** a smaller sample for a fair comparison. Cost is a figure the caller computes, with no unit, since the specifications give none ([`src/hscaffold/model/module/rule/efficiency/step/step.py:65`](../../../src/hscaffold/model/module/rule/efficiency/step/step.py#L65)).

**Revisit when:** reports have too few comparable contexts.

## <a id="d7"></a>📜 D7: Where the variant section goes

**Chosen:** `VariantComparison` returns the Markdown and the existing report file class writes it · **Where:** [`src/hscaffold/module/rule/efficiency/report/variant/variant.py:183-198`](../../../src/hscaffold/module/rule/efficiency/report/variant/variant.py#L183-L198) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Standalone section | The collector does not read step records from journals yet | The phase report of [`src/hscaffold/module/rule/efficiency/collect/collect.py:18`](../../../src/hscaffold/module/rule/efficiency/collect/collect.py#L18) does not include it |
| Add it to `EfficiencyCollection` | Criterion 4 met in the real report | Needs the collector to read the records, which none yet holds (D2) |

**Trade-off:** criterion 4 is met by the comparison, not by a written phase report.

**Revisit when:** the run path records steps.

## <a id="d8"></a>📜 D8: How the time limit reads

**Chosen:** `Time limit: N seconds. Give your answer before you reach it.` after the turn limit, from `timeout_s`, and no line on a blank prompt · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:52`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L52) and [`src/hscaffold/engine/orchestrator/run/agent/request.py:244`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L244) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Same shape as the turn limit line, at the end | Criterion 3 asks that instructions end with both; a blank prompt is still refused by the request model | The specifications give no wording |
| Another wording or one combined line | Shorter | Would change the existing turn limit line |

**Trade-off:** a chosen wording that several tests now pin.

**Revisit when:** the specifications give a wording.

## <a id="d9"></a>📜 D9: Where the value checks live

**Chosen:** each new model has its own validators · **Where:** [`src/hscaffold/model/engine/orchestrator/run/shaping/shaping.py:124-148`](../../../src/hscaffold/model/engine/orchestrator/run/shaping/shaping.py#L124-L148), [`src/hscaffold/model/extension/adapter/ai/run/output/output.py:189-224`](../../../src/hscaffold/model/extension/adapter/ai/run/output/output.py#L189-L224) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate validators | Each model raises its own exception, as [`AGENT.md`](../../../AGENT.md) asks | The tool call check is written in both models, and the count and cost checks in both [`src/hscaffold/model/module/rule/efficiency/step/step.py:123-162`](../../../src/hscaffold/model/module/rule/efficiency/step/step.py#L123-L162) and [`src/hscaffold/model/module/rule/efficiency/variant/variant.py:142-181`](../../../src/hscaffold/model/module/rule/efficiency/variant/variant.py#L142-L181) |
| A shared generic base (D36) | [`AGENT.md`](../../../AGENT.md) asks for similar logic once | Needs a way for each model to name its exceptions |

**Trade-off:** duplication. Why no shared base was used is an open point.

**Revisit when:** a third model needs the same checks, or a check changes.

## <a id="d10"></a>📜 D10: The words "generic tool" in code

**Chosen:** "agent tool", after the `AgentTool` enum · **Where:** [`src/hscaffold/model/extension/adapter/ai/run/output/output.py:55`](../../../src/hscaffold/model/extension/adapter/ai/run/output/output.py#L55), [`src/hscaffold/model/extension/adapter/ai/run/output/output.py:208`](../../../src/hscaffold/model/extension/adapter/ai/run/output/output.py#L208), [`src/hscaffold/model/extension/adapter/ai/run/refusal/refusal.py:28`](../../../src/hscaffold/model/extension/adapter/ai/run/refusal/refusal.py#L28) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword | [`tests/extension/pack/test_language_name.py`](../../../tests/extension/pack/test_language_name.py) flags an engine string holding a language pack name, and `generic` is one; the test stays unchanged | The code differs from the wording of REQ-T06-27 |
| Treat `generic` as an ordinary word in that test, as [`tests/module/adoption/scan/test_neutrality.py`](../../../tests/module/adoption/scan/test_neutrality.py) does | Keeps the specification's words | Changes a guard for one ticket's sake |
| Reword only the string literals, keep the docstrings | Smaller change | Docstrings and messages would differ |

**Trade-off:** wording for an untouched guard.

**Revisit when:** the guard learns to tell ordinary words from pack names.

## <a id="d11"></a>📜 D11: How the stand-in reader types raw payload values

**Chosen:** `AgentOutput.model_validate`, one field at a time · **Where:** [`tests/extension/adapter/ai/output/stand_in_reader.py:33-37`](../../../tests/extension/adapter/ai/output/stand_in_reader.py#L33-L37) · **Source:** K04, then its fix (K04 and K01 merged)

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate through the model | Passes mypy; a bad value raises inside `read()` and becomes `SEAdapterOutputUnreadable`, and a malformed refusal is now wrapped that way too | The stand-in relies on the model's checks |
| `typing.cast` (K04's first choice) | Keeps `AgentOutput` the only validator | Checks nothing at run time, and it was replaced by the fix |
| Narrow with `isinstance` | Explicit | Would turn a bad value into `not known` |

The other stand-in, [`tests/module/rule/efficiency/report/variant/stand_in_tool.py:40-44`](../../../tests/module/rule/efficiency/report/variant/stand_in_tool.py#L40-L44), builds `HookRefusal` objects itself, which the review lists as a follow-up.

**Trade-off:** none beyond test code.

**Revisit when:** the reader contract says what a hook returns.

## <a id="d12"></a>📜 D12: How one test mixes a model and a dictionary

**Chosen:** build the output with `AgentOutput.model_validate` · **Where:** [`tests/model/extension/adapter/ai/run/output/test_shaping.py:29`](../../../tests/model/extension/adapter/ai/run/output/test_shaping.py#L29) · **Source:** K01 and its fix

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | The dictionary case stays covered with no type suppression | This test no longer uses the keyword constructor (the round trip test still does) |
| Two `HookRefusal` objects and a separate dictionary case | Keeps the constructor | More cases for one behaviour |
| `# type: ignore` | No change of call | Suppresses a check |

**Trade-off:** the constructor path is covered elsewhere.

**Revisit when:** the constructor's signature accepts raw dictionaries.

## <a id="d13"></a>📜 D13: Typing the own-files list in a test

**Chosen:** `[*self.OWN_FILES]` · **Where:** [`tests/engine/orchestrator/run/journal/journal/test_shaping.py:134`](../../../tests/engine/orchestrator/run/journal/journal/test_shaping.py#L134) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Unpack into a new list | Same JSON bytes, no cast, `OWN_FILES` stays `List[str]` | The reason is not obvious at the line |
| `typing.cast` | Explicit | A cast to satisfy mypy only |
| `List[JsonValue]` or no annotation on the dictionary | Removes the mismatch | Weakens the type used by `begin` and `adopt_plan` |

**Trade-off:** none of substance.

**Revisit when:** the list's type changes.

## <a id="d14"></a>📜 D14: Parametrising the exception base tests

**Chosen:** the declared order of the exceptions, without `sorted()` · **Where:** [`tests/model/engine/orchestrator/run/shaping/test_shaping.py:194`](../../../tests/model/engine/orchestrator/run/shaping/test_shaping.py#L194), [`tests/model/engine/orchestrator/run/shaping/input/test_input.py:166`](../../../tests/model/engine/orchestrator/run/shaping/input/test_input.py#L166) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Declared order | Deterministic for xdist, no cast | Not alphabetical |
| `sorted(key=str)` | Alphabetical | Extra code |
| A typed module list, sorted there | Typed | More module-level data |

**Trade-off:** order only.

**Revisit when:** never for behaviour; only if a list is built from an unordered source.

## <a id="d15"></a>📜 D15: How existing tests expect the time limit line

**Chosen:** keep exact comparisons where the old test had one, choosing per file how to write the expected line · **Where:** the files below · **Source:** fix tasks of the existing tests

| Test | Chosen | Alternatives named |
| --- | --- | --- |
| [`tests/engine/orchestrator/run/agent/call/call/test_answer.py:60-61`](../../../tests/engine/orchestrator/run/agent/call/call/test_answer.py#L60-L61) | Exact, from the builder's constant and the catalogue's timeout | Literal sentence; prefix check |
| [`tests/contract/ai/headless/test_contract.py:26`](../../../tests/contract/ai/headless/test_contract.py#L26) | Literal `INSTRUCTION` constant | The built request's prompt; prefix check |
| [`tests/contract/ai/opencode/test_headless.py:85`](../../../tests/contract/ai/opencode/test_headless.py#L85) | Equal to the built request's prompt | Rebuild from the constant; prefix check |
| [`tests/module/ticket/agent/test_untrusted.py:86-87`](../../../tests/module/ticket/agent/test_untrusted.py#L86-L87) | Exact, literal sentence with `TicketAgent.TIMEOUT_S` | Prefix check; the builder's constant |
| [`tests/module/ticket/review/agent/test_agent.py:186-187`](../../../tests/module/ticket/review/agent/test_agent.py#L186-L187) | Exact, builder's constant and `TicketAgent.TIMEOUT_S` | Prefix check; literal; calling `instruction()` |

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact comparisons | Catch any extra or missing text | Literal ones must change with the wording; those using the constant do not pin it |
| Prefix checks | Survive a wording change | Would miss added or altered text |

**Trade-off:** the headless adapter test checks only that the prompt is passed unchanged, and leaves the wording to the request builder's tests.

**Revisit when:** the wording of the line changes.

## <a id="d16"></a>📜 D16: What the README claims about the record

**Chosen:** a step can keep the record, and the run path does not yet build or pass one · **Where:** [`src/hscaffold/engine/orchestrator/README.md:439-447`](../../../src/hscaffold/engine/orchestrator/README.md#L439-L447) · **Source:** K17, after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ State the gap | True, as the reviewer checked against the wave runner | A sentence to remove when the run path is wired |
| Describe it as wired | Reads as the finished design | False |
| Remove the section | No claim to keep up to date | Loses the description of the builder and recorder |

**Trade-off:** a temporary sentence.

**Revisit when:** a later ticket wires the run path.

## 🧐 Assumptions behind the choices

- The run path is not wired to build or pass a `StepShaping` record in this ticket (REQ-T06-27), and the README states it: supports [D2](#d2), [D7](#d7) and [D16](#d16).
