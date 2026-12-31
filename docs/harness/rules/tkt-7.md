# <a id="tkt-7"></a>TKT-7: Models and cost (balanced tier)

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-7).

**Rule:** each agent's model and effort are set in its file and changed only here:

| Agent | Model | Effort | Why |
| --- | --- | --- | --- |
| planner, reviewer, efficiency-analyst | opus | high | Errors here cost the most: a bad plan or a missed defect wastes whole waves, and a wrong lever (TKT-30) steers a whole phase |
| implementer, test-writer, frontend-implementer, integrator, ticket-writer, explainer | sonnet | medium | Most coding work, at a fraction of opus's cost; explaining the work and its trade-offs needs to read code, which haiku does poorly; the integrator only resolves a conflict and finishes the ticket |
| doc-writer, scribe, verifier, runner | haiku | low | Mechanical work: documents, running checks; the runner runs the fixed commands of one gate in one command line and reports each exit code |

- **Where the settings live (D43, D47):** the tier, reasoning level and turn limit of each agent, and the constants of
  the ticket run (`max_parallel`, `max_fix_rounds`), are data in `.claude/harness.json`, not in the
  workflow code. Its `agents` map holds each agent kind's `tier` (`strong`, `mid`, `light`), `reasoning` (`low`,
  `medium`, `high`) and `max_turns`, and its `workflows` map holds the ticket run's constants. Its `catalogue` maps
  each tier to the model (`strong` is opus, `mid` sonnet, `light` haiku) and each reasoning level to the effort, as
  the agent files' frontmatter holds them, unchanged. Each agent's instructions end with `**Turn limit:** <n> turns.`,
  equal to its `max_turns`.
- **The gate reads the data once:** the run gate of `ticket-run.js` reads `.claude/harness.json` in its one runner
  step, and falls back to today's values (`max_parallel` 8, `max_fix_rounds` 2) when it cannot.
- **Every step logs its agent, tier, model and reasoning level** (REQ-T06-18), so `PROGRESS.md` shows which setting
  each call ran on.
- Workers of one wave share the same tools and folder, so their prompt prefix is cached across the wave.
- Agents read only what their brief names, and report in a few lines (the schema of the workflow).
- **A fixed command never costs a model's judgement, and one gate costs one agent.** The workflow API runs no shell
  command without an agent, so every deterministic command (the done check, the ticket and plan checks, the start
  rule, the planner facts, `ticket_tree.py prepare` and `integrate`, the documents check, the timings) goes to the
  `runner`, and **all the commands of one gate go in one runner step**: each between its `HS_STEP=<name>` and
  `HS_EXIT_CODE=<name>:<code>` lines, its verdict its own exit code, never the runner's reading (L-31, L-40). A
  command that needs others to pass first is guarded in the shell (`prepare` runs only when the status, the plan check
  and the start rule passed). The run gate is one runner step instead of a scribe, two runners and an integrator.
- **A document's fixer runs only the fixed command of its failure, never the full checks** (L-174). The scribe or
  doc-writer sent to fix a ticket document (`PLAN.md`, `PROGRESS.md`) is given that command in its prompt
  (`ticket_refs.py sync --ticket <ID>` for a `ticket refs` failure, `checks.py --ticket <ID> --render-plan` for a
  `plan view` one) and runs only it and the document's own check: the verifier runs every check again after the
  round. `guard_git.py` refuses to a scribe, doc-writer, explainer or ticket-writer any run of `checks.py` without
  `--render-plan` or `--page` (`ChecksGuard`); the verifier, the runner and the main session keep it.
- **A runner step that reports nothing is retried and never read as a verdict.** When the runner returns no result,
  an empty output, lines without the marks of the steps the shell ran, or no closing `HS_DONE` line, `runSteps` gives
  the same command line to a new runner, at most three attempts in all (`RUNNER_ATTEMPTS`); refused every time, the
  step is reported as not run, with what the runner did (the gate stops with "The gate's runner answered before its
  command had finished, 3 times"), never as a failed check such as "Plan not approved". A runner that ends without
  its structured result, which makes the workflow's `agent()` throw, counts as silent: it never ends the run.
- **A runner's answer counts only after its command has finished** (L-112). Every batch prints `HS_DONE` last, after
  every step, and an answer whose output lacks it is refused, so a runner that calls StructuredOutput in the same turn
  as its Bash call, before the result is in, cannot be read. The prompt and `runner.md` say to make the Bash call
  alone in its turn and answer only in a later one, and each retry is told why the answer before it was refused.
- **A runner step waits for its command.** Every runner prompt gives its Bash call a timeout of 30 minutes
  (`RUNNER_TIMEOUT_MS`), never in the background, as the runner's own file does, and `.claude/settings.json` gives
  10 minutes (`BASH_DEFAULT_TIMEOUT_MS`) to any call that sets none. Claude Code's own default is 2 minutes: past it, the
  command goes to the background and is stopped with the agent.
- **A gate prints only what it reads.** The run gate runs `ticket_tree.py status --brief` and `prepare --brief`: the
  integrated tasks, the home and the tree, with the number of the ticket's own files (`path_count`) instead of their
  list. Every other caller keeps the full output.
- **What a gate prints must stay small enough for the runner to relay whole.** `plan.py outline` leaves out the fields
  the gate never reads (`brief`, `done_when` and the pinned `interface`, which the brief already holds): a plan of 30
  tasks with long interfaces prints under 4,000 bytes. A runner that cannot relay its output ends without a result.
- **The outline is read in parts cut by size, never by task count.** The gate reads only how many parts the outline
  has (`plan.py outline --parts`, one integer); the run then reads each part (`plan.py outline --part I/N`) in its own
  runner call, all at once, and joins them by task id. A part holds the tasks of the plan, in order, until the next one
  would take it past 8,000 characters (`PART_SIZE_CHARS_MAX` of `PlanCommand`), and a task larger than that is alone in
  its part, so the size of a part never grows with the plan. A part past the count prints `[]`, and fewer parts than
  the outline has are refused.
- **A part counts only when it still reads as the tasks `plan.py` printed** (L-177, L-215). Each part's step declares
  `json: 'tasks'`: `runSteps` refuses an answer whose part does not read as a JSON list, or whose list has a task
  without a string `id`, `title` and `agent`, an integer `wave` of at least 1, a `depends_on` list and its `files` (a
  list, or grouped by folder in an object), and asks the runner again, at most `RUNNER_ATTEMPTS` times, each retry told
  which task lost which field. After the join, a task still without one of them, or no whole number of waves of at
  least 1, stops the run at its gate with the task and the field, never a run that skips its waves. As a runner
  drops a key the same way at each retry, `plan.py outline` prints every task's keys in one order: `id`, `title`,
  `agent`, `wave`, `depends_on`, `files`, then any other key in plan order.
- **The sonnet integrator is called only when `ticket_tree.py integrate` stops** (a conflict to resolve by hand, or any
  other refusal), with what it printed, and for `finish`. A wave that applies cleanly is integrated by the runner.
- The planner has 40 turns: its facts are gathered before it runs (TKT-3), so it reads only the code the ticket
  changes, several files a turn.

**Why:** cost grows with the number of agents and the size of their context; quality matters most at the plan and
the review. In P0 (`docs/tickets/HARNESS-EFFICIENCY-P0.md`, LV-P0-04 and LV-P0-05) the runner took 404 steps and
36.64M tokens, at least 35k a step for one command, and the integrator 302 steps and 47.98M sonnet tokens of which
0.05 % was output: it mostly ran one command that needed no model. In T1.19 the outline printed every task's pinned interface, 33 KB of which 27.7 KB were interfaces, and the runner
ended without a result twice. In T1.44 the outline of 83 tasks was a 28.6 KB line,
and in T7.05 three parts cut by count from 117 tasks were 22.5 KB, 25.9 KB and 29.0 KB: the haiku runners summed the
larger parts up ("[the JSON outline ... as shown in the Bash result]") in place of copying them, and the run stopped
on "The plan outline or the integrated tasks could not be read"; eight parts by count still left one of 14.3 KB, as
tasks differ in size, while cut by size T7.05 gives ten parts of at most 8.0 KB. In T1.17 the gate printed the list of
the ticket's 90 files twice, from `status` and `prepare`, some 40 KB that overflowed the runner. In T1.39 the gate's runner
returned `{"exit_code": 0, "output": []}` and the run stopped on "Plan not approved (no status line)" although the
plan was approved: a relaunch passed the same gate. In T4.14 the runner of an integration set no timeout, although its
file asked for one: the command went to the background after 2 minutes, the runner ended without a result, and both the
integration and the run ended with it. In T5.28 the gate's runner called Bash and StructuredOutput in the same turn,
twice in a row, and answered `{"exit_code": 0, "output": []}` while the command printed many lines: the run stopped on
"The gate's runner returned no output twice", which did not say what had happened. In T7.05 (2026-12-24) the
`DOC-PLAN.md` scribe sent to fix a `ticket refs` failure ran `ticket_refs.py sync`, which fixed it in seconds, then
on its own the whole `checks.py --ticket T7.05`, which tests the whole ticket: it spent 10 minutes 12 s on it, until
its Bash timeout, while the verifier was to run the same checks again after the round. In T9.28 (2026-12-31) the
runner of outline part 1/2 relayed a valid JSON list without the `wave` of task K14: the number of waves became NaN,
no wave ran, and the run went to Verify and Review with no task integrated, the reviewer sending all 29 tasks to one
fixer; the next run (wf_8c75feb7-3ee) lost the same `wave` in the same part, K14 being the one task whose keys came in
another order, `wave` after `depends_on`, and the waves ran once the plan's keys were in one order.

**Check:** the tiers, reasoning levels and turn limits match the catalogue and the agent files, in
`tests/harness/wiring/tiers/test_agent_tiers.py` and `tests/harness/wiring/turns/test_agent_turn_limits.py`; the
workflow constants are read from `.claude/harness.json` with today's fallback, in
`tests/harness/wiring/settings/test_workflow_settings.py`; and each step's record names its agent, tier, model and
reasoning level, in `tests/harness/wiring/steps/test_step_records.py`. The token use per agent is logged in `PROGRESS.md` from the workflow's report. The tests of
`tests/harness/workflows/` pass: the batched steps keep each exit code and skip a guarded step after a failure
(`test_batched_steps.py`), the run gate is one runner step and the integrator is called only on a conflict
(`test_run_gate_and_integration.py`), each run under node with stand-in agents, and the gate's `status` and
`prepare`, as `ticket-run.js` writes them, print under 2,000 bytes for a ticket of 90 files and still give the
integrated tasks, the home and the tree (`gate_output/test_gate_output_size.py`), and the outline of a plan with long interfaces holds only the keys the gate
reads and stays under 4,000 bytes, and the outline of 44 tasks and 300 long paths stays under the runner's 30,000-character limit because `plan.py outline` groups each task's files by folder (`tests/harness/plan/test_plan_outline.py`), which `ticket-run.js` expands again (`tests/harness/workflows/gate_output/test_grouped_outline.py`); the parts of an uneven
plan of 117 tasks each stay under 8,000 characters and join into the whole outline in order, a task larger than that is
alone in its part, and `--parts` prints only their number (`tests/harness/plan/test_plan_outline_parts.py`), and the
gate reads that number and the run reads that many parts, each in its own runner call, stopping before any wave when
the number or a part cannot be read (`tests/harness/workflows/gate_output/test_outline_parts.py`); a part relayed so
that it no longer reads as a JSON list is asked again (`tests/harness/workflows/gate_output/test_garbled_outline_parts.py`),
and so is one whose task lost or bent a field the run reads, the retry told which task and field, a joined outline still
without them stopping the run at its gate before any worker (`tests/harness/workflows/gate_output/test_outline_task_fields.py`),
and every task of the outline prints its keys in one order, whatever their order in the plan
(`tests/harness/plan/test_plan_outline.py`). A runner step that reports nothing is
retried, at most three attempts, and never read as a verdict, one that ends without a result included; an answer
without the closing `HS_DONE` line is refused, each retry is told why, the gate's stop says what the runner did, and
every runner prompt gives its time limit and says to answer only after the Bash result, in both workflows
(`tests/harness/workflows/unreported/test_unreported_runner_steps.py`); every batch prints `HS_DONE` last, after a
skipped step too (`test_batched_steps.py`); a document agent is refused the full `checks.py` by
`guard_git.py`, the command the T7.05 scribe ran included, while its fixed commands, the verifier, the runner and
the main session are not (`tests/harness/checks/guard/test_checks_guard.py`), and the scribe of a failed
`ticket refs` is given `ticket_refs.py sync` and its check, every document fixer being told never to run the full
checks (`tests/harness/workflows/plan_fixes/test_ticket_refs_fixes.py`).
