🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D70 Every stage works whatever the harness and the AI tool

# 📜 D70 Every stage works whatever the harness and the AI tool

**Status:** ✅ decided by the owner on 2027-01-02

**Built:** ⬜ not yet

## 🗺️ Context

Harness-Scaffold is meant for any team, whatever its AI coding tool ([D7](d7-ai-coding-tools-of-the-first-release.md), [REQ-T05-12](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)) and whatever the ticket harness and the specifications it already has ([D11](d11-adopt-extracts-from-four-sources.md), [UC-F2-10](../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)). On 2027-01-02 the owner asked: "All stages before P10 must work whatever the harness structure and AI tools supported." What the repository held that day fell short of it in three places:

- **The harness.** The carry-over of open tickets ([UC-F2-10](../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), T9.80, in its verifier that day) reads two formats fixed in its code, both of the shape of this repository's bootstrap harness: the ticket folders under `docs/tickets/`, the `**Plan:**` and `**Push:**` lines, one JSON block of tasks in `PLAN.md`, a run state in a JSON file under the Git directory, and pull request links of GitHub only. The engine's own ticket folder is written as `docs/tickets` in 14 Python files of the engine, while `tickets.folder` is specified ([E-F5-01](../../02-functional/f05-tickets/data/e-f5-01-ticket.md), [UC-F5-01](../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [BR-F9-03](../../02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)) and not built. The scan of [UC-F2-01](../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) has no part for a ticket harness, and looks for specifications in four fixed folders.
- **The specifications.** `hscaffold adopt --from` reads BMAD and OpenSpec only, each in one fixed layout ([UC-F2-08](../../02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)), and the conversion of [UC-F2-09](../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) (T9.79, not started) was written for one layout only.
- **The AI tools.** Six tools are supported (Claude Code, Codex, Gemini CLI, Cursor with Grok Build, Antigravity CLI and OpenCode), with `agents-md` for any other. Yet adoption reads the instructions of four of them, Markdown only, and none of their settings or hook files; the status line and the role guard in CI are written for Claude Code only ([REQ-T13-05](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T13-06](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)), and so is the sandbox of writing runs ([REQ-T13-15](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)); OpenCode has no hooks and no skills, five adapters give no structured output, the Cursor adapter reads no token count, no adapter tells a rate-limit answer, and the rule layout is given by four adapters of six. Several pages still list four tools ([UC-F1-04](../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [UC-F3-03](../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [REQ-T13-08](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md), [REQ-T13-09](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).

The promotional screencast of [REQ-T11-09](../../03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) (T9.68) was also found short the same day: it runs in the manual's test environment, which turns colour off, and it lasts 85 seconds, under a cap of 60 to 120, so that most of the 24 commands and groups of `hscaffold` never appear. The owner asked for every menu to be shown, in colour.

The same day the owner asked that no project be named before P10: the name of the project the engine was extracted from was still written in the specification pages, the interview's coverage catalogue (BR-F11-02), the engine's code and tests, the bootstrap harness, `AGENT.md` and `CLAUDE.md`, the ticket history and the `SE` prefix of every exception.

## ⚖️ Options

| Question | Option | Trade-off |
|---|---|---|
| A tool lacks a capability a stage needs | **The engine reaches the same result another way, each way tested on each tool** | Every stage gives one result on every tool. More code in the engine, and one test per tool and fallback |
| | Fill only the obvious gaps, the rest reported | Less work, but a stage still works on some tools only, and the report says so without fixing it |
| | Keep today's lacks, reported ([REQ-T05-07](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) | Nothing to build, but a team on OpenCode or Gemini CLI gets a weaker harness than one on Claude Code |
| A harness the engine has never seen | **A profile file that describes it, drafted by an agent and confirmed by the person, then read deterministically** | Any harness, with no code of its own; an agent reads it once, read-only, and a person checks what it wrote |
| | A reader plug-in written for each harness | Exact, but a team must write Python to move, and the engine grows a reader per harness |
| | A profile written by hand only | No agent involved, but the team must learn the profile's format before it can move |
| | Only the two formats of T9.80 | Nothing to build, but no other team can carry its tickets over |
| The specifications | **The same idea: a spec profile maps any layout onto the engine's pages, BMAD, OpenSpec and the engine's own layout built in** | One conversion for every layout, and the import of UC-F2-08 no longer closed to two methods |
| | Left as they are: BMAD, OpenSpec and one conversion | Nothing more to build, but another layout is not read |
| T9.80, then in its verifier | **Finished as it is, then generalised by a new ticket** | Its work is kept and merged; its reading becomes the generic reader, and the bootstrap harness format the first built-in profile |
| | Stopped and planned again | One ticket in the end, but the work done and verified waits |
| The screencast | **Every command and group with its own menu, a real run in colour of each one the sample can run, in chapters, as long as that needs; the text record compared by CI stays plain** | The video shows the whole tool as it looks, and still cannot drift from the manual. A longer main cut, with chapters to find a part |
| | A longer cut, still without colour | Simpler, but the video does not look like the tool |
| | A cut of 60 to 120 seconds, in colour | Short, but most commands are still missing |
| A project named before P10 | **The pages cleaned on a branch of specifications, then a ticket that removes the name everywhere else and a convention rule that keeps it out, the rules' content unchanged** | Nothing before P10 is written for one project, and the check holds it. The ticket touches nearly every file, so it runs alone |
| | The pages only | Less work, but the code, the harness and the exception names still carry the name, and nothing keeps it out |

## 🔑 Choice

**Every stage of P0 to P9 works whatever the harness a project already has and whichever of the supported AI tools it uses: a missing capability is reached another way, tested per tool, and an unknown harness or specification layout is read through a profile the person confirmed.**

| Part | What is done | Page |
|---|---|---|
| Every AI tool | Each stage works with each of the six tools and `agents-md`; where a tool lacks a capability, the engine reaches the same result another way, with a test per tool; only a capability nothing tool-neutral can replace stays a reported lack, named with its reason | [📌 REQ-T05-16](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md) |
| Adoption of every tool | The scan and the extraction read the instructions, the settings and the hook files of every tool | [📝 UC-F2-01](../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [📝 UC-F2-02](../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) |
| The rule | An unknown harness or specification layout is read only through a profile the person confirmed | [📏 BR-F2-10](../../02-functional/f02-project-adoption/business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md) |
| The harness profile | Where a harness keeps its tickets, approvals, plans and run state, and how it writes them | [🗃️ E-F2-04](../../02-functional/f02-project-adoption/data/e-f2-04-harness-profile.md) |
| The spec profile | How a layout of specifications maps onto the engine's pages | [🗃️ E-F2-05](../../02-functional/f02-project-adoption/data/e-f2-05-specification-profile.md) |
| The draft | An agent reads an unknown harness or layout, read-only, and drafts its profile for the person | [📝 UC-F2-11](../../02-functional/f02-project-adoption/use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md) |
| The carry-over and the conversion | Any harness and any layout, through their profile | [📝 UC-F2-10](../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), [📝 UC-F2-08](../../02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), [📝 UC-F2-09](../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) |
| The engine's own tickets | The ticket folder set by `tickets.folder`, read by every module | [🗃️ E-F5-01](../../02-functional/f05-tickets/data/e-f5-01-ticket.md) |
| No project named | The name removed from every file before P10, but the P10 roadmap page, the ticket folders of P10 and the decision of that move; a convention rule failing on it; the interview's coverage made generic; the exception prefix renamed (Proposed: `HS`) | The P9 roadmap, T9.89 |
| The screencast | Every command and group with its menu, each one the sample can run shown running, in colour and in chapters | [📌 REQ-T11-09](../../03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) |

## 🖋️ Decided by

The owner, on 2027-01-02: that every stage before P10 works whatever the harness structure and the AI tools supported; that a missing capability is reached by the engine another way with the same result; that an unknown harness is read through a profile file that an agent drafts; that the import of specifications is generic by the same idea; that T9.80 is finished as it is and generalised afterwards; that the screencast shows every command and screen, filmed in colour and tested plain; and that no project is named before P10, the interview's coverage catalogue, the bootstrap harness with `AGENT.md`, the exception prefix and the ticket history included, with every rule's content unchanged and the engine proven on other projects as well, cleaned on a branch of specifications and then by a ticket of P9. Proposed by Claude and marked "(Proposed)" on their pages: the place and the format of the profile files, the names of the options, the fallback of each capability, the list of the lacks that stay, the length of the main cut, the new exception prefix, and the split of the work into the tickets of E9.13.

## 🌱 Consequences

- A new epic of [P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), E9.13, with T9.82 to T9.89, and T9.81, the screencast in colour, in E9.9. T9.79 is rewritten: a conversion of any layout through a spec profile, its ID kept. T9.80 is finished as it is, and T9.86 turns its reading into the generic reader of harness profiles, with the bootstrap harness format as the first built-in one.
- Each new ticket is proven on neutral sample projects of several harness and specification layouts, at least each built-in profile and one unknown layout drafted into a profile, never on a named project; checking the engine on the project it was extracted from belongs to P10.
- T9.89 removes the name of that project from every file before P10 and adds the convention rule that keeps it out; it renames nearly every file, so it starts only when no other ticket is open.
- T9.70 waits for the nine new tickets, since 1.0.0 comes with every epic of P9 ([D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)). The sprints of P9 grow to S39, and P10 moves to S40 with nothing else changed: this decision plans nothing of P10.
- The bootstrap harness of this repository is carried over through its built-in profile when the engine replaces it (Proposed).
- The rule of [REQ-T05-07](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) stays: a lack is still reported, and now also replaced wherever a tool-neutral way exists.
- It rules out a stage that works on some tools only, a reader written in code for one harness or one layout, an agent that writes a profile nobody confirmed, and an agent that gives or carries an approval ([REQ-T08-04](../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🔗 Related

[D7 AI coding tools of the first release](d7-ai-coding-tools-of-the-first-release.md), [D11 `adopt` extracts the rules from four sources](d11-adopt-extracts-from-four-sources.md), [D49 Nothing is written without the person's approval, nor into the engine's own repository](d49-nothing-written-without-the-person-s-approval.md), [D64 Promotion](../distribution/d64-promotion.md), [D65 The first published release is 1.0.0, with every P9 epic](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md), [F2 Project adoption](../../02-functional/f02-project-adoption/README.md), [T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)

---

⬆️ [Up](README.md)
