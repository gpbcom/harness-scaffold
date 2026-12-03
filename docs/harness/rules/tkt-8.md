# <a id="tkt-8"></a>TKT-8: No invented facts

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-8).

**Rule:** an agent that meets a question the specifications do not answer does not guess silently: it takes the
most conservative option, records it as an **assumption** in its result, and the scribe lists every assumption in
`PROGRESS.md`. The reviewer checks each assumption against the specifications and rejects any that contradicts them.

**No agent definition states a retired fact either:** every agent of `.claude/agents/` describes the repository as
`AGENT.md` and the decisions in force describe it, and names no folder a decision retired, such as `backend/services/`
since D576. A prompt that still names one sends its workers to rebuild what a ticket removed.

**Why:** the person approves the plan, not every detail; assumptions must stay visible. On 2026-11-29 T1.37 moved
the services directly under `backend/` (D576), but `implementer.md`, `test-writer.md` and `planner.md` still told
workers to write them in `backend/services/<service>/`, and the ad-hoc fixers of its verify rounds recreated that
folder.

**Check:** the reviewer's verdict lists the assumptions it accepted, and `tests/harness/wiring/test_agent_definitions.py`
fails on an agent definition that names a retired folder.
