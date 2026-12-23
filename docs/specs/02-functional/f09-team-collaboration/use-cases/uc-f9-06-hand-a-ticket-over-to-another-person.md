🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-06 Hand a ticket over to another person

# 📝 UC-F9-06 Hand a ticket over to another person

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A person hands a ticket they claimed over to another person, or the lead takes it over, so that work can move when someone is away or the owner changes.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

The item names the new person, the ticket's files and branch are theirs to continue, and the previous claimant no longer runs it ([BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)).

## ⚡ Trigger

`hscaffold ticket handover <ID> --to <person>` (Proposed), or `hscaffold ticket claim <ID> --take-over` by a person whose role has `take-over` ([E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md)).

## ⏰ Frequency

A few times per project phase.

## 🛫 Preconditions

- The ticket is claimed, and not Done.
- The receiver is an active person of the team.
- For a hand-over: the caller is the claimant. For a take-over: the caller holds a role with `take-over`.
- The ticket's work is committed on its branch and pushed (Proposed): another clone can only continue from what the host holds.

## 🛬 Postconditions

- **Success:** the item names the receiver, the claim record keeps `handed-over-from`, and a line is added to `PROGRESS.md`.
- **Failure:** the claim is unchanged.

## 👣 Main flow

1. Ana types `hscaffold ticket handover T6.09 --to ben`.
2. `hscaffold` checks Ana holds the claim, and Ben is active in `team.people`.
3. The engine checks that the ticket's branch is pushed and has nothing uncommitted in Ana's clone.
4. It writes the new assignee and a comment through the adapter.
5. It records the hand-over in `PROGRESS.md`, with both names and the time.
6. It prints what Ben runs to continue: `hscaffold ticket resume T6.09` ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).

## 🛤️ Alternative flows

- **1a. Take-over by the lead.** The lead types `hscaffold ticket claim T6.09 --take-over`. The previous claimant is recorded, and told by a comment on the item. Step 3 only warns that the previous claimant's uncommitted work stays on their machine.
- **1b. Release with no receiver.** `hscaffold ticket release T6.09` removes the claim, so anyone may claim it.
- **4a. The receiver is the caller.** A hand-over to oneself is a no-op, and the command exits zero.

## 🚨 Error flows

- **2a. The caller does not hold the claim.** Refused, naming the holder.
- **2b. The receiver is unknown or has left.** Refused with the list of active people.
- **3a. Uncommitted or unpushed work.** The hand-over is refused and says what to commit or push, since Ben could not see it. `--leave-work` (Proposed) hands over anyway and notes it.
- **4b. The tool is unreachable.** Nothing is written.
- **1c. The caller holds no `take-over` role.** Refused.

## 📏 Business rules

[BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [BR-F9-07](../../../02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md).

## 🗃️ Entities

[E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md), [E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md).

## 🎛️ Commands and configuration

- `hscaffold ticket handover <ID> --to <person>`, `hscaffold ticket release <ID>`, `hscaffold ticket claim <ID> --take-over` (Proposed).
- `harness.yaml`: `team.people`, `team.roles` (the `take-over` flag).

## 📁 Files written

`docs/tickets/<ID>/PROGRESS.md` (an event). On the tool, the assignee and a comment. The board cache.

## 🪛 Adapters involved

Project-management adapter (assignee, comment); Git host adapter (is the branch pushed).

## 🤖 AI involvement

None. An agent never hands a ticket over.

## 🖥️ Terminal screens

[S-F9-02](../../../02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) when a take-over is refused.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["ticket handover ID to person"] --> B{"Caller holds the claim?"}
    B -->|"no"| X1["Error: not the claimant"]
    B -->|"yes"| C{"Receiver active?"}
    C -->|"no"| X2["Error: unknown receiver"]
    C -->|"yes"| D{"Work committed and pushed?"}
    D -->|"no"| X3["Error: commit and push first"]
    D -->|"yes"| E["Write assignee and comment"]
    E --> F{"Tool reachable?"}
    F -->|"no"| X4["Error: nothing written"]
    F -->|"yes"| G["Record in PROGRESS and print next command"]
    A -->|"claim take-over"| H{"Role may take over?"}
    H -->|"no"| X5["Error: refused"]
    H -->|"yes"| I["Alternative: warn about local work"]
    I --> E
    A -->|"release"| J["Alternative: remove the claim"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Ana
    participant HS as hscaffold
    participant EN as Engine
    participant GH as Git host adapter
    participant PM as Project-management adapter
    Ana->>HS: ticket handover T6.09 --to ben
    HS->>EN: handover
    EN->>GH: is the branch pushed
    GH-->>EN: yes
    EN->>PM: set assignee ben and comment
    PM-->>EN: done
    EN-->>HS: handed over
    HS-->>Ana: T6.09 now ben, he runs ticket resume
```

## ☑️ Acceptance criteria

1. Given Ana holds a ticket, when she hands it to Ben, then the item names Ben and the record keeps `ana` as the previous claimant.
2. Given Ben holds it, when Ana hands it over, then it is refused and names Ben.
3. Given unpushed work, when a hand-over is made, then it is refused with what to push.
4. Given a lead with `take-over`, when they take a ticket over, then the claim moves and the previous claimant is named on the item.
5. Given a receiver who has left, when a hand-over is made, then it is refused.
6. Given the three systems, when the same command runs, then the outcome is the same.

## 🎚️ Non-functional notes

- The takeover is never silent: both people are named in the item and in `PROGRESS.md`.
- One write to the tool, one read to check the branch.
- Branch names come from `git.branch-prefixes`.

## 📝 Related use cases

[UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md), [UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md).

## ❓ Open questions

None.

---

⬅️ [UC-F9-05 Approve as the person named for it](uc-f9-05-approve-as-the-person-named-for-it.md) · ⬆️ [Up](README.md) · ➡️ [UC-F9-07 See everyone's work in progress](uc-f9-07-see-everyone-s-work-in-progress.md)
