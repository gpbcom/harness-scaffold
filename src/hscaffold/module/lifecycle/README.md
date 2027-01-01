<p align="center">
  <h1 align="center">♻️ <code>lifecycle/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <b>The lifecycle</b> of an installed harness: <b>upgrade</b> the engine and its managed files, <b>diagnose</b> the
  installation with <code>doctor</code>, and <b>uninstall</b> it from one scope, without ever touching a file it did not
  write. Every write is previewed first, and a file edited by hand is never overwritten silently, nor is a team's
  override lost in a three-way merge. The MCP and settings files are merged <b>key by key</b>, so a team's own servers
  and keys survive every command.
</p>

> [!NOTE]
> **Status:** the flows of the lifecycle exist and are covered by their tests, built by the ticket that fills this
> folder (`T1.10`), with the three-way merge at upgrade built by `T3.29`, and the approval package by `T3.30`, and the
> workflow flows of UC-F3-08 are in `workflow/`. The key-by-key merge of the MCP and settings files, and the checks of
> the team's MCP servers in `doctor`, are in the code; their requirements, REQ-T07-11 and REQ-T13-14, are still
> proposed, awaiting the owner's confirmation. The commands that call these flows are wired in the command layer. What
> comes next: the rest of the engine's roadmap, in the [roadmap](../../../../docs/specs/00-vision/roadmap/README.md).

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

`lifecycle/` is the module behind the three commands that keep an installation up to date: `upgrade`, `doctor` and
`uninstall`. It works per **scope**: the project scope (`.`, the project root) and the global scope (`~`, the person's
home folder). Each scope has its own manifest of the files the engine wrote, and each command reads the manifest before
it touches anything.

The `whoami` flow, [`whoami/`](whoami/), is the one flow with no scope. It tells who the user of the machine is in
the team, from the verified account of the Git host or from the id the person states, through
[`identity/`](identity/). It writes nothing but `team.me` in the personal settings.

The [`workflow/`](workflow/) package holds the flows of the workflow packs and of the model catalogues. `WorkflowUpdate` previews the newer versions of the pinned packs, installs them once the person approves, or rolls one back to its previous version. `CustomWorkflow` serves the team's own workflow pack, in `.hscaffold/workflows/`: `workflow new` writes an extension of a shipped pack there (a copy of the whole pack only with `--copy`), `workflow check` validates the resolved pack and `workflow explain` says what it extends and draws its steps. `WorkflowExtension` reads those team files, resolves each extension on its bases and merges it with a newer base. Its helpers are `PackDifference`, `PackSnapshot`, `WorkflowUpdatePreview`, `WorkflowExtension` and `WorkflowDiagram`. The agent packs of the team are read from `.hscaffold/agent-packs/` by the engine's agent layer, and the rule packs of `.hscaffold/rule-packs/` are not read yet. The models of an update are in [`model/module/lifecycle/workflow/`](../../model/module/lifecycle/workflow/).

The commands are thin: a command class in `src/hscaffold/command/` calls one of the flows of this module, and the
flows use the models of [`model/lifecycle/`](../../model/module/lifecycle/), the AI tool adapters of the lookup, the
managed-file helpers of `hscaffold/engine/managed/` and the terminal kit. The module writes its output only through the
terminal console, never with `print`.

The three flows, `Upgrade`, `Uninstall` and `Doctor`, share one base class, [`LifecycleFlow`](flow.py): it holds the roots of the scopes, the scope the
person chose, the console and the logger, the constants they all use (`harness.yaml`, `--yes`, the backup stamp, the two
scopes), and the steps they repeated: loading `harness.yaml` (refused with an `SELifecycleConfigRefused`), reading the
manifest of a scope (refused with an `SELifecycleManifestUnreadable`), and naming a new backup folder. Each flow keeps
its own public method, `upgrade()`, `uninstall()` or `doctor()`, which its command calls. `Upgrade` and `Uninstall` print
their changes through `UpgradePreview`, a `TerminalView` of the terminal kit, and `Doctor` prints its own report.

The **approval** package, [`approval/`](approval/), is what stands between a write and the disk. Every write of the
lifecycle goes through it, so that nothing is written without the person's approval ([D49](../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)). Its models, the
`RequiredChange` and the `RequiredChangeSet` of a rule or a pack, are in [`model/module/lifecycle/approval/`](../../model/module/lifecycle/approval/).

| Delivers | Specification |
| --- | --- |
| Upgrade the engine and its managed files, after a preview | [UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) |
| Merge an overridden managed file three ways, instead of overwriting it | [BR-F3-10](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), [REQ-T07-07](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md) |
| Diagnose an installation, and write nothing but `team.me` in the personal settings | [UC-F3-05](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) |
| Uninstall the harness from one scope | [UC-F3-06](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |
| Merge every MCP and settings file key by key, TOML included: the upgrade shows the switch, uninstall removes only the harness's keys | [REQ-T07-11](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md) (proposed), [UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-06](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md) |
| Report whether the Claude Code sandbox can run, and whether the person's own sessions use it, without writing their settings | [REQ-T13-15](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), [REQ-T13-04](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md), [S-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md) |
| Check the team's MCP servers in `doctor`, before they are written, and report the key-by-key drift | [REQ-T13-14](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md) (proposed), [UC-F3-05](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) |
| Show every change before it is written | [REQ-T07-06](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) |
| Write nothing without the person's approval | [BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [D49](../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) |
| Refuse the engine's own repository unless dogfooding is on | [BR-F3-09](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md) |
| Preview and write, as one change set, the files a rule or a pack calls for | [REQ-T07-08](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md), [REQ-T07-06](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) |
| Join a project already on the harness: the newcomer's credentials, then `doctor` and `whoami` | [UC-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), [FL-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md) |
| Tell who the user is from the verified account or the id they state, never from `git config` | [D44](../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) |
| Running a command again changes nothing the second time | [REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md) |
| Preview and install the newer versions of the workflow packs and model catalogues, or roll one back | [UC-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) |
| Keep the pin of each pack in the lock, and the previous version a rollback returns to | [E-F3-04](../../../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), [D43](../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) |
| Write nothing without the person's approval, for an update or a new workflow pack | [BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) |
| No workflow pack removes a control of the person | [BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) |
| A workflow pack names no provider, AI coding tool or model | [BR-F5-13](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) |

## 💼 Business logic

- **Nothing is written without a preview.** An upgrade lists what it will add, change, remove or leave alone, then asks
  (or waits for `--yes`). The preview is the screen of [S-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)
  and follows [BR-F3-07](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md).
  Nothing is written without the person's approval either ([BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
- **The engine never manages its own repository by accident.** `upgrade` and `uninstall` refuse the engine's own
  repository while `dogfooding` is off ([BR-F3-09](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)). The flag is read from the raw `harness.yaml`, and it stays
  off until P5 replaces the bootstrap harness.
- **A hand-edited file is never overwritten silently.** A managed file whose content no longer matches the manifest is
  reported as drifted. It is replaced only when the person confirms that file, and a copy of it is saved first in the
  backups folder. This is [BR-F3-03](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md).
- **An override that opts in is merged three ways.** An override that carries the `hscaffold-override: three-way`
  header is not replaced whole by the engine's render. The upgrade merges the two: the base the engine last wrote, the
  team's override and the engine's new render ([BR-F3-10](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md),
  [REQ-T07-07](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)).
  A change of the engine that does not touch the team's lines is kept. Where both sides changed the same lines, the
  person chooses, and the team's text is recommended. A replace or extend override still wins whole, as before.
- **When in doubt, the engine asks.** Where the engine cannot tell whether a change is safe to apply, it keeps today's
  behaviour and asks the person ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
  With `--yes`, the team's text is kept at every overlap, the file is named, and the upgrade exits with `1`. Without a
  terminal, nothing is written and the unmerged changes are listed.
- **The upgrade merges MCP and settings files key by key.** A file that the manifest lists with its keys (`.mcp.json`,
  `.codex/config.toml`, `.gemini/settings.json`, and the other key-managed files of the tools) is merged, not replaced:
  the harness's keys are written, and each team key keeps its value and its place. A file that was managed whole and is
  now key-managed is listed as switched in the preview, and changes no byte the harness did not write
  ([REQ-T07-11](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)).
  A team key that sets a harness key to another value is overwritten by the harness, and the drift check names that key.
- **Uninstall removes only what the manifest lists.** A file the engine did not write stays, even inside the scope. A
  file edited by hand is kept unless the person confirms its removal, and the overrides folder is kept unless asked
  for ([BR-F3-06](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)).
  A key-managed file loses only the harness's keys: the team's keys stay, and the file is deleted only when no other key
  remains. A harness key that the person changed by hand stays in the file, and its entry leaves the manifest.
- **Diagnosis writes nothing but the recorded MCP answers.** In a terminal, `doctor` records the person's answers about
  the team's MCP servers in `.hscaffold/mcp-answers.json`; the team's MCP files are only read. `doctor` reports every
  problem with the fix to apply, one line per finding, and its exit code tells a script whether the installation is healthy ([S-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)).
- **Every command can run again.** A second run on the same input does nothing twice
  ([REQ-T01-03](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- **A path that leaves the scope is refused.** A manifest entry that resolves outside the scope root stops the
  uninstall before anything is removed.
- **A pack update is previewed, and a refused pack never stops the others.** `plan()` offers the newest version the source lists for each pinned pack whose pin differs from it. A version whose signature does not fit, whose engine range is outside the installed engine, or which is not neutral, is listed as a refusal with its reason, as is an unsigned version of a signed pin. The preview shows the changes and the refusals together, and nothing is written for a refused pack.
- **An update is one write, or none.** `apply` takes a snapshot of the lock and of each pack folder, installs every change, and puts the snapshot back when an install fails, before the error goes on. The checkouts of the plan are discarded in every case.
- **A rollback names one pack.** `--rollback` takes back the previous version of the one pack named. A name pinned both as a workflow pack and as a catalogue is refused as ambiguous, and a pin with no previous version cannot be rolled back.
- **The team's pack comes first.** `CustomWorkflow` reads the file of `.hscaffold/workflows/` before a shipped pack of the same name. `new` writes an extension of a shipped pack once the person approves, a file that changes nothing until the team adds to it, and `new --copy` writes the whole pack instead. Neither overwrites a different file. A team file without `extends` is a full copy and runs unchanged. `check` refuses a pack that removes a control of the person ([BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)) or names a provider, an AI coding tool or a model ([BR-F5-13](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    cmd[Upgrade command] --> cfg[HarnessConfigFile]
    cfg --> render[ScopeRender.render]
    cfg --> raw[ScopeRender.render_raw]
    render --> diff[UpgradeDiff]
    raw --> merge[Upgrade.merges]
    merge --> offer{Already taken on disk?}
    offer -- yes, no overlap --> diff
    offer -- no, offered --> screen[UpgradePreview.display_merges: Merged three ways]
    diff --> keys[KeyManagedFile.part: harness keys merged, team keys kept]
    keys --> switch[UpgradePreview.display_key_switch: files switched to key by key]
    diff --> preview[UpgradePreview.display]
    preview --> screen
    switch --> screen
    screen --> ask{Confirmed?}
    ask -- no, or no terminal --> stop[Nothing written, unmerged changes listed]
    ask -- yes --> questions[Per file, then per overlap: team recommended]
    questions --> backup[BackupFolder]
    backup --> write[Write, remove and save the base]
    write --> manifest[(Manifest)]
```

The upgrade flow, in the order it runs:

1. **Read the configuration.** [`Upgrade`](upgrade/upgrade.py) loads `harness.yaml` through `HarnessConfigFile`, with
   `LifecycleFlow._load_config`. A missing or invalid file stops the flow with an `SELifecycleConfigRefused`. For the
   project scope, the flow first refuses the engine's own repository (`OwnRepositoryGuard.check`, see
   [the approval package](#the-approval-package)).
2. **Render the scope.** [`ScopeRender`](upgrade/render/render.py) renders every managed file of the scope from its
   templates, and merges the overrides of `.hscaffold/overrides/` on top with `render`. Each adapter file is rendered by
   [`AdapterFileRender`](../../engine/managed/render/render.py) in a fixed order: the neutral override of its agent or
   skill ([`NeutralOverride`](../../engine/managed/override/neutral/neutral.py)), then the tool's shaping, then the
   per-tool override merged on top. The preview of step 3 lists every rendered file that changes, as
   [BR-F3-07](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) requires ([UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [REQ-T05-15](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)). The header that opts a file in
   is read in the comment style that the chosen language packs declare for its type. `render_raw` renders the same
   files before any override is merged, and returns a `RawFile` for each one, its path, text, tool, template and kind,
   sorted by path: it is the new render that the
   three-way merge needs. The adapters come from [`AdapterLookup`](../../extension/adapter/lookup/lookup.py), which loads each AI tool adapter
   through the registry and refuses a class that is no adapter (`SELookupAdapterInvalidError`). A template is found where
   its adapter keeps it: through the adapter's own `templates()` when it has one, through the list of templates that the `adapter` section of
   `app.yaml` gives for its tool, or as the file of its folder named by the template id. The shipped files are in
   [`conf/templates/adapter/`](../../conf/templates/adapter/). Nothing is written by the render. At the
   project scope only, the rules of the project and of its chosen language packs are placed in the instruction file of
   each chosen tool before the overrides merge, through [`RuleRender`](../rule/render/render.py). The bytes match those
   that `init` writes, as [BR-F7-04](../../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
   and [REQ-T07-02](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
   require.
3. **Diff against the disk and the manifest.** [`UpgradeDiff`](upgrade/diff/diff.py) compares the render with the
   files on disk and with the manifest, and classifies each path (see the table below). It only reads.
4. **Merge the overrides three ways.** [`Upgrade.merges`](upgrade/upgrade.py) takes each overridden managed file, reads
   its base (the raw render saved by `Upgrade.save_missing_bases` at the first confirmed write, never rewritten
   after), and merges the team's override with the new raw render through `ThreeWayMerge`. Only an override whose mode
   is three-way is merged, and a plain override is never merged. A file whose base already equals the new render has
   nothing to merge, and a file edited by hand (`drifted`) is skipped. A merge that only applies the engine's change
   and has no overlap is taken without a question when its resolution is already on disk, and otherwise offered like
   any other merge. Every offered merge, overlap or not, is asked about in the confirmation (`MERGE_QUESTION`).
   A path that both a full adapter and the common layer (`agents-md`) would write stays the full adapter's: the lookup
   leaves it out of the common layer, as [REQ-T05-11](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md) says.
5. **Preview.** [`UpgradePreview`](upgrade/preview/preview.py), built with the name of the command, prints the header, the pending
   changes, the orphans and the drifted files through the terminal console, in `display(preview)`. A key-managed file
   is previewed as the text the write would leave on disk, its team keys kept, not as a whole-file replacement.
   `display_key_switch(switched)` then lists each file that was managed whole and is now merged key by key, so the
   person sees the switch before it happens. Then it prints the **Merged three ways** block, in `display_merges(offered)`: each engine change
   kept with the team's text, each overlap with both sides (the team's text first), and each engine change a declined
   merge leaves out.
6. **Confirm, per file, then per overlap.** Without `--yes`, the person is asked first about each drifted file, then
   about the merged files, one question per file, and then about each overlap of a file, with `team` recommended. The
   last question is whether to write the changes. `--yes` skips every question: the team's text is kept at each overlap,
   the file is named, and the exit code is `1`.
7. **Back up.** [`BackupFolder`](backup/backup.py) copies each hand-edited file, byte for byte, under
   `.hscaffold/backups/<UTC stamp>/` before it is replaced or removed. The backup is created only when there is
   something to copy.
8. **Write.** The added and changed files are written, the merged files are written with the resolved text, the removed
   files are deleted, the orphans are left alone, and the manifest is updated. The base of each three-way override that
   has none is recorded with the first confirmed write, never before. Each step logs paths and counts, never a file's
   content.

A declined write, and a run without a terminal, write nothing: the unmerged changes are listed by the **Merged three
ways** block (and by each declined merge), and the flow ends with a message that says so. A plain override, one that is
not three-way, is never merged and behaves as before: it is kept, and the engine's change to it is not applied.

### The kinds of change

`UpgradeDiff` gives each path one of the kinds of the `ChangeKind` enumeration. The same kinds are used by the preview,
by the uninstall and by the doctor's drift check.

| Kind | Reasons `UpgradeDiff` gives it | Written or removed |
| --- | --- | --- |
| `added` | `new managed file`: the render has a file that neither the manifest nor the disk holds | Written |
| `changed` | `template changed` or `override applied`: the manifest knows the file, the disk copy still has the manifest's hash and the render differs. Also `missing, written again`: the manifest knows it and the disk has lost it | Rewritten |
| `drifted` | `edited by hand, skipped`: the disk copy no longer has the manifest's hash, or cannot be read. Also `not a managed file, skipped`: the disk holds a file the manifest does not know at a path the render owns | Replaced only when the person confirms it, and only for the first reason: a file the manifest does not know is never offered for replacement |
| `orphan` | `no managed file`: an override of `.hscaffold/overrides/` that targets no managed file | Reported only, never deleted ([BR-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)) |
| `removed` | `no longer generated`: the manifest lists a file the render no longer produces, and the disk copy is gone or untouched. An edited one is `drifted` instead | Deleted, and its entry leaves the manifest |
| `kept` | `team-owned, kept`: the manifest lists the file as team-owned ([the team-owned files](#the-team-owned-files)) | Nothing: never written, removed, backed up or asked about |
| `unchanged` | The disk holds exactly the rendered bytes | Nothing |

The upgrade renders each instruction file in the same order as `init`, so that both write the same bytes. The commands
block of the project is placed first, then the rules ([`ScopeRender`](upgrade/render/render.py) calls
[`CommandRender`](../rule/render/command/command.py) before [`RuleRender`](../rule/render/render.py)),
and the person's overrides merge last. The preview therefore lists the changed instruction files with the commands the
project now names, and every override still applies, as [REQ-T13-13](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)
criterion 9 requires.

### How an upgrade treats the pipeline

The CI pipeline of a project is a managed file of the project scope. It is not rendered by the adapters' templates
alone: [`PipelineRender`](../setup/generation/pipeline/render.py) builds it from the Git host of `harness.yaml` and the
CI steps of the chosen language packs. [`ScopeRender`](upgrade/render/render.py) adds the pipeline to the render only
when the manifest already lists one, that is an entry whose kind is `ci` and whose tool is a Git host (`github`,
`gitlab`, `bitbucket` or `plain`). Nothing else decides it, so the upgrade never adds a pipeline to a project generated
without one (D47: it keeps today's behaviour when in doubt).

The listed pipeline then follows the same classes of change as every other managed file of [the kinds of change](#the-kinds-of-change):

- **Same host:** the pipeline is rendered again with the current templates. It is `changed` when the render differs
  from the disk, and `unchanged` when it does not.
- **Host changed:** the new host's pipeline is `added`, and the file of the old host is no longer generated, so it is
  `removed` and its manifest entry leaves the manifest. An old file edited by hand is `drifted` instead: it stays on
  disk until the person confirms its removal, and a copy of it is saved first in the backups folder.
- **Plain Git:** the plain host gives no pipeline file, so a pipeline listed for another host is removed under the same
  rule, and nothing is added in its place.

The issue forms of the Git host follow the pipeline: they are rendered under the same gate, from the same listed manifest,
so an upgrade refreshes them and never reports them as `removed`. A host change or a move to plain Git treats them as it
treats the pipeline.

A pipeline that is not listed is never rendered, so the upgrade leaves the folder as it is. A listed pipeline is a managed
file like any other ([D15](../../../../docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md)): a hand edit to it is a drifted file, which the drift check reports
([REQ-T07-04](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)), and the team's changes belong in an override instead.

### The uninstall flow

[`Uninstall`](uninstall/uninstall.py) runs for one scope only, named with `--scope`, and does this:

1. For the project scope, refuse the engine's own repository first (`OwnRepositoryGuard.check`, [BR-F3-09](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)). Then read the manifest of the scope (`LifecycleFlow._read_manifest`), and refuse a path that resolves
   outside the scope
   root (`_check_inside`).
2. Build the preview. Drifted files are listed apart from the untouched ones.
3. Ask about each drifted file (a file the drift check cannot read counts as drifted), then once about the untouched
   managed files. `--yes` answers the second and keeps the drifted files. A declined removal ends with `0`, and a run
   with no terminal and no `--yes` removes nothing and ends with `1`. A file the manifest lists but the disk lost is
   not removed again: its entry just leaves the manifest.
4. Back up the hand-edited files the person confirmed, delete the files that go, then remove the folders they leave empty, deepest first, never the root. A key-managed file of the manifest is not deleted as a whole: only its harness keys are removed, through `KeyManagedFile`, and the file is deleted only when no team key remains. A file that cannot be deleted is named, kept in the manifest and makes the exit code `1`.
5. Keep the overrides folder unless the person asks for it (`purge_overrides`). The manifest is deleted when nothing is left,
   or saved with the entries that were kept.

### The doctor

[`Doctor`](doctor/doctor.py) reads `harness.yaml`, the manifest of each scope, the adapters, the overrides folder and
the drift check, and returns a `Diagnostic` of checks. It writes nothing but `team.me`, in the Team section below. Its checks fall into the sections of
[S-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md): the project scope,
the global scope, the drift, the files that both scopes manage (the project file wins) and the Git host. An orphan override and a
hand-edited file are failures, a missing adapter on the machine is a warning.

The common layer, `agents-md`, is not searched for on the machine, since it has no program. Its line is OK and reads
`common layer, <n> managed files`. Each of its lacks is a WARN line, and its message names the file or the rule that
replaces what the tool lacks, as [REQ-T05-07](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
requires.

The same section warns of two things about the adapters' files, each a WARN line with the subject of its file or tool:

- **Long instruction and rule files.** [`InstructionLength`](doctor/length/length.py) counts the lines of each generated
  instruction and rule file of a scope, and warns when a file has more lines than its tool asks for. Its limit is the
  `INSTRUCTION_LINES_MAX` of the tool's rule layout, 200 lines for Claude Code. The line names the adapter of the tool
  (`claude-code`) and the file's count, so it reads for instance `230 lines, more than the 200 lines` of `claude-code`. The file is read, never written, and no content is logged. The check
  comes from [REQ-T13-13](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)
  criterion 5. A tool that asks for no line limit is not counted.
- **Guards that cannot fail closed.** When an adapter's guard hooks have no fail-closed form, the doctor warns: its WARN
  line carries the lack's message, and the replacement that the adapter gives stays in the returned `Lack`, as its
  `fail_closed_lack()` does. A tool that has such a form (`"onFailure":
  "block"` for Claude Code, `failClosed` for Cursor) gives no line. This is the criterion 1 of
  [REQ-T13-13](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md),
  and the lack itself is reported as [REQ-T05-07](../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
  requires.

The commands that a language pack lacks come from the same kind of check. Each lack of a pack's `commands` is a WARN
line, under the project scope, and its message names what replaces the command, as
[REQ-T02-06](../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)
requires. A lack is a warning that keeps the exit code, so the installation can still be healthy. A pack that takes no
`commands` at all, given some in `harness.yaml`, is a FAIL instead: its line names the pack and gives the fix to apply,
and the exit code is `FAILURE` (1).

The project scope also warns about each pinned pack that its pack index has now withdrawn, with the reason the index
gives. [`PackWithdrawalCheck`](doctor/withdrawal/withdrawal.py) reads the lock and each index of `packs.index`, and returns
one WARN line per withdrawn pin, under the project scope, with the fix to remove the pack or to replace it. When the lock
or an index cannot be read, it returns one WARN line instead, and the other checks go on. It changes nothing: the lock,
the store and `harness.yaml` are left as they are (REQ-T01-11). A project with no `packs.index`, or with no pin that
records an index, gets no line from it.

```mermaid
flowchart TD
    doctor[Doctor, project scope] --> withdrawal{packs.index lists an index?}
    withdrawal -- no --> none[No line]
    withdrawal -- yes --> pins{A pin records its index?}
    pins -- no --> none
    pins -- yes --> read[PackIndexFile.withdrawn over the pins]
    read -- a pin is withdrawn --> warn[WARN per pin: the reason, and the fix]
    read -- the lock or an index is unreadable --> unread[WARN: the withdrawn packs are not checked]
    warn --> keep[Exit code unchanged, nothing written]
    unread --> keep
```

The Git host section is the token-scope check of
[REQ-T08-05](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md).
`Doctor` reads the account and the scopes of the token through the adapter's `check_access()`, once, and compares them
with the scopes the adapter declares. For GitLab, the declared scope is `api`, as
[the GitLab adapter](../../extension/adapter/git/gitlab/README.md) and its
[technical page](../../../../docs/technical/adapters/gitlab.md) list. The lines are under the subject of the host
(`gitlab`): an OK line with the account when every needed scope is held, a WARN line naming the missing scopes, and an
INFO line for the scopes in excess. When the host does not give its scopes, the line is an INFO "not read", and the
doctor guesses nothing. A refused credential is a FAIL, and no token value is ever written.

The **Team** section, the sixth of the report that [S-F3-02](../../../../docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)
proposes with a team block, lists the people of `team.people` and the user of the machine, through the Git host
adapter only, awaited with no thread. [`TeamCheck`](doctor/team/team.py) builds it and writes nothing, except one thing: when the user is
resolved to a person and `team.me` is not yet set, `doctor` records that person's id there. Its lines mean:

- **People.** `ok` when the host knows the account of the person. `warn` when the host does not know it, or when it
  is an automation and not a person, with the line of `harness.yaml` to correct. `info` when the person has left the
  project, when the host cannot look the account up, or when the host already failed earlier in the run, so that the
  account is not checked.
- **Approvers.** `FAIL` for each approver role that no active person holds.
- **You.** `ok` with the id of the person the machine states, on a host with no accounts, or with the account and its
  person. `warn` when nobody is stated on such a host, with the command `hscaffold whoami --set <handle>`, when
  `team.me` names another person than the account, or when the personal settings cannot be read. `FAIL` when the
  verified account is in no active entry of `team.people`. `info` for an automation account, or when the account
  is not read.

The **Capture** section, the last of the report, is [`CaptureCheck`](doctor/capture/capture.py), a
[`DoctorSection`](doctor/section/section.py) that lists the installed capture drivers and what the chosen one cannot
capture. It reads the `capabilities()` of each driver through [`CaptureDriver`](../spec/capture/driver/driver.py) and
never initialises one. A driver that passes its contract is an `ok` line with its interface version, and a driver that
does not pass is a line that names what to install. The chosen driver is `gui.capture.driver`, `playwright` by default,
and each interface of the project that it cannot photograph is a `warn` line, or one line when the driver cannot say.

`diagnose()` and `doctor()` are coroutines, unlike the public methods of `Upgrade` and `Uninstall`: the check of each
adapter awaits its `check_available()`, which reads the tool's version through a `ToolVersionProbe`, an
`AsyncRunnable` of [`adapter/ai/version/`](../../extension/adapter/ai/version/probe.py). The `doctor` command runs them with
`asyncio.run`. The Git host is awaited directly: the Git host checks and the team checks of `doctor` await the host's coroutine methods, with no thread in between. The other adapters' synchronous methods are called from a coroutine through `asyncio.to_thread`, and their HTTP clients send through `HttpExchange`, with their retries in `AdapterCallGuard`.

`doctor()` then prints that diagnostic as the report, in `Doctor.display(diagnostic)`, section by section, with
the word `ok`, `warn`, `FAIL` or `info` before each line and the fix under every failure.

The drift lines of the `Project` section check the key-managed files key by key. A file the manifest lists with its keys
is never compared by its whole-file hash: each harness key that the person changed by hand is one `FAIL` line, naming the
key, so a team's own keys in the same file never fail the check. The MCP servers of those files are checked as well
([REQ-T13-14](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md),
proposed): each server the team wrote in a key-managed file gets a `WARN` line for each finding, naming the server and what
it runs, with the fix of its kind. The entries are never rewritten or removed, and the file is read, not written.

When the optional MCP library is not installed, the `Project` section gains one `info` line, with the subject `mcp`, the
detail that `hscaffold mcp serve` cannot run, and the fix `pip install 'harness-scaffold[mcp]'`. An `info` line is neither
a problem nor a warning, so the exit code of `doctor` does not change ([`mcp` module](../mcp/README.md)).

The **sandbox** lines of the `Project` section come from [`SandboxCheck`](doctor/sandbox/sandbox.py), a
[`DoctorSection`](doctor/section/section.py) that runs only when Claude Code is a tool of the project scope. It asks
the Claude Code sandbox of the [adapter](../../extension/adapter/ai/claude/sandbox/sandbox.py) whether it can run on this
machine. When it cannot, the line is `info`, and it says that writing runs go on under the allowed tools, the deny list
and the hooks, with the fix of installing bubblewrap and socat on Linux, or WSL2 on Windows. Under
`orchestrator.sandbox: required`, the same situation is a `FAIL` line instead, because the project refuses every writing
run without the sandbox ([REQ-T13-15](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)).
The report then gives one more `info` line on the person's own Claude Code sessions: the sandbox is on, or it is off with
the fix that names the section of the user manual that turns it on. That reading comes from the user and the local
settings files of the person, and [`SandboxCheck`](doctor/sandbox/sandbox.py) never writes them, as
[REQ-T13-04](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)
requires.

```mermaid
flowchart TD
    sandbox[SandboxCheck, project scope] --> tool{Claude Code is a project tool?}
    tool -- no --> none[No line]
    tool -- yes --> runs{The sandbox can run here?}
    runs -- no --> required{orchestrator.sandbox: required?}
    required -- yes --> fail[FAIL: writing runs refused]
    required -- no --> info[INFO: writing runs go on without it]
    runs -- yes --> own
    fail --> own{Sandbox on in the person's own sessions?}
    info --> own
    own -- yes --> on[INFO: on in your own sessions]
    own -- no --> off[INFO: off, with the manual's fix]
```

### The identity and the whoami flow

[`Identity`](identity/identity.py) tells who the user of the machine is in the team, and never reads `git config`.
On a Git host with accounts, the verified account of the credential decides: it is matched to the active person whose
`git-account` it is, and an automation account never matches. On a host with no accounts, which is plain Git, the
person states who they are, and the id is kept as `team.me` in the personal settings. `resolve()` is a coroutine that
awaits the host's verified account, and gives the account and the person; `self_stated()` tells the two cases apart.

[`Whoami`](whoami/whoami.py) is the flow behind `hscaffold whoami`, a coroutine run once with `asyncio.run`. Without an argument, it shows the person the
machine resolves to, and records it as `team.me` when none is recorded yet. When nobody is known, it asks once at a
terminal on a host with no accounts, and otherwise it stops and names the next step. With a handle, it checks that
the handle is an active person and, on a host with accounts, that the verified account is that person, then records
it. It never writes `harness.yaml`.

The newcomer's path, specified by [UC-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md)
(its items are still proposed), is:

1. install `hscaffold` and clone the repository;
2. `hscaffold credentials set <host>`, which stores the token in the keyring;
3. `hscaffold doctor`, which matches the account to a person, records `team.me` and shows the Team section;
4. on plain Git, with no host credential, `hscaffold whoami --set <handle>`, once, with an id of `team.people`.

### The approval package

The approval package has three classes, one per concern, and each sits in its own folder of [`approval/`](approval/):

```mermaid
flowchart TD
    apply[ChangeSetApproval.apply] --> guard{OwnRepositoryGuard.check}
    guard -- own repository, dogfooding off --> refuse[Refused with SELifecycleDogfoodingOff]
    guard -- may be managed --> preview[Preview of the change set]
    preview --> idle{Dry run or up to date?}
    idle -- yes --> shown[Nothing written]
    idle -- no --> ask{WriteApproval.confirm}
    ask -- approved, or assume yes --> write[Generation writes the pending files]
    ask -- declined --> declined[Nothing written, exit 0]
    ask -- no terminal --> unattended[Nothing written, exit 1]
```

| Class | Public methods | What it does |
| --- | --- | --- |
| [`WriteApproval`](approval/approval.py) | `confirm(question)`, `settle(answer, command)` | Asks the question once, unless `--yes` was given, and turns an answer that does not approve the write into the exit code of the command: `FAILURE` with no terminal, `SUCCESS` when declined |
| [`OwnRepositoryGuard`](approval/repository/repository.py) | `is_own(root)` and `check(root)` (coroutines), `dogfooding_on(root)` | Refuses the engine's own repository while `dogfooding` is not `true` ([BR-F3-09](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)) |
| [`ChangeSetApproval`](approval/change/change.py) | `preview(changes)`, `apply(changes)` | Previews one change set of a rule or a pack, asks once, and writes the pending files through `Generation` |

- **`WriteApproval` never writes by itself.** With `--yes` the write goes ahead without a question. With no terminal and
  no `--yes`, nothing is written: the line names the command and the `--yes` option, and the exit code is `1`. A
  declined question writes nothing and exits with `0` ([BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [D49](../../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
- **`OwnRepositoryGuard` recognises the engine's own repository.** The folder is the engine's own when its
  `pyproject.toml` names the project `harness-scaffold`, and when Git gives an `origin` remote, its address ends with the
  same name. With no origin, the name alone decides. Only the boolean `true` of `dogfooding` in `harness.yaml` lets the
  engine manage the folder. The origin address and the file contents are never logged. `Upgrade` checks the guard for
  the project scope, and `Uninstall` for `--scope project`: the global scope is never refused. `check` and `is_own` are coroutines: the origin is read by `_origin_url`, which
awaits its `GitCommand` with no thread pool, so the guard never blocks the event loop.
- **`ChangeSetApproval` writes one previewed change set.** A rule or a pack that calls for files in the project gives
  them as one `RequiredChangeSet` ([REQ-T07-08](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)). `preview` only reads: each file is `added`, `changed` or
  `unchanged`, and the caller is named on its line, as [REQ-T07-06](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) requires. `apply` runs the guard first,
  shows the preview, and writes only the pending files once the person confirms. A dry run, or a set that is already up
  to date, writes nothing.

### The workflow packs

The workflow packs are data the engine reads. `WorkflowUpdate` moves the pins of the workflow packs and of the model catalogues,
or rolls one pack back, and `CustomWorkflow` serves the team's own pack. The flow of an update, from the pins in the lock to the
install, is:

```mermaid
flowchart TD
    start["workflow update, or workflow update with --rollback NAME"] --> mode{"Rollback named?"}
    mode -- no --> pins["Read the pins of the lock, workflow packs and catalogues"]
    pins --> newest["Ask the source for the newest version of each pin"]
    newest --> differs{"Newest version differs from the pin?"}
    differs -- no --> kept["Pack left as it is"]
    differs -- yes --> fetch["Fetch the version as a checkout"]
    mode -- yes --> previous["Take the pin named, and its previous version"]
    previous --> fetch
    fetch --> verify{"Signature, engine range and neutrality accepted?"}
    verify -- no --> refuse["PackRefusal with its reason"]
    verify -- yes --> unsigned{"Signed pin, unsigned version?"}
    unsigned -- yes --> refuse
    unsigned -- no --> diff["PackDifference against the stored pack"]
    diff --> change["PackChange beside the pin"]
    change --> merges["WorkflowExtension.merges: each team extension, three ways"]
    merges --> overlaps{"An overlap, a setting both sides changed?"}
    overlaps -- no --> preview
    overlaps -- yes --> answer["One question per overlap: keep the extension's first"]
    answer --> preview
    change --> preview["WorkflowUpdatePreview prints the block"]
    refuse --> preview
    preview --> idle{"Nothing to write, or dry run?"}
    idle -- yes --> none["Nothing written, exit 0"]
    idle -- no --> ask{"WriteApproval: approved, or --yes?"}
    ask -- declined --> none
    ask -- no terminal --> unattended["Nothing written, exit 1"]
    ask -- approved --> settle{"WorkflowUpdate.settle: every overlap answered?"}
    settle -- no answer --> pinned["Old base stays pinned, nothing written, exit 1"]
    settle -- answered --> snapshot["PackSnapshot.take: the lock and each pack folder"]
    snapshot --> install["PackSource installs each change"]
    install -- fails --> restore["PackSnapshot.restore, then the error goes on"]
    install -- done --> written["The lock holds the new pins"]
    restore --> discard["Discard the snapshot and the checkouts"]
    written --> discard
    kept --> preview
```

- **Only the newest version of a pinned pack is offered.** `plan()` asks the source for the versions of each pinned pack, and
  offers the first one when it differs from the pin. `plan_rollback(name)` offers the previous version of the one pack named.
- **A refused version is listed, not raised.** The source's signature, engine range and neutrality errors become a
  `PackRefusal`, and the update goes on with the other packs. `WorkflowUpdatePlan` holds at most one change per pack.
- **The preview is read before the write.** `WorkflowUpdatePreview.display` prints the updates with their versions and
  differences, then the refusals, then whether everything is up to date. A dry run stops there. Under each offered
  change, the preview shows the same terms lines as `rule pack add` (REQ-T01-11): `source: <source>`, `index: <index>`
  when the pin came from one, `licence: <licence>` (or `licence: not stated`), `homepage: <homepage>` when there is one,
  and `licence changed: <previous> -> <new>` when the licence changed, before the write is approved.
- **`CustomWorkflow` works on the project's own file first.** `packs(name)` reads `.hscaffold/workflows/` when it holds the
  pack, and the shipped packs otherwise. `new` writes an extension of a shipped pack once the person approves, `check` validates the resolved pack, and
  `explain` draws its steps with `WorkflowDiagram` as a Mermaid flowchart, one node per step, each linked to the next.
- **Logs hold counts and names only.** No content of a pack is logged, and the source of a pack is never logged either.

### The team's extensions

A team extension is a file of `.hscaffold/workflows/` that holds `extends` and only the changes the team makes to its
base. Its base is a shipped or pinned pack, and the engine applies the changes on top of the base's pinned version, so
that the base can improve without the team copying it again ([REQ-T06-26](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)).

- **`workflow new` writes an extension.** `CustomWorkflow.new` writes the file `WorkflowExtension.blank` builds: an
  extension of the shipped pack at the installed version, held to its major version, with no change yet. With
  `--copy`, it writes the whole pack instead, as before REQ-T06-26. Nothing is written until the person approves, and
  a different file of the same name is never overwritten ([UC-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), A4).
- **`workflow check` validates the resolved pack.** For an extension, `WorkflowExtension.resolve` applies the chain
  from the deepest base up, checks the engine range of each extension and the version of each base against its
  `extends` range, and refuses a loop or a chain that is too deep. The result is checked as a pack: a change that
  removes or weakens a control of the person is refused ([BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)),
  and a pack that names a provider, a tool or a model is refused ([BR-F5-13](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
  A file without `extends` is checked as a full copy, as it always was.
- **`workflow explain` says who set each step.** It prints `Extends <chain>`, the packs from the base up, then the
  Mermaid diagram of the resolved steps, where `WorkflowDiagram.draw` takes the origin of each step from the chain, so
  that the person sees which pack set it. A full copy says `Extends nothing.`
- **`workflow update` merges each extension three ways.** `WorkflowExtension.merges` takes the pinned base as it was
  (the ancestor in the store), the team's extension and the newer base offered by the update. Each setting the team
  did not change follows the newer base, and each setting that both sides changed is an **overlap**. The update
  shows the merges in its preview, and it asks about each overlap, one question each, with **keep the extension's**
  as the first and default answer, then **take the base's**. An update with no overlap writes the merged extension
  on the newer base without asking further.
- **The old base stays pinned until the person answers.** When an overlap has no one to answer it (no terminal, or
  `--yes` with no answer), `WorkflowUpdate.settle` returns nothing, the update stops with `FAILURE` and writes no pin,
  no extension and no lock. The previous base stays in force. A rollback leaves the extensions as they are.

### The team-owned files

A team may own a file of an AI tool's folder, a rule or an instruction it has rewritten by hand. Such a file is
**never rewritten** and never reported as drifted ([REQ-T07-10](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)).
The person marks it with `hscaffold own add <path>` and takes the mark off with `hscaffold own remove <path>`. The flows
of the [`own/`](own/) package do this, and the manifest is the only thing they write.

1. **Marking.** [`OwnFlow`](own/own.py) runs `add` at project scope. [`OwnedEntry`](own/entry/entry.py) checks the path
   first: it must be a relative path inside a folder of the chosen tools, [`ToolFolderSet`](own/folder/folder.py) gives
   those folders and their exceptions. A managed file, or a file an exception covers, is refused with
   `SEOwnPathGenerated`, since the team changes a managed file through an override, never by owning it. The safety scan
   of the file shows its findings, and never refuses the addition. Nothing is written until the person confirms the
   question, and a run with no terminal to confirm on writes nothing and ends with `1`.
2. **Unmarking.** `remove` takes one team-owned entry out of the manifest and keeps the file on disk. The file is then
   no longer team-owned, so the doctor reports it as an unlisted file (see step 6). A path that is not team-owned is
   refused with `SEOwnPathNotOwned`. Every refusal of the package is one of the `SEOwnError` family, in
   [`own/exception/own_errors.py`](own/exception/own_errors.py).
3. **The upgrade keeps them.** [`UpgradeDiff`](upgrade/diff/diff.py) gives each team-owned file the kind `kept`, so the
   preview lists it apart and no question is asked about it. The engine's new render never replaces it
   ([UC-F3-01](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)).
4. **The upgrade asks about a name clash.** A team-owned file at the same path as a rendered file, which a newer template
   would generate, is a clash ([BR-F2-07](../../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)).
   [`NameClashResolver`](own/clash/clash.py) finds the clashes without writing, asks one question per clash with
   `ClashChoice` (`override`, which keeps the team's file and hides the harness's command; `rename`, the default, which
   moves the team's file to a free suffixed path; or `replace`, which installs the harness's file in its place), then
   moves the entries on the disk. With `--yes` every clash is renamed, and without a terminal nothing is written.
5. **The uninstall leaves them.** The uninstall shows a team-owned file as `kept` and never backs it up, asks about it or
   removes it ([UC-F3-06](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md)).
6. **The doctor checks them.** [`Doctor`](doctor/doctor.py) fails each file of a tool folder that is neither managed nor
   team-owned, with the fix the folder gives. It warns about each changed team-owned file that holds a scan finding, with
   its line, and never fails on it ([UC-F3-04](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)).

The classes of the package are listed in [the classes](#the-classes), and the models of a team-owned file in
[`model/module/lifecycle/`](../../model/module/lifecycle/README.md).

### The override proposal

`OverrideProposer` carries an override upwards, as [UC-F3-10](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-10-propose-an-override-upwards.md) asks. A personal variant that worked on the person's own tickets goes to the project, a project override goes to the company configuration, and the engine receives a proposal that the person files as an issue. Each proposal shows the efficiency figures of the tickets it shaped, so the reviewer at the level above can judge it. The flow is the same for every target, and it is driven by `hscaffold override propose <path> --to project|company|engine`, with the options `--dry-run` and `--yes`.

The command class is [`OverrideCommand`](../../command/lifecycle/override/override.py) in `src/hscaffold/command/lifecycle/override/override.py`. It holds no logic and calls `OverrideProposer.propose`, and it is not wired into the root application yet, so the command is not yet reachable from the `hscaffold` entry point.

The steps run in this order:

1. **Read the override.** [`OverrideSource`](override/source/source.py) gives the override's kind, its path below its overrides folder, its bytes and their SHA-256 hash, and the path it takes at the target. The content must be UTF-8, or the proposal stops with `SEProposeUnreadableError`. The path it takes at the target must be valid for the level, or the proposal stops with `SEProposePathError`.
2. **Measure the tickets it shaped.** [`OverrideFigures`](override/figure/figure.py) finds the tickets whose step records carry the hash ([REQ-T06-27](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)), and compares their time, tokens and cost with the project's tickets of the same period without it. The step records hold no rework round and no review finding, so those two figures always read as not known. The figures hold **ticket IDs and measures only**, never the content of a ticket or of an override. When no ticket was shaped, they read as not measured.
3. **Check it at the target.** [`OverrideCheck`](override/check/check.py) refuses a key that the company locked, when the override goes to the project (`SEProposeLockedError`), an override that removes one of the person's controls (`SEProposeControlError`), and content that the safety scan finds risky (`SEProposeScanError`). A proposal to the company needs a project that extends a company configuration (`SEProposeNotExtendedError`).
4. **Read what is at the target.** The proposer reads the development branch of `origin` at the target path, or, for the company, of a clone made for the purpose. For the engine it compares with the packaged template instead. The result is the unified difference of the proposal.
5. **Show the preview.** [`OverrideView`](override/view/view.py) prints the target repository and branch, the difference and the figures, and builds the description of the pull request.
6. **Settle the proposal.** A dry run stops here. The engine prints its proposal, with the address of a new issue on the distribution's repository, and pushes nothing. For the project or the company, the proposal is published only once it is confirmed. [`OverridePublish`](override/publish/publish.py) then creates a `feature/override-<name>-<short>` branch in a separate worktree, commits the override with the person's identity, pushes it and opens the pull request through the Git host adapter. A failed push or request raises `SEProposePublishError`.

**Nothing is pushed before the person confirms it** ([BR-F3-08](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)). The confirmation prompt defaults to no, and when there is no terminal the preview is printed and nothing is pushed. The `--yes` option answers the prompt for the person, and an agent never gives it, as [REQ-T08-07](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) requires. The change lands at the level above only through its normal review ([BR-F9-05](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)), and no level weakens a control ([BR-F3-11](../../../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)).

| Target | What it does | What is pushed |
| --- | --- | --- |
| `project` | Compares with the project's development branch and opens a pull request on the project | A branch with the override at its path, and the pull request |
| `company` | Clones the company repository into a temporary folder, removed at the end even on failure, and opens a pull request on it | A branch with the override in the company's overrides folder, and the pull request |
| `engine` | Prints the proposal, its difference with the template and the figures, and the address of a new issue | Nothing |

The exit codes are those of `ExitCode`:

| Outcome | Exit code |
| --- | --- |
| The pull request is opened, or a dry run stops after the preview | `SUCCESS` (0) |
| The engine proposal is printed | `SUCCESS` (0) |
| The person declines at the prompt, and nothing is pushed | `SUCCESS` (0) |
| No terminal and no `--yes`: the preview is printed and nothing is pushed | `FAILURE` (1) |
| A refusal or a failure: the proposal prints its cause and its next step, and returns the error's exit code | `FAILURE` (1) for each `SEProposeError` |

The errors are grouped in [`override/exception/propose_errors.py`](override/exception/propose_errors.py). They are `SEProposeError` and not `SELifecycleError`, and each has the exit code `FAILURE` (1).

```mermaid
flowchart TD
    A["Run override propose"] --> B["OverrideSource reads the override and its hash"]
    B -->|"bad path for the level: SEProposePathError"| E
    B --> C["OverrideFigures measures the tickets it shaped"]
    C --> D{"OverrideCheck: allowed at the target?"}
    D -->|"locked key, removed control, risky content"| E["SEPropose error: cause and next step printed"]
    D -->|yes| F["OverrideView shows the preview"]
    F -->|"dry run"| G["Stop, exit 0"]
    F --> H{"Target"}
    H -->|engine| I["Print the proposal and the issue address, exit 0"]
    H -->|"project or company"| J{"Confirmed, or --yes?"}
    J -->|"no terminal and no --yes"| K["Nothing pushed, exit 1"]
    J -->|declined| L["Nothing pushed, exit 0"]
    J -->|yes| M["OverridePublish: branch, commit, push, pull request"]
    M -->|"push or pull request fails"| N["SEProposePublishError, exit 1"]
    M --> O["Print the pull request address, exit 0"]
```

| Class | Public methods | What it does |
| --- | --- | --- |
| [`OverrideProposer`](override/propose/propose.py) | `propose(path, level, dry_run, yes)` (async), `branch_name(target, hash)`, `issue_url()` | Runs the flow above and returns its exit code. It prints a refusal's cause and next step, and writes nothing before the confirmation |
| [`OverrideSource`](override/source/source.py) | `kind_of(path)`, `relative(path)`, `read(path)`, `hash_of(content)`, `target_path(relative, kind, level)` | Reads the override and derives its hash and its target path. It only reads |
| [`OverrideCheck`](override/check/check.py) | `check_locked(relative, level, company)`, `check(relative, target, text, level, company)` | The checks at the target: locked keys, controls and the safety scan. It only reads |
| [`OverrideFigures`](override/figure/figure.py) | `figures(hash)` | The figures of the tickets an override shaped beside the others of the same period. It writes nothing |
| [`OverrideView`](override/view/view.py) | `show(proposal)`, `description(proposal)` | Prints the preview and builds the description of the pull request with its figures |
| [`OverridePublish`](override/publish/publish.py) | `clone(url, path)` (async), `publish(checkout, host, proposal, description)` (async) | Clones the company repository, then creates the branch in a worktree, commits, pushes and opens the pull request |

### The classes

| Class | Public methods | What it does |
| --- | --- | --- |
| [`LifecycleFlow`](flow.py) | none, it is abstract | The base of the three flows: the roots, the chosen scope, the console, the logger, the constants and the three shared steps (`_load_config`, `_read_manifest`, `_backup_stamp`) |
| [`Upgrade`](upgrade/upgrade.py) | `upgrade()`, `merges(root, folder, raw)`, `save_missing_bases(root, folder, raw)` | `upgrade()` runs every scope of the configured tools and returns the highest exit code. `merges` only reads: for each three-way override with a base that differs from the new raw render, it gives the merge. A path whose override is not three-way or cannot be parsed, whose base is missing or unreadable, or which is drifted is left out. `save_missing_bases` writes the raw render as the base of each three-way override that has none, and nothing else. Options: `dry_run` writes nothing, `assume_yes` skips every question |
| [`UpgradeDiff`](upgrade/diff/diff.py) | `compare(scope, files, overrides, manifest, engine_to)` | Compares each rendered file with the disk and the manifest, adds the manifest entries no longer rendered and the orphan overrides, and returns the `ChangePreview`, sorted by path, with the engine it comes from and goes to and the number of overrides kept. It only reads |
| [`UpgradePreview`](upgrade/preview/preview.py) | `display(preview)`, `display_merges(merges)`, `display_overlap(merge, hunk)`, `display_unmerged(merge)` | `display` prints the header, then either `Already up to date.` with the counts, or the pending changes, the orphans and the drifted files and a footer with the overrides kept, the scope and the manifest. `display_merges` prints the **Merged three ways** block: a line for each hunk that applies an engine change and for each overlap. `display_overlap` prints the team's lines, then the engine's, of one overlap, and is shown before its question. `display_unmerged` prints a line for each engine change that a declined merge leaves out |
| [`ScopeRender`](upgrade/render/render.py) | `render(config, chosen)`, `render_raw(config, chosen)` | Renders every managed file of one scope. `render` merges the overrides and gives each `ManagedFile` with its final bytes, sorted by path, and the `OverrideReport`. `render_raw` gives a `RawFile` for each path, with its rendered text, before any override |
| [`BackupFolder`](backup/backup.py) | `save(paths, stamp)` | Copies each file, byte for byte, to `.hscaffold/backups/<stamp>/<path>`. The folder is created only when there is something to copy. A file it cannot read or write is `SELifecycleBackupFailed` |
| [`Uninstall`](uninstall/uninstall.py) | `uninstall()` | Removes the files of one scope's manifest. Options: `dry_run` shows the preview and removes nothing, `assume_yes`, and `purge_overrides` removes the overrides folder as well |
| [`Doctor`](doctor/doctor.py) | `diagnose()`, `display(diagnostic)`, `doctor()` | `diagnose` builds the `Diagnostic`, `display` prints it, `doctor` does both and returns the exit code of the diagnostic. Options: `scope` limits it to one scope, `drift_only` skips the adapters, the overrides, the files of both scopes and the Git host, and `git_host=False` skips the Git host section only |
| [`OwnFlow`](own/own.py) | `add(path)`, `remove(path)` | Marks a file of an AI tool's folder team-owned, or takes it out of the manifest, once the person confirms. Writes the manifest only |
| [`OwnedEntry`](own/entry/entry.py) | `normalise(path)`, `check(path, manifest, folders, exceptions)` | Builds the manifest entry of a team-owned file, after checking that the path may be marked |
| [`ToolFolderSet`](own/folder/folder.py) | `folders(config, scope)`, `exceptions(config, scope)` | The folders of the chosen AI tools where a team-owned file may sit, and their exceptions |
| [`NameClashResolver`](own/clash/clash.py) | `find(...)`, `renamed(path, taken)`, `ask(clashes, assume_yes)`, `move(clashes)`, `batch(...)` | Finds the team files that take a harness file's name, asks the person's choice, and applies it on the disk |
| [`Identity`](identity/identity.py) | `self_stated()`, `resolve()` | Tells who the user of the machine is in the team: the verified account on a host with accounts, the id stated on a host without |
| [`Whoami`](whoami/whoami.py) | `whoami(handle)` | Shows the person the machine resolves to, or records the id given with `--set`. Its one write is `team.me` |
| [`TeamCheck`](doctor/team/team.py) | `checks()`, `record()` | The Team section of the doctor, and the recording of `team.me` when it is not set |
| [`CaptureCheck`](doctor/capture/capture.py) | `checks()` | The Capture section of the doctor: the installed drivers and what the chosen one cannot capture |
| [`InstructionLength`](doctor/length/length.py) | `checks()` | The warnings of the Project section about instruction and rule files over their tool's line limit |
| [`DoctorSection`](doctor/section/section.py) | `checks()` (abstract) | One section of the doctor report, which builds its own lines |
| [`WorkflowUpdate`](workflow/update/update.py) | `plan()`, `plan_rollback(name)`, `update(rollback)` (async), `apply(plan)`, `discard(plan)` | Plans the newer versions of the pinned workflow packs and catalogues, or the previous version of one, previews them, asks once, and installs them as one write. It never writes `harness.yaml` and never reinstalls the engine |
| [`CustomWorkflow`](workflow/custom/custom.py) | `folder()`, `packs(name)`, `new(source, name, copy)`, `check(name)`, `explain(name)` | The team's own workflow pack in `.hscaffold/workflows/`: writes an extension of a shipped pack once approved (a copy with `copy`), checks one, and says what it extends and draws its steps |
| [`WorkflowExtension`](workflow/extension/extension.py) | `folder()`, `path(name)`, `is_extension(name)`, `read(name)`, `blank(source, name)`, `render(extension)`, `write(extension)`, `resolve(name)`, `extensions_of(base)`, `merges(change)` | The team's extensions: reads them, resolves each chain of bases, builds a new extension, and merges it three ways with a newer base, writing nothing but the file it is asked to write |
| [`PackDifference`](workflow/difference/difference.py) | `of(kind, name, stored, checkout)` | What an update changes in a pack, one line for each difference, with no content logged |
| [`PackSnapshot`](workflow/snapshot/snapshot.py) | `take(pins)`, `restore()`, `discard()` | Copies the lock and the folder of each pack of the update, puts them back when an install fails, and removes the copy |
| [`WorkflowUpdatePreview`](workflow/preview/preview.py) | `display(plan)` | Prints the **Packs and catalogues** block: the updates offered with their versions and differences, the packs refused, and whether all is up to date |
| [`WorkflowDiagram`](workflow/diagram/diagram.py) | `draw(pack)` | Draws the steps of a pack as a Mermaid flowchart. It only returns text |

The lines of `Doctor` that the person reads are `ok`, `warn`, `FAIL` and `info`, and the last line is `Result: healthy`
or the counts of problems and warnings with the exit code. The drift lines say, for each finding of the drift check, its reason and its fix.

### Errors and exit codes

Every error of this module is an `SELifecycleError`, and its `EXIT_CODE` is the exit code of the command.

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SELifecycleError` | The base class of every lifecycle error | `FAILURE` (1) |
| `SELifecycleAccountMismatch` | `whoami --set` names a person the host denies is the user, or the verified account is another person's | `USAGE` (2) |
| `SELifecycleBackupFailed` | A backup copy cannot be read or written | `FAILURE` (1) |
| `SELifecycleConfigRefused` | `harness.yaml` is missing, unreadable, unparsable or invalid | `USAGE` (2) |
| `SELifecycleDogfoodingOff` | The engine's own repository is managed while `dogfooding` is off | `FAILURE` (1) |
| `SELifecycleManifestUnreadable` | The manifest of a scope cannot be read or parsed | `FAILURE` (1) |
| `SELifecyclePathOutsideScope` | A manifest entry resolves outside the scope root | `FAILURE` (1) |
| `SELifecyclePersonUnknown` | The id given with `whoami --set` is of no active person | `USAGE` (2) |
| `SELifecycleScopeMissing` | An uninstall is asked for without `--scope` | `USAGE` (2) |
| `SELifecycleTeamMissing` | `whoami` runs on a `harness.yaml` with no team section | `USAGE` (2) |
| `SEWorkflowError` | The base class of every error of the workflow packs | `FAILURE` (1) |
| `SEWorkflowAmbiguousPack` | `--rollback` names a pack pinned both as a workflow pack and as a catalogue | `USAGE` (2) |
| `SEWorkflowNoPrevious` | `--rollback` names a pin with no previous version | `USAGE` (2) |
| `SEWorkflowNotPinned` | `--rollback` names no pinned workflow pack or catalogue | `USAGE` (2) |
| `SEWorkflowPackExists` | `workflow new` would overwrite a different pack file | `FAILURE` (1) |
| `SEWorkflowSnapshotFailed` | The snapshot of the lock and the pack store cannot be taken or put back | `FAILURE` (1) |


The errors are grouped in [`exception/lifecycle_errors.py`](exception/lifecycle_errors.py). The `SEWorkflowError` family is grouped in [`workflow/exception/workflow_errors.py`](workflow/exception/workflow_errors.py). The pack errors that the engine's pack reader and checker raise are the engine's own, and are not listed here. A class of the registry that is
no AI tool adapter is refused by the lookup instead, with `SELookupAdapterInvalidError` and the exit code `USAGE` (2). The doctor does not raise
them: it reports them as failures and its exit code is `SUCCESS` (0) only for a healthy installation. The upgrade exits
with `FAILURE` (1) when it kept the team's text at an overlap under `--yes`, or when a drifted file was skipped.

### Company module

The `company` module (`company/`) serves the company configuration that `harness.yaml` extends
([`REQ-T01-13`](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)):

- `CompanyPins` installs the packs the company's lock pins and the project lacks, and refuses one whose content differs
  from the hash of that lock.
- `CompanyChoice` asks for the shared configuration during a setup or an adoption, previews it and installs it once
  confirmed. Its `extends` method only returns the text: the setup wizard or the adoption flow that called it keeps that
  text for `harness.yaml`.
- `CompanyUpdate` shows the changed keys and override files of a newer version, or of the previous one, and writes the
  configuration and the `extends` line only once confirmed.

The doctor's `company` check (`CompanyVersionCheck`, in `doctor/company/`) only asks `CompanyUpdate.newer()` whether a
newer signed version exists, and warns when one does or when the source cannot be read. It does not check the pin, the
hash or the locked keys: `HarnessConfigFile.load` does that, with `CompanyLevelFile`, and the doctor reports the refusal
as an unusable `harness.yaml`.

```mermaid
flowchart LR
    CH[CompanyChoice] --> PI[CompanyPins]
    UP[CompanyUpdate] --> PI
    DR[Doctor company check] -->|newer| UP
    LO[HarnessConfigFile.load] --> LF[CompanyLevelFile: pin, hash]
    LO --> LK[resolve: locked keys]
```

### Installing a pack

`hscaffold pack add|update|remove <kind>` adds, updates or removes a pack of skills (`skill`), hooks (`hook`) or MCP
servers (`mcp-server`) ([UC-F3-09](../../../../docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md),
[REQ-T01-12](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md)).
`PackInstall` ([`pack/install/install.py`](pack/install/install.py)) runs the flow, and the engine reads and checks the
pack ([`engine/`](../../engine/README.md) and [`extension/registry/`](../../extension/registry/README.md)).

```mermaid
sequenceDiagram
    actor Person
    participant Install as PackInstall
    participant Source as PackSource
    participant Scan as PackScan
    Person->>Install: hscaffold pack add skill
    Install->>Source: preview the tag
    Source-->>Install: the pack, its files and its checks
    Install-->>Person: the preview, then the findings of the scan
    Person->>Scan: answer each question about a finding
    Person->>Install: confirm the write
    Install->>Install: pin, store and lock the pack
```

1. **Preview.** The pack is fetched and checked (layout, neutral check, clash check). Nothing is written in the project:
   the person sees what the pack brings.
2. **Hooks first.** A hook pack is refused unless the program of each of its hooks is installed on the machine.
3. **Questions about the findings.** `PackScan` shows each finding of a skill, a hook or a server (commands, network
   access, secrets) and asks about it ([REQ-T08-06](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
   A finding the person does not accept stops the install.
4. **Confirmation.** Nothing is written before the person confirms, or `--yes` answers for them. An unsigned pack
   also needs its name typed again.
5. **Write.** The pin, the stored copy and the lock are written. A pack already pinned at that version is reported and
   left as it is.

`update` reviews the pack again from the source of its pin before it replaces the pin. `remove` takes the pin and the
stored folder away, once confirmed.

**The upgrade renders the pinned packs.** `ScopeRender` ([`upgrade/render/render.py`](upgrade/render/render.py)) renders
the managed files of a scope, and the skills, hooks and MCP servers of the pinned packs are rendered through the
engine's renders ([`engine/managed/`](../../engine/managed/README.md)), so that a tool receives what the project pins.

## 🕸️ Code graph

![graphify graph of lifecycle](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Among the nodes it shows are `Upgrade`, `Uninstall`, `Doctor`,
`UpgradePreview` and `LifecycleFlow`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/lifecycle
```

## 📁 Structure

```text
lifecycle/
├── .graphify/               # The code graph and its report
├── README.md                # This page
├── flow.py                  # LifecycleFlow: the base of the three flows, with what they share
├── approval/
│   ├── approval.py          # WriteApproval: asks once, --yes writes without a question
│   ├── change/
│   │   └── change.py        # ChangeSetApproval: previews and writes one change set of a rule or a pack
│   └── repository/
│       └── repository.py    # OwnRepositoryGuard: refuses the engine's own repository unless dogfooding
├── backup/
│   └── backup.py            # BackupFolder: copies before a replace
├── own/
│   ├── own.py               # OwnFlow: marks a file team-owned, or unmarks it, once the person confirms
│   ├── clash/
│   │   └── clash.py         # NameClashResolver: the team files that take a harness file's name, and the choice
│   ├── entry/
│   │   └── entry.py         # OwnedEntry: builds a team-owned manifest entry, after checking its path
│   ├── folder/
│   │   └── folder.py        # ToolFolderSet: the tool folders where a team-owned file may sit
│   └── exception/
│       └── own_errors.py    # SEOwnError and its family
├── doctor/
│   ├── doctor.py            # Doctor: diagnoses, prints its report, writes team.me at most
│   ├── capture/
│   │   └── capture.py       # CaptureCheck: the Capture section of the report, the drivers and the interfaces they cannot capture
│   ├── length/
│   │   └── length.py        # InstructionLength: warns of an instruction or rule file over its tool's line limit
│   ├── sandbox/
│   │   └── sandbox.py       # SandboxCheck: the Claude Code sandbox lines, read and never written
│   ├── section/
│   │   └── section.py       # DoctorSection: one section of the report, which builds its own lines
│   └── team/
│       └── team.py          # TeamCheck: the Team section of the report, and the record of team.me
├── exception/
│   └── lifecycle_errors.py  # The SELifecycleError family
├── identity/
│   └── identity.py          # Identity: who the user is, from the verified account or the id stated
├── whoami/
│   └── whoami.py            # Whoami: shows the person at the machine, or records the id stated
├── uninstall/
│   └── uninstall.py         # Uninstall: one scope, manifest files only
├── workflow/                # The workflow packs: the update, the team's own pack and their helpers
│   ├── custom/
│   │   └── custom.py        # CustomWorkflow: new, check and explain of the team's pack
│   ├── diagram/
│   │   └── diagram.py       # WorkflowDiagram: the steps of a pack as a Mermaid flowchart
│   ├── extension/
│   │   └── extension.py     # WorkflowExtension: reads, resolves and merges the team's extensions
│   ├── difference/
│   │   └── difference.py    # PackDifference: what an update changes in a pack
│   ├── exception/
│   │   └── workflow_errors.py  # The SEWorkflowError family
│   ├── preview/
│   │   └── preview.py       # WorkflowUpdatePreview: the Packs and catalogues block
│   ├── snapshot/
│   │   └── snapshot.py      # PackSnapshot: copies the lock and the packs, puts them back on failure
│   └── update/
│       └── update.py        # WorkflowUpdate: plans, previews, confirms, installs and rolls back
├── override/                # The override proposal: the flow, the source, the checks, the figures, the view and the publication
│   ├── check/
│   │   └── check.py         # OverrideCheck: locked keys, controls and the safety scan at the target
│   ├── exception/
│   │   └── propose_errors.py  # SEProposeError and its family
│   ├── figure/
│   │   └── figure.py        # OverrideFigures: the figures of the tickets an override shaped
│   ├── propose/
│   │   └── propose.py       # OverrideProposer: the flow of hscaffold override propose
│   ├── publish/
│   │   └── publish.py       # OverridePublish: the branch, the commit, the push and the pull request
│   ├── source/
│   │   └── source.py        # OverrideSource: the override read, its kind, its hash and its target path
│   └── view/
│       └── view.py          # OverrideView: the preview and the description of the pull request
└── upgrade/                 # The upgrade flow, the diff of changes and the render of a scope
    ├── upgrade.py           # Upgrade: preview, merge, confirm, back up, write
    ├── diff/diff.py         # UpgradeDiff: classifies every path
    ├── preview/preview.py   # UpgradePreview: the preview of a change, the "Merged three ways" block and its overlaps
    └── render/render.py     # ScopeRender: renders a scope, raw or with overrides merged
```

## 🚀 Usage

The module is used by the commands, not run directly. A command builds the flow with the roots of each scope and runs it:

```python
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade

exit_code = Upgrade(roots, engine_version, dry_run=True).upgrade()
```

`dry_run=True` shows the preview and the merges, and writes nothing. `assume_yes=True` writes without asking: it keeps
every file edited by hand, and keeps the team's text at each overlap, naming the file and exiting with `1`.

The workflow packs are updated, rolled back and created the same way, through `WorkflowUpdate` and `CustomWorkflow`:

```python
from hscaffold.module.lifecycle.workflow.update.update import WorkflowUpdate

exit_code = await WorkflowUpdate(root, dry_run=True).update()
exit_code = await WorkflowUpdate(root).update(rollback="my-pack")
```

`CustomWorkflow(root).new()`, `.check()` and `.explain()` are synchronous, and take the name of the pack, `default` by default.

## ✅ Testing

```bash
uv run --package hscaffold pytest tests/module/lifecycle -n 2
```

The tests of the workflow packs are in `tests/module/lifecycle/workflow/`, and the models of an update are tested in
`tests/model/module/lifecycle/workflow/`.

## 📖 Related documentation

- [f03-harness-lifecycle](../../../../docs/specs/02-functional/f03-harness-lifecycle/README.md): the use cases, screens
  and business rules of the lifecycle.
- [t07-templates-and-managed-files](../../../../docs/specs/03-technical/t07-templates-and-managed-files/README.md): the
  templates and the managed files that the upgrade writes.
- [Roadmap](../../../../docs/specs/00-vision/roadmap/README.md): the ticket `T1.10` that builds this module, and `T3.29`
  that adds the three-way merge at upgrade.
- [D43, workflows as provider-neutral data](../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): the workflow packs that `workflow/` updates and checks.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the harness of SimpleERP · Apache-2.0</sub></p>
