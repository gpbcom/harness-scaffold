🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D69 A seamless move of SimpleERP onto the engine

# 📜 D69 A seamless move of SimpleERP onto the engine

**Status:** ✅ decided by the owner on 2027-01-01

**Built:** ⬜ not yet

## 🗺️ Context

[D26](../vision/d26-simpleerp-moves-onto-the-engine.md) moves SimpleERP onto the engine in [P10](../../00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md). On 2027-01-01 the plan of P10 covered the harness only:

- **The specifications were left out.** SimpleERP has about 13,700 specification pages in its own format. Its templates have other sections than the engine's, and kinds the engine has no template for (country rules, journeys, components). `hscaffold adopt --from` reads BMAD and OpenSpec only ([UC-F2-08](../../02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)), and the project's own templates are not built yet ([BR-F4-06](../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)).
- **The work had to stop.** P10 was to run "with no open ticket and no live run". SimpleERP had planned and approved tickets not started on that day, and hundreds of open issues.

## ⚖️ Options

| Question | Option | Trade-off |
|---|---|---|
| The specifications | **Converted to the engine's format by a script, their IDs kept** | The pages are what the engine would have written, and every citation of an ID stays true. A converter to build |
| | Converted and numbered again from 1 | Exactly a fresh start, but every ID in the code, the tickets and the commits points to another item, against [BR-F4-02](../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) |
| | Left as they are, described by project templates only | Nothing to convert, but SimpleERP never looks like a project of the engine |
| The open tickets | **Carried over at the step they reached, only live runs ending first** | The team keeps working. The engine must read the other harness's state |
| | All closed before the move | Nothing to build, but the work stops for as long as the longest ticket |
| | Both harnesses side by side for a while | No pause, but two start rules on one checkout that do not see each other's runs, and two copies of the code |
| The order | **The harness first, in one pull request with the tickets, then the specifications** | Each step is small and can be reverted alone. The pages keep the old format between the two, their format checks off |
| | Everything at once | One change, too large to review or to revert |

## 🔑 Choice

**SimpleERP moves onto the engine without its team stopping: its open tickets go on from their step, and its specifications become what they would have been had it started with Harness-Scaffold, their IDs kept.**

| Part | What is done | Page |
|---|---|---|
| The rule | No ticket is closed, planned, approved or built again because of the move | [📏 BR-F2-09](../../02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md) |
| The tickets | `hscaffold adopt --tickets` carries each open ticket over | [📝 UC-F2-10](../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md) |
| The specifications | `hscaffold adopt --specs` converts each page, without loss | [📝 UC-F2-09](../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) |
| The rehearsal | The whole switch and its way back are run on a copy of SimpleERP first | T10.07 of [P10](../../00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md) |

The one thing the team sees is a pause in *new runs* while the switch merges. Planning, approving, reviewing and open pull requests go on.

## 🖋️ Decided by

The owner, on 2027-01-01: the move covers the harness, the specifications and the ongoing tickets, and is seamless. The IDs kept, the order of the steps, the rehearsal, the names of the commands and the place of the two engine tickets in P9 are proposed by Claude (Proposed).

## 🌱 Consequences

- Two engine tickets, T9.79 and T9.80, the epic E9.12 of [P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md). T9.70 waits for them, since 1.0.0 comes with every epic of P9 ([D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)) and SimpleERP installs 1.0.0.
- Two tickets in P10: T10.06 converts the specifications, T10.07 rehearses the switch. T10.03 no longer waits for the open tickets to close.
- This repository's own bootstrap harness ([D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md)) has the same ticket format, so T9.80 serves its replacement too (Proposed). Since [D70](d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md), T9.86 makes the reading generic: the bootstrap harness format is a built-in harness profile of the engine ([E-F2-04](../../02-functional/f02-project-adoption/data/e-f2-04-harness-profile.md)), any other harness is carried over through a profile the person confirmed, and the profile of this harness is written in P10.
- It rules out renumbering a specification, an agent rewriting a page during the conversion, and two harnesses starting tickets in one checkout.

## 🔗 Related

[D11 `adopt` extracts the rules from four sources](d11-adopt-extracts-from-four-sources.md), [D25 Specification templates adapted to a developer tool](d25-spec-templates-adapted-to-a-developer-tool.md), [D26 SimpleERP moves onto the engine](../vision/d26-simpleerp-moves-onto-the-engine.md), [D53 One rich icon list for every specification and ticket document](d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), [D68 Every command in the catalogue, and specifications that follow the code](d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md), [F2 Project adoption](../../02-functional/f02-project-adoption/README.md)

---

⬅️ [D68 Every command in the catalogue, and specifications that follow the code](d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md) · ⬆️ [Up](README.md) · ➡️ [D70 Every stage works whatever the harness and the AI tool](d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)
