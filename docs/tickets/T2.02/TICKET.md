# 🎫 T2.02: Python pack: uv, ruff, mypy, pytest

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T2.02](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06) in [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Phase:** [🛣️ P2: Language packs and project setup](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md)
- **Sprint:** [S06](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06), no fixed dates (sprints are ordering groups): the two packs, their combination and the interview
- **Epic:** [E2.1 Language packs](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#epics): the pack interface, the Python pack, the TypeScript pack and several packs in one repository

## 🔭 What it delivers

- The Python pack in `src/hscaffold/packs/python/`, implementing the interface of T2.01: a skeleton with its package folders, `pyproject.toml`, and the configuration of ruff, mypy and pytest, as [REQ-T02-02 Python pack: uv, ruff, mypy, pytest](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md#acceptance-criteria) states.
- Two toolchains declared by name, `default` first: `default` (uv, ruff, mypy, pytest) and `poetry` (Poetry, ruff, mypy, pytest), as [D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) lists them (Proposed).
- The five commands of each toolchain through `commands(toolchain)`: `install`, `format`, `lint`, `typecheck` and `test`, as [I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations) defines them, and a refusal of a toolchain the pack does not declare.
- The tests in `tests/packs/python/`, which generate the project in a temporary folder with each toolchain and run its commands, as [REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md#tests) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T02-02 Python pack: uv, ruff, mypy, pytest](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
- [📌 REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)

## 🏗️ Technical pages it builds on

- [⚙️ T2 Language packs](../../specs/03-technical/t02-language-packs/README.md): the capability whose Python pack this ticket builds.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#tests): "A pack keeps its templates in its own `templates/` folder", and pack-specific tests generate the skeleton in a temporary folder and run the commands on Windows, macOS and Linux.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the Python pack lives in `packs/python/` with its templates, and a pack never imports another pack.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a pack of a command line engine, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the generated project passes its commands on Windows, macOS and Linux (NFR-PLAT-01, NFR-PLAT-09).

## ☑️ Acceptance criteria

1. **Given** a temporary folder, **when** the Python skeleton is generated, **then** the project holds a `pyproject.toml`, its package folders, and the configuration of ruff, mypy and pytest. ([📌 REQ-T02-02](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md))
2. **Given** the project generated with `default`, **when** `uv sync`, `uv run ruff check`, `uv run mypy` and `uv run pytest` run, **then** each passes, on Windows, macOS and Linux. ([📌 REQ-T02-02](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md))
3. **Given** the project generated with `poetry`, **when** `poetry install`, `poetry run ruff check`, `poetry run mypy` and `poetry run pytest` run, **then** each passes, on Windows, macOS and Linux. ([📌 REQ-T02-02](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md))
4. **Given** the pack, **when** the engine asks for the commands of `default`, **then** it gets `uv sync`, `uv run ruff format`, `uv run ruff check`, `uv run mypy` and `uv run pytest`, and for `poetry` the five of that toolchain. ([📌 REQ-T02-02](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
5. **Given** the pack, **when** `describe()` is read, **then** it lists the toolchain names `default` and `poetry`, `default` first. ([📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md))
6. **Given** a toolchain name the pack does not declare, **when** `commands` is called with it, **then** it is refused and the declared names are given. ([🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [📌 REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md))
7. **Given** the Python pack, **when** the contract suite of T2.01 runs on it, **then** it passes, and the pack imports the engine's interfaces and no other pack. ([🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))

## 🚫 Out of scope

- The TypeScript pack and its toolchains, see [T2.03](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- Several packs in one repository, see [T2.04](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s06).
- The toolchain question of the wizard, see [T2.05](../../specs/00-vision/roadmap/phases/03-p2-language-packs-and-init.md#s07).
- The rules, convention tests and hooks the pack brings, and `hscaffold adopt` reading its configuration, see [P3](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md) and [P7](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md).

## 🧐 Assumptions

- D39 supersedes D22: the roadmap row and REQ-T02-02 list `default` and `poetry`, so the ticket builds both and not the single toolchain of D22. The `poetry` toolchain and the names `default` and `poetry` are Proposed.
- The Python version the generated project targets is not fixed (Q1 is open): it is one value in the pack's data, taken as the most conservative one the engine itself supports, and changed once the owner answers.
- The roadmap row names no use case or business rule, so the criteria cite the requirements and the interface that state each behaviour.
- The rules of the pack (the convention tests, `rule check`), the `adopt` reading and the hook formatting of REQ-T02-02 (criteria 4 to 6) belong to P3 and P7, and are not built here.
- "Passes on the three systems" is judged by CI (NFR-PLAT-09), not by this ticket.
- The pack's models and `SELanguagePackError` are those T2.01 delivered.
