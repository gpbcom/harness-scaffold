🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-10 An unknown harness or specification layout is read only through a profile the person confirmed

# 📏 BR-F2-10 An unknown harness or specification layout is read only through a profile the person confirmed

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The engine reads the tickets of another harness, or specifications in another layout, only through a profile: a built-in one, or one an agent drafted and the person confirmed; the carry-over and the conversion then read the project deterministically from the profile, check it against every ticket or page before they write, and never guess.

## 💭 Why

The owner wants every stage to work whatever the harness structure ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)), so the engine cannot hold a reader per harness in its code. An agent can read a harness it has never seen, but an agent's reading changes from one run to the next and may be wrong: the approvals and the IDs it would carry are a person's decisions ([BR-F2-09](br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [BR-F4-02](../../f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)). Writing what the agent found into a file that the person confirms, then reading the project from that file alone, keeps the move repeatable and checkable, as nothing is written without the person's approval ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A harness of the bootstrap harness format, one folder per ticket with `**Plan:**` and `**Push:**` lines | Its built-in profile matches its markers: no agent runs, and the preview names the profile |
| A harness no built-in profile matches | An agent drafts a profile, read-only; the person reads it, edits it if needed and confirms it; only then does the carry-over read the tickets |
| A drafted profile, not confirmed | Nothing is carried over and nothing is written, but the draft, kept aside for the person (Proposed) |
| A confirmed profile that misreads one ticket (its approval line not found, a task field missing) | The ticket and the field are named, nothing is written for any ticket, and the person corrects the profile |
| BMAD, OpenSpec or specifications already in the engine's layout | Their built-in spec profile is used, with no agent |
| A layout of specifications nobody described | An agent drafts a spec profile, the person confirms it, then the conversion runs with no agent |
| The agent reads an approval in the harness | It records where and how approvals are written, never that a ticket is approved: the approval carried is the one the person wrote, read by the engine ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) |
| The same confirmed profile run twice | The same result, and the second run changes nothing |

## 📍 Applies to

[UC-F2-01](../use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F2-08](../use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), [UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), [UC-F2-10](../use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), [UC-F2-11](../use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md), [E-F2-04](../data/e-f2-04-harness-profile.md), [E-F2-05](../data/e-f2-05-specification-profile.md).

## 🚧 Exceptions

None. A team may write the profile by hand instead of asking the agent: it is then confirmed like a draft.

## 🎛️ Configurable

No. A project chooses which profile is used (`--profile`, Proposed), never whether a profile is needed.

## ❓ Open questions

None.

---

⬅️ [BR-F2-09 Moving onto the engine never restarts a ticket](br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md) · ⬆️ [Up](README.md)
