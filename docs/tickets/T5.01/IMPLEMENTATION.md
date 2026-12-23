# 🎫 T5.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A graph with a cycle, a missing dependency, an unknown agent or a shared file is refused with ids and field (AC1, [TICKET.md](TICKET.md)).
- The same graph gives the same waves on every run (AC2).
- A code task needs a tests task before it (AC3, BR-F5-02).
- A non-zero exit code fails the task and keeps the code and output (AC4).
- Typer is not used here, no module-level code, no `@classmethod`, one class per file, an ERROR log before each raise ([`AGENT.md`](../../../AGENT.md)).
- Models never log and import only `models` and `exceptions` ([`AGENT.md`](../../../AGENT.md), D37).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a cycle is found | DFS per task | Tarjan components | Quadratic time for simpler code. |
| [📜 D2](#d2) | How the waves are computed | Relaxation passes | Kahn topological sort | Up to n passes for a stable order. |
| [📜 D3](#d3) | A shared file in one wave is refused, never moved | Refuse | Move the later task | A plan author must add the dependency by hand. |
| [📜 D4](#d4) | Tests first is checked on direct dependencies | Direct dependencies | Any earlier task | Strict: each code task names its tests task. |
| [📜 D5](#d5) | One `_check_*` helper per group, raising after an ERROR log | Inline | One shared error-building helper | Repetition for conformance. |
| [📜 D6](#d6) | The exceptions carry the task ids and the field | Copy | Keep the caller's list | One allocation. |
| [📜 D7](#d7) | A fixed-command error adds no exit code | Inherit | Override EXIT_CODE | No distinct exit code. |
| [📜 D8](#d8) | How the process output is captured | Popen + communicate | subprocess.run | A blocked wait for a hanging command. |
| [📜 D9](#d9) | `argv` is a property over `arguments` | Property | Plain attribute | A differently named attribute. |
| [📜 D10](#d10) | `FixedCommandResult.status` is a plain property | Property | computed_field | The status is rebuilt from the exit code on read. |
| [📜 D11](#d11) | `validate_argv` returns the list unchanged | Return as checked | Copy | None. |
| [📜 D12](#d12) | One validator per field of `PlanTask`, with `str(item).strip()` for list items | Written out | A shared helper | Repetition. |
| [📜 D13](#d13) | How the tests are written | Parametrised | One test per case | Readability of one failing row for brevity. |
| [📜 D14](#d14) | What the README work touches | Numbered item | Node only | Item numbers move by one. |

## <a id="d1"></a>📜 D1: How a cycle is found

**Chosen:** A task is on a cycle when it is reachable from itself (DFS per task) · **Where:** [`src/hscaffold/orchestrator/graphs/graph.py:54`](../../../src/hscaffold/orchestrator/graphs/graph.py#L54) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ DFS per task | Plain and deterministic. A self-dependency needs no special case. | O(n*e) instead of linear. |
| Tarjan strongly-connected components | Linear time. | More code for plan sizes that stay small; K09 judged the DFS enough. |

**Trade-off:** Quadratic time for simpler code.

**Revisit when:** a plan holds thousands of tasks.

## <a id="d2"></a>📜 D2: How the waves are computed

**Chosen:** Relaxation passes over the task list in plan order, shared by `validate` and `waves` through `_grouped` · **Where:** [`src/hscaffold/orchestrator/graphs/graph.py:75`](../../../src/hscaffold/orchestrator/graphs/graph.py#L75) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Relaxation passes | Set-free, so the order is deterministic (AC2). One code path for both methods. | Up to n passes. |
| Kahn topological sort | Linear. | Needs sets or queues whose order must be fixed by hand. |
| Memoised recursion | Short. | Recursion on user-provided depth. |

**Trade-off:** Up to n passes for a stable order.

**Revisit when:** plans grow past a few hundred tasks.

## <a id="d3"></a>📜 D3: A shared file in one wave is refused, never moved

**Chosen:** `_check_files` raises `SEGraphFileShared` · **Where:** [`src/hscaffold/orchestrator/graphs/graph.py:163`](../../../src/hscaffold/orchestrator/graphs/graph.py#L163) · **Source:** read from the diff, PLAN and review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | REQ-T06-01 criterion 1 and AC1 of TICKET.md say the plan is refused. | BR-F5-03's example says the later task moves to wave 3. |
| Move the later task to the next wave | Matches the example of BR-F5-03. | Contradicts AC1. Not chosen by any worker. |

**Trade-off:** A plan author must add the dependency by hand.

**Revisit when:** the owner settles the question raised in the follow-ups, before T5.06 and T5.07.

## <a id="d4"></a>📜 D4: Tests first is checked on direct dependencies

**Chosen:** `_check_tests_first` wants a tests task among a code task's dependencies · **Where:** [`src/hscaffold/orchestrator/graphs/graph.py:186`](../../../src/hscaffold/orchestrator/graphs/graph.py#L186) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Direct dependencies | Simple, and the failing task ids are named in the field depends-on. | A code task that depends on another code task that depends on tests is refused. |
| Any task before it in the graph | More permissive. | Not what the code does. The review notes that the wave is never checked. |

**Trade-off:** Strict: each code task names its tests task.

**Revisit when:** BR-F5-02 is read as 'any earlier tests task'.

## <a id="d5"></a>📜 D5: One `_check_*` helper per group, raising after an ERROR log

**Chosen:** Inline log then raise in each helper · **Where:** [`src/hscaffold/orchestrator/graphs/graph.py:109`](../../../src/hscaffold/orchestrator/graphs/graph.py#L109) · **Source:** K09, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline log then raise | The `raise-log` scanner finds the log just before each raise (AGENT.md). | A little repetition. |
| A helper that logs and builds the exception | No repetition. | Hides the raise from the scanner. |
| One long `validate` | No helpers. | Seven checks in one method, harder to read. |

**Trade-off:** Repetition for conformance.

**Revisit when:** the scanner can follow a helper.

## <a id="d6"></a>📜 D6: The exceptions carry the task ids and the field

**Chosen:** `SEGraphError` copies `task_ids` into a new list · **Where:** [`graph_errors.py:33`](../../../src/hscaffold/orchestrator/exceptions/graph_errors.py#L33) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy, `[]` when None or empty | The caller cannot change the error later. AC1 asks for ids and field. | One small allocation. |
| Keep the caller's list | No copy. | Shared mutable state. |
| A mutable default | None. | Shared across instances. |

**Trade-off:** One allocation.

**Revisit when:** errors hold large id lists.

## <a id="d7"></a>📜 D7: A fixed-command error adds no exit code

**Chosen:** `SEFixedCommandError` and `SEFixedCommandUnstartable` inherit `ExitCode.FAILURE` · **Where:** [`fixed_command_errors.py:7`](../../../src/hscaffold/orchestrator/exceptions/fixed_command_errors.py#L7) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Inherit | The interface says `FAILURE`. No duplicated code. | No code of its own to tell the two apart. |
| Override `EXIT_CODE` | Explicit. | Repeats the base value. |

**Trade-off:** No distinct exit code.

**Revisit when:** a command needs its own exit code.

## <a id="d8"></a>📜 D8: How the process output is captured

**Chosen:** `Popen` then `communicate()`, stderr merged into stdout · **Where:** [`src/hscaffold/orchestrator/fixed_commands/fixed_command.py:95`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L95) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Popen + communicate | Keeps the handle for `close()` to kill. Avoids a pipe deadlock on large output (a test prints about 1 MB). | No timeout: a hanging command blocks (follow-up). |
| `subprocess.run` | Shorter. | No handle for `close()`. |
| Reading the pipe in a loop | Could stream. | More code, and the deadlock risk is the caller's. |

**Trade-off:** A blocked wait for a hanging command.

**Revisit when:** a ticket takes REQ-T06-03 criteria 3, 4 and 6 (timeout, process group).

## <a id="d9"></a>📜 D9: `argv` is a property over `arguments`

**Chosen:** Stored as `arguments`, exposed as `argv` · **Where:** [`src/hscaffold/orchestrator/fixed_commands/fixed_command.py:54`](../../../src/hscaffold/orchestrator/fixed_commands/fixed_command.py#L54) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Property | Tests use `command.argv`, and the `sys-argv` convention scanner passes. | The stored attribute name differs from the interface. |
| A `self.argv` attribute as the interface pins | Exactly the interface. | Fails the `sys-argv` convention. |
| A setattr trick | Hides the name. | Obscure. |

**Trade-off:** A differently named attribute.

**Revisit when:** the scanner accepts `argv` attributes.

## <a id="d10"></a>📜 D10: `FixedCommandResult.status` is a plain property

**Chosen:** A `@property`, not `computed_field` · **Where:** [`result.py:112`](../../../src/hscaffold/models/fixed_commands/results/result.py#L112) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `@property` | The brief wants `model_dump()` to leave it out. | Not serialised. |
| `computed_field` | Serialised with the result. | Puts `status` in `model_dump()`. |

**Trade-off:** The status is rebuilt from the exit code on read.

**Revisit when:** a consumer needs the status in the dump.

## <a id="d11"></a>📜 D11: `validate_argv` returns the list unchanged

**Chosen:** No copy of the list, items unstripped · **Where:** [`result.py:48`](../../../src/hscaffold/models/fixed_commands/results/result.py#L48) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Return as checked | Pydantic's `List[str]` copies it on the way in. The brief wants items unstripped. | None. |
| Copy the list | Defensive. | Redundant. |
| Rely on `List[str]` alone | Less code. | The field would not raise its own exception. |

**Trade-off:** None.

**Revisit when:** argv items must be normalised.

## <a id="d12"></a>📜 D12: One validator per field of `PlanTask`, with `str(item).strip()` for list items

**Chosen:** Each field has its own validator written out · **Where:** [`task.py:64-232`](../../../src/hscaffold/models/plans/tasks/task.py#L64-L232) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Written out | AGENT.md forbids module-level helpers, and each field must raise its own exception. `str(item).strip()` satisfies mypy after the str guard. | Repeated code. |
| A shared helper or base validator | No repetition. | Forbidden at module level, and one exception per field is lost. |
| `cast()` or a second `isinstance` | Explicit typing. | Longer lines. |

**Trade-off:** Repetition.

**Revisit when:** AGENT.md allows a generic base for validators.

## <a id="d13"></a>📜 D13: How the tests are written

**Chosen:** One parametrised table of bad values and one baseline helper per model; per-class parametrisation for errors; seeded property test · **Where:** [`test_task.py:76`](../../../tests/models/plans/tasks/test_task.py#L76) · **Source:** K01, K02, K03, K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised tables, a module-level `valid_data()` ([`test_task.py:28`](../../../tests/models/plans/tasks/test_task.py#L28)), `model_validate` with kebab keys ([`test_result.py:48`](../../../tests/models/fixed_commands/results/test_result.py#L48)), 10 fixed seeds with `random.Random` ([`test_graph_waves.py:68`](../../../tests/orchestrator/graphs/graph/test_graph_waves.py#L68)), a private `_command` helper ([`test_fixed_command.py:21`](../../../tests/orchestrator/fixed_commands/test_fixed_command.py#L21)), a 20000-line output ([`test_fixed_command.py:46`](../../../tests/orchestrator/fixed_commands/test_fixed_command.py#L46)), `a_task` defaults ([`helpers.py:17`](../../../tests/orchestrator/graphs/graph/helpers.py#L17)) | Compact, no new dependency, reproducible. Many lines detect truncation and exercise the 64 KB pipe buffer. | One failing row is less obvious to read; less shrinking. |
| One test per field or per class; hypothesis; a fixture or `helpers.py`; one 1 MB line | Clearer failure per case; shrinking. | More repetition; a new dependency; an extra file; a single line tests less. |

**Trade-off:** Readability of one failing row for brevity.

**Revisit when:** a property needs shrinking, or a row's failure is hard to read.

## <a id="d14"></a>📜 D14: What the README work touches

**Chosen:** `orchestrator/README.md` as K11 wrote it, and a new item 8 in the container README · **Where:** [`src/hscaffold/README.md:105-111`](../../../src/hscaffold/README.md#L105-L111) · **Source:** K11, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Verify the folder README, add a numbered item to the container | Matches the existing prose of the container. The reviewer's blocking finding was the stale container README. | Later items move by one. |
| A Mermaid node only, or a sentence elsewhere | Smaller change. | Does not link each class. |
| Rewrite or redraw the folder README | Fresh graph. | Churns a correct file. |

**Trade-off:** Item numbers move by one.

**Revisit when:** a ticket connects the orchestrator to `commands/`.

## 🧐 Assumptions behind the choices

None.
