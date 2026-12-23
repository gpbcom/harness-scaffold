🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F5-01 Progress report

# 🖥️ S-F5-01 Progress report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🧭 Purpose

Lets the person see, every two minutes, what each agent does and what it costs, and whether the machine is healthy, without opening anything.

## 📍 Entry points

- Printed every `orchestrator.report-interval-s` seconds during `hscaffold ticket run`.
- `hscaffold ticket status [<refs>]` prints it once ([UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).

## 🖼️ Mock-up

```text
🎫 T1.01 Open and plan a ticket      wave 2 of 3      run 00:14:32      report 7
──────────────────────────────────────────────────────────────────────────────────────────────────
 Task  Agent        Tier      Doing now                          Result so far              Tokens
 K04   test-writer  mid       🔄 writing tests/plan_test.py      3 files handed off          41k
 K05   implementer  mid       🔄 running the tests of K04        2 of 5 passing              63k
 K06   doc-writer   light     ⏳ waiting for K05                 -                            0
 K07   implementer  mid       🧱 capped, 80 of 80 turns          2 files handed off          90k
 K08   implementer  mid       ⚠️ silent for 6 minutes            -                           12k
 K09   implementer  mid       ⛔ deadlocked with K10             -                            8k
 K02   reviewer     strong    ⏳ idle                            not started                  0
──────────────────────────────────────────────────────────────────────────────────────────────────
 Agents 3 of 8   CPU 62% of 85%   RAM 9.1 of 16 GB (limit 80%)   Integrated 4 of 9 tasks
```

## 🏷️ Prompts and fields

| Field | Kind | Default | Rule |
|---|---|---|---|
| Header: ticket, wave, elapsed time, report number | text |  | One line per running ticket |
| Task, agent, tier | text |  | Task ID of the plan, agent kind, the tier of [BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| Doing now | text |  | The agent's last step, cut to the column |
| State | icon and text |  | One of `live`, `stopped` (an open ticket whose run is not live), `deadlocked` (tasks that block each other), `silent` (no row for longer than the silence limit) and `capped` (the turn limit reached). A working agent's time runs from its first row, and its turns are counted against its limit |
| Result so far | text | `-` | Files handed off, tests passing, or the stop reason |
| Tokens | number | `0` | Each API call counted once, `not known` if the tool gives none |
| Machine line | text |  | Agents at once against `orchestrator.max-agents`, CPU and RAM against their limits |

## 🕹️ Actions

None: the screen is output only. `Ctrl+C` stops the run, which the next run resumes ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).

## ♻️ States

- Loading: `Reading the journal...` before the first report.
- Empty: `No agent is running.` when a wave is being integrated.
- Partial: a figure that cannot be read prints `not known`.
- Error: a stopped task prints `STOPPED` with the reason and the command to continue.
- Live: the agent has written a row within its timeout, even during one long tool call.
- Stopped: an open ticket whose run is not live shows `stopped`, also when the person stopped it by hand.
- Deadlocked: tasks that block each other show `deadlocked` and become one fixer.
- Silent: an agent with no row for longer than its limit shows `silent`.
- Capped: an agent that used its turn limit shows `capped`, with its turns against the limit. One agent's failure marks that agent and never the run.
- Done: a final line, `Ticket T1.01: 9 of 9 tasks integrated in 00:41:07`.

## ⌨️ Non-interactive mode

The same report prints without colour at the same interval, one block per report, so that a CI log is readable. `--quiet` prints only the machine line and the stops (Proposed).

## 📟 Narrow terminals and plain output

Under 80 columns the table drops the `Tier` and `Tokens` columns and cuts `Doing now`. With `NO_COLOR` or without a TTY there is no colour code and no cursor movement ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Meaning is never carried by colour alone: a stopped task prints `STOPPED`, a waiting one `waiting`. Symbols come with their text. A screen reader gets one line per agent in a fixed order.

## 🔗 Shown in

- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [📝 UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [S-F5-02 Plan view](s-f5-02-plan-view.md)
