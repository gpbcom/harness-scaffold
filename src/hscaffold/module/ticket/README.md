<p align="center">
  <h1 align="center">🎫 <code>ticket/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The tickets module</b> turns a roadmap row into a <b>ticket page</b>, turns that page into a <b>task graph</b> that
  a person approves, and refuses to build anything before that approval. It is what keeps an AI coding agent from
  starting work that the specifications do not state.
</p>

> [!NOTE]
> **Status:** built by T5.06 for opening a ticket (`TicketOpening`), planning it (`TicketPlanning`) and the approval
> gate (`PlanApprovalGate`). The gate checks the approval and records it, then says that running a plan is not built
> yet: nothing is built by this module. What comes next, in later tickets of phase P5: the run of the tasks, the done
> check, the review, the finish of the branch, the groups of tickets, the claim of a ticket and the questions a plan
> raises.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [⚙️ Configuration](#️-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the `ticket` module of the `hscaffold` package, the engine of Harness-Scaffold. It holds the flows
behind the ticket commands: opening a ticket, planning it and gating its approval. Its shared base is
[`TicketFlow`](flow.py), which gives every flow the project root, its `harness.yaml` and its paths. The exceptions of the
module are in [`exception/ticket_errors.py`](exception/ticket_errors.py), and the module is one of the modules the
`command/` layer calls. The layout is set by the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md), and the module is specified in
[F5, tickets](../../../../docs/specs/02-functional/f05-tickets/README.md).

It is used by the person who starts a ticket, and by the agents that the flows ask for a structured answer: the
ticket-writer and the planner. It reads the roadmap, the specification pages and the configuration, and writes the
files of one ticket folder, `docs/tickets/<ID>/`.

| Delivers | Specification |
| --- | --- |
| Open a ticket from its roadmap row, and write its page | [UC-F5-01](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) |
| Plan a ticket as a task graph, for the person to approve | [UC-F5-02](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) |
| Approve a plan before anything is built | [UC-F5-03](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) |
| Nothing is built before a person approves the plan | [BR-F5-01](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md) |
| A ticket states nothing the specifications and the roadmap do not state | [BR-F5-06](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md) |
| The plan view that the person reads | [S-F5-02](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) |

## 💼 Business logic

- **A ticket is opened from the roadmap, never from memory.** The row of the roadmap gives the title, what the ticket delivers, where
  its work lives, its done check and the items it cites. A ticket whose row does not exist is refused
  ([UC-F5-01](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)).
- **A ticket states only what the specifications state.** Every ID the row cites must have a page in `docs/specs/`, and
  the page of the ticket links each of them. A row that cites nothing needs a specification section that the draft
  links, or the ticket is refused ([BR-F5-06](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
- **A page that fails its check is never accepted.** A ticket page without its sections, or with a link that leads
  nowhere, is kept as a rejected copy, and the command stops.
- **A plan is a graph the person can read.** Each task names its agent, the files it owns, the tasks it waits for and
  the done check. Two tasks of one wave never own one file: when they share one, the later task waits for the earlier
  one, so the wave is safe to run in parallel
  ([UC-F5-02](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)).
- **Nothing is written to a plan before its graph is valid.** A planner answer that is refused is sent back once with
  the reason, and a second refusal stops the command with no file written.
- **Nothing is built before a person approves the plan** ([BR-F5-01](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).
  Only the person writes the approval on the first line of `PLAN.md`. The gate records the approval in `PROGRESS.md`
  once with a fingerprint of the task graph, and voids it when the plan changed after its view was written or after its
  approval
  ([UC-F5-03](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)).
- **An approved plan is never replaced.** Planning an approved ticket is refused, and the gate compares the
  fingerprint recorded with the approval at each check, so an edit made after the approval voids it.
- **The person sees what other tickets hold.** The plan view names the other open tickets whose plans list the same
  files, and the assumptions the planner made, so that a clash is seen before the approval.

## ⚙️ How it works

The two flows share one shape: read the ID, load `harness.yaml`, read the roadmap row, check what is on disk, ask an
agent for a structured answer, validate it, and write the files only when everything passes.

```mermaid
flowchart TD
    subgraph Open["hscaffold ticket open (TicketOpening)"]
        O1[Check the ID and harness.yaml] --> O2[Read the roadmap row]
        O2 --> O3{A sound TICKET.md already there?}
        O3 -- yes --> O9[Print the path and the next command]
        O3 -- no --> O4[Find the cited items in docs/specs]
        O4 --> O5[Ask the ticket-writer for a draft]
        O5 --> O6[Render TICKET.md from the template]
        O6 --> O7{Check of the page}
        O7 -- fails --> O8[TICKET.md.rejected, then stop]
        O7 -- passes --> O10[Write TICKET.md and PROGRESS.md]
        O10 --> O9
    end
    subgraph Plan["hscaffold ticket plan (TicketPlanning)"]
        P1[Check the ID, harness.yaml and TICKET.md] --> P2{PLAN.md already there?}
        P2 -- approved --> P8[Refuse: approved plans are never replaced]
        P2 -- awaiting --> P9[Show the plan view]
        P2 -- no --> P3[Write the planner facts]
        P3 --> P4[Ask the planner, one retry on a refused answer]
        P4 --> P5[Arrange the waves, add the shared-file dependencies]
        P5 --> P6[Write PLAN.md and PROGRESS.md]
        P6 --> P9
    end
    subgraph Gate["approval gate (PlanApprovalGate)"]
        G1{PLAN.md approved?} -- no --> G2[Refuse: not approved]
        G1 -- yes --> G3{Plan current?}
        G3 -- no --> G4[Void the approval, refuse: stale]
        G3 -- yes --> G5[Record the approval once, then answer says nothing is built]
    end
```

### Opening a ticket

1. **The ID and the configuration.** [`TicketFlow`](flow.py) checks that the ID is `T<phase>.<nn>` and loads
   [`harness.yaml`](../../core/config/file.py). A module switched off is refused.
2. **The roadmap row.** [`Roadmap`](opening/roadmap/roadmap.py) reads the phase pages, their tables and the ticket graph,
   and returns the row of the ticket with its prerequisites.
3. **A page already sound.** If `TICKET.md` exists and passes [`TicketCheck`](opening/check/check.py), the command only
   prints its path.
4. **The cited items.** [`SpecItemIndex`](opening/check/index.py) reads the specification tree once and maps each ID to
   its page. The IDs of the row's `delivers` and `done_when` must each have a page.
5. **The ticket-writer.** [`TicketAgent`](agent/agent.py) fills the prompt
   ([`ticket-writer.md`](opening/template/ticket-writer.md)) and runs the agent. The answer becomes a `TicketDraft`, with
   its criteria written as bullets.
6. **The page.** [`TicketTemplate`](opening/template/template.py) fills [`ticket.md`](opening/template/ticket.md) through
   [`TemplateRenderer.fill`](../../engine/managed/file/template/template.py), which replaces each `{{name}}` in one pass.
7. **The check.** `TicketCheck` gives the problems of the text: a missing section, a link that leads nowhere. A failing
   page is written to `TICKET.md.rejected` and the command stops.
8. **The write.** A sound page replaces `TICKET.md` through a temporary file, so the page is never half written. The
   previous page, if any, is kept as `TICKET.md.rejected`. [`TicketProgressFile`](progress/progress.py) then creates
   `PROGRESS.md` and records the assumptions of the draft.

### Planning a ticket

1. **The page.** A ticket with no `TICKET.md` is opened first. The page is checked again, so a planner never sees a page
   that fails.
2. **A plan already there.** An approved `PLAN.md` is refused. An awaiting one is only shown.
3. **The facts.** [`PlannerFacts`](plan/fact/fact.py) writes the facts file the planner reads: the open tickets, the
   files that several open tickets hold, the folders of the row's `where`, the interfaces that a plan pins, and the
   prerequisites.
4. **The planner.** `TicketPlanning._plan` fills [`planner.md`](plan/template/planner.md) and asks the agent of the
   kind `PLANNER`. An answer is validated as a `PlanAnswer`, then arranged. A refused answer is sent back once, with its
   reason in the `problem` placeholder. A second refusal raises `SETicketPlanInvalid`.
5. **The arrangement.** [`PlanArrangement`](plan/arrangement/arrangement.py) splits the tasks into waves, and makes a
   task that shares a file with an earlier task of its wave depend on that task. It records one sentence per move.
   Only the agents of its `AGENT_ROLES` are allowed: `doc-writer`, `frontend-implementer`, `implementer` and
   `test-writer`.
6. **The file.** [`TicketPlanFile`](plan/document/document.py) writes `PLAN.md`, with the status line `**Plan:** 🟡 Awaiting approval`,
   the view between its markers and the task graph as json. Nothing is written until the arrangement is accepted.
7. **The progress.** The assumptions of the planner and each move go to `PROGRESS.md`, with one event that counts the
   tasks and the waves.
8. **The view.** [`PlanPage`](plan/document/page/page.py) renders the waves, a Mermaid graph and one section per task, and
   [`PlanScreen`](plan/document/screen/screen.py) prints the view through the console. [`TicketHolding`](plan/fact/holding/holding.py)
   names the other open tickets that hold the same files.

### Approving a plan

The person reads the view, then writes `**Plan:** 🟢 Approved` on the first line of `PLAN.md`. The module never writes
that line, except to void it. [`PlanApprovalGate`](plan/approval/gate.py) is the first thing a run meets:

1. The plan must exist and be approved, or the gate refuses it.
2. The plan must be current: its view must be what its json block renders now, and the fingerprint written in
   `PLAN.md` with the plan must be that of its tasks, so that a brief edited in both places is seen too. If either is
   not, the gate writes the awaiting status back, records the void event and refuses.
3. The approval is recorded once in `PROGRESS.md`, with its time, the fingerprint (SHA-256) of the task graph and no
   name. At each later check the fingerprint must still match the graph: if the json block and the view were both
   edited after the approval, the gate writes the awaiting status back, records the void event and refuses.
4. `answer` then prints that the plan is approved but running a plan is not available yet, and returns a failure,
   because nothing was built.

## 🕸️ Code graph

![Code graph of the ticket module](.graphify/graph.svg)

Each node is a class or a function, and its colour is its community. An edge is a call or a use, and a dashed edge is one
that graphify inferred rather than read. The most connected nodes are the error base `SETicketError`, the flows
`TicketOpening` and `TicketPlanning`, and the file classes `TicketPlanFile` and `TicketProgressFile`. The full report is
[`GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md). Redraw the graph with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.

## 📁 Structure

```text
ticket/
├── __init__.py                     # The module's package marker
├── flow.py                         # TicketFlow: the root, harness.yaml, the paths and the ID check
├── agent/agent.py                  # TicketAgent: asks one agent for a structured answer
├── exception/
│   ├── __init__.py                 # Re-exports the exceptions
│   └── ticket_errors.py            # SETicketError and its family, each with its exit code
├── opening/                        # Opening a ticket (UC-F5-01)
│   ├── opening.py                  # TicketOpening: writes TICKET.md and PROGRESS.md
│   ├── check/                      # The check of a TICKET.md
│   │   ├── check.py                # TicketCheck: the problems of a TICKET.md
│   │   └── index.py                # SpecItemIndex: the specification IDs and their pages
│   ├── roadmap/roadmap.py          # Roadmap: the ticket rows of the phase pages and their prerequisites
│   └── template/                   # template.py, ticket.md and ticket-writer.md
├── plan/                           # Planning a ticket (UC-F5-02) and approving it (UC-F5-03)
│   ├── planning.py                 # TicketPlanning: asks the planner, arranges, writes PLAN.md, shows the view
│   ├── approval/gate.py            # PlanApprovalGate: the approval check that run meets first
│   ├── arrangement/arrangement.py  # PlanArrangement: waves and the shared-file dependencies
│   ├── document/                   # PLAN.md: the file, its page and its screen
│   │   ├── document.py             # TicketPlanFile: the one class that reads and writes PLAN.md
│   │   ├── page/page.py            # PlanPage: the readable view, with its Mermaid graph
│   │   └── screen/screen.py        # PlanScreen: prints the view through the console
│   ├── fact/                       # What the planner is told
│   │   ├── fact.py                 # PlannerFacts: the facts file the planner reads
│   │   └── holding/holding.py      # TicketHolding: the other open tickets that hold the same files
│   └── template/planner.md         # The prompt of the planner
└── progress/progress.py            # TicketProgressFile: the header, assumptions and events of PROGRESS.md
```

## 🚀 Usage

The module exposes three entry points, each called by a command of the `command/` layer with the project root and the
ticket ID:

```python
await TicketOpening(root).open_ticket("T5.06")  # writes docs/tickets/T5.06/TICKET.md and PROGRESS.md
await TicketPlanning(root).plan("T5.06")  # writes PLAN.md, awaiting approval, and prints its view
PlanApprovalGate(root).answer("T5.06")  # checks the approval, records it, builds nothing
```

The person approves a plan by writing `**Plan:** 🟢 Approved` on the first line of `PLAN.md`. Then
`PlanApprovalGate.check` accepts it, once its view is current.

### Files each class owns

| Class | Files it reads or writes |
| --- | --- |
| `TicketOpening` | `TICKET.md`, `TICKET.md.rejected`, `TICKET.md.tmp`, `PROGRESS.md` |
| `TicketPlanning` | `PLAN.md` (through `TicketPlanFile`), `PROGRESS.md`, the planner's facts file |
| `TicketPlanFile` | `PLAN.md` |
| `TicketProgressFile` | `PROGRESS.md` |
| `PlanApprovalGate` | `PLAN.md` (only to void an approval), `PROGRESS.md` (the approval and void events) |
| `Roadmap` | the phase pages of `docs/specs/00-vision/roadmap/phases/` and the ticket graph, read only |
| `SpecItemIndex` | the pages of `docs/specs/`, read only |

### Exceptions and exit codes

Every exception of the module derives from `SETicketError`, which holds the exit code of the error.

| Exception | Exit code | Raised when |
| --- | --- | --- |
| `SETicketIdInvalid` | usage | The ID is not `T<phase>.<nn>` |
| `SETicketConfigRefused` | usage | `harness.yaml` is missing, unreadable, unparsable or invalid |
| `SETicketModuleOff` | usage | `modules.tickets` is false |
| `SETicketToolMissing` | usage | A tool the ticket needs is not installed |
| `SETicketUnknown` | usage | The roadmap has no row for the ticket |
| `SETicketRoadmapUnreadable` | failure | The roadmap cannot be read or parsed |
| `SETicketItemUnknown` | failure | A cited item has no page |
| `SETicketUnspecified` | failure | Nothing in the specifications settles the ticket |
| `SETicketAgentAnswerInvalid` | failure | The ticket-writer's draft is refused |
| `SETicketCheckFailed` | failure | `TICKET.md` fails its check |
| `SETemplateVariableMissing` | failure | A template placeholder has no value, refused by the template renderer |
| `SETicketPlanInvalid` | failure | The planner's last answer is refused |
| `SETicketPlanMissing` | failure | The ticket has no plan |
| `SETicketPlanNotApproved` | failure | The person has not approved the plan |
| `SETicketPlanStale` | failure | The plan changed after its view, so its approval is void |
| `SETicketPlanApproved` | failure | An approved plan would be replaced |
| `SETicketPlanUnreadable` | failure | `PLAN.md` cannot be read |

The exit codes are `ExitCode.USAGE` for a call that cannot be made as written, and `ExitCode.FAILURE` for a call whose
work did not pass. A success returns `ExitCode.SUCCESS`. `PlanApprovalGate.answer` returns `ExitCode.FAILURE`, as
nothing was built.

## ⚙️ Configuration

The module reads `harness.yaml` at the project root. It uses `modules.tickets`, which switches the module on, and
`modules.specs`: when the specification module is off, a ticket links its roadmap row only, and the page records that in
`PROGRESS.md` as an assumption.

## ✅ Testing

The tests of the module are in `tests/module/ticket/`, mirroring this folder, and the command tests in
`tests/command/ticket/`. They run with:

```bash
uv run pytest tests/module/ticket -n 2
```

## 📖 Related documentation

- [F5, tickets](../../../../docs/specs/02-functional/f05-tickets/README.md): the specification of the module.
- [Roadmap](../../../../docs/specs/00-vision/roadmap/README.md): the phases, epics and tickets that the rows come from.
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the module sits in the package.
- [Rule module](../rule/README.md): the sibling module that writes the project's rules.
