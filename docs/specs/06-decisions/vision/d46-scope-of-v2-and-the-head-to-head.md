🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🎯 [Vision and project](README.md) › 📜 D46 The scope of V2 and the head-to-head

# 📜 D46 The scope of V2 and the head-to-head

**Status:** ✅ decided by the owner on 2026-12-11

## 🗺️ Context

The owner asked for Harness-Scaffold to beat BMAD and OpenSpec in every aspect. The benchmark of BMAD and OpenSpec (2026-12-03) rates each contender criterion by criterion. Harness-Scaffold leads on what a script enforces: approval gates, one commit per ticket, file ownership, the start rule, managed and drift-checked files, and specifications with IDs. It loses or ties on the reach of AI tools and trackers, elicitation, the change format and the checks of wording. The benchmark read the contenders' sources and never ran them. Two aspects cannot be built: maturity and community, which are earned after a public launch ([D51](../distribution/d51-the-repository-goes-public-once-p5-is-done.md)).

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **"Every aspect" means every benchmark criterion that can be built, proven by a scripted head-to-head. Community and maturity are tracked, not part of the exit test** | A claim that can be tested, and a 1.0 that does not wait for stars |
| Every criterion, community and maturity included | Honest to the letter, but it moves 1.0 to when the stars come |
| No head-to-head, a rating on paper | Nothing to build, but no proof |

## 🔑 Choice

V2 adds 21 things, each landing in the phase that builds its capability. They are:

1. A common layer for any AI coding tool (`AGENTS.md` and Agent Skills): [REQ-T05-11](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md).
2. Adapters for Linear, Trello, Notion and Shortcut: [REQ-T04-08](../../03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md) to [REQ-T04-11](../../03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md).
3. A generic language pack: [REQ-T02-06](../../03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md).
4. A `quick` workflow pack for small tickets: [UC-F5-12](../../02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md).
5. Facilitation of the interview (panel of role agents, PRFAQ, three bands): [UC-F11-08](../../02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md).
6. Change proposals as deltas, opt-in: [UC-F4-11](../../02-functional/f04-specifications/use-cases/uc-f4-11-propose-a-change-as-a-delta.md).
7. Wording rules in `spec check`: [UC-F4-08](../../02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md).
8. What a change touches, `spec impact`: [UC-F4-10](../../02-functional/f04-specifications/use-cases/uc-f4-10-list-what-a-change-touches.md).
9. `covers` in plan tasks, and the plan questions: [BR-F5-14](../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md).
10. Review lenses in parallel: [REQ-T06-17](../../03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md).
11. A glossary and terminology drift check: [BR-F4-10](../../02-functional/f04-specifications/business-rules/br-f4-10-one-term-one-word.md).
12. A contradiction search: [UC-F4-09](../../02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md).
13. Measurable quality words: [BR-F4-09](../../02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md).
14. Packs from a Git repository, versioned, signed and pinned: [REQ-T01-07](../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).
15. A three-way merge of an overridden managed file: [BR-F3-10](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md).
16. Importers from BMAD and OpenSpec projects: [UC-F2-08](../../02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md).
17. A scan of skills and hooks before they are written: [REQ-T08-06](../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md).
18. The efficiency report of an epic: [UC-F7-10](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-10-write-the-efficiency-report-of-an-epic.md).
19. A plugin in the AI coding tools' marketplaces: [REQ-T10-08](../../03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md).
20. Domains and programmes over several repositories: a question, after 1.0 ([Q16](../../07-questions/q16-domains-and-programmes-over-several-repositories.md)).
21. Telemetry, opt-in and off by default: [D50](../product/d50-telemetry-opt-in-and-off-by-default.md).

**"Beat in every aspect"** means every criterion of the benchmark that can be built is at least as well rated for Harness-Scaffold as for BMAD or OpenSpec, and every criterion that nobody wins (contradictions, terminology drift, meaning across the whole corpus) has a check. It is proven by a **scripted head-to-head**: the same two sample projects, one new and one existing, are taken through BMAD, OpenSpec and Harness-Scaffold, and the benchmark is scored again on what was measured (tokens, time, the person's minutes, defects found after the merge, ambiguities found). The re-scored matrix is the exit test of 1.0 ([REQ-T11-06](../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)).

**Community and maturity** are tracked, not part of the exit test. Domains and programmes come after 1.0, if [Q16](../../07-questions/q16-domains-and-programmes-over-several-repositories.md) says so. Every addition keeps today's behaviour by default ([D47](d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option.

## 🌱 Consequences

- No claim of "beats" is made before the head-to-head runs. Until then it means "rated at least as well on paper".
- The published benchmark ([REQ-T11-10](../../03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md), [D64](../distribution/d64-promotion.md)) takes the engine's measured figures from the head-to-head and scores the engine as its released version only.
- The pages of [P3](../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md) to [P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md) gain the tickets of the additions, and T9.15 builds the head-to-head and is a prerequisite of the 1.0 release.
- Judgement stays judgement: panels and review lenses are agents, and what V2 adds is the scripts around them and the person's approval.
- It rules out a claim without a measure, and a 1.0 held back by the number of stars.

## 🔗 Related

[D26 The source project moves onto the engine](d26-simpleerp-moves-onto-the-engine.md), [D47](d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D50](../product/d50-telemetry-opt-in-and-off-by-default.md), [D51](../distribution/d51-the-repository-goes-public-once-p5-is-done.md), [the roadmap](../../00-vision/roadmap/README.md)

---

⬅️ [D26 The source project moves onto the engine](d26-simpleerp-moves-onto-the-engine.md) · ⬆️ [Up](README.md) · ➡️ [D47 V2 keeps today's behaviour and asks when in doubt](d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
