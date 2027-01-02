🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-06 Progress report every two minutes

# 📌 REQ-T06-06 Progress report every two minutes

**Status:** ✅ specified

## 🗣️ Statement

While agents run, the orchestrator must print a progress report every two minutes, with one line per agent and the machine's CPU and RAM, in colour on a terminal and in plain text in a pipe or in CI.

## 💭 Why

A run is in the background and the person must see it move without opening anything. The project the engine was extracted from relays one fixed report every two minutes (TKT-9 there). [UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md) and [S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md) state what the person sees. The states of the agents and of the run that the report tells apart are those of [REQ-T06-13](../../../03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md).

The person asked on 2026-12-30 that the report also show the free inodes and the free space of the volume that holds the run's temporary folder. On that day, between about 05:08 and 05:13, `/tmp`, a tmpfs of 1,048,576 inodes, ran out of inodes: one pytest run's base temporary folder held 407,750 files, no command could start and a worker agent failed. The report therefore shows that volume beside the machine's CPU and RAM, so the person sees the room left before a run fails.

## ☑️ Acceptance criteria

1. Given a run of four agents, when the clock is set to two minutes in a test, then one report is printed per interval with four agent lines, each with its task, what it is doing, its result so far and its tokens.
2. Given `orchestrator.report-interval-s` is set, when a run starts, then the interval is that value, 120 by default.
3. Given the machine line, when a report is printed, then it shows the agents at once against `orchestrator.max-agents` and the CPU and RAM against their limits ([REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).
4. Given standard output is not a terminal or `NO_COLOR` is set, when a report is printed, then it holds no colour code and no cursor movement ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
5. Given a figure cannot be read, when a report is printed, then it shows `not known` and the report still prints.
6. Given `hscaffold ticket status` runs, when it is asked, then it prints the same report once.
7. Given an agent or a run in a state of [REQ-T06-13](../../../03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) (stopped, deadlocked, silent, capped or failed), when a report is printed, then it is shown as that requirement says, and a run in none of them prints as above.
8. Given the machine line, when a report is printed, then it also shows the free inodes and the free space of the volume that holds the run's temporary folder, each with a warning while it is below 10 percent of that volume's, and `not known` when the system cannot tell ([REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).

## 📊 Measure

Reports per interval: exactly 1. Report time when the report source fails: the report still prints with the failing line marked.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

A test with an injected clock and a stand-in agent runner checks the interval, the number of lines and the plain form, on Windows, macOS and Linux. The report is built by one class that reads only the journal and the machine, so it is tested without agents.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-05 Journal and resume](req-t06-05-journal-and-resume.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-07 Timings, tokens and costs of each run](req-t06-07-timings-tokens-and-costs-of-each-run.md)
