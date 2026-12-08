🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P5: Orchestrator and tickets

# 🛣️ P5: Orchestrator and tickets

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

> [!NOTE]
> P5 builds the orchestrator of [D13](../../../06-decisions/technical/d13-engine-orchestrator.md) and the ticket method on it: the engine plans a ticket as a task graph, runs it in waves through any AI coding tool's headless mode, verifies, reviews and commits it once. It also generates a project's specifications from the interview record of P2 ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)).
> It leaves the board and the release to P6, project adoption to P7 and the QA fleet to P8. Cost limits wait for [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

## <a id="goal"></a>🎯 Goal

At the end of P5, a [developer](../../../01-users/personas/u02-developer.md) can open a ticket of the roadmap, read the plan
an agent wrote, approve it, and watch the engine run it in parallel with Claude Code, Codex, Gemini CLI or Cursor. When
the run is done and the code is reviewed by a person, one commit and its pull request are made. A
[team lead](../../../01-users/personas/u01-team-lead.md) can run a group of tickets at once, and a
[product owner](../../../01-users/personas/u05-product-owner.md) approves the plans before anything is built, and can have the specifications of a project generated from the confirmed `INTERVIEW.md` ([UC-F4-04](../../../02-functional/f04-specifications/README.md), [F11](../../../02-functional/f11-requirements-interview/README.md)).

The method generalises SimpleERP's ticket rules (TKT) to any AI coding tool, with the engine orchestrating
([D13](../../../06-decisions/technical/d13-engine-orchestrator.md)) instead of a Claude Code workflow script:

- **A ticket states nothing the specifications and the roadmap do not state**, and an unknown is the most
  conservative option recorded as an assumption ([BR-F5-06](../../../02-functional/f05-tickets/README.md)).
- **Nothing is built before a person approves the plan** ([BR-F5-01](../../../02-functional/f05-tickets/README.md)).
  `TICKET.md` and `PLAN.md` are files of the ticket's folder, the plan being a task graph with, per task, its id,
  title, agent kind, dependencies, files, brief, done-when and interface.
- **Tests come first, and a file is owned by one task per wave**
  ([BR-F5-02](../../../02-functional/f05-tickets/README.md), [BR-F5-03](../../../02-functional/f05-tickets/README.md)).
- **Workers run in their own worktrees and hand off uncommitted patches**, which the engine integrates. No agent
  commits, merges, resets or pushes ([BR-F5-04](../../../02-functional/f05-tickets/README.md), [T8](../../../03-technical/t08-credentials-and-safety/README.md)).
- **Done is the language packs' checks passing** on the ticket's own changes merged onto the base branch, then a
  review whose findings are blocking or follow-up. Only blocking ones are fixed, and a re-run only confirms the fixes.
- **A person reviews the code before the push**, and the next run makes one commit with only the ticket's files and
  opens its pull request ([BR-F5-05](../../../02-functional/f05-tickets/README.md), [BR-F5-07](../../../02-functional/f05-tickets/README.md)).
- **Several tickets run at once under the start rule**: every prerequisite done, no open ticket on the same areas or
  files, the machine never saturated ([BR-F5-08](../../../02-functional/f05-tickets/README.md), [BR-F5-09](../../../02-functional/f05-tickets/README.md)).
- **Each agent kind runs on its tier**: the planner and the reviewer on the strongest model, workers on a mid tier and
  mechanical work on the lightest, mapped by each tool's adapter ([BR-F5-10](../../../02-functional/f05-tickets/README.md)).
- **Specifications generated from the interview record.** Writer and reviewer agents, started by the orchestrator, create the pages of the project through `hscaffold spec new`, each answer a decision and each open topic a question, from the confirmed `INTERVIEW.md` only ([UC-F4-04](../../../02-functional/f04-specifications/README.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/README.md), [D30](../../../06-decisions/product/d30-requirements-interview-skill.md)).
- **A report every two minutes**, one line per agent with CPU and RAM, and the timings, tokens and costs of every run
  ([REQ-T06-06](../../../03-technical/t06-orchestrator/README.md), [REQ-T06-07](../../../03-technical/t06-orchestrator/README.md)).

## <a id="scope"></a>🧺 Scope

**Capabilities**

- [F5 Tickets](../../../02-functional/f05-tickets/README.md)
- [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md)
- [F4 Specifications](../../../02-functional/f04-specifications/README.md) for UC-F4-04 and [F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md) for its record, with the decision [D30](../../../06-decisions/product/d30-requirements-interview-skill.md)

**Requirements and use cases touched**

| Item | What P5 builds | Closed in |
| --- | --- | --- |
| REQ-T06-01 ([T6](../../../03-technical/t06-orchestrator/README.md)) | The task graph run in waves, with file ownership | P5 |
| REQ-T06-02 ([T6](../../../03-technical/t06-orchestrator/README.md)) | Agents started through the AI coding tool adapter's headless mode | P5 |
| REQ-T06-03 ([T6](../../../03-technical/t06-orchestrator/README.md)) | Fixed commands run by the engine, their exit code deciding | P5 |
| REQ-T06-04 ([T6](../../../03-technical/t06-orchestrator/README.md)) | Worktrees and hand-offs | P5 |
| REQ-T06-05 ([T6](../../../03-technical/t06-orchestrator/README.md)) | The journal and the resume of a stopped run | P5 |
| REQ-T06-06 ([T6](../../../03-technical/t06-orchestrator/README.md)) | The progress report every two minutes | P5 |
| REQ-T06-07 ([T6](../../../03-technical/t06-orchestrator/README.md)) | Timings, tokens and costs of each run | P5 |
| REQ-T06-08 ([T6](../../../03-technical/t06-orchestrator/README.md)) | Limits on agents, CPU and memory | P5 |
| I-T06-01 ([T6](../../../03-technical/t06-orchestrator/README.md)) | The agent run contract | P5 |
| REQ-T05-07 ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)) | A tool without headless runs is degraded and reported (Cursor: [Q9](../../../07-questions/q9-cursor-headless-runs.md)) | P5 |
| REQ-T08-04 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | Agents never merge, push to a long-lived branch, release or approve | P5 |
| UC-F5-01 to UC-F5-03 ([F5](../../../02-functional/f05-tickets/README.md)) | Open a ticket, plan it, approve the plan | P5 |
| UC-F5-04 to UC-F5-06 ([F5](../../../02-functional/f05-tickets/README.md)) | Run, verify and review a ticket | P5 |
| UC-F5-07 and UC-F5-08 ([F5](../../../02-functional/f05-tickets/README.md)) | Review the code and approve the push, finish with one commit and its pull request | P5 |
| UC-F5-09 to UC-F5-11 ([F5](../../../02-functional/f05-tickets/README.md)) | Group runs, progress and resume | P5 |
| FL-F5-01 to FL-F5-03 ([F5](../../../02-functional/f05-tickets/README.md)) | Plan a ticket, run a ticket, run a group | P5 |
| BR-F5-01 to BR-F5-10 ([F5](../../../02-functional/f05-tickets/README.md)) | Each business rule, enforced by the engine and checked by a test | P5 |
| E-F5-01 to E-F5-04 ([F5](../../../02-functional/f05-tickets/README.md)) | Ticket, plan and task, run journal, hand-off | P5 |
| S-F5-01 and S-F5-02 ([F5](../../../02-functional/f05-tickets/README.md)) | The progress report and the plan view in the terminal | P5 |
| UC-F4-04 ([F4](../../../02-functional/f04-specifications/README.md)) | Generate the specifications from the confirmed interview record, with the Proposed command `hscaffold spec generate --from INTERVIEW.md`, through `hscaffold spec new` and `hscaffold spec check` of P3 | P5 (T5.13) |
| FL-F11-01 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | From the interview to the specifications | P5 (T5.13) |
| BR-F11-06 ([F11](../../../02-functional/f11-requirements-interview/README.md)) | The interview record is the only input of the generated specifications | P5 (T5.13) |

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E5.1 | Orchestrator | The engine that runs a task graph in waves through an AI coding tool, in worktrees, with a journal and a report | `src/hscaffold/orchestrator/`, `src/hscaffold/adapters/ai/`, `tests/orchestrator/`, `tests/contracts/` | 6: T5.01 to T5.05, T5.14 | Graph and waves, the agent run contract per tool, worktrees and hand-offs, the journal, the progress report |
| E5.2 | Tickets | The ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency | `src/hscaffold/modules/tickets/`, `src/hscaffold/modules/rules/`, `src/hscaffold/commands/`, `tests/modules/tickets/`, `docs/` | 7: T5.06 to T5.12 | One agent per ticket step once the orchestrator exists, the documents templates beside the code |
| E5.3 | Specifications from the interview | The specifications of a project generated from `INTERVIEW.md` by writer and reviewer agents, through the page creation and the checks of P3 ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)) | `src/hscaffold/modules/specs/`, `src/hscaffold/orchestrator/`, `src/hscaffold/commands/`, `tests/specs/` | 1: T5.13 | The writer agents by kind of page, the reviewer, the generation command and its tests |

**Total: 3 epics, 14 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

Sprints are ordering groups with no fixed length or dates: a ticket starts as soon as the start rule and the machine allow, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Sprints
are numbered across the whole roadmap, so P5 holds S14 to S16.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [S14](#s14) | T5.01 Task graph and waves · T5.02 Agent runs through each AI coding tool's headless mode · T5.03 Worktrees and hand-offs · T5.04 Run journal and resume | The engine runs a graph | A sample graph runs in waves with a real tool, in worktrees, and resumes after a kill |
| [S15](#s15) | T5.05 Progress report every two minutes · T5.06 Open and plan a ticket · T5.07 Run and integrate a ticket · T5.08 Done check from the language packs · T5.14 One credit check shared by every session | A ticket from planning to a passing done check, with no provider overloaded | `hscaffold ticket plan` and `run` on a sample ticket, with the report on screen |
| [S16](#s16) | T5.09 Review and the person's push approval · T5.10 Finish: one commit and its pull request · T5.11 Groups of tickets and the start rule · T5.12 Timings, tokens and the efficiency report · T5.13 Specifications generated from `INTERVIEW.md` by writer and reviewer agents | The whole method, for one ticket and for a group, and the specifications from the interview | The [demo](#demo) of this page |

**Total: 14 tickets** (S14 4, S15 5, S16 5).

### <a id="s14"></a>S14: the engine runs a graph

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T5.01 Task graph and waves | The task graph model (`id`, `title`, `agent`, `depends-on`, `files`, `brief`, `done-when`, `interface`, [E-F5-02](../../../02-functional/f05-tickets/README.md)), its validation, and its split into waves. A file owned by one task per wave ([BR-F5-03](../../../02-functional/f05-tickets/README.md)). Tests of a wave 1 task before the code they test ([BR-F5-02](../../../02-functional/f05-tickets/README.md)). Fixed commands run by the engine, their exit code deciding ([REQ-T06-03](../../../03-technical/t06-orchestrator/README.md)) | `src/hscaffold/orchestrator/`, `tests/orchestrator/` | A graph with a cycle, a missing dependency or one file owned by two tasks of a wave is refused with the task ids named. A valid graph yields waves in dependency order. A fixed command that exits non-zero fails its task. Tests pass on three systems |
| T5.02 Agent runs through each AI coding tool's headless mode | The agent run contract ([I-T06-01](../../../03-technical/t06-orchestrator/README.md), [REQ-T06-02](../../../03-technical/t06-orchestrator/README.md)) implemented through each AI coding tool adapter: the command line for Claude Code (`claude -p`), Codex (`codex exec`) and Gemini CLI (`gemini -p`), the tier of the agent kind mapped to the tool's model, the tool limits, the expected output read back. Cursor / Grok Build runs agents through its command-line agent (`grok -p`) when it is installed, its configuration being full either way, and the absence of the agent is reported ([Q9](../../../07-questions/q9-cursor-headless-runs.md), [REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/README.md), Proposed until answered) | `src/hscaffold/orchestrator/`, `src/hscaffold/adapters/ai/{claude_code,codex,gemini,cursor}/`, `tests/contracts/` | A contract suite run against a stand-in executable per tool checks the command line, the model of each tier, the tool limits and the output read. A tool that is not installed gives a reported error, not a crash. A run with the real Claude Code, when installed, answers a fixed prompt, kept out of the default CI (Proposed) |
| T5.03 Worktrees and hand-offs | A worktree per worker beside the main checkout, never under `/tmp` ([REQ-T06-04](../../../03-technical/t06-orchestrator/README.md)). A worker's result is an uncommitted patch, the hand-off ([E-F5-04](../../../02-functional/f05-tickets/README.md), [BR-F5-04](../../../02-functional/f05-tickets/README.md)). The engine integrates the patches of a wave in order and reports a conflict to the owner of the file. No agent may commit, merge, rebase, reset or push, enforced by the engine and not by a prompt ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)). Worktrees are removed even after a failure | `src/hscaffold/orchestrator/`, `tests/orchestrator/` | On a sample repository, two workers hand off patches that integrate in order. A hand-off that touches a file the task does not own is refused. After a run that fails, no worktree is left and `git worktree list` shows only the main one. Paths with spaces work on Windows |
| T5.04 Run journal and resume | The journal of a run ([E-F5-03](../../../02-functional/f05-tickets/README.md), [REQ-T06-05](../../../03-technical/t06-orchestrator/README.md)): each task's state, its timings and its hand-off, written as the run goes. A run started again skips the tasks the journal lists as integrated and starts from the first wave with work left ([UC-F5-11](../../../02-functional/f05-tickets/README.md)). A change to an approved plan needs the person's approval again | `src/hscaffold/orchestrator/`, `tests/orchestrator/` | A run killed in wave 2 and started again does not redo wave 1 and ends with the same result as an uninterrupted run. Running the same command twice on a finished run does nothing twice. A changed plan is refused until approved again |

### <a id="s15"></a>S15: a ticket up to its done check

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T5.05 Progress report every two minutes | The report of [S-F5-01](../../../02-functional/f05-tickets/README.md) ([REQ-T06-06](../../../03-technical/t06-orchestrator/README.md)): every two minutes, one line per agent with its task, what it is doing, its result so far, and the CPU and RAM of the machine, with the terminal kit's colours and a plain form for CI and pipes ([T9](../../../03-technical/t09-terminal-experience/README.md)). Limits on the agents at once, on CPU and on memory, so that the machine is never saturated ([REQ-T06-08](../../../03-technical/t06-orchestrator/README.md), [BR-F5-09](../../../02-functional/f05-tickets/README.md)), a default of eight agents at once as in SimpleERP (Proposed) | `src/hscaffold/orchestrator/`, `src/hscaffold/terminal/`, `tests/orchestrator/` | With a clock set to two minutes in the test, a run of four agents prints one report per interval with four lines. When the memory in use passes the limit, no new agent starts until it drops. The plain form has no colour codes. Tests pass on three systems |
| T5.06 Open and plan a ticket | `hscaffold ticket open <ID>` writes `TICKET.md` from its template, from the roadmap and the specifications only, each item linked by its ID, and checks it ([UC-F5-01](../../../02-functional/f05-tickets/README.md), [BR-F5-06](../../../02-functional/f05-tickets/README.md)). `hscaffold ticket plan <ID>` has the planner agent write `PLAN.md`, a task graph in its json block rendered as a page, then stops until the person writes the approval in it ([UC-F5-02](../../../02-functional/f05-tickets/README.md), [UC-F5-03](../../../02-functional/f05-tickets/README.md), [BR-F5-01](../../../02-functional/f05-tickets/README.md)). The plan view of [S-F5-02](../../../02-functional/f05-tickets/README.md). A question the specifications do not answer becomes the most conservative option, recorded as an assumption in the ticket's progress file | `src/hscaffold/modules/tickets/`, `src/hscaffold/commands/`, `tests/modules/tickets/` | On a sample project, `ticket open` refuses a ticket that cites an item the specifications do not hold. `ticket plan` writes a plan that T5.01 validates and then stops. `ticket run` on a plan not approved exits non-zero and builds nothing |
| T5.07 Run and integrate a ticket | `hscaffold ticket run <ID>` ([UC-F5-04](../../../02-functional/f05-tickets/README.md), [FL-F5-02](../../../02-functional/f05-tickets/README.md)): the approved plan run wave by wave through T5.01 to T5.04, tests first, each worker in its worktree on the tier of its agent kind, the patches integrated. The ticket's own files only | `src/hscaffold/modules/tickets/`, `tests/modules/tickets/` | A sample ticket with a three-wave plan runs end to end with a stand-in AI tool and ends with its files in the working tree, uncommitted. A second run does nothing twice (T5.04) |
| T5.08 Done check from the language packs | The done check ([UC-F5-05](../../../02-functional/f05-tickets/README.md)): the checks that the language packs of the project declare ([T2](../../../03-technical/t02-language-packs/README.md)), run by the engine on the ticket's own changes merged onto the base branch, each one's output kept as evidence in the ticket's folder, the first failures reported precisely | `src/hscaffold/modules/tickets/`, `src/hscaffold/packs/python/`, `src/hscaffold/packs/typescript/`, `tests/modules/tickets/` | On a Python project and a TypeScript project, the check runs the pack's linter, type check and tests and passes. A planted lint error fails it with the file and line. The evidence files exist. The check runs on three systems |
| T5.14 One credit check shared by every session | One credit check per provider, shared by every session and every run of the machine, so that agents do not meet HTTP 429 answers ([REQ-T06-09](../../../03-technical/t06-orchestrator/README.md), [D41](../../../06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), answering [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)): an agent starts only when its share of the provider's budget of requests and tokens per minute is free (`orchestrator.credit`, Proposed), a rate-limit answer met by one agent holds every session's new agents for the delay the provider gives, a running agent is never stopped, and the report shows an agent waiting for credit and why ([S-F5-01](../../../02-functional/f05-tickets/README.md)) | `src/hscaffold/orchestrator/`, `tests/orchestrator/` | Against a stand-in provider that answers 429 above a set rate, two stand-in runs share the budget and no agent fails; a 429 met by one run holds the other's next agent for the given delay; the lock is released after a killed holder. Tests pass on three systems |

### <a id="s16"></a>S16: review, push, groups, efficiency and specifications from the interview

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T5.09 Review and the person's push approval | The reviewer agent reads the whole diff against `TICKET.md`, the specifications and the rules, and returns approve or changes ([UC-F5-06](../../../02-functional/f05-tickets/README.md)). Findings are blocking or follow-up. Only blocking ones are fixed, the first round is the one full review and later rounds only confirm the fixes. The run that completes a ticket commits and pushes nothing: it writes that it awaits the person's code review, and the person approves the push in the plan ([UC-F5-07](../../../02-functional/f05-tickets/README.md), [BR-F5-07](../../../02-functional/f05-tickets/README.md)) | `src/hscaffold/modules/tickets/`, `tests/modules/tickets/` | A stand-in reviewer that returns one blocking and one follow-up finding gets one fix round, then is confirmed. A ticket that is complete stays uncommitted and `git log` shows no new commit until the approval is written |
| T5.10 Finish: one commit and its pull request | After the approval, `hscaffold ticket run <ID>` again makes one commit with only the ticket's files and opens its pull request through the Git host adapter with the automerge label where the host has it ([UC-F5-08](../../../02-functional/f05-tickets/README.md), [BR-F5-05](../../../02-functional/f05-tickets/README.md), [T3](../../../03-technical/t03-git-host-adapters/README.md)). The pull request is never merged by an agent. Pushing a branch with its pull request as a standalone command is P6 (T6.04) | `src/hscaffold/modules/tickets/`, `tests/modules/tickets/` | On a sample repository and a stand-in host, the run makes one commit whose files are exactly the ticket's, and calls the adapter once to open the pull request. A file outside the ticket's list is not committed. Running it again changes nothing |
| T5.11 Groups of tickets and the start rule | `hscaffold ticket plan` and `run` with a group: a ticket, an epic or a phase, or several ([UC-F5-09](../../../02-functional/f05-tickets/README.md), [FL-F5-03](../../../02-functional/f05-tickets/README.md)). The group is planned at once and approved once. The start rule starts a ticket when each prerequisite is done and no open ticket or live run is on the same areas or files ([BR-F5-08](../../../02-functional/f05-tickets/README.md)). Done tickets are left out. The ticket graph of the roadmap is read from the roadmap's files | `src/hscaffold/modules/tickets/`, `tests/modules/tickets/` | On a sample roadmap, a group of five tickets with two on the same file never has both running. A ticket whose prerequisite is not done is held. A done ticket is skipped |
| T5.12 Timings, tokens and the efficiency report | Per run, the elapsed time and the tokens of each agent kind and model, each API call counted once, written to the ticket's progress file ([REQ-T06-07](../../../03-technical/t06-orchestrator/README.md)). When a phase is done, the efficiency report: where time and tokens went, the rework, the harness gaps, the person's load and a ranked list of levers, from the facts the engine collected. The cost limits of [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) are not built until answered: a per-run and per-ticket limit in `harness.yaml`, off by default (Proposed) | `src/hscaffold/modules/tickets/`, `src/hscaffold/modules/rules/`, `tests/modules/rules/` | On a recorded run, the timings and tokens match the recorded values and no call is counted twice. The report for a sample phase is written, and a check that every figure comes from collected facts passes |
| T5.13 Specifications generated from `INTERVIEW.md` by writer and reviewer agents | `hscaffold spec generate --from INTERVIEW.md` (Proposed name) starts, through the orchestrator, spec-writer agents that create the pages of the project with `hscaffold spec new` (decisions, open questions, personas, capabilities, use cases, rules, entities, requirements and non-functional topics), each stating only what the record states, then spec-reviewer agents, until `hscaffold spec check` prints nothing ([UC-F4-04](../../../02-functional/f04-specifications/README.md), [FL-F11-01](../../../02-functional/f11-requirements-interview/README.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/README.md), [BR-F4-04](../../../02-functional/f04-specifications/README.md), [E-F11-01](../../../02-functional/f11-requirements-interview/README.md)). It runs only on a record the person confirmed ([UC-F11-05](../../../02-functional/f11-requirements-interview/README.md)). A topic revisited rewrites only its new or changed answers (Proposed). The agents hand off through the worktrees of T5.03 and never commit | `src/hscaffold/modules/specs/`, `src/hscaffold/orchestrator/`, `src/hscaffold/commands/`, `tests/specs/` | On a sample `INTERVIEW.md` with a stand-in AI tool, each answer becomes a decision page and each open topic a question page, with the next free IDs, and `hscaffold spec check` exits zero. A record not confirmed makes the command exit non-zero and generate nothing. A page with a statement the record does not hold is refused by the reviewer stand-in. A second run changes nothing |

## <a id="demo"></a>🎤 Demo

At the end of S16, a [developer](../../../01-users/personas/u02-developer.md) shows, on a sample project with a Python pack:

1. **A ticket.** `hscaffold ticket open T1.01` writes `TICKET.md` from the roadmap and the specifications.
2. **A plan, and a stop.** `hscaffold ticket plan T1.01` writes `PLAN.md` and its task graph, shown with the plan view. `hscaffold ticket run T1.01` refuses to start: the plan is not approved.
3. **The approval.** The product owner writes the approval in `PLAN.md`. `hscaffold ticket run T1.01` runs the waves with Claude Code. Every two minutes the report lists each agent with its CPU and RAM.
4. **The same with another tool.** The same ticket, with `ai: codex` in `harness.yaml`, runs the same graph.
5. **A kill and a resume.** `Ctrl+C` in wave 2, then `hscaffold ticket run T1.01` again: wave 1 is not redone.
6. **Done, review and stop.** The done check passes, the reviewer approves, and `git log` shows no new commit: the run waits for the code review.
7. **One commit.** The developer approves the push. `hscaffold ticket run T1.01` makes one commit with the ticket's files and opens its pull request through the host adapter.
8. **A group.** `hscaffold ticket plan E1.1` then `hscaffold ticket run E1.1` runs the epic's tickets as the start rule allows.
9. **Efficiency.** The progress file shows the timings and tokens, and the efficiency report of the phase is written.
10. **Specifications from an interview.** On an empty project with a confirmed `INTERVIEW.md` from P2, `hscaffold spec generate --from INTERVIEW.md` (Proposed name) has the agents create the pages, and `hscaffold spec check` prints nothing.

## <a id="exit"></a>🚪 Exit criteria

**Orchestrator**

- [ ] A task graph is validated, split into waves, and run through Claude Code and Codex headless modes, Gemini CLI and Cursor as far as their adapters allow ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)), their lack reported.
- [ ] Workers run in their own worktrees and hand off uncommitted patches. No worktree is left after a run, even a failed one.
- [ ] A stopped run resumes with no task redone.
- [ ] A report is printed every two minutes, one line per agent with CPU and RAM, and the machine is never saturated.
- [ ] No agent can commit, merge, push to a long-lived branch, release or approve ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)).

**Tickets**

- [ ] Nothing is built before the person approves the plan, and the plan cannot change unapproved.
- [ ] The done check runs the checks of each language pack on the ticket's own changes and keeps their evidence.
- [ ] A reviewed ticket makes one commit with only its own files and one pull request, after the person's approval and not before.
- [ ] A group of tickets runs under the start rule with no two tickets on one file.
- [ ] Timings and tokens are recorded once per call, and the efficiency report of a phase is written from collected facts.

**Specifications from the interview**

- [ ] The specifications are generated only from a confirmed `INTERVIEW.md` (BR-F11-06), each answer a decision page and each open topic a question page.
- [ ] Every generated page has its next free ID and states only what the record states, and `hscaffold spec check` prints nothing on the result.
- [ ] A second run on the same record changes nothing.

**Quality**

- [ ] The convention tests, type check and tests pass on Windows, macOS and Linux.
- [ ] Each of BR-F5-01 to BR-F5-10 has a test that fails without its enforcement.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** [P1](02-p1-managed-files-and-ai-tools.md) (the AI coding tool adapters and their scopes),
[P2](03-p2-language-packs-and-init.md) (the language packs whose checks make the done check, and the interview record `INTERVIEW.md` that T5.13 generates from),
[P3](04-p3-rules-and-specifications.md) (the rules, the hooks and the specifications that tickets cite, and for T5.13 the templates, `hscaffold spec new` and `hscaffold spec check`) and
[P4](05-p4-git-hosts-project-management-and-credentials.md) (the Git host adapters, the credential store and the calls
reserved to a person).

**Decisions and questions:** [D13](../../../06-decisions/technical/d13-engine-orchestrator.md), [D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md), [D9](../../../06-decisions/product/d9-modules-of-the-first-release.md), [D30](../../../06-decisions/product/d30-requirements-interview-skill.md) ([Q6](../../../07-questions/q6-specification-interview-module.md) answered by it), [D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (the copy of SimpleERP's harness that builds this repository until the engine can run its tickets), [Q9](../../../07-questions/q9-cursor-headless-runs.md), [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

**What P5 hands to the next phases**

| Phase | Takes from P5 |
| --- | --- |
| P6 Board, GitFlow and release | The ticket states, to move the cards, and the pull request of T5.10 |
| P7 Project adoption | The orchestrator, to run the agent that infers code conventions ([T6](../../../03-technical/t06-orchestrator/README.md)) |
| P8 QA persona fleet | The orchestrator, to run the personas |
| P10 SimpleERP on Harness-Scaffold | A ticket run end to end on the engine |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The tools' headless modes differ and change | A run behaves differently per tool, or breaks on an update | One run contract with a stand-in executable per tool in CI, and a degradation reported when a tool lacks a feature ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/README.md)) |
| Cursor has no stable headless mode | No orchestration with Cursor | [Q9](../../../07-questions/q9-cursor-headless-runs.md): its command-line agent when installed, configured fully either way, the missing agent reported |
| Parallel agents spend too much | A run costs more than expected | The limits on agents at once, and the cost limits of [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) once answered |
| Parallel agents saturate the machine | The laptop freezes and checks fail on load | The start rule and the CPU and memory limits ([BR-F5-09](../../../02-functional/f05-tickets/README.md)) |
| Windows paths and processes | Worktrees, kills and subprocesses differ | Every ticket of the phase is tested on the three systems in CI |
| An agent acts beyond its role | A merge or a push that only a person may make | The engine, not the prompt, refuses those calls ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)) |
| A plan changed after approval | Unapproved work is built | The journal holds the approved plan, and a change needs a new approval |
| A generated page states what the record does not | The specifications hold an invented fact | The writers cite the answer each statement comes from, the reviewer refuses a statement with none, and `hscaffold spec check` runs until it prints nothing ([BR-F4-04](../../../02-functional/f04-specifications/README.md)) |
| The generation runs on an unconfirmed or changed record | Pages drift from the interview | It refuses a record the person has not confirmed, and a revisited topic rewrites only what changed (Proposed) |
| The generation spends too much on a long record | A run costs more than expected | One writer per kind of page under the limits on agents at once, and the cost limits of [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) once answered |

---

⬅️ [P4: Git hosts, project management and credentials](05-p4-git-hosts-project-management-and-credentials.md) · ⬆️ [Up](README.md) · ➡️ [P6: Board, GitFlow and release](07-p6-board-gitflow-and-release.md)
