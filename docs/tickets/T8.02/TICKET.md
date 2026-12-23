# 🎫 T8.02: Personas from the specifications

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T8.02](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21) in [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Phase:** [🛣️ P8: QA persona fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md)
- **Sprint:** [S21](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21), no fixed dates (sprints are ordering groups): from the specifications to a run in isolation
- **Epic:** [E8.1 Fleet](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#epics): the contracts of the fleet as schemas and models, personas and scenarios from the specifications, the isolated runner, the deterministic verdicts, the reports and filed bugs, and the replay

## 🔭 What it delivers

- A persona inventory drawn from the specifications by a read-only agent started through the AI coding tool adapter, each persona with the specification items it uses, as [E-F8-01](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md), as the roadmap row says and [UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md) describes.
- The command `hscaffold qa personas` (a command name proposed in the roadmap row), with its `--dry-run` option, which writes one record per persona and the inventory, and prints the list.
- The refusal of a persona with no specification reference, and of one that cites an ID that does not exist in the specifications, naming the persona and the ID, while the valid records are still written.
- The code is in `src/hscaffold/module/qa/persona/`, `src/hscaffold/command/qa/personas.py` and `tests/module/qa/persona/`, as the roadmap row says, in the layers of [🗂️ Repository layout](../../specs/03-technical/repository-layout.md).

## 📚 Features, use cases and business rules

- [📝 UC-F8-01 Draw the personas from the specifications](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)
- [🗃️ E-F8-01 QA persona](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [📏 BR-F8-01 The fleet never sees the code](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)
- [📏 BR-F8-03 Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [📜 D14 The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/qa/` holds the QA persona fleet (F8) and `command/` holds the commands, in the layers `command`, `module`, `engine`, `extension`, `core` and `model`.

## 🖥️ Screens touched

- ➖ No screen: the command prints a plain table of personas and specification counts, as UC-F8-01 says; the run report screen is T8.06's.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md): the records are plain YAML, UTF-8 with `\n` line ends, identical on Windows, macOS and Linux (NFR-PLAT-01, NFR-PLAT-04).

## ☑️ Acceptance criteria

1. **Given** a sample project with specifications and a personas folder, **when** `hscaffold qa personas` runs, **then** one record is written per persona and each cites at least one specification ID that exists, on Windows, macOS and Linux. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
2. **Given** an agent output that cites an ID which is not in the specifications, **when** it is validated, **then** that record is refused, its persona and the ID are named, and the valid records are still written. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
3. **Given** a record with an empty `spec-refs`, **when** it is validated, **then** it is refused. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
4. **Given** `--dry-run`, **when** the command runs, **then** nothing is written and the inventory is printed. ([📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
5. **Given** records already written, **when** the command runs again on unchanged specifications, **then** every `id` is unchanged and the files are byte-identical. ([📏 BR-F8-03](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
6. **Given** the agent attempts to read a file outside the specification folder, **when** it runs, **then** the read is denied and the run log names it. ([📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
7. **Given** the `qa` module is not in `modules`, **when** the command runs, **then** it prints that the module is off and the line to add, and writes nothing. ([📏 BR-F8-01](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))
8. **Given** an agent output that is not valid YAML, **when** it is read, **then** the engine retries once with the parse error, then reports `agent-output-invalid` and keeps the previous records. ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [📝 UC-F8-01](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md))

## 🚫 Out of scope

- The contracts, schemas and models of the fleet, see [T8.01](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The scenario compiler, see [T8.03](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- The isolated runner and its isolation of the code, see [T8.04](../../specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md#s21).
- Web research on how such people work, which the roadmap row leaves out of P8.

## 🧐 Assumptions

- The roadmap row names the use case UC-F8-01 and the entity E-F8-01; the business rules cited are those the use case lists, as the row names none.
- The command name `hscaffold qa personas`, `--dry-run`, `qa.personas-dir` (default `qa/personas`), `index.yaml`, the indirect personas played by a stand-in and the `agent-output-invalid` report are "(Proposed)" in the pages and are not fixed by this ticket. The stand-in play of indirect personas is not run here.
- The model of E-F8-01 is T8.01's; this ticket uses it and does not redefine it.
- A tool with no headless mode (Cursor, Q9 open) stops the command with the degradation reported, the most conservative option.
- Platforms is linked as a budget because the use case states plain YAML identical on the three systems; no other measure is given.
