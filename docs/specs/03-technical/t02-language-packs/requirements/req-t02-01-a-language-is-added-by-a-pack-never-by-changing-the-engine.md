🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-01 A language is added by a pack, never by changing the engine

# 📌 REQ-T02-01 A language is added by a pack, never by changing the engine

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must treat a language as a pack: everything the harness knows of a language (its skeleton, toolchain commands, rules and convention checks, agents' instructions, hook commands, CI steps and retro-spec scanners) must be given by the pack, so that a new language is added by installing a pack and never by changing the engine.

## 💭 Why

[D3](../../../06-decisions/product/d3-language-packs.md) chose pluggable packs so that Go and Rust come later without touching the engine, and [U07](../../../01-users/personas/u07-adapter-contributor.md) needs a documented interface with contract tests. The engine holds no language name ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

## ☑️ Acceptance criteria

1. Given a throw-away pack that implements [I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and declares an entry point, when it is installed, then the wizard offers it, `harness.yaml` accepts it in `languages`, and `init` generates its skeleton, with no change to the engine.
2. Given the engine's source, when it is searched for a language name (`python`, `typescript`), then none is found outside the packs, the tests and the documentation.
3. Given a pack that lacks an operation of the interface, when the contract suite runs, then it fails and names the missing operation.
4. Given a pack, when it is read, then it imports the engine's interfaces and no other pack ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
5. Given a project of a pack the engine does not know, when `hscaffold adopt` scans it, then the language is listed as "found, no pack", and the person is told how to add one ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
6. Given a pack, when it declares a toolchain command, then the command is a command line with its working folder, run by the engine, and its exit code decides ([REQ-T06-03](../../../03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).

## 📊 Measure

Language names in the engine's code: 0. Operations of the interface a first-party pack leaves to its default: 0 (a pack states each one).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md), [F2](../../../02-functional/f02-project-adoption/README.md), [F4](../../../02-functional/f04-specifications/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md), [T1](../../../03-technical/t01-engine-core/README.md) (the registry), [T6](../../../03-technical/t06-orchestrator/README.md) (the fixed commands), [T7](../../../03-technical/t07-templates-and-managed-files/README.md) (the skeleton's templates).

## <a id="tests"></a>🧪 Tests

`tests/contract/` holds the contract suite that every pack runs, with a fake pack that passes and fakes that each miss one operation ([P2](../../../00-vision/roadmap/phases/03-p2-language-packs-and-init.md), ticket T2.01). A test installs a throw-away pack through an entry point. Run on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T02-02 Python pack: uv, ruff, mypy, pytest](req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
