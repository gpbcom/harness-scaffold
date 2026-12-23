🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-06 Review a ticket

# 📝 UC-F5-06 Review a ticket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The reviewer agent reads the whole diff against the ticket, the specifications and the rules, and returns approve or changes. Blocking findings are fixed, follow-ups are listed, and later rounds only confirm the fixes.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

A review that converges: the ticket is approved when no blocking finding is left, and the person gets a short review note.

## ⚡ Trigger

The done check passed ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## ⏰ Frequency

One full review per ticket, and one confirming round per fix round.

## 🛫 Preconditions

- The done check passes.
- `tests-evidences/review-findings.json` is absent, or lists the blocking findings of a previous run (Proposed, from TKT-12).

## 🛬 Postconditions

- Approved: `REVIEW.md` holds the note, the follow-ups are in `PROGRESS.md` under `Follow-ups`, and `review-findings.json` has an empty blocking list.
- Blocking findings left after the fix rounds: the run stops and the person decides.

## 👣 Main flow

1. The engine starts the `reviewer` agents, read-only, on the strongest tier ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)), one per review lens of the workflow pack, in parallel: specifications, tests, security, performance, readability ([REQ-T06-17](../../../03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)). The `default` pack lists one lens, the specifications, which is today's single review. Each reviewer gets the ticket, the diff of the ticket's own files, the specifications it links and the project's rules.
2. The reviewer checks the acceptance criteria, the rules and each assumption recorded in `PROGRESS.md` against the specifications ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
3. Each reviewer returns each finding as blocking (wrong behaviour, safety, an unmet criterion, a rule violation that breaks the checks) or follow-up (everything else, and when in doubt).
4. With no blocking finding, the review approves and the engine writes `REVIEW.md` and the follow-ups.
5. The `explainer` agent writes `EXPLAIN.md` and `IMPLEMENTATION.md` ([E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)).
6. The engine runs the done check again and stops with `**Push:** 🟡 Awaiting code review` ([UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)).

## 🛤️ Alternative flows

1. At step 4, blocking findings exist: the engine sends only those to the owners of the files, integrates the fixes, runs the done check, then starts a confirm-only review of the diff of the fixes.
2. A re-run after a stop on blocking findings starts in confirm-only mode on them, from the tree the last review saw. Only a ticket with no open finding gets a full review.
3. At step 3, the reviewer disagrees with an assumption: that is blocking, and the assumption is fixed or the person decides.
4. At step 1, the pack sets several lenses: their findings are merged in one list, each finding naming its lens, and the rules of blocking and follow-up are the same for every lens (TKT-12).

## 🚨 Error flows

1. Blocking findings remain after the fix rounds (step 4): the run stops, the findings are written to `review-findings.json` and the person decides. There is never a new full review in the same run.
2. The findings file is missing or does not parse: it counts as no open finding.
3. The reviewer returns no structured verdict: the engine asks once more, then stops without approving.
4. The AI tool call fails: the error is printed and the review is retried by the next run.

## 📏 Business rules

- [📏 BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📏 BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🎛️ Commands and configuration

- `hscaffold ticket run <ID>` (the step is part of the run).
- `harness.yaml`: `tickets.fix-rounds-max` (default 2, Proposed), `ai-tools` (the strongest tier of the reviewer), `orchestrator.workflow` (the pack that sets the lenses, Proposed).

## 📁 Files written

- `docs/tickets/<ID>/REVIEW.md`, `EXPLAIN.md`, `IMPLEMENTATION.md`.
- `docs/tickets/<ID>/tests-evidences/review-findings.json` (Proposed name).
- `docs/tickets/<ID>/PROGRESS.md`: the review events and the follow-ups.

## 🪛 Adapters involved

- AI coding tool adapter ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)): the reviewer and the explainer in headless mode.

## 🤖 AI involvement

- The reviewer is read-only and returns findings. It does not edit.
- Fixers change only the files of the findings they own.
- An agent never approves the push: that is the person's ([BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).

## 🖥️ Terminal screens

- [🖥️ S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Done check passes"] --> B{"Open blocking findings from a stop?"}
    B -->|"yes"| C["Confirm-only review from the saved tree"]
    B -->|"no"| D["Full review, once, one reviewer per lens of the pack"]
    C --> E{"Blocking findings?"}
    D --> E
    E -->|"no"| F["Write REVIEW.md and the follow-ups"]
    E -->|"yes"| G{"Fix rounds left?"}
    G -->|"yes"| H["Fixers change the files they own"]
    H --> I["Done check again"]
    I --> J["Confirm the fixes only"]
    J --> E
    G -->|"no"| X1["Stop: findings saved, the person decides"]
    F --> K["Explainer writes EXPLAIN and IMPLEMENTATION"]
    K --> L["Done check again, then await the code review"]
    D -->|"no verdict twice"| X2["Stop: no approval given"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    participant EN as Engine
    participant RV as Reviewer agent
    participant FX as Fixer agents
    participant EX as Explainer agent
    EN->>RV: full review of the diff, one reviewer per lens in parallel
    RV-->>EN: findings, blocking or follow-up
    alt blocking findings
        EN->>FX: fix items per owner
        FX-->>EN: patches
        EN->>EN: integrate, done check
        EN->>RV: confirm the fixes only
        RV-->>EN: approve or changes
    end
    EN->>EN: write REVIEW.md and the follow-ups
    EN->>EX: write EXPLAIN.md and IMPLEMENTATION.md
    EX-->>EN: documents
    EN->>EN: done check, write the awaiting line
```

## ☑️ Acceptance criteria

1. Given a stand-in reviewer that returns one blocking and one follow-up finding, when the review runs, then the blocking one gets one fix round, then is confirmed, and the follow-up is listed without holding the ticket.
2. Given a re-run after a stop on blocking findings, when the review runs, then it is confirm-only on those findings, not a new full review.
3. Given a missing or unreadable findings file, when the review runs, then the ticket counts as having no open finding.
4. Given blocking findings left after the fix rounds, when the run ends, then it stops, saves the findings and starts no new full review.
5. Given an assumption that contradicts the specifications, when the reviewer reads it, then it returns a blocking finding.
6. Given the `default` pack, when the review runs, then one reviewer runs with the specifications lens, as today.
7. Given a pack with three lenses, when the review runs, then three reviewers run in parallel and one merged list of findings is returned.
8. Given an approved review, when the run continues, then `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md` exist and every link in them resolves.

## 🎚️ Non-functional notes

- A full review is the costliest call of a ticket, so there is at most one per run.
- The review note is short, for the person.
- The reviewer has no write tool.

## 📝 Related use cases

- Before: [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- After: [UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- Rules enforced through review: [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-05 Verify a ticket](uc-f5-05-verify-a-ticket.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-07 Review the code and approve the push](uc-f5-07-review-the-code-and-approve-the-push.md)
