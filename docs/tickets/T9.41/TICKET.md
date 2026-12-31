# 🎫 T9.41: The pack index and pack licences

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.41](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates (sprints are ordering groups): every new epic starts, seven tickets of extensibility among them
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the engine extensible at every level, the pack index among its pieces

## 🔭 What it delivers

- Pack names resolved through the pack indexes of `packs.index` (Proposed name), as [REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md) states.
- A pack index read from one file in a Git repository, signed by a Git tag, mapping each pack name to its source, as [REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md) states.
- The optional `licence` and `homepage` of a pack manifest (Proposed names), shown in the preview and recorded in the lock, never enforced, as [D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) states.
- The index and its tag recorded in the lock beside the pin, as [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) states.
- Tests with two local signed indexes in `tests/extension/registry/source/`, as the [roadmap row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-11: The pack index and pack licences](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md): the registry a pack name is resolved through "must be a **pack index**: one file in a Git repository, signed by a Git tag, that maps each pack name to its source".
- [📌 REQ-T01-07: Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): an index that does not verify "is refused as an unsigned pack is" (REQ-T01-11 criterion 3).
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "The pack index is a signed file in a Git repository, and a pack states its licence: the engine shows and records the licence, never enforces one".
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock fields `licence` and `index`.
- [📝 UC-F3-09: Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md): "or the same by name from the registry", the flow a resolved name goes on with.
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): the preview and confirmation a licence change goes through (REQ-T01-11 criterion 7).
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets none of the new keys behaves as today.

## 🏗️ Technical pages it builds on

- [🔌 I-T01-02 harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `packs` holds the sources, the pins "and `packs.index`, the pack indexes names are resolved through".
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations): `fetch` takes "a Git repository or a name resolved through the pack index", and `pins` reads the lock.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the pack sources of the registry and no front end, and builds no screen page.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0.

## ☑️ Acceptance criteria

1. **Given** `packs.index`, a list of Git URLs each with a pinned tag, **when** a pack is named without a URL, **then** the name is resolved in those indexes in order, the first that holds it wins, and the index and its tag are recorded in the lock beside the pin. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), [UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
2. **Given** no `packs.index`, **when** a pack is named without a URL, **then** the command refuses, names the key and the URL form, and writes nothing, the engine shipping no default index. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md))
3. **Given** an index, **when** it is read, **then** each entry holds a kebab-case `name` unique in the index, `kind`, `source` (a Git URL), `owner`, and optionally `licence`, `homepage` and `withdrawn` with a reason. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md))
4. **Given** an index whose tag does not verify against the person's Git trust, **when** it is read, **then** it is refused as an unsigned pack is, and no name is resolved from it. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md))
5. **Given** any command of the engine, **when** it uses an index, **then** it writes nothing to the index's repository: a name is published by a reviewed pull request to it. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md))
6. **Given** an entry marked `withdrawn`, **when** `pack add` resolves it, **then** it is refused with the reason. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
7. **Given** a project that pinned a pack whose entry is now `withdrawn`, **when** `hscaffold doctor` runs, **then** it warns with the reason and changes nothing. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md))
8. **Given** a pack whose manifest states `licence` (an SPDX identifier, or `proprietary` with a URL to its terms) and `homepage`, **when** the preview of `pack add` or `pack update` is shown, **then** both are shown with the source and the lock records the licence; a pack that states none is shown as `licence: not stated`. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md))
9. **Given** a pack whose licence changed between two versions, **when** `pack update` shows its preview, **then** the change is shown and asked about before anything is written. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md))
10. **Given** a pack in a private repository, **when** it is fetched, **then** the person's own Git credentials are used, and the engine never stores, checks or reports an entitlement. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md), [UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
11. **Given** two local Git indexes with signed tags, **when** the tests run on Windows, macOS and Linux, **then** they pass: a name from the first, a name only in the second, an unsigned index, a withdrawn entry, a pack with and without a licence, and a licence change. ([REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md))
12. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today and its existing tests pass unchanged. ([REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- Pack kinds for skills, hooks and MCP servers, see [T9.47](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).
- Layered packs that extend another, see [T9.45](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The company level named by `extends`, see [T9.48](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- A licence or entitlement check, and a pack marketplace run by the engine, ruled out by [D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).
- Publishing an engine index, which is the maintainers' choice, see [REQ-T01-11](../../specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md).

## 🧐 Assumptions

- REQ-T01-11 is proposed, waiting for the owner: the names `packs.index`, `licence` and `homepage`, the `proprietary` form and the absence of a default index are Proposed. The ticket takes them as written.
- The roadmap row says "each entry signed", while REQ-T01-11 signs the index file by a Git tag and gives an entry no signature of its own. The ticket takes the requirement: an entry is signed by the tag of its index.
- The specifications name no file name or file format for the index. The plan proposes one, YAML with kebab-case keys as the other files the engine reads, and the person approves it.
- The roadmap row's paths name no `command/`, `module/` or `conf/` folder, but criteria 7 to 9 need `doctor` to warn and the previews of `pack add` and `pack update` to show the licence. The plan lists any file it changes outside those paths.
- The specifications do not say which commands `pack update` covers for each pack kind. The ticket takes it as the existing update and preview flows of pinned packs, and adds no command.
- The harness configuration model holds no `packs` key today, so the ticket adds only what `packs.index` needs, under `model/core/config/harness/`.
