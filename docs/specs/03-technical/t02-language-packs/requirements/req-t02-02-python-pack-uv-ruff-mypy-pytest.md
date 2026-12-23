🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-02 Python pack: uv, ruff, mypy, pytest

# 📌 REQ-T02-02 Python pack: uv, ruff, mypy, pytest

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Python pack must generate a Python project and give the engine its toolchain, with uv, ruff, mypy and pytest as its default toolchain and Poetry, ruff, mypy and pytest as its `poetry` toolchain ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), Proposed), and it must ship the coding rules of SimpleERP's `AGENT.md` and their convention tests as its rules.

## 💭 Why

[D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), which supersedes [D22](../../../06-decisions/product/d22-one-default-toolchain-per-pack.md), has each pack offer its toolchains in the wizard, its default first, and [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md) says the engine follows the rules its Python pack ships, so the rules are proven on the engine itself.

## <a id="acceptance-criteria"></a>☑️ Acceptance criteria

1. Given a temporary folder, when `hscaffold init` generates the Python skeleton, then the project holds a `pyproject.toml`, its package folders, and the configuration of ruff, mypy and pytest.
2. Given that project, when `uv sync`, `uv run ruff check`, `uv run mypy` and `uv run pytest` run, then each passes, on Windows, macOS and Linux.
3. Given the pack, when the engine asks for its commands, then it gets the five of the toolchain: install (`uv sync`), format (`uv run ruff format`), lint (`uv run ruff check`), type check (`uv run mypy`) and test (`uv run pytest`).
4. Given the pack's rules, when `hscaffold rule check` runs on a project that breaks one (two classes in a file), then the convention test fails and names the file ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
5. Given `hscaffold adopt` on a Python project, when the pack reads its configuration, then ruff, mypy and pytest settings become rules with their source file and line ([UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md)).
6. Given a file the hook formats, when `hook format` runs on a `.py` file, then the pack's formatter runs on that file only ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)).
7. Given the `poetry` toolchain is chosen, when the skeleton is generated, then `poetry install`, `poetry run ruff check`, `poetry run mypy` and `poetry run pytest` pass, and the engine gets those commands for it ([REQ-T02-05](req-t02-05-variants-of-a-pack-for-other-tools.md)).
8. Given the pack, when the engine asks for its mergeable files, then it gets `pyproject.toml` and `mkdocs.yml` as lists and the toolchain's lock file (`uv.lock`, or `poetry.lock`) as generated (Proposed, [D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).

## 📊 Measure

Generated Python projects that pass all five commands on each system: 100 %. Rules of the pack that a convention test enforces: all that a test can judge.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md), [F2](../../../02-functional/f02-project-adoption/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md), [T1](../../../03-technical/t01-engine-core/README.md) (REQ-T01-06).

## 🧪 Tests

`tests/extension/pack/python/` generates the project in a temporary folder and runs its commands in CI on the three systems ([P2](../../../00-vision/roadmap/phases/03-p2-language-packs-and-init.md), ticket T2.02). The convention tests run on broken fixtures.

## ❓ Open questions

None.

---

⬅️ [REQ-T02-01 A language is added by a pack, never by changing the engine](req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
