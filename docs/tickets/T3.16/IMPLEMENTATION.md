# 🎫 T3.16: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each state comes from its own evidence, and one failed agent never marks the run (REQ-T06-13, criteria 1 to 8 of [TICKET.md](TICKET.md)).
- A run showing none of the new states prints the report it printed before, and no existing method of `TranscriptReader` changes (criterion 9, D47).
- The code is in `.claude/scripts/bootstrap_harness/reports/progress/` and its tests in [`tests/harness/progress/`](../../../tests/harness/progress/), as the roadmap row says.
- The code follows AGENT.md: one class per file, at most five files a folder, one `Test` class per test file, a logger and docstrings (TKT-33).
- A command the person runs is a skill listed in [`.claude/rules/command-skills.json`](../../../.claude/rules/command-skills.json) (TKT-34).
- The bootstrap harness only (D34); the engine's own report is T5.25, out of scope.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where an agent's state is decided | One `AgentState.state_of`, first rule wins | Rules spread in `RunReader` | A long argument list |
| [📜 D2](#d2) | A `failed` result of an agent | Detected in `_read_journal`'s result branch | Detected in `read()` for done agents | The agent stays done in the journal |
| [📜 D3](#d3) | How long a pending tool call keeps a run live | Its own timeout, 600 s default, one hour at most | The 20-minute stall of the run only | A fixed ceiling |
| [📜 D4](#d4) | Where the turn limit comes from | `maxTurns` in the agent's definition file | A table in the code | One file read per agent type |
| [📜 D5](#d5) | How a hand stop is recorded | A `stopped-by-hand` journal line, by `progress.py stop` | The engine's `hscaffold ticket status --stopped` | A line in a journal the runtime owns |
| [📜 D6](#d6) | How deadlock is found | A cycle in the blocking files, via the plan's file owners | Only the blocked state | Needs the plan file |
| [📜 D7](#d7) | The pull request stand-in of the tests | Its own file, `FixedPullRequest` | A `helpers.py` or an inline stand-in | One more file in the folder |
| [📜 D8](#d8) | Where the new states are documented | A states table in the page, legend on the page and in the docstring | The legend in the docstring only | Some wording twice |

## <a id="d1"></a>📜 D1: Where an agent's state is decided

**Chosen:** one `state_of`, rules in order, first that holds wins · **Where:** [`.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py:113`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py#L113) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ One class, ordered rules | One place to read and test ([`test_agent_state.py`](../../../tests/harness/progress/live/test_agent_state.py)); ❌ before ✅ and 🧢 before 🔄 follow from the order; D47 kept: a plain done, blocked or failed agent keeps its icon | Eight arguments |
| Rules spread in `RunReader.read` | No new class | `read` already builds the whole run ([`run_reader.py:246`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py#L246)) and the order would be hidden in its branches |

**Trade-off:** a wide signature for a testable order.

**Revisit when:** the engine's own report (T5.25) models the states as data.

## <a id="d2"></a>📜 D2: A `failed` result of an agent

**Chosen:** in `_read_journal`'s `result` branch, a result with `status` `failed` fills `failures[key]` (detail: its `note`, then `error`, then `failed`) · **Where:** [`.claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py:131-137`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/run_reader.py#L131-L137) · **Source:** FIX-K10+K04+K05+K13, after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ In `_read_journal` | Beside the keyed-event path, so `finished` and `state_of` work unchanged; `state_of` tests `failed` before `done`, so ❌ wins ([`agent_state.py:141`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py#L141)); the run keeps going, as criterion 2 wants | The agent stays `done` in the journal data |
| Detect in `read()` for done agents | The journal read stays simple | A second place that knows what a failure is |

**Trade-off:** one failure path, at the price of a done agent shown as ❌.

**Revisit when:** a key can be started again after it failed (see the follow-up on clearing `failures[key]`).

## <a id="d3"></a>📜 D3: How long a pending tool call keeps a run live

**Chosen:** the call's own timeout, 600 s when it gives none, at most one hour · **Where:** [`.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py:85-99`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py#L85-L99), [`.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py:43-45`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py#L43-L45) · **Source:** [`PLAN.md`](PLAN.md), criterion 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Timeout of the call, with a default and a ceiling | A run on one long call stays listed up to the call's deadline ([`runs_section.py:96`](../../../.claude/scripts/bootstrap_harness/reports/progress/report/sections/runs_section.py#L96)); a hung call cannot hold a run for ever | The default and the ceiling are fixed constants; the 600 s is Bash's maximum timeout, not its default (docs follow-up) |
| Only the 20-minute stall of the run (`RUN_STALLED_S`) | Already there | Ends a run waiting on a long call, which criterion 1 forbids |

**Trade-off:** two constants, instead of ending a run that is only waiting.

**Revisit when:** a tool's timeout can be longer than one hour.

## <a id="d4"></a>📜 D4: Where the turn limit comes from

**Chosen:** `maxTurns` of the agent type's definition file · **Where:** [`.claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py:37-63`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/turn_limits.py#L37-L63) · **Source:** read from the diff, REQ-T06-18

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the file | One source of truth with the agents' own definitions; an unknown type or a missing limit gives no cap, so old runs are unchanged | A file read per agent type |
| A table in the code | No I/O | AGENT.md says not to hard-code data, and the table would drift from `.claude/agents/` |

**Trade-off:** a read, for no duplicated data.

**Revisit when:** the reports of many runs make the read measurable (see the transcript follow-up).

## <a id="d5"></a>📜 D5: How a hand stop is recorded

**Chosen:** `progress.py stop --run <id> [--reason]` appends a `stopped-by-hand` line, once · **Where:** [`.claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py:64-83`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/run_journal.py#L64-L83), [`.claude/scripts/bootstrap_harness/reports/progress/commands/progress_command.py:277-295`](../../../.claude/scripts/bootstrap_harness/reports/progress/commands/progress_command.py#L277-L295), [`.claude/skills/progress-stop/SKILL.md`](../../../.claude/skills/progress-stop/SKILL.md) · **Source:** [`PLAN.md`](PLAN.md) (an assumption: the engine's `hscaffold ticket status --stopped` is only Proposed)

| Option | For | Against |
| --- | --- | --- |
| ✅ A journal line by a progress sub-command | Works now; the report shows ⏹️ at the next run; running twice does nothing twice (TKT-23); a skill makes it a command the person calls (TKT-34) | A foreign line in the runtime's own journal (follow-up) |
| `hscaffold ticket status --stopped` | The engine's own form | Not built: the specifications call it Proposed |

**Trade-off:** a line the runtime did not write, in exchange for a working command today.

**Revisit when:** the engine's ticket status command exists (T5.25).

## <a id="d6"></a>📜 D6: How deadlock is found

**Chosen:** a blocked task is deadlocked when blocking files lead, through the owners of the plan, back to it · **Where:** [`.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py:164-179`](../../../.claude/scripts/bootstrap_harness/reports/progress/live/agent_state.py#L164-L179), [`.claude/scripts/bootstrap_harness/reports/progress/report/progress_bars.py:89-116`](../../../.claude/scripts/bootstrap_harness/reports/progress/report/progress_bars.py#L89-L116) · **Source:** [`PLAN.md`](PLAN.md), REQ-T06-10

| Option | For | Against |
| --- | --- | --- |
| ✅ Cycle over the files' owners | Shows agents that block each other, as criterion 8 says, and not a task blocked by one that is merely working | Needs the plan and one ticket per run |
| Show every blocked agent as ⛔ | Today's behaviour | Cannot tell a cycle from a wait |

**Trade-off:** a run of several tickets gets no deadlock, as `_deadlocked` returns early ([`runs_section.py:124`](../../../.claude/scripts/bootstrap_harness/reports/progress/report/sections/runs_section.py#L124)).

**Revisit when:** a run spans several tickets.

## <a id="d7"></a>📜 D7: The pull request stand-in of the tests

**Chosen:** `FixedPullRequest` in its own file · **Where:** [`tests/harness/progress/report/sections/fixed_pull_request.py`](../../../tests/harness/progress/report/sections/fixed_pull_request.py) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Own file | One class per file and one `Test` class per test file both hold | One more file in the folder (3 of 5) |
| In a `helpers.py` | Fewer files | A helpers file holds functions, and one class per file still applies |
| Inline in each test | No file | Repeated |

**Trade-off:** a file for the conventions.

**Revisit when:** the folder reaches five files.

## <a id="d8"></a>📜 D8: Where the new states are documented

**Chosen:** a table with the evidence of each state in "The agent and run states", the legend added on the page and in the command's docstring, the example left as it was · **Where:** [`docs/harness/progress-report.md:102`](../../../docs/harness/progress-report.md#L102), [`docs/harness/progress-report.md:164`](../../../docs/harness/progress-report.md#L164), [`.claude/scripts/bootstrap_harness/reports/progress/commands/progress_command.py:124`](../../../.claude/scripts/bootstrap_harness/reports/progress/commands/progress_command.py#L124) · **Source:** K13, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One table, legend in both places | Scannable; matches the brief; the legend of `--help` and the page agree | Some wording repeats the template table |
| A bullet list per state, or spread across the template table | Shorter diff | Harder to scan |
| Regenerate the example from a new fixture | Shows the states | No fixture change was allowed; the example stays true to the fixture it cites ([line 199](../../../docs/harness/progress-report.md#L199)) |

**Trade-off:** the example does not show the new states.

**Revisit when:** a fixture with the new states is allowed.

## 🧐 Assumptions behind the choices

- The engine's `hscaffold ticket status --stopped` is only Proposed, so the bootstrap harness records the stop with `progress.py stop`: supports [D5](#d5).
