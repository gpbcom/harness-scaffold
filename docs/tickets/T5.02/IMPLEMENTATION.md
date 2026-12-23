# 🎫 T5.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No orchestrator code names a tool, and the three command lines come from each adapter (acceptance criteria 1 and 3 of [TICKET.md](TICKET.md)).
- Read-only kinds get only read and search, and a missing tool is a reported error naming the tool and the fix (criteria 4 and 5 of [TICKET.md](TICKET.md)).
- The suite must pass on Windows, macOS and Linux (criterion 7, [Platforms](../../specs/05-non-functional/platforms.md#measure)).
- Models are Pydantic, in `models/`, never log and have no `@classmethod` (D37, [AGENT.md](../../../AGENT.md)); one class per file and a `ClassVar` for constants.
- The timeout must stop the run and its children (I-T06-01, [the contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).
- Specifications are Proposed, so nothing is invented beyond them (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Stopping a timed-out run on Windows | `taskkill /F /T` then `kill` then reap | A Windows Job object | An external command, no timeout on it |
| [📜 D2](#d2) | Test of the grandchild case | A fixture script in `conftest.py` | A new stand-in file | May not hold the pipe on Windows |
| [📜 D3](#d3) | README step 4 wording | Says what each system does | Generic wording | Longer text |
| [📜 D4](#d4) | Kind-to-tier table and read-only kinds | `ClassVar` tables in the builder | Per-provider catalogue | Hard-coded until T5.16 |
| [📜 D5](#d5) | Sign-in check | None before the start | A probe per tool | Not-signed-in tool ends unreadable |
| [📜 D6](#d6) | Shape of `AgentRunner` | Plain service class | A `Runnable` built by a factory | Lifecycle names look alike |
| [📜 D7](#d7) | Cursor command line | `grok -p`, prompt on stdin | The bare executable | Proposed until Q9 |
| [📜 D8](#d8) | Contract stand-ins | Real launcher file per tool | An in-process fake adapter | A `.cmd` path only tested on Windows |

## <a id="d1"></a>📜 D1: Stopping a timed-out run on Windows

**Chosen:** `taskkill /F /T /PID`, then `process.kill()`, then `communicate()` · **Where:** [`agent_run.py:188-201`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L188-L201) · **Source:** FIX-K09+K03+K10 (round 1 blocking finding)

| Option | For | Against |
| --- | --- | --- |
| ✅ `taskkill /F /T` | Ships with Windows, no new dependency, kills the tree an npm `.cmd` shim leaves | An external command, no timeout or `OSError` guard yet |
| A Windows Job object | More robust | Needs `ctypes` or `pywin32`, much more code |
| `psutil` to walk the tree | Portable tree walk | A new dependency |

**Trade-off:** a plain `process.kill()` left a grandchild holding the pipes, so `communicate()` waited and `SEAgentTimeout` was never raised. `taskkill` fixes it with a few lines.

**Revisit when:** `taskkill` fails in practice (the review follow-up adds a timeout and a warning), or a dependency such as `psutil` is accepted for another ticket.

## <a id="d2"></a>📜 D2: How the grandchild case is tested

**Chosen:** a `grandchild_script` fixture · **Where:** [`conftest.py:62`](../../../tests/orchestrator/agent_runs/conftest.py#L62), [`test_agent_run.py:166`](../../../tests/orchestrator/agent_runs/test_agent_run.py#L166) · **Source:** FIX-K09+K03+K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixture script, `timeout_s=1`, 20 s bound | Reuses the existing stand-in adapter, stays in the files the fix may change | On Windows the grandchild may not inherit the pipe, so the test may pass without the fix |
| A new stand-in file | Could hold the pipes explicitly | Outside the files the fix could change |

**Trade-off:** the test is certain only on POSIX, where it passes either way. The review asks for `stdout=sys.stdout, close_fds=False` and a check on windows-latest.

**Revisit when:** the `full-matrix` run is made.

## <a id="d3"></a>📜 D3: Wording of README step 4

**Chosen:** state the group is killed on Linux and macOS and the tree on Windows · **Where:** [`README.md:251`](../../../src/hscaffold/orchestrator/README.md#L251) · **Source:** FIX-K09+K03+K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Per-system wording | Says what the code does on each system | Longer; the review notes two lines to re-wrap |
| Generic wording | Short | Wrong once the Windows branch differs |

**Trade-off:** length for accuracy. **Revisit when:** the stop is the same on every system.

## <a id="d4"></a>📜 D4: Tier and tool limits per kind

**Chosen:** `KIND_TIERS` and `READ_ONLY_KINDS` as `ClassVar`s of the builder · **Where:** [`agent_run_request.py:23-39`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L23-L39) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` table, as `CodexAdapter.AGENT_TIERS` does | Fits AGENT.md's no-module-constants rule and the existing code | Hard-coded data |
| A per-provider catalogue | The place for models | Belongs to T5.16, out of scope |

The planner and the reviewer as the only read-only kinds is a planner assumption, not stated in a specification, and the reviewer checks it.

**Trade-off:** data in code until T5.16. **Revisit when:** T5.16 lands.

## <a id="d5"></a>📜 D5: No sign-in check before the start

**Chosen:** only installation and headless mode are checked · **Where:** [`agent_run.py:76-99`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L76-L99) · **Source:** PLAN.md assumption, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ No probe | No specification names one, so none is invented (TKT-8) | A tool not signed in starts and ends as `SEAgentOutputUnreadable` |
| A probe per tool | Refuses before the start | No specified way to probe |

**Trade-off:** a later failure, never read as a pass. **Revisit when:** the owner answers a question page on sign-in probes.

## <a id="d6"></a>📜 D6: A plain service rather than a `Runnable`

**Chosen:** `AgentRunner.run_agent` on a plain class · **Where:** [`agent_run.py:33`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L33) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain service | I-T06-01 names `run_agent`; one call | `FixedCommand` beside it is a `Runnable`; `_start`/`_stop` look like lifecycle names |
| `Runnable` with a factory | Same lifecycle as `FixedCommand` (D36) | Inputs go to the constructor, so a runner per request |

The reason the worker chose is not recorded. **Open point:** the review asks the person to decide and record it.

**Revisit when:** another runner is added, or the decision is made.

## <a id="d7"></a>📜 D7: Cursor's command line

**Chosen:** `grok -p`, prompt on stdin, no model and no tool option · **Where:** [`cursor.py:217-233`](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L217-L233) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `grok -p`, stdin | TICKET.md names `grok -p`; same shape as Claude Code | Proposed until [Q9](../../specs/07-questions/q9-cursor-headless-runs.md) |
| The bare executable | The previous behaviour | Not what the ticket asks |

**Trade-off:** its lacks (tiers, tool limits, structured output) stay reported. **Revisit when:** Q9 is answered.

## <a id="d8"></a>📜 D8: Real stand-in executables for the contract suite

**Chosen:** a launcher file per tool, `sh` on POSIX and `.cmd` on Windows, running `StandInTool` · **Where:** [`conftest.py:108`](../../../tests/contracts/ai_adapters/headless/conftest.py#L108) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Real launcher | Tests the true command line and the three systems (criterion 7); `.py` files keep the module-level and `sys.argv` rules | The `.cmd` path is tested only on Windows |
| In-process fake adapter | Faster | Would not show the command line a tool receives |

**Trade-off:** coverage on Windows and macOS waits for the `full-matrix` CI run. **Revisit when:** that run is made.

## 🧐 Assumptions behind the choices

- The planner and the reviewer are the read-only kinds: supports [D4](#d4).
- Sign-in cannot be checked before the start: supports [D5](#d5).
- Cursor's `grok -p` is Proposed until Q9: supports [D7](#d7).
