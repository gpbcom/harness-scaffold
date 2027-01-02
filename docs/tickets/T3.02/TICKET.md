# 🎫 T3.02: Rules rendered for each AI coding tool

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.02](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- The rule index written into the instruction file of each adapter of P1 (Claude Code, Codex, Gemini CLI, Cursor), as managed files listed in the manifest, as [BR-F7-04](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md) states, in `src/hscaffold/module/rule/render/`, `src/hscaffold/adapter/ai/claude/`, `src/hscaffold/adapter/ai/codex/`, `src/hscaffold/adapter/ai/gemini/` and `src/hscaffold/adapter/ai/cursor/`.
- The language rules read from the packs, written only when that pack is chosen, as [BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) states, in `src/hscaffold/pack/python/rule/` and `src/hscaffold/pack/typescript/rule/`.
- The Python pack ships the rules of the source project's `AGENT.md` and their convention tests as enforcers, as [D21](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md) decides and [UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md) runs them.
- The tests in `tests/module/rule/render/` and `tests/contract/ai/rule/`.

## 📚 Features, use cases and business rules

- [📝 UC-F7-03 Run the convention tests of the language packs](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)
- [📏 BR-F7-04 Rules are rendered for each AI coding tool](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
- [📏 BR-F7-05 Language rules come from the language packs](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🗃️ E-F7-02 Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [📜 D21 Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md): the Python pack ships the rules of `AGENT.md` and their convention tests.

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places `module/rule/` (rules, enforcement, hooks, efficiency, F7), the adapters under `adapter/ai/` and the packs under `pack/`.
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md): each adapter owns the layout of its instruction file.
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): what a tool cannot load is reported.
- [📌 REQ-T07-02 Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md): the rendered files are listed in the manifest.
- [📌 REQ-T02-01 A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md): the language rules live in the packs.

## 🖥️ Screens touched

- ➖ No screen: the ticket writes instruction files and builds no screen.

## 📊 Budgets touched

- The ticket touches no budget: the byte budget of what every session loads is measured by T3.04.

## ☑️ Acceptance criteria

1. **Given** a project that chooses Claude Code, Codex, Gemini CLI and Cursor, **when** the rules are rendered, **then** the rules appear in the instruction file of each of the four tools and each file is listed in the manifest. ([📏 BR-F7-04](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
2. **Given** a tool that is not chosen, **when** the rules are rendered, **then** nothing is rendered for it. ([📏 BR-F7-04](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
3. **Given** a TypeScript-only project, **when** it is generated, **then** no rule of the Python pack and no Python convention test is written, and a language's rules appear only when its pack is chosen. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
4. **Given** a Python project generated by `hscaffold init`, **when** a file holds two classes, **then** the Python pack's convention test run in that project fails and names the file and the rule "one class per file". ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
5. **Given** each convention test of the Python pack, **when** it runs on its broken fixture, **then** it fails. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
6. **Given** a tool whose size limit is lower than the index, **when** the rules are rendered, **then** the render is shortened and a report names what was cut, never a silent cut. ([📏 BR-F7-04](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))

## 🚫 Out of scope

- The rule index, pages and enforcement registry, see [T3.01](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The hooks that format and check edited files, see [T3.03](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The byte budget of what every session loads, see [T3.04](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- Rules in any language, rule packs and rules turned off with their reason, see [T3.23](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) and [T3.26](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The common layer for any AI coding tool, `AGENTS.md` and Agent Skills, see [T3.31](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The instruction file paths of BR-F7-04 (`CLAUDE.md` and `.claude/rules/`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules/`) are Proposed there; this ticket takes them as written, to be confirmed by the owner.
- The roadmap row names no ticket for the TypeScript pack's rules beyond its path `src/hscaffold/pack/typescript/rule/`; the rules it ships are those its pack chooses (UC-F7-03), and none is invented here.
- The shortened render for a tool with a low size limit follows BR-F7-04 only; the limits per tool are those of the adapters of P1, and the default budget is T3.04's.
- "Run in a generated Python project" is read as the generated project's `tests/convention/` run by the Python pack's test command, as UC-F7-03 states.
