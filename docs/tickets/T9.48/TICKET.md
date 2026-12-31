# 🎫 T9.48: A company level, by source

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.48](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S29](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29), no fixed dates (sprints are ordering groups): the pull request watch and the sorting of comments, the company level, the sandbox, and the flow from a reached step to a published release
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the engine extensible at every level, the company level among its pieces

## 🔭 What it delivers

- A company configuration named by the optional `extends` key of `harness.yaml`, a Git URL at an exact version, read from the pack store with its signature and hash checked against the lock, as [REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) criterion 1 states.
- The keys a company configuration may hold and its `locked` list, and the resolution under the project's own keys and overrides, as [REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) criteria 2 to 4 state.
- The refusal of a company configuration that removes or weakens a control, as [BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md) states.
- The report of a newer version by `hscaffold doctor`, and `hscaffold company update` (Proposed name), as [REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) criterion 6 states.
- The wizard question of `hscaffold init` and `hscaffold adopt` about a shared configuration, as [REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md) criterion 7 states.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-13: A company level, by source](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md): "`harness.yaml` must accept an optional key `extends` (Proposed) that names a **company configuration**".
- [📏 BR-F3-11: No level weakens a control, and a locked key stays locked](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md): "The levels apply in this order, each over the one before: the engine's defaults, the company configuration, the project".
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "A company level, by source not by server".
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock's `kind` holds `company`.
- [📝 UC-F3-02: Customise a managed file through an override](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md): the override the company level applies under the project's.
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): "A pack may add checks, never remove one".
- [📏 BR-F9-05: The shared configuration changes only through a pull request](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md): how a company update reaches the project.
- [📌 REQ-T01-07: Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): the company configuration is "fetched, verified and pinned in the lock like a pack" (REQ-T01-13, statement).
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): a company configuration that would remove or weaken a person-only action is refused (REQ-T01-13 criterion 5).

## 🏗️ Technical pages it builds on

- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `extends` is "The company configuration the project extends, a Git URL at an exact version (Proposed)".
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md): how `replace` and `extend` overrides are laid out and merged.
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations): `fetch` and `pins`, which read, check and compare a pinned source.
- [🏗️ Configuration](../../technical/configuration.md#top-level-keys): the `HarnessConfig` model of `harness.yaml` and its top-level keys, which gain `extends`.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the configuration, the pack source, the override merge, the wizard and a command, and no front end, and the roadmap row names no screen page.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0; files written or removed outside the given root, 0.

## ☑️ Acceptance criteria

1. **Given** `extends: <git-url>@<version>` in `harness.yaml`, **when** any command reads the configuration, **then** the company configuration is read from the pack store at that version, its signature and its hash checked against the lock under kind `company`, and a version that is a range or "latest" is refused. ([REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md))
2. **Given** a company configuration, **when** it is read, **then** it holds only shared keys of `harness.yaml`, an overrides folder and `locked`, and never `project`, `team` or a credential, and a key it may not hold is refused with the key and the file. ([REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md))
3. **Given** a key set by the company and by the project, **when** the configuration is resolved, **then** the project's value wins, but for a key in `locked`, where `hscaffold doctor` and every command that reads the configuration refuse the project's value and name the key and the company source. ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md))
4. **Given** an override in the company's overrides folder, **when** a managed file is rendered, **then** it is applied when the project has none; when the project has one, its `replace` override wins whole and its `extend` override is applied on top of the company's result, and the manifest records both paths and hashes. ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [UC-F3-02](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md))
5. **Given** a company configuration that would remove or weaken one of the person's controls or a person-only action, such as turning the plan approval off, **when** it is read, **then** it is refused, while a company pack that adds a gate is allowed. ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md))
6. **Given** a newer signed tag in the company's repository whose `engine` range fits, **when** `hscaffold doctor` runs, **then** it says so; **when** `hscaffold company update` runs, **then** it shows the change of every resolved key and rendered file and writes nothing until the person confirms, the change reaches the project through a pull request, and the rollback is the previous pin. ([REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), [BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md))
7. **Given** `hscaffold init` or `hscaffold adopt`, **when** the wizard runs, **then** it asks whether the company has a shared configuration and, given its URL, writes `extends` with the newest fitting version after the preview. ([REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md))
8. **Given** no `extends`, **when** any command runs, **then** the project behaves as today. ([REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md))
9. **Given** a local Git repository holding a signed company configuration that two sample projects extend, **when** the tests run on Windows, macOS and Linux, **then** the criteria above and the company examples of BR-F3-11 pass: a company pin and override reach both projects, a project key wins when unlocked and is refused when locked, and a project with no `extends` is unchanged. ([REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md), [BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md))

## 🚫 Out of scope

- The personal level, on one's own tickets, see [T9.49](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- Proposing an override upwards, to the company included, see [T9.52](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- Domains and programmes over several repositories, left open by [REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md).

## 🧐 Assumptions

- REQ-T01-13 and BR-F3-11 are proposed, waiting for the owner: `extends`, the kind `company` and the name `hscaffold company update` are marked Proposed. The ticket takes them as written.
- The specifications give no file name or layout of the company repository, no place for its overrides folder and no syntax for the key paths of `locked`. The plan proposes them, and the person approves them.
- The roadmap asks for the examples of BR-F3-11 to pass, and its examples of a personal variant, a personal workflow pack and a personal setting need the personal level of T9.49. The ticket takes the examples that need only the engine, company and project levels.
- The specifications do not settle a company update or a wizard answer with no terminal. The ticket takes the most conservative option: without the person's confirmation, nothing is written.
- I-T01-01 names no `company update` command, and I-T01-03 names no `company` kind for `fetch`. The ticket takes REQ-T01-13 as the source of both.
- The roadmap row's paths name no `doctor` module, no manifest folder and no registry source model, which criteria 1, 4 and 6 may need. The plan lists any file it changes outside those paths.
