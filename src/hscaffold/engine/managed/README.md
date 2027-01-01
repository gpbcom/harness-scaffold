<p align="center">
  <h1 align="center">🧾 <code>managed/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The managed files of the engine</b>: it fills a <b>template</b> with the values of <b>harness.yaml</b>, writes the
  result as the <b>same bytes</b> on every system, and records every file it wrote in a <b>manifest</b> so that a second
  run changes nothing.
</p>

> [!NOTE]
> **Status:** T1.01 delivers the rendering of a template, `TemplateRenderer`, and the text file, `TextFile`, with their
> refusals. T1.02 adds the manifest of managed files: the content digest, `TextFile.digest`, the reader and writer of
> `manifest.json`, `ManifestFile`, and the generation of a batch of files with its manifest, `Generation`. T1.03 adds the
> overrides: the reading of the overrides folder and the merge of one override into its generated text, both in
> `OverrideFolder`. T1.04 adds the drift check: `DriftCheck` compares each managed file with its hash, and prints the
> report. The adapter templates come with T1.05, and the `doctor` command that calls the
> check with T1.10, of the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md). The names of the overrides folder and of the extend header
> are **Proposed**: they wait for the owner's confirmation.
> T1.11 adds the managed settings of an AI coding tool: `SettingsFile` merges, upgrades and removes its harness keys one
> by one, `GitIgnoreFile` lists the local files of a project, and `ToolFolder`
> names the files of a tool's folder that nothing manages. Their refusals are the `SESettingsFileError` family.
> T2.04 adds the check of several language packs in one repository: `PackClaim` refuses overlapping pack folders, two
> files that clash once case-folded and a pack's file outside its folders, before `Generation` writes any file. Their
> refusals are `SEGenerationPackClash`, `SEGenerationPackFolderClash` and `SEGenerationPackOutsideFolders`, subclasses of `SEGenerationError`.
> T4.16 adds the scan of skills and hooks before they are written: `SafetyScan` looks for commands, network access and
> secrets with the patterns of its catalogue, prints each finding and asks the person about it. `Generation` runs the review before it writes a batch. Their refusals are the `SEScanPatternFileError` family.
> T3.29 adds the three-way merge of an overridden file: `ThreeWayMerge` merges the team's override and the engine's new
> render over the engine's previous render, the base, kept by `MergeBaseFolder` in `.hscaffold/bases/`. An overlap is
> never hidden. Their refusals are the `SEMergeError` family.
> The team's own files are told apart from the engine's by the manifest's owner, `ManifestOwner`: `Generation` never
> writes a team-owned path, `OverrideFolder` refuses an override of one, `ToolFolder.fix` names the two ways out of a
> file nothing manages, and `OwnedFileReview` in [`drift/owned/`](drift/owned/) reviews the team-owned files that changed
> since their hash was recorded.
> T9.39 makes every key-managed file a key-by-key merge: `KeyManagedFile` picks the handler of each file from its suffix,
> `SettingsFile` merges JSON and `TomlSettingsFile` merges TOML with the team's order, comments and formatting kept. The
> MCP servers of the key-managed files are checked before they are written by `McpServerCheck`, and the person's answers
> to its findings are kept in `.hscaffold/mcp-answers.json` by `McpAnswerFile`. Their refusals are the
> `SEMcpServerError` family. Nothing is written for a team server before the person confirms it.
> T9.45 adds the layered packs of [`layer/`](layer/): `PackLayering` applies an extension's changes on its base, and
> `ThreeWayPackMerge` merges it with a newer base, for the workflow, agent and rule packs. `PackChain` orders a chain of
> extensions, and `AgentPackResolver` resolves the team's agent packs through it. Their refusals are the
> `SEPackLayerError` family. The rule pack layering is not yet called by `rule pack add` or `rule pack update`. The workflow layering is called by the workflow extension of
> [`module/lifecycle/workflow/`](../../module/lifecycle/workflow/extension/extension.py).
> The models the folder reads are in [`model/engine/managed/`](../../model/engine/managed/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

Every file the engine writes into a project comes from a template: a text with placeholders such as
`{{ project.name }}`, rendered with the project's validated `harness.yaml`. The engine also keeps a list of what it
wrote, the manifest, so that it knows which files belong to it. This folder holds the classes that do that work:

| Folder | Class | Holds |
| --- | --- | --- |
| [`template/`](file/template/) | `TemplateRenderer` | Finds a template by its id, fills its placeholders and writes the result |
| [`text/`](../../core/file/text/) | `TextFile` | The only code that reads and writes text, so line ends and encoding are the same everywhere, and the `sha256:` digest of a file's content, as written in the manifest |
| [`manifest/`](file/manifest/) | `ManifestFile` | Reads, validates and writes `manifest.json` of a scope |
| [`generation/`](generation/) | `Generation` | Scans the skills and hooks of one batch, writes it, then its manifest, and recovers from a failure |
| [`scan/`](generation/scan/) | `SafetyScan` | Scans the skills and hooks for commands, network access and secrets before they are written, and asks the person about each finding |
| [`generation/claim/`](generation/claim/) | `PackClaim` | Checks a batch of several language packs before `Generation` writes it: overlapping folders, clashing paths and files outside their pack's folders |
| [`override/`](override/) | `OverrideFolder` | Reads the project's overrides folder and merges each override into the text rendered for its target, and refuses an override of a team-owned file |
| [`override/merge/`](override/merge/) | `ThreeWayMerge` | Merges the team's override and the engine's new render over the previous render, line by line, and lists each overlap, in memory |
| [`agent/`](agent/) | `AgentPackResolver` | Resolves the neutral agent pack of the project once: the shipped pack, each pinned pack replacing the kinds it holds, and the team's agent packs layered on it, with no Git and no network |
| [`layer/`](layer/) | `PackLayering` | The base of the layered packs: applies an extension's changes on its base, and merges it three ways with a newer base, for the workflow, agent and rule kinds |
| [`layer/application/`](layer/application/) | `LayerApplication` | Applies the changes of an extension (`add`, `change`, `append`, `off`, `remove`, `replace`) to the items of its base, refusing a control of the person |
| [`layer/chain/`](layer/chain/) | `PackChain` | Orders the chain of a pack from its full base up, refusing a missing base, a loop or more than three extensions |
| [`layer/merge/`](layer/merge/) | `ThreeWayPackMerge` | Merges an extension with a newer base, keeps the extension's side of each overlap, and settles the overlaps by the person's choices |
| [`override/neutral/`](override/neutral/) | `NeutralOverride` | Applies the overrides of the neutral source, the agents and the skills under `.hscaffold/overrides/agent/` and `skill/`, before any AI tool adapter renders them |
| [`render/`](render/) | `AdapterFileRender` | Gives the text of one file of an AI tool adapter, the same for an upgrade and an init: neutral override, then the tool's shaping |
| [`override/merge/`](override/merge/) | `MergeBaseFolder` | Reads and writes the base of each overridden file in `.hscaffold/bases/`, refusing any path that leaves that folder |
| [`drift/`](drift/) | `DriftCheck` | Compares each managed file with its hash in the manifest, and writes nothing, then prints `No drift.` or each drifted, missing or unreadable file with its reason and fix |
| [`settings/`](file/settings/) | `SettingsFile` | Merges, upgrades key by key, uninstalls and checks a JSON settings file, with the harness's part hashed and the team's keys never touched |
| [`file/key/`](file/key/) | `KeyManagedFile` | The one entry point to the files managed key by key: their catalogue in `app.yaml`, and the choice of the JSON or the TOML handler by suffix |
| [`file/toml/`](file/toml/) | `TomlSettingsFile` | Merges, removes and checks a TOML settings file key by key, as a `tomlkit` document, so the team's order, comments and formatting are kept |
| [`generation/scan/mcp/`](generation/scan/mcp/) | `McpServerCheck` | Checks each MCP server entry before it is written (an unpinned package, a remote address, a literal credential), shows the command it runs, and asks the person about each finding |
| [`generation/scan/mcp/answer/`](generation/scan/mcp/answer/) | `McpAnswerFile` | Reads and writes `.hscaffold/mcp-answers.json`, the answers the person gave to the MCP findings |
| [`file/ignore/`](file/ignore/) | `GitIgnoreFile` | Lists the local files of a project in its `.gitignore`, appending only the missing lines |
| [`drift/folder/`](drift/folder/) | `ToolFolder` | Names each file of an AI tool's folder that is neither managed nor an exception, as a drift finding, and names the two ways out of it |
| [`drift/owned/`](drift/owned/) | `OwnedFileReview` | Reviews the team-owned files that changed since their recorded hash: scans them, asks the person, and returns the manifest to save |

The folder sits in the `hscaffold` package of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md),
beside [`config/`](../../core/config/README.md), and delivers the following specifications of the
[T7 capability, templates and managed files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md):

| Delivers | Specification |
| --- | --- |
| Every file the tool writes rendered from a template with the project's configuration | [REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) |
| The manifest of managed files, the list of what the tool wrote | [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md) |
| Managed text files written as UTF-8, LF and no byte order mark | [REQ-T07-05](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md) |
| Every command can run again and does nothing twice | [REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| The manifest file of a scope | [E-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) |
| Managed files plus overrides, the decision behind the folder | [D15](../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md) |
| The layout of the template and override folders | [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| Overrides merged at every generation, never lost | [REQ-T07-03](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md) |
| An overridden managed file is merged three ways, and an overlap is never resolved silently | [BR-F3-10](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md) |
| The three-way merge of an overridden managed file | [REQ-T07-07](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md) |
| An override is never overwritten | [BR-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md) |
| Customise a managed file through an override | [UC-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) |
| The drift check: a managed file edited by hand is reported, never overwritten silently | [REQ-T07-04](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md) |
| Check for hand-edited managed files | [UC-F3-04](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) |
| A hand-edited managed file fails the drift check and is never overwritten silently | [BR-F3-03](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md) |
| The override file of a project | [E-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-02-override.md) |
| Every MCP file is merged key by key, TOML included | [REQ-T07-11](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) |
| MCP servers are checked before they are written | [REQ-T13-14](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) |
| The settings file is managed key by key, beside the team's own keys | [REQ-T13-03](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md) |
| Personal settings are never written into the project | [REQ-T13-04](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md) |
| Settings and hooks are checked | [REQ-T13-07](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md) |
| The whole AI tool folder is set up by the engine | [REQ-T13-08](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md) |
| Skills and hooks are scanned before they are written | [REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) |
| Nothing is written without the person's approval | [BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) |
| The engine keeps today's behaviour and asks when in doubt | [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) |
| Nothing is written without the person's approval, the decision | [D49](../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) |

The settings rules are of the [T13 capability, AI tool settings and hooks](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/README.md),
decided in [D35](../../../../docs/specs/06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md).

## 💼 Business logic

- **The same input gives the same bytes.** A template rendered twice with the same `harness.yaml` gives the same text, on
  Linux, macOS and Windows alike, because the text is always written as UTF-8 with LF line ends
  ([REQ-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md),
  [REQ-T07-05](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).
- **A missing value stops the rendering.** A placeholder whose variable is absent from `harness.yaml` is refused. The
  message names the template and the variable, so that the person knows which key to set, and nothing is written.
- **No half-written file.** A rendering that fails creates no file: `TemplateRenderer.write` renders the whole text
  before it opens the target.
- **A second run changes nothing.** `Generation` rewrites a file only when its bytes change, and rewrites `manifest.json`
  only when its bytes change, so that running the same generation again leaves the project as it was
  ([REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **Several language packs never claim one file.** A repository can hold several language packs, each owning its folders.
  `PackClaim` refuses a pack listed twice, two packs whose folders overlap, two files whose paths are equal once
  case-folded, and a pack's file outside its folders, and the refusal names the packs and the file. Nothing is written
  when one of them is found ([REQ-T02-04](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md),
  [I-T02-01](../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md),
  [D3](../../../../docs/specs/06-decisions/product/d3-language-packs.md)).
- **One manifest lists every pack.** The checked batch goes to the unchanged `Generation`, so `manifest.json` lists each
  file once, with its pack in `tool`, and a project with one pack gets the same manifest as before
  ([E-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).
- **A bad batch is refused before anything is written.** The manifest of the batch is built and validated first, so that
  an invalid file, or a manifest the models refuse, writes nothing.
- **Only a file of the manifest is managed.** A file that is not listed in `manifest.json` belongs to the person, and the
  engine never removes it. Only a file of the batch being generated is written over it: a batch file at a path the
  manifest does not list yet, even one the team wrote, is overwritten and gets a full entry ([BR-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)).
- **A team-owned file is never rewritten.** The manifest marks a file the team wrote as `team`, so `Generation` never
  writes its path, an override of it is refused, and a change to it is accepted only once the person confirms the new
  content ([REQ-T07-10](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md),
  [E-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).
- **A failure leaves a true manifest.** When a write fails halfway, `Generation` removes the files and folders it created
  and saves a manifest that lists only the files really written, so that the next run starts from the disk as it is
  ([UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
- **A bad manifest is refused with its place.** `ManifestFile` names the file and the field that is wrong, and never
  writes over a manifest it cannot read.
- **Byte order marks and foreign line ends do not leak.** A leading byte order mark is removed, and every `\r\n` or `\r`
  becomes `\n`, both when a template is read and when a file is written.
- **An override is never overwritten.** The project's overrides folder, `.hscaffold/overrides/` by default, is read and
  never written: no generation creates, changes, moves or deletes a file of it
  ([BR-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)).
- **An override is merged at every generation.** Each generated file with an override at the same relative path is
  merged with it, so a project keeps its own changes when the engine is upgraded
  ([REQ-T07-03](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md),
  [UC-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)).
- **An override cannot leave its folder.** A path with a `..` segment, an absolute path or a path that escapes the
  overrides folder is refused, and so is an override file that is not UTF-8.
- **A bad override skips one file only.** The render of that file is skipped and the report names the file and the
  problem; the other files are still generated.
- **Orphans are reported, never deleted.** An override that matches no generated file is listed as an orphan, and the
  engine leaves it on the disk for the person to decide.
- **A hand-edited file is reported, never overwritten silently.** `DriftCheck` compares each managed file with its hash
  in the manifest. A file whose content differs is reported as edited by hand, and the fix is to move the change to the
  overrides folder, so that the person's change survives the next generation
  ([REQ-T07-04](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md),
  [BR-F3-03](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).
- **The check only reads.** It creates, changes and deletes no file, and it reads only the managed files of the
  manifest, so the overrides folder is never drift ([UC-F3-04](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)).
- **Same content, same hash, on every system.** The digest is taken after every `\r\n` becomes `\n` and one leading byte
  order mark is removed, so a file checked on Windows, macOS or Linux gives the same result
  ([REQ-T07-05](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)).

- **The team's keys survive every upgrade.** `SettingsFile.upgrade` merges the harness's keys into the settings file
  and keeps every other key, the team's own first, so a permission or a hook the team added stays
  ([REQ-T13-03](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)).
- **Every MCP file keeps the team's servers.** A key-managed file that holds MCP servers, JSON or TOML, is merged key by
  key, so a team's `[mcp_servers.<name>]` table survives an upgrade as its own keys do. An `extend` override of such a
  file is merged key by key too, in TOML as in JSON and YAML: tables are merged and arrays appended
  ([REQ-T07-11](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)).
- **An MCP server is checked before it is written.** `McpServerCheck` looks for a package runner with no exact version or
  image digest, a remote address that is not `https`, and a literal credential in an environment value, a header or an
  argument. Each finding is a question for the person, and the command or address each server runs is shown first
  ([REQ-T13-14](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md)).
- **A refused MCP answer is never assumed.** A finding the person has not answered is asked again next time. The
  answers are stored in `.hscaffold/mcp-answers.json`, which holds no secret, and an unreadable or unwritable answers file
  raises its own error, `SEMcpAnswerFileUnreadable` or `SEMcpAnswerFileUnwritable`.
- **A second upgrade writes nothing.** The merged text is compared with the text read, and the file is written only when
  they differ, so an upgrade that changes no key leaves the file's bytes as they were
  ([REQ-T13-03](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)).
- **A removed harness key is named.** `SettingsFile.key_report` names each key of the harness's part that the file lacks
  or holds with another value, as a drift finding with the key's dotted path, and writes nothing
  ([REQ-T13-07](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md)).
- **Personal settings are never written into the project.** `SettingsFile` writes only the settings it is given, and the
  local files of the project are listed in `.gitignore` by `GitIgnoreFile.ensure`. It appends only the missing lines and
  never removes, reorders or changes a line the team wrote, so a local file is kept out of the commits
  ([REQ-T13-04](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)).
- **A planted file is named.** `ToolFolder.report` lists each file of the tool's folders that is neither in the manifest
  nor an exception, as a drift finding, and never follows a symbolic link
  ([REQ-T13-08](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)).
- **Uninstall keeps the team's keys.** `SettingsFile.uninstall` removes only the harness's part: a key the harness holds as a
  plain value is removed whatever its value in the file, a list item only if the harness holds it, and a dictionary or
  list left empty is dropped. The file is deleted only when nothing is left in it, so a settings file the team also uses survives the removal of the harness
  ([REQ-T13-03](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)).
- **The check only reads.** `SettingsFile.key_report` and `ToolFolder.unmanaged` create, change and delete nothing.
- **Every skill, hook and settings file is scanned before it is written.** `Generation` runs the scan on each batch, and the scan looks
  for commands, network access and secrets in the text of the skills, the hook files and the settings files that hold hooks (kinds `PERMISSIONS` and `CI`)
  ([REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
- **The scan only reads.** It never runs a skill or a hook, opens no file and starts no process
  ([REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
- **A finding names its place, never its secret.** Each finding gives the file and the line, and the check it failed. No
  line's content is logged or returned, so a secret is never quoted
  ([REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
- **Without a terminal, a finding is a warning.** Each finding is printed as one warning line, and neither the write nor
  the exit code changes ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **A file is left out only after the person's confirmation.** In a terminal, the person chooses for each finding and
  confirms the files left out, and the confirmation defaults to No
  ([BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md),
  [D49](../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).

- **A company improvement reaches a project that customised the same pack.** A workflow, agent or rule pack may extend
  another pack and hold only its changes, so that a newer base of the company is merged with the project's changes
  three ways: the changes that do not overlap both survive, and an overlap is asked about, never resolved silently
  ([REQ-T06-26](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md),
  [BR-F3-10](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)).
- **A pack never removes a control of the person.** A workflow extension may add or change a step, but a change that
  removes or weakens one of the person's controls, such as the approval of a plan, is refused
  ([BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
  The read-only tools of the planner and the reviewer cannot be widened either.
- **Every change of a pack is visible.** `workflow explain` shows the origin of each step, so that the person can see
  which pack set it before it runs.
- **The team extends at every level** ([D61](../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)):
  an extension of a base it names is the default of `workflow new`. A copy stays possible through `workflow new --copy`,
  and a team file without `extends` runs unchanged (D47), so a copy does not follow its base.

## ⚙️ How it works

```mermaid
flowchart TD
    check[PackClaim.check: batch of several packs] --> owners[_check_owners: each pack listed once, folders disjoint]
    owners -->|a pack listed twice or folders overlap| clash[SEGenerationPackFolderClash]
    owners --> clashes[_check_clashes: paths equal once case-folded]
    clashes -->|two files clash| pathclash[SEGenerationPackClash]
    clashes --> folders[_check_folders: each file inside its pack's folders]
    folders -->|outside its folders| outside[SEGenerationPackOutsideFolders]
    folders --> sorted[files sorted by path]
    sorted --> generate[Generation.generate: unchanged]
    generate --> manifest[(one manifest.json, pack in tool)]
```

```mermaid
flowchart TD
    render[TemplateRenderer.render] --> find[_find: template by id]
    find -->|no template| notfound[SETemplateNotFound]
    find --> read[TextFile.read: UTF-8, then normalise]
    read -->|unreadable| unreadable[SETextFileUnreadable]
    read --> dump[config.model_dump in JSON mode]
    dump --> fill{each placeholder}
    fill --> lookup[_lookup: follow the dotted path]
    lookup -->|absent| missing[SETemplateVariableMissing]
    lookup --> text[_text_of: scalar to text]
    text -->|mapping or list| invalid[SETemplateVariableInvalid]
    text --> join[join the pieces, then normalise]
    join --> rendered[RenderedFile]
    rendered --> write[TextFile.write: normalise, UTF-8, create folders]
    write -->|cannot write| unwritable[SETextFileUnwritable]
    write --> file[(target file)]
```

```mermaid
flowchart LR
    batch[Generation.generate: batch of files] --> entries[_entry: digest of each file]
    entries --> build[_manifest: validate the manifest]
    build -->|refused| refused[refused before anything is written]
    build --> merge[_merge: keep the entries of other files]
    merge --> write[_write_all: write the files in path order]
    write -->|a failure| recover[_recover: remove what was created, save what is written]
    write --> save[ManifestFile.save: write manifest.json when its bytes change]
    save --> manifest[(manifest.json)]
```

```mermaid
flowchart LR
    ext[PackExtension: the changes of one pack] --> chain[PackChain.order: deepest base up]
    chain -->|loop, missing base or too deep| refuse[SEPackLayerError family]
    chain --> apply[PackLayering.layered: LayerApplication.apply each extension]
    apply -->|a change not allowed or control removed| refuse
    apply --> items[items with their origin]
    items --> pack[PackLayering.pack: the resolved pack, validated whole]
    pack --> resolved[(resolved pack)]
    newer[newer base] --> merge[PackLayering.merge: ThreeWayPackMerge.merge]
    ext --> merge
    merge --> overlaps[PackMerge: merged items and overlaps]
    overlaps --> settle[ThreeWayPackMerge.settle: the person's OverlapChoice]
    settle --> newext[(extension on the newer version)]
```

### 🧱 Layering the packs

[`PackLayering`](layer/base.py) is the base of the three kinds of layered pack: the workflow, the agent and the rule
packs. Each kind subclasses it with three methods only: `items` splits a pack into its keyed items, `policy` says what
an extension of those items may change, and `pack` builds the resolved pack and validates it whole. The layering itself
is written once, in the base. Its three kinds are:

| Kind | Layering | Items | What an extension may change |
| --- | --- | --- | --- |
| Workflow | [`WorkflowPackLayering`](layer/workflow/workflow.py) | the steps, by name | add a step, replace a step, change its settings, or remove a step that is not a control of the person |
| Agent | [`AgentPackLayering`](layer/agent/agent.py) | the agent definitions, by kind | add a kind, change its description, tools, tier or instructions, the instructions replaced or appended to; a read-only kind may not gain a changing tool |
| Rule | [`RulePackLayering`](layer/rule/rule.py) | the rules, by ID | add a rule, replace a base rule by its ID, or turn a base rule off with its reason |

[`LayerApplication.apply`](layer/application/application.py) applies the changes of one extension, in order, to a copy of
its base. Each change is one of six operations, and the policy of the kind decides which of them are allowed:

1. `add` inserts a new key, after the key it names or at the end, and refuses a key the base already holds.
2. `change` sets some settings of an item the policy allows, and refuses any other setting.
3. `append` adds text after the text of a setting that the policy marks as appendable, separated by a blank line.
4. `replace` and `remove` (or `off`) replace or delete an item, and are refused when the key is a control of the person.
5. Every operation names a key the base holds, except `add`, and every item the change sets records the extension as its origin.

The settings of an item are held as a list of entries, each a name and its value, never as a dictionary in a model
([D66](../../../../docs/specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md)). The list is written
back as a mapping only when the resolved pack is rendered, so the files keep their key order.

[`PackChain.order`](layer/chain/chain.py) orders the chain of a pack from its full base up. It refuses a base that is
not known, a chain that comes back to a pack, and more than three extensions above the full pack (`DEPTH_MAX`). The
layered items are then applied one extension after another, from the deepest up, by `PackLayering.layered`, and the
last extension gives the resolved pack, validated by `PackLayering.pack`. A pack that extends nothing runs unchanged.

When the base changes, [`ThreeWayPackMerge.merge`](layer/merge/merge.py) merges the extension with the newer base,
against the base the extension was made against. Each change is checked against the newer base: a change whose
target is gone, or whose setting the newer base has already changed, is an **overlap**, reported as a `PackOverlap`
with both sides, and a change that still applies is kept. A change that does not overlap survives the update. The
merge writes nothing: it returns a `PackMerge`, the merged items and the overlaps. [`ThreeWayPackMerge.settle`](layer/merge/merge.py)
then builds the extension to write, once the person has given one `OverlapChoice` for each overlap: `keep-extension`
keeps what the extension says, and `take-base` takes what the newer base says. Settling with a missing choice is
refused.

[`AgentPackResolver`](agent/agent.py) reads the team's agent packs from `.hscaffold/agent-packs/`, orders them through
`PackChain`, checks their version ranges, and layers them on the shipped agent pack, with no Git and no network.

### 🖋️ Rendering a template

1. **Find.** [`TemplateRenderer._find`](file/template/template.py) returns the template of the given id, from the
   templates it was built with. An unknown id raises `SETemplateNotFound`.
2. **Read.** [`TextFile.read`](../../core/file/text/text.py) reads the template bytes, decodes them as strict UTF-8 and normalises
   them. A missing file, a folder or a file that is not UTF-8 raises `SETextFileUnreadable`.
3. **Dump.** The configuration is turned into JSON data with `model_dump(mode="json")`, so that every placeholder reads
   plain values.
4. **Find the placeholders.** `VARIABLE_PATTERN` matches each `{{ dotted.kebab.path }}` of the text, see
   [the placeholder syntax](#the-placeholder-syntax).
5. **Look up.** [`_lookup`](file/template/template.py) follows the path one segment at a time, through the keys of a
   mapping and the indexes of a list. An absent key, an index out of range or a `null` value raises
   `SETemplateVariableMissing`.
6. **Turn into text.** [`_text_of`](file/template/template.py) writes a boolean as `true` or `false`, a string as
   it is and any other scalar with `str`. A mapping or a list raises `SETemplateVariableInvalid`.
7. **Join.** The text between the placeholders and the replaced values are joined, then normalised once more.
   The result is a `RenderedFile` with the template's id and version.
8. **Write.** [`TemplateRenderer.write`](file/template/template.py) renders first, so that a failure creates nothing,
   then gives the text to [`TextFile.write`](../../core/file/text/text.py), which normalises it, encodes it as UTF-8, creates the
   missing parent folders and writes the bytes. A failure raises `SETextFileUnwritable`.

### Filling a file with plain values

[`TemplateRenderer.fill(path, values)`](file/template/template.py) is the other way to fill a text. It reads one file
through `TextFile`, and replaces each placeholder in one pass by the value of the same name in `values`, a dictionary of
strings. A placeholder here is a single kebab-case name with no dot, `{{ name }}`. A value that itself holds a
placeholder is not expanded again. A name with no value raises `SETemplateVariableMissing`, naming the first one and
the file, and the log lists every missing name. Nothing is written.

### The placeholder syntax

A placeholder is a dotted path between double braces, `{{ project.name }}`. The spaces inside the braces are optional.
Each segment is lower-case letters, digits and hyphens, starting with a letter or a digit, so the key is the kebab-case
name of the field in `harness.yaml`.

| Placeholder | Reads | Text written |
| --- | --- | --- |
| `{{ project.name }}` | The key `name` of the mapping `project` | The text of the value |
| `{{ modules.0.name }}` | The key `name` of the first item of the list `modules` | The text of the value |
| `{{ enabled }}` | A boolean | `true` or `false` |
| `{{ project }}` | A mapping | Refused with `SETemplateVariableInvalid` |

A list is followed by its index, a decimal number that must be inside the list, and nothing else is read from it. A
placeholder of a key that is not in the data, or whose value is `null`, is refused as missing.

### 🔐 Hashing a file

1. **Normalise.** [`TextFile.digest`](../../core/file/text/text.py) (on bytes; `digest_of(path)` does the same on a file, read in chunks) removes one leading UTF-8 byte order mark and turns every `\r\n`
   into `\n`. A lone `\r` is kept.
2. **Hash.** It returns `sha256:` followed by the lowercase hexadecimal SHA-256 of the normalised bytes. The same
   content gives the same digest on every system, so the manifest can be compared across machines.

### 📜 Reading and writing the manifest

The manifest of a scope is `manifest.json` in the `.hscaffold/` folder of the project, or in `~/.hscaffold/` at global
scope. Its fields, and the rules they follow, are in [`model/engine/managed/`](../../model/engine/managed/README.md).

1. **Locate.** [`ManifestFile.location`](file/manifest/manifest.py) gives the path of the manifest of a scope.
2. **Read.** [`ManifestFile.read`](file/manifest/manifest.py) returns `None` when there is no manifest yet, and otherwise
   [`ManifestFile.parse`](file/manifest/manifest.py) reads the file as UTF-8 and parses it as JSON. A missing file, a file
   that cannot be read and a file that is not JSON each raise their own error, `SEManifestFileMissing`,
   `SEManifestFileUnreadable` and `SEManifestFileUnparsable`, and the message names the path.
3. **Validate.** [`ManifestFile.to_model`](file/manifest/manifest.py) validates the data as a `Manifest`. A refused field
   raises its own exception, and `parse` re-raises it with the path in front of the message.
4. **Write.** [`ManifestFile.to_json`](file/manifest/manifest.py) renders the manifest with sorted keys and its entries
   sorted by path, as two-space indented JSON with `\n` line endings. [`ManifestFile.save`](file/manifest/manifest.py)
   writes it as UTF-8 without a byte order mark, and only when the bytes change. It returns whether it wrote the file. A
   failure raises `SEManifestFileUnwritable`.

The manifest also records who owns each file, `ManifestOwner`: `engine`, the default, or `team` for a file the team
wrote and the engine never rewrites ([REQ-T07-10](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)).
`ManifestFile.to_json` writes an engine entry without its `owner` key, the value a missing key reads as, so a manifest
with no team-owned entry keeps the bytes it had before the owner existed: an old manifest, which has no `owner` key, is
written byte-identical by the new engine.

### 🙈 Listing local files in `.gitignore`

[`GitIgnoreFile`](file/ignore/ignore.py) keeps the project's local files out of the commits, and never edits a line the
team wrote.

- `lists(root, entry)` tells whether `<root>/.gitignore` has a line that, once stripped, is the entry or the entry
  anchored with a leading `/`. A missing file lists nothing. It writes nothing.
- `ensure(root, entries)` finds the entries that are not listed, each once, in the order given. When none is missing it
  returns `False` and does not touch the file. Otherwise it adds a line feed if the file does not end with one, appends
  the missing entries one per line, writes the file through `TextFile` and returns `True`. An unreadable file raises
  `SETextFileUnreadable`, and a file that cannot be written `SETextFileUnwritable`.

### 🧩 Checking several packs

[`PackClaim.generate`](generation/claim/claim.py) checks a batch of several language packs, then hands it to
`Generation`. The check runs in this order, and the first refusal stops it:

1. **Folders.** `_check_owners` refuses a pack listed twice and two packs whose folders overlap, with exit code `2`.
   A folder belongs to one pack, and a folder inside another counts as an overlap.
2. **Clashes.** `_check_clashes` refuses two files whose paths are equal once case-folded, with exit code `2`. The
   message names both packs and both paths, because on some systems the two are one file.
3. **Folders of each file.** `_check_folders` refuses a pack's file outside the folders the pack owns, with exit code `1`.

The checked batch is sorted by path and goes to the unchanged `Generation`, so one `manifest.json` lists each file once,
with its pack in `tool`. A project with a single pack has no folder to share, so its batch passes the same way it did
before. Nothing is written when a check fails.

### 🧱 Generating a batch

[`Generation.generate`](generation/generation.py) writes one batch of files, given as pairs of a managed file and its
bytes, then the manifest that lists them:

1. **Read the manifest.** `Generation.generate` reads the manifest of the scope, `None` before the first generation.
2. **Entries.** `_entry` builds the manifest entry of each file, with the digest of its bytes from `TextFile.digest`.
3. **Validate first.** `_manifest` builds the `Manifest` of the batch, with `_merge`, which keeps the entries of the
   current manifest that the batch does not replace, so that the files of other templates stay listed. An invalid file
   or manifest is refused here, before any file is written.
4. **Scan.** `SafetyScan.review` reads the hooks and skills of the batch (see [Scanning skills and hooks](#️-scanning-skills-and-hooks)).
   A file the person leaves out is dropped from the batch and from the manifest, which is built again. With no terminal
   to ask, the scan warns and keeps the batch.
5. **Write the files.** `_write_all` writes the files in path order. It creates the missing folders and records each
   file and folder it created, and it does not rewrite a file whose bytes are already the same. A missing folder is
   created with its parents, so a first global install writes `~/.claude` at once. A failure raises
   `SEGenerationFileUnwritable`.
6. **Recover.** On a failure, `_recover` removes the files and folders the generation created, then saves a manifest
   that lists only the files really written, so that it matches the disk.
7. **Save the manifest.** When every file is written, `ManifestFile.save` writes the manifest, and nothing when its
   bytes are already the same.

Nothing outside the batch is read, rewritten or removed, apart from the manifest file itself. No file content is ever
logged, only paths and counts.

**A team-owned path is never written.** Before the scan, `Generation` leaves out of the batch every file whose path the
current manifest lists as team-owned (`_engine_batch`): the file is skipped with a warning, never refused, and its
entry is kept as it is. A team-owned entry of the manifest is therefore carried over unchanged, whatever the batch holds
at its path
([REQ-T07-10](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)).

### 🧷 Merging the overrides

```mermaid
flowchart TD
    merge[OverrideFolder.merge_all: rendered texts by path] --> each{each target, sorted}
    each --> read[OverrideFolder.read: the override of the target]
    read -->|path escapes the folder| escape[SEOverrideInvalid: skipped]
    read -->|not UTF-8| bytes[SEOverrideInvalid: skipped]
    read -->|no override| plain[the rendered text, unchanged]
    read --> format[OverrideFolder.target_format: by suffix]
    format --> mode{mode}
    mode -->|replace, or no header| replace[merge_override: the override replaces the text]
    mode -->|extend header| extend[merge_override: append, or merge by key]
    replace --> report[OverrideReport: merged, applied, skipped, orphans]
    extend --> report
    plain --> report
    escape --> report
    bytes --> report
```

1. **Locate.** [`OverrideFolder._locate`](override/override.py) joins the target path to the overrides folder,
   at the same relative path as the target. It reads a backslash as a slash, and refuses an absolute path, a `..`
   segment or any path that leaves the folder with `SEOverrideInvalid`.
2. **Read.** [`OverrideFolder.read`](override/override.py) returns `None` when no override exists for the
   target. Otherwise it reads the raw bytes and decodes them as strict UTF-8, without going through `TextFile`, so
   that the override keeps its own line ends until the merge. A file that is not UTF-8, or that cannot be read, raises
   `SEOverrideInvalid` with the target's path and the problem. The merge then turns CRLF and CR line ends into LF, and
   removes a leading byte-order mark before it looks for the header.
3. **Choose the format.** [`OverrideFolder.target_format`](override/override.py) reads the suffix of the
   target: `.json` is merged as JSON, `.yaml` and `.yml` as YAML, `.toml` as TOML, and any other path as text.
4. **Replace or extend.** The default mode is **replace**: the override's text is written in place of the generated
   text. An override starts with the header `hscaffold-override: extend`, written in the comment form of its type,
   and then:
   - for a text, the override's text is appended after the generated text;
   - for JSON, YAML or TOML, both documents must be mappings at the top. They are merged key by key: two mappings are
     merged in turn, two lists are joined with the override's items after the generated ones, and any other value of
     the override wins. JSON is written with two-space indent, its non-ASCII characters kept, and a final line feed.
     YAML is written with `safe_dump`, keeping the key order. A document that does not parse, or is not a mapping,
     raises `SEOverrideInvalid`.
   A text is joined with a line feed added first when the generated text does not end with one.
   A **replace** override of a `.json`, `.yaml`, `.yml` or `.toml` target is parsed too, so that a replacement that is not valid
   JSON or YAML is refused with `SEOverrideInvalid` and its file skipped. Its text is then written unchanged.
   `OverrideFolder.header(path)` gives the extend header line of a target's type, and
   `OverrideFolder.three_way_header(path)` the three-way header line, each with no line end.
   The comment form is a [`CommentStyle`](../../model/core/file/enums.py): `<!-- -->` (markup), `//` (slash) or `#` (hash).
The general styles, one per file ending of no language, are the `comment-styles` section of [`app.yaml`](../../conf/app.yaml).
   **Each language pack declares the one of its own file types** in its description, so a new language needs no change
   here: the Python pack declares `.py` and `.toml`, the TypeScript pack `.ts`, `.js`, `.vue` and the others.
   `OverrideFolder` knows only the general formats (Markdown, HTML, XML, JSON, YAML and text), and reads a type that
   nothing declares as `#`.
5. **List.** [`OverrideFolder.targets`](override/override.py) lists the target of every file of the overrides folder,
   as paths relative to the folder with `/` separators, sorted, and an empty list when the folder does not exist.
   [`OverrideFolder.orphans`](override/override.py) keeps those the generation does not render, and deletes nothing.
6. **Report.** [`OverrideFolder.merge_all`](override/override.py) collects the text of each target in
   `OverrideReport.merged`, the paths merged in `applied`, the skipped files in `skipped` with their problem, and the
   override paths that no target matches in `orphans`. A skipped target is absent from `merged`, so its render is not
   written for that generation, and the report names it with its problem.

The same inputs give the same bytes, and the merge never reads the disk outside the overrides folder.

### 🚫 Refusing an override of a team-owned file

`OverrideFolder` is given the team-owned paths of the scope, `team_owned`, none by default. An override whose target is
one of them is refused, because the team edits its own file directly and an override would hide that edit.

1. **Read.** [`OverrideFolder.read`](override/override.py) raises `SEOverrideInvalid` for such a target, after logging
   the refusal at `ERROR`, and the message says what to do: `TEAM_OWNED_ACTION` moves the change into the file and
   removes the override.
2. **List.** [`OverrideFolder.refused`](override/override.py) lists the targets of the overrides that are team-owned,
   sorted. It deletes nothing, so the person decides what to remove.
3. **Orphans.** [`OverrideFolder.orphans`](override/override.py) never lists a team-owned target as an orphan, since
   the team's file is not a render the generation lost.

The rule is the one of [D61](../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md),
and the layout of the overrides folder is in [I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).

### 🔀 Merging an overridden file three ways

An override that starts with the three-way header is the team's whole file, and it is merged against the engine's
previous render, the base, when the engine's template changed too. The merge is a pure function of four texts: it reads
and writes no file.

```mermaid
flowchart TD
    header{first line is the three-way header?} -->|no| replace[OverrideFolder: replace, as before]
    header -->|yes| base[MergeBaseFolder.read: the base of the target]
    base -->|no base| replace
    base --> merge[ThreeWayMerge.merge: base, team and engine, line by line]
    merge --> regions{each region of change}
    regions -->|only one side changed| kept[the changed side's lines are kept]
    regions -->|both sides changed, the same| kept
    regions -->|both sides changed, differently| overlap[overlap: both versions listed]
    overlap --> choice{the person's choice}
    choice -->|team| team[the team's lines]
    choice -->|engine| engine[the engine's lines]
    kept --> resolved[ThreeWayMerge.resolve: the text to write]
    team --> resolved
    engine --> resolved
```

1. **Read the base.** [`MergeBaseFolder.read`](override/merge/folder.py) returns the engine's previous render of
   the target, kept in `.hscaffold/bases/<path>` (the path of the target, relative to the scope root, with `/`). It
   returns `None` when no base exists, and refuses a path that is absolute, holds a `..` segment or resolves outside the
   bases folder with `SEMergeBaseUnreadable`. A base that is not UTF-8 is refused the same way. The base's byte order
   mark is removed on read. [`MergeBaseFolder.save`](override/merge/folder.py) writes a base and never touches the
   overrides folder. It is called only by [`Upgrade.save_missing_bases`](../../module/lifecycle/upgrade/upgrade.py),
   once, when a three-way override has no base, at a confirmed upgrade write. An existing base is never rewritten.
2. **Read the override.** The override is recognised by its first line, the three-way header of its type:
   `<!-- hscaffold-override: three-way -->` in Markdown, for example, or `# hscaffold-override: three-way` in YAML, with
   the comment form described above. The header is recognised in
   [`OverrideFolder.parse`](override/override.py), which keeps the rest of the file as the team's text. `OverrideFolder.three_way_header(path)` gives the exact line it looks for, and `merge_override` treats a three-way override as a replace one when it is not merged three ways. A file without
   the header is a replace or extend override, as before.
3. **Merge line by line.** [`ThreeWayMerge.merge`](override/merge/merge.py) normalises the line ends of the three
   texts, compares the base with each side, and groups the regions that overlap or touch. A region changed by one side
   only keeps that side's change. A region changed by both sides the same way is kept once. A region changed by both
   sides differently is an **overlap**, a hunk of kind `OVERLAP` that holds the team's lines and the engine's lines side
   by side.
4. **Never resolve an overlap silently.** An overlap is listed in the merge, and it is never hidden by the code.
   [`ThreeWayMerge.resolve`](override/merge/merge.py) applies the choice that the person gave for each overlap, in
   order, and rejects more choices than overlaps with `SEMergeChoicesInvalid`. When no choice is given, the team's lines
   stay in place and the overlap remains in the merge report, so that it is shown to the person and never lost.
5. **List what a declined merge loses.** [`ThreeWayMerge.unmerged`](override/merge/merge.py) returns the hunks the engine
   changed, which the team's text does not hold, so that the preview can show them when the person declines the merge.
   `resolve` returns the team's text unchanged when the merge has no hunk at all.
6. **Write nothing on the override.** The override file is never rewritten by the merge: the merged text is what is
   written for the managed file, and the override keeps its content and its header for the next generation.

> [!IMPORTANT]
> `hscaffold upgrade` runs the three-way merge through [`Upgrade`](../../module/lifecycle/upgrade/upgrade.py).
> The generation is not merged: [`OverrideFolder`](override/override.py), in `Generation` and init, still writes a
> three-way override as a replace, as before.

### 🩺 Checking for drift

```mermaid
flowchart TD
    check[DriftCheck.check] --> sort[each path of the manifest, sorted]
    sort --> exists{file exists}
    exists -->|no| missing[DriftState.MISSING]
    exists --> hash[TextFile.digest_of: normalised, in chunks]
    hash -->|OSError| unreadable[DriftState.UNREADABLE]
    hash --> same{same hash as the manifest}
    same -->|no| drifted[DriftState.DRIFTED]
    same -->|yes| clean[no finding]
    missing --> report[DriftReport]
    unreadable --> report
    drifted --> report
    clean --> report
    report --> printer[DriftCheck.display]
```

[`DriftCheck.check`](drift/drift.py) visits the paths of the manifest in sorted order. Each one is looked up under
the scope's root and hashed by `TextFile.digest_of`, with the same normalisation as when the manifest was written. A path that
is absent, or that vanishes before it is read, is `missing`; a file that cannot be read is `unreadable`, with the system's reason in brackets, and a file whose digest differs is `drifted`. The
findings are gathered into a `DriftReport`, which is the only result: nothing is written and nothing is logged about the
content of a file. `DriftCheck` is also a `TerminalView[DriftReport]` of the terminal kit, which
then prints `No drift.` for a clean report, or each finding with its reason and fix, in `display(report)`. The exit code is the report's `exit_code`, `0` when clean and `1`
otherwise.

### 🔑 Writing and checking key-managed files

[`KeyManagedFile`](file/key/key.py) is the one entry point to the files managed key by key. It reads the list of those
files from `app.yaml`, once, and picks the handler of each path by its suffix: [`SettingsFile`](file/settings/settings.py)
for a JSON file, [`TomlSettingsFile`](file/toml/toml.py) for a TOML file.

```mermaid
flowchart LR
    GEN[Generation.generate] --> PART[KeyManagedFile.part: the harness's part of a render]
    PART --> KEYS[KeyManagedFile.keys: one managed key per dotted path, with its hash]
    KEYS --> DIG[KeyManagedFile.digest: the entry's digest]
    GEN --> WRITE[KeyManagedFile.write: merge into the team's file]
    WRITE --> JSON[SettingsFile.upgrade]
    WRITE --> TOML[TomlSettingsFile.upgrade]
    DRIFT[DriftCheck] --> KDRIFT[KeyManagedFile.drift: key by key, nothing written]
    UNINST[Uninstall] --> KREM[KeyManagedFile.uninstall: remove the keys still holding the value]
    GEN --> MCP[McpServerCheck.review: each server before its file is written]
    MCP --> ANS[McpAnswerFile: the recorded answers]
```

1. **Split the render.** `Generation` gives each key-managed file of a batch to `KeyManagedFile.part`, which reads the
   harness's part of the render: only the keys the harness writes, not the whole file.
2. **List the keys.** `KeyManagedFile.keys` lists each managed key with the hash of its value, and `KeyManagedFile.digest`
   computes the digest that the manifest entry of the part holds.
3. **Write key by key.** `KeyManagedFile.write` merges the part into the team's file. The team's keys keep their values
   and their order, and a second write that changes no key writes nothing.
4. **Check the MCP servers.** Before a file that holds MCP servers is written, `McpServerCheck.review` shows every server
   of the batch, asks about its findings and confirms the write. `McpServerCheck.review_team` checks the team's own
   servers found on disk, and never writes their files.
5. **Report drift and uninstall.** `KeyManagedFile.drift` compares each managed key with the manifest, without writing,
   and `KeyManagedFile.uninstall` removes only the managed keys that still hold the value the harness wrote.

#### The manifest keys

A `ManifestEntry` of a key-managed file has a `keys` list. Each item is a `ManagedKey`: the dotted path of a key and the
hash of its value. An entry managed whole has `keys` None, which is left out when the manifest is written (`exclude_none`),
so a manifest without any key-managed file keeps the bytes it had before the field existed. An empty `keys` list is
written and means key-managed: a file whose harness part holds no key yet shows no switch on its upgrade. The entry's `hash` is the
digest of the part, not of the whole file, so the team's keys never make a managed file drift.

#### Key-by-key drift

`KeyManagedFile.drift` reports each managed key that is missing from the file or holds another value than the manifest
records, with its dotted path. It never reports the team's own keys, and it creates, changes and deletes nothing. A key
the team changed on purpose is reported as drift, and the fix is to move the change to the overrides folder.

### 🔑 Upgrading a settings file key by key

```mermaid
flowchart TD
    upgrade[SettingsFile.upgrade: the harness's part] --> load[_load: read and parse, empty when absent]
    load -->|unreadable| unreadable[SESettingsFileUnreadable]
    load -->|not a JSON object| unparsable[SESettingsFileUnparsable]
    load --> merge[merge: team's keys first]
    merge --> text[to_text: two-space JSON and a line feed]
    text --> same{same text as the file}
    same -->|yes| untouched[return False, nothing written]
    same -->|no| store[_store: TextFile.write]
    store -->|cannot write| unwritable[SESettingsFileUnwritable]
    store --> written[return True]
```

```mermaid
flowchart LR
    check[SettingsFile.key_report] --> exists{file exists}
    exists -->|no| missing[DriftState.MISSING]
    exists --> read[read: parse the file]
    read -->|refused| unreadable[DriftState.UNREADABLE, with the cause]
    read --> diff[differences: dotted key names]
    diff --> drifted[one DRIFTED finding per key]
    tree[ToolFolder.unmanaged: each folder walked] --> test{managed or an exception}
    test -->|no| finding[DRIFTED: neither managed nor an exception]
    test -->|yes| skip[no finding]
```

1. **Read.** [`SettingsFile._load`](file/settings/settings.py) returns an empty object when the file is absent. Otherwise it
   reads the text through `TextFile`, parses it as JSON and requires a top-level object. A file that cannot be read, is
   not JSON or is not an object raises `SESettingsFileUnreadable` or `SESettingsFileUnparsable`.
2. **Merge.** [`SettingsFile._merge`](file/settings/settings.py), a private step of `upgrade`, merges the harness's part into the team's keys
   without changing either argument. A mapping in both is merged key by key, a list in both gets the harness's items it
   lacks appended, and any other value of the harness replaces the team's.
3. **Compare.** [`SettingsFile.upgrade`](file/settings/settings.py) renders the merged object with two-space indentation
   and a final line feed, then compares it with the text it read. An identical text returns `False` and writes nothing,
   so a second upgrade changes no byte.
4. **Write.** A different text is stored through `TextFile`, which normalises it. A failure raises
   `SESettingsFileUnwritable`.
5. **Uninstall.** [`SettingsFile.uninstall`](file/settings/settings.py) removes the harness's part with
   `SettingsFile._remove`, a private step, which keeps every team key and removes a list item only when the harness holds it. It deletes
   the file when nothing is left, and rewrites it otherwise.
6. **Digest.** [`SettingsFile.digest`](file/settings/settings.py) hashes the harness's part in canonical JSON, with sorted
   keys and no spaces, through `TextFile.digest`, so the manifest entry of a key-managed file is the same on every system.

### 🩺 Checking a settings file and a tool folder

1. **Key report.** [`SettingsFile.key_report`](file/settings/settings.py) returns a `MISSING` finding for an absent file,
   an `UNREADABLE` finding carrying the cause for a file that cannot be parsed, and otherwise one `DRIFTED` finding per
   dotted key that the file lacks or holds with another value. [`SettingsFile.differences`](file/settings/settings.py)
   names them, sorted; a list item is named with its canonical JSON. Nothing is written.
2. **Unmanaged files.** [`ToolFolder.unmanaged`](drift/folder/folder.py) walks each of the tool's folders without
   following symbolic links. Any regular file that is neither in the manifest nor covered by an exception is listed. An
   exception ending with `/` covers a whole folder, any other covers one file.
3. **Report.** [`ToolFolder.report`](drift/folder/folder.py) gives each of those files a `DRIFTED` finding with the
   detail "neither managed nor an exception". A folder that cannot be listed is logged at `WARNING` and skipped.
4. **Ways out.** [`ToolFolder.fix`](drift/folder/folder.py) names the two ways out of such a file, in `WAYS_OUT`: mark
   it team-owned with `hscaffold own add <path>`, or move it into `.hscaffold/overrides/` when it changes a managed
   file. Its callers are `Doctor` (`module/lifecycle/doctor`), which reports these files, and `OwnedFileSearch.find`
   (`module/adoption/install/team`), which finds the team's files at install.

### 🤝 Reviewing the team's files

```mermaid
flowchart TD
    review[OwnedFileReview.review] --> changed[changed: each team-owned file whose digest differs from its hash]
    changed --> questions[SafetyScan.questions: the findings of the file]
    questions -->|none| record[record the new hash]
    questions -->|some| terminal{a terminal answers}
    terminal -->|yes| record
    terminal -->|no| keep[keep the old hash]
    terminal -->|no one to answer| warn[warn, keep the old hash]
    record --> save[the manifest to save]
    keep --> save
    warn --> save
```

[`OwnedFileReview.changed`](drift/owned/owned.py) lists the team-owned entries of the manifest, sorted by path, whose
file's digest differs from the hash recorded for it. A file that cannot be read is skipped with a warning and keeps its
hash. [`OwnedFileReview.findings`](drift/owned/owned.py) scans the changed files with `SafetyScan`, for commands, network
access and secrets, and [`OwnedFileReview.review`](drift/owned/owned.py) asks about each file that has findings, with a
confirmation that defaults to No. A new hash is recorded only when the person answers yes, or when there is no finding,
and it is the hash of the bytes that were scanned, so that a later edit is reviewed again. Without anyone to answer, the
old hash is kept and each finding is printed as a warning.
[`OwnedFileReview.record`](drift/owned/owned.py) records the hash of the files now on disk for the paths it is given,
without a question.

The review writes no file: it returns the manifest to save, and the caller saves it. No file content is logged
(NFR-SEC-02), only paths and counts. The scan is the one of
[Scanning skills and hooks](#️-scanning-skills-and-hooks), and the rule that a changed team file is asked about is in
[REQ-T07-10](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md).

### 🛡️ Scanning skills and hooks

```mermaid
flowchart TD
    generate[Generation.generate: batch of files] --> validate[_manifest: validate the batch]
    validate --> review[SafetyScan.review: before the write]
    review --> scan[SafetyScan.scan_batch: hooks and skills]
    scan -->|no finding| write[_write_all: the batch]
    scan -->|findings| questions[SafetyScan.questions]
    questions --> terminal{a terminal?}
    terminal -->|no| warning[SafetyScan.display_warning: one warning line]
    warning --> write
    terminal -->|yes| display[SafetyScan.display]
    display --> choice[ChoicePrompt: keep or leave out]
    choice --> confirm[ConfirmPrompt: confirm the files left out]
    confirm --> write
```

[`SafetyScan`](generation/scan/scan.py) reads each skill and hook of a batch line by line, against the patterns that
`read_patterns` gives. Its catalogue is the `scan-patterns` section of [`app.yaml`](../../conf/app.yaml),
and each pattern has one of three kinds: `command` (a shell command that removes, elevates, evaluates or changes
permissions), `network` (a request to another machine) or `secret` (what looks like a private key or a token).

`SafetyScan.review` turns each finding into a question. Without a terminal, it
prints each one as a warning and the batch is written unchanged. In a terminal, the question is asked and the person
chooses which files to leave out, and a confirmation that defaults to No makes the choice final. A typed answer is
never logged or kept.

### 🧭 Rendering an adapter file

[`AdapterFileRender`](render/render.py) gives the text of one file of an AI tool adapter (REQ-T05-15, I-T07-01). The
order is fixed, and an upgrade and an init call it the same way, so they write the same bytes:

```mermaid
flowchart TD
    render[AdapterFileRender.render: one file of an adapter] --> agent{an agent of the neutral pack?}
    agent -->|yes| neutral[NeutralOverride.agent: the neutral override of the instructions]
    neutral --> shape[adapter.render_agent: the tool's shaping]
    agent -->|no| template[TemplateRenderer.render: the file's template]
    template --> skill{a skill?}
    skill -->|yes| neutralskill[NeutralOverride.skill: the neutral override of the skill]
    skill -->|no| plain[text unchanged]
    shape --> finish[adapter.finish_file: the tool's shaping of the file]
    neutralskill --> finish
    plain --> finish
    finish --> text[text of the file]
    text --> tool[ScopeRender: the per-tool override merged last]
```

1. **Read the agent pack.** [`AgentPackResolver.resolve()`](agent/agent.py) reads the shipped pack of
   [`conf/app.yaml`](../../conf/README.md), then replaces each kind by the one of each pinned pack, once per run.
2. **Apply the neutral override.** [`NeutralOverride`](override/neutral/neutral.py) merges the override of an agent,
   `agent/<kind>.md`, or of a skill, `skill/<name>/SKILL.md`, from `.hscaffold/overrides/` into its text. It keeps the
   paths it applied, and logs only paths, never a content.
3. **Shape the text for the tool.** The adapter renders the agent with `render_agent` and finishes every file with
   `finish_file`, so each AI coding tool gets its own form of the same neutral text.
4. **Merge the per-tool override.** The override of a file for one tool is merged last, by
   [`OverrideFolder`](override/override.py), in the scope renderer of the upgrade and the init.

The order is the one of [UC-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md): the neutral override comes first, then the tool's shaping, then the
override of the person for the tool. The upgrade preview lists each rendered file that changes before anything is
written, as [BR-F3-07](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) requires, and the upgrade is [UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). The layout of the overrides is
[I-T07-01](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md), and the agent pack is [REQ-T05-15](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md).

### 🚦 Errors

The refusals of the folder come in eight families, all derived from `SEError`, so the command line ends with exit code
`1`:

- [`SESettingsFileError`](exception/settings_file_errors.py) covers a settings file: `SESettingsFileUnparsable` (not
  JSON, or not a JSON object), `SESettingsFileUnreadable` and `SESettingsFileUnwritable` (which also covers a removal).
  `SettingsFile.key_report` does not raise them: it reports them as an `UNREADABLE` finding. `SettingsFile` has no public
  method that gives the settings as a dictionary: `upgrade`, `uninstall`, `digest`, `differences` and `key_report` take
  the harness's part and return a boolean, a text, a list of names or a `DriftReport`.

- [`SEOverrideError`](override/exception/override_errors.py) covers the overrides: `SEOverrideInvalid`, which names the
  file and the problem of one override whose render is skipped.

- [`SETemplateError`](exception/template_errors.py) covers the templates: `SETemplateNotFound`,
  `SETemplateVariableMissing` and `SETemplateVariableInvalid`.
- [`SETextFileError`](../../core/file/text/exception/text_file_errors.py) covers the text files: `SETextFileUnreadable`,
  `SETextFileUnwritable` and `SETextFileLeftoverStuck`.
- [`SEManifestFileError`](exception/manifest_file_errors.py) covers `manifest.json`: `SEManifestFileMissing`,
  `SEManifestFileUnreadable`, `SEManifestFileUnparsable` and `SEManifestFileUnwritable`.
- [`SEGenerationError`](exception/generation_errors.py) covers a batch: `SEGenerationFileUnwritable`, and the three
  refusals of several packs: `SEGenerationPackFolderClash` and `SEGenerationPackClash`, both exit code `2` (usage), and
  `SEGenerationPackOutsideFolders`, exit code `1`.

- [`SEMergeError`](override/merge/exception/merge_errors.py) covers the three-way merge: `SEMergeBaseUnreadable` (a base
  that leaves its folder, cannot be read or is not UTF-8), `SEMergeBaseUnwritable` (a base that leaves its folder or
  cannot be written) and `SEMergeChoicesInvalid` (more choices than overlaps).

- [`SEScanPatternFileError`](generation/scan/exception/scan_pattern_file_errors.py) covers the scan catalogue:
  `SEScanPatternFileUnparsable` (not a valid catalogue) and `SEScanPatternFileUnreadable` (missing, a folder, unreadable
  or not UTF-8).

### Company override folder

`CompanyOverrideFolder` reads the `overrides/` folder of the company repository and merges it over the rendered
managed files, after the engine's own layer and before the project's (D61, [`REQ-T01-13`](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)). Each merge returns the layers it
applied, as `OverrideLayer` values, in the `layers` of the override report and of the manifest. The class only reads:
it never writes, moves or deletes a file.

```mermaid
flowchart LR
    R[Rendered file] --> E[Engine layer]
    E --> C[Company overrides]
    C --> P[Project overrides]
    P --> F[Managed file]
```

### Rendering the pinned packs

`PinnedPacks` ([`pack/pack.py`](pack/pack.py)) reads the skills, hooks and MCP servers of the packs a project pins
([REQ-T01-12](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md),
[D61](../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
It runs no Git and no network: it reads the store of the scope, once. Three renders then write each kind into the
files of each AI tool:

| Render | Kind | Written into | Refused |
| --- | --- | --- | --- |
| [`PackSkillRender`](pack/skill/skill.py) | `skill` | The skills folder that each tool declares for the scope, one file per pinned skill | Nothing: a tool without the skills capability gets none |
| [`PackHookRender`](pack/hook/hook.py) | `hook` | The hook file of the tool, after the harness's own entries, so that no pack hook runs before a guard | A tool with no hook file, an event it lacks, a time-out it does not know, a matcher it cannot take |
| [`PackServerRender`](pack/server/server.py) | `mcp-server` | Each MCP file of the tool, with each pinned server set under its `servers` key, the other keys left as they are | Nothing |

1. **Skills.** `PackSkillRender.files` lists one file per pinned skill, for a tool and a scope. A tool without the
   skills capability, or a scope that does not list skills, gets no file.
2. **Hooks.** `PackHookRender.apply` appends the pack hooks to the hook file of the tool. `PackHookRender.lacks`
   lists those it cannot take, each with its reason, so that `AdapterFileRender.lacks` can report them.
3. **MCP servers.** `PackServerRender.paths` lists the files of the tool that hold servers at the scope, and
   `PackServerRender.apply` merges each server key by key, so that a server the person wrote by hand stays.

`AdapterFileRender` ([`render/render.py`](render/render.py)) renders one file of an adapter, the same way for an
upgrade and an init. Its `files` lists the files of an adapter at a scope, with those the pinned packs add, and its
`lacks` lists what the tool cannot take of them. The upgrade of [`module/lifecycle/`](../../module/lifecycle/README.md)
renders the pinned packs through the same renders.

```mermaid
flowchart LR
    pins["PinnedPacks: the pins of the scope"] --> skill["PackSkillRender: skills folder"]
    pins --> hook["PackHookRender: hook file, after the guards"]
    pins --> server["PackServerRender: MCP files, key by key"]
    skill --> files["AdapterFileRender.files"]
    hook --> files
    server --> files
    hook --> lacks["AdapterFileRender.lacks: what a tool cannot take"]
```

### Scanning a pack before it is written

`PackScan` ([`generation/scan/pack/pack.py`](generation/scan/pack/pack.py)) scans the skills and hooks of a pack for
commands, network access and secrets, and checks each MCP server. It shows every finding and asks about each one, and
nothing is written before the person answers ([REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
A skill's description is scanned together with its body (`_skill_text`), so that a finding in either is seen.
The install flow of [`module/lifecycle/`](../../module/lifecycle/README.md) calls `PackScan.review` before its
confirmation.

## 🕸️ Code graph

![graphify graph of managed](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, and each colour a community of code that works together.
Among the nodes it shows are `OverrideFolder`, `SafetyScan`, `SettingsFile`, `ManifestFile`, `TemplateRenderer`,
`Generation`, `DriftCheck`, `ThreeWayMerge`, `Manifest` and `ManagedFile`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/engine/managed
```

## 📁 Structure

```text
src/hscaffold/engine/managed/
├── .graphify/                               # The code graph of this folder, drawn by readmes.py
├── README.md                                # This page
├── __init__.py                              # Makes the package importable
├── agent/                                   # The agent pack of the project: the shipped one, replaced by the pinned packs
│   ├── __init__.py                          # Makes the package importable
│   └── agent.py                             # AgentPackResolver: resolve the agent pack once, with no Git and no network
├── drift/                                   # The drift check of the managed files, and the printing of its report
│   ├── __init__.py                          # Makes the package importable
│   ├── drift.py                             # DriftCheck: compare each managed file with its hash, and print the findings
│   ├── folder/                              # The files of an AI tool's folders that nothing manages
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── folder.py                        # ToolFolder: name each unmanaged file as a drift finding, and its two ways out
│   └── owned/                               # The review of the team-owned files that changed since their hash
│       ├── __init__.py                      # Makes the package importable
│       └── owned.py                         # OwnedFileReview: find, scan and ask about the changed team-owned files
├── exception/                               # The error families of the folder
│   ├── __init__.py                          # Re-exports the errors through a sorted __all__
│   ├── generation_errors.py                 # SEGenerationError and its four refusals
│   ├── manifest_file_errors.py              # SEManifestFileError and its four refusals
│   ├── settings_file_errors.py              # SESettingsFileError and its three refusals
│   └── template_errors.py                   # SETemplateError and its three refusals
├── file/
│   ├── ignore/                              # The local entries of the project's .gitignore
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── ignore.py                        # GitIgnoreFile: list an entry, append the missing ones
│   ├── manifest/                            # The reading and writing of manifest.json
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── manifest.py                      # ManifestFile: read, validate, render and save
│   ├── key/                                 # The key-managed files: their catalogue and the JSON or TOML handler by suffix
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── key.py                           # KeyManagedFile: list the managed keys, write, check drift and uninstall
│   ├── settings/                            # The settings file managed key by key
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── settings.py                      # SettingsFile: merge, upgrade, uninstall, digest and key report
│   ├── template/                            # The rendering of a template
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── template.py                      # TemplateRenderer: find, fill and write a template
│   └── toml/                                # The TOML settings file managed key by key
│       ├── __init__.py                      # Makes the package importable
│       └── toml.py                          # TomlSettingsFile: merge, remove and check a TOML file, its order kept
├── generation/                              # The writing of one batch and its manifest
│   ├── __init__.py                          # Makes the package importable
│   ├── generation.py                        # Generation: write a batch, recover, save the manifest
│   ├── claim/                               # The check of several language packs before a generation
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── claim.py                         # PackClaim: refuse shared folders, clashing paths and foreign files
│   └── scan/                                # The safety scan of skills and hooks before they are written
│       ├── __init__.py                      # Makes the package importable
│       ├── scan.py                          # SafetyScan: read the catalogue of app.yaml, scan each skill and hook, and ask about each finding
│       ├── exception/                       # The scan catalogue error family
│       │   ├── __init__.py                  # Re-exports the errors through a sorted __all__
│       │   └── scan_pattern_file_errors.py  # SEScanPatternFileError and its two refusals
│       └── mcp/                             # The check of the MCP servers before they are written
│           ├── __init__.py                  # Makes the package importable
│           ├── mcp.py                       # McpServerCheck: check each server entry, show its command and ask about each finding
│           ├── answer/                      # The answers the person gave to the MCP findings
│           │   ├── __init__.py              # Makes the package importable
│           │   └── answer.py                # McpAnswerFile: read and write .hscaffold/mcp-answers.json
│           └── exception/                   # The MCP server error family
│               ├── __init__.py              # Re-exports the errors through a sorted __all__
│               └── mcp_server_errors.py     # SEMcpServerError and its four refusals
├── render/                                  # The text of one file of an AI tool adapter, the same for an upgrade and an init
│   ├── __init__.py                          # Makes the package importable
│   └── render.py                            # AdapterFileRender: neutral override, then the tool's shaping of the text
├── layer/                                   # The layered packs: an extension applied on its base, and merged with a newer one
│   ├── __init__.py                          # Makes the package importable
│   ├── base.py                              # PackLayering: the layering written once for the workflow, agent and rule kinds
│   ├── agent/                               # The layering of agent packs
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── agent.py                         # AgentPackLayering: the definitions by kind, the read-only tools kept
│   ├── application/                         # The application of an extension's changes to its base
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── application.py                   # LayerApplication: apply each add, change, append, off, remove and replace
│   ├── chain/                               # The order of a chain of extensions
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── chain.py                         # PackChain: order a chain from its full base up, depth and loops checked
│   ├── exception/                           # The layered pack error family
│   │   ├── __init__.py                      # Re-exports the errors through a sorted __all__
│   │   └── pack_layer_errors.py             # SEPackLayerError and its refusals
│   ├── merge/                               # The three-way merge of a pack with a newer base
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── merge.py                         # ThreeWayPackMerge: merge with a newer base, report the overlaps, settle them
│   ├── rule/                                # The layering of rule packs
│   │   ├── __init__.py                      # Makes the package importable
│   │   └── rule.py                          # RulePackLayering: the rules by ID, added, replaced or turned off
│   └── workflow/                            # The layering of workflow packs
│       ├── __init__.py                      # Makes the package importable
│       └── workflow.py                      # WorkflowPackLayering: the steps by name, the controls of the person kept
└── override/                                # The overrides folder, read and merged, never written
    ├── __init__.py                          # Makes the package importable
    ├── override.py                          # OverrideFolder: read each override, and replace, extend or merge its target by key
    ├── neutral/                             # The overrides of the neutral source: agents and skills, merged before any tool
    │   ├── __init__.py                      # Makes the package importable
    │   └── neutral.py                       # NeutralOverride: merge each agent's and skill's override into its text
    ├── exception/                           # The override error family
    │   ├── __init__.py                      # Re-exports the errors through a sorted __all__
    │   └── override_errors.py               # SEOverrideError and SEOverrideInvalid
    └── merge/                               # The three-way merge of an overridden file, and its base
        │                                    # The base of each overridden file
        ├── __init__.py                      # Makes the package importable
        ├── folder.py                        # MergeBaseFolder: read and write .hscaffold/bases/, inside the folder only
        ├── merge.py                         # ThreeWayMerge: merge the team's, the engine's and the base texts line by line
        └── exception/                       # The three-way merge error family
            ├── __init__.py                  # Re-exports the errors through a sorted __all__
            └── merge_errors.py              # SEMergeError and its three refusals
```

## 🚀 Usage

```python
from pathlib import Path

from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.core.file.template.template import Template

renderer = TemplateRenderer(templates=[Template(id="...", path=Path("..."), version="...")])
renderer.write("...", config, Path("target-file.txt"))
```

The `config` argument is the validated `HarnessConfig` that [`config/`](../../core/config/README.md) loads from `harness.yaml`.
`Generation` takes the scope root, the scope and the engine version, and its `generate` method takes the batch of
managed files with their bytes.

## ✅ Testing

```bash
uv run pytest tests/engine/managed -n 2
```

The tests of the safety scan sit in `tests/engine/managed/generation/scan/`, with the scan's fixtures in `tests/engine/managed/generation/scan/`, and
the scan of a generation in `tests/engine/managed/generation/`. The tests of the settings, the `.gitignore` entries
and the tool folder sit beside the code they test, in
`tests/engine/managed/file/settings/`, `tests/engine/managed/file/settings/`, `tests/engine/managed/file/ignore/` and
`tests/engine/managed/drift/folder/`, with the error family in `tests/engine/managed/exception/test_settings_file_errors.py`.

## 📖 Related documentation

- [Models of the managed files](../../model/engine/managed/README.md), the `Template`, `RenderedFile`, `ManagedFile`, `Manifest`,
  `ManifestEntry`, `Override` and `OverrideReport` models the folder uses.
- [I-T07-01, the template and override layout](../../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).
- [Configuration of harness.yaml](../../core/config/README.md), the reader of the values the placeholders take.
- [T7 Templates and managed files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md), the capability this folder implements.
- [D15, managed files plus overrides](../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md).
- [D37, Pydantic models, layers and no class methods](../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
