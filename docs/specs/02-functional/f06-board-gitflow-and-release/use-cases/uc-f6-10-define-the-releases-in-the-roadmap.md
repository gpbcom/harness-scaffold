🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-10 Define the releases in the roadmap

# 📝 UC-F6-10 Define the releases in the roadmap

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A product owner or a team lead writes, in the roadmap of the project's specifications, the releases they plan: each
with its version, its name, the step of the roadmap that reaches it and the artefacts it produces. The engine checks
the page and shows each release with its state. A project may define none.

## 👤 Personas

- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)
- [👤 U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), who declares the artefacts in
  `harness.yaml`

## 🎯 Goal

Everyone sees which release each phase, epic or set of tickets leads to, and the engine knows when each is reached and
what it must build ([D62](../../../06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)).

## ⚡ Trigger

The person writes or changes the page `docs/specs/00-vision/roadmap/releases.md` (Proposed path), by hand or through
an agent they ask, then runs `hscaffold spec check` or `hscaffold release --list` (Proposed).

## ⏰ Frequency

Once when the roadmap is written, then whenever the roadmap's phases or the plan of releases change: a few times per
phase.

## 🛫 Preconditions

- The roadmap has its phase pages and its ticket graph ([UC-F6-01](uc-f6-01-create-the-board-from-the-roadmap.md)).
- For a release that names artefacts, `release.artefacts` of `harness.yaml` declares them
  ([REQ-T02-07](../../../03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)).

## 🛬 Postconditions

- **Succeeded:** the page holds one row per release, the check prints nothing, and `hscaffold release --list` shows each
  with its state ([E-F6-05](../data/e-f6-05-release-definition.md)).
- **Failed:** the check names each refused row; until it is fixed the page defines no release, and nothing else of the
  engine is held.

## 👣 Main flow

1. The product owner opens `releases.md` beside the phase pages, or creates it from the specification templates
   (Proposed: `hscaffold spec new releases`).
2. They write one row per release: `1.0.0`, `First public release`, reached when `P3`, artefacts `pypi-package`.
3. The platform engineer declares `pypi-package` in `release.artefacts` of `harness.yaml`: kind `package`, the Python
   pack and its folder, published to `pypi`, its `credential-key`.
4. The person runs `hscaffold spec check`: the engine reads the page with the phase pages and the ticket graph, checks
   each row ([E-F6-05](../data/e-f6-05-release-definition.md)), and prints nothing.
5. The person runs `hscaffold release --list`: one line per release with its version, its name, its step, its
   artefacts and its state, and for a pending one the tickets left.
6. The change goes to the development branch through the project's own flow, as any page of the specifications.

## 🛤️ Alternative flows

1. At step 1, the person asks an agent to propose the rows: it reads the roadmap, writes a draft and the person
   changes and keeps it. The agent invents no version and no step the person did not ask for
   ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
2. At step 2, a release is reached by a list of tickets: `T4.03, T4.07`.
3. At step 2, a release names no artefact: it defaults to every artefact declared, or to the note and the tag alone
   when none is declared; `none` asks for the note and the tag only.
4. At step 5, a release whose version is already tagged shows `released`, with the address of its host release.
5. The project removes the page: no release is defined any more, and `hscaffold release` works as before.

## 🚨 Error flows

1. At step 4, a version is not `x.y.z`, used twice or out of order: the row is named with its line.
2. At step 4, a step names an ID the roadmap does not hold, or mixes a phase and tickets: the row and the ID are named,
   with the closest IDs.
3. At step 4, two rows have the same step: both are named.
4. At step 4, an artefact name is not declared in `harness.yaml`: the row and the name are named, and the message
   points to `release.artefacts`.
5. At step 4, a row not released has a version at or below the last tag: the row and the tag are named.
6. At step 5, the page cannot be read: the command says so, exits 2, and nothing else of the engine changes.

## 📏 Business rules

- [📏 BR-F6-10](../business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)
- [📏 BR-F6-11](../business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)
- [📏 BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [📏 BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)

## 🗃️ Entities

- [🗃️ E-F6-05](../data/e-f6-05-release-definition.md): written by the person, read and checked.
- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md): the tickets of each step, read.
- [🗃️ E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md): `release.artefacts`, read.

## 🎛️ Commands and configuration

- `hscaffold spec check`, `hscaffold release --list [--json]` (Proposed), `hscaffold spec new releases` (Proposed).
- `release.definitions-file`: `docs/specs/00-vision/roadmap/releases.md` by default (Proposed).
- `release.artefacts`: the artefacts of the project (Proposed).

## 📁 Files written

- `docs/specs/00-vision/roadmap/releases.md`, by the person or the agent they ask. The engine writes nothing in this use
  case, but the page from its template with alternative flow 1 of step 1.
- Nothing in the user's scope.

## 🪛 Adapters involved

The language packs, to check that an artefact of kind `package` names a pack the project has
([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)). The Git host
adapter, to read the last tag. No project-management adapter: the page is in the files
([REQ-T04-06](../../../03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)).

## 🤖 AI involvement

An agent may draft the rows the person asks for, from the roadmap. It never chooses a version or a step on its own,
and never starts a release.

## 🖥️ Terminal screens

None: `hscaffold release --list` prints a table with the terminal kit, in colour on a terminal and plain in a pipe
([T9](../../../03-technical/t09-terminal-experience/README.md)).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person writes releases.md"] --> B["Declare the artefacts in harness.yaml"]
    B --> C["hscaffold spec check"]
    C -->|"Version not x.y.z, twice or out of order"| E1["Error: name the row"]
    C -->|"Unknown ID or mixed step"| E2["Error: name the row and the ID"]
    C -->|"Two rows on one step"| E3["Error: name both rows"]
    C -->|"Artefact not declared"| E4["Error: point to release.artefacts"]
    C -->|"Version at or below the last tag"| E5["Error: name the row and the tag"]
    C --> D["Check prints nothing"]
    D --> F["hscaffold release --list"]
    F -->|"Page unreadable"| E6["Error: exit 2, nothing else held"]
    F --> G["One line per release with its state"]
    G --> H["Change merged through the project's flow"]
    A -.->|"Page removed"| Z["No release defined, release works as before"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Product owner
    participant H as hscaffold
    participant E as Engine
    participant L as Language packs
    participant G as Git host adapter
    P->>P: write releases.md
    P->>H: spec check
    H->>E: read the phase pages, the ticket graph and releases.md
    E->>L: the packs of each package artefact
    L-->>E: declared
    E->>G: the last tag
    G-->>E: v0.9.0
    E-->>H: no problem
    P->>H: release --list
    H->>E: state of each release
    E-->>H: versions, steps, artefacts, states
    H-->>P: table
```

## ☑️ Acceptance criteria

1. Given a sample roadmap of three phases and a page of two releases, when `hscaffold spec check` runs, then it prints
   nothing and `hscaffold release --list` shows both, pending, with the tickets left.
2. Given a row whose step names `P7` in a roadmap of three phases, when the check runs, then it names the row and the
   ID, and exits 1.
3. Given two rows of the same version, or versions out of order, when the check runs, then it names the rows.
4. Given a row naming an artefact `harness.yaml` does not declare, when the check runs, then it names the row and the
   artefact.
5. Given no page, when `hscaffold release --list` runs, then it says no release is defined and exits 0.
6. Given a refused page, when a ticket runs or the board syncs, then nothing else is held, and the report says the page
   defines no release until fixed.
7. Given the same page on Windows, macOS and Linux, when it is checked, then the verdict is the same.

## 🎚️ Non-functional notes

- The page is read like the phase pages, at each question, so a change is seen at once.
- The check reads only the releases page, the roadmap pages and the ticket graph, so it adds no call to the git host (Proposed).
- No credential is in the page or in `harness.yaml`: an artefact names its secret by `credential-key` only
  ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📝 Related use cases

After: [UC-F6-11](uc-f6-11-make-a-release-when-its-step-is-reached.md). Beside it:
[UC-F6-01](uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F6-06](uc-f6-06-release-a-version.md),
[UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md).

## ❓ Open questions

None.

---

⬅️ [UC-F6-09 Fix a pull request's simple comments](uc-f6-09-fix-a-pull-request-s-simple-comments.md) · ⬆️ [Up](README.md) · ➡️ [UC-F6-11 Make a release when its step is reached](uc-f6-11-make-a-release-when-its-step-is-reached.md)
