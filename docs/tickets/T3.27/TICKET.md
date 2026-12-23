# 🎫 T3.27: Packs from a Git repository, versioned, signed and pinned

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.27](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.6 Packs, upgrades and approvals](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): packs from a Git repository, the generic language pack, the three-way merge of an overridden managed file, and every write approved by the person

## 🔭 What it delivers

- One mechanism for workflow, agent, rule and language packs and catalogues: fetch a pack from a Git repository at a version, in `src/hscaffold/registry/source/`, as [REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) and [UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md) state.
- The check of the pack's signature and of its `engine` range, a bad signature being reported and the pack not installed.
- The pin and the lock: each pack's kind, name, source, version, signature and hash kept in the lock, as [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) states, with its models in `src/hscaffold/model/registry/source/`.
- The pack found by the registry, beside the entry points that stay, as [I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) names.
- The tests in `tests/registry/source/`, run against a local Git repository that stands in for the source.

## 📚 Features, use cases and business rules

- [📝 UC-F3-09 Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)
- [🗃️ E-F3-04 Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📌 REQ-T01-07 Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [📏 BR-F3-08 Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📏 BR-F3-02 An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T01-07 Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): the statement, the nine criteria and the measure of the ticket, with its tests in `tests/registry/source/`.
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the registry the fetched packs are found through, named by the roadmap row.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `registry/` holds the discovery of packs and adapters, and a pack is data the engine never imports from another pack.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the fetch, the signature check, the pin and the lock in the registry; the preview of UC-F3-09 has the layout of S-F3-01, which another ticket builds.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second install of the same pin gives the same bytes and the same hash, and a failed write leaves the lock listing only what is in the store.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): no credential in `harness.yaml`, the lock file or a log, and no pack code run by the engine.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the three systems (REQ-T01-07, "Tests").

## ☑️ Acceptance criteria

1. **Given** a signed pack in a local Git repository at a version, **when** it is installed and confirmed, **then** it is in the pack store, pinned, and the lock holds its kind, name, source, version, signature and hash, and the registry finds it. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
2. **Given** a fetched pack, **when** the preview is shown, **then** it lists the pack's name, kind, version, source and files, and nothing is written until the person confirms. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
3. **Given** a pack whose signature does not verify, **when** it is installed, **then** the bad signature is reported and named and the pack is not installed. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
4. **Given** an unsigned pack, **when** the person confirms it by name in the preview, **then** it is installed and the lock records it as `unsigned`. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
5. **Given** a pack whose `engine` range excludes the engine, **when** it is installed, **then** it is refused and the message names the range and the engine's version. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
6. **Given** a workflow pack that names a provider, a tool or a model, **when** it is installed, **then** it is refused. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
7. **Given** no version, **when** a pack is added, **then** the pin written is an exact version, never "latest". ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
8. **Given** the same pin installed twice, **when** the lock is read, **then** both installs have the same content hash. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
9. **Given** a pin changed back to the previous version, **when** the update is confirmed, **then** the previous content is restored. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
10. **Given** a failed write, **when** the command ends, **then** the lock lists only what is really in the store and the temporary folder is removed. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
11. **Given** a Git source that needs credentials, **when** it is fetched, **then** the person's own Git credentials are used and no token is in `harness.yaml`, the lock or a log. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
12. **Given** a project with no `packs` key, or a package that declares an entry point, **when** it runs, **then** it behaves as before and the existing tests pass unchanged. ([📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [📝 UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))

## 🚫 Out of scope

- The generic language pack, see [T3.28](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The three-way merge of an overridden managed file, see [T3.29](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- Every write approved by the person and never into the engine's own repository, see [T3.30](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The choice of rule packs of a project, see [T3.26](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The scan of the skills and hooks a pack would write, see [REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md).

## 🧐 Assumptions

- The command names (`hscaffold pack add`, `hscaffold pack remove`), the `packs` key of `harness.yaml`, the kind names, the lock file name and place (`hscaffold.lock`), the pack store (`.hscaffold/packs/`) and the field names of the lock are Proposed in UC-F3-09 and E-F3-04; this ticket takes them as written there, to be confirmed by the owner.
- The signature scheme is not named by the specifications (E-F3-04 shows `ed25519:...` only as an example); the most conservative option is taken, a signature checked against a key the person trusts, and the choice is flagged for the reviewer.
- The roadmap row names the fetch, the signature check, the pin and the lock; the preview and the confirmation are taken from UC-F3-09 as the way a pack is installed here, the layout of the preview being S-F3-01, which is not built by this ticket.
- The paths are those of the roadmap row (`src/hscaffold/registry/source/`, `src/hscaffold/model/registry/source/`, `tests/registry/source/`).
- Rollback, removal and the update of a pack (UC-F3-08) are taken as far as REQ-T01-07 criterion 6 and the E-F3-04 lifecycle state them; the command that updates a pack is not part of this ticket.
