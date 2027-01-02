# 🎫 T2.01: Language pack interface

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.01](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06), no fixed dates (sprints are ordering groups): the two packs, their combination and the interview
- **Epic:** [E2.1 Language packs](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the pack interface, the Python pack, the TypeScript pack and several packs in one repository

## 🔭 What it delivers

- The interface of I-T02-01 in `src/hscaffold/packs/`: the skeleton, the toolchain commands (`install`, `format`, `lint`, `typecheck`, `test`), the CI steps, the agents' instructions and the hook commands a pack declares, as [I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations) lists them.
- A pack registered through the registry of P0 in `src/hscaffold/registry/`, found through the entry-point group `hscaffold.language_packs`, as [I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations) states.
- The contract suite in `tests/contracts/`, run on every pack, with a fake pack that passes and fakes that each miss one operation, as [REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md#tests) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `packs/` holds the packs, `registry/` the discovery through entry points, "a pack or an adapter imports the engine's interfaces, never another pack or adapter", and templates live in the pack's `templates/` folder.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#tests): `tests/contracts/` runs one suite on every registered pack, and a fake pack that misses an operation fails by name.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an interface and its contract tests in a command line engine, and no front end.

## 📊 Budgets touched

- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure): a language is added by a pack found through the registry, the engine holds no language name, and a contract suite runs on every pack (NFR-MAINT-02, NFR-MAINT-03).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract tests run on Windows, macOS and Linux (NFR-PLAT-09).

## ☑️ Acceptance criteria

1. **Given** a fake pack that implements every operation of the interface, **when** the contract suite runs, **then** it passes. ([📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
2. **Given** a pack that lacks an operation of the interface, **when** the contract suite runs, **then** it fails and names the missing operation. ([📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
3. **Given** a test package that declares a pack through an entry point of the group `hscaffold.language_packs`, **when** it is installed, **then** the registry finds it with no change to the engine. ([📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md))
4. **Given** the engine's source, **when** it is searched for a language name (`python`, `typescript`), **then** none is found outside the packs, the tests and the documentation. ([📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md))
5. **Given** any pack, **when** its imports are read, **then** it imports the engine's interfaces and no other pack. ([📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [📌 REQ-T01-06](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md))
6. **Given** a pack that declares a toolchain command, **when** the command is read, **then** it is a command line with its working folder, and the engine, not the pack, runs it. ([📌 REQ-T02-01](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
7. **Given** a pack and one input, **when** an operation is called twice, **then** it gives the same answer, and `skeleton` writes only inside the pack's folders. ([🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))

## 🚫 Out of scope

- The Python pack, see [T2.02](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The TypeScript pack, see [T2.03](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- Several packs in one repository and the clash of two packs on one file, see [T2.04](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- Variants of a pack, see [REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md).
- The listing of "found, no pack" by `hscaffold adopt`, see [P7](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md).

## 🧐 Assumptions

- The names of the models (`PackDescription`, `ToolchainCommand`, `SkeletonFile`, `PackSetting`, `CodeItem`) and of `SELanguagePackError` are Proposed in I-T02-01; the ticket follows them.
- The roadmap row names no use case or business rule, so the criteria cite the requirement and the interfaces that state each behaviour.
- The registry of P0 already exists in `src/hscaffold/registry/`; the ticket registers the kind `language-pack` with the contract of I-T02-01 and does not rebuild the registry.
- The interface version of the first release is taken as `1` (I-T01-03 says "a string such as `1`", Proposed).
- The five-operation list of the roadmap row (skeleton, commands, CI steps, agents' instructions, hook commands) is a subset of the eleven operations of I-T02-01; the ticket builds the interface with every operation of the page, since the contract suite must name each missing one.
- "Passes on the three systems" is judged by CI (NFR-PLAT-09), not by this ticket.
