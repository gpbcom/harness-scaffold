# 🎫 T3.23: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- T3.01's rules give the same results, and a question never changes the exit code (acceptance criteria 4 and 6 of [TICKET.md](TICKET.md), D47).
- A command class holds no logic and a runner is an `AsyncRunnable` built by its factory ([`AGENT.md`](../../../AGENT.md)).
- A rule that fails to prove itself names the file wrongly flagged (BR-F7-06, acceptance criterion 3).
- Every file has one class and a docstring, and ruff, mypy and the convention tests pass ([`AGENT.md`](../../../AGENT.md)).
- Models only validate and never log ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where proof findings show | Detail lines under the table | Subject in the VERDICT cell | Extra lines only when a proof fails |
| [📜 D2](#d2) | How a rule file is read in the check | One helper returns findings, questions and definition | Read the file twice, or three helpers | A three-item tuple |
| [📜 D3](#d3) | Where `rule enforce` refuses `command` and `pattern` | In `RuleEnforcement._enforcer`, from `needs_path` | In the command class | One more check in the module |
| [📜 D4](#d4) | Silencing N804 on the after validator | Inline `noqa` | Rename `self` to `cls`, or a per-file ignore | One comment, as elsewhere |
| [📜 D5](#d5) | Type of `error_class` in the error test | `Type[SERuleError]` | Bare `type` with `getattr`, or `type: ignore` | None noted |
| [📜 D6](#d6) | How the report test builds definitions | Real `RuleDefinition` via `model_validate` | `type: ignore`, or raw dicts | Slightly more test code |
| [📜 D7](#d7) | Which graphs and READMEs the doc task redraws | The three folders it owns | Also the container graphs | Containers wait for integrate |
| [📜 D8](#d8) | How the README names the proof kinds | Command and pattern as run; review and agent as never run | List every kind the judge runs | A reader may miss that a `test` with a command runs |
| [📜 D9](#d9) | The README rule-file example | A pattern and a command enforcer | Command only, or no path prefix | A longer, illustrative block |

## <a id="d1"></a>📜 D1: Where proof findings show

**Chosen:** Detail lines under the table · **Where:** [`src/hscaffold/module/rule/check/report_screen.py:131`](../../../src/hscaffold/module/rule/check/report_screen.py#L131) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `Proof <id>: <words>: <subject>  FAIL` lines | Names the wrongly flagged file as BR-F7-06 and AC3 need. The VERDICT stays as the brief states it. T3.01 output is unchanged when no proof fails | Extra lines on failure |
| Subject in the VERDICT cell | One line per rule | Departs from the brief's verdict and widens the table |
| Print nothing, rely on the logs | No screen change | The file is not named on screen, so AC3 is not met |

**Trade-off:** more output only when something fails.

**Revisit when:** the screen is next touched; the review notes the words differ from the S-F7-01 mock-up (a follow-up).

## <a id="d2"></a>📜 D2: How a rule file is read in the check

**Chosen:** `_definition_findings` returns findings, questions and the definition together · **Where:** [`src/hscaffold/module/rule/check/check.py:106`](../../../src/hscaffold/module/rule/check/check.py#L106) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper, one tuple | One read per rule file | A three-item tuple |
| Read the rule file twice | Simple helpers | Two reads of one file |
| Three helpers | Small helpers | Three reads or shared state |

**Trade-off:** a slightly awkward return type for a single read.

**Revisit when:** the helper gains a fourth output; then return a small model.

## <a id="d3"></a>📜 D3: Where `rule enforce` refuses `command` and `pattern`

**Chosen:** In `RuleEnforcement._enforcer`, right after the kind is known · **Where:** [`src/hscaffold/module/rule/registry/enforcement.py:78`](../../../src/hscaffold/module/rule/registry/enforcement.py#L78) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ In the module | The command class stays free of logic ([`AGENT.md`](../../../AGENT.md)). Allowed kinds come from `needs_path`, not a hard-coded list | The error is named "kind unknown" although the kind is known (follow-up) |
| In the kind list building | Fewer lines | Mixes list and refusal |
| In the command class | Early | Breaks the no-logic rule for commands |

**Trade-off:** a misleading error name until a dedicated error is added.

**Revisit when:** T3.25 adds rules from the chat.

## <a id="d4"></a>📜 D4: Silencing N804 on the after validator

**Chosen:** Inline `noqa: N804` · **Where:** [`src/hscaffold/model/rule/enforcer/enforcer.py:174`](../../../src/hscaffold/model/rule/enforcer/enforcer.py#L174) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline `noqa` | Same comment as `AgentResult.validate_times`, `RunJournal.validate_unique_tasks` and `CreditWait.validate_rate_limit` | One comment |
| Rename `self` to `cls` | No comment | Wrong for an after validator |
| Per-file ignore in [`pyproject.toml`](../../../pyproject.toml) | No inline comment | Outside the task's files |

**Trade-off:** one comment.

**Revisit when:** ruff is configured to accept after validators.

## <a id="d5"></a>📜 D5: Type of `error_class` in the error test

**Chosen:** `Type[SERuleError]` · **Where:** [`tests/module/rule/exception/test_rule_errors.py:1-20`](../../../tests/module/rule/exception/test_rule_errors.py#L1-L20) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `Type[SERuleError]` | mypy sees `EXIT_CODE` without ignores, and it follows the typing rule (`Type` from `typing`) | None given |
| Bare `type` with `getattr` | Short | Hides the type |
| `type: ignore` | Quick | Silences mypy |

**Trade-off:** none stated.

**Revisit when:** the error family changes.

## <a id="d6"></a>📜 D6: How the report test builds definitions

**Chosen:** A `definition` helper builds a real `RuleDefinition` through `model_validate`, and `RuleReport` takes a `List[RuleDefinition]` · **Where:** [`tests/module/rule/check/test_report_screen.py:48-86`](../../../tests/module/rule/check/test_report_screen.py#L48-L86) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Real model | Type-correct, exercises the real model | A little more code |
| `type: ignore` | Short | Hides the error |
| Raw dicts, relying on the before-validator | Short | Not type-correct |

**Trade-off:** a few more lines for correct types.

**Revisit when:** the model gains required fields that make the helper long.

## <a id="d7"></a>📜 D7: Which graphs and READMEs the doc task redraws

**Chosen:** `model/rule`, `module/rule` and `command` only · **Where:** [`src/hscaffold/model/rule/README.md`](../../../src/hscaffold/model/rule/README.md) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Its three folders | Follows TKT-16 and TKT-29: container files wait for integrate | Container graphs are stale until then |
| Also the container graphs | Fresher | Outside the task's files, brief only allowed it |

**Trade-off:** stale container graphs until integration.

**Revisit when:** integrate redraws them.

## <a id="d8"></a>📜 D8: How the README names the proof kinds

**Chosen:** Command and pattern as run on examples, review and agent as never run · **Where:** [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the two new kinds | Says what is new | Leaves out `test` with a command, which [`EnforcerJudge.judge`](../../../src/hscaffold/module/rule/enforcer/judge.py#L177) also runs |
| List every kind the judge runs | Complete | Longer |

**Trade-off:** a reader may miss that a `test` enforcer with a command is run.

**Revisit when:** the README is next edited.

## <a id="d9"></a>📜 D9: The README rule-file example

**Chosen:** Show a pattern and a command enforcer · **Where:** [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Both kinds | Covers both new kinds | Longer, and its paths are illustrative |
| Command only | Shorter | Hides pattern |
| Without the `tests/examples` prefix | Shorter paths | Less realistic |

**Trade-off:** a longer block that the code does not check.

**Revisit when:** a real rule file ships.

## 🧐 Assumptions behind the choices

- K16: An invalid rule file gives only RULE_FILE_INVALID: supports [D2](#d2).
- K16: Proof findings print a `Proof` line under the table: supports [D1](#d1).
- K17: The rule-file example is illustrative: supports [D9](#d9).
- K11: N804 was the only real ruff failure: supports [D4](#d4).
- K04/K07: The two mypy errors in the tests were fixed by the decisions recorded: supports [D5](#d5) and [D6](#d6).
