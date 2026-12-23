# 🎫 T3.03: Hooks that format and check edited files, per language pack

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.03](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- The hook command `hscaffold hook <name>` (Proposed name, Q10), in `src/hscaffold/command/hook.py`, which reads the tool's event and calls a module, as [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) states for `format-edited` and `check-touched`.
- The format step in `src/hscaffold/module/rule/hook/format/`: it finds the formatter of the language pack whose pattern matches the edited file, checks that the formatter and the files it needs exist, and runs it on that file only, as [UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) describes.
- One hook set per pack, in `src/hscaffold/pack/python/hook/` and `src/hscaffold/pack/typescript/hook/`: the formatter and the checks of the layer touched, as pack data.
- A hook that never fails on a missing tool: it exits 0 and says which tool is missing, as [BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md) states and [REQ-T13-02](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md) requires.
- The tests in `tests/module/rule/hook/format/`, `tests/pack/python/hook/` and `tests/pack/typescript/hook/`.

## 📚 Features, use cases and business rules

- [📝 UC-F7-04 Format and check edited files through hooks](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)
- [📏 BR-F7-03 A hook never fails on a missing tool](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)
- [📌 REQ-T13-01 One catalogue of hooks, run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [📌 REQ-T13-02 One hook contract for every AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)
- [🔌 I-T13-01 Hook contract](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places `command/`, `module/rule/` and the packs under `pack/`.
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md): the hook catalogue and the contract the hooks follow.
- [🔌 I-T13-01 Hook contract](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): one class per hook in `src/hscaffold/module/rule/hook/`, reading a `HookEvent` and returning a `HookDecision`.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a command that prints one line per finding or missing tool, and no screen.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md): the hook behaves the same on Windows, macOS and Linux, through the frozen binary (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** the Python pack and an edited `.py` file, **when** the format hook runs, **then** only that file is formatted by the pack's formatter. ([📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
2. **Given** an edited `.ts` file in a TypeScript project, **when** the format hook runs, **then** the TypeScript pack's formatter formats it. ([📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
3. **Given** the formatter is not installed, **when** the format hook runs, **then** it exits 0 and prints the name of the missing tool. ([📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
4. **Given** an edited file no pack's formatter matches, **when** the format hook runs, **then** it does nothing and exits 0. ([📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
5. **Given** a formatter that fails on the file, **when** the format hook runs, **then** it exits 0, prints the formatter's message and leaves the file as it is. ([📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
6. **Given** a worker whose change fails a check of the layer it touched, **when** it stops, **then** the failures go back to the agent, and after two rounds the worker is let go. ([📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
7. **Given** the hooks run through the frozen binary, **when** an agent edits a file on Windows, macOS and Linux, **then** the same hook behaves the same, without a shell script. ([📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))

## 🚫 Out of scope

- The rest of the hook catalogue (Git and ownership guards, session sync, CI role guard, status line), see [T3.13](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The rule index, pages and enforcement registry, see [T3.01](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The rules rendered for each AI coding tool, see [T3.02](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The byte budget of what every session loads, see [T3.04](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- Q10 (hooks on Windows) is still open: the command name `hscaffold hook <name>` and the frozen binary are its Proposed answer, taken here as written.
- The hook names `format-edited` and `check-touched` and the keys `rules.hooks.format`, `rules.hooks.check` and `rules.hooks.max-fix-rounds` (default 2) are Proposed in UC-F7-04 and REQ-T13-01, taken as written.
- The roadmap row names the format step only for `src/hscaffold/module/rule/hook/format/`; where the check step of UC-F7-04 (layers touched, two fix rounds) is built is not stated, so it is taken as part of the same command and the pack hook sets.
- Which formatter and which layer checks each pack uses is not stated; none is invented, and each pack declares its own as pack data.
- The wiring of the hooks into each AI tool's settings belongs to the adapters (REQ-T13-01), and is not built here.
