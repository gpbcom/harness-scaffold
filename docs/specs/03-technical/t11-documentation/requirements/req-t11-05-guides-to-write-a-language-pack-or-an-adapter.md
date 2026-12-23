🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-05 Guides to write a language pack or an adapter

# 📌 REQ-T11-05 Guides to write a language pack or an adapter

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must have two guides, one to write a language pack and one to write an adapter (Git host, project management tool or AI coding tool), each walking the reader from an empty package to a pack or an adapter that is registered and passes its contract tests.

## 💭 Why

Packs and adapters for Go, Rust, other Git hosts, other trackers and other AI coding tools are written by others ([U07](../../../01-users/personas/u07-adapter-contributor.md)), through the same interfaces the first-party ones use ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)). A guide that works is what makes a new pack a day's work and not a week's.

## ☑️ Acceptance criteria

1. Given the pack guide, when it is followed, then it covers: the package layout, the `pyproject.toml` entry point, the interface of [I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), the rules, skills, agents' instructions, checks and skeleton a pack holds, the templates, the toolchain defaults ([REQ-T02-02](../../../03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)), and the contract tests.
2. Given the adapter guide, when it is followed, then it covers the interface of the kind chosen ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) or [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), the scopes and the degradations that [REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) requires, the credentials through the keyring ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)), and the contract tests.
3. Given a clean environment, when a test follows each guide step by step, then the pack or the adapter it builds is found by the registry and passes the contract tests of its interface, on the three systems.
4. Given each step of a guide, when it shows a command, then the command runs and its output matches the page ([REQ-T11-03](../../../03-technical/t11-documentation/requirements/req-t11-03-user-manual.md)).
5. Given a guide, when it ends, then it says how to publish the pack (PyPI) and how to propose it for the first-party set (Proposed).
6. Given the guides, when the interface changes, then the test of criterion 3 fails until the guide is updated.

## 📊 Measure

Guides tested end to end: 2 of 2. The sample pack and the sample adapter built from the guides pass 100 % of the contract tests of their interface.

## 🚦 Priority

Must for the two guides; the guides for the later languages (Go, Rust) are not part of the first version.

## 🔗 Capabilities served

[T11 Documentation](../../../03-technical/t11-documentation/README.md) is the capability. It serves [T2 Language packs](../../../03-technical/t02-language-packs/README.md), [T3 Git host adapters](../../../03-technical/t03-git-host-adapters/README.md), [T4 Project management adapters](../../../03-technical/t04-project-management-adapters/README.md) and [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md) by documenting how to extend them, for [U07](../../../01-users/personas/u07-adapter-contributor.md).

## 🧪 Tests

- A test that follows the guide with a script (the commands of the guide are in fenced blocks) and runs the contract tests of the interface on the result (T9.09).
- A review by a person who has not written a pack, who follows each guide and notes where they were stuck (Proposed).

## ❓ Open questions

None.

---

⬅️ [REQ-T11-04 Technical documentation](req-t11-04-technical-documentation.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-06 The head-to-head against BMAD and OpenSpec](req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
