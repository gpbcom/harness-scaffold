# 🧭 `registry/`

**Finds the language packs and adapters installed beside the engine**, through their Python entry points, first-party and third-party alike, and loads only the one a command asks for. It also installs data packs from a Git repository, versioned, signed and pinned, in its `source/` sub-folder.

> [!NOTE]
> **Status:** the entry-point scanner, the contract check and the lookup are built, with their tests. No first-party pack or adapter declares an entry point yet: they come with P1 (language packs) and P2 (adapters). The kind names, the entry-point groups, the error names, the interface version `"1"` and the under-1-second target are **Proposed** in the specifications, not yet settled.
>
> The Git source of data packs is built as well: the source, the signature check, the pin and the lock. The commands `hscaffold pack add` and `hscaffold pack remove`, the preview screen ([S-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)), the `packs` key of `harness.yaml` and the skill and hook scan of [REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) are not built yet. The lock and store names (`hscaffold.lock`, `.hscaffold/packs/`), the five pack kinds, the manifest file `hscaffold-pack.yaml`, the signature scheme (a signed Git tag, verified by the person's own Git trust) and the vendor word list are **Proposed** or assumptions, not yet settled.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The engine does not know its packs or adapters in advance. A language pack (for example Python or TypeScript, as [D3](../../../../docs/specs/06-decisions/product/d3-language-packs.md) defines them) or an adapter (a Git host, a project management tool, an AI tool) is a Python package that **declares** itself in its `pyproject.toml` under an entry-point group. The registry reads those declarations, checks that each class speaks the interface its kind requires, and hands the class to the command that asked for it.

The registry is the same for first-party and third-party packages. A package written for one project, or published by someone else, goes through the same path as the packs the engine ships.

A data pack is a different thing: a folder of agents, catalogues, language data, rules or workflows, kept in a Git repository. The `source/` sub-folder fetches one from its source, checks its signed tag and its engine range, shows the person what installing it would do, and pins the exact version in the lock file of the project. Nothing is written before the person confirms.

It delivers:

- [REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): packs and adapters are found through a registry, third-party ones included.
- [REQ-T01-07](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): packs from a Git repository, versioned, signed and pinned.
- [I-T01-03](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the registry of packs and adapters.

It applies [D3](../../../../docs/specs/06-decisions/product/d3-language-packs.md) (language packs), and it lives in the layer of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md). Its models are in [`model/registry/`](../../model/README.md), with the [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) rules that apply to every model.

## 💼 Business logic

**Entry points**

- **A team can add a pack without changing the engine.** A pack installed with `pip` or `uv` is found by the next command, with nothing to register by hand. This is what makes the engine extensible ([REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **Four kinds of plug-in, each with its own group** (Proposed in [I-T01-03](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)):

  | Kind (`RegistryKind`) | Entry-point group | Holds |
  | --- | --- | --- |
  | `language-pack` | `hscaffold.language_packs` | Language packs |
  | `git-host` | `hscaffold.git_hosts` | Git host adapters |
  | `pm-tool` | `hscaffold.pm_tools` | Project management tool adapters |
  | `ai-tool` | `hscaffold.ai_tools` | AI tool adapters |

- **A name is unique per kind.** Two installed packages that declare the same name for one kind are refused, rather than one silently replacing the other.
- **A broken package never affects the others.** A package that fails to import, or whose class does not match its contract, is reported on its own, and the other names keep working.
- **An unknown name is a usage error**, reported with exit code 2, so that a mistyped name in a configuration file is easy to spot.

**Data packs from a Git repository** ([UC-F3-09](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))

- **Nothing is written before the person confirms.** The preview fetches the pack into a temporary folder and describes what installing it would do. Only a confirmed install puts it in the store and writes the lock ([BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
- **A signature that does not verify is refused.** A pack whose tag carries a signature that Git does not verify is refused and named, and nothing is installed. Only a pack whose tag is unsigned or lightweight can be installed, and only when the person confirms its name. The lock then records the word `unsigned`.
- **The engine range.** A pack declares the range of engine versions it runs on. When the newest tag does not fit the engine, the older tags are tried in turn; when none fits, the install is refused.
- **A workflow pack names no provider, tool or model.** A workflow pack is scanned against the vendor word list, and any name found refuses it ([BR-F5-13](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
- **No credential in the lock or a log.** A source that carries a password, or a user name on an `http` or `https` URL, is refused without being quoted. The lock and the logs never hold a source's credential or Git's own output ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **One version per pack.** The lock pins one version of each pack. The rollback is the previous pin, which the lock keeps as `previous`, not a second copy of the pack ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) keeps the engine asking when in doubt).

## ⚙️ How it works

```mermaid
flowchart LR
    Caller[Command or module] --> Registry[Registry]
    Registry --> Scanner[EntryPointScanner]
    Registry --> Verifier[ContractVerifier]
    Scanner --> Entry[RegistryEntry]
    Scanner --> Kind[RegistryKind]
    Verifier --> Contract[RegistryContract]
    Verifier --> Entry
    Registry --> Errors[SERegistryError family]

    Caller --> PackSource[PackSource]
    PackSource --> PackRepository[PackRepository]
    PackSource --> TagSignature[TagSignature]
    PackSource --> PackManifestFile[PackManifestFile]
    PackSource --> NeutralityCheck[NeutralityCheck]
    PackSource --> ContentDigest[ContentDigest]
    PackSource --> PackStore[PackStore]
    PackSource --> PackLockFile[PackLockFile]
    PackSource --> SourceErrors[SEPackSourceError family]
```

The steps of the entry points, in the order they run:

1. **Scan.** [`EntryPointScanner.scan`](entry_point.py) reads the installed distributions (on `sys.path` by default, or on the folders it is given) and keeps the entry points of one kind's group. Each becomes a [`RegistryEntry`](../../model/extension/registry/entry/entry.py). A name declared twice for one kind raises `SERegistryDuplicateNameError`.
2. **Lazy loading.** The scanner never calls `EntryPoint.load`: **listing imports nothing**. A package's module is imported only when its class is asked for, so a slow or broken package costs nothing to list.
3. **Find.** [`Registry`](registry.py) looks the name up for the kind. An absent name raises `SERegistryUnknownNameError` (exit code 2).
4. **Import.** `Registry` loads the target. An import failure raises `SERegistryImportError`, and a target that is not a class raises `SERegistryContractError`.
5. **Check the contract.** [`ContractVerifier.verify`](contract.py) reads the implementation's `INTERFACE_VERSION` (a `str`, Proposed as `"1"`). The engine must speak that version, and every operation the kind's [`RegistryContract`](../../model/extension/registry/contract/contract.py) lists must be present and callable. Otherwise it raises `SERegistryContractError`. **A class that fails is refused whole, never half loaded.**
6. **Return.** `Registry.get` returns the class, `Registry.describe` the entry with its interface version, and `Registry.check` the version alone. `Registry.reload` reads the entry points again, for a package installed while the engine runs.

The steps of a data pack, held by [`PackSource`](source/source.py), in the order they run:

1. **Refuse a credential.** The source is checked first. A source with a password, or a user name on an `http` or `https` URL, raises `SEPackSourceCredentialError` before Git is run.
2. **Preview.** `PackSource.preview` makes a temporary folder under `.hscaffold/` and fetches the pack into it. Without a version, [`PackRepository`](source/repository/repository.py) lists the tags, newest first, and clones the first one whose engine range contains the engine. [`PackManifestFile`](source/manifest/manifest.py) reads `hscaffold-pack.yaml`, and the kind must be the one the person asked for.
3. **Verify.** [`TagSignature`](source/repository/signature.py) reads the signature of the tag, which Git verifies against the keys the person's own Git trusts. A workflow pack goes through [`NeutralityCheck`](source/neutral/check.py), and [`ContentDigest`](source/store/digest/digest.py) hashes the files of the folder as `sha256:<64 hex digits>`.
4. **Describe.** The preview holds a [`PackPin`](../../model/extension/registry/source/pin/pin.py), the files and the folder. Nothing else has changed.
5. **Install.** `PackSource.install` refuses an unsigned pack whose name was not confirmed. [`PackStore`](source/store/store.py) then copies the checkout into `.hscaffold/packs/<kind>/<name>/`, and the lock is written only when the stored copy hashes to the pin ([`PackLockFile`](source/lock/lock.py), `hscaffold.lock`). A failure puts the store back as it was.
6. **Discard.** `PackSource.discard` removes the checkout of a declined or dry-run preview. Every install removes its checkout too, whatever the outcome.
7. **Remove.** `PackSource.remove` writes the lock without the pin first, and deletes the store folder after.
8. **Pinned.** `PackSource.pinned` lists the pins, and checks each one against the store: a missing folder, or one that does not hash to its pin, raises `SEPackSourceLockError`.

The errors of a data pack share one family, rooted at `SEPackSourceError`, which is an `SEError` ([`source/exception/pack_source_errors.py`](source/exception/pack_source_errors.py)). Every one of them exits with code 1, the default of `SEError`, and the command names the file or the source in its message, never a credential:

| Error | Raised when |
| --- | --- |
| `SEPackSourceError` | The base class of every error of a data pack |
| `SEPackSourceCredentialError` | The source holds a credential |
| `SEPackSourceEngineRangeError` | No tag fits the engine, or the range of the pack excludes it |
| `SEPackSourceLockError` | The lock is unreadable or invalid, a pin is missing, or the store does not match it |
| `SEPackSourceManifestError` | The manifest is missing, invalid or of another kind |
| `SEPackSourceNotNeutralError` | A workflow pack names a provider, a tool or a model |
| `SEPackSourceReadError` | A pack file or the vendor catalogue cannot be read |
| `SEPackSourceSignatureError` | A signature does not verify |
| `SEPackSourceUnreachableError` | Git cannot reach the source or the version |
| `SEPackSourceUnsignedError` | An unsigned pack is not confirmed by name |
| `SEPackSourceWriteError` | A write to the store or the lock fails |

The errors of the entry points share one family, rooted at `SERegistryError`, which is an `SEError` ([`exception/registry_errors.py`](exception/registry_errors.py)):

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SERegistryDuplicateNameError` | Two packages declare one name for one kind | 1 |
| `SERegistryImportError` | A target fails to import | 1 |
| `SERegistryContractError` | The version is absent or not spoken, or an operation is missing | 1 |
| `SERegistryUnknownNameError` | No package installed the name for the kind | 2 |

### Adding a pack or an adapter

A package declares its entry point in its `pyproject.toml`, and the same declaration serves a first-party pack and a third-party one:

```toml
[project.entry-points."hscaffold.language_packs"]
go = "hscaffold_go.pack:GoPack"
```

The class declares the interface version it speaks:

```python
class GoPack:
    INTERFACE_VERSION = "1"
```

Installed beside the engine, the package is found by the next command, with no change to the engine.

> [!NOTE]
> Performance: listing the packs and adapters must stay under 1 second ([NFR-PERF-01](../../../../docs/specs/05-non-functional/performance.md)). This target is Proposed, and the lazy loading above is what keeps it.

The engine holds no list of the names of packs and adapters: [NFR-MAINT-02](../../../../docs/specs/05-non-functional/maintainability.md) requires it, and [`tests/extension/registry/test_name_list.py`](../../../../tests/extension/registry/test_name_list.py) checks it.

## 🕸️ Code graph

![Code graph of the registry](.graphify/graph.svg)

Each node is a class or a function, coloured by its community. A solid edge is a call or an import; a dashed edge is a weaker link. The largest nodes are the most connected ones (see [`GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md) for the communities and the god nodes). Redraw it with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/registry` after any change to this folder's code.

## 📁 Structure

```text
registry/
├── .graphify/              # the code graph and its report
├── __init__.py             # the package
├── contract.py             # ContractVerifier: checks INTERFACE_VERSION and the operations of the contract
├── entry_point.py          # EntryPointScanner: reads the entry points of one kind's group, imports nothing
├── registry.py             # Registry: names, get, describe, check and reload
├── exception/              # the SERegistryError family, one grouped file
│   ├── __init__.py         # re-exports every error
│   └── registry_errors.py  # SERegistryError and its four subclasses
└── source/                 # data packs from a Git repository
    ├── __init__.py         # the package
    ├── source.py           # PackSource: preview, install, discard, remove and pinned
    ├── exception/          # the SEPackSourceError family, one grouped file
    ├── lock/               # PackLockFile: reads and writes hscaffold.lock
    ├── manifest/           # PackManifestFile: reads hscaffold-pack.yaml of a checkout
    ├── neutral/            # NeutralityCheck and vendor.yaml, the word list for a workflow pack
    ├── repository/         # PackRepository (tags and clone) and TagSignature (signature of a tag)
    └── store/              # PackStore: the copies of the packs in .hscaffold/packs/
        └── digest/         # ContentDigest: lists and hashes the files of a folder
```

The models the layer reads and returns are in [`model/registry/`](../../model/extension/registry/): `RegistryKind` in `enums.py`, `RegistryEntry` in `entry/`, `RegistryContract` in `contract/`, each with its model exceptions. The models of a data pack are in [`model/registry/source/`](../../model/extension/registry/source/): `PackKind` in `enums.py`, and `PackManifest` in [`manifest/`](../../model/extension/registry/source/manifest/manifest.py), `PackPin` in [`pin/`](../../model/extension/registry/source/pin/pin.py), `PackLock` in [`lock/`](../../model/extension/registry/source/lock/lock.py), `PackPreview` in [`preview/`](../../model/extension/registry/source/preview/preview.py), `EngineRange` in [`range/`](../../model/extension/registry/source/range/range.py) and `VendorCatalog` in [`vendor/`](../../model/extension/registry/source/vendor/vendor.py), each with its model exceptions.

## ✅ Testing

The tests are in [`tests/extension/registry/`](../../../../tests/extension/registry/). They do not mock the installed packages: a throw-away package is written as a `*.dist-info` folder on a temporary `sys.path`, with its entry points and its module, so the scanner and the loader read the same files that a real installation writes (`throw_away_package.py`).

The tests of `source/` are in [`tests/extension/registry/source/`](../../../../tests/extension/registry/source/), one folder per sub-folder of `source/`. They run against a local Git repository, created by `local_source.py` and driven through the real `git` and `ssh-keygen`: its tags are SSH-signed with a trusted key, or with an untrusted one, so that the signature check passes and fails on real signatures. No Git host is reached, and no credential is written. Run them with:

```bash
uv run pytest tests/extension/registry -n 2
```

## 📖 Related documentation

- [t01-engine-core](../../../../docs/specs/03-technical/t01-engine-core/README.md): the technical capability this layer belongs to.
- [REQ-T01-07, packs from a Git repository](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) and [UC-F3-09, install a pack from a Git repository](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).
- [E-F3-04, pack pin and lock](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) and [BR-F3-08, nothing is written without the person's approval](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).
- [BR-F5-13, a workflow pack names no provider, tool or model](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and [REQ-T08-03, no credential in a configuration file or a log](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
- [I-T01-03, registry of packs and adapters](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) and [D47, v2 keeps today's behaviour and asks when in doubt](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- [D3, language packs](../../../../docs/specs/06-decisions/product/d3-language-packs.md) and [D36, runnables and generic base classes](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md).
- [D37, Pydantic models, layers and no class methods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md).

---

<p align="center">Part of <a href="../../../../README.md">Harness-Scaffold</a>.</p>
