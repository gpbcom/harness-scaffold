🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D44 A verified assignee before a ticket is planned or run

# 📜 D44 A verified assignee before a ticket is planned or run

**Status:** ✅ decided by the owner on 2026-12-11

## 🗺️ Context

[UC-F9-03](../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md) claims a ticket when it is planned or run, and [BR-F9-01](../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md) lets only the claimant run it. Three gaps remain against the owner's request that every ticket be assigned before it is planned or implemented, with no guesswork, and that Harness-Scaffold attribute it automatically to the developer who starts it:

1. [REQ-T03-07](../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md) falls back to the Git user name and email of the clone, marked unverified, which is a guess.
2. [REQ-T04-07](../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) makes the tracker's assignee a Should.
3. [BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), the start rule, says nothing of assignees.

The bootstrap harness of this repository ([D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md)) assigns nobody.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **The verified account of whoever starts the ticket, confirmed by them and written to the tracker before any agent starts. Plain Git asks the person once** | No guess. One question at the first ticket on plain Git |
| The account, or `git config` when the person confirms it | Less friction, but the identity is self-declared |
| Keep the claim as specified, at plan time only | Nothing to build, but a ticket can still be planned with no assignee |

## 🔑 Choice

No ticket is planned or run without an assignee, and the assignee is a person the engine has verified, never guessed.

- The assignee is the **verified account of the person who starts the ticket** on the host or the tracker. The engine shows "T3.04 will be assigned to you", the person confirms, the tracker's assignee is set, and only then does an agent start.
- It is **never inferred from `git config`**. On plain Git, with no host credential, the person states who they are once, explicitly: `hscaffold whoami --set <handle>` among `team.people` (Proposed), kept in their personal settings.
- A ticket **assigned to someone else** is not taken over silently: the engine asks, and only the assignee or the team lead reassigns.
- Several tickets at once are checked first, the unassigned ones assigned together after one confirmation, and any assigned to someone else left out and named.
- In the CI the assignee is the **verified actor of the run**, on a ticket already assigned to a person. An automation account never becomes an assignee.
- With no assignee field, or no tracker, the assignee is written in the ticket's `TICKET.md` and on the files-only board, in place of a refusal.
- The tracker's assignee is a Must in the adapters ([REQ-T04-07](../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).

**This is the owner's one deliberate exception to [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).** It does change what happens when a ticket starts. Even here, the engine asks first: it proposes the assignee and waits for the confirmation, and it stops the ticket only when nobody can be asked or confirmed (no terminal and no chat, or an account that cannot be verified).

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option.

## 🌱 Consequences

- New rule [BR-F5-11](../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), and the start rule [BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) wants a verified assignee. [UC-F9-03](../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md) claims before the plan, from a verified account only.
- [📌 REQ-T03-07](../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md) loses its fallback to `git config`, and [REQ-T04-07](../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) becomes a Must.
- The claim comes before the plan in the engine ([T5.23](../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), which depends on T6.08 and T6.09 as real prerequisites, [D48](d48-each-ticket-names-its-real-prerequisites.md)), and in the bootstrap harness now (T3.17 of [P3](../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md), with the rule TKT-36 written by that ticket).
- It rules out a guess from `git config`, a plan with no assignee and a silent takeover of another person's ticket.

## 🔗 Related

[D27 Several people work on one project with the tool](d27-several-people-work-with-the-tool.md), [D47 V2 keeps today's behaviour and asks when in doubt](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D48 Each ticket names its real prerequisites](d48-each-ticket-names-its-real-prerequisites.md), [F9 Team collaboration](../../02-functional/f09-team-collaboration/README.md)

---

⬅️ [D40 Every harness command is a skill called from the chat](d40-every-harness-command-is-a-skill.md) · ⬆️ [Up](README.md) · ➡️ [D45 Rules in any language, and rule packs](d45-rules-in-any-language-and-rule-packs.md)
