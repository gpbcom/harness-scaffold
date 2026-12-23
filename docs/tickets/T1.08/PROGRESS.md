# 🎫 T1.08: Gemini CLI adapter, progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T05-04](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📏 BR-F3-04 A project file wins over the global file of the same name](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F3-01 Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📜 D7 AI coding tools of the first release](../../specs/06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-04 20:32 | Plan written: 10 tasks, 5 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-04 20:32 | Plan check failed: 8 problems | ticket-plan | ⚠️ |
| 2026-12-06 11:32 | Plan written: 10 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-06 12:28 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-06 13:35 | Plan changed: entry-point group hscaffold.ai_tools, as the packaging standard refuses hyphens (D38, #201) | owner | 🟢 Approved (TKT-11) |
| 2026-12-06 14:12 | 📝 Plan amended: _tier_models, _version and forbidden_actions come from the base AiToolAdapter (T1.07 K13), the adapter only sets TIER_MODELS and FORBIDDEN_ACTIONS (Cursor keeps its own _version) | owner, 2026-12-06 | 🟢 approved, plan checks pass |
| 2026-12-06 14:17 | 📝 Plan amended: no registration here (pyproject.toml, uv.lock, registry tests and the ai README move to T1.11), area narrowed to its own tests folder, so T1.08, T1.09 and T1.12 run in parallel (#203) | owner, 2026-12-06 | 🟢 approved, plan and ticket checks pass |
| 2026-12-06 14:57 | No task owned packs/python/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned packs/python/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned packs/typescript/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned packs/typescript/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/bitbucket/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/bitbucket/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/github/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/github/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/gitlab/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/gitlab/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/plain/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/git/plain/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/pm/github_projects/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/pm/github_projects/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/pm/gitlab/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/pm/gitlab/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/pm/jira/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/adapters/pm/jira/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/credentials/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/credentials/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/adoption/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/adoption/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/board/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/board/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/qa/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/qa/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/rules/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/rules/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/setup/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/specs/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/specs/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/tickets/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/modules/tickets/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/orchestrator/.graphify/GRAPH_REPORT.md: given to K10 | doc-writer | ➕ added |
| 2026-12-06 14:57 | No task owned src/hscaffold/orchestrator/.graphify/graph.svg: given to K10 | doc-writer | ➕ added |
| 2026-12-06 15:03 | Integrate (Waves) | runner | ✅ 6 integrated, 0 blocked, not committed |
| 2026-12-06 15:03 | Wave 1: 6 of 6 tasks done | workers | ✅ |
| 2026-12-06 15:03 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-06 15:03 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-06 15:03 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-06 15:03 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-06 15:03 | Wave 4: 1 of 1 tasks done | workers | ✅ |
| 2026-12-06 15:03 | Verify 1 | verifier | ❌ 2 failures |
| 2026-12-06 15:03 | Integrate (Verify) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-06 15:03 | Verify 2 | verifier | ✅ passed |
| 2026-12-06 15:03 | Review 1 (full) | reviewer | ⚠️ 2 blocking, 5 follow-ups |
| 2026-12-06 15:03 | Integrate (Review): hand-off of K10 refused as a whole, out of its scope: src/hscaffold/adapters/git/bitbucket/.graphify/GRAPH_REPORT.md, src/hscaffold/adapters/git/bitbucket/.graphify/graph.svg, src/hscaffold/adapters/git/github/.graphify/GRAPH_REPORT.md, src/hscaffold/adapters/git/github/.graphify/graph.svg, src/hscaffold/adapters/git/gitlab/.graphify/GRAPH_REPORT.md, src/hscaffold/adapters/git/gitlab/.graphify/graph.svg, src/hscaffold/adapters/git/plain/.graphify/GRAPH_REPORT.md, src/hscaffold/adapters/git/plain/.graphify/graph.svg, src/hscaffold/adapters/pm/github_projects/.graphify/GRAPH_REPORT.md, src/hscaffold/adapters/pm/github_projects/.graphify/graph.svg, src/hscaffold/adapters/pm/gitlab/.graphify/GRAPH_REPORT.md, src/hscaffold/adapters/pm/gitlab/.graphify/graph.svg, src/hscaffold/adapters/pm/jira/.graphify/GRAPH_REPORT.md, src/hscaffold/adapters/pm/jira/.graphify/graph.svg, src/hscaffold/credentials/.graphify/GRAPH_REPORT.md, src/hscaffold/credentials/.graphify/graph.svg, src/hscaffold/modules/adoption/.graphify/GRAPH_REPORT.md, src/hscaffold/modules/adoption/.graphify/graph.svg, src/hscaffold/modules/board/.graphify/GRAPH_REPORT.md, src/hscaffold/modules/board/.graphify/graph.svg, src/hscaffold/modules/qa/.graphify/GRAPH_REPORT.md, src/hscaffold/modules/qa/.graphify/graph.svg, src/hscaffold/modules/rules/.graphify/GRAPH_REPORT.md, src/hscaffold/modules/rules/.graphify/graph.svg, src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md, src/hscaffold/modules/setup/.graphify/graph.svg, src/hscaffold/modules/specs/.graphify/GRAPH_REPORT.md, src/hscaffold/modules/specs/.graphify/graph.svg, src/hscaffold/modules/tickets/.graphify/GRAPH_REPORT.md, src/hscaffold/modules/tickets/.graphify/graph.svg, src/hscaffold/orchestrator/.graphify/GRAPH_REPORT.md, src/hscaffold/orchestrator/.graphify/graph.svg, src/hscaffold/packs/python/.graphify/GRAPH_REPORT.md, src/hscaffold/packs/python/.graphify/graph.svg, src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md, src/hscaffold/packs/typescript/.graphify/graph.svg | ticket_tree.py | ⛔ |
| 2026-12-06 15:03 | Integrate (Review) | runner | ✅ 0 integrated, 37 blocked, not committed |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/bitbucket/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/bitbucket/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/github/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/github/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/gitlab/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/gitlab/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/plain/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/git/plain/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/pm/github_projects/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/pm/github_projects/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/pm/gitlab/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/pm/gitlab/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/pm/jira/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/adapters/pm/jira/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/credentials/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/credentials/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/adoption/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/adoption/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/board/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/board/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/qa/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/qa/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/rules/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/rules/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/setup/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/specs/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/specs/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/tickets/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/modules/tickets/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/orchestrator/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: src/hscaffold/orchestrator/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: packs/python/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: packs/python/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: packs/typescript/.graphify/GRAPH_REPORT.md blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Review: packs/typescript/.graphify/graph.svg blocked K10 and no task owned it: given to K10, retried once (LV-P0-02) | ticket_tree.py | ➕ |
| 2026-12-06 15:03 | Integrate (Review): hand-off of K10 refused as a whole, out of its scope: src/hscaffold/packs/python/.graphify/GRAPH_REPORT.md, src/hscaffold/packs/python/.graphify/graph.svg, src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md, src/hscaffold/packs/typescript/.graphify/graph.svg | ticket_tree.py | ⛔ |
| 2026-12-06 15:03 | Integrate (Review) | runner | ✅ 0 integrated, 5 blocked, not committed |
| 2026-12-06 15:03 | Review 2 (confirm fixes) | reviewer | ⚠️ 2 blocking, 1 follow-ups |
| 2026-12-06 15:03 | Integrate (Review) | runner | ✅ 1 integrated, 1 blocked, not committed |
| 2026-12-06 15:03 | Review 3 (confirm fixes) | reviewer | ⚠️ 1 blocking, 0 follow-ups |
| 2026-12-06 15:03 | Stopped: blocking review findings left after the fix rounds; the person decides. Open: src/hscaffold/adapters/ai/README.md: Owner K10, or a fix task the coordinator gives this file to. Still not resolved in round 3. The fix diff since tree 259ac01 does not touch this file, and the T1.08 diff (`ticket_tree.py diff --ticket T1.08 --name-only`) does not list it at all. The only uncommitt | workflow | ❌ |
| 2026-12-06 15:03 | Work left uncommitted in /home/guillaume/Documents/Projects/Others/harness-scaffold on feature/tickets; /ticket-run T1.08 continues it | workflow | ⚠️ |
| 2026-12-06 15:08 | 📝 Plan amended | owner | K10 writes the Gemini README only; src/hscaffold/adapters/ai/README.md is T1.12's, and T1.11 names Gemini there |
| 2026-12-06 15:11 | Verify 1 | verifier | ✅ passed |
| 2026-12-06 15:11 | Review continued: 1 blocking finding(s) of the previous run to confirm | reviewer | 🔁 |
| 2026-12-06 15:11 | Review 1 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-06 15:11 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-06 15:13 | 🟢 Push approved | owner | Code review passed on 2026-12-06; follow-ups to T1.11 and the backlog |
| 2026-12-06 15:14 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-06 15:14 | Verify 1 (1 not applicable) | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| src/hscaffold/adapters/ai/gemini/gemini_adapter.py src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py | For T1.11, not this ticket. The real `hscaffold upgrade` looks up each template at `templates_folder / spec.template`, for example `templates/gemini-instructions`. No adapter's files sit at that path: Gemini's, Codex's and Claude Code's are all missed. So AC1 and AC2 are proven only by a simulated generation with Generation and TemplateRenderer, not by the command itself. Gemini also has no `templates()`, unlike Codex and Claude Code, and its `templates.yaml` duplicates the TEMPLATES ClassVar. Give the adapters one way to resolve templates, read the catalogue once, and add an upgrade test with the real Gemini adapter once it is registered. |
| src/hscaffold/adapters/ai/gemini/gemini_adapter.py tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_lacks.py | FORBIDDEN_ACTIONS uses 'git commit' with a space. Claude Code and Codex use the kebab-case 'git-commit' (D38), so the 'generic' names differ between adapters. The person-only calls ('write-plan-approval', 'write-push-approval') that Claude Code lists are also missing. Align the generic names and the list across the adapters, ideally in one place. |
| src/hscaffold/adapters/ai/gemini/gemini_adapter.py | For P5. The prompt goes on argv after `-p`, while Codex sends it on stdin. Long ticket prompts can pass the Windows command-line limit of 32,767 characters. Consider sending the prompt on stdin, which Gemini CLI appends to `-p`, before the headless run is delivered. |
| src/hscaffold/adapters/ai/gemini/gemini_adapter.py tests/adapters/ai/gemini/gemini_adapter/test_gemini_adapter_scopes.py | SCOPE_PRECEDENCE is read by no code, and the test only asserts the constant. Either drop it, or let the engine read precedence from the adapter when T1.10/T1.11 resolve the two scopes. |
| src/hscaffold/adapters/ai/gemini/README.md | The 'Git history is protected' bullet cites TKT-5 and TKT-15, which are bootstrap-harness rules. Cite the product requirement REQ-T08-04 instead. |
| docs/tickets/T1.08/PLAN.md docs/tickets/T1.08/PROGRESS.md | The fix round gave K10 36 graphify files of folders this ticket does not change (packs/python, packs/typescript, adapters/git/*, adapters/pm/*, credentials, modules/*, orchestrator), and logged them in PROGRESS.md as 'No task owned ... given to K10'. None of them is modified, so nothing ships. But owning them widens the files that the start rule sees for T1.08, and this plan change was not approved by the person. Remove them from K10's files, or record why they belong to this ticket. |
| docs/tickets/T1.11/PLAN.md src/hscaffold/adapters/ai/README.md | The owner moved the Gemini wording of the ai/ README to T1.11 (T1.11 TICKET.md, scope line and AC7, 2026-12-06). But T1.11's PLAN.md (line 62) still lists src/hscaffold/adapters/ai/README.md as a container README that no task owns, and line 22 and line 136 of that README still call `gemini/` a placeholder. T1.11's plan needs a task that owns the file and rewrites those lines: Gemini CLI adapter delivered by T1.08 and registered by T1.11, GeminiAdapter in the class diagram, `gemini/` in the step 3 list and the Structure tree, and a link to `gemini/README.md`. Until T1.11 merges, the ai/ README on develop understates the code. The owner accepted that. |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T1.08` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-04 20:18:23 |
| 🕒 Last activity | 2026-12-06 15:15:36 |
| ⏱️ **Overall ticket time** (first start to last activity) | **42h57m13s** |
| 🤖 Time with agents working (sum of runs) | 59m00s |
| ⏸️ Time between runs (approvals, fixes) | 41h58m12s |
| 🔁 Workflow runs | 5 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **19.38M** |
| 📦 Context of a step's first call (smallest · median · largest) | 29k · 31k · 127k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 226k | 1.88M | 4.56M | **6.67M** |
| 🔵 sonnet | 0k | 94k | 722k | 4.86M | **5.67M** |
| 🟣 opus | 0k | 218k | 529k | 6.29M | **7.04M** |
| **All models** | 0k | 538k | 3.14M | 15.70M | **19.38M** |

### 1. ticket-plan · 2026-12-04 20:18:23 to 20:32:29 · ⏱️ 14m06s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 20:18:23 | 20:19:21 | 0m58s | 2 |
| Check | 20:19:22 | 20:19:26 | 0m04s | 1 |
| Plan | 20:19:26 | 20:30:47 | 11m20s | 1 |
| Write | 20:30:47 | 20:32:29 | 1m42s | 3 |

Tokens of this run: 0k · 130k · 431k · 1.80M · **2.36M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T1.08 | 🟢 haiku | 20:18:23 | 20:18:27 | 0m04s | 0k | 0k | 28k | 32k | **61k** |
| ✅ ticket-writer T1.08 | 🔵 sonnet | 20:18:28 | 20:19:21 | 0m53s | 0k | 9k | 58k | 404k | **473k** |
| ✅ check TICKET.md T1.08 | 🟢 haiku | 20:19:22 | 20:19:26 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ planner T1.08 | 🟣 opus | 20:19:26 | 20:30:47 | 11m20s | 0k | 91k | 103k | 1.00M | **1.20M** |
| ✅ scribe T1.08 | 🟢 haiku | 20:30:47 | 20:32:11 | 1m24s | 0k | 26k | 150k | 262k | **439k** |
| ✅ check PLAN.md T1.08 | 🟢 haiku | 20:32:12 | 20:32:26 | 0m14s | 0k | 2k | 31k | 32k | **66k** |
| ✅ event plan check T1.08 | 🟢 haiku | 20:32:26 | 20:32:29 | 0m03s | 0k | 0k | 29k | 32k | **61k** |

### 2. ticket-plan · 2026-12-06 11:15:02 to 11:33:05 · ⏱️ 18m03s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:15:02 | 11:15:21 | 0m19s | 2 |
| Check | 11:15:21 | 11:15:26 | 0m04s | 1 |
| Plan | 11:15:26 | 11:28:16 | 12m49s | 1 |
| Write | 11:28:16 | 11:33:05 | 4m49s | 2 |

Tokens of this run: 0k · 197k · 495k · 2.95M · **3.64M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T1.08 | 🟢 haiku | 11:15:02 | 11:15:07 | 0m05s | 0k | 0k | 31k | 29k | **61k** |
| ✅ ticket-writer T1.08 | 🔵 sonnet | 11:15:08 | 11:15:21 | 0m13s | 0k | 2k | 44k | 112k | **158k** |
| ✅ check TICKET.md T1.08 | 🟢 haiku | 11:15:21 | 11:15:26 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ planner T1.08 | 🟣 opus | 11:15:26 | 11:28:16 | 12m49s | 0k | 96k | 141k | 2.10M | **2.34M** |
| ✅ scribe T1.08 | 🟢 haiku | 11:28:16 | 11:32:53 | 4m37s | 0k | 96k | 218k | 644k | **959k** |
| ✅ check PLAN.md T1.08 | 🟢 haiku | 11:32:55 | 11:33:05 | 0m10s | 0k | 1k | 30k | 32k | **64k** |

### 3. ticket-run · 2026-12-06 14:42:58 to 15:04:15 · ⏱️ 21m16s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 14:42:58 | 14:43:20 | 0m22s | 4 |
| Waves | 14:43:20 | 14:49:37 | 6m16s | 14 |
| Verify | 14:49:37 | 14:51:33 | 1m55s | 5 |
| Review | 14:51:33 | 15:03:22 | 11m48s | 12 |
| Finish | 15:03:22 | 15:04:15 | 0m52s | 2 |

Tokens of this run: 0k · 177k · 1.57M · 9.45M · **11.20M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.08 | 🟢 haiku | 14:42:58 | 14:43:14 | 0m16s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 1/3 T1.08 | 🟢 haiku | 14:43:14 | 14:43:19 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ outline 2/3 T1.08 | 🟢 haiku | 14:43:14 | 14:43:19 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ outline 3/3 T1.08 | 🟢 haiku | 14:43:14 | 14:43:20 | 0m05s | 0k | 1k | 29k | 32k | **62k** |
| ✅ K01 test-writer | 🔵 sonnet | 14:43:20 | 14:44:02 | 0m41s | 0k | 5k | 46k | 240k | **291k** |
| ✅ K02 test-writer | 🔵 sonnet | 14:43:21 | 14:44:39 | 1m17s | 0k | 12k | 60k | 495k | **568k** |
| ✅ K03 test-writer | 🔵 sonnet | 14:43:21 | 14:44:11 | 0m49s | 0k | 5k | 49k | 345k | **400k** |
| ✅ K04 test-writer | 🔵 sonnet | 14:43:21 | 14:44:06 | 0m44s | 0k | 4k | 42k | 395k | **443k** |
| ✅ K05 test-writer | 🔵 sonnet | 14:43:21 | 14:43:52 | 0m31s | 0k | 2k | 41k | 257k | **302k** |
| ✅ K06 test-writer | 🔵 sonnet | 14:43:21 | 14:44:56 | 1m34s | 0k | 13k | 63k | 743k | **819k** |
| ✅ integrate Waves | 🟢 haiku | 14:44:56 | 14:45:01 | 0m05s | 0k | 0k | 29k | 32k | **62k** |
| ✅ K07 implementer | 🔵 sonnet | 14:45:02 | 14:45:55 | 0m53s | 0k | 6k | 43k | 297k | **348k** |
| ✅ K08 implementer | 🔵 sonnet | 14:45:02 | 14:46:02 | 0m59s | 0k | 7k | 49k | 470k | **527k** |
| ✅ integrate Waves | 🟢 haiku | 14:46:05 | 14:46:34 | 0m29s | 0k | 0k | 29k | 32k | **63k** |
| ✅ K09 implementer | 🔵 sonnet | 14:46:34 | 14:47:59 | 1m24s | 0k | 13k | 58k | 464k | **536k** |
| ✅ integrate Waves | 🟢 haiku | 14:48:07 | 14:48:37 | 0m29s | 0k | 0k | 30k | 32k | **64k** |
| ✅ K10 doc-writer | 🟢 haiku | 14:48:37 | 14:49:32 | 0m54s | 0k | 11k | 65k | 415k | **493k** |
| ✅ integrate Waves | 🟢 haiku | 14:49:32 | 14:49:37 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ verifier round 1 | 🟢 haiku | 14:49:37 | 14:50:24 | 0m46s | 0k | 1k | 36k | 66k | **104k** |
| ✅ K01 test-writer (fix) | 🔵 sonnet | 14:50:24 | 14:50:40 | 0m16s | 0k | 1k | 32k | 149k | **182k** |
| ✅ K06 test-writer (fix) | 🔵 sonnet | 14:50:24 | 14:50:43 | 0m18s | 0k | 1k | 34k | 117k | **153k** |
| ✅ integrate Verify | 🟢 haiku | 14:50:43 | 14:50:49 | 0m05s | 0k | 0k | 29k | 33k | **63k** |
| ✅ verifier round 2 | 🟢 haiku | 14:50:49 | 14:51:33 | 0m43s | 0k | 0k | 30k | 71k | **102k** |
| ✅ reviewer round 1 | 🟣 opus | 14:51:33 | 14:54:57 | 3m23s | 0k | 18k | 124k | 2.38M | **2.52M** |
| ✅ K10 doc-writer (fix) | 🟢 haiku | 14:54:58 | 14:57:00 | 2m02s | 0k | 8k | 63k | 449k | **521k** |
| ✅ integrate Review | 🟢 haiku | 14:57:00 | 14:57:29 | 0m29s | 0k | 9k | 37k | 33k | **80k** |
| ✅ adopt Review | 🟢 haiku | 14:57:29 | 14:57:42 | 0m12s | 0k | 3k | 33k | 34k | **71k** |
| ✅ K10 doc-writer (fix) | 🟢 haiku | 14:57:42 | 14:59:35 | 1m52s | 0k | 7k | 57k | 370k | **435k** |
| ✅ integrate Review | 🟢 haiku | 14:59:35 | 14:59:43 | 0m07s | 0k | 1k | 30k | 33k | **65k** |
| ✅ verifier after review 1 | 🟢 haiku | 14:59:43 | 15:00:28 | 0m45s | 0k | 0k | 30k | 71k | **102k** |
| ✅ reviewer round 2 | 🟣 opus | 15:00:29 | 15:01:01 | 0m32s | 0k | 2k | 49k | 139k | **191k** |
| ✅ K10 doc-writer (fix) | 🟢 haiku | 15:01:01 | 15:01:54 | 0m52s | 0k | 9k | 63k | 575k | **648k** |
| ✅ integrate Review | 🟢 haiku | 15:01:54 | 15:02:00 | 0m05s | 0k | 0k | 29k | 33k | **63k** |
| ✅ verifier after review 2 | 🟢 haiku | 15:02:00 | 15:02:48 | 0m47s | 0k | 0k | 2k | 99k | **102k** |
| ✅ reviewer round 3 | 🟣 opus | 15:02:48 | 15:03:22 | 0m33s | 0k | 2k | 39k | 209k | **251k** |
| ✅ events T1.08 | 🟢 haiku | 15:03:22 | 15:03:57 | 0m35s | 0k | 11k | 46k | 38k | **96k** |
| ✅ scribe T1.08 | 🟢 haiku | 15:03:57 | 15:04:15 | 0m17s | 0k | 4k | 39k | 163k | **206k** |

### 4. ticket-run · 2026-12-06 15:08:42 to 15:12:14 · ⏱️ 3m32s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:08:42 | 15:09:08 | 0m26s | 4 |
| Waves | | | not run | 0 |
| Verify | 15:09:09 | 15:10:01 | 0m52s | 1 |
| Review | 15:10:02 | 15:11:06 | 1m04s | 1 |
| Finish | 15:11:06 | 15:12:14 | 1m07s | 5 |

Tokens of this run: 0k · 26k · 425k · 1.20M · **1.65M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.08 | 🟢 haiku | 15:08:42 | 15:09:00 | 0m18s | 0k | 2k | 32k | 33k | **68k** |
| ✅ outline 1/3 T1.08 | 🟢 haiku | 15:09:00 | 15:09:05 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ outline 2/3 T1.08 | 🟢 haiku | 15:09:00 | 15:09:05 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ outline 3/3 T1.08 | 🟢 haiku | 15:09:00 | 15:09:08 | 0m08s | 0k | 1k | 30k | 32k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 15:09:09 | 15:10:01 | 0m52s | 0k | 0k | 29k | 71k | **101k** |
| ✅ reviewer round 1 | 🟣 opus | 15:10:02 | 15:11:06 | 1m04s | 0k | 5k | 71k | 465k | **542k** |
| ✅ events T1.08 | 🟢 haiku | 15:11:06 | 15:11:11 | 0m04s | 0k | 0k | 29k | 32k | **63k** |
| ✅ scribe T1.08 | 🟢 haiku | 15:11:11 | 15:11:31 | 0m19s | 0k | 4k | 46k | 114k | **165k** |
| ✅ explainer T1.08 | 🔵 sonnet | 15:11:11 | 15:12:06 | 0m55s | 0k | 8k | 67k | 321k | **397k** |
| ✅ docs check T1.08 1 | 🟢 haiku | 15:12:06 | 15:12:10 | 0m03s | 0k | 0k | 29k | 32k | **62k** |
| ✅ timings T1.08 | 🟢 haiku | 15:12:10 | 15:12:14 | 0m03s | 0k | 0k | 29k | 32k | **62k** |

### 5. ticket-run · 2026-12-06 15:13:35 to 15:15:36 · ⏱️ 2m01s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 15:13:35 | 15:13:58 | 0m23s | 4 |
| Waves | | | not run | 0 |
| Verify | 15:13:59 | 15:14:48 | 0m49s | 1 |
| Review | | | not run | 0 |
| Finish | 15:14:49 | 15:15:36 | 0m47s | 3 |

Tokens of this run: 0k · 7k · 213k · 297k · **517k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T1.08 | 🟢 haiku | 15:13:35 | 15:13:50 | 0m15s | 0k | 1k | 31k | 33k | **66k** |
| ✅ outline 1/3 T1.08 | 🟢 haiku | 15:13:50 | 15:13:55 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ outline 2/3 T1.08 | 🟢 haiku | 15:13:50 | 15:13:55 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ outline 3/3 T1.08 | 🟢 haiku | 15:13:50 | 15:13:58 | 0m08s | 0k | 1k | 30k | 32k | **65k** |
| ✅ verifier round 1 | 🟢 haiku | 15:13:59 | 15:14:48 | 0m49s | 0k | 0k | 29k | 36k | **66k** |
| ✅ events T1.08 | 🟢 haiku | 15:14:49 | 15:14:53 | 0m04s | 0k | 0k | 29k | 32k | **62k** |
| ✅ docs check T1.08 1 | 🟢 haiku | 15:14:54 | 15:14:58 | 0m03s | 0k | 0k | 3k | 58k | **62k** |
| ✅ integrator finish T1.08 | 🔵 sonnet | 15:14:58 | 15:15:36 | 0m37s | 0k | 0k | 30k | 38k | **68k** |
<!-- /timings -->
