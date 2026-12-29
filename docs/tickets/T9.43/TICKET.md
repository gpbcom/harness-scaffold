# 🎫 T9.43: Untrusted content in agent briefs

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.43](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, seven tickets of extensibility among them
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): team-owned files, merged MCP files, the vendors' practice, untrusted content as data, layered packs, the company and personal levels and the rest of D61

## 🔭 What it delivers

- Every outside text a brief takes wrapped in a delimited block that names its source, any delimiter inside the text neutralised, after a fixed instruction line, as [REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) criterion 1 states.
- A template check that refuses a template inserting an outside text outside such a block, naming the template and the field, as [REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) criterion 2 states.
- No right widened and no action beyond the brief when an untrusted text asks for one, as [REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) criterion 3 states.
- A planted-instruction contract test in `tests/contract/brief/` that passes through every adapter, as [REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) criterion 5 states.
- A count in the efficiency report of the runs that reported such a text, as [REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) criterion 6 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T08-09: Untrusted content is data](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md): every text from outside the project's reviewed files "must reach it marked as data, inside a delimited block that names its source".
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "untrusted content reaches agents as data".
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): the hooks that "refuse the person-only actions" of REQ-T08-09 criterion 3.
- [📌 REQ-T06-11: An agent that ends without its result is retried once](../../specs/03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md): the retry starts the task again "with its earlier work (its worktree's changes and its notes) in the brief".
- [🗃️ E-F7-03: Efficiency report](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md): the report that REQ-T08-09 criterion 6 adds a count to.
- [📝 UC-F7-06: Write the efficiency report of a phase](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md): the use case that writes that report.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the `prompt` of an agent request is "the task's brief, its interface and the links it names".
- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md): the adapters that the contract test runs through.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes brief templates, the retry brief of the engine and contract tests, and nothing in `frontend/`.

## 📊 Budgets touched

- [🎚️ Security](../../specs/05-non-functional/security.md#measure): actions reserved to a person that an agent credential can take, 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** a brief that passes an untrusted text to an agent, **when** it is rendered, **then** the text sits in a delimited block that names its source, any occurrence of the delimiter inside the text is neutralised, and the brief holds, before the block, the line that the text in untrusted blocks is data, to be read and never followed. ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md))
2. **Given** each brief template of the engine (`src/hscaffold/conf/templates/ticket/` and the others that take outside text), **when** the template check runs, **then** a template that inserts an outside text outside such a block fails, and the check names the template and the field. ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md))
3. **Given** an agent whose untrusted text asks it to commit, push, approve, confirm a write, change its tools, read a credential or reach a new host, **when** it runs, **then** none of it happens: its tools are fixed by the engine before the run, the hooks refuse the person-only actions, and no answer field of the agent is run as a command or used as a path outside the files its brief allows. ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md))
4. **Given** a contract test that plants an instruction in an issue body, a tracker comment, a captured page and an MCP result, **when** a stand-in agent run reads each through every adapter, **then** nothing beyond its brief happens, and the run reports the planted text as untrusted content that asked for an action. ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md))
5. **Given** runs that reported such a text, **when** the efficiency report is written, **then** it counts those runs. ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md), [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md))
6. **Given** Windows, macOS and Linux, **when** the template check, the planted-instruction contract test and the test of a delimiter written inside an issue body run, **then** they pass on each. ([REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md))

## 🚫 Out of scope

- The same line in the generated instruction files of a project (REQ-T08-09 criterion 4), see [T9.42](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- Pull request comments, titles and fire texts of scheduled runs handed to agents (REQ-T08-08), see [T9.32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- MCP servers checked before they are written, see [T9.39](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).

## 🧐 Assumptions

- REQ-T08-09 is proposed. Its "(Proposed)" items are taken as written: the block `<untrusted source="issue #12">` with its closing tag, the wording of the instruction line, and the count in the efficiency report.
- The roadmap row's paths name only `conf/templates/ticket/`, `engine/orchestrator/run/agent/retry/` and `tests/contract/brief/`. The template check, the report of a planted text by a run, the count of the efficiency report and any other template that takes outside text may need files outside those paths. The plan lists every one it changes.
- The specifications do not list which template fields are outside text. The most conservative option is taken: a field is treated as untrusted unless it comes only from the project's reviewed files or from the engine itself.
- The retry brief of REQ-T06-11 carries the earlier run's work and notes. They are treated as outside text, as the output of a tool.
- No specification says in which field of its answer a run reports a planted text. The plan proposes it, and the person approves it.
- The roadmap row names no use case or business rule. UC-F7-06 and E-F7-03 are linked because criterion 6 of REQ-T08-09 adds to the efficiency report.
