# 🎫 T3.08: Retro-specs: inventory per language pack, coverage and gate

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.08](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.2 Specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the folder from the templates, page creation, the checks and the retro-specs

## 🔭 What it delivers

- The inventory of the code each language pack scans (routes, jobs, events, states, screens), one item per line with its file, its line and the IDs it cites, and each item's owner, as [UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md) states, in `src/hscaffold/module/spec/inventory/`.
- The scanners of the Python pack in `src/hscaffold/extension/pack/python/code/item/` and of the TypeScript pack in `src/hscaffold/extension/pack/typescript/code/`, through the `scan(path, source)` operation of the [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Which pack scans which kind is set by this ticket (Proposed in the roadmap row).
- The coverage file of an owner, one row per item, written once and never overwritten, with its checks (empty, invalid, stale and missing rows), as [E-F4-03](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) states, in `src/hscaffold/module/spec/coverage/`.
- The pages drawn from the code and the findings of a retro-spec run, each fact the code shows but nothing states marked "(Proposed)", as [BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md) and [UC-F4-07](../../specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md) state.
- The gate that refuses a change adding an unspecified item, naming its kind, name, file and line, and never failing on code the change leaves alone, as [UC-F4-06](../../specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md) and [BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md) state, in `src/hscaffold/module/spec/gate/`.
- The command class `hscaffold spec retro` (names Proposed) in `src/hscaffold/command/spec/retro.py`, holding no logic, as the [repository layout](../../specs/03-technical/repository-layout.md) states.
- The tests in `tests/module/spec/inventory/`, `tests/module/spec/coverage/` and `tests/module/spec/gate/`, on a sample Python project and a sample TypeScript project.

## 📚 Features, use cases and business rules

- [📝 UC-F4-05 Specify existing code from the code](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)
- [📝 UC-F4-06 Gate the code a change adds](../../specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md)
- [📝 UC-F4-07 Collect the findings of a retro-spec run](../../specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md)
- [🔀 FL-F4-02 Specify code from the code](../../specs/02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📏 BR-F4-05 Every item the code adds is specified](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md)
- [🗃️ E-F4-03 Coverage row](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications and retro-specs (F4), and `command/` holds one Typer command class per command, holding no logic.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `scan(path, source)` returns the code items found, for the retro-spec coverage, and reports a file it cannot parse as a gap, not a failure.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the findings it prints are command line output.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): 10,000 source files are scanned for specifications coverage in under 60 seconds (NFR-PERF-03, Proposed).

## <a id="acceptance-criteria"></a>☑️ Acceptance criteria

1. **Given** a sample Python project with three routes and no specification, **when** the inventory runs, **then** it lists three items of kind route, each with its file and line. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md))
2. **Given** a sample TypeScript project with two screens, **when** the inventory runs, **then** it lists two items of kind screen. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md))
3. **Given** an inventory, **when** the skeleton of the coverage file is written twice, **then** the second run overwrites nothing and keeps the cells already filled. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md))
4. **Given** a coverage row with an empty cell, a cell naming an ID no page holds, or a stale row, **when** the coverage check runs, **then** it prints the file, the row and the reason. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md))
5. **Given** a kind no installed pack scans, **when** the skeleton is written, **then** the coverage file lists it as not scanned. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md))
6. **Given** a page drawn from the code, **when** it is opened, **then** its status is `🔄 drawn from the code`, every fact the code shows but nothing states is written "(Proposed)", and it keeps every section of its template in order. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F4-05](../../specs/02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md))
7. **Given** a change that adds a route with no cited ID and no coverage row, **when** the gate runs, **then** it exits 1 and prints the route's kind, name, file and line. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-06](../../specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md))
8. **Given** a change that leaves an unspecified legacy route alone, or adds a route with its coverage row, **when** the gate runs, **then** it exits 0. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-06](../../specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md))
9. **Given** a base the gate cannot read, **when** it runs, **then** it exits 2 and names the base. ([📏 BR-F4-05](../../specs/02-functional/f04-specifications/business-rules/br-f4-05-every-item-the-code-adds-is-specified.md), [📝 UC-F4-06](../../specs/02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md))
10. **Given** a journal with one writer report listing two probable bugs and one open question, **when** the findings are collected, **then** the page of the run has them under the owner, each with its source item or page. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F4-07](../../specs/02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md))

## 🚫 Out of scope

- The structural checks of the specifications, see [T3.07](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The done check that calls the gate, wired in P5, see [T5.08](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The semantic checks of wording, glossary and contradictions, see [T3.32](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Screen specifications drawn from the code and screenshots, see [T3.09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- The command names (`hscaffold spec retro inventory`, `skeleton`, `check`, `gate`, `findings`), the exit codes (0, 1, 2) and the keys `specs.owners`, `specs.retro.folder` and `specs.retro.gate` are Proposed in UC-F4-05, UC-F4-06 and UC-F4-07; the ticket takes them as written there, to be confirmed by the owner.
- Which pack scans which kind is Proposed: the Python pack scans routes (FastAPI), jobs, events and state enumerations, and the TypeScript pack routes and screens, as UC-F4-05 proposes.
- The roadmap row lists the paths of `inventory`, `coverage` and `gate` and the pack folders; the skeleton, the findings and the drawing of pages are placed by the plan inside them, the most conservative option.
- The 60 second budget for 10,000 source files is Proposed (NFR-PERF-03).
- The agent run of UC-F4-05 (writer and reviewer agents) is outside the engine's deterministic code; this ticket delivers the commands the agents call and the collection of their reports, and the ticket graph gives T3.08 no prerequisite, so the templates, page creation and the language pack interface are taken as already merged.
- [❓ Q7](../../specs/07-questions/q7-several-language-packs-in-one-project.md) is open: the inventory is written to work with several packs, each scanning its own folders.
