# 🎫 T9.64: Release definitions and their check

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.64](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates: the first ticket of every new epic.
- **Epic:** [E9.8](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): optional releases defined in the roadmap, reached when their step is reached, each building its artefacts through the language packs and writing its release note.

## 🔭 What it delivers

- The optional releases page of a project's specifications, `docs/specs/00-vision/roadmap/releases.md` (Proposed path, `release.definitions-file`): one table with the columns `Version`, `Name`, `Reached when` and `Artefacts`, one row per release, sorted by version, as [🗃️ E-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md) defines it.
- The releases page template among the specification templates, as [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md) says of creating the page from them.
- The check of that page in the specification check: each row is validated against the phase pages, the ticket graph and `release.artefacts`, and a refused row is named, as [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md) says.
- `hscaffold release --list` (Proposed): one line per release with its version, name, step, artefacts and state, and the tickets left for a pending one, the state computed from merged work and never stored, as [📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md) and [🗃️ E-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md) say.

## 📚 Features, use cases and business rules

- [📝 UC-F6-10: Define the releases in the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md): "The engine checks the page and shows each release with its state. A project may define none."
- [🗃️ E-F6-05: Release definition](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md): "`hscaffold spec check` and `hscaffold release --list` (Proposed) refuse, naming the row: a version that is not `x.y.z`, used twice, or out of order".
- [📏 BR-F6-10: A release is optional, and reached when its step is reached](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md): "each reached when every ticket of its step (a phase, an epic or a list of tickets) is merged on the development branch".
- [📜 D62: Optional releases defined in the roadmap](../../specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md): "A project may define none, one or several releases in its roadmap."
- [📝 UC-F4-03: Check the specifications](../../specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md): the check that gains the releases page, "exit code 0 and, in plain mode, no output" on success.
- [📏 BR-F4-01: One page per item with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md): a rule [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md) applies.
- [📏 BR-F4-04: Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): an agent drafting rows "invents no version and no step the person did not ask for".

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers, the entity folders and the templates in `conf/templates/<owner>/`.
- [🏗️ I-T01-02: harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): the `release` section, with `definitions-file` and `artefacts` (Proposed).
- [🏗️ REQ-T02-07: A language pack builds a release's artefacts](../../specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md): the declaration of the artefacts a row names, in `release.artefacts`.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the use case it delivers says `hscaffold release --list` prints a table with the terminal kit and has no terminal screen.

## 📊 Budgets touched

- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the check of the same page gives the same verdict, output and exit code on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a sample roadmap of three phases and a page of two releases, **when** `hscaffold spec check` then `hscaffold release --list` run, **then** the check prints nothing and the list shows both, pending, with the tickets left. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
2. **Given** a row whose step names `P7` in a roadmap of three phases, **when** the check runs, **then** it names the row and the ID and exits 1. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
3. **Given** two rows of the same version, versions out of order or a version that is not `x.y.z`, **when** the check runs, **then** it names the rows. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
4. **Given** a row whose step mixes a phase and tickets, or two rows with the same step, **when** the check runs, **then** it names the rows concerned and, for an unknown or mixed step, the ID. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
5. **Given** a row naming an artefact `harness.yaml` does not declare, **when** the check runs, **then** it names the row and the artefact and points to `release.artefacts`. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
6. **Given** a row not released whose version is at or below the last tag, **when** the check runs, **then** it names the row and the tag. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
7. **Given** a release whose step has every ticket merged and no tag, one with a ticket finished but not merged, and one with a ticket closed without anything merged and the rest merged, **when** `hscaffold release --list` runs, **then** they show reached, pending and reached, and nothing starts. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
8. **Given** a release whose tag `v<version>` exists, **when** `hscaffold release --list` runs, **then** it shows released, even if a ticket of its step was reopened. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
9. **Given** no releases page, **when** `hscaffold release --list` runs, **then** it says no release is defined and exits 0, and the project behaves as before. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
10. **Given** a refused page, **when** a ticket runs or the board syncs, **then** nothing else is held, and the report says the page defines no release until fixed. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
11. **Given** a releases page that cannot be read, **when** `hscaffold release --list` runs, **then** it says so, exits 2 and changes nothing else. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))
12. **Given** the same page on Windows, macOS and Linux, **when** it is checked, **then** the verdict is the same. ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md))

## 🚫 Out of scope

- Building a release's artefacts in the language packs, see [T9.65](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The release note, proposing a reached release to the person and the flow to a published release, the release record's changes included, see [T9.66](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).

## 🧐 Assumptions

- The pages this ticket builds on are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items (the page path, `release.definitions-file`, `release.artefacts`, `release --list`): they are built as written.
- The last tag is needed to refuse a low version and to show `released`, but [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md) both reads it through the Git host adapter (main flow) and says the check adds no call to the git host (Proposed): the most conservative option is to read the tags of the local repository, with no call to the host.
- The address of the host release shown for a `released` row (alternative flow 4) needs a host call and the release record: it is left to [T9.66](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The `releasing` and `failed` states come from release records and runs that the roadmap gives to T9.66: this ticket shows `pending`, `reached` and `released`, from merged work and tags.
- The roadmap's paths for this ticket name no configuration model nor command file, while `release.definitions-file` and `release.artefacts` are not yet in `src/hscaffold/model/core/config/` and `--list` belongs to the existing `hscaffold release` command: the ticket adds only what the check and the list need there, and T9.65, which runs at once, shares the reading of `release.artefacts`.
- `hscaffold spec new releases` and `release --list --json` are Proposed in the use case and not named by the roadmap row: they are left out.
