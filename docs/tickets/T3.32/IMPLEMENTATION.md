# 🎫 T3.32: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A question never changes the exit code and the checks never change a page ([BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The question has the fields of [E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), and its screen is [S-F4-02](../../specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md).
- The conventions of [`AGENT.md`](../../../AGENT.md): one class per file, no module-level code, no mock, no logger passed to a class, a log before each `raise`.
- A project with no semantic check gets exactly today's output ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Question identity | Key without the line | Key with the line | Two same-text findings on different lines collapse |
| [📜 D2](#d2) | Cross-field model rules | `model_validator(mode="after")` | Field validators with `ValidationInfo` | One `noqa: N804` each |
| [📜 D3](#d3) | Nested validation | Validators build options and edits themselves | Let pydantic coerce | More code, exact exception types |
| [📜 D4](#d4) | Copying a question with a change | `_revalidated` round trip | `model_copy(update=...)` | One extra JSON round trip |
| [📜 D5](#d5) | Page containment | Resolve both paths, compare parents | Check the text only, or refuse symlinks | Two `resolve` calls |
| [📜 D6](#d6) | Where the ERROR log sits | In `apply`, before each `raise` | In the helper | Some repetition |
| [📜 D7](#d7) | `TextFile` | Built with no logger, `replace` in bytes | Pass the logger, `replace_text` | `TextFile` logs under its own name |
| [📜 D8](#d8) | Flow stop on closed input or Ctrl-C | Reuse the terminal error and `KeyboardInterrupt` | A custom stop exception | `_ask` documents what it lets through |
| [📜 D9](#d9) | Crash of a check | One broad `except` in `_gather` | Catch only `SEException` and `ValidationError` | Real bugs hide behind a warning |
| [📜 D10](#d10) | Record failure notice | Once per flow | One per failed write | One more attribute |
| [📜 D11](#d11) | Terminal test | `probe.out_stream().isatty()`, `ValueError` is closed | Private `ModeProbe._is_tty` | Duplicate isatty test |
| [📜 D12](#d12) | Report wrapping | Whole when it fits, wrapped when not | Always wrap, or never | A long wrapped line loses double spaces |
| [📜 D13](#d13) | JSON shape and format option | Typed enum option, one object | `str` option | Command imports a model enum |
| [📜 D14](#d14) | Exit code order | Computed before the questions | After | None |
| [📜 D15](#d15) | Corrupt record handling | `_keys` returns `None`, one warning per file | Raise and catch | One warning per bad file |
| [📜 D16](#d16) | Tests of the flow | Real objects, one stand-in check, no mock | Mocks | Duplicated helpers |
| [📜 D17](#d17) | READMEs | Extend in place, describe present state | Rewrite, or describe future checks | Forward reference to T3.33 to T3.36 |

## <a id="d1"></a>📜 D1: Question identity

**Chosen:** the key is (check, page, finding, text digest) · **Where:** [`question.py:251`](../../../src/hscaffold/model/module/spec/clarification/question/question.py#L251) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ No line | A question whose line moved stays closed | Two findings with the same text on different lines collapse |
| Line in the key | Exact | A kept question returns after an edit moves its line |
| The question id | Simple | The id is renumbered at each run |

**Trade-off:** accepted, to be confirmed by the owner (open follow-up). **Revisit when:** the owner prefers the line in the key.

## <a id="d2"></a>📜 D2: Cross-field rules

**Chosen:** `model_validator(mode="after")` with `# noqa: N804`, as in `ScopeSpec` · **Where:** [`question.py:209`](../../../src/hscaffold/model/module/spec/clarification/question/question.py#L209), [`option.py:128`](../../../src/hscaffold/model/module/spec/clarification/option/option.py#L128), [`edit.py:139`](../../../src/hscaffold/model/module/spec/clarification/edit/edit.py#L139) · **Source:** K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ After validator | Answer range, completeness and applied need options and time together; no dependence on field order | One noqa per validator |
| Field validators with `ValidationInfo` | Errors per field | Order of fields matters |

**Trade-off:** type errors come first, cross-field errors after. **Revisit when:** a rule needs one field only.

## <a id="d3"></a>📜 D3: Nested validation

**Chosen:** `validate_options` and `validate_edit` build the nested model and wrap its errors · **Where:** [`finding.py:156`](../../../src/hscaffold/model/module/spec/clarification/finding/finding.py#L156), [`option.py:88`](../../../src/hscaffold/model/module/spec/clarification/option/option.py#L88) · **Source:** K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Build it in the validator | The caller always gets the finding's or option's own exception, as the tests require; matches `CreditGrant.validate_share` | More code |
| Pydantic coerces | Less code | The nested exception type leaks |

**Trade-off:** exact exception types for more code. **Revisit when:** the exception types stop being part of the contract.

## <a id="d4"></a>📜 D4: Copy with a change

**Chosen:** `answered()` and `warned()` share `_revalidated`, which dumps by alias, applies the changes and validates · **Where:** [`question.py:55-65`](../../../src/hscaffold/model/module/spec/clarification/question/question.py#L55-L65) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Round trip | Every rule runs again, written once | One extra pass through JSON types |
| `model_copy(update=...)` | Cheap | Checks nothing |
| Two builders | Explicit | Code twice |

**Trade-off:** a little speed for safety. **Revisit when:** profiling shows questions are numerous.

## <a id="d5"></a>📜 D5: Page containment

**Chosen:** resolve the folder and the page path, then compare parents · **Where:** [`edit.py:89`](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L89) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolve both | Symlinks inside the folder work, those leaving it are refused | Two `resolve` calls |
| Check the text only | Cheap | A symlink can leave the folder |
| Refuse every symlink | Strict | Refuses harmless ones |

**Trade-off:** the cost of two calls. **Revisit when:** an edit is made across folders on purpose.

## <a id="d6"></a>📜 D6: ERROR log placement

**Chosen:** log in `apply` before each `raise`, `_refused` only builds the exception · **Where:** [`edit.py:53`](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L53) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ In `apply` | The `raise-log` convention wants the log directly before the `raise` | A little repetition |
| In the helper | Written once | Fails `raise-log` |

**Trade-off:** repetition. **Revisit when:** the scanner accepts a helper.

## <a id="d7"></a>📜 D7: `TextFile`

**Chosen:** `TextFile()` with no logger, written with `replace` (bytes) · **Where:** [`edit.py:89`](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L89), [`record.py:70`](../../../src/hscaffold/module/spec/clarification/record/record.py#L70) · **Source:** K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ No logger, `replace` | `logger-not-passed` forbids passing it; the page's line ends are kept | `TextFile` logs under its own name |
| Pass the logger | One log name | Forbidden |
| `replace_text` | Convenient | Normalises line ends of the page |

**Trade-off:** none that matters. **Revisit when:** the convention changes.

## <a id="d8"></a>📜 D8: Stopping the flow

**Chosen:** a closed input or Ctrl-C at a choice propagates to `_ask_all`, which turns the unanswered questions into warnings; Ctrl-C at the confirmation answers without applying · **Where:** [`clarification.py:314`](../../../src/hscaffold/module/spec/clarification/clarification.py#L314), [`:222`](../../../src/hscaffold/module/spec/clarification/clarification.py#L222) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `SETerminalNonInteractiveError` and `KeyboardInterrupt` | No new class | `_ask` must document what it lets through |
| Custom stop exception | Explicit | A new class |
| A flag from each step | No exception | Every step returns more |

**Trade-off:** documentation burden. **Revisit when:** more steps can stop the flow. Ctrl-C at the choice is an assumption of PLAN.md, not settled by S-F4-02.

## <a id="d9"></a>📜 D9: Crash of a check

**Chosen:** one broad `except Exception` in `_gather`, logged at WARNING with the error type, plus a notice · **Where:** [`clarification.py:146`](../../../src/hscaffold/module/spec/clarification/clarification.py#L146) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Broad | A crash never ends the run, as BR-F4-08 asks | Real bugs hide behind a warning |
| `SEException` and `ValidationError` only | Bugs surface | A crash ends the run |

**Trade-off:** resilience over visibility. **Revisit when:** semantic checks exist (T3.33 to T3.36) and show crashes are real bugs.

## <a id="d10"></a>📜 D10: Record failure notice

**Chosen:** one notice per flow, tracked by `unrecorded` · **Where:** [`clarification.py:196`](../../../src/hscaffold/module/spec/clarification/clarification.py#L196) · **Source:** K14. Alternative: one per failed write, which repeats itself after each answer. **Trade-off:** one more attribute.

## <a id="d11"></a>📜 D11: Terminal test

**Chosen:** `can_ask` tests `probe.out_stream().isatty()` and treats `ValueError` as closed · **Where:** [`clarification.py:343`](../../../src/hscaffold/module/spec/clarification/clarification.py#L343) · **Source:** K14. Alternatives: the private `ModeProbe._is_tty` or the `closed` attribute. The public API only is used; the isatty test is duplicated.

## <a id="d12"></a>📜 D12: Report wrapping

**Chosen:** a text is written whole when it fits and wrapped, with a hanging indent, only when it does not · **Where:** [`report.py:63`](../../../src/hscaffold/module/spec/clarification/report/report.py#L63) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrap only if needed | `TerminalConsole.wrap` collapses double spaces, which the pinned columns need | A long wrapped line loses its double spaces |
| Always wrap | Uniform | Breaks the column layouts |
| Never wrap | Simple | Long lines overflow |

Summary counts use three predicates, applied, closed and not applied, skipped, so none overlaps ([`report.py:208`](../../../src/hscaffold/module/spec/clarification/report/report.py#L208)).

**Revisit when:** the console keeps double spaces.

## <a id="d13"></a>📜 D13: Format option and JSON

**Chosen:** `--format` typed as `SpecReportFormat`; one JSON object with `findings` and `questions` · **Where:** [`spec.py:145`](../../../src/hscaffold/command/spec/spec.py#L145), [`check.py:259`](../../../src/hscaffold/module/spec/check/check.py#L259) · **Source:** K16, PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Enum | The command has no branch, Typer exits 2 | The command layer imports a model enum |
| `str` checked in the module | No import | A branch and a usage error to write |

One object is the only valid JSON holding two lists. A crash notice is not in the JSON (follow-up). **Revisit when:** a consumer needs the notices.

## <a id="d14"></a>📜 D14: Exit code order, one flow instance

**Chosen:** the code is computed before `SpecClarification` runs, and one instance serves `raise_all` and `settle` · **Where:** [`check.py:276-300`](../../../src/hscaffold/module/spec/check/check.py#L276-L300) · **Source:** K15. A question can then never change the code (BR-F4-08), and the record and notices are shared. The cost is a local variable.

## <a id="d15"></a>📜 D15: Unusable record files

**Chosen:** `_keys` returns `None` for a wrong shape and `closed()` logs one WARNING per file · **Where:** [`record.py:57`](../../../src/hscaffold/module/spec/clarification/record/record.py#L57) · **Source:** K12. Alternative: raise a `TypeError` and catch it, a generic exception raised only to be caught.

## <a id="d16"></a>📜 D16: How the flow is tested

**Chosen:** real objects and `monkeypatch`, never a mock; constants as `ClassVar` and helpers as private methods or one `helpers.py`; one stand-in check; a read-only folder on `tmp_path` for a failed write (skipped as root); models built with `model_validate` and kebab keys · **Where:** [`test_record.py:22`](../../../tests/module/spec/clarification/record/test_record.py#L22), [`helpers.py`](../../../tests/module/spec/clarification/clarification/helpers.py), [`test_edit.py`](../../../tests/module/spec/clarification/edit/test_edit.py) · **Source:** K01 to K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Real objects, local helpers | `unittest.mock` is not used here; the `module-level-code` rule forbids module constants | Helpers duplicated across files (a follow-up merges the two stand-ins) |
| Mocks, shared module | Less duplication | Forbidden or over the five-files limit |

`test_format.py` of the command moved to [`tests/command/spec/check/`](../../../tests/command/spec/check/test_format.py) because its folder was at five files. JSON is parsed from stdout alone.

**Revisit when:** a second test helper module is allowed.

## <a id="d17"></a>📜 D17: The READMEs

**Chosen:** extend the existing passages in place, describe semantic checks as not yet built (T3.33 to T3.36), one Mermaid flowchart for the clarification flow · **Where:** [`command/README.md`](../../../src/hscaffold/command/README.md), [`module/spec/README.md`](../../../src/hscaffold/module/spec/README.md), [`model/module/spec/README.md`](../../../src/hscaffold/model/module/spec/README.md) · **Source:** K17 to K19, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ In place, present state | Small diff, so T5.07 and T5.28 merge easily; true today (TKT-29) | A forward reference to tickets that may change |
| Rewrite or describe future checks | Complete | Describes code that does not exist; round 1 blocked it |

**Revisit when:** T3.33 to T3.36 land.

## 🧐 Assumptions behind the choices

None accepted by the reviewer. The assumptions of [PLAN.md](PLAN.md) (text digest key, record written only after an answer in a terminal) are those of D1 and D8.
