🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-17 A group starts the largest set of tickets that can run together

# 📏 BR-F5-17 A group starts the largest set of tickets that can run together

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

When a group of tickets runs, the engine starts at once the largest set of its approved tickets that the start rule
allows together, none sharing an area or a plan file with another of the set or with a running ticket, and, when the
group opens a phase, it first starts one pilot ticket for each kind of area that no earlier phase has, and the rest
once each kind has a merged ticket.

## 💭 Why

[D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md) runs as many tickets at once as the
machine and the team allow, and [UC-F5-09](../use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md) starts "each
approved ticket the start rule allows". When two tickets of the group overlap, the order in which they are taken
decides how many run: the bootstrap harness once started fewer tickets than could run together (TKT-20, lesson L-115).
And while P0 ran, its harness changed twelve times, most of them for the first ticket of a kind of area, which held the
other tickets of that kind until the fix (LV-P0-10): rehearsing one ticket of each new kind first meets each gap once.
[D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) carries both into
the engine.

## 🔎 Examples

| Case | Result |
|---|---|
| Five approved tickets, two of them on one area | Four start: the two that overlap are never both in the set, the one with the most work after it in the ticket graph goes first (Proposed, as the parallel plan orders them) |
| Three approved tickets with no overlap and `tickets.max-running` set to 2 ([BR-F5-08](br-f5-08-the-start-rule.md)) | Two start, the third when one is merged |
| A group that is a whole phase, whose tickets open a front end and a container image, kinds no earlier phase has | One pilot of each kind starts first, the ticket of that kind with the fewest prerequisites in the phase; the rest wait for a merged ticket of each kind |
| The same phase, once a front-end ticket and an image ticket are merged | No pilot left: the largest set starts |
| A group of tickets of one epic, not a whole phase | No pilot: the largest set starts |
| The person runs the group with `--no-pilots` (Proposed) | The largest set starts at once |
| A ticket held by the start rule | Never in the set, whatever its size; it joins a later set when released |

## 📍 Applies to

- [📝 UC-F5-09](../use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)
- [🗃️ E-F5-01](../data/e-f5-01-ticket.md)
- [📏 BR-F5-08](br-f5-08-the-start-rule.md)
- [📌 REQ-T04-12](../../../03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md), which lists the pilots

## 🚧 Exceptions

`--no-pilots` skips the rehearsal, on the person's decision. A group of one ticket is its own set. The machine's limits
and the shared throttle still hold each agent of the set ([BR-F5-09](br-f5-09-the-machine-is-never-saturated.md),
[REQ-T06-28](../../../03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)).

## 🎛️ Configurable

The team's cap on tickets at once ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)), and
pilots on or off for a project in `tickets.pilots` (Proposed, on by default). The choice of the largest set is not
configurable.

## ❓ Open questions

None.

---

⬅️ [BR-F5-16 A ticket starts only in a checkout that holds its merged prerequisites](br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md) · ⬆️ [Up](README.md)
