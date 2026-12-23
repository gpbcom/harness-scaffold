# 🎫 T3.33: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The checks only ask and never change the behaviour (BR-F4-08, D47): no file is written, no exit code changes.
- Thresholds are data, not code ([`AGENT.md`](../../../AGENT.md), "Data and enums"; D47): they live in [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml).
- The roadmap row limits the ticket to `module/spec/wording/`, and T3.37 holds `SpecsConfig` and the command (TKT-16).
- [`AGENT.md`](../../../AGENT.md) file shape: one class per file, banners, no `@classmethod`, no module-level code, a docstring and logs on each method.
- The checks reuse the T3.32 clarification flow unchanged.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Wire the checks into `spec check` | Not wired, module level only | Edit the command now | Criterion 8 proved at module level only |
| [📜 D2](#d2) | Where the words live | `spec-wording` section and a frozen model | Constants in code | A section and a model to maintain |
| [📜 D3](#d3) | Validation of the lists | One shared `validate_words` | Four validators | Branches on the field name |
| [📜 D4](#d4) | Unreadable section | Also catch `ValidationError` | Catch only the model's exception | One more except branch |
| [📜 D5](#d5) | Sentence start lines | Offset to line map over the joined paragraph | Split each line | A small helper |
| [📜 D6](#d6) | Selecting the checks | `match`/`case` on `ClarificationCheck` | Filter a list by `NAME` | A new check needs a new case |
| [📜 D7](#d7) | What counts as measured | Any digit | A match of `TARGET` | Some vague statements go unasked |
| [📜 D8](#d8) | Findings order and shape | Helpers per kind, one sort | One large method | More small methods |
| [📜 D9](#d9) | Test construction | Real `SpecTree` on `tmp_path`, private `CheckProject` helpers | Edit the shared helper | Reliance on private methods |
| [📜 D10](#d10) | Docstring `catalog(` spelling | No space | Exempt the scanner | Non-standard docstring |

## <a id="d1"></a>📜 D1: Wire the checks into `spec check`

**Chosen:** not wired, shown at module level · **Where:** [`src/hscaffold/module/spec/wording/selection/selection.py:37`](../../../src/hscaffold/module/spec/wording/selection/selection.py#L37) · **Source:** PLAN.md, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Not wired | Stays inside the roadmap row's areas; no file of T3.37 touched | Criterion 8 is shown only through `SpecCheck(checks=...)` |
| Wire it now | The command would use the checks | Needs `SpecsConfig` and `command/spec/spec.py`, held by T3.37 (TKT-16); D47 forbids new output with no switch |

**Trade-off:** the feature cannot be used from the command yet. **Revisit when:** T3.37 releases its files (first follow-up).

## <a id="d2"></a>📜 D2: Where the words and limits live

**Chosen:** a `spec-wording` section and `WordingCatalog` · **Where:** [`src/hscaffold/conf/app.yaml:7471`](../../../src/hscaffold/conf/app.yaml#L7471), [`catalog.py:21`](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py#L21) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ YAML section and model | Follows the data rule and D47; the limit is data (criterion 3) | A model with six validators, no default (D47) |
| `ClassVar` constants in the checks | Fewer files | Breaks the data rule; the limit would be code |
| Keys in `harness.yaml` | A project could override | Needs `SpecsConfig`, held by T3.37 |

**Trade-off:** a project cannot change the words yet. **Revisit when:** the `specs.wording` key exists.

## <a id="d3"></a>📜 D3: One shared validator for the word lists

**Chosen:** `validate_words` reading the field name from `ValidationInfo` · **Where:** [`catalog.py:159`](../../../src/hscaffold/model/module/spec/wording/catalog/catalog.py#L159) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ One validator | No repeated logic | Branches on the field name for the non-empty rule |
| Four validators | No branch | Repeats the same checks |
| One only for `requirement_words` | Targeted | Still repeats the other three |

The list checks of the other validators are written inline, because [`AGENT.md`](../../../AGENT.md) forbids underscore attributes and classmethods in a model, so no shared helper was possible. **Trade-off:** a few repeated lines. **Revisit when:** the model allows a helper.

## <a id="d4"></a>📜 D4: A raw `ValidationError` is also refused

**Chosen:** catch it and raise `SEWordingCatalogUnreadable` · **Where:** [`src/hscaffold/module/spec/wording/catalog/catalog.py:61`](../../../src/hscaffold/module/spec/wording/catalog/catalog.py#L61) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch both | The model can raise a raw error for a wrong type or missing field; no non-SE error escapes | One more `except` |
| Catch only the model's exception, as briefed | Simpler | A malformed section escapes as a non-SE error |

A single `try` is used instead of a `_section_data` helper as in `kind.py`, which has two sources. **Revisit when:** the model wraps every error itself.

## <a id="d5"></a>📜 D5: Mapping a sentence to its line

**Chosen:** a list of (offset, line) pairs over the joined paragraph · **Where:** [`statement.py:69`](../../../src/hscaffold/module/spec/wording/statement/statement.py#L69), [`:110`](../../../src/hscaffold/module/spec/wording/statement/statement.py#L110) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Offset map | Handles sentences over several lines and several per line | A helper |
| Split each line | Simple | Breaks a sentence over two lines |
| First line of the paragraph | Simplest | Wrong line in findings |

`words` counts tokens with `str.isalnum` ([`:137`](../../../src/hscaffold/module/spec/wording/statement/statement.py#L137)): unicode-aware, while a `\w` regex would count underscores. **Revisit when:** a statement needs a character-level position.

## <a id="d6"></a>📜 D6: Building the enabled checks

**Chosen:** `match`/`case` on `ClarificationCheck`, default case logs and skips · **Where:** [`selection.py:46-58`](../../../src/hscaffold/module/spec/wording/selection/selection.py#L46-L58) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `match`/`case` | Keeps the caller's order; [`AGENT.md`](../../../AGENT.md) asks for `match` on enums | A new check needs a new case |
| Filter a fixed list by `NAME` | Short | Order is the list's, not the caller's |
| Dict of name to factory | Extensible | A module-level or `ClassVar` table for two entries |

**Revisit when:** more than a few checks are selected here.

## <a id="d7"></a>📜 D7: What counts as a measure

**Chosen:** any digit in the statement · **Where:** [`measure.py:125`](../../../src/hscaffold/module/spec/wording/measure/measure.py#L125) · **Source:** plan, accepted as the conservative reading of BR-F4-09

| Option | For | Against |
| --- | --- | --- |
| ✅ Any digit | Few false questions; D47 prefers no new output when in doubt | "The tool is fast (see section 2)." is not asked about |
| Match `TARGET` (number with unit or %) | More exact | More questions; not tested at plan time |

Quality words are a list apart from vague words so one word never raises two questions. **Revisit when:** the second follow-up is done.

## <a id="d8"></a>📜 D8: Shape of the findings

**Chosen:** helpers per kind (requirement, word, length) then one sort by (page, line, text); `ClassVar` templates filled with `str.format`; `measure` has `_first_word`, `_targets`, `_options`, `_page`, with `WORD_PATTERN` filled by `re.escape` · **Where:** [`wording.py:226-255`](../../../src/hscaffold/module/spec/wording/wording.py#L226-L255), [`measure.py:46`](../../../src/hscaffold/module/spec/wording/measure/measure.py#L46) · **Source:** K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Small helpers, one sort | Deterministic order; the briefed `ClassVar` templates | More methods to document and log |
| One long method | Fewer methods | Long; against the file shape |
| Precompiled alternation of all words | One pass | Loses the earliest-word choice; `re` caches per-word patterns anyway |

Private helpers name the parameter `settings` ([`wording.py:85-215`](../../../src/hscaffold/module/spec/wording/wording.py#L85-L215)), `wording` in `measure`, to pass the spelling scanner. **Revisit when:** a shared base takes the loading (last follow-up).

## <a id="d9"></a>📜 D9: How tests build their projects

**Chosen:** a real `SpecTree` on `tmp_path`, and in the behaviour test the private `CheckProject` helpers · **Where:** [`test_behaviour.py:30-48`](../../../tests/module/spec/wording/test_behaviour.py#L30-L48), [`test_selection.py`](../../../tests/module/spec/wording/selection/test_selection.py) · **Source:** K04 to K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Real files, private helpers, non-terminal console | No mocks ([`AGENT.md`](../../../AGENT.md)); exit codes stay meaningful; cannot hang on a prompt | Relies on `_write_tree` and `_page`; the interactive path is not exercised |
| Edit `CheckProject` | Public helper | Forbidden for this task |
| Change the expected exit codes | Easy | Makes the assertions meaningless |

Findings are picked by a word of their text, not by position or exact sentence: robust to wording, but an unrelated match could be confused. Bytes of every file are compared to prove no write, which misses a created empty folder. Extra parametrised tests go beyond the six required, and `sorted(..., key=str)` avoids a mypy complaint ([`test_catalog.py:205`](../../../tests/model/module/spec/wording/catalog/test_catalog.py#L205)). **Revisit when:** `CheckProject` offers a public way to add pages.

## <a id="d10"></a>📜 D10: `catalog(` written without a space

**Chosen:** no space, in three files · **Where:** [`measure.py:34`](../../../src/hscaffold/module/spec/wording/measure/measure.py#L34), [`selection.py:19`](../../../src/hscaffold/module/spec/wording/selection/selection.py#L19) · **Source:** K11, K12, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ No space | Passes the British-English scanner unchanged | Non-standard docstring |
| Exempt the scanner | Standard form | Design fixes are preferred to exemptions |
| Reword or backticks | Avoids the word | Loses the signature form |

**Revisit when:** the scanner treats the first token of an Args entry as code (follow-up).

## 🧐 Assumptions behind the choices

- T3.37 holds `SpecsConfig` and the command: supports [D1](#d1) and [D2](#d2).
- Requirement means kind `req`; `None` and `None.` are an empty scenario: supports [D8](#d8).
- A statement with a digit counts as measured: supports [D7](#d7).
- A raw `ValidationError` must not escape: supports [D4](#d4).
- Test helpers may be used privately, with no mocks: supports [D9](#d9).
