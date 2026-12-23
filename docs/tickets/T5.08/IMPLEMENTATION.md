# 🎫 T5.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The check runs on a clean tree beside the checkout, holding only the ticket's changes merged onto the base branch, removed at the end, and the main checkout never moves (acceptance criterion 4 of [TICKET.md](TICKET.md), BR-F5-05).
- The exit code of a command is its verdict, its output is kept as evidence, no agent in between (criterion 3, REQ-T06-03).
- A missing tool stops the run and is named (criterion 5).
- The same checks run on Windows, macOS and Linux (criterion 6), so tests use real Git and real subprocesses rather than mocks (AGENT.md, "Tests").
- One class per file, no module-level code, async methods after sync ones, five Python files per folder at most, an object annotation never (AGENT.md, "File shape" and "Typing"); enforced by [`tests/convention/`](../../../tests/convention).
- A model raises its own `SE` exception per field, never logs, and holds no `@classmethod` (D37).
- The pack interface of I-T02-01 is used as written, and the engine, not the pack, runs the commands ([TICKET.md](TICKET.md), "Technical pages it builds on").

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the ticket's changes reach the clean tree | Copy own files, stage, apply the patch with a 3-way merge onto `origin/develop` | Merge or cherry-pick commits | A patch file and a manual copy step, to move nothing in the checkout |
| [📜 D2](#d2) | One gate or one gate per pack | One `DoneGate`, verdicts re-split by pack | One gate per pack | Slicing relies on one verdict per step in order |
| [📜 D3](#d3) | Heavy-work limit | One file lock per slot, tried in order | One lock file with a counter | Polling latency, no clean-up after a crash |
| [📜 D4](#d4) | Failure after a failed install | A set of pack IDs inside `run` | Look back through the verdict names | A little state in `run` |
| [📜 D5](#d5) | Timeout | `asyncio.wait_for` in the gate | Let `FixedCommand` enforce it | Only the started process is killed |
| [📜 D6](#d6) | Reading failures from the output | One line pass trying each form, tool-agnostic | One combined regex or a parser per tool | A few regex matches per line |
| [📜 D7](#d7) | Where ANSI removal and masking happen | `EvidenceFile.clean`, used by write and the gate | Mask in `ToolOutput`, or duplicate in the gate | The gate depends on the evidence writer |
| [📜 D8](#d8) | A tool that reports line 0 | Keep the file, drop the line | Clamp to 1, or skip the failure | A failure with a file and no line |
| [📜 D9](#d9) | Which steps apply | Folder and changed paths, the fallback on the toolchain's commands | Always run every command of every pack | A Python ticket changing only configuration runs no check |
| [📜 D10](#d10) | Merge conflicts | A failed merge verdict naming files, no pack check run | Run the checks on the unmerged tree | No evidence for the merge on a conflict (open follow-up) |
| [📜 D11](#d11) | Model validation of nested items | Before-validators wrapping errors in the container's exception | Pydantic's native nested validation | More code per validator |
| [📜 D12](#d12) | Status and exit code rule | One after-validator, mismatch before missing reason | Two validators | One pinned order |
| [📜 D13](#d13) | Tests of the tree | Real Git, a bare origin and a second clone | Mocked Git calls | Slower tests |
| [📜 D14](#d14) | CI for the TypeScript project test | Append to the existing single-process step | A new CI step | Shared failure report with the other generated-project tests |
| [📜 D15](#d15) | Documentation of the folder | Additive edits to the existing READMEs | Rewrite the status callout | Callout stale until T5.28 is merged |

## <a id="d1"></a>📜 D1: How the ticket's changes reach the clean tree

**Chosen:** a detached worktree on the base, the own files copied in and staged, the staged patch applied with `git apply --3way` · **Where:** [`src/hscaffold/module/ticket/done/check/tree/tree.py:178`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L178) and [`tree.py:208-235`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L208-L235) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy, stage, patch | The ticket's work is uncommitted in the checkout (TKT-5), so only its files are carried, never another ticket's. The main checkout's HEAD, index and status are checked unchanged by the tests ([`test_tree.py`](../../../tests/module/ticket/done/check/tree/test_tree.py)). | A patch file beside the tree, deleted in a `finally`; a read-only file needs a `chmod` retry on Windows ([`tree.py:88`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L88)). |
| Merge or cherry-pick commits | Native Git conflict handling. | The ticket has no commit before `finish`, and a merge would move a branch of the checkout. |

**Trade-off:** more code than a merge, to leave the checkout untouched.

**Revisit when:** the ticket's work is committed before the check.

## <a id="d2"></a>📜 D2: One gate or one gate per pack

**Chosen:** one `DoneGate` for the steps of every pack, `_ordered` re-splits the verdicts · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:129-197`](../../../src/hscaffold/module/ticket/done/check/check.py#L129-L197) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ One gate | One heavy slot taken, the gate built once. | The slicing assumes one verdict per step, in step order. |
| One gate per pack | No slicing. | Several slots or several waits for one check. |

**Trade-off:** a hidden ordering contract with the gate, covered by the tests of the flow.

**Revisit when:** a gate may skip or reorder steps.

## <a id="d3"></a>📜 D3: Heavy-work limit

**Chosen:** one `FileLock` per slot, the first free one held · **Where:** [`src/hscaffold/module/ticket/done/check/slot/slot.py:70`](../../../src/hscaffold/module/ticket/done/check/slot/slot.py#L70), [`slot.py:95`](../../../src/hscaffold/module/ticket/done/check/slot/slot.py#L95) · **Source:** K17, BR-F5-09

| Option | For | Against |
| --- | --- | --- |
| ✅ One lock per slot | The OS frees a lock when its holder dies, tested with a killed child process. `take` polls with `asyncio.sleep`, so the loop never blocks. | Latency up to one poll interval. |
| One lock file with a counter | One file. | Needs clean-up after a crash. |
| A database semaphore | None named beyond the idea. | A dependency this ticket does not have. |

**Trade-off:** polling latency for crash safety.

**Revisit when:** waits become long enough to be felt.

## <a id="d4"></a>📜 D4: Failure after a failed install

**Chosen:** a set of pack IDs inside `run`, keyed on the install command's name · **Where:** [`src/hscaffold/module/ticket/done/check/gate/gate.py:174-191`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L174-L191) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ A set | Exact. | One more local variable. |
| Look back through the verdicts for a failed install name | No state. | Breaks for an install in a working folder, whose name carries a suffix. |

**Trade-off:** none worth a name.

**Revisit when:** install steps stop being named by the command.

## <a id="d5"></a>📜 D5: Timeout

**Chosen:** `asyncio.wait_for` around `execute`, catching `TimeoutError`, evidence with no exit code · **Where:** [`gate.py:123-135`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L123-L135) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ `wait_for` | Matches the existing check-touched hook and leaves `FixedCommand` unchanged. | Only the started process is killed by `close`. |
| `asyncio.timeout` | Newer idiom. | No gain here. |
| `FixedCommand` enforces it | One place. | A change to T5.01's class, outside this ticket. |

**Trade-off:** a child of `uv run` can outlive the run.

**Revisit when:** `FixedCommand` kills the process tree (open follow-up).

## <a id="d6"></a>📜 D6: Reading failures from the output

**Chosen:** one pass over the lines, each form tried in turn, a path counted only if it resolves to an existing file of the tree · **Where:** [`src/hscaffold/module/ticket/done/check/output/output.py:119`](../../../src/hscaffold/module/ticket/done/check/output/output.py#L119), [`output.py:62`](../../../src/hscaffold/module/ticket/done/check/output/output.py#L62) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Forms in turn | A tool's name is never read, as the brief requires; easy to extend. | A few matches per line, filesystem calls per candidate. |
| One combined regex | One match. | Hard to read and extend. |
| A parser per tool | Precise. | Needs the tool's name, which the brief forbids reading. |

The Vitest chevron is written as a named escape so that ruff needs no suppression (K15; K05 chose an escape in its test).

**Trade-off:** the failure list explains, it never decides: the verdict is the exit code.

**Revisit when:** a tool prints a form none of the patterns reads.

## <a id="d7"></a>📜 D7: Where ANSI removal and masking happen

**Chosen:** the public `EvidenceFile.clean`, used by `write` and by the gate before reading failures · **Where:** [`evidence.py:73`](../../../src/hscaffold/module/ticket/done/check/evidence/evidence.py#L73), [`gate.py:149`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L149) · **Source:** fix round after review

| Option | For | Against |
| --- | --- | --- |
| ✅ One cleaning path | A masked token no longer reaches the report or terminal; evidence and failures cannot disagree. Masking the whole text, headers included, cannot miss a secret split across parts (K16). | The gate knows the evidence writer's cleaning. |
| Mask inside `ToolOutput` | Keeps cleaning near reading. | `ToolOutput` would need to know about secrets. |
| Duplicate the masking in the gate | None. | Two paths to keep in step. |

Only variables ending in `_TOKEN`, `_SECRET`, `_PASSWORD` or `_API_KEY` of eight characters or more are registered; the keyring is deliberately not read (review note).

**Trade-off:** the check name is masked too, which is harmless.

**Revisit when:** secrets are held in the keyring and may appear in a tool's output.

## <a id="d8"></a>📜 D8: A tool that reports line 0

**Chosen:** `_line_number` returns `None` below `DoneFailure.LINE_MIN`, so the failure keeps its file without a line · **Where:** [`output.py:89`](../../../src/hscaffold/module/ticket/done/check/output/output.py#L89) · **Source:** fix round

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop the line | Invents no number, and the whole check no longer stops: ESLint reports line 0 for a project-level error. | The failure points at a file only. |
| Clamp to 1 | A line is always shown. | A line nobody reported. |
| Skip the failure | Simple. | Loses the file and the message. |

**Trade-off:** a less precise failure, never a false one (TKT-8).

**Revisit when:** none foreseen.

## <a id="d9"></a>📜 D9: Which steps apply

**Chosen:** a step runs when its folder is in the tree and a changed path calls for the pack, with the toolchain's lint, type check and test commands when the pack declares no check · **Where:** [`selection.py:112`](../../../src/hscaffold/module/ticket/done/check/selection/selection.py#L112), [`selection.py:50`](../../../src/hscaffold/module/ticket/done/check/selection/selection.py#L50) · **Source:** plan, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Selection by paths | A ticket that touches no TypeScript runs no TypeScript check. A file named like the pack folder does not count, since `is_dir` is tested (K14). | The fallback looks only at source extensions: a Python ticket changing only configuration passes as not applicable. |
| Run every command always | Nothing is missed. | Heavy and slow on every ticket (BR-F5-09). |

**Trade-off:** the gap above, accepted because the plan says so.

**Revisit when:** `PythonPack` declares its own checks (open follow-up).

## <a id="d10"></a>📜 D10: Merge conflicts

**Chosen:** the conflict is the first verdict, failed with one failure per file, and no pack check runs · **Where:** [`check.py:75-94`](../../../src/hscaffold/module/ticket/done/check/check.py#L75-L94), [`check.py:285`](../../../src/hscaffold/module/ticket/done/check/check.py#L285) · **Source:** K19, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop at the conflict | Checks on an unmerged tree would prove nothing. Conflicts are named from the unmerged files first, then from `git apply`'s errors, so a modify/delete conflict is named too ([`tree.py:115`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L115)). | No evidence is written for the merge verdict, and an earlier round's files stay beside it (open follow-up). |
| Run the checks anyway | More information. | Misleading. |

**Trade-off:** stale evidence after a conflict, accepted as a follow-up.

**Revisit when:** the evidence of a failed merge is written.

## <a id="d11"></a>📜 D11: Model validation of nested items

**Chosen:** a before-validator accepts the model or a dict and wraps `ValidationError` and `SEInvalidModelException` in the container's own exception, with the cause chained · **Where:** [`step.py:67`](../../../src/hscaffold/model/module/ticket/done/step/step.py#L67), [`verdict.py:153`](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py#L153), [`report.py:107`](../../../src/hscaffold/model/module/ticket/done/report/report.py#L107) · **Source:** K11, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrap in a validator | Every refused field raises its own `SE` exception, as the tests and AGENT.md require. | More code per validator. |
| Native nested validation | Less code. | A bare `ValidationError`. |

**Trade-off:** code for a precise exception.

**Revisit when:** the base model maps nested errors itself.

## <a id="d12"></a>📜 D12: Status and exit code rule

**Chosen:** one after-validator: the mismatch is checked before the missing reason; exit code 0 requires passed, any other requires failed · **Where:** [`verdict.py:194-216`](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py#L194-L216) · **Source:** K11, K01

| Option | For | Against |
| --- | --- | --- |
| ✅ One validator | The order the brief pins cannot change by accident, and a test pins it. | The `# noqa: N804` for `self`, as `ScopeSpec` does. |
| Two validators | Smaller. | Order depends on the framework. |

**Trade-off:** one suppression comment per validator (classmethods are forbidden, D37).

**Revisit when:** the exceptions are re-worded (open follow-up on their docstrings).

## <a id="d13"></a>📜 D13: Tests of the tree and the flow

**Chosen:** real Git, a bare origin with `--initial-branch=develop`, a second clone to make develop move on, and a comparison of HEAD, staged diff, status and worktree list before and after · **Where:** [`tests/module/ticket/done/check/tree/test_tree.py`](../../../tests/module/ticket/done/check/tree/test_tree.py), [`tests/module/ticket/done/check/helpers.py`](../../../tests/module/ticket/done/check/helpers.py) · **Source:** K03, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Real repositories | AGENT.md: no `unittest.mock`; runs the real fetch and three-way merge on all three systems. Does not depend on the machine's Git configuration. | One clone more, slower. |
| Mocked Git | Fast. | Forbidden and proves nothing. |
| Compare only HEAD and status | Simpler. | Misses an index change or a stray commit. |

**Trade-off:** time for realism.

**Revisit when:** the suite time becomes a problem.

## <a id="d14"></a>📜 D14: CI for the TypeScript project test

**Chosen:** the test is appended to the existing generated-projects step · **Where:** [`.github/workflows/ci.yml:221`](../../../.github/workflows/ci.yml#L221) · **Source:** K10, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Append | The step already runs without xdist and with the node variable set at job level: no extra setup. | It shares that step's single process and report. |
| A separate step | Own report. | More setup, and the variable set again. |
| Set the variable in the gate's command | Self-contained. | Hides the switch inside the code. |

**Trade-off:** one shared failure report.

**Revisit when:** the step becomes slow.

## <a id="d15"></a>📜 D15: Documentation of the folder

**Chosen:** additive edits (new bullets, a section "Checking a ticket", new tree lines), exit codes described as verdicts · **Where:** [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) · **Source:** K20, K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Additive | Merges cleanly with T5.28, which edits the same README. | The status callout still lists the done check as to come (open follow-up). |
| Rewrite the callout | Accurate now. | Conflicts with T5.28. |
| A separate README for the check | Short. | TKT-29 wants one README per folder. |

**Trade-off:** a stale callout until both tickets are merged.

**Revisit when:** T5.28 is merged.

## 🧐 Assumptions behind the choices

- The fix rounds, the document checks and the `hscaffold ticket check` command are left to later tickets: supports [D9](#d9) and [D15](#d15).
- The pack interface is used as written, with the toolchain's commands when a pack declares no check: supports [D9](#d9).
- "Three systems" means Windows, macOS and Linux: supports [D13](#d13) and [D14](#d14).
- No non-functional measure applies: no choice is judged against a budget.
