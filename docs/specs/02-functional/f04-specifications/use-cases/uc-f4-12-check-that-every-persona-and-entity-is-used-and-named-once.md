🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-12 Check that every persona and entity is used and named once

# 📝 UC-F4-12 Check that every persona and entity is used and named once

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Summary

A [U05](../../../01-users/personas/u05-product-owner.md), a [U02](../../../01-users/personas/u02-developer.md) or the CI checks the persona and entity pages of the specifications: a persona or an entity that no use case and no business rule cites ([BR-F4-13](../business-rules/br-f4-13-every-persona-and-every-entity-is-used.md)), and two persona pages or two entity pages that look like two names for one thing ([BR-F4-14](../business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)). The detection is deterministic, an agent may confirm a pair, and each finding is a clarification question that never refuses a change ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## Goal

The person learns, before a change is merged, that a persona or an entity serves nothing, or that two pages describe the same persona or entity, and chooses what to do with it.

## Trigger

Every run of `hscaffold spec check` ([UC-F4-03](uc-f4-03-check-the-specifications.md)), so on every change of the specifications: by hand, by a hook, by CI and by the done check of a ticket. Phase P3 (T3.38).

## Frequency

After every page edit and in every pull request that touches `docs/specs/`.

## Preconditions

- The ID graph can be built: the IDs check passes ([E-F4-02](../data/e-f4-02-specification-id.md)).
- At least one use case page exists ([BR-F4-13](../business-rules/br-f4-13-every-persona-and-every-entity-is-used.md)).
- Optional: a glossary page with aliases ([E-F4-04](../data/e-f4-04-glossary-term.md)), and an AI coding tool set up to confirm a pair.

## Postconditions

- **Always:** no page changed and the exit code is the structural one ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **With findings:** one clarification question each ([E-F4-06](../data/e-f4-06-clarification-question.md)), or a warning when there is no terminal.

## Main flow

1. The person runs `hscaffold spec check`, or a hook or CI does.
2. The structural checks run as before ([UC-F4-03](uc-f4-03-check-the-specifications.md)).
3. The engine builds the ID graph: each page and the IDs it cites.
4. The usage check lists each persona page and each entity page that no use case and no business rule cites ([BR-F4-13](../business-rules/br-f4-13-every-persona-and-every-entity-is-used.md)).
5. The duplicate check compares the persona pages two by two, then the entity pages two by two: names equal once case, plural and punctuation are set aside, a name that is a glossary alias of the other, entities sharing most of their field names (Proposed: 80 %), and personas cited by exactly the same use cases (Proposed). It keeps each pair that matches one of these ([BR-F4-14](../business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)).
6. When an AI coding tool is set up, an agent reads the two pages of each pair and says whether they describe the same thing. A pair it clears is dropped. Without a tool, the pair is kept as "possible".
7. Each finding becomes one clarification question with its options, the recommended one first: for an unused page, cite it where it is used, remove it, or keep it as it is; for a pair, merge the two pages, keep both and say how they differ, or record one name as an alias ([E-F4-06](../data/e-f4-06-clarification-question.md)).
8. In a terminal the questions are asked one at a time after the report ([S-F4-02](../screens/s-f4-02-clarification-questions.md)). With no terminal, each becomes a warning line of the report.
9. An answer is applied only as a proposed edit, with the person's approval ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)). The command exits with the structural result.

## Alternative flows

- **A1, from step 1: JSON.** `--format json` lists the questions apart from the findings. The exit code is the same.
- **A2, from step 1: switched off.** A check not listed in `specs.checks` (Proposed) does not run and asks nothing.
- **A3, from step 4: no use case page yet.** The usage check does not run, and the duplicate check runs alone.
- **A4, from step 6: the agent cannot be reached.** The pairs are kept as "possible" and a warning says so.
- **A5, from step 8: the person answers "keep as it is" or "they differ".** The answer is recorded, and the same page or pair is not asked about again until a page concerned changes.
- **A6, from step 9: the person approves a merge.** The pages that cited the page merged away are changed to cite the page kept, in the same proposed edit, and its ID is never reused ([BR-F4-02](../business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).

## Error flows

- **E1, step 3: the IDs check fails.** The two checks are skipped for the pages concerned, a warning names them, and the structural report lists the breach as before.
- **E2, step 5: the glossary page is unreadable.** The alias comparison is skipped, one warning names the page, and the other comparisons run.
- **E3, step 6: the agent answers outside its brief.** The answer is dropped and the pair is kept as "possible".
- **E4, step 9: an approved edit cannot be applied** (the line moved). Nothing is written and the question stays open.

## Business rules

[BR-F4-13](../business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [BR-F4-14](../business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [BR-F4-10](../business-rules/br-f4-10-one-term-one-word.md), [BR-F4-02](../business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F11-03](../../f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).

## Entities

[E-F4-06](../data/e-f4-06-clarification-question.md), written. [E-F4-01](../data/e-f4-01-specification-page.md), [E-F4-02](../data/e-f4-02-specification-id.md), [E-F4-04](../data/e-f4-04-glossary-term.md), read.

## Commands and configuration

- `hscaffold spec check [--format text|json]` (Proposed, as in [UC-F4-03](uc-f4-03-check-the-specifications.md)).
- `harness.yaml`: `specs.checks` (the checks switched on, all by default), `specs.duplicates` (the share of fields that marks two entities), `ai-tools`, to confirm a pair. All optional (Proposed names).

## Files written

None by the check. An approved edit of a page is written by the person's confirmation, as a proposed change shown first. The record of the questions: `.hscaffold/clarifications/` (Proposed).

## Adapters involved

An AI coding tool adapter of `ai-tools`, only to confirm a pair.

## AI involvement

The detection is deterministic. An agent, when one is set up, reads the two pages of a pair and says whether they describe the same thing, and may word the options. It never answers the question, never edits a page and never changes the exit code. The person decides ([BR-F11-03](../../f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## Terminal screens

[S-F4-01](../screens/s-f4-01-specification-check-report.md) (the report), [S-F4-02](../screens/s-f4-02-clarification-questions.md) (the questions).

## Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec check"] --> B["Run the structural checks"]
    B --> C{"IDs check passes?"}
    C -->|no| E1["Warning: pages skipped"]
    C -->|yes| D["Build the ID graph"]
    E1 --> D
    D --> U{"A use case page exists?"}
    U -->|yes| V["Usage check: personas and entities nothing cites"]
    U -->|no| W
    V --> W["Duplicate check: names, aliases, fields, use cases"]
    W --> X{"A pair found?"}
    X -->|no| G
    X -->|yes| Y{"An AI tool set up?"}
    Y -->|yes| Z["Agent confirms or clears the pair"]
    Y -->|no| P["Keep the pair as possible"]
    Z -->|"agent unreachable"| P
    Z --> G
    P --> G{"Any finding?"}
    G -->|no| H["Print the structural result"]
    G -->|yes| I["Build one clarification question per finding"]
    I --> J{"A terminal?"}
    J -->|no| K["Print each question as a warning"]
    J -->|yes| L["Ask one question at a time"]
    L --> N["Show the proposed edit"]
    N -->|approved| O["Apply the edit"]
    N -->|"not approved"| Q["Nothing written"]
    K --> H
    O --> H
    Q --> H
    H --> R["Exit with the structural exit code"]
```

## Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine specs module
    participant A as Agent
    participant F as Specifications folder
    P->>H: hscaffold spec check
    H->>E: run the checks
    E->>F: read pages, IDs and glossary
    F-->>E: ID graph, persona and entity pages
    E->>E: usage check, then duplicate check
    E->>A: confirm each candidate pair
    A-->>E: same thing or not
    E-->>H: findings, questions
    H-->>P: report with the structural result
    H->>P: question 1 with its options, recommended first
    P-->>H: answer
    H->>P: proposed edit
    P-->>H: approve or decline
    H->>F: write only an approved edit
    H-->>P: exit code of the structural checks
```

## Acceptance criteria

1. Given a persona page that no use case and no business rule cites, when `hscaffold spec check` runs, then one question names the page, with "cite it where it is used" first, and the exit code is the one the structural checks give.
2. Given an entity page cited only by a business rule, when the check runs, then no question is raised for it.
3. Given two entity pages named "Customer" and "Customers", when the check runs, then one question names both pages.
4. Given two entity pages that share 80 % of their field names, when the check runs, then one question names both pages and the shared fields.
5. Given a persona whose name the glossary lists as an alias of another persona, when the check runs, then one question names both pages.
6. Given a persona page and an entity page with the same name, when the check runs, then no question is raised for them.
7. Given no AI coding tool, when the check finds a pair, then the pair is shown as "possible".
8. Given the answer "they differ", when the check runs again on the same pages, then the pair is not asked about again.
9. Given no terminal, when the check runs, then each question is a warning line and the exit code is unchanged.
10. Given a tree with only these findings, when `hscaffold spec check` runs, then the exit code is `0` and no page changed.

## Non-functional notes

- The pairs are compared within one kind only, personas with personas and entities with entities, so the cost grows with the square of each kind, not of the corpus (Proposed target: under 10 seconds for 200 personas and 500 entities without an agent).
- The agent receives only the two pages of a pair (Proposed).
- Questions are sorted by page, so two runs print the same text.

## Related use cases

[UC-F4-03](uc-f4-03-check-the-specifications.md), [UC-F4-08](uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F11-09](../../f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md).

## Open questions

None.

---

⬅️ [UC-F4-11 Propose a change as a delta](uc-f4-11-propose-a-change-as-a-delta.md) · ⬆️ [Up](README.md)
