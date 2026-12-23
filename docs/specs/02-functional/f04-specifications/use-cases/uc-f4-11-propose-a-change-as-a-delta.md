🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-11 Propose a change as a delta

# 📝 UC-F4-11 Propose a change as a delta

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md) or a [U02](../../../01-users/personas/u02-developer.md) who chose it proposes a change of the specifications as a delta: ADDED, MODIFIED and REMOVED items against the living pages, checked, merged into them when the ticket is done, and archived. In-place editing stays the default ([BR-F4-11](../business-rules/br-f4-11-in-place-editing-stays-the-default.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

A change is read and reviewed apart from the living specifications, and merged into them only when its ticket is done.

## ⚡ Trigger

`hscaffold spec change new <ticket>`, `check`, `merge` and `archive` (Proposed names), when `specs.change-format: delta` (Proposed) is set. Phase P3 (T3.37).

## ⏰ Frequency

Once per ticket that changes the specifications, in a project that chose deltas.

## 🛫 Preconditions

- `specs.change-format` is `delta`. Its default is `in-place`, and then these commands refuse with a message naming the key ([BR-F4-11](../business-rules/br-f4-11-in-place-editing-stays-the-default.md)).
- The ticket exists.

## 🛬 Postconditions

- **Succeeded:** the living pages carry the change, and the proposal is archived ([E-F4-05](../data/e-f4-05-change-proposal.md)).
- **Failed or refused:** the living pages are unchanged and the proposal stays open.

## 👣 Main flow

1. The person runs `hscaffold spec change new T2.13`. The engine writes the proposal with the sections ADDED, MODIFIED and REMOVED.
2. The person (or an agent) lists each item with its ID: a new page under ADDED, the new text of an existing page under MODIFIED, a withdrawn page under REMOVED.
3. `hscaffold spec change check` verifies that each MODIFIED and REMOVED ID exists, that each ADDED ID is free ([BR-F4-02](../business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)), and runs the checks of [UC-F4-03](uc-f4-03-check-the-specifications.md) and [UC-F4-08](uc-f4-08-check-the-wording-and-terminology-of-a-change.md) on the result as if merged.
4. When the ticket is done, `hscaffold spec change merge` shows the preview of the pages it would create, change and withdraw ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
5. The person confirms.
6. The engine writes the pages, the Contents rows and the footers, and runs `hscaffold spec check`.
7. `hscaffold spec change archive` moves the proposal to the archive and marks it merged.

## 🛤️ Alternative flows

- **A1, from step 4: dry run.** `--dry-run` stops after the preview.
- **A2, from step 4: non-interactive.** With `--yes` the merge follows the preview. With no terminal and no `--yes`, the preview is printed, nothing is written and the exit code is `1`.
- **A3, from step 1: in-place.** With the default `in-place`, the person edits the pages directly, as today.

## 🚨 Error flows

- **E1, step 3: an ID does not exist or is taken.** The check names the item and exits `1`.
- **E2, step 6: a living page changed since the proposal.** The merge stops, names the page and asks, with "show both versions" first. Nothing is written.
- **E3, step 6: a write fails.** The failing page is named and the proposal stays open.

## 📏 Business rules

[BR-F4-11](../business-rules/br-f4-11-in-place-editing-stays-the-default.md), [BR-F4-02](../business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-01](../business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

## 🗃️ Entities

[E-F4-05](../data/e-f4-05-change-proposal.md), written. [E-F4-01](../data/e-f4-01-specification-page.md), [E-F4-02](../data/e-f4-02-specification-id.md), read and rewritten.

## 🎛️ Commands and configuration

- `hscaffold spec change new|check|merge|archive <ticket>` (Proposed).
- `harness.yaml`: `specs.change-format: in-place|delta` (Proposed), default `in-place`.

## 📁 Files written

The proposal (Proposed: `docs/harness/changes/<ticket>.md`), its archive copy (Proposed: `docs/harness/changes/archive/`) and, at merge, the pages it changes.

## 🪛 Adapters involved

None.

## 🤖 AI involvement

An agent may draft the proposal from the ticket. It never merges and never confirms for the person ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## 🖥️ Terminal screens

The merge preview has the layout of [S-F3-01](../../f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) (Proposed).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run spec change new"] --> B{"change-format is delta?"}
    B -->|no| E0["Refused: in-place is the default"]
    B -->|yes| C["Write the proposal: ADDED, MODIFIED, REMOVED"]
    C --> D["Run spec change check"]
    D --> D1{"IDs valid and free?"}
    D1 -->|no| E1["Error: item named, exit 1"]
    D1 -->|yes| E["Ticket done: run spec change merge"]
    E --> F{"A living page changed meanwhile?"}
    F -->|yes| E2["Stop: page named, nothing written"]
    F -->|no| G["Show the preview"]
    G --> H{"Confirmed or yes option?"}
    H -->|"no terminal and no yes option"| A2["Nothing written, exit 1"]
    H -->|declined| A3["Nothing written, exit 0"]
    H -->|yes| I["Write pages, run spec check"]
    I -->|"write fails"| E3["Error: page named, proposal stays open"]
    I --> J["Archive the proposal, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications folder
    P->>H: hscaffold spec change new T2.13
    H->>E: write the proposal
    E->>F: proposal file
    P->>H: hscaffold spec change check
    H->>E: validate IDs, run the checks as if merged
    E-->>H: result
    H-->>P: findings and questions
    P->>H: hscaffold spec change merge
    H->>E: preview
    E-->>H: pages to create, change, withdraw
    H-->>P: preview
    P->>H: confirm
    E->>F: write pages, archive the proposal
    H-->>P: done, exit 0
```

## ☑️ Acceptance criteria

1. Given `specs.change-format` unset, when `hscaffold spec change new` runs, then it refuses and names the key, and no file changes.
2. Given a proposal with a MODIFIED item whose ID does not exist, when `check` runs, then it exits `1` and names the item.
3. Given a valid proposal, when `merge` is confirmed, then the pages equal the proposal and the proposal is archived as merged.
4. Given a living page changed after the proposal was written, when `merge` runs, then nothing is written and the page is named.
5. Given no terminal and no `--yes`, when `merge` runs, then the preview is printed, nothing is written and the exit code is `1`.
6. Given a project with no `specs.change-format`, when it edits pages in place, then nothing changes from today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🎚️ Non-functional notes

- A proposal is plain Markdown, reviewable in a pull request.
- Merge writes each page whole or not at all.

## 📝 Related use cases

[UC-F4-02](uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](uc-f4-03-check-the-specifications.md), [UC-F4-08](uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F2-08](../../f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md).

## ❓ Open questions

None.

---

⬅️ [UC-F4-10 List what a change touches](uc-f4-10-list-what-a-change-touches.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-12 Check that every persona and entity is used and named once](uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)
