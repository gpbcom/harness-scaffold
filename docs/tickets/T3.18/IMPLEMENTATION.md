# 🎫 T3.18: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The engine writes the plan page, never an agent, and a well-formed answer renders the same page as before (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md), D47).
- `tickets-approve` is never silent: one line per ticket, exit code 1 on a missing or failing plan (criteria 3 to 5).
- An agent session cannot approve (criterion 6, REQ-T08-04).
- The existing bootstrap harness tests pass (criterion 7, D47).
- The harness code follows AGENT.md: one class per file, a docstring on everything, no `Any`, no nested function, no `jsonschema` or Pydantic in the harness, and the convention tests pass ([`tests/conventions/`](../../../tests/conventions)).
- The brief for the test tasks forbade a `helpers.py` in the new test folders.
- Rules that name enforcers: TKT-3 and TKT-20 ([`tkt-3.md`](../../../docs/harness/rules/tkt-3.md), [`tkt-20.md`](../../../docs/harness/rules/tkt-20.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the approval guard is called | In the two existing guard commands, first | Inside each guard, or a new hook | One more constructor argument per command |
| [📜 D2](#d2) | How the page is written and checked | `plan.py write` renders everything before writing | Parse the graph back from the page | Graph computed twice |
| [📜 D3](#d3) | How the answer is validated | Recursive walker reading `SCHEMA` | Per-field checks or `jsonschema` | More code than field checks |
| [📜 D4](#d4) | How the waves are computed | Python port, recursive, on a deep copy | Iterative sort, or mutate as the JS did | Recursion depth |
| [📜 D5](#d5) | Reading the retry's answer | Add its label to `LABELS`, with a wiring test | Rename the workflow label | The last result wins; the test depends on the template |
| [📜 D6](#d6) | The workflow's write step | Planner retry, JSON last line, `checkRound` | Trust exit code 0 | Duplicated prompt text |
| [📜 D7](#d7) | Approving a stopped ticket | `match` and a `resumed` flag | A separate method | A boolean parameter |
| [📜 D8](#d8) | What the guard inspects | Edit, MultiEdit and Write, by `match`; Write read from disk | Also Bash | Bash is not covered |
| [📜 D9](#d9) | How the documents describe it | By icons and exit code | Verbatim messages | Longer rule paragraph |
| [📜 D10](#d10) | Test helpers | Inside the test class | `helpers.py` | Longer classes |
| [📜 D11](#d11) | Test realism | Real git repository and child processes | In-process calls | Slower |
| [📜 D12](#d12) | Expected values | Literals and hand-built pages | Calling node, hard-coded pages | Cannot catch JS drift |
| [📜 D13](#d13) | The four existing workflow tests | Changed to script `plan.py write` | Keep them unchanged | Departs from criterion 7 as written |

## <a id="d1"></a>📜 D1: Where the approval guard is called

**Chosen:** `ApprovalGuard` decides first in the git and ownership guard commands · **Where:** [`guard_git_command.py:44`](../../../.claude/scripts/bootstrap_harness/hooks/commands/guard_git_command.py#L44), [`guard_ownership_command.py:41`](../../../.claude/scripts/bootstrap_harness/hooks/commands/guard_ownership_command.py#L41) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Call it in the commands, `a or b`, the guard's decision wins | The existing guards and `settings.json` are unchanged (D47) | One extra constructor argument per command |
| Add the checks inside `GitGuard` and `OwnershipGuard` | No new class | Mixes the approval rule into two guards that do other work |
| Register a separate hook in `settings.json` | Clean separation | Changes the settings file the other tickets share |

**Trade-off:** two commands know the guard. **Revisit when:** a third hook command needs it.

## <a id="d2"></a>📜 D2: How the page is written and checked

**Chosen:** `write()` builds the whole page with `text()` before opening the plan page, and recomputes the graph for its return value · **Where:** [`plan_writer.py:105`](../../../.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py#L105), [`plan_command.py:181`](../../../.claude/scripts/bootstrap_harness/plans/commands/plan_command.py#L181) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Render first, recompute the graph | Nothing is written if rendering fails; no parsing | The graph is computed twice and needs two `type: ignore` (a follow-up) |
| Parse the graph back with `PlanReader` | Computed once | Parsing a page just rendered |

`PlanCommand` also gets a private `_write` so `handle` stays short, and builds its own `AnswerWaves` shared with the writer rather than reaching into the writer.

**Trade-off:** a cheap, deterministic double computation. **Revisit when:** the follow-up has `text()` return its graph.

## <a id="d3"></a>📜 D3: How the answer is validated

**Chosen:** a recursive walker split into `_check`, `_check_string`, `_check_object` and `_check_array`, reading the keywords of `SCHEMA`; `problems()` logs and never raises · **Where:** [`planner_answer.py:102-203`](../../../.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py#L102-L203) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Generic walker | Equals the workflow's schema by construction, no dependency | More code than field checks |
| Hand-written checks per field | Simple | Can drift from the schema |
| `jsonschema` package | Complete | The brief forbade it, and the harness uses the standard library and `yaml` only |
| Raise an `SE` exception | Familiar | The contract returns a list and the caller decides |

**Trade-off:** a small validator to maintain. **Revisit when:** the schema needs a keyword the walker lacks.

## <a id="d4"></a>📜 D4: How the waves are computed

**Chosen:** a Python port with a recursive `_level` and a visiting set, `_settle` as its own method, and a deep copy of the input · **Where:** [`answer_waves.py:88-153`](../../../.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py#L88-L153) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Recursive, deep copy | Faithful to the JS; the input is never mutated | Recursion depth bounds long chains (plans are small) |
| Nested function as in the JS | Closest to the JS | Banned by the harness rules |
| Iterative topological sort | No depth limit | Departs from the JS semantics |
| Mutate the input as the JS did | Cheaper | Brief requires no mutation |

**Trade-off:** a small copy cost. **Revisit when:** a plan grows deep enough to hit the recursion limit.

## <a id="d5"></a>📜 D5: Reading the retry's answer

**Chosen:** add `planner answer {ticket}` to `LABELS`, and a wiring test comparing the workflow's planner labels with it · **Where:** [`answer_journal.py:29`](../../../.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py#L29), [`test_answer_journal.py`](../../../tests/harness/check_plan/answers/test_answer_journal.py) · **Source:** FIX-K10+K03, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend `LABELS` | The workflow stays as it is | The first and retry answers share one journal, so the last result wins |
| Rename the workflow label | One label | Changes the workflow for the reader's sake |

Without it, `plan.py write` read the refused first answer again after a retry. K10 also split the reader into `_journals`, `_events` and `_answer` and sorts journals by `st_mtime` with a lambda, since `LiveWorkflows` has no sorting helper.

**Trade-off:** the wiring test depends on the label template format (a follow-up). **Revisit when:** a planner agent is added.

## <a id="d6"></a>📜 D6: The workflow's write step

**Chosen:** a hand-built planner retry prompt, a parsed JSON last line requiring integers, and `writeAndCheck` renamed `checkRound` · **Where:** [`ticket-plan.js:254-290`](../../../.claude/workflows/ticket-plan.js#L254-L290) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own prompt, parsed last line | The wording fits a refusal by `plan.py write`; a malformed line counts as a refusal | Some prompt text duplicated |
| Reuse the `check_plan` fix prompt | No duplication | Wording is wrong for a write refusal |
| Trust exit code 0 | Shorter | A malformed last line could crash later logic |

**Trade-off:** more code and prompt text. **Revisit when:** the engine's own planning commands of P5 replace the workflow.

## <a id="d7"></a>📜 D7: Approving a stopped ticket

**Chosen:** a `match` on `row.state` with a guarded `case "running"` when the plan is `planned`, and a `resumed` flag on `approve` · **Where:** [`plan_approvals.py:157-188`](../../../.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py#L157-L188) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` and a flag | Check and rewrite stay in one place; branching on a state follows AGENT.md | The guard must be read with care; a boolean parameter |
| `if`/`elif` chain | Familiar | Less readable, against the harness style |
| A separate `approve_changed` method | No flag | Duplicates the check and rewrite |

**Trade-off:** a flag that changes the event text and skips the board move. **Revisit when:** a third kind of approval appears.

## <a id="d8"></a>📜 D8: What the guard inspects

**Chosen:** a `match` on the tool name (Edit, MultiEdit, Write); a Write reads the file with `Path.read_text`, treating `OSError` and `ValueError` as absent · **Where:** [`approval_guard.py:95-156`](../../../.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py#L95-L156) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` and one read | No race between `exists` and read; a Write that keeps an already approved line is allowed | Bash is not inspected |
| `if`/`elif` or a dict of handlers | Familiar | Less readable; a dict needs nested callables |
| `Path.exists` first | Explicit | A race |
| Always deny a Write holding the line | Simple | Blocks harmless rewrites |

**Trade-off:** Bash edits (`sed -i`, `echo >>`) are not caught, a follow-up. **Revisit when:** that follow-up is taken.

## <a id="d9"></a>📜 D9: How the documents describe it

**Chosen:** the TKT-3 Rule paragraph names `plan.py write` and the guard hooks as enforcers; `tickets-approve` is described by icons and exit code · **Where:** [`tkt-3.md`](../../../docs/harness/rules/tkt-3.md), [`tkt-20.md`](../../../docs/harness/rules/tkt-20.md), [`SKILL.md`](../../../.claude/skills/tickets-approve/SKILL.md) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Rule paragraph and icons | The person reads it first; icons and exit code are stable | A longer paragraph |
| Enforcer entries only | Short | The rule would not state the engine-only write |
| Verbatim messages | Exact | They drift with the code |

**Trade-off:** a longer Rule. **Revisit when:** the messages become a stable contract.

## <a id="d10"></a>📜 D10: Where the test helpers live

**Chosen:** helpers inside each test class: `with_value`, `without_key`, `_journal`, `_page`, `_approve` and the others · **Where:** [`test_answer_schema.py:19`](../../../tests/harness/check_plan/answers/test_answer_schema.py#L19), [`test_page_writer.py`](../../../tests/harness/check_plan/pages/test_page_writer.py), [`test_approval_group.py:34`](../../../tests/harness/check_plan/approvals/test_approval_group.py#L34) · **Source:** K01, K03, K04, K06; K02 and K07 used module-level functions

| Option | For | Against |
| --- | --- | --- |
| ✅ Methods of the class | Follows the brief and the one-class rule | Longer classes |
| `helpers.py` | Shared | Forbidden by the brief |
| Module-level functions | Short tests | The shape rule does not allow them in tests; the scanners accept them in [`test_answer_waves.py:12-21`](../../../tests/harness/check_plan/answers/test_answer_waves.py#L12-L21) and [`test_approval_guard.py`](../../../tests/harness/check_plan/approvals/test_approval_guard.py) |
| Import `plan_run` from [`tests/harness/tickets/helpers.py`](../../../tests/harness/tickets/helpers.py) | Reuse | It writes an empty result; `run()` cannot set `CLAUDE_CONFIG_DIR` |

Two stacked `parametrize` decorators serve the schema test ([`test_answer_schema.py:84`](../../../tests/harness/check_plan/answers/test_answer_schema.py#L84)) instead of 12 literal pairs, at the cost of less readable ids.

**Trade-off:** the two module-level cases are a follow-up. **Revisit when:** the follow-up is taken.

## <a id="d11"></a>📜 D11: How real the tests are

**Chosen:** a real git repository and child processes for the guard and the approval tests; `sys.executable` for the failing check command · **Where:** [`test_approval_guard.py`](../../../tests/harness/check_plan/approvals/test_approval_guard.py), [`test_approval_group.py:30`](../../../tests/harness/check_plan/approvals/test_approval_group.py#L30) · **Source:** K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Child processes | Proves the wiring and the exit code 0 as Claude Code sees it | Slower |
| In-process calls | Faster | Would not prove the hook wiring |
| `python3 -c` in the check command | As in the brief | `sys.executable` behaves the same inside uv |

`payload_of` is annotated `Callable[[Path], JsonTypes.Object]` and the `type: ignore` is gone; a `Protocol` would add a class for no gain.

**Trade-off:** time per test. **Revisit when:** the suite's duration becomes a problem.

## <a id="d12"></a>📜 D12: Expected values

**Chosen:** literals produced once by node for the waves, a hand-built page passed through `PlanPage().render`, and text assertions with one regex for the workflow wiring · **Where:** [`test_answer_waves.py`](../../../tests/harness/check_plan/answers/test_answer_waves.py), [`test_page_writer.py`](../../../tests/harness/check_plan/pages/test_page_writer.py), [`test_page_workflow.py:1`](../../../tests/harness/check_plan/pages/test_page_workflow.py#L1) · **Source:** K02, K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals and hand-built pages | Independent of the JS functions that leave the workflow here | Cannot catch later drift, but that JS is gone; the page test relies on `AnswerWaves` being correct |
| Call node from the tests | Always current | Couples the tests to code this ticket removes |
| Hard-code the rendered text | Independent | Long and brittle |
| Parse the JS with node (wiring) | Exact | Needs an extra tool; text assertions match the existing wiring tests |

K03 also added tests beyond the brief: file order over key order, a newer journal without the answer, and a started planner without a result.

**Trade-off:** text-based wiring tests are sensitive to formatting. **Revisit when:** the workflow is rewritten in P5.

## <a id="d13"></a>📜 D13: The four existing workflow tests

**Chosen:** change [`test_scripted_event_rows.py`](../../../tests/harness/workflows/events/test_scripted_event_rows.py), [`test_plan_fix_round.py`](../../../tests/harness/workflows/plan_fixes/test_plan_fix_round.py), [`test_plan_facts_and_interfaces.py`](../../../tests/harness/workflows/test_plan_facts_and_interfaces.py) and [`test_unreported_runner_steps.py`](../../../tests/harness/workflows/unreported/test_unreported_runner_steps.py) to script a `plan.py write` step printing a `tasks`, `waves` and `widest` line · **Source:** FIX-K01 to K07, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Script `plan.py write` in each test | Each file keeps its expected counts explicit; they match the new workflow | Departs from criterion 7, "as they are" |
| Give `plan.py write` a default answer in [`tests/harness/workflows/helpers.py`](../../../tests/harness/workflows/helpers.py) | One change | That file was not in the worker's files |
| Keep the scribe checks | Unchanged | They can no longer pass: each scripted the agent writing the plan page, which UC-F5-02 now forbids |
| Drop the tests | Simple | Loses the coverage of the rest of the workflow |

The check of the written graph now looks at the `plan.py write` runner steps (labels and count), and the interface test checks that the planner prompt asks for the pinned interface. The folding itself is covered by [`test_answer_waves.py`](../../../tests/harness/check_plan/answers/test_answer_waves.py) and [`test_page_writer.py`](../../../tests/harness/check_plan/pages/test_page_writer.py).

**Trade-off:** `test_the_pinned_interface_reaches_both_briefs` became a weaker check. The reviewer asks the person to accept this reading of criterion 7 explicitly. **Revisit when:** `helpers.py` of the workflow tests gives `plan.py write` a default answer.

## 🧐 Assumptions behind the choices

None.
