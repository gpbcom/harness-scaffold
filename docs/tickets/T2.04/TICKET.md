# 🎫 T2.04: Several packs in one repository

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.04](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06), no fixed dates (sprints are ordering groups): the language packs and the interview skill
- **Epic:** [E2.1 Language packs](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the pack interface, the Python pack, the TypeScript pack and several packs in one repository

## 🔭 What it delivers

- A project that lists several packs in `languages`: each pack owns its own folders, as [REQ-T02-04](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md) states.
- The files of every pack generated and listed in one manifest, each file once with the pack that owns it, as [E-F3-01](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) describes.
- A file claimed by two packs refused before anything is written, naming both packs and the file, as [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) lists for `skeleton`.
- Code in `src/hscaffold/packs/` and `src/hscaffold/managed/`, with its tests in `tests/packs/`, as [Repository layout](../../specs/03-technical/repository-layout.md) places them.
- Single-pack projects unchanged, whatever the answer to [Q7](../../specs/07-questions/q7-several-language-packs-in-one-project.md).

## 📚 Features, use cases and business rules

- [📌 REQ-T02-04 Several packs in one repository](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)

## 🏗️ Technical pages it builds on

- [⚙️ T2 Language packs](../../specs/03-technical/t02-language-packs/README.md): the technical capability that holds REQ-T02-04 and I-T02-01.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `packs/` holds one folder per pack, `managed/` the manifest, and "a pack or an adapter imports the engine's interfaces, never another pack or adapter".

## 🖥️ Screens touched

- ➖ No screen: the ticket builds pack and manifest code of a command line engine, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#statement): the same files and the same bytes on Windows, macOS and Linux, and two paths that differ only by case reported as a clash (NFR-PLAT-01, NFR-PLAT-03).

## ☑️ Acceptance criteria

1. **Given** a `harness.yaml` with the Python and the TypeScript packs, **when** the generation runs, **then** both skeletons are generated, each in its own folders, and each passes its own commands. ([📌 REQ-T02-04](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
2. **Given** two packs that claim the same file, **when** the generation plans its files, **then** it stops before writing, names both packs and the file, and exits 2. ([📌 REQ-T02-04](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
3. **Given** the generated files of both packs, **when** the manifest is read, **then** it lists every file once with the pack that owns it. ([📌 REQ-T02-04](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md), [🗃️ E-F3-01](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md))
4. **Given** a project that lists one pack, **when** it runs, **then** nothing of this ticket changes its behaviour. ([📌 REQ-T02-04](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md), [📜 D3](../../specs/06-decisions/product/d3-language-packs.md))
5. **Given** a pack module, **when** it is scanned, **then** it imports no other pack. ([🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [📌 REQ-T02-04](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md))

## 🚫 Out of scope

- The done check that runs only the checks of the pack a change touches (criterion 4 of REQ-T02-04, Proposed), see [P5 Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- `hscaffold adopt` on a mixed repository (criterion 5 of REQ-T02-04), see [P7](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md).
- The pack interface, the Python pack and the TypeScript pack themselves, see [T2.01](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06), [T2.02](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06) and [T2.03](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The wizard step that asks for the languages, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).

## 🧐 Assumptions

- [❓ Q7](../../specs/07-questions/q7-several-language-packs-in-one-project.md) is open, so several packs in one project is a proposal: the ticket builds it behind the pack interface and keeps single-pack projects unchanged, as the phase's risks say.
- The folders each pack owns (`backend/` and `frontend/`) are Proposed in REQ-T02-04, so the ticket takes them as defaults and does not fix them as a rule.
- The roadmap names no business rule or use case for this ticket, so the criteria cite REQ-T02-04, I-T02-01 and E-F3-01.
- The exit code 2 for a clash follows REQ-T02-04's criterion 2.
- The roadmap row names no budget: the ticket takes the cross-system and case-clash measures of the platforms page because its tests run on the three systems.
- The criteria on the done check (criterion 4 of the requirement, Proposed) and on `adopt` (criterion 5) belong to other phases, so they are left out.
- No PLAN of the T2.01 pack interface exists yet, so the names of the registry and the models are those Proposed in I-T02-01.
