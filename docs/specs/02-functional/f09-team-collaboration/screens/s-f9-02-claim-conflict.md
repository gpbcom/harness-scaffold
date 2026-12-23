🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F9-02 Claim conflict

# 🖥️ S-F9-02 Claim conflict

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🧭 Purpose

Tell the person that the ticket is already claimed, by whom and since when, and what they can do: take another ticket, ask for a hand-over, or, for a lead, take it over.

## 📍 Entry points

`hscaffold ticket claim <ID>`, `hscaffold ticket plan <ID>` and `hscaffold ticket run <ID>` when another person holds the ticket ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)).

## 🖼️ Mock-up

```text
👥 Claim refused  T6.09 Claim a ticket
------------------------------------------------------------------------------------------------
T6.09 is claimed by ana (Ana Martin), since 2 days ago.
  State        Running, worktree on Ana's machine
  Pull request #212, checks passed
  Last activity 3 hours ago
  Release      the claim is released after 7 days with no activity

💡 You can
  1  take another ticket      Ready now: T6.14, T6.15
  2  ask Ana to hand it over  she runs: hscaffold ticket handover T6.09 --to ben
  3  take it over (lead only) hscaffold ticket claim T6.09 --take-over

🔒 Refused: exit code non-zero, claim conflict. Nothing was changed.
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Holder | Text | Person id and name | From the item's assignee ([E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)) |
| State, pull request, last activity | Text | From the tool and the host | `unknown` when unreadable |
| Release | Text | The idle time left | From `team.claim-idle-days` |
| Options | List | 1 to 3 | Option 3 only for a role with `take-over` |

## 🕹️ Actions

The screen takes no key. It ends with a non-zero exit code. The commands it prints are run by the person, never by the screen.

## ♻️ States

- **Loading.** None: the item is already read when it prints.
- **Empty.** Not applicable: the screen shows only for a claimed ticket.
- **Partial.** The state and pull request cannot be read: `State  unknown (GitHub could not be read)`.
- **Error.** The holder is outside the team: `claimed by octo-cat, who is in no person of team.people`.
- **Done.** The screen above, a non-zero exit code.

## ⌨️ Non-interactive mode

The same text, with no colour. In CI, nothing is asked. `--json` prints `{"ticket", "holder", "since", "state"}` (Proposed).

## 📟 Narrow terminals and plain output

Under 80 columns each detail goes on its own line, and long titles are cut with an ellipsis. With `NO_COLOR` or no TTY no box drawing is printed. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

The word `refused` opens the screen, so the meaning is not in colour. The numbered options are readable in order by a screen reader. No emoji is the only text on a line.

## 🔗 Shown in

[UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), [FL-F9-01](../../../02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md).

## ❓ Open questions

None.

---

⬅️ [S-F9-01 Who works on what](s-f9-01-who-works-on-what.md) · ⬆️ [Up](README.md)
