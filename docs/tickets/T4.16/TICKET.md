# 🎫 T4.16: Skills and hooks scanned before they are written

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.16](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), no fixed dates (sprints are ordering groups): The keyring and the two interfaces, with GitHub first
- **Epic:** [E4.1 Credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): a credential store on the OS keyring, overridden by environment variables, with no token in files or logs, and the scan of skills and hooks before they are written

## 🔭 What it delivers

- A scan of every generated or imported skill and hook, before it is written, for the commands it runs, its network access and its secrets, as [REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) states. The code is in `src/hscaffold/managed/scans/` and `src/hscaffold/managed/generations/`, with its tests in `tests/managed/scans/`.
- Each finding turned into a question that names the file and the line, with the recommended option first, shown in the preview, as [REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) states.
- With no terminal, the findings printed as warnings, a finding never refusing a write nor changing an exit code, and the person's answer applied only with their approval, as [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and [BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) state.

## 📚 Features, use cases and business rules

- [📌 REQ-T08-06 Skills and hooks scanned before they are written](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📜 D46 The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [📜 D49 Nothing is written without the person's approval, nor into the engine's own repository](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/managed/` holds the templates, rendering, manifest, overrides and drift (T7), where the scans and the generations of this ticket sit.
- [📌 REQ-T08-06 Skills and hooks scanned before they are written](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md): its statement, six criteria and measure are the ticket's.

## 🖥️ Screens touched

- ➖ No screen: the findings are questions shown in the upgrade preview (screen S-F3-01, Upgrade preview), which this ticket does not build.

## 📊 Budgets touched

- [🔐 Security](../../specs/05-non-functional/security.md#measure): what reads must not run, so the scan reads files and never runs a skill or a hook (NFR-SEC-06), and no output holds a secret, so a finding names the file and the line and never quotes the secret (NFR-SEC-02).

## ☑️ Acceptance criteria

1. **Given** a generated or imported skill or hook, **when** it is about to be written, **then** it is scanned for the commands it runs, for network access and for secrets. ([📌 REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), [📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md))
2. **Given** a fixture skill that runs `curl` to a host, one that reads a secret and a clean one, **when** they are scanned, **then** the first two are each shown as a question naming the file and the line, with the recommended option first, and the clean one is written. ([📌 REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), [📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md))
3. **Given** no terminal, **when** a finding is raised, **then** it is printed as a warning in the report and the exit code is unchanged. ([📌 REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
4. **Given** a finding, **when** it is raised, **then** it never refuses a write on its own. ([📌 REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
5. **Given** the person's answer to a finding, **when** it is applied, **then** it is applied only with their approval. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📜 D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md))
6. **Given** the skills and hooks the engine ships, **when** the scan runs on them, **then** it finds nothing its tests have not listed as accepted. ([📌 REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), [📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md))
7. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today and its existing tests pass as they are. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📌 REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md))

## 🚫 Out of scope

- The credential store, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The upgrade preview screen that shows the questions, see [P3](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).
- The hook that refuses an agent's `--yes`, see [REQ-T08-07](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), ticket T3.30.

## 🧐 Assumptions

- The roadmap row names no use case or business rule; BR-F3-08 and D47, which [REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) cites for the approval and the no-refusal, are linked.
- [`docs/technical/`](../../technical/README.md) holds no design page for the scan; the repository layout and the requirement are the technical pages.
- REQ-T08-06 is Proposed and its priority is Should; the ticket builds it as the roadmap row says.
- The roadmap names no finding kinds beyond commands run, network access and secrets; no others are added.
- The sample for criterion 2 is the roadmap's fixtures; the exact `curl` host and secret pattern are left to the plan.
- The order of the questions in the preview and their wording are not fixed by the specifications, and the preview itself is built elsewhere.
