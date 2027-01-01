<p align="center">
  <h1 align="center">🧭 <code>registry/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>Finds the language packs and adapters installed beside the engine</b>, through their Python entry points, first-party and third-party alike, and loads only the one a command asks for. It also installs data packs from a Git repository, versioned, signed and pinned, in its `source/` sub-folder.
</p>

> [!NOTE]
> **Status:** the entry-point scanner, the contract check and the lookup are built, with their tests. The `pyproject.toml` of the repository declares entry points in all four groups: five AI tools (`hscaffold.ai_tools`), four Git hosts, two language packs and seven project management tools. The kind names, the entry-point groups, the error names, the interface version `"1"` and the under-1-second target are **Proposed** in the specifications, not yet settled.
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
- [REQ-T01-11](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md): the pack index and pack licences.

It applies [D3](../../../../docs/specs/06-decisions/product/d3-language-packs.md) (language packs), and it lives in the layer of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md). Its models are in [`model/extension/registry/`](../../model/extension/registry/), with the [D37](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) rules that apply to every model.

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

**Pack indexes** ([REQ-T01-11](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-11-the-pack-index-and-pack-licences.md))

- **A pack is named, not only addressed.** A pack can be asked for by its name, as the `packs.index` section of `harness.yaml` lists the indexes. The name is then resolved to its Git source, and the person does not have to know the URL.
- **The first index that holds the name wins.** The indexes are read in the order of `packs.index`, and the first one whose entries hold the name answers. A later index is not read for it.
- **An index is signed.** An index is one `hscaffold-index.yaml` file, at the root of a Git repository, read at its pinned tag. A tag that is unsigned or that Git does not verify is refused, and no name is resolved from it.
- **A withdrawn entry is not installed.** An entry whose `withdrawn` field holds a reason refuses the install, and names the reason. `PackIndexFile.withdrawn` lists the pinned packs whose entry is now withdrawn, so that the person can see them.
- **A licence and a homepage are shown, never enforced.** The `licence` and `homepage` of a pack's manifest appear in the preview before the person confirms, and the lock records the licence, never the homepage. The engine does not refuse a pack for its licence, and a licence change is shown in the preview as a change. The `licence` and `homepage` of an index entry are validated when the index is read, but they are neither shown nor recorded.
- **The lock records the origin.** A pin holds the `index` it was resolved through, as `<url>@<tag>`, and its `licence`. A pack installed from a URL has no `index` field.
- **The engine never writes to an index.** An index repository is only read. Nothing is pushed or written to it, and a temporary checkout of it is removed after each read.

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
    Registry --> Entry[RegistryEntry]
    Registry --> Kind[RegistryKind]
    Registry --> Contract[RegistryContract]
    Registry --> Errors[SERegistryError family]

    Registry -->|fetch, pins| PackSource[PackSource]
    PackSource --> PackRepository[PackRepository]
    PackSource --> PackManifestFile[PackManifestFile]
    PackSource --> PackStore[PackStore]
    PackSource --> PackLockFile[PackLockFile]
    PackSource --> SourceErrors[SEPackSourceError family]
    PackSource -->|a name, not a URL| PackIndexFile[PackIndexFile]
    PackIndexFile --> PackIndexModels[PackIndex, PackIndexEntry, PackIndexMatch]
    PackIndexFile --> PackRepository
```

The steps of the entry points, in the order they run:

1. **Scan.** [`Registry.scan`](registry.py) reads the installed distributions (on `sys.path` by default, or on the folders it is given) and keeps the entry points of one kind's group. Each becomes a [`RegistryEntry`](../../model/extension/registry/entry/entry.py). A name declared twice for one kind raises `SERegistryDuplicateNameError`.
2. **Lazy loading.** The scan never calls `EntryPoint.load`: **listing imports nothing**. A package's module is imported only when its class is asked for, so a slow or broken package costs nothing to list.
3. **Find.** [`Registry`](registry.py) looks the name up for the kind. An absent name raises `SERegistryUnknownNameError` (exit code 2).
4. **Import.** `Registry` loads the target. An import failure raises `SERegistryImportError`, and a target that is not a class raises `SERegistryContractError`.
5. **Check the contract.** `Registry.verify` reads the implementation's `INTERFACE_VERSION` (a `str`, Proposed as `"1"`). The engine must speak that version, and every operation the kind's [`RegistryContract`](../../model/extension/registry/contract/contract.py) lists must be present and callable. Otherwise it raises `SERegistryContractError`. **A class that fails is refused whole, never half loaded.**
6. **Return.** `Registry.get` returns the class, `Registry.describe` the entry with its interface version, and `Registry.check` the version alone. `Registry.reload` reads the entry points again, for a package installed while the engine runs.

The steps of an index, held by [`PackIndexFile`](source/index/index.py), in the order they run:

1. **Clone.** `PackIndexFile.read` clones an index at its pinned tag into a temporary folder under `.hscaffold/`.
2. **Verify.** The tag must be signed and verified by Git, and the checkout must be detached on it. A branch of the same name is refused, because no signature covers a branch.
3. **Load.** `PackIndexFile.load` reads `hscaffold-index.yaml` and validates it as a [`PackIndex`](../../model/extension/registry/source/index/index.py). The temporary folder is removed whatever the outcome.
4. **Resolve.** `PackIndexFile.resolve` walks the configured indexes in order. The first entry of the name gives a [`PackIndexMatch`](../../model/extension/registry/source/index/match/match.py), with the index as `<url>@<tag>`. An entry of another kind, or a withdrawn one, is refused.

The steps of a data pack, held by [`PackSource`](source/source.py), in the order they run:

1. **Refuse a credential.** The source is checked first. A source with a password, or a user name on an `http` or `https` URL, raises `SEPackSourceCredentialError` before Git is run.
2. **Preview.** `PackSource.preview` makes a temporary folder under `.hscaffold/` and fetches the pack into it. Without a version, [`PackRepository`](source/repository/repository.py) lists the tags, newest first, and clones the first one whose engine range contains the engine. [`PackManifestFile`](source/manifest/manifest.py) reads `hscaffold-pack.yaml`, and the kind must be the one the person asked for.
3. **Verify.** `PackRepository.signature_of` reads the signature of the tag, which Git verifies against the keys the person's own Git trusts. A workflow pack goes through `PackManifestFile.ensure_neutral`, and [`PackStore.hash_of`](source/store/store.py) hashes the files of the folder as `sha256:<64 hex digits>`.
4. **Describe.** The preview holds a [`PackPin`](../../model/extension/registry/source/pin/pin.py), the files and the folder. Nothing else has changed.
5. **Install.** `PackSource.install` refuses an unsigned pack whose name was not confirmed. [`PackStore`](source/store/store.py) then copies the checkout into `.hscaffold/packs/<kind>/<name>/`, and the lock is written only when the stored copy hashes to the pin ([`PackLockFile`](source/lock/lock.py), `hscaffold.lock`). A failure puts the store back as it was.
6. **Discard.** `PackSource.discard` removes the checkout of a declined or dry-run preview. Every install removes its checkout too, whatever the outcome.
7. **Remove.** `PackSource.remove` writes the lock without the pin first, and deletes the store folder after.
8. **Pinned.** `PackSource.pinned` lists the pins, and checks each one against the store: a missing folder, or one that does not hash to its pin, raises `SEPackSourceLockError`.

### The base of an extension

A fetched pack may extend another one. Its `hscaffold-pack.yaml` then declares `extends: <pack>@<range>` (Proposed in the specifications, see [REQ-T06-26](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)), and the extension holds only its changes to that base. The base must be a pack of the same kind, and it must already be pinned in the lock:

- **Not pinned:** `PackSource` refuses the extension with `SEPackSourceBaseError`, and names the base and its range, so that the person installs the base first.
- **Pinned outside the range:** the same error is raised, and the extension is not installed.
- **Pinned within the range:** the lock records the base beside the extension as `base: <name>@<version>`, for instance `default@1.4.0` ([E-F3-04](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)). The base is merged with the extension when the base changes, and that merge is not in this folder yet.

The pack store, `.hscaffold/packs/`, holds only the packs fetched and pinned in the lock, and nothing else: a pack that the lock does not list is not kept there. Packs a team writes itself live elsewhere, in the project's own `.hscaffold/` folders, and are not pinned.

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

The errors of the indexes are the members of the `SEPackSourceError` family above: `SEPackSourceIndexError` for an index file that is missing or invalid, `SEPackSourceIndexMissingError` when a name is given and `packs.index` is empty, `SEPackSourceIndexNameError` when no index holds the name, `SEPackSourceIndexUnsignedError` for an unsigned or unverified tag, and `SEPackSourceWithdrawnError` for a withdrawn entry.

The errors of the entry points share one family, rooted at `SERegistryError`, which is an `SEError` ([`exception/registry_errors.py`](exception/registry_errors.py)):

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SERegistryDuplicateNameError` | Two packages declare one name for one kind | 1 |
| `SERegistryImportError` | A target fails to import | 1 |
| `SERegistryContractError` | The version is absent or not spoken, or an operation is missing | 1 |
| `SERegistryUnknownNameError` | No package installed the name for the kind | 2 |

### Classes and methods

| Class | File | Role |
| --- | --- | --- |
| `Registry` | [`registry.py`](registry.py) | The facade. Takes optional contracts, folders to search (`sys.path` by default), a `PackSource` (one on the working folder by default) and a logger. It reads nothing until the first need, and the contract of a kind with none given has the default interface version `["1"]` and no operation |
| `PackSource` | [`source/source.py`](source/source.py) | Installs data packs from Git. It builds its own `PackRepository`, `PackManifestFile`, `PackStore`, `PackLockFile` and `FileTree`, and reads the engine version on first need |
| `PackRepository` | [`source/repository/repository.py`](source/repository/repository.py) | Runs Git for the tags of a source, one clone and the signature of a tag. Git runs with 120 seconds per call, and 60 for a signature read |
| `PackManifestFile` | [`source/manifest/manifest.py`](source/manifest/manifest.py) | Reads `hscaffold-pack.yaml` and checks that the files of a workflow pack hold no vendor word |
| `PackIndexFile` | [`source/index/index.py`](source/index/index.py) | Reads a signed `hscaffold-index.yaml` at its pinned tag and resolves a pack name through the indexes, in order. It never writes to an index |
| `PackLockFile` | [`source/lock/lock.py`](source/lock/lock.py) | Reads and writes `hscaffold.lock` at the project root |
| `PackStore` | [`source/store/store.py`](source/store/store.py) | The copies of the packs in `.hscaffold/packs/<kind>/<name>/`, their file lists and their hashes |

Public methods of `Registry`:

| Method | What it does |
| --- | --- |
| `kinds()` | The four `RegistryKind`s |
| `scan(kind)` | Reads the entry points of the group of one kind from the installed distributions, imports nothing, and returns one `RegistryEntry` per name, sorted. The same name from two packages raises `SERegistryDuplicateNameError`; the same package declaring it twice keeps the first |
| `names(kind)` | The installed names of a kind, sorted. The scan runs once for all kinds and is cached |
| `get(kind, name)` | Loads the class of a name and verifies it. `SERegistryUnknownNameError`, `SERegistryImportError` or `SERegistryContractError` |
| `verify(entry, implementation)` | Checks the `INTERFACE_VERSION` string against the kind's contract, then that every operation of the contract is callable, and returns the version |
| `describe(kind, name)` | The entry with its `interface_version` filled in, after loading and verifying it |
| `check(kind, name)` | Loads and verifies, and returns the interface version |
| `reload()` | Forgets the cached entries and scans again |
| `pins()` | The pinned packs, through `PackSource.pinned()` |
| `fetch(kind, source, version)` (async) | Previews a pack, through `PackSource.preview`: installs nothing |

Public methods of `PackSource`:

| Method | What it does |
| --- | --- |
| `preview(kind, source, version)` (async) | Strips the source, refuses a credential, makes `.hscaffold/pack-*`, and clones and describes the pack there. When a step fails with an `SEException`, the temporary folder is removed before the error goes up |
| `install(preview, trusted_name)` | Refuses an unsigned pack whose name is not `trusted_name`, then asks `PackStore.place` to put the checkout in the store and write the lock. The checkout is removed whatever happens |
| `discard(preview)` | Removes the checkout of a declined or dry-run preview |
| `remove(kind, name)` | Writes the lock without the pin, then deletes the store folder. `SEPackSourceLockError` when the pack is not pinned |
| `pinned()` | The pins of the lock. A pin whose folder is missing, or does not hash to the pin, raises `SEPackSourceLockError` |

Public methods of the other classes of `source/`:

| Class and method | What it does |
| --- | --- |
| `PackRepository.versions(source, cwd)` (async) | `git ls-remote --tags --refs`, keeping the tags that match `^v?[0-9]+([.][0-9]+)*$`, newest first |
| `PackRepository.clone(source, version, target)` (async) | A shallow clone (`--depth 1`) of one tag, with `core.autocrlf=false` |
| `PackRepository.signature_of(source, checkout, version)` (async) | `unsigned` when the tag object holds no PGP or SSH signature (a lightweight tag included). Otherwise `git verify-tag --raw`, and the key as `gpg:<fingerprint>` or `ssh:SHA256:...`. A signature that does not verify raises `SEPackSourceSignatureError` |
| `PackManifestFile.load(checkout)` | The validated `PackManifest` of `hscaffold-pack.yaml`; `SEPackSourceManifestError` when it is missing, not YAML, not a mapping or invalid |
| `PackManifestFile.words()` | The words of the section `vendor-words` of [`conf/app.yaml`](../../conf/app.yaml): the providers (`anthropic`, `openai`, `mistral`, `deepseek`), the tools (`claude-code`, `codex`, `cursor`, `copilot`, `aider`, `antigravity`, `gemini-cli`) and the models (`claude`, `opus`, `sonnet`, `haiku`, `gpt`, `gemini`, `llama`, `codestral`) |
| `PackManifestFile.ensure_neutral(folder, names)` | Looks for each word as a whole word, case-insensitively, in every UTF-8 file, and raises `SEPackSourceNotNeutralError` at the first one, naming the file and the word. A file that is not UTF-8 is skipped |
| `PackLockFile.location(root)` | `<root>/hscaffold.lock` |
| `PackLockFile.read(root)` | The `PackLock`, empty when the file is absent; `SEPackSourceLockError` when it is unreadable or invalid |
| `PackLockFile.render(lock)` | The YAML text: one `packs` key, sorted keys, no `None` field |
| `PackLockFile.write(root, lock)` | Writes through a temporary file and `os.replace`, so a failure leaves the old lock whole |
| `PackStore.folder(kind, name)` and `holds(kind, name)` | The folder of a pack, and whether it exists |
| `PackStore.files(folder)` | The sorted POSIX paths of the regular files, `.git` left out. A symbolic link raises `SEPackSourceReadError` |
| `PackStore.hash_of(folder)` | `sha256:` and the digest of, for each file, its path, a zero byte, its size, a zero byte and its bytes |
| `PackStore.place(kind, name, checkout, then)` | Copies the checkout beside the pack, moves the old folder aside, moves the new one in, then calls `then` (the lock write). A failure puts the old folder back |
| `PackStore.delete(kind, name)` | Removes a pack's folder when there is one |

The five pack kinds (`PackKind`) are
`agent`, `catalogue`, `language`, `rule` and `workflow`.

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

### Company packs

The store hashes each pack folder through `FolderDigest` (see [`core/file/digest/`](../../core/file/digest/digest.py)),
and a pack has the kind `company` as well as the kinds of the other packs (D61, [`E-F3-04`](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)). A company pin records that
digest, so a changed company repository is seen before it is used. The pin and the lock of a company are described in
[`E-F3-04`](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).

### Skill, hook and MCP server packs

Besides language packs and adapters, a pack can now bring three kinds of data: `skill`, `hook` and `mcp-server`
([REQ-T01-12](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md)).
Each is a Git repository, fetched and pinned like any other pack ([REQ-T01-07](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)),
and each holds only data. The kinds are read by `PackContentFile`, which runs no code of a pack (D43).

| Kind | Layout of the pack | Read by |
| --- | --- | --- |
| `skill` | `skills/<name>/SKILL.md`, one folder per skill, in the Agent Skills layout | [`source/skill/skill.py`](source/skill/skill.py) (`PackSkillFile`) |
| `hook` | `hooks.yaml`, the hooks of the pack as YAML | [`source/hook/hook.py`](source/hook/hook.py) (`PackHookFile`) |
| `mcp-server` | `servers.yaml`, the MCP servers of the pack as YAML | [`source/server/server.py`](source/server/server.py) (`PackServerFile`) |

Every kind may also hold the common files of the pack (`hscaffold-pack.yaml`, `README.md`, `LICENSE`, `LICENCE`),
listed by `PackLayout.COMMON`.

**What is refused**

- **`PackLayout`** refuses a script (a file starting with `#!`), a binary file (not UTF-8 text) and any file outside
  the layout of the kind. The refusal is `SEPackSourceLayoutError`, and the pack must be tagged again.
- **The neutral check** (`PackManifestFile`) refuses a skill, hook or server pack that names a provider, a tool or a
  model: `SEPackSourceNotNeutralError`.
- **`PackClash`** refuses a pack that takes a name of the harness (a skill or a server whose name is a shipped
  skill, or that starts with `hscaffold`), or a hook that would replace or disable a guard of the harness. The
  refusal is `SEPackSourceClashError`. No pack hook runs before a guard: the renders append them after the harness's
  own hooks (BR-F5-12).

**From preview to content**

```mermaid
flowchart LR
    source["PackSource: the checkout of a tag"] --> layout["PackLayout: data files only"]
    layout --> neutral["PackManifestFile: neutral check"]
    neutral --> preview["PackPreview: what the pack brings"]
    preview --> content["PackContentFile: skills, hooks and servers read"]
    content --> skill["PackSkillFile / PackHookFile / PackServerFile"]
    skill --> clash["PackClash: no name or guard clash"]
    clash --> pack["PackContent: the pin and its items"]
```

1. **Preview.** `PackSource` checks out the tag, and checks the layout and the neutral check. It returns a
   `PackPreview` of what the pack brings, and writes nothing in the project.
2. **Read.** `PackContentFile` reads the files of the kind with `PackSkillFile`, `PackHookFile` or `PackServerFile`,
   each validated by its model, then runs `PackClash` on the items it read. `PackDocumentFile` reads the two YAML files
   with `yaml.safe_load`, so no code runs (D43).
3. **Assemble.** The items are joined to their pin as a `PackContent`. Its validator refuses a pin of another kind
   (`SEPackContentInvalidPin`), and items that do not match the kind of the pin (`SEPackContentMixedKinds`).

The scan of skills and hooks for commands, network access and secrets ([REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md))
is not here: it runs in the engine, on the `PackContent` this package returns (see
[`engine/managed/`](../../engine/managed/README.md)).

## 🕸️ Code graph

![Code graph of the registry](.graphify/graph.svg)

Each node is a class or a function, coloured by its community. A solid edge is a call or an import; a dashed edge is a weaker link. Redraw it with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/registry` after any change to this folder's code.

## 📁 Structure

```text
registry/
├── .graphify/              # the code graph and its report
├── __init__.py             # the package
├── registry.py             # Registry: scans the entry points, checks the contract, gives the class
├── exception/              # the SERegistryError family, one grouped file
│   ├── __init__.py         # re-exports every error
│   └── registry_errors.py  # SERegistryError and its four subclasses
└── source/                 # data packs from a Git repository
    ├── __init__.py         # the package
    ├── source.py           # PackSource: preview, install, discard, remove and pinned
    ├── exception/          # the SEPackSourceError family, one grouped file
    ├── lock/               # PackLockFile: reads and writes hscaffold.lock
    ├── manifest/           # PackManifestFile: reads hscaffold-pack.yaml, and refuses a word of vendor-words
    ├── repository/         # PackRepository: the tags of a pack, its clone and the signature of a tag
    └── store/              # PackStore: the copies of the packs in .hscaffold/packs/, listed and hashed
```

The models the layer reads and returns are in [`model/extension/registry/`](../../model/extension/registry/): `RegistryKind` in `enums.py`, `RegistryEntry` in `entry/`, `RegistryContract` in `contract/`, each with its model exceptions. The models of a data pack are in [`model/extension/registry/source/`](../../model/extension/registry/source/): `PackKind` in `enums.py`, and `PackManifest` in [`manifest/`](../../model/extension/registry/source/manifest/manifest.py), `PackPin` in [`pin/`](../../model/extension/registry/source/pin/pin.py), `PackLock` in [`lock/`](../../model/extension/registry/source/lock/lock.py), `PackPreview` in [`preview/`](../../model/extension/registry/source/preview/preview.py), `EngineRange` in [`range/`](../../model/extension/registry/source/range/range.py) and `VendorCatalog` in [`vendor/`](../../model/extension/registry/source/vendor/vendor.py), each with its model exceptions.

### The models

All are Pydantic models in [`model/extension/registry/`](../../model/extension/registry/), with their own exceptions beside them.

| Model | Fields and rules |
| --- | --- |
| `RegistryKind` | `language-pack`, `git-host`, `pm-tool`, `ai-tool`. `group` gives the entry-point group, `hscaffold.` and the value with `_` for `-` and an `s`: `hscaffold.ai_tools` |
| `RegistryEntry` | `kind`, `name`, `target` (`module.path:ClassName`), `package`, `package_version` and the optional `interface_version`, set by `describe` |
| `RegistryContract` | `kind`, `interface_versions` (default `["1"]`, a non-empty list of distinct strings) and `operations` (default none) |
| `PackKind` | `agent`, `catalogue`, `language`, `rule`, `workflow` |
| `PackManifest` | `kind`, `name` (kebab-case) and `engine` (a range). It is the content of `hscaffold-pack.yaml` |
| `EngineRange` | `text`: clauses joined by commas, each an operator among `>=`, `<=`, `==`, `!=`, `>`, `<` and a dotted number, such as `>=0.4,<0.6`. `contains(version)` tests an engine version |
| `PackPin` | `kind`, `name`, `source` (a credential is refused), `version`, `engine`, `signature` (`unsigned`, or a scheme and a fingerprint such as `ssh:SHA256:...`), `hash` (`sha256:` and 64 lower-case hex digits) and the optional `previous` |
| `PackLock` | `packs`, a list of pins. `find(kind, name)`, `with_pin(pin)` and `without(kind, name)` return a pin or a new lock |
| `PackPreview` | `pin`, `files` and `checkout`, the temporary folder |
| `VendorCatalog` | `providers`, `tools` and `models`, lower-cased words, and `words()` for all of them |

## ✅ Testing

The tests are in [`tests/extension/registry/`](../../../../tests/extension/registry/). They do not mock the installed packages: a throw-away package is written as a `*.dist-info` folder on a temporary `sys.path`, with its entry points and its module, so the scanner and the loader read the same files that a real installation writes (`throw_away_package.py`). The files cover the contract check (`test_contract.py`), the entry-point scan (`test_entry_point.py`), the `Registry` class (`test_registry.py`, which includes `fetch`, `install` and `pins` beside a pack source) and one more guard (`test_name_list.py`): the registry code is parsed and must hold no name of a pack or an adapter, so the engine stays ignorant of them.

The tests of `source/` are in [`tests/extension/registry/source/`](../../../../tests/extension/registry/source/), one folder per sub-folder of `source/` (`exception`, `lock`, `manifest`, `repository` and `store`). They run against a local Git repository, created by `local_source.py` and driven through the real `git` and `ssh-keygen`: its tags are SSH-signed with a trusted key, or with an untrusted one, so that the signature check passes and fails on real signatures. A test that needs `ssh-keygen` is skipped when it is not installed. No Git host is reached, and no credential is written. Run them with:

```bash
uv run pytest tests/extension/registry -n 2
```

## 📖 Related documentation

- [t01-engine-core](../../../../docs/specs/03-technical/t01-engine-core/README.md): the technical capability this layer belongs to.
- [REQ-T01-07, packs from a Git repository](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md) and [UC-F3-09, install a pack from a Git repository](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).
- [REQ-T06-26, layered packs that extend another, with a three-way merge](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md): the `extends` declaration and the base recorded in the lock.
- [E-F3-04, pack pin and lock](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) and [BR-F3-08, nothing is written without the person's approval](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).
- [BR-F5-13, a workflow pack names no provider, tool or model](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and [REQ-T08-03, no credential in a configuration file or a log](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
- [I-T01-03, registry of packs and adapters](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) and [D47, v2 keeps today's behaviour and asks when in doubt](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- [D3, language packs](../../../../docs/specs/06-decisions/product/d3-language-packs.md) and [D36, runnables and generic base classes](../../../../docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md).
- [D37, Pydantic models, layers and no class methods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, licensed under Apache-2.0.</sub></p>
