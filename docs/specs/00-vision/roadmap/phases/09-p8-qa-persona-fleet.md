🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P8: QA persona fleet

# 🛣️ P8: QA persona fleet

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold qa run`.

> [!NOTE]
> P8 builds the QA persona fleet of [F8](../../../02-functional/f08-qa-persona-fleet/README.md) as a generic module of Harness-Scaffold, designed from the source project's `qa/docs/<PROJECT>-QA-FLEET.md` and made product-neutral: the contracts, the personas and scenarios drawn from any project's specifications, an isolated black-box runner, deterministic verdicts, and bugs filed through the project-management adapter.
> It leaves the source project's own use of it (its Q1 to Q11 phases) to [P10](11-p10-simpleerp-on-harness-scaffold.md), and does not build persona research on the web or feature-request channels, which F8 does not list.

## <a id="goal"></a>🎯 Goal

At the end of P8, a [QA lead](../../../01-users/personas/u06-qa-lead.md) of any project that has specifications can run a fleet of AI agents against a running copy of the product, and get a report whose every bug cites the specification it contradicts and comes from a script that can be replayed:

- **Personas from the specifications** ([UC-F8-01](../../../02-functional/f08-qa-persona-fleet/README.md)): one persona per kind of user the specifications describe, as a validated record.
- **Scenarios for each release** ([UC-F8-02](../../../02-functional/f08-qa-persona-fleet/README.md)): what the release manifest declares delivered is tested as "must work", what it does not declare is "not yet delivered" and never a bug.
- **Isolated, black-box runs** ([BR-F8-01](../../../02-functional/f08-qa-persona-fleet/README.md), [BR-F8-04](../../../02-functional/f08-qa-persona-fleet/README.md)): the fleet sees the specifications, the release manifest, the running interface and the public API, never the code, in an ephemeral runner with an allowlisted network.
- **Deterministic verdicts** ([BR-F8-02](../../../02-functional/f08-qa-persona-fleet/README.md)): pass or fail comes from scripts, an agent's finding becomes a bug only once a script reproduces it, and a separate triage step classifies it.
- **Bugs filed through the project-management adapter** ([BR-F8-05](../../../02-functional/f08-qa-persona-fleet/README.md), [T4](../../../03-technical/t04-project-management-adapters/README.md)), deduplicated by fingerprint, each citing its specification ([BR-F8-03](../../../02-functional/f08-qa-persona-fleet/README.md)), and replayable with one command ([UC-F8-06](../../../02-functional/f08-qa-persona-fleet/README.md)).

## <a id="scope"></a>🧺 Scope

**Capabilities.** [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md), built on [T4 Project-management adapters](../../../03-technical/t04-project-management-adapters/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md) and [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), under [D14](../../../06-decisions/product/d14-qa-fleet-module-built-with-it.md).

| Item | What P8 builds | Closed in |
| --- | --- | --- |
| UC-F8-01 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | Personas drawn from the specifications, with the specification items they use | P8 |
| UC-F8-02 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | The scenarios of a release, from the delta of its manifest | P8 |
| UC-F8-03 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | The run against a test environment, in an isolated runner | P8 |
| UC-F8-04 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | Deterministic judging of the results | P8 |
| UC-F8-05 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | Bug and usability reports through the adapter | P8 |
| UC-F8-06 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | The replay of a reported bug | P8 |
| FL-F8-01 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | The QA run of a release, end to end | P8 |
| BR-F8-01 to BR-F8-05 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | No code seen, scripts as judges, a specification cited, isolation, filing through the adapter | P8 |
| E-F8-01 to E-F8-04, S-F8-01 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | The persona, scenario, verdict and bug report models, and the run report screen | P8 |
| REQ-T04-01 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | Bugs filed through the interface of every project-management tool, and a file sink when there is none ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/README.md)) | P4, used in P8 |
| REQ-T06-02, REQ-T06-07 ([T6](../../../03-technical/t06-orchestrator/README.md)) | Persona agents started through the AI coding tool adapter, their tokens and timings recorded | P5, used in P8 |
| REQ-T08-03 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | Tokens and cookies redacted from every report and evidence file | P4, used in P8 |

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E8.1 | Fleet | The contracts of the fleet as schemas and models, personas and scenarios from the specifications, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay | `src/hscaffold/module/qa/{contract,persona,scenario,runner,verdict,report,bug,replay}/`, `src/hscaffold/model/module/qa/`, `src/hscaffold/command/qa/{personas,doctor,replay}.py`, `tests/contract/qa/`, `tests/module/qa/`, `tests/e2e/qa/` | 7: T8.01 to T8.07 | The schemas and their examples; the persona and scenario compilers; the runner and its isolation checks; the script runner and the triage rules; the report renderer; the bug fingerprint and the sink calls; the replay command |

**Total: 1 epic, 7 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

A sprint groups tickets for reading, with no fixed length or dates. A ticket starts as soon as its own prerequisites (the ticket graph) are merged and the start rule allows it, as many at once as possible, under the team's cap ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md), [D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Sprint numbers continue across the whole roadmap: P8 holds S21 and S22.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S21](#s21) | T8.01 Fleet contracts · T8.02 Personas from the specifications · T8.03 Scenarios of a release · T8.04 Isolated runner | From the specifications to a run in isolation | A sample project's specifications give personas and scenarios, and a run starts in a runner that cannot reach the code or a non-allowed host |
| [🗓️ S22](#s22) | T8.05 Deterministic verdicts · T8.06 Reports and bugs filed through the project-management adapter · T8.07 Replay of a reported bug | Verdicts, reports and replay | The [demo](#demo) of this page |

**Total: 7 tickets** (S21 4, S22 3).

### <a id="s21"></a>S21: from the specifications to a run in isolation

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T8.01 Fleet contracts | The contracts of the fleet as JSON Schema files, examples and models, generalised from the seven of the source project's design (finding, scenario, persona dossier, release manifest, release event, release verdict, feature request): E-F8-01 to E-F8-04 plus the release manifest, the event and the verdict. The release manifest lists the specification IDs a build delivers. Every example validates against its schema and loads into its model. The test-environment contract the product may expose (reset, snapshots, clock, manifest, job control) is a documented interface, optional per project. | `src/hscaffold/module/qa/contract/`, `src/hscaffold/model/module/qa/`, `tests/contract/qa/` | `pytest tests/contract` validates every example against its schema and loads it into its model, on the three systems. A file that breaks a schema fails the test. The models follow the six model tests of `AGENT.md` ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)). |
| T8.02 Personas from the specifications | A persona inventory drawn from the specifications by a read-only agent started through the AI coding tool adapter: each persona with the specification items it uses, as E-F8-01 ([UC-F8-01](../../../02-functional/f08-qa-persona-fleet/README.md), [U06](../../../01-users/personas/u06-qa-lead.md)). A persona with no specification reference is refused. Web research on how such people work is left out of P8. | `src/hscaffold/module/qa/persona/`, `src/hscaffold/command/qa/personas.py`, `tests/module/qa/persona/` | On a sample project's `docs/specs/`, `hscaffold qa personas` (a command name proposed here) writes personas that each cite existing specification IDs. A persona citing an ID that does not exist is refused by the model. |
| T8.03 Scenarios of a release | The scenario compiler: from a release manifest and the previous one, the delta of delivered items, then one scenario per rule the specifications state, positive and negative where a rule forbids, each citing its specification ([UC-F8-02](../../../02-functional/f08-qa-persona-fleet/README.md), [BR-F8-03](../../../02-functional/f08-qa-persona-fleet/README.md)). An item the manifest does not list is "not yet delivered". An ambiguous specification is recorded as a finding of kind ambiguity, never guessed ([BR-F4-04](../../../02-functional/f04-specifications/README.md)). | `src/hscaffold/module/qa/scenario/`, `tests/module/qa/scenario/` | For two sample manifests, the scenarios cover exactly the delta. A scenario without a specification reference is refused. Running the compiler twice on the same inputs gives byte-identical scenarios. |
| T8.04 Isolated runner | The runner that executes a release's scenarios in isolation ([UC-F8-03](../../../02-functional/f08-qa-persona-fleet/README.md), [BR-F8-01](../../../02-functional/f08-qa-persona-fleet/README.md), [BR-F8-04](../../../02-functional/f08-qa-persona-fleet/README.md)): an ephemeral, non-root container, the specifications handed in as a read-only export checked by checksum, the product known only by its image digest and its public address, an egress allowlist, a canary file in the code that no output may contain, and deny rules for the AI coding tool. A run is identified by the hash of its inputs, so the same inputs make the same run and a second delivery of one event does nothing. The runner image and the allowlist file live beside the module. When the product has no test-environment contract, the run is labelled degraded and cannot pass. | `src/hscaffold/module/qa/runner/`, `src/hscaffold/command/qa/doctor.py`, `tests/e2e/qa/runner/` | `hscaffold qa doctor` (command name proposed here) proves one allowed host reachable and one other host refused, and a planted canary in a sample code folder is found in no output. A sample specification bundle that holds a source-code file is refused. The same event delivered twice produces one run. |

### <a id="s22"></a>S22: verdicts, reports and replay

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T8.05 Deterministic verdicts | The script runner and the triage rules: pass or fail comes from scripts run on a fresh restore of the test environment, a failure is re-run before it counts, and a finding an agent made becomes a bug only once a script reproduces it ([UC-F8-04](../../../02-functional/f08-qa-persona-fleet/README.md), [BR-F8-02](../../../02-functional/f08-qa-persona-fleet/README.md)). A separate triage step, never the agent that ran the test, classifies each failure as bug, usability issue, ambiguity, test defect or not yet delivered, and a bug without a specification citation is refused. The per-persona and release verdicts follow the design's rules: usable, usable with workarounds, not usable, not applicable, and pass, pass with findings, blocked, aborted (E-F8-03). | `src/hscaffold/module/qa/verdict/`, `tests/module/qa/verdict/` | Labelled sample failures are classified as the design's decision tree says. The same inputs give the same verdicts on two runs. A finding from an agent with no reproducing script is a usability candidate, never a bug. A bug with no specification line is refused. |
| T8.06 Reports and bugs filed through the project-management adapter | The run report (S-F8-01) with its counts, coverage, findings and cost by stage and model, and the filing of each bug and usability issue through the project-management adapter, or the file sink when there is none ([UC-F8-05](../../../02-functional/f08-qa-persona-fleet/README.md), [BR-F8-05](../../../02-functional/f08-qa-persona-fleet/README.md), [T4](../../../03-technical/t04-project-management-adapters/README.md)). A finding has a stable fingerprint, so the same failure seen again adds an occurrence and files nothing new. Tokens, cookies and authorisation headers are redacted before upload. A run files at most 50 new items by default, then flags that the cap was reached. The cap value is the design's default and is configurable. | `src/hscaffold/module/qa/report/`, `src/hscaffold/module/qa/bug/`, `tests/module/qa/report/`, `tests/module/qa/bug/` | Two runs on the same inputs file the same items once, with the same fingerprints. A token planted in a sample evidence file is absent from the filed text. With the cap set to 2 and 5 failing scenarios, 2 items are filed and the report says the cap was reached. |
| T8.07 Replay of a reported bug | The replay of a bug from its fingerprint or its filed item: the stored script is run again against a restored environment and prints its result ([UC-F8-06](../../../02-functional/f08-qa-persona-fleet/README.md)). The report of a bug names the command that replays it. | `src/hscaffold/module/qa/replay/`, `src/hscaffold/command/qa/replay.py`, `tests/e2e/qa/replay/` | `hscaffold qa replay <fingerprint>` (command name proposed here) on a sample bug fails the same way twice, and passes on a build where the sample bug is fixed. |

## <a id="demo"></a>📽️ Demo

A [QA lead](../../../01-users/personas/u06-qa-lead.md) shows, on a sample project with specifications and a small running web application that has one planted bug. `qa` is a command of the [layout](../../../03-technical/repository-layout.md), and its sub-command names are below:

1. **Personas and scenarios.** `hscaffold qa personas` then the scenario command for the release list the personas and the scenarios of the release's delta, each citing its specification IDs.
2. **The isolation check.** `hscaffold qa doctor` shows the allowed host reachable, a non-allowed host refused, and the canary absent.
3. **The run.** `hscaffold qa run` starts the fleet in its isolated runner against the sample application.
4. **The verdicts.** The planted bug is reproduced by a script and filed as a bug with the specification line it contradicts, a usability observation stays a usability candidate, and the release verdict is "blocked".
5. **The filing.** The bug appears in the project-management tool of the sample (or the file sink), and a second run files nothing new.
6. **The replay.** `hscaffold qa replay <fingerprint>` reproduces the bug, then passes after the fix.

## <a id="exit"></a>🚪 Exit criteria

**Contracts and inputs**

- [ ] Every contract has a schema, an example and a model, and every example validates, on Windows, macOS and Linux. _(not met: the examples validate on Linux, but no nightly CI run has passed on Windows and macOS since P8 merged, the last one failing on 28 Dec 2026)_
- [x] Every persona and scenario cites existing specification items, and a scenario compiled twice is byte-identical.
- [x] A release's scenarios cover exactly the delta of its manifest, and what the manifest does not list is never a bug.

**Isolation**

- [x] The runner is ephemeral and non-root, reaches only its allowlist, and a planted canary appears in no output (BR-F8-01, BR-F8-04).
- [x] The same event delivered twice produces one run.
- [x] A run with no test-environment contract is labelled degraded and cannot pass.

**Verdicts and reports**

- [x] The same inputs give the same verdicts, and no verdict comes from an agent alone (BR-F8-02).
- [x] Every filed bug cites a specification line and carries a stable fingerprint (BR-F8-03).
- [x] Bugs are filed only through the project-management adapter or the file sink (BR-F8-05), with credentials redacted.
- [x] The replay command reproduces a reported bug.

**Quality**

- [x] The module follows [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md): `tests/convention/` passes on `src/hscaffold/module/qa/`.
- [ ] CI is green on Windows, macOS and Linux. _(not met: no nightly CI run has passed on Windows and macOS since P8 merged, the last one failing on 28 Dec 2026)_

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases.** P5 (the orchestrator and the headless agent runs) and, through it, P4 (the project-management adapters and the credentials). P3 gives the specification format the personas and scenarios read. P8 does not wait for P7: its tickets depend only on the tickets that build what they use ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)).

**Decisions.** [D14](../../../06-decisions/product/d14-qa-fleet-module-built-with-it.md), [D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md), [D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md).

**Open questions.** [Q9](../../../07-questions/q9-cursor-headless-runs.md) (a fleet run on Cursor), [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (limits on tokens and money of a fleet run).

**What P8 hands to the next phases**

| Phase | Takes from P8 |
| --- | --- |
| P9 Distribution, documentation and 1.0 | The `qa` commands to document in the user manual, and the runner image to build and ship if the release pipeline carries it |
| P10 The source project on Harness-Scaffold | The module that the source project's `qa/` moves onto ([T10.04](11-p10-simpleerp-on-harness-scaffold.md)), so that its phases Q1 to Q11 are built on it |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The fleet sees the code | Its tests mirror the implementation and stop checking the specifications | No credential, no route and no file by construction, the canary check, and the deny rules as a second layer, never a prompt alone |
| An agent's finding is taken for a bug | False tickets | A bug needs a reproducing script, a specification citation and a triage step apart from the agent that ran the test |
| A flood of duplicate bugs | The project-management tool becomes unusable | Stable fingerprints, occurrences added to an existing item, and the per-run cap |
| A secret reaches a report | A leak in a ticket | Redaction before upload, with a test that plants a token |
| A product has no way to reset or fix its clock | Date-dependent and upgrade rules cannot run | The test-environment contract is optional, the run is labelled degraded and cannot pass |
| An agent run costs too much | The budget of a team is spent in one release | Tokens and cost recorded per stage and model (REQ-T06-07), the limits wait for [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) |
| The fleet only works with one AI coding tool | The module is not generic | Agents start through the adapter interface, and the tools that cannot run a stage are reported, not dropped ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/README.md)) |

---

⬅️ [P7: Project adoption](08-p7-project-adoption.md) · ⬆️ [Up](README.md) · ➡️ [P9: Distribution, documentation and 1.0](10-p9-distribution-and-documentation.md)
