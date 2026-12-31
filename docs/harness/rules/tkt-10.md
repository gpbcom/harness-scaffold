# <a id="tkt-10"></a>TKT-10: Elapsed time and tokens in PROGRESS.md

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-10).

**Rule:** at the end of every ticket workflow (plan, run, re-run), whether it finishes or stops, the workflow runs,
in a runner step (or the integrator, just before the ticket's commit),

```bash
python3 .claude/scripts/reports/progress.py timings --ticket <ID> --write
```

which writes, between the `<!-- timings -->` markers of `PROGRESS.md`, measured from the agents' transcripts:

- the **overall ticket time** (first start to last activity), the time with agents working, the time between runs
  (approvals, fixes) and the number of runs;
- the **tokens consumed**: input, output, cache write and cache read, in total and **by model**;
- per run: per phase and **per step**, the start, end, elapsed time and tokens.

The 📝 Events table above it holds what the timings cannot measure: approvals, decisions, merges, verdicts, stops,
each with its time. **Its rows are written by a command, never by hand** (LV-P0-09: the scribe spent 136 steps and
29.38 million tokens in P0, most of them on these rows): `python3 .claude/scripts/reports/progress.py event --ticket
<ID> --step <event> --by <who> --result <result>`, or one `--row "| <event> | <by> | <result> |"` per row as the
workflows note them. It times each row (`--at`, else the current minute), makes the table when it is missing, and
never writes the same row twice (TKT-23). **The workflows run it themselves**, in the runner step that ends a wave
stop, a run (with the timings) and a plan (with the references, the timings and the board): `ticket-run.js` writes
every row it noted, the stop and the wait for the code review included, and `ticket-plan.js` the `Plan written` and
`Plan check failed` rows. **Each `--row` is one shell word in single quotes, each `'` written `'\''`**
(`shellQuote()` of both workflows), so that the quotes, `$` and backticks a row holds reach the script unchanged; a row
is put on one line first. A checkout whose `progress.py` has no `event` command yet (a ticket started before it,
TKT-11) exits non-zero, and the scribe writes the same rows. The scribe keeps what needs writing rather than
appending: `TICKET.md`'s status, `PLAN.md` and its Push line, `REVIEW.md`, the review state and the follow-ups; a run
with none of them calls no scribe. `--file` names another `PROGRESS.md` than the ticket's, for `timings` too: a
harness worktree that measures finished tickets again writes its own copy, never the main checkout's.

What the timings measure, they measure once and in full:

- **each API call counts once.** A transcript writes one row per content block of a reply, each with the reply's
  whole usage, 2.4 rows a reply on average over 200 transcripts of P0; summing the rows gave P0 845.75M tokens for
  483.25M (1.75 times). The rows of one message id are one call. Figures written before 2026-11-28 are higher for it, until `timings --write` runs again;
- **an agent's time starts at its own task** (L-96). Claude Code copies the messages the person queued into each
  agent's transcript, and the workflow relays the person's request in a row before the task; both keep the moment the
  person wrote them, hours earlier. `TranscriptReader` leaves those rows out of every time: the agents' table, the
  saved timings and the age of a running agent. The wait for a free slot (TKT-35) comes after the task, so it counts;
- **📦 the context of each step's first call** (smallest, median, largest): what a step reads before it does
  anything (system prompt, tools, instruction files, brief), the fixed context every step pays (LV-P0-15);
- **the person's code review** (TKT-18): `progress.py review --ticket <ID> --start` when the person starts reading
  the diff and `--end` when they are done, two events timed to the second, each written once;
- **what a ticket waited for** (TKT-30), as two more events: `Start held: <reason>`, once per distinct reason, when the
  start rule holds an approved ticket (TKT-16), and `Hook gave up on a heavy-work slot after <s> s in <worktree>`,
  when a hand-back hook leaves its checks to the verifier (TKT-13);
- **the coordinator's work** (TKT-30): `progress.py coordinator --phase P<n> --write` writes
  `docs/tickets/HARNESS-WORK-P<n>.md`, the active time and the tokens of the main session and of the agents it
  started outside the ticket workflows, by the branch they worked on (harness and fix branches, the tickets' branch,
  the rest), from the first ticket of the phase.

**Why:** the person decides the cost tier (TKT-7) and the pace of the roadmap from real durations and consumption.

**Check:** `PROGRESS.md` of every ticket has the timings block, updated after its last run; the tests of
`tests/harness/progress/` pass (event rows written once and in order, a table made when missing, each API call
counted once, an agent's time started at its own task, the first-call context, the code review events, the
coordinator's work split by branch, the timings written into `--file`), and those of
`tests/harness/workflows/events/` (the workflows write their rows with `progress.py event` and the scribe appends
none, a row with quotes, `$` and backticks reaches the table unchanged, a checkout without the command gets its rows
from the scribe). `tests/harness/tickets/refusal/test_start_refusals.py` and
`tests/harness/check_touched/slot/test_slot_give_up.py` cover the two waiting events.
