# 🎫 T9.34: The QA fleet on a pull request's build

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.34](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, the QA fleet on a build among them
- **Epic:** [E9.5 Claude Desktop and ChatGPT Desktop](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the desktop capabilities, the notification sink, the read-only MCP server, one plugin bundle with its setup skill, and the open pull requests babysat on a schedule, their simple comments fixed through the ticket flow and the person's code review

## 🔭 What it delivers

- The `qa.build-environment` setting, the command that starts the test environment of a commit, as [I-T01-02](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) states.
- A run of the regression scripts and of the scenarios of a ticket's items against the build of a commit, step 7 of [UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md).
- A verdict that passes on `pass`, or on `pass-with-findings` with no new fingerprint against the head before the fix, the QA part of [BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md).
- The answer that the QA fleet is not set up when there is no `build-environment`, as [BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F6-09: Fix a pull request's simple comments](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md): "The QA fleet runs against the build of the fixed branch, in the test environment the project's own command starts from a commit".
- [📏 BR-F6-09: Every fix goes through the ticket flow, its tests and the QA fleet](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md): "It passes when the release status is `pass`, or `pass-with-findings` with no finding whose fingerprint the fleet's last run on the pull request's head before the fix did not have".
- [📜 D60: Claude Desktop and ChatGPT Desktop](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md): "With no QA fleet set up, a fix is prepared and never pushed".
- [📝 UC-F8-03: Run the fleet against a test environment](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md): "The engine runs the scripts of the earlier releases (regression), then the scripts of this release's scenarios".
- [📝 UC-F8-04: Judge the results deterministically](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md): "Given the same inputs, when the judging runs twice, then the verdicts are identical".
- [🗃️ E-F8-03: Verdict](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md): the release status `pass`, `pass-with-findings`, `blocked` or `aborted`, and the run key that holds the build identifier.
- [📏 BR-F8-02: Verdicts come from deterministic scripts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md): script results decide the verdict of the run.
- [📏 BR-F8-04: The fleet runs isolated](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md): "a run cannot be started with fewer of them", said of the isolation controls.

## 🏗️ Technical pages it builds on

- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `qa` key, "among them `build-environment`, the command that starts the test environment of a commit".
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/` holds the features, the QA fleet among them, and `model/` and `tests/` mirror the code.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- ➖ No screen: the ticket adds a setting, a run and a verdict to the QA fleet, and changes no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): differences between two runs of the same input, 0 bytes; network calls without a time limit, 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** a project whose `harness.yaml` sets `qa.build-environment`, **when** the fleet is run for a commit, **then** that command starts the test environment of the commit, and the fleet runs against the address and build identifier it prints. ([📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md), [📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [🔌 I-T01-02](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md))
2. **Given** the test environment of a commit, **when** the run executes, **then** it runs the regression scripts of the delivered releases and the scenarios of the items the ticket delivers. ([📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))
3. **Given** a run whose release status is `pass`, **when** its verdict for the fix is read, **then** it passes. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md))
4. **Given** a `pass-with-findings` run whose every fingerprint the run on the head before the fix also had, **when** its verdict is read, **then** it passes. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md))
5. **Given** a planted finding whose fingerprint the run on the head before the fix did not have, **when** the verdict of a `pass-with-findings` run is read, **then** it fails. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md))
6. **Given** a run whose release status is `blocked` or `aborted`, **when** its verdict is read, **then** it fails. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md))
7. **Given** a project with `modules.qa` off or no `qa.build-environment` command, **when** the run is asked for, **then** it says the QA fleet is not set up and gives no passing verdict. ([📏 BR-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [📝 UC-F6-09](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md))
8. **Given** a sample build, **when** it is run twice, **then** both runs give the same verdict. ([📏 BR-F8-02](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-02-verdicts-come-from-deterministic-scripts.md), [📝 UC-F8-04](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md))
9. **Given** a run against the build of a commit, **when** the runner starts, **then** every isolation control of a release run applies to it. ([📏 BR-F8-04](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md), [📝 UC-F8-03](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md))

## 🚫 Out of scope

- The fix round that calls this run, stops before the push question and writes the report, see [T9.33](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- The pull request watch and the sorting of comments, see [T9.32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The review comments, the answers and the lease push on the Git hosts, see [T9.31](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The skills of the apps' scheduled tasks, see [T9.37](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).

## 🧐 Assumptions

- UC-F6-09 and BR-F6-09 are proposed, and the key `qa.build-environment` with what its command prints (the environment's address and build identifier) is Proposed. The ticket takes them as written.
- The specifications give no format for the output of the `build-environment` command, no time limit for it and no way to stop the environment it starts. The plan proposes them, and a command that fails or prints no address or build identifier gives no passing verdict.
- The specifications do not say how the items a ticket delivers are read, nor how they select scenarios. The plan takes the specification IDs the ticket's `TICKET.md` links, matched against the citations of the stored scenarios.
- A run of a commit has no release identifier in the specifications, while the run key of E-F8-03 holds one. The plan proposes what fills it, without changing the run key of a release run.
- BR-F6-09 compares with the fleet's last run on the head before the fix, and does not say what happens when there is none. Every finding then counts as new.
- UC-F8-03 says a degraded run can never pass, and BR-F6-09 does not mention degraded runs. A degraded run does not pass a fix round.
- Step 7 of UC-F6-09 names the regression scripts and the scenarios only, so whether the persona agents explore the build of a commit is not settled. The run starts no persona agent.
- The roadmap row's paths name no command class, so the run is an operation the comment fixer (T9.33) calls, and no new command line is added.
