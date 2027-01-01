# 🎫 T9.52: Propose an override upwards

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.52](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S31](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31), no fixed dates (sprints are ordering groups): the comment fixer through the ticket flow, and an override proposed upwards
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the engine extensible at every level, overrides proposed upwards among its pieces

## 🔭 What it delivers

- The command `hscaffold override propose <path> --to project|company|engine` with `--dry-run` and `--yes`, and its skill, as [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md) describes.
- The figures of the tickets the override or variant shaped, found by its hash in the step records and set against the project's tickets of the same period without it, from the records of [REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md).
- The checks at the target level (valid path, no control removed, the neutrality and scan checks of its kind, no locked company key) and a preview, as [BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md) and [BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) state.
- A `feature/` branch from the target's development branch, the override committed with the person's identity, pushed, and its pull request opened through the Git host adapter, as [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) gives it.
- For `--to engine`, the proposal and the address of a new issue printed for the person to file, with nothing written or pushed, as [D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) requires.

## 📚 Features, use cases and business rules

- [📝 UC-F3-10: Propose an override upwards](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md): "a pull request is open at the level above, holding the override at that level's path and a description with the figures".
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): "An agent never confirms for the person".
- [📏 BR-F3-11: No level weakens a control, and a locked key stays locked](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md): "no level, nor any pack, override or variant at any level, removes or weakens one of the person's controls".
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): a business rule that UC-F3-10 names.
- [📏 BR-F9-05: The shared configuration changes only through a pull request](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md): "changes only through a pull request to the development branch".
- [📏 BR-F9-06: Each person keeps their own credentials and personal settings](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md): a business rule that UC-F3-10 names.
- [🗃️ E-F3-02: Override](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md): "read and written at the target level" (UC-F3-10).
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): read "for the company source" (UC-F3-10).
- [🗃️ E-F9-05: Personal settings](../../specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md): read, for `method.overrides-dir` (UC-F3-10).
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "a personal or project override becomes a proposal for the level above".
- [📜 D49: Nothing written without the person's approval](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md): the decision `--to engine` follows (UC-F3-10 A2).
- [📜 D40: Every harness command is a skill](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md): the command has "its skill in the chat" (UC-F3-10).
- [📌 REQ-T01-13: A company level, by source](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md): the company configuration that `--to company` targets, with its overrides folder and locked keys.
- [📌 REQ-T01-14: A personal level for the method, on one's own tickets](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md): the personal variant in `method.overrides-dir` that is proposed to the project.
- [📌 REQ-T06-26: Layered packs that extend another, with a three-way merge](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md): a personal workflow pack "is proposed as an extension of the project's pack" (UC-F3-10 A6).
- [📌 REQ-T06-27: Each step records what shaped its agent](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md): the journal holds "the path and hash of each override and personal variant applied to its agent".
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): the person's Git host credential is used and never written.
- [📌 REQ-T08-06: Skills and hooks scanned before they are written](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md): the override "passes the neutrality and scan checks of its kind".
- [📌 REQ-T08-07: An agent never confirms a write for the person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md): "An agent never gives `--yes` for the person" (UC-F3-10 A5).

## 🏗️ Technical pages it builds on

- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations): `push_branch` and `open_pull_request`.
- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): the operations of the built adapters that the command calls.
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md): the layout of the overrides folder and the path of an override at the target level.

## 🖥️ Screens touched

- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md): the preview of the proposal has this layout (UC-F3-10).

## 📊 Budgets touched

- [🕶️ Privacy](../../specs/05-non-functional/privacy.md#measure): generated files that hold a user name, an absolute path or a timestamp, 0; what the tool uploads or files is redacted first (NFR-PRIV-05).
- [🔐 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0; actions reserved to a person that an agent credential can take, 0; files written or removed outside the given root, 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** a personal variant that shaped three of the person's tickets, **when** it is proposed to the project and confirmed, **then** a pull request to the development branch holds the override at the project's path and a description with the figures of those three tickets against the others (time, tokens, cost, rework rounds and review findings, with how many tickets each side holds). ([BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
2. **Given** a project override and a company configuration, **when** it is proposed to the company and confirmed, **then** the pull request is on the company's repository, the project is unchanged, and the temporary clone is removed, even on failure. ([BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
3. **Given** `--to engine`, **when** the command runs, **then** nothing is written or pushed, and the proposal (the override, its difference with the engine's template and the figures) and the address of a new issue are printed. ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
4. **Given** an override that removes one of the person's controls, **when** it is proposed, **then** it is refused with the control named and nothing is pushed. ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
5. **Given** no terminal and no `--yes`, **when** the command runs, **then** the preview (target repository and branch, the file, its difference and the figures) is printed, nothing is pushed and the exit code is `1`. ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
6. **Given** an override that shaped no ticket, **when** it is proposed, **then** the figures read "not measured" and the proposal can still be made. ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
7. **Given** a push or a pull request that fails, **when** the command ends, **then** no local branch is left, the cause is named and the exit code is `1`. ([BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
8. **Given** `--dry-run`, **when** the command runs, **then** it stops after the preview, pushes nothing and exits with `0`. ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
9. **Given** a target path that is not valid at the target level, or an override of a key the company locked proposed to the project, **when** it is proposed, **then** it is refused: the first names the path and the level, the second says to propose it to the company. ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
10. **Given** the figures and the proposal, **when** they are printed or written in a pull request, **then** they hold only ticket IDs and their measures, no content of a ticket and no credential. ([BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))
11. **Given** a stand-in host, **when** the acceptance criteria of UC-F3-10 are tested, **then** they pass. ([BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [UC-F3-10](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md))

## 🚫 Out of scope

- The personal level itself, see [T9.49](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- The company level itself, see [T9.48](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The step record itself, see [T9.46](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).

## 🧐 Assumptions

- UC-F3-10, BR-F3-11, REQ-T01-13, REQ-T01-14, REQ-T06-26 and REQ-T06-27 are proposed, waiting for the owner, and the command name `hscaffold override propose` is marked Proposed. The ticket takes them as written.
- The roadmap row's paths name the command, the module and its tests only. The models belong in `model/` and the skill in the command templates (D40), so the plan lists every file it changes outside those paths.
- The specifications give no address of the issue page of Harness-Scaffold's repository, nor where it is configured. The plan proposes one, and the person approves it.
- The specifications do not define "the same period" of the comparison, or the exact measure of rework rounds and review findings. The plan proposes the narrowest definition from the step records.
- The specifications do not fully give how a path in `method.overrides-dir` maps to the path at the project level (REQ-T05-15 gives the neutral agent and skill paths, marked Proposed). A path that cannot be mapped is refused, as UC-F3-10 E2.
- The branch name after `feature/`, the commit message and the pull request title are not given. The plan proposes them.
- The specifications give no exit code for a refusal (E1, E2, E4). The most conservative option is `1`. Exit code `0` for a declined confirmation is shown only in the flowchart of UC-F3-10, and is taken from it.
