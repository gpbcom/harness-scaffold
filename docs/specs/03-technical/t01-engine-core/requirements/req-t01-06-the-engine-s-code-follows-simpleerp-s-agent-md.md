🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-06 The engine's code follows SimpleERP's AGENT.md

# 📌 REQ-T01-06 The engine's code follows SimpleERP's AGENT.md

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine's own code must follow SimpleERP's `AGENT.md`, enforced by convention tests that run in CI, so that a broken file fails before it is merged.

## 💭 Why

[D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md): the engine is the first project that follows the rules its Python pack ships, which proves them. The rules (one class per file, five files per folder, banners, sync before async, Google docstrings, typing, `SE` exceptions, logging) keep the code uniform for the agents that write it.

## ☑️ Acceptance criteria

1. Given a file with two classes, when `pytest tests/convention` runs, then it fails and names the file.
2. Given a folder with six Python files, a method outside its banner, an async method before a sync one, a missing docstring section or a union written with `|`, when the conventions run, then each fails once, shown by a broken fixture.
3. Given a new package under `src/hscaffold/`, when the conventions run, then they cover it with no change to the tests.
4. Given a pull request, when CI runs, then `ruff check`, `ruff format --check`, `mypy` and `pytest` pass on Windows, macOS and Linux, and a red job blocks the merge ([T9](../../../03-technical/t09-terminal-experience/README.md): REQ-T09-04).
5. Given the engine's commands, when they are read, then none reads `sys.argv` outside Typer's entry, and the layers keep the rule that a pack or an adapter imports the engine's interfaces and never another pack or adapter (Proposed, the repository layout page).
6. Given the engine's `AGENT.md`, when it is read, then it names every rule a test enforces and each test that enforces it.

## 📊 Measure

Rules of `AGENT.md` with a convention test and a broken fixture: all that a test can judge. Violations on the main branch: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

All capabilities (every ticket's done check), [T2](../../../03-technical/t02-language-packs/README.md) (the Python pack ships the same rules), [F7](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

`tests/convention/` runs on the repository and on fixtures, in CI on the three systems ([P0](../../../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.02). A new empty package passes with no change.

## ❓ Open questions

[D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (the bootstrap harness that enforces the rules while the engine is built).

---

⬅️ [REQ-T01-05 Packs and adapters found through a registry, third-party ones included](req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-07 Packs from a Git repository, versioned, signed and pinned](req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
