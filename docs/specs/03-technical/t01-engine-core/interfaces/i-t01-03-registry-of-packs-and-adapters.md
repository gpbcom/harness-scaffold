🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T01-03 Registry of packs and adapters

# 🔌 I-T01-03 Registry of packs and adapters

**Status:** ✅ specified

## 🧭 Purpose

The registry of language packs and adapters: how the engine finds what is installed beside it, whether first-party or third-party ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [D3](../../../06-decisions/product/d3-language-packs.md)). It is the one way a new language, Git host, project-management tool or AI coding tool reaches the engine, so that none changes it ([U07](../../../01-users/personas/u07-adapter-contributor.md)).

## <a id="operations"></a>🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `kinds()` | None | The five kinds: `language-pack`, `git-host`, `pm-tool`, `ai-tool` and `capture` ([REQ-T12-08](../../t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md)), and the pack kinds that come as data, `workflow`, `agent`, `rule`, `skill`, `hook` and `mcp-server` ([REQ-T01-12](../requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md)) (Proposed names) | None |
| `names(kind)` | A kind | The installed names of that kind, sorted | None |
| `get(kind, name)` | A kind and a name | The registered class, loaded and checked | Unknown name: the name and the installed names. Import failure or failed interface check: the package and the cause |
| `describe(kind, name)` | As `get` | The name, the package, its version and the interface version it speaks, for `doctor` and the wizard | As `get` |
| `check(kind, name)` | As `get` | The contract check of the interface (the operations exist, the interface version is supported) | The missing operation, by name |
| `reload()` | None | Reads the entry points again | A duplicated name: both packages named |
| `fetch(kind, source, version)` (Proposed) | A pack kind (`workflow`, `agent`, `rule` or `language`), a Git repository or a name resolved through the pack index ([REQ-T01-11](../requirements/req-t01-11-the-pack-index-and-pack-licences.md)), and a version | The pack, read and checked, with its signature and content hash, for the preview ([REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)) | A signature that does not verify, an `engine` range that excludes the engine, a source that is unreachable: each named |
| `pins()` | None | The packs and catalogues pinned in `harness.yaml` and in the lock file, each with its kind, name, source, version and hash ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)) | A pin whose content hash differs from the lock file's |

The registry reads Python entry points. The groups are `hscaffold.language_packs`, `hscaffold.git_hosts`, `hscaffold.pm_tools`, `hscaffold.ai_tools` and `hscaffold.captures` (Proposed, but `hscaffold.ai_tools`, confirmed by the owner on 2026-12-06). An entry point's name is the id used in `harness.yaml` (`python`, `github`, `jira`, `claude-code`) and its value is the class that implements the interface of its kind ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)).

## 🏷️ Data exchanged

The registry takes entry points and returns classes; it holds no model. It describes each class as a name, a package, a package version and an interface version (a string such as `1`). It never imports a pack or an adapter before one is asked for, so that a broken third-party package does not slow down or break the others.

## <a id="errors"></a>🚨 Errors

`SERegistryUnknownNameError`, `SERegistryDuplicateNameError`, `SERegistryContractError` and `SERegistryImportError` (one family in `registry_errors.py`). The command that asks reports the message of [REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) and exits 2 for an unknown name in `harness.yaml`, and 1 for a package that fails to import. A package that fails is listed by `hscaffold doctor` and does not stop the listing of the others.

## 🪛 Implementations

The first-party packs (`python`, `typescript`) and adapters (`github`, `gitlab`, `bitbucket`, `plain`, `github-projects`, `jira`, `gitlab`, `claude-code`, `codex`, `gemini`, `cursor`) are declared in the engine's own `pyproject.toml` under the same groups a third-party package uses (the repository layout page). A third-party package declares its entry point in its `pyproject.toml`, is installed with `pip`, `uv` or `pipx` beside the engine, and is found by the next command. No other registration step exists. A frozen binary holds the first-party ones only ([D17](../../../06-decisions/distribution/d17-install-channels.md)). The workflow, agent, rule and language packs that come from a Git repository are data, not Python packages: they are fetched, pinned and checked by `fetch` and `pins`, and no code of them is imported ([REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)). A project that pins none is served by the entry points alone, as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🔖 Versioning

Each kind's interface has a version, and an implementation declares the version it speaks. The engine supports the current interface version and the one before it. A change that adds an optional operation with a default keeps the version; a change that removes or changes an operation raises it and is a major version of the engine. A pack or an adapter on an unsupported version is refused with the versions it needs, never half loaded.

## 🧪 Tests

`tests/extension/registry/` installs a throw-away package that declares one entry point per kind and finds each, fetches a pack from a local Git repository and checks its pin, asks for an unknown name, installs two packages with the same name, and installs one that fails to import. `tests/contract/` runs the contract suite of the kind on every registered implementation. Run on the three systems.

## ❓ Open questions

None.

---

⬅️ [I-T01-02 `harness.yaml` schema](i-t01-02-harness-yaml-schema.md) · ⬆️ [Up](README.md)
