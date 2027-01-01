🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F3-10 Propose an override upwards

# 📝 UC-F3-10 Propose an override upwards

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet: `hscaffold override`.

## 📑 Summary

A [U02](../../../01-users/personas/u02-developer.md) turns a personal variant that worked on their own tickets into a pull request against the project, and a [U01](../../../01-users/personas/u01-team-lead.md) or a [U04](../../../01-users/personas/u04-platform-engineer.md) turns a project override into a pull request against the company configuration, or into a proposal for Harness-Scaffold, each with the efficiency figures of the tickets it ran on.

## 👤 Personas

[U02](../../../01-users/personas/u02-developer.md), [U01](../../../01-users/personas/u01-team-lead.md), [U04](../../../01-users/personas/u04-platform-engineer.md).

## 🎯 Goal

An improvement made at one level reaches the level above through its normal review, with the figures that show whether it is worth taking, and nothing changes at that level until its own reviewer merges it.

## ⚡ Trigger

The command `hscaffold override propose <path> --to project|company|engine` (Proposed name), or its skill in the chat ([D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)). It follows [D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

## ⏰ Frequency

When a variant or an override has proved itself: a few times per person per phase.

## 🛫 Preconditions

- The override or variant exists at the level below: in the person's `method.overrides-dir` ([REQ-T01-14](../../../03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)) or in the project's overrides folder.
- For `--to company`, the project extends a company configuration ([REQ-T01-13](../../../03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)) and the person may open a pull request on its repository.
- The person's Git host credential is set ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🛬 Postconditions

- **Succeeded:** a pull request is open at the level above, holding the override at that level's path and a description with the figures; or, for `--to engine`, the proposal is printed for the person to file. Nothing at any level changed but the new branch.
- **Failed or declined:** nothing changed, and no branch was pushed.

## 👣 Main flow

1. The person runs `hscaffold override propose ~/.hscaffold/method/agent/reviewer.md --to project`.
2. The engine reads the variant and finds, in the step records ([REQ-T06-27](../../../03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)), the tickets it shaped, by its hash.
3. The engine computes the figures of those tickets against the project's tickets of the same period without it: time, tokens, cost, rework rounds and review findings, with how many tickets each side holds.
4. The engine checks the override at the target level: its path is valid there ([E-F3-02](../data/e-f3-02-override.md)), it removes no control ([BR-F3-11](../business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)), and it passes the neutrality and scan checks of its kind ([REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
5. `hscaffold` shows the preview: the target repository and branch, the file and its difference with what is there, and the figures ([BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
6. The person confirms.
7. The engine creates a `feature/` branch from the target's development branch, writes the override at the target path, commits it with the person's identity, pushes it and opens the pull request with the figures in its description, through the Git host adapter ([BR-F9-05](../../f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)).
8. `hscaffold` prints the pull request's address and exits with `0`.

## 🛤️ Alternative flows

- **A1, from step 1: to the company.** `--to company` takes a project override, and the target is the company configuration's repository and overrides folder; the rest is the same.
- **A2, from step 1: to the engine.** `--to engine` writes nothing and pushes nothing: it prints the proposal (the override, its difference with the engine's template and the figures) and the address of a new issue on Harness-Scaffold's repository, for the person to file ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
- **A3, from step 2: no ticket shaped by it.** The figures are "not measured", the preview says so, and the person may still go on.
- **A4, from step 5: dry run.** `--dry-run` stops after the preview and exits with `0`.
- **A5, from step 5: non-interactive.** With `--yes`, the steps follow the preview. With no terminal and no `--yes`, the preview is printed, nothing is pushed and the exit code is `1`. An agent never gives `--yes` for the person ([REQ-T08-07](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)).
- **A6, from step 4: a pack change, not an override.** A personal workflow pack proposed to the project is proposed as an extension of the project's pack ([REQ-T06-26](../../../03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)).

## 🚨 Error flows

- **E1, step 4: the override removes a control.** It is refused with the control named, and nothing is pushed.
- **E2, step 4: the target path is not valid at that level.** The command names the path and the level, and stops.
- **E3, step 7: the push or the pull request fails.** The local branch is removed, the cause is named, and the exit code is `1`.
- **E4, step 1: a locked company key.** An override of a key the company locked, proposed to the project, is refused; the person is told to propose it to the company.

## 📏 Business rules

[BR-F3-08](../business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F3-11](../business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [BR-F5-12](../../f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [BR-F9-05](../../f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [BR-F9-06](../../f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).

## 🗃️ Entities

[E-F3-02](../data/e-f3-02-override.md), read and written at the target level. [E-F9-05](../../f09-team-collaboration/data/e-f9-05-personal-settings.md), read. [E-F3-04](../data/e-f3-04-pack-pin-and-lock.md), read for the company source.

## 🎛️ Commands and configuration

- `hscaffold override propose <path> --to project|company|engine [--dry-run] [--yes]` (Proposed name), and its skill.
- `harness.yaml`: `extends` for the company's repository; personal settings: `method.overrides-dir`.

## 📁 Files written

At the target level only, on a new `feature/` branch: the override at its path. A temporary clone of the company's repository for `--to company`, removed at the end even on failure. Nothing for `--to engine`.

## 🪛 Adapters involved

The Git host adapter of the target repository, to push the branch and open the pull request.

## 🤖 AI involvement

None: the proposal and its figures are computed by the engine. An agent may run the skill when the person asks, but never confirms it for them.

## 🖥️ Terminal screens

The preview has the layout of [S-F3-01](../screens/s-f3-01-upgrade-preview.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold override propose"] --> B["Read the override and find the tickets it shaped"]
    B -->|"no ticket"| A3["Figures: not measured"]
    B --> C["Compute the figures"]
    A3 --> D
    C --> D{"Valid at the target level?"}
    D -->|"removes a control"| E1["Refused, control named"]
    D -->|"path not valid there"| E2["Error: path and level named"]
    D -->|"locked company key"| E4["Refused: propose it to the company"]
    D -->|yes| F["Show the preview with the figures"]
    F -->|"dry run"| A4["Stop, exit 0"]
    F --> G{"Target"}
    G -->|engine| A2["Print the proposal and the issue address, exit 0"]
    G -->|"project or company"| H{"Confirmed or yes option?"}
    H -->|"no terminal and no yes option"| A5["Nothing pushed, exit 1"]
    H -->|declined| A7["Nothing pushed, exit 0"]
    H -->|yes| I["Branch, commit, push, open the pull request"]
    I -->|"push or pull request fails"| E3["Branch removed, cause named, exit 1"]
    I --> J["Print the pull request, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine
    participant J as Step records
    participant G as Git host adapter
    P->>H: hscaffold override propose path --to project
    H->>E: proposal request
    E->>J: tickets shaped by the override's hash
    J-->>E: steps and figures
    E->>E: check path, controls, scan
    E-->>H: preview and figures
    H-->>P: target, difference, figures
    P->>H: confirm
    H->>E: apply
    E->>G: push the branch, open the pull request
    G-->>E: pull request address
    E-->>H: done
    H-->>P: pull request, exit 0
```

## ☑️ Acceptance criteria

1. Given a personal variant that shaped three of the person's tickets, when it is proposed to the project and confirmed, then a pull request to the development branch holds the override at the project's path and a description with the figures of those three tickets against the others.
2. Given a project override and a company configuration, when it is proposed to the company and confirmed, then the pull request is on the company's repository, and the project is unchanged.
3. Given `--to engine`, when it runs, then nothing is written or pushed, and the proposal and the issue address are printed.
4. Given an override that removes one of the person's controls, when it is proposed, then it is refused and nothing is pushed.
5. Given no terminal and no `--yes`, when the command runs, then the preview is printed, nothing is pushed and the exit code is `1`.
6. Given an override that shaped no ticket, when it is proposed, then the figures read "not measured" and the proposal can still be made.
7. Given a push that fails, when the command ends, then no local branch is left and the exit code is `1`.

## 🎚️ Non-functional notes

- The figures hold no content of a ticket, only its ID and its measures.
- The person's credential is used through the Git host adapter and never written ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- The same behaviour on Windows, macOS and Linux.

## 📝 Related use cases

[UC-F3-02](uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-08](uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F5-12](../../f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [UC-F7-06](../../f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [UC-F9-08](../../f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).

## ❓ Open questions

None.

---

⬅️ [UC-F3-09 Install a pack from a Git repository](uc-f3-09-install-a-pack-from-a-git-repository.md) · ⬆️ [Up](README.md)
