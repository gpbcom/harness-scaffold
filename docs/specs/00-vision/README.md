🏠 [Harness-Scaffold specifications](../README.md) › 🎯 Vision

# 🎯 Vision

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🎯 What Harness-Scaffold is

Harness-Scaffold is an open-source **engine** and its command line, **`hscaffold`**, that give a software team the
AI-agent harness the project the engine was extracted from is built with ([D1](../06-decisions/vision/d1-engine-plus-generated-configuration.md),
[D16](../06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md)). The harness is what lets AI coding agents
work on a project in parallel, safely and to the team's standards:

- **Specifications** written first, one page per item with its ID, from templates, and checked
  ([F4](../02-functional/f04-specifications/README.md));
- **rules** with the tests, hooks and checks that enforce them ([F7](../02-functional/f07-rules-and-enforcement/README.md));
- **tickets** from a phased roadmap, planned as task graphs, run by agents in waves in their own worktrees, verified,
  reviewed, then committed once ([F5](../02-functional/f05-tickets/README.md));
- the **board**, **GitFlow** with automerge pull requests, and the **release**
  ([F6](../02-functional/f06-board-gitflow-and-release/README.md));
- a **QA persona fleet** that tests the product as its users would ([F8](../02-functional/f08-qa-persona-fleet/README.md));
- **teamwork**: several people on one project, each from their own machine ([F9](../02-functional/f09-team-collaboration/README.md));
- **mock-ups and screenshots** of every screen of a graphical interface, generated or reverse engineered
  ([F10](../02-functional/f10-ui-mock-ups-and-screenshots/README.md));
- a **requirements interview** that defines the functional and technical requirements and writes the record the
  specifications are generated from ([F11](../02-functional/f11-requirements-interview/README.md)).

**Battle tested.** Harness-Scaffold is not a design on paper: the harness it generalises is the one **the source project is
built with**, every day, from its specifications and roadmap to its parallel ticket runs, verification and reviews:
61 tickets merged in its first week, with one person, on Claude Code and GitHub. Its releases and its QA fleet are not
proven yet, and the source project moves onto the engine in the last phase to prove it again. The
project's benchmark gives the evidence and its limits ([D26](../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md),
[D31](../06-decisions/distribution/d31-repository-description-and-topics.md)).

The engine holds the logic once, tested once. Each project holds only the thin files generated for it: the agents,
skills, rules, hooks and CI of its AI coding tools, languages and hosts
([D1](../06-decisions/vision/d1-engine-plus-generated-configuration.md),
[D15](../06-decisions/product/d15-managed-files-plus-overrides.md)).

## 🩹 The problem

The source project's harness works, but it is welded to the source project: its Python lives in the repository (`<project>_harness`), its
agents and workflows are Claude Code's, its board is GitHub Projects, its checks know uv and pnpm. Another team, or
another project of the same owner, cannot reuse it without copying and rewriting it, and every copy then drifts on its
own. The Arrow specifications project showed the same need on Bitbucket, with other languages.

## 🎯 Objectives

1. **Any language:** Python and JavaScript/TypeScript first, Go and Rust by adding a language pack, never by changing
   the engine ([D3](../06-decisions/product/d3-language-packs.md)).
2. **Any Git host:** GitHub, GitLab, Bitbucket and plain Git ([D5](../06-decisions/product/d5-git-hosts-of-the-first-release.md)).
3. **Any project-management tool:** GitHub Projects, Jira, GitLab issues and boards
   ([D6](../06-decisions/product/d6-project-management-tools-of-the-first-release.md)).
4. **Any AI coding tool:** Claude Code and Codex first, Gemini CLI and Cursor too, at project or global scope
   ([D7](../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md),
   [D24](../06-decisions/product/d24-project-or-global-scope.md)).
5. **Easy to install everywhere:** Windows, macOS and Linux, with or without Python
   ([D17](../06-decisions/distribution/d17-install-channels.md)).
6. **Easy to start:** an empty project set up step by step in a rich terminal, an existing project adopted with its
   rules extracted ([D10](../06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md),
   [D11](../06-decisions/product/d11-adopt-extracts-from-four-sources.md)).
7. **A team, not one person:** several people work on one project at once, each from their own machine, with
   claims, approvals by the people named for them and shared progress
   ([D27](../06-decisions/product/d27-several-people-work-with-the-tool.md)).
8. **Every screen seen before it is built:** for projects with a web, mobile or desktop interface, mock-ups and
   screenshots of every screen state generated from the specifications, and reverse engineered from an existing
   application ([D28](../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).
9. **Flowcharts everywhere:** every use case and flow has its flowchart
   ([D29](../06-decisions/product/d29-flowcharts-are-mandatory.md)).
10. **The source project uses it:** The source project's own harness is replaced by the engine once it is finished
   ([D26](../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)).

## 👤 Who it is for

The [personas](../01-users/personas/README.md): the team lead who sets a project up, the developer who works its
tickets with agents, the maintainer who adopts an existing codebase, the platform engineer who installs it on every
machine and in CI, the product owner who writes the specifications and approves the plans, the QA lead, and the
contributor who writes a new language pack or adapter.

## 🎯 Positioning (Proposed)

Harness-Scaffold is not an AI coding tool: it drives the ones a team already uses. It is not a project template
either: the files it generates stay managed and upgradable ([D15](../06-decisions/product/d15-managed-files-plus-overrides.md)).
What it adds is the method around the agents: specifications first, enforced rules, planned parallel work, human
approval of plans and code, and black-box QA.

How it compares with the other spec-driven and agent-orchestration tools (BMAD Method, GitHub Spec Kit and others), and
when to use which, is in the project's benchmark.

## 🔖 V2

V2 adds twenty-one things to the engine so that it can be rated at least as well as BMAD and OpenSpec on every criterion that can be built, proven by a scripted head-to-head, the exit test of 1.0 ([D46](../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). It follows one rule, the owner's: its checks add safety and never change the overall behaviour. Every new key is optional and defaults to today's behaviour, and when a check finds something fishy, its only effect is a clarification question to the person, with the recommended option first, applied only with their approval. The one exception is a verified assignee before a ticket is planned or run ([D47](../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D44](../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)). The workflows themselves become provider-neutral data ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).

## 📜 Licence

Apache-2.0 ([D8](../06-decisions/vision/d8-apache-2-licence.md)). The source project stays under AGPL-3.0.

## 🛣️ First version and roadmap

The first version holds the five modules of [D9](../06-decisions/product/d9-modules-of-the-first-release.md) and the
adapters of D5 to D7, delivered in eleven phases, P0 to P10, the last one moving the source project onto the engine: see the
[roadmap](roadmap/README.md).

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📖 |  | [Glossary](glossary.md) | 🔄 |
| 🛣️ |  | [Roadmap](roadmap/README.md) | 🔄 |

---

⬆️ [Up](../README.md) · ➡️ [Users](../01-users/README.md)
