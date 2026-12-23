🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F9-01 Two people work the same phase

# 🔀 FL-F9-01 Two people work the same phase

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Two people work on the same phase from their own machines: they claim different tickets, the start rule keeps them off each other's files, one waits for the other's prerequisite, and each plan and push is approved by the person named for it.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Phase tickets on the board"] --> B["Ana claims T6.09, verified account confirmed"]
    A --> C["Ben claims T6.10, verified account confirmed"]
    B --> D{"Ben claims T6.09 too?"}
    D -->|"yes"| X1["Error: claim conflict"]
    B --> E["Ana plans, lead approves"]
    C --> F["Ben plans, lead approves"]
    E --> G["Ana runs T6.09"]
    F --> H{"Start rule: overlap with Ana?"}
    H -->|"yes"| X2["Error: refused, names Ana"]
    H -->|"prerequisite is Ana's"| W["Alternative: Ben waits"]
    W --> G2["Ana's ticket merged"]
    G2 --> I
    H -->|"no"| I["Ben runs T6.10"]
    G --> J["Review, push approved by the named person"]
    I --> J
    J --> K{"Approver holds the role?"}
    K -->|"no"| X3["Error: approval refused"]
    K -->|"yes"| L["Pull requests merged, claims released"]
    G -->|"Ana is away"| M["Alternative: lead takes the ticket over"]
    M --> J
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Ana
    actor Ben
    actor Lead
    participant HS as hscaffold
    participant PM as Project-management adapter
    participant GH as Git host adapter
    Ana->>HS: ticket claim T6.09
    HS-->>Ana: T6.09 will be assigned to you, confirm?
    Ana->>HS: confirm
    HS->>PM: assignee ana
    Ben->>HS: ticket claim T6.10
    HS-->>Ben: T6.10 will be assigned to you, confirm?
    Ben->>HS: confirm
    HS->>PM: assignee ben
    Lead->>HS: ticket approve T6.09
    Ana->>HS: ticket run T6.09
    Ben->>HS: ticket run T6.10
    HS->>PM: open items
    HS->>GH: open pull requests
    HS-->>Ben: allowed, other folder
    Ana->>HS: finish, push approval by lead
    HS->>GH: pull request
    GH-->>PM: merged, claim released
```

## 👣 Steps

1. The lead names Ana and Ben ([UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)); each joined from their own clone ([FL-F9-02](../../../02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md)).
2. Ana claims `T6.09`, and Ben claims `T6.10`, each from their own verified account, shown and confirmed before any plan or run starts ([BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)), and each on the board item ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)). A second claim on the same ticket is refused on [S-F9-02](../../../02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md).
3. Each plans their ticket, and the lead approves each plan, recorded with their name ([UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md)).
4. Each runs their ticket. The start rule reads the other person's open ticket and pull request, and lets both start because their areas differ ([UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), [BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
5. Ben's next ticket depends on Ana's. It waits, and the line names Ana.
6. Everyone sees the state with `hscaffold board --team` ([UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md)).
7. If Ana is away, the lead takes `T6.09` over ([UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)).
8. Each reviews their code and the person named for pushes approves it ([UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)); the pull request is opened and merged ([UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
9. Each claim is released when its ticket is Done.

## 🚨 Errors

- **A second claim.** Refused with the holder named ([BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)).
- **An overlap.** The start is refused naming the other person ([BR-F9-04](../../../02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
- **An approval by someone without the role.** Refused, and the ticket does not move ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
- **The host or the tool is unreachable.** The start and the claim are refused with the reason.
- **A claim idle too long.** Released after `team.claim-idle-days` ([BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [FL-F9-02 A newcomer joins the project](fl-f9-02-a-newcomer-joins-the-project.md)
