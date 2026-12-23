# 🎫 T5.22: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- An answer is applied only with approval, and the plan stays awaiting approval (BR-F5-14, acceptance criterion 5 of [TICKET.md](TICKET.md)).
- With no terminal, a question is one warning and the exit code is unchanged (D47, criterion 2).
- A plan with no `covers` stays valid (criterion 3).
- No pattern is written in the code: data goes in `app.yaml` ([`AGENT.md`](../../../AGENT.md), "Data and enums"; D38).
- Pydantic models give each field its own exception ([`AGENT.md`](../../../AGENT.md), "Pydantic models"); no `@classmethod`, `@staticmethod` or module-level function; one class per file; a runnable's outcome is logged.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the patterns live | `plan-questions` section of `app.yaml` and a catalogue model | Patterns in code | A new catalogue model and its tests |
| [📜 D2](#d2) | Field validation of the models | Hand-written `mode="before"` validators | Pydantic `Field` constraints | More code |
| [📜 D3](#d3) | Repeated list check in the catalogue | Written inline in both validators | A shared helper | About five repeated lines |
| [📜 D4](#d4) | Requirement prefix rule | `ClassVar` regex with `fullmatch` | `isupper()` and `isalpha()` | A regex to maintain |
| [📜 D5](#d5) | How a kept question is remembered | An event in [`PROGRESS.md`](PROGRESS.md) with the key | Not remembered | Matching on an event prefix |
| [📜 D6](#d6) | Next id of a drafted task | Highest number plus one | Fill the first gap | Gaps remain |
| [📜 D7](#d7) | Where input is normalised | In the task prompt | In `PlanTask` | Normalisation sits in the prompt |
| [📜 D8](#d8) | Review hook | One private `_present` helper | Inline in both places | A rewritten plan is printed twice |
| [📜 D9](#d9) | Review code shape | One helper per answer and one shared try step | One large method | More methods |
| [📜 D10](#d10) | Option lines | `console.write` | `console.text` | No wrapping of long labels |
| [📜 D11](#d11) | Code-task test | Role lookup through `PlanArrangement.AGENT_ROLES` | A roles argument | Tied to the arrangement's agent kinds |
| [📜 D12](#d12) | Test shape | Parametrised cases and shared helpers per folder | One test per case | Failures are named by parameter id |
| [📜 D13](#d13) | Where the READMEs say it | Existing ticket and model READMEs | A README per new folder | Longer pages |

## <a id="d1"></a>📜 D1: Where the patterns live

**Chosen:** the `plan-questions` section of [`app.yaml`](../../../src/hscaffold/conf/app.yaml#L6706), read through [`PlanQuestionCatalog`](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L17) · **Source:** the plan and the diff (reported with K12, written as flow-style lists on one line)

| Option | For | Against |
| --- | --- | --- |
| ✅ A section of `app.yaml` | Follows the rule that data lives in YAML catalogues, one section per catalogue. | A model, its exceptions and a test of the shipped data. |
| Patterns in code | Fewer files. | Breaks the data rule. |

**Trade-off:** more files for a catalogue anyone can edit. Within the section, flow-style lists keep each key comparable with the brief but make long lines (K12).

**Revisit when:** the `tickets.plan-questions` switch of BR-F5-14, Proposed and not built here, is built.

## <a id="d2"></a>📜 D2: Field validation of the models

**Chosen:** hand-written validators raising a field-specific exception, as [`PlanQuestion`](../../../src/hscaffold/model/module/ticket/plan/question/question.py#L21) follows `SafetyScanQuestion` · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Validators | Each field raises its own `SE` exception, as AGENT.md and the tests require. | More code. |
| `Field` constraints | Shorter. | A generic `ValidationError`. |

**Trade-off:** length for a precise error. The options validator checks members or values, duplicates, bounds, and a missing keep or other in one place, with one message ([`question.py:134`](../../../src/hscaffold/model/module/ticket/plan/question/question.py#L134)).

**Revisit when:** the rule on one exception per field changes.

## <a id="d3"></a>📜 D3: Repeated list check in the catalogue

**Chosen:** the check is written inline in [`validate_patterns`](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L50) and [`validate_requirements`](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L75) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | Allowed by the rules. | About five lines repeated. |
| Private helper, static method or module function | No repetition. | A validator has no instance to call a helper on, and `@staticmethod`, `@classmethod` and module-level functions are forbidden. |

**Trade-off:** a short duplicate. **Revisit when:** a third validator needs the same check.

## <a id="d4"></a>📜 D4: Requirement prefix rule

**Chosen:** `REQUIREMENT_PATTERN = [A-Z]+` with `re.fullmatch` ([`catalog.py:41`](../../../src/hscaffold/model/module/ticket/plan/catalog/catalog.py#L41)) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Regex | Keeps the rule to A to Z, as the brief says. | A pattern to keep. |
| `isupper()` and `isalpha()` | No regex. | Accept non-ASCII capitals. |

**Trade-off:** one constant. **Revisit when:** a prefix outside A to Z is needed.

## <a id="d5"></a>📜 D5: How a kept question is remembered

**Chosen:** an event with the question's key, found by prefix in [`review.py`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L250) (`KEPT_EVENT`, line 60) · **Source:** K16 and the plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Event in [`PROGRESS.md`](PROGRESS.md) | The record already exists; a kept question is not raised again. | The skip check reads events each turn; the key is followed by a colon so BR-F5-1 does not match BR-F5-14. |
| Re-ask every time | No state. | Contradicts the ticket: a kept question is not raised again. |

**Trade-off:** matching on text. **Revisit when:** events get structured keys. The cost of rereading is one of the follow-ups (rescan of `docs/` per question).

## <a id="d6"></a>📜 D6: Next id of a drafted task

**Chosen:** highest number plus one, as `K{n:02d}` ([`task.py:44`](../../../src/hscaffold/module/ticket/plan/question/task/task.py#L44)) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Highest plus one | An id is never reused. | Gaps remain. |
| Fill the first gap | Dense ids. | An id could be reused. |
| Count plus one | Simple. | Can collide after a gap. |

**Trade-off:** gaps for uniqueness. **Revisit when:** ids must be dense.

## <a id="d7"></a>📜 D7: Where input is normalised

**Chosen:** the prompt converts backslashes and splits commas in private helpers ([`task.py:58`](../../../src/hscaffold/module/ticket/plan/question/task/task.py#L58)) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ In the prompt | `PlanTask` stays unchanged and the change stays in this ticket's files. | The normalisation sits in the prompt. |
| In `PlanTask` or a shared helper | One place. | Touches other tickets' model. |

**Trade-off:** locality over reuse. **Revisit when:** another prompt needs the same input.

## <a id="d8"></a>📜 D8: Review hook

**Chosen:** [`_present`](../../../src/hscaffold/module/ticket/plan/planning.py#L163) shows the view, reviews, and shows again if the plan was rewritten · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `_present` | Both paths call it identically; the view is never stale. | A rewritten plan is printed twice. |
| Inline in both places | No helper. | Duplicated. |
| View only after the review | Printed once. | The questions would come before the plan is seen. |

**Trade-off:** a second print. **Revisit when:** the output is too long.

## <a id="d9"></a>📜 D9: Review code shape

**Chosen:** one helper per answer ([`_add_covers`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L130), [`_add_task`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L146), [`_change_file`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L163), [`_keep`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L250), [`_other`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L266)) and [`_arranged`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L183) as the shared step; an index loop so an exhausted input warns for the current question and those after it · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Small helpers | One place catches `SEGraphError` and `SEInvalidPlanTaskException`. | More methods. |
| One method with a match, or a class per answer | Fewer or more isolated pieces. | Not argued further by the workers. |

**Trade-off:** method count. **Revisit when:** a sixth answer is added.

## <a id="d10"></a>📜 D10: Option lines

**Chosen:** `console.write` ([`view.py:68`](../../../src/hscaffold/module/ticket/plan/question/view/view.py#L68)) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `write` | Keeps the two-space indent the test requires. | Never wraps long labels. |
| `text` (the brief) | Wraps. | Strips the indent, fails the test. |

**Trade-off:** no wrapping; the brief was departed from. **Revisit when:** labels grow long.

## <a id="d11"></a>📜 D11: Code-task test

**Chosen:** role lookup through `PlanArrangement.AGENT_ROLES` in [`_changed`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L113); a matching file in any task ends the question ([`_in_any_task`](../../../src/hscaffold/module/ticket/plan/question/detection/detection.py#L135)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `AGENT_ROLES` | Keeps the interface the brief fixes. | Tied to the arrangement's agent kinds. |
| A roles dict argument | Decoupled. | Changes the fixed interface. |
| Exact path match with the target | Stricter. | The brief says any matching file ends the question. |

**Trade-off:** coupling to the arrangement. **Revisit when:** agent kinds change.

## <a id="d12"></a>📜 D12: Test shape

**Chosen:** parametrised tests where the cases are one behaviour (bad values, `matches`, kinds, keep answers), single tests where graphs and assertions differ ([`test_coverage.py`](../../../tests/engine/orchestrator/run/graph/test_coverage.py#L19)); helpers in a file of their name ([`helpers.py`](../../../tests/module/ticket/plan/question/review/helpers.py#L80), [`conftest.py`](../../../tests/module/ticket/plan/question/conftest.py#L12)); logs checked with a marker string in `caplog` · **Source:** K01 to K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrise and share helpers | Fewer lines, same coverage; a plain function imported by full path matches the pinned signature. | A failure is named by the parameter id; `isatty` is assigned with a type-ignore for mypy. |
| One test per case, fixtures | Clear names. | More lines; a fixture returning the builder was the alternative (K05). |
| Assert no log at all | Strict. | Rejects the prompts' own debug lines (K06). |

**Trade-off:** readability of failures. **Revisit when:** a case needs its own name.

## <a id="d13"></a>📜 D13: Where the READMEs say it

**Chosen:** rows and steps in the existing ticket and model READMEs, with the plan tree rebuilt (K19), a paragraph for `uncovered` (K18), a table row for `plan-questions` (K20) and a Mermaid sub-graph of the planning flowchart (K21) · **Source:** K18 to K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing pages | Models of one folder stay together. | Longer pages. |
| A README per new folder | Local. | Not chosen by the brief. |

**Trade-off:** longer pages; the redrawn graph files are not among the ticket's files (see the follow-up). **Revisit when:** the pages are too long.

## 🧐 Assumptions behind the choices

- A kept question is skipped when the event key matches with its colon: supports [D5](#d5).
- Next id is highest plus one and ids are never reused: supports [D6](#d6).
- Backslashes in typed files become slashes: supports [D7](#d7).
- Option order follows `LABELS` and `OPTIONS`, recommended first: supports [D10](#d10).
- Any file matching the catalogue ends the question, and the data model page is skipped when absent: supports [D11](#d11).
- README wording describes what the code does now: supports [D13](#d13).
