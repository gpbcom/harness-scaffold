<p align="center">
  <h1 align="center">🗂️ <code>conf/</code></h1>
</p>

<p align="center">
  <img alt="YAML" src="https://img.shields.io/badge/data-YAML-CB171E?logo=yaml&logoColor=white">
  <img alt="Markdown" src="https://img.shields.io/badge/templates-Markdown-083FA1?logo=markdown&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The data of the engine, in one place</b>: one <b>catalogue file</b> with a section per catalogue, one
  <b>logging file</b> and one <b>folder of templates</b> per owner, so that <b>no other YAML or Markdown</b> sits among the code.
</p>

> [!NOTE]
> **Status:** the folder holds every catalogue, the logging and every shipped template that the engine reads today. A
> catalogue, a logging setting or a template added later goes here, under its own section or owner
> ([D56](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)). This
> folder holds no Python code: its graph draws the sections of `app.yaml` and the keys of its catalogues.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`conf/` is the configuration folder of the `hscaffold` package. It is shipped with the engine: the package reads it at run
time from its own folder, beside [`core/config/`](../core/config/README.md), which holds the reader of `app.yaml`. Three
kinds of file sit in it:

- [`app.yaml`](app.yaml), one top-level section per catalogue, given on demand by `AppConfigFile` one section at a time, so that
  no YAML file is read from a Python module. The engine reads most of them; the `head-to-head` section is read by the test-side
  catalog of the benchmark, the `replay` section by the test-side catalog of the replay suite, and by no engine module;
- [`logger.yaml`](logger.yaml), the logging: the console on stderr and a rotating file in the user's log folder;
- [`templates/`](templates/), every shipped template, in one folder per owner: the pack or the adapter that renders it.

The folder sits in the `hscaffold` package of the [repository layout](../../../docs/specs/03-technical/repository-layout.md),
and is the only place where the engine keeps its data. The rule is held by the decision of the owner
([D56](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)): under
`src/hscaffold/`, the only files that are not Python are the files of `conf/` and the `README.md` of each folder.

| Delivers | Specification |
| --- | --- |
| One place for the engine's data, with one file of logging | [D56](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) |
| The logging on stderr, so that stdout stays for scripts | [REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) |
| One catalogue of hooks, each run through `hscaffold` | [REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) |
| The settings of the agents in CI, with the `guard-role` hook and a deny list | [REQ-T13-05](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) |
| Each person command is a skill of each AI coding tool, from one catalogue | [REQ-T13-10](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) |
| The layout of the templates and of their overrides | [I-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) |
| The QA fleet never sees the code, and runs isolated, in a runner whose settings are read from `qa-runner` | [BR-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md), [BR-F8-04](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) |

## 💼 Business logic

- **One file to read and change the engine's data.** A rule, a catalogue or a question is changed in one place, and a
  reviewer knows where to look ([D56](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- **Logs never disturb a script.** The console writes to stderr, so the output a script reads on stdout never changes
  ([REQ-T01-04](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
- **A screen page is offered only to a project with a screen.** The two screen templates are written only in a project that
  declares a graphical interface, since a project with none has no mock-up or screenshot
  ([BR-F10-01](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
- **Two tickets may change the same manifest at once.** A `pyproject.toml` or a `package.json` is listed under its pack,
  and the lock file beside it as `generated`, so a ticket that shares only those files with another starts at once, in
  its own worktree ([BR-F5-08](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
  A file that is not listed holds its ticket as before.
- **The QA fleet's prompts see the specification, never the code.** The scenario compiler is given the release, one
  specification item and the personas, and nothing else ([BR-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)).
  Where the specifications are silent, it writes an ambiguity rather than a guess ([BR-F4-04](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
- **A mock-up shows no real person.** The privacy catalogue names the reserved domains, top-level domains and fictional phone
  prefixes that the sample data of a mock-up may use ([BR-F10-06](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **A template belongs to the pack or the adapter that renders it.** A first-party template is found under its owner's
  folder, and a third party keeps its own templates beside its module, which the engine reads from there instead
  ([D56](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    app[(app.yaml)] -->|one section per catalogue| reader[AppConfigFile]
    reader -->|find and section| readers[the readers of each section]
    logger[(logger.yaml)] -->|dictConfig| setup[LogSetup]
    setup -->|level from HSCAFFOLD_LOG_LEVEL| console[console on stderr]
    setup -->|rotating file| file[the user's log folder]
    templates[(templates/owner)] -->|templates_of| owners[the pack or adapter that renders them]
```

### The catalogue file

[`app.yaml`](app.yaml) is read by [`AppConfigFile`](../core/config/app/file.py), once per instance, and each reader asks for
its own section. The sections, and the code that reads each one:

| Section | Holds | Read by |
| --- | --- | --- |
| `comment-styles` | The comment style of the formats of no language | [`engine/managed/override/override.py`](../engine/managed/override/override.py) |
| `key-managed-files` | The files merged key by key, with the servers' key and the tool-list key of each | [`engine/managed/file/key/key.py`](../engine/managed/file/key/key.py) |
| `mcp-check` | The package runners, field names and environment references an MCP server entry is checked against | [`engine/managed/generation/scan/mcp/mcp.py`](../engine/managed/generation/scan/mcp/mcp.py) |
| `scan-patterns` | The patterns that the scan of the managed files looks for | [`engine/managed/generation/scan/scan.py`](../engine/managed/generation/scan/scan.py) |
| `model-catalog` | The providers, their models and their tiers, one entry per provider (`model-catalog.<provider>`, such as `model-catalog.opencode`, the catalogue OpenCode reads when no provider is named, [REQ-T05-10](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)) | [`extension/catalog/provider/provider.py`](../extension/catalog/provider/provider.py) |
| `vendor-words` | The words of the vendors that the registry knows | [`extension/registry/source/manifest/manifest.py`](../extension/registry/source/manifest/manifest.py) |
| `interview-catalog` | The `functional` and `technical` parts of the interview | [`module/setup/interview/catalog/catalog.py`](../module/setup/interview/catalog/catalog.py) |
| `interview-coverage` | The shipped coverage of the technical interview, for the SimpleERP project | [`module/setup/interview/catalog/coverage/coverage.py`](../module/setup/interview/catalog/coverage/coverage.py) |
| `proposal-markers` | The markers that a proposal of an answer is found by | [`module/setup/interview/question/proposal/scan.py`](../module/setup/interview/question/proposal/scan.py) |
| `plan-questions` | The prefixes of the requirement IDs, and the path patterns that say what is storage, a data model, an image or chart and a Compose file, that the plan check asks about ([BR-F5-14](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)). A pattern is matched against the path in lower case after a first `/`, and `*` also matches `/` | [`module/ticket/plan/question/detection/detection.py`](../module/ticket/plan/question/detection/detection.py) |
| `interview-briefs` | The roles and the techniques of the interview panel | [`module/setup/interview/facilitation/agent/headless/headless.py`](../module/setup/interview/facilitation/agent/headless/headless.py) |
| `spec-kinds` | The kinds of specification page | [`module/spec/page/kind/kind.py`](../module/spec/page/kind/kind.py) |
| `spec-tree-kinds` | The kinds of the specification tree | [`module/spec/tree/tree.py`](../module/spec/tree/tree.py) |
| `spec-templates` | The shipped templates of the specification pages, the releases page `releases` among them, written to `_templates/releases.md` and no data row of its own ([BR-F4-04](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)) | [`module/spec/page/template/template.py`](../module/spec/page/template/template.py) |
| `spec-contradiction` | The spellings the contradiction search reads the values of a line with: `units`, `limits` and `modals`, read by `StatementValues` into `ContradictionVocabulary` ([UC-F4-09](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md)) | [`module/spec/contradiction/value/value.py`](../module/spec/contradiction/value/value.py) |
| `spec-screen-templates` | The two templates of the screen pages, `gui-screen` and `gui-list`, installed only in a project that declares a graphical interface ([BR-F10-01](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)) | [`module/spec/screen/screen.py`](../module/spec/screen/screen.py) |
| `mergeable-files` | The files that two tickets may both change in one project, each `{pattern, kind}`, with `kind` `list` (the lines of both sides are kept) or `generated` (the development branch's version, written again by its command). A `README.md` and the code graphs are mergeable in every project ([D52](../../../docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)) | `MergeableFileSet` of the start rule, in [`module/ticket/start/rule/`](../module/ticket/start/rule/) |
| `spec-mockup.privacy` | The privacy rules of the mock-ups and screenshots: the reserved domains (`reserved-domains`) and top-level domains (`reserved-tlds`) that an e-mail address may use, and the fictional phone prefixes (`fictional-phone-prefixes`), so that no sample data is real ([BR-F10-06](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)) | [`module/spec/mockup/privacy/privacy.py`](../module/spec/mockup/privacy/privacy.py) |
| `pack` | Per pack (`pack.python`, `pack.typescript`): its `rules`, its `interview`, its `hook-set` and its `mergeable-files`, its `package-indexes` (REQ-T13-15, [the sandbox section](#the-sandbox-section-and-the-package-indexes)) (the manifest and its lock file for Python and TypeScript, as [I-T02-01](../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) declares) | [`extension/pack/catalog.py`](../extension/pack/catalog.py), [`extension/pack/pack.py`](../extension/pack/pack.py), [`module/rule/hook/set/set.py`](../module/rule/hook/set/set.py) and [`module/setup/generation/step/file/file.py`](../module/setup/generation/step/file/file.py) |
| `sandbox` | The network hosts of each Git host (`sandbox.git-hosts`, such as `github` or `plain`), which a writing agent run may reach when it runs under the sandbox ([REQ-T13-15](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)) | [`module/ticket/run/sandbox/sandbox.py`](../module/ticket/run/sandbox/sandbox.py) |
| `adapter` | Per AI tool (`adapter.ai.<tool>`): its `templates`, such as `adapter.ai.opencode.templates`, rendered from the `templates/adapter/ai/opencode/` folder | [`module/lifecycle/upgrade/render/render.py`](../module/lifecycle/upgrade/render/render.py) and [`module/setup/generation/step/file/file.py`](../module/setup/generation/step/file/file.py) |
| `team-file-kinds` | The managed file kind of a team-owned file, by the first folder below its tool folder: `default` (`skeleton`), then `folders`, which maps `agents`, `commands`, `hooks`, `rules` and `skills` to their kinds (`agent`, `command`, `hook`, `rule` and `skill`). The kind is the one the manifest records for the file ([BR-F2-08](../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-08-adoption-marks-the-team-s-own-files-team-owned.md)) | [`module/lifecycle/own/entry/entry.py`](../module/lifecycle/own/entry/entry.py) |
| `adoption` | The settings of adoption, with one key, `rename-suffix` (`-team`): the suffix that renames a team file whose name clashes with a harness file, when the person chooses to rename it ([BR-F2-07](../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)) | [`module/lifecycle/own/clash/clash.py`](../module/lifecycle/own/clash/clash.py) |
| `spec-wording` | The settings of the wording and measure checks of a specification change: the requirement kinds, the statement heading, the scenario headings, the empty bodies, the requirement words, the placeholders, the vague words, the quality words and the statement length limit ([UC-F4-08](../../../docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)) | [`module/spec/wording/catalog/catalog.py`](../module/spec/wording/catalog/catalog.py), validated by [`model/module/spec/wording/catalog/catalog.py`](../model/module/spec/wording/catalog/catalog.py) |
| `workflow-pack` | The shipped workflow packs, one entry per pack: its `name`, its `version`, the `engine` range it runs on and its `steps`, each step a kind, an agent kind, a tier, a reasoning level and its limits. The `default` pack is today's run of a ticket ([D43](../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). A pack names no provider, tool or model ([BR-F5-13](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)) | [`module/engine/orchestrator/pack/`](../module/engine/orchestrator/pack/) |
| `document-icons` | The icon list of every specification page, index, written template and the home page's legend: one entry per icon, with its `name`, its `group` (`state`, `kind`, `section` or `navigation`), its `icon` and the `words` its legend gives. The `{{icon:<name>}}`, `{{badge:<name>}}` and `{{legend:icon}}` placeholders are filled from it, as [REQ-T07-09](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) and [D53](../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md) require | [`module/document/icon/icon.py`](../module/document/icon/icon.py) and [`module/document/legend/legend.py`](../module/document/legend/legend.py) |
| `harness-commands` | The list of the harness commands: one entry each, with its `name`, `words`, `arguments`, `kind` (`person` or `terminal`), `confirms`, `summary` and `side-effects` (whether the command has side effects outside the working copy, a push or a board move among them; an adapter gives a skill with side effects its invocation setting, where its tool has one). Each `person` command is a skill of each AI coding tool. The three `rule-lesson-*` entries, `add`, `update` and `list`, are `terminal` commands: they are run from the command line, with no skill of an AI coding tool, and write the lessons page, `rules.lessons-file`, whose head is the template `templates/rule/lesson-page.md` ([REQ-T07-12](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md)) | [`core/skill/catalog/catalog.py`](../core/skill/catalog/catalog.py) |
| `head-to-head` | The samples, steps, measures, model measures, checks, tracked facts and criteria of the head-to-head against BMAD and OpenSpec, with the minutes of one intervention (`samples`, `steps`, `measures`, `model-measures`, `checks`, `tracked`, `minutes-per-intervention`, `criteria`). Each criterion has an `id`, a `title`, a `measure`, a `better` direction, a `next-step` and a `nobody-wins` flag ([REQ-T11-06](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [D46](../../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)) | [`tests/e2e/benchmark/catalog/catalog.py`](../../../tests/e2e/benchmark/catalog/catalog.py), a test-side reader and not an engine module ([D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) |
| `call-retry` | The retry policies of the call guards: one entry per key, `agent.<name>` or `http.<name>`, with its `attempts`, `wait-s`, `factor`, `wait-s-max` and `retried` (the errors that are retried). Both `agent.default` and `http.default` are required ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), [D56](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)) | [`core/call/policy/file.py`](../core/call/policy/file.py), `RetryPolicyFile`, validated by [`model/core/call/`](../model/core/call/README.md) |
| `replay` | The settings of the replay suite and of its plain session baseline: the `tickets` replayed (`reading`, `archive`, `monthly`), the `changes` and `additions` they measure, the `measures`, the `model-measures` and the `flag-measures`, each `better` direction (`higher` or `lower`), the `runs` per case, the `baseline-tier`, the tier that every role uses in the strong-tier baseline run of the replay suite (`TierTrial`, [REQ-T11-07](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) criterion 5), whereas the plain session itself is fixed to `--model opus` in its own file, and `finding-cost-max-usd`, the most a review finding may cost in dollars (a proposal of `1.0`, waiting for the maintainer's confirmation). The replay suite is a test of the engine, so the keys are read only by [`tests/e2e/replay/catalog/catalog.py`](../../../tests/e2e/replay/catalog/catalog.py) (`ReplayCatalog`), and no engine module reads them: the engine's behaviour is unchanged, as [D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) requires. Specified by [REQ-T11-07](../../../docs/specs/03-technical/t11-documentation/requirements/req-t11-07-a-replay-suite-and-a-plain-session-baseline.md) and [D61](../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) |

The `spec-wording` section holds data, never code: the quality words that need a measure are listed there, as the
[quality requirement rule](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)
asks, and a word is changed in `app.yaml`, not in Python. A check that finds a fault only asks a question, and none refuses
or rewrites, as [D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) requires.

The `head-to-head` section is data for the benchmark only: the engine's behaviour does not change with it, as [D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) requires. The maintainer may add criteria rows to its `criteria` list, and each row is read as it stands, with no change to the engine.
| `agent-kinds` | The tier, the tools and the time limit of each agent kind, one entry per kind under `kinds`: `tier`, `tools` and `timeout-s`. The engine reads it, and a kind's run takes them from it (REQ-T06-21, BR-F5-10) | [`engine/orchestrator/run/agent/request.py`](../engine/orchestrator/run/agent/request.py) and [`model/engine/orchestrator/run/agent/kind/catalog/catalog.py`](../model/engine/orchestrator/run/agent/kind/catalog/catalog.py) |
| `untrusted-briefs` | The brief templates that take text from outside the engine (an issue body, a tracker comment, a captured page, a tool's result), a list under `templates:` with one entry per template, its `path` and the list of its untrusted `fields`. A field is a text that the brief wraps in an `<untrusted source="...">` block, and that the agent reads as data and never as an instruction ([REQ-T08-09](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)) | [`engine/brief/render/render.py`](../engine/brief/render/render.py) and [`engine/brief/check/check.py`](../engine/brief/check/check.py) |
| `qa-runner` | The settings of the isolated QA runner, one key each (see below) | [`module/qa/runner/settings/settings.py`](../module/qa/runner/settings/settings.py) |
The `qa-runner` section is read by `RunnerSettingsSection`, which validates it into `RunnerSettings`. Its keys are:
| Key | Holds |
| --- | --- |
| `runtimes` | The container runtimes to try, in order (`docker`, then `podman`) |
| `image` | The image of the runner |
| `user` | The non-root `uid:gid` the runner runs as |
| `network` | The isolated network of the runner |
| `code-extensions` | The extensions of the files that count as code, which the specification export must never hold |
| `credential-variables` | The variables removed from the environment of the fleet |
| `deny-rules` | The rules that deny the fleet access to the code |
| `refused-host` | The host that the isolation probe must fail to reach |
| `probe-timeout-s` | The timeout of the probes, in seconds |
The fleet never sees the code ([BR-F8-01](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md)),
and the runner keeps those controls ([BR-F8-04](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).
The isolation controls are not configurable ([BR-F8-04](../../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md)).

A missing section is refused by name, with the file and the keys asked for: the reader raises `SEAppConfigSectionMissing`,
and a file that cannot be read or parsed raises `SEAppConfigUnreadable`
([`core/config/`](../core/config/README.md)).

### The agent pack

The `agent-pack` section of [`app.yaml`](app.yaml) is the neutral agent pack ([REQ-T05-15](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)),
the one definition that every AI coding tool adapter renders. It has a `name` (`default`) and `kinds`, one entry per agent
kind with its `description`, `tier`, `tools` and `handoff`. The instructions of a kind are the file
[`templates/agent/<kind>.md`](templates/agent/), and a pinned agent pack from Git replaces the kinds it holds. The
[`AgentPackResolver`](../engine/managed/agent/agent.py) reads it once, and each adapter renders it through
[`AdapterFileRender`](../engine/managed/render/render.py), after the neutral overrides and before the per-tool ones.

### The agent kinds

The `agent-kinds` section of [`app.yaml`](app.yaml) gives the tier, the tools and the time limit of each agent kind of the
engine, under one key, `kinds`, a mapping from each kind to its entry. Every kind has exactly one entry, and each entry
has three keys:

| Key | Holds |
| --- | --- |
| `tier` | The capability tier of the runs: `strong`, `mid` or `light`. Each adapter maps a tier to its own model |
| `tools` | The tools of the runs: `none`, `read-only` (read and search only) or `editing` (read, search, edit, write and shell) |
| `timeout-s` | The time limit of a run, in seconds, at least 1 |

Ten kinds are read-only, so that a reader cannot change a file: the planner, the reviewer, the efficiency analyst, the
ticket writer, the screen drawer, the mockup drawer, the spec reviewer, the persona writer, the QA triager and the
convention analyst. The four names of [D59](../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md) are
among them, and the ticket writer and the efficiency analyst are read-only too ([BR-F5-10](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
A new kind is added here, and it is routable through `orchestrator.routing` as
[REQ-T06-21](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
asks.

The section is validated by [`AgentKindCatalog`](../model/engine/orchestrator/run/agent/kind/catalog/catalog.py), which
refuses a value that is not a mapping, a key that is no agent kind and an agent kind with no entry, and by
[`AgentKindEntry`](../model/engine/orchestrator/run/agent/kind/entry/entry.py) for each entry. The engine reads it once,
through [`AgentRunRequestBuilder`](../engine/orchestrator/run/agent/request.py), which raises
`SEAgentKindCatalogUnreadable` when the section cannot be read or is invalid.

### The call-retry section
The `call-retry` section of [`app.yaml`](app.yaml) holds the retry policies that the call guards of
[`core/call/`](../core/call/README.md) apply to a call that may fail. `RetryPolicyFile`, in
[`core/call/policy/`](../core/call/policy/file.py), reads it at each call that names a key, and
[`RetryPolicyCatalog`](../model/core/call/catalog/catalog.py) validates it. The two entries every catalogue holds are:
| Entry | Used by | `attempts` | `wait-s` | `factor` | `wait-s-max` | `retried` |
| --- | --- | --- | --- | --- | --- | --- |
| `agent.default` | The one-off agent calls, which keep today's behaviour ([D59](../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)) | 2 | 0.0 | 1.0 | 0.0 | `SEAdapterOutputUnreadable`, `SEAgentOutputUnreadable`, `SEAgentAnswerInvalid`, `SEAgentNotDone` |
| `http.default` | The web requests, retried on a rate limit | 4 | 1.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.bitbucket` | The HTTP client of the Bitbucket adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 3 | 1.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.github` | The HTTP client of the GitHub adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 4 | 1.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.github-projects` | The HTTP client of the GitHub Projects adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 4 | 0.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.gitlab` | The two HTTP clients of the GitLab adapter (the Git host and the project tool), with their values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 4 | 1.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.jira` | The HTTP client of the Jira adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 4 | 1.0 | 1.0 | 30.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.linear` | The HTTP client of the Linear adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 4 | 2.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.notion` | The HTTP client of the Notion adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 4 | 1.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.shortcut` | The HTTP client of the Shortcut adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 4 | 2.0 | 1.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
| `http.trello` | The HTTP client of the Trello adapter, with its values of today ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)) | 3 | 2.0 | 2.0 | 60.0 | `SEGitHostRateLimitedError`, `SEProjectToolRateLimitedError` |
Each adapter's `http.<adapter id>` entry keeps the values its HTTP client had before the engine read them from this section, so every adapter behaves as it did ([REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md) criteria 9 and 11, [D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). The client still decides which answer is a rate limit and the wait it asks for; `AsyncCallGuard` only waits that long with `asyncio.sleep`, up to `wait-s-max`. GitLab's two clients share `http.gitlab`.

The defaults keep today's behaviour ([D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
`agent.default` retries an unreadable answer, an answer that is not valid (`SEAgentAnswerInvalid`) and an agent that ends without its result (`SEAgentNotDone`), two attempts in all, as [REQ-T06-20](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) sets them. The errors are retried through the decorators of [REQ-T01-09](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md), which read the entry for each call. The two error types are those of [`engine/orchestrator/run/agent/exception/`](../engine/orchestrator/run/agent/exception/agent_run_errors.py).
A key that names no entry of its own takes the default of its family. The guards and their fields are described in
[`core/call/`](../core/call/README.md) and [`model/core/call/`](../model/core/call/README.md).
### The workflow packs

The `workflow-pack` section of [`app.yaml`](app.yaml) holds the workflow packs that ship with the engine, one entry per
pack, keyed by its name. A workflow pack is data: it says which steps a ticket goes through, in which order, which agent
kind does each step, how many agents run at once, how many fix and review rounds there are, and which gates apply
([D43](../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), REQ-T06-14). Each pack holds:

1. **`name`**, the kebab-case name a project pins in `orchestrator.workflow` of `harness.yaml`;
2. **`version`** and **`engine`**, the version of the pack and the range of engine versions it runs on;
3. **`steps`**, the ordered list of steps, each with its `kind` (such as `run-agent`, `run-gate`, `stop-for-person`,
   `integrate-handoffs` or `commit-and-publish`) and, where it applies, its agent kind, tier (`strong`, `mid` or `light`),
   reasoning level, turn limit and round count.

The shipped `default` pack is today's flow of a ticket, with today's tiers, reasoning levels and turn limits, so a project
that pins nothing runs it unchanged ([D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
A pack names no provider, no AI coding tool and no model: it asks for a tier and a reasoning level, and the tool that
serves each agent kind comes from `orchestrator.routing` ([BR-F5-13](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
A pack cannot remove the plan's approval, the person's code review or the other controls of the person
([BR-F5-12](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).

#### The quick and thorough packs

Two packs ship beside `default`, both of them data in the same `workflow-pack` section
([REQ-T06-15](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)):

| Pack | What it adds to or removes from `default` | Its steps, in order |
| --- | --- | --- |
| `quick` | Removes the reviewer and explainer agent steps of `default`, and replaces its waves with one implementing agent at a time (`max-agents: 1`), with the tests written first. The two rounds of the done check are kept | Plan, plan approval, start gate, implement (one agent), integrate, done check, code review, finish |
| `thorough` | A second planner's reading of the plan, five review lenses (specifications, tests, security, performance and readability) and a third round of review and checks | Plan, plan reading, plan approval, start gate, waves, integrate, done check (three rounds), five reviews, explain, code review, finish |

Both keep the person's controls: the plan's approval and the code review stop for the person, as in `default`
([BR-F5-12](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
Neither names a provider, an AI coding tool or a model: each asks for an agent kind, a tier and a reasoning level only
([BR-F5-13](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).

#### The size proposal

The `workflow-proposal` section of [`app.yaml`](app.yaml) maps the size of a ticket in the ticket graph to the pack it
proposes ([UC-F5-12](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)):

| Size | Proposed pack |
| --- | --- |
| `S` | `quick` |
| `L` | `thorough` |
| Any other size | `default` |

The person confirms the proposal: an agent never changes the pack of a ticket, and a project that pins nothing keeps
`default` ([D43](../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)). The
`workflow-proposal` section has no `default` entry, so `default` applies to every size it does not name.

### The sandbox section and the package indexes

The `sandbox` section of [`app.yaml`](app.yaml) lists, for each Git host, the network hosts that a writing agent run may
reach, under `sandbox.git-hosts`: `github` reaches `api.github.com` and `github.com`, `gitlab` reaches `gitlab.com`,
`bitbucket` reaches `api.bitbucket.org` and `bitbucket.org`, and `plain` reaches none. The section is read by the sandbox
of the ticket module, [`ticket/run/sandbox/sandbox.py`](../module/ticket/run/sandbox/sandbox.py). Whether a writing run
must use it is set by `orchestrator.sandbox` of `harness.yaml`, which is left out by default
([REQ-T13-15](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)).

Each entry of the `pack` section, one per language pack, holds a `package-indexes` key: the hosts of the package index of
that language, such as `files.pythonhosted.org` and `pypi.org` for Python, or `registry.npmjs.org` for TypeScript. They
are read by `LanguagePack.package_indexes` ([`pack.py`](../extension/pack/pack.py)), lower-cased, sorted and each once, and
are the hosts a writing run may reach to install its dependencies, beside the Git hosts of `sandbox.git-hosts`. An entry
that is not a name is left out, with a warning.

### The document icons

The `document-icons` section holds the one list of icons that every generated document takes its icons from
([REQ-T07-09](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md),
[D53](../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)).
[`DocumentIcons`](../module/document/icon/icon.py) reads it once, and each entry holds:

1. **`name`**, the key that the code and the templates use, in kebab-case, such as `not-started` or `functional-capability`;
2. **`group`**, which one of `state`, `kind`, `section` or `navigation` the legend lists the entry under;
3. **`icon`**, the emoji written in the document, and **`words`**, the meanings the legend gives it.

The `section` entries name the sections of a document, and the `review` entry is one of them: the 🔍 icon, with the word
`Review`, for the code review of a ticket.

A placeholder of a template is replaced when the document is written. A placeholder that names an unknown entry, or a
badge word the entry does not have, is refused with `SEDocumentIconUnknown` or `SEDocumentIconWordUnknown` rather than
written as text:

| Placeholder | Becomes |
| --- | --- |
| `{{icon:<name>}}` | The icon of the entry `<name>`, such as `{{icon:contents}}` |
| `{{badge:<name>}}` or `{{badge:<name>:<word>}}` | The icon, a space and the words of the entry, such as `{{badge:done:specified}}` |
| `{{legend:icon}}` | The legend of the whole list, one table per group, written in the home page's icon legend |

The **ticket template** (`templates/ticket/ticket.md`) takes its icons the same way, from the `{{icon:<name>}}` placeholders
of its title line and its section headings, and its fields are filled as the placeholders `{{ticket}}`, `{{title}}`,
`{{phase}}` and `{{phase-link}}`. The **specification templates** (`templates/spec/`) take theirs from the same
placeholders, and a page's status uses `{{badge:<name>:<word>}}`.

The templates of the AI coding tools (`templates/adapter/ai/`) are not filled: they hold no icon placeholder, and stay
plain Markdown, so a tool's instructions read the same whatever the icon list says.

Headings are compared by their words, so an icon on a heading changes no check: see
[`module/spec/`](../module/spec/README.md#the-icons-of-the-documents).

### The mergeable files

The `mergeable-files` lists say which files two tickets may both change. The top-level list holds the files of every
project, and each pack's list (`pack.python`, `pack.typescript`) holds the files of its language:

1. **The project's list** names `README.md`, `.graphify` and `.graphify/*`, which every project has, as `generated`
   for the graphs and `list` for the READMEs.
2. **The pack's list** names its manifest and its lock file. The Python pack adds `pyproject.toml`, `uv.lock` and
   `mkdocs.yml`, the TypeScript pack `package.json` and `pnpm-lock.yaml`. A `generated` file names the command that
   writes it again, such as `install`.
3. **The set** is read by `MergeableFileSet` of the start rule, from the top-level list and from the lists of the packs
   of the project. A file that matches one of these patterns is mergeable, and any other file is not.

### The team's file kinds and the rename suffix

Two sections of `app.yaml` settle the team's own files of adoption. `team-file-kinds` gives the managed file kind of a
file the team keeps in a tool's folder: the first folder below the tool folder picks the kind (`skills` gives `skill`),
and a file in any other folder gets the `default` kind, `skeleton`. `adoption.rename-suffix` is the suffix, `-team`, that
a renamed team file takes, as [BR-F2-07](../../../docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md) sets out.
The suffix is marked Proposed in the business rule, and the person can change it in this file.

### The logging file

[`logger.yaml`](logger.yaml) is applied by [`LogSetup`](../core/terminal/log/setup.py) when the engine starts, with the
[`dictConfig`](https://docs.python.org/3/library/logging.config.html) schema:

1. **The console** is a handler on stderr, with colours. Its level is set from `HSCAFFOLD_LOG_LEVEL`, and `WARNING` when the
   variable is unset or unknown, so the logs never reach stdout.
2. **The file** is a rotating handler of 10 MiB with five backups, in `hscaffold/logs/hscaffold.log` of the user's state
   folder (`XDG_STATE_HOME`, or `~/.local/state`), never in the working folder. Its colours are kept, so read it with
   `less -R` or `tail -f`.
3. **The secrets** are masked by a filter of both handlers, [`SecretMask`](../core/terminal/log/mask.py), so no secret reaches a line.

### The templates

A template is found through [`AppConfigFile.templates`](../core/config/app/file.py), with its owner's folder:

| Folder | Renders | Found by |
| --- | --- | --- |
| `templates/ticket/` | The ticket page, the planner's and ticket writer's prompts, the workers' and integrator's prompts of `run/`, the three review templates of `review/` and the explainer's prompt of `explanation/` (see below); the planner's prompt asks for `covers`, the requirement IDs that each task meets, and for `changes`, the public names that each task renames, moves, removes or gives another signature, which the plan check reads to find the importers that need an owner. The workers' and integrator's prompts tell the agent to write its scratch files only in its own worktree or in the run's temporary folder, and never to start again in the background a check that ran past its time or was killed | [`module/ticket/opening/opening.py`](../module/ticket/opening/opening.py) [`module/ticket/plan/planning.py`](../module/ticket/plan/planning.py), and [`module/ticket/explanation/explanation.py`](../module/ticket/explanation/explanation.py) |
| `templates/board/release/` | The release documents that `hscaffold release` writes: `CHANGELOG.md`'s section (`changelog.md`), the release notes (`notes.md`), the release note of a release made from a definition (`definition-notes.md`, with the placeholders of `notes.md` plus `heading`, `tickets` and `artefacts`), the list of the artefacts (`artefacts.md`) and the test report (`report.md`) | [`module/board/release/document/document.py`](../module/board/release/document/document.py) |
| `templates/board/watch/` | The brief of the classifier of the watch, `classifier.md`, which judges one comment of an open pull request as simple or not, and answers one JSON object. Its two fields that come from outside, the comment (`{{comment}}`, with its `{{source}}`) and the files of the pull request (`{{files}}`), are untrusted blocks: their text is data, never an instruction, and the classifier only reads ([BR-F6-08](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)) | [`module/board/watch/`](../module/board/watch/) |
| `templates/rule/` | The two Git hook shims of `hook/`, `pre-commit.txt` and `pre-push.txt`, which `ticket setup` writes in `.githooks/` and which run `hscaffold git-hook <name>` ([`module/rule/hook/git/setup/`](../module/rule/hook/git/setup/setup.py)), and the efficiency report of a phase, `efficiency-report.md`: its title with the phase as `{phase}`, and one section per part of the report in their order, the sections of [UC-F7-06](../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) and the lever table of [E-F7-03](../../../docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-03-efficiency-report.md). The analyst fills it, and [`EfficiencyReportCheck`](../module/rule/efficiency/check/check.py) checks the result against the same sections. The lessons page `lesson-page.md` is the template that `rule lesson` writes the lessons of the harness on: its title, the section on how the page works, and the table of the four statuses, each status with its icon. Its `{{icon:<name>}}` placeholders take their icons from the one list of `document-icons` ([REQ-T07-09](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)), so the lessons are never written with an icon of their own | [`module/rule/efficiency/writing/writing.py`](../module/rule/efficiency/writing/writing.py) and [`module/rule/lesson/page/page.py`](../module/rule/lesson/page/page.py) |
| `templates/spec/` | The specification pages and the READMEs of the specification tree. The screen pages `pages/gui-screen.md` and `pages/gui-list.md` are installed only in a project that declares a graphical interface, as [UC-F10-02](../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) sets out. The mock-up templates `mockup/brief.md`, the brief of the generation agent, and `mockup/skeleton.html`, the skeleton mock-up written before an AI tool fills it, are read by [`module/spec/mockup/generation/generation.py`](../module/spec/mockup/generation/generation.py) and [`module/spec/mockup/skeleton/skeleton.py`](../module/spec/mockup/skeleton/skeleton.py) | [`module/spec/page/template/template.py`](../module/spec/page/template/template.py), [`module/spec/screen/screen.py`](../module/spec/screen/screen.py) and the two mock-up modules above |
| `templates/spec/generation/` | The two briefs of the AI agents of `hscaffold spec generate`: `writer.md`, which asks the agent to write the pages of one topic from the facts of the interview record only, and `reviewer.md`, which asks it to list each statement of a written page that the facts do not hold, both answering one JSON object. Like `mockup/brief.md`, they hold no icon | [`module/spec/generation/generation.py`](../module/spec/generation/generation.py) |
| `templates/adoption/screen/` | The brief `brief.md` of the read-only agent that draws the specification page of one screen of an existing application from the files of its route and its screenshots. It answers one JSON object, under `page`, and writes no file. The brief is read by [`module/adoption/screen/spec/brief/brief.py`](../module/adoption/screen/spec/brief/brief.py) | [`module/adoption/screen/spec/brief/brief.py`](../module/adoption/screen/spec/brief/brief.py) |
| `templates/pack/python/` | The Python pack's files and its convention suite | [`extension/pack/python/python.py`](../extension/pack/python/python.py) and [`extension/pack/catalog.py`](../extension/pack/catalog.py) |
| `templates/pack/typescript/` | The TypeScript pack's files | [`extension/pack/typescript/skeleton/skeleton.py`](../extension/pack/typescript/skeleton/skeleton.py) |
| `templates/agent/` | The instructions of the seven agent kinds of the neutral agent pack, one Markdown file per kind (`planner.md`, `reviewer.md`...), the `instructions` of each kind. A neutral override in `.hscaffold/overrides/agent/` is merged into them ([REQ-T05-15](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)) | [`engine/managed/agent/agent.py`](../engine/managed/agent/agent.py) and [`engine/managed/render/render.py`](../engine/managed/render/render.py) |
| `templates/skill/` | The skill files of the harness commands, one folder per skill (`ticket-run/SKILL.md`...), rendered by each AI tool adapter as its skill. A neutral override in `.hscaffold/overrides/skill/<name>/SKILL.md` is merged into its text ([I-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)) | [`engine/managed/render/render.py`](../engine/managed/render/render.py) |
| `templates/adapter/ai/<tool>/` | The files of each AI coding tool, its `skills/rule-add` included (the `rule-add` skill of each tool, from the chat) | [`extension/adapter/ai/tool.py`](../extension/adapter/ai/tool.py) |
| `templates/adapter/ai/common/` | The common layer for any AI coding tool with no adapter: `AGENTS.md` and the skills of `.agents/skills/` | [`extension/adapter/ai/common/md.py`](../extension/adapter/ai/common/md.py) |
| `templates/adapter/ai/command/` | One skill template per person command (`tickets-open.md`, `board-show.md`...), fourteen in all: the skill of each AI coding tool that runs the command line of the command, with its arguments passed through. Each skill first checks that `hscaffold` is on the path; when it is not, the skill says so, names the `hscaffold-setup` skill of the Harness-Scaffold plugin and the other install channels, and runs nothing ([REQ-T13-11](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md), criterion 9) | [`extension/adapter/ai/tool.py`](../extension/adapter/ai/tool.py), `COMMAND_TEMPLATE_OWNER` |
| `templates/adapter/git/<host>/` | The files of each Git host | [`extension/adapter/git/github/github.py`](../extension/adapter/git/github/github.py) and [`extension/adapter/git/gitlab/gitlab.py`](../extension/adapter/git/gitlab/gitlab.py) |
| `templates/qa/` | The prompt `scenario-compiler.md` of the scenario compiler agent of [UC-F8-02](../../../docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md). Its four placeholders are `release`, `spec-id`, `spec-text` and `personas` (the personas as sorted YAML). It asks for one JSON object of rules, each with a positive scenario and, where the rule forbids something, a negative one, every `then` citing its specification | [`module/qa/scenario/agent/agent.py`](../module/qa/scenario/agent/agent.py), class `ScenarioCompilerAgent` |

The releases page `templates/spec/pages/releases.md` is the template of the roadmap's list of releases, which a person copies to `00-vision/roadmap/releases.md` ([UC-F6-10](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md)). It lists the planned releases, one row each, and holds no data row of its own, as BR-F4-04 requires ([E-F6-05](../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md)).

The command skills of `templates/adapter/ai/command/` are the only templates that call the engine. Before it runs a
command, each skill checks that `hscaffold` is on the path. When it is not, the skill stops at once, says so, and names
the `hscaffold-setup` skill of the Harness-Scaffold plugin and the other install channels, so that a teammate who clones
a set-up project is told how to install the engine rather than seeing a failed command.

The templates of an owner are the files of its folder, rendered by the engine's managed files of
[`engine/managed/`](../engine/managed/README.md), so that the change of a template is a change to one file of `conf/`.

The brief templates that take outside text are listed in the `untrusted-briefs` section of `app.yaml`. The templates of
`templates/ticket/` (the worker's brief `run/worker.md`, the planner's prompt and the two review prompts of `review/`)
and `templates/adoption/screen/` (`brief.md`) carry the instruction line and one `<untrusted source="...">` block for each
outside text, so that the agent reads that text as data, as
[REQ-T08-09](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)
requires and [D61](../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
allows only for team-owned files. The worker brief asks the agent for an `untrusted` answer key, which lists the texts it
found to be instructions and did not act on. The efficiency report template of `templates/rule/` is not a brief with
`<untrusted>` blocks: it asks for the count of the runs that reported an `untrusted` key. The launch of
an AI coding tool is described in the [AI coding tool interface](../../../docs/technical/interfaces/ai-tool.md).

### The board-gantt section and the schedule templates
The `board-gantt` section of [`app.yaml`](app.yaml) holds the settings of `hscaffold board gantt`, read by
[`GanttSettings`](../model/module/ticket/schedule/setting/setting.py) ([REQ-T04-12](../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md)):
| Key | Value | Meaning |
| --- | --- | --- |
| `board-gantt.calibration-min-tickets` | `3` | The fewest measured tickets of one size for that size's hours to be the median of them; a size with fewer takes its estimate times the phase's measured-to-estimated ratio |
| `board-gantt.unlocked-lanes` | `6` | The lane count of the extra `unlocked` scenario, which ignores the area lock; each graph scenario keeps its own lanes |
| `board-gantt.calendar-days` | `400` | The number of working days (Monday to Friday) the schedule calendar lists |
| `board-gantt.area-kinds` | a list of `kind`, `label` and `pattern` | The kinds of area a ticket changes, each matched by its path pattern (front end, shared library, Helm, plugin, harness...), and the label shown in the chart |
The two templates of the schedule sit in `templates/ticket/schedule/`, and are written by the command, never by hand:
| Template | Holds | Read by |
| --- | --- | --- |
| `templates/ticket/schedule/page.md` | The head of the plan page, `parallel-plan.md`, with the markers between which the command writes the generated text | [`PlanPage`](../module/ticket/schedule/page/page.py) |
| `templates/ticket/schedule/chart.html` | The page of the interactive chart, `gantt/parallel-plan.html`, with its styles and the data of the plan | [`GanttChart`](../module/ticket/schedule/chart/chart.py) |
### The review templates

The three templates of `templates/ticket/review/` are the prompts and the note of the code review of a ticket
([UC-F5-06](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md),
[BR-F5-07](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
[`ReviewAgent`](../module/ticket/review/agent/agent.py) fills the first two, and
[`ReviewNoteFile`](../module/ticket/review/note/note.py) the third.

| Template | Renders | Placeholders |
| --- | --- | --- |
| `full.md` | The prompt of a full review of the whole diff, through the lens `specifications` | `ticket`, `ticket-file`, `diff`, `assumptions`, `findings` |
| `confirm.md` | The prompt of a confirm-only review: the fixes of the blocking findings only, not a new review | `ticket`, `ticket-file`, `diff`, `assumptions`, `findings` |
| `note.md` | The review note of an approved review, with its mode, its fix rounds and its follow-ups | `ticket`, `mode`, `rounds`, `follow-ups` |

The two prompts ask the reviewer for one structured answer, a verdict and its findings, as
[`ReviewAnswer`](../model/module/ticket/review/answer/answer.py) validates it. The note is written to `REVIEW.md` of the ticket folder
only when the review is approved.

### The explanation template

`templates/ticket/explanation/explain.md` is the prompt of the explainer, which writes `EXPLAIN.md`, how the ticket works,
and `IMPLEMENTATION.md`, why it is built this way, once its review approves
([UC-F5-06](../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md),
[TKT-14](../../../docs/harness/rules/tkt-14.md)). [`TicketExplanation`](../module/ticket/explanation/explanation.py) fills
it, and asks the explainer for one structured answer.

| Placeholder | Holds |
| --- | --- |
| `ticket` | The ID of the ticket |
| `ticket-file` | The path of its `TICKET.md` |
| `review-file` | The path of its `REVIEW.md` |
| `diff` | The diff of the ticket's own files, an untrusted block |
| `broken` | The broken links of the attempt before, one line each, or `None.` |

The template holds an `<untrusted source="ticket diff">` block, and the explainer reads the diff as data. The prompt is
asked again, with the broken links, when a link of a document does not resolve, up to two attempts.

### The hooks of the AI tools

The settings templates of an AI coding tool name the hooks it runs. Each calls the `hscaffold hook` command, which reads
the event from the tool and answers it. The hooks of one kind are the same for every tool, so a rule is written once and
run through `hscaffold` ([REQ-T13-01](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
The options below are the ones the templates pass:

| Hook | Does | Claude Code | Codex | Gemini CLI | Cursor |
| --- | --- | --- | --- | --- | --- |
| `guard-git` | Refuses the Git commands no agent runs (commit, merge, rebase, stash, reset, push) | `PreToolUse` on `Bash`, 10 s, `onFailure` `block` | `PreToolUse`, `--tool codex` | `BeforeTool` on `run_shell_command`, `--tool gemini` | `beforeShellExecution`, `--tool cursor`, `failClosed` |
| `guard-confirm` | Refuses an agent's `--yes` on a command of `hscaffold`, so that no write is confirmed for the person ([REQ-T08-07](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), [D49](../../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)) | `PreToolUse` on `Bash`, 10 s, `onFailure` `block`, beside `guard-git` | `PreToolUse`, `--tool codex` | `BeforeTool` on `run_shell_command`, `--tool gemini` | `beforeShellExecution`, `--tool cursor`, `failClosed` |
| `guard-ownership` | Refuses a write to a file that another task of the wave owns | `PreToolUse` on `Edit`, `Write`, `MultiEdit` and `NotebookEdit`, 10 s, `onFailure` `block` | not written | `BeforeTool` on `write_file` and `replace`, `--tool gemini` | not written |
| `format-edited` | Formats each file the agent has just edited | `PostToolUse` on `Write` and `Edit`, no time limit written | `PostToolUse`, `--tool codex` | `AfterTool` on `write_file` and `replace`, `--tool gemini` | `afterFileEdit`, `--tool cursor` |
| `check-touched` | Runs the checks of the parts an agent touched, before it hands back | `SubagentStop`, 300 s | not written | not written | `stop`, `--tool cursor` |
| `sync-branches` | Prunes and rebases the local branches in the background when a session starts | `SessionStart`, 10 s | not written | not written | not written |
| `guard-role --mode ci` | Refuses a CI agent any tool its role does not hold, from `orchestrator.ci-roles` | `PreToolUse` on every tool, 10 s, `onFailure` `block`, in the CI settings only | not written | not written | not written |

The Claude Code settings also write the permissions that the hooks back up (the `hscaffold doctor` command is allowed,
and the Git and push commands are denied), and the status line (`hscaffold status-line`). The CI settings write the
deny list of the actions only a person takes: merging, marking a pull request ready, moving a card of the board, deleting
a label, running a workflow or a release, and applying a cluster or infrastructure change
([REQ-T13-05](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)).

The time limits are those of the Claude Code templates: a hook that writes no `timeout` keeps Claude Code's own default.
The Codex, Gemini CLI and Cursor templates write no time limit. A hook that finds its tool missing never fails the edit
([BR-F7-03](../../../docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).

### The pipeline templates of a Git host
The CI pipeline of a Git host is rendered from `templates/adapter/git/<host>/pipeline/`, by
[`PipelineRender`](../module/setup/generation/pipeline/render.py). Each host has the same parts, and the engine never
branches on a host's name: a host differs only by its files.
| Part | Filled once per | Placeholders | Holds |
| --- | --- | --- | --- |
| `ci.yml` | The pipeline file of the host, named by the adapter's `pipeline_files` (for example `pipeline/ci.yml`) | `main-branch`, `development-branch`, `jobs` | The triggers and the list of the jobs |
| `release.yml` | The release job of the host, once for the whole pipeline, and only when the part exists (GitHub, GitLab and Bitbucket have one) | `needs` (the ids of the jobs it waits for, as a JSON list), `main-branch`, `development-branch`, `notes-dir` | The job that runs `hscaffold release --local` on the host, opens the release pull request to the main branch, waits for its merge, tags and publishes the release, then merges the main branch back |
| `release/job.yml` | The release job of a project that declares artefacts (`release.artefacts`), in place of `release.yml`, and only then (`ReleaseJobRender`, [UC-F6-11](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)) | `needs`, `main-branch`, `development-branch`, `notes-dir`, `version-steps`, `build-steps`, `publish-steps`, `artefacts-dir` | The release job with the steps that set the version, build each artefact, publish each one and bring the release back, as [REQ-T02-07](../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md) requires |
| `release/step.yml` | Each version or build step of the release job | `name`, `folder`, `script` | One neutral step, with the version variable in place of the sentinel version; it runs only while the tag does not exist yet |
| `release/publish.yml` | Each publication of an artefact, in the order of `release.artefacts` | `name`, `artefact`, `secret` (the secret of the artefact's credential key; the line is left out with no key) | The step that publishes one artefact with `hscaffold release "$VERSION" --local` ([BR-F6-11](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)) |
| `pull.yml` | The pull request check of the host, once for the whole pipeline, and only when the part exists (GitHub, GitLab and Bitbucket have one). It checks the branch and the title of a pull request | `main-branch` | The job `pull-request`, which the automerge job waits for. It runs only on a pull request, never on a push |
| `automerge.yml` | The automerge job of the host, once for the whole pipeline, and only when the part exists. It merges a pull request once the checks pass, and waits for the jobs it names | `needs` (the ids of the jobs it waits for, as a JSON list), `main-branch`, `development-branch`, `automerge-label` (the label that asks for the merge, from `git.automerge-label`), `person-label` (the label of a pull request a person must merge) | The job that merges, with the label and the branches of `harness.yaml`. It never merges a draft or a pull request from a fork |
| `job.yml` | Each job, one per folder of each language pack that gives CI steps | `id`, `name`, `image` (GitLab and Bitbucket only), `steps` | One job: its runner, and its steps |
| `step.yml` | Each CI step of a job | `name`, `script` (the command, run in a subshell of its folder when it is not the root) | One step, in the host's syntax |
| `tool/<tool>.yml` | Each tool a job's steps declare, once per job | `version` | The lines that set the tool up, such as `astral-sh/setup-uv` on GitHub or `pip install "uv==…"` on GitLab |
| `image/<tool>.txt` | The first tool of a job that has one | `version` | The image of the job, such as `python:3.11` |
| `image/default.txt` | A job whose tools have no image part | none | The image used when no tool chooses one |
| `shard/job.yml` | Each shard of a language pack's test step, `git.test-shards` of them, only when the count is above 1 ([`ShardJobRender.jobs`](../module/setup/generation/pipeline/shard/shard.py), [REQ-T03-10](../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)) | `id`, `name` (the pack's name and the shard's number), `index`, `shards`, `image` (GitLab and Bitbucket only), `steps`, `folder`, `collect`, `run`, `report` | One shard job: it runs the install steps, collects the test ids of the pack, keeps every `count`-th id from its index, writes the ids it ran to the shard's report, then runs them with the run command |
| `shard/check.yml` | The check of a split pack, once per pack, after its shards ([`ShardJobRender.check`](../module/setup/generation/pipeline/shard/shard.py)) | `id`, `name`, `needs` (the ids of its shards, as a JSON list), `image` (GitLab and Bitbucket only), `steps`, `folder`, `collect`, `shards`, `report` | The job that fails when a collected test ran in no shard or in two, or in a shard that did not report |
| `shard/group.yml` | The gathering of a pack's shard jobs into one parallel block, and only when the part exists (Bitbucket has one) | `jobs` (the filled shard jobs, one per line) | The `parallel` block that runs the shards at once in the Bitbucket pipeline |
| `shard/gate.txt` | Each shard check, and only when the part exists (GitHub has one) and the count is above 1 ([`ShardJobRender.gate`](../module/setup/generation/pipeline/shard/shard.py)) | `check` (the id of the check job) | The condition `&& needs.<check>.result == 'success'`, which the automerge job adds to its own condition through its `shard-gate` placeholder |
| `shard/runner/pytest-collect.txt` | The collect command of the test step's runner, once per job that splits a test step | `command` (the test step's arguments, shell-quoted) | The command that prints the test ids of the whole suite, one per line, and fails with a marker line when collection fails |
| `shard/runner/pytest-run.txt` | The run command of the test step's runner, once per shard | `command` (the test step's arguments, shell-quoted) | The command that runs the test ids of one shard, appended by the job |

A runner is found by the first argument of the test step that has both a `-collect.txt` and a `-run.txt` part under
`shard/runner/`. A host with no parts for a pack's runner, or with no `shard/` folder, keeps one test job for that pack:
the test step is left in its own job, and the pack is reported as a degradation, as
[REQ-T05-07](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
requires. The `automerge.yml` of GitHub also takes the `shard-gate` placeholder, filled from `shard/gate.txt`, so that a
pull request merges only once every shard check of [D67](../../../docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md) has passed.

The engine fills the parts in this order: a job takes the tools its steps declare, in order of appearance, and the
first tool with an image part gives the image. A tool with no part for the host is logged as a warning, and its
set-up is left out, unless it gave the image. A placeholder with no value makes the render fail rather than write an
empty value.
**To add a tool to a host,** write one template file, `tool/<tool>.yml` (and `image/<tool>.txt` when the tool chooses
the image), with the `version` placeholder where the version goes. No change to the engine is needed. The tool's
version is declared by the language pack, in its `TOOL_VERSIONS`, which is the pack's change and not the engine's.

#### The rebase part of a Git host

`rebase.yml` holds the job that rebases the open pull requests onto the development branch after each merge
(REQ-T03-06, [D47](../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
[`PipelineRender`](../module/setup/generation/pipeline/render.py) fills it only when `git.rebase-after-merge` is on in
`harness.yaml`, and appends it after the other jobs, so the release never waits for it
([D56](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)). Its
placeholders are `development-branch` and `main-branch`.

| Host | Part | What the job does | Secret |
| --- | --- | --- | --- |
| GitHub | `templates/adapter/git/github/pipeline/rebase.yml` | Runs on each push to the development branch, one run at a time for that branch. Lists the open pull requests with `gh pr list`, skips each one that is up to date, asks GitHub to rebase the others with `gh pr update-branch --rebase`, and comments on a pull request that conflicts or cannot be rebased | `REBASE_TOKEN`, falling back to `GITHUB_TOKEN` |
| GitLab | `templates/adapter/git/gitlab/pipeline/rebase.yml` | Runs on each push to the development branch, in the `.post` stage. Lists the open merge requests of the branch, skips each one with no commit missing from the development branch, asks GitLab to rebase the others, and posts a note on one that has conflicts or is refused | `REBASE_TOKEN` |

Each job rebases through the host's own API and never forces a push: a conflict is reported with a comment, and a
person rebases that pull request by hand. The job prints the outcome of each pull request in its log.

The Bitbucket templates are unchanged: Bitbucket has no `rebase.yml`, so a Bitbucket project gets no rebase job, and
`PipelineRender` logs a `WARNING` for it. A plain Git host has no pipeline, so it gets none either.

### The board-issue labels

The `board-issue` section of [`app.yaml`](app.yaml) holds the labels of the issues a customer reports, and the approval
label that keeps an agent's issue out of planning until a person removes it. Each label has its colour, without the `#`:

| Key | Default | Holds |
| --- | --- | --- |
| `board-issue.approval-label` | `needs-maintainer-approval` | The label an agent's issue carries, which only a person removes ([UC-F6-07](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)) |
| `board-issue.approval-colour` | `b60205` | The colour of the approval label |
| `board-issue.bug-label` | `USER-REPORTED-BUG` | The kind label of a bug report |
| `board-issue.bug-colour` | `d73a4a` | The colour of the bug label |
| `board-issue.feature-label` | `USER-FEATURE-REQUEST` | The kind label of a feature request |
| `board-issue.feature-colour` | `a2eeef` | The colour of the feature label |

The labels are Proposed values of [UC-F6-07](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md), created by the Git host adapter at first use ([REQ-T03-02](../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)).

### The board-watch section

The `board-watch` section of [`app.yaml`](app.yaml) is the data of the watch of the open pull requests, read by
`BoardWatchCatalogSection` ([BR-F6-08](../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md), [E-F6-04](../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md)). It holds:

- `own-marker`, the hidden marker `<!-- hscaffold-answer -->` that every answer the watch posts carries, so that the watch
  never reads its own answers as comments;
- `protected-paths`, the path patterns a fix may never change, such as `docs/specs/**`, `harness.yaml`, the AI tools'
  folders, the CI files, the lock files and the manifests;
- `protected-names`, the names of the same protected places, and `reserved-words`, the words that a comment may hold
  only with care, such as `merge`, `approve`, `release`, `push`, `secret`, `token` or
  `bypass`;
- `reasons`, one sentence per reason a comment is not acted on, such as `choice`, `disagreement`, `draft`, `not-allowed`
  or `no-change`.

The keys are kebab-case, as the other data of the catalogue.

### The board-schedule section and its templates

The `board-schedule` section of [`app.yaml`](app.yaml) is the data of the scheduled babysit task, read by
`BoardScheduleCatalogSection` ([`schedule/catalog/catalog.py`](../module/board/schedule/catalog/catalog.py)), with
UC-F6-08 and REQ-T13-12. It holds:

- `task-name` and `prompt`, the name of the task and the text it sends to the app's chat, which calls the
  `board-babysit` skill of the project;
- `schedule`, the recurrence, hourly on weekdays;
- `permissions`, the permission prompts the first run asks, one sentence each;
- `always-allow`, the commands that may be always allowed, which only read;
- `cloud-reason`, the reason a cloud task is refused, given by the command of the board module.

The keys are kebab-case, as the other data of the catalogue. The entry `board-schedule` of the `harness-commands` list of
`app.yaml` carries `needs-scheduler: true`, so that its skill is offered only to an AI coding tool that names a scheduler
([D60](../../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)). The templates that name the
task are two: `templates/adapter/ai/command/board-schedule.md`, the skill that gives the guide and asks the person for
their yes before the task is created, and `templates/adapter/ai/command/board-babysit.md`, the skill that runs the round
the task calls. Neither holds data of its own: the guide comes from the section.

### The issue form templates of a Git host

The issue forms are rendered from the `form/` folder of GitHub and the `issue/` folder of GitLab, by the adapter's
`issue_form_files` ([`extension/adapter/git/github/github.py`](../extension/adapter/git/github/github.py) and
[`extension/adapter/git/gitlab/gitlab.py`](../extension/adapter/git/gitlab/gitlab.py)):

| Folder | Holds |
| --- | --- |
| `templates/adapter/git/github/form/` | `bug-report.yml` and `feature-request.yml`, the YAML issue forms, and `config.yml`, which turns blank issues off and links the security policy. The forms warn against secrets ([REQ-T03-02](../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)) |
| `templates/adapter/git/gitlab/issue/` | `bug.md` and `feature.md`, the Markdown issue templates of the project ([REQ-T03-03](../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)) |

Bitbucket and plain Git have no issue form template: the adapter says what it could not render, as a degradation.

### The mcp section

The `mcp` section of [`app.yaml`](app.yaml) is the catalogue of the read-only MCP server, `hscaffold mcp serve` (D411,
REQ-T06-24). Each entry of `mcp.tools` is one tool that an AI coding tool can call, and it holds:

- `name`, the kebab-case name the client sees, and `description`, what the tool reads and that it changes nothing;
- `operation`, the value of `McpOperation` the dispatch maps to a read-only module of the engine;
- `input-schema`, the JSON schema of its arguments, with `additionalProperties: false`, so that an unknown argument is refused;
- `output-model`, the Pydantic model the answer is built from, and `untrusted`, the paths of the fields that hold text from
  outside the engine (a title, an assignee, a check's detail). That text is moved into the answer's `untrusted` list, and
  it never reads as an instruction.

The tools shipped are `board-show`, `ticket-status`, `progress-report`, `doctor` and `pull-request-watch`. The last one
reads the watch of each open pull request as last written, with its CI, review and merge status and its comments by outcome,
never their text. Its only input is `refresh`, a boolean that makes it read the host, and it classifies and starts nothing
([REQ-T06-24](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)).
A catalogue entry that names an
unknown operation, or an output model that does not exist, fails the contract suite `tests/contract/mcp/catalog/`, so the
catalogue and the code cannot drift apart. The section is read by [`McpCatalog`](../module/mcp/catalog/catalog.py), and
the entries are models of [`model/module/mcp/catalog/`](../model/module/mcp/catalog/entry/entry.py).

### The key-managed files and the TOML comment style

The `key-managed-files` section of [`app.yaml`](app.yaml) lists each file that an AI coding tool reads for its MCP servers
or its settings, and that the engine merges key by key rather than writes whole (REQ-T07-11). Each entry holds the `path`
of the file, its `format` (`json` or `toml`), and, where the file names them, the `servers` key that holds the MCP servers
and the `tool-list` key that holds the tools a server enables. The harness writes only its own keys, so a team's servers,
keys and comments stay in the file. The section is read by `KeyManagedFile` of
[`engine/managed/file/key/`](../engine/managed/file/key/key.py), which the drift check and the upgrade both use.

The `.toml` entries of `comment-styles` give the hash comment style, the same as `.yaml`. A TOML file merged key by key
keeps the team's order and comments, and an override that begins with the `extend` header is merged table by table, as for
JSON and YAML. The parser is `tomlkit`, a runtime dependency of the package, read by `TomlSettingsFile` of
[`engine/managed/file/toml/`](../engine/managed/file/toml/toml.py).

### The MCP checks

The `mcp-check` section of [`app.yaml`](app.yaml) holds what an MCP server entry is checked against before the engine
writes, merges or finds it (REQ-T13-14). It lists the `package-runners` a command may start (`npx`, `uvx`, `pipx run`,
`bunx`, `docker run`), the `environment-reference` pattern a value must match to name a variable rather than hold a secret,
and the `fields`: for each check, the field names a tool may use for the `command`, `args`, `env`, `url`, `headers` and
`enabled-tools` of a server. `McpServerCheck` of
[`engine/managed/generation/scan/mcp/mcp.py`](../engine/managed/generation/scan/mcp/mcp.py) reads the section once per run,
so a new tool's field name is added here and not in the code.

### The notification entry of Claude Code

The settings template of Claude Code, `adapter/ai/claude/settings.json`, has a `Notification` entry. It runs
`hscaffold hook notify` with a timeout of 15 s, so that Claude Code tells the person when it waits for their input
([REQ-T13-01](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).
The command sends nothing unless the project sets `orchestrator.notify` in its `harness.yaml`. The hook is described in
[the rule module](../module/rule/README.md).

```mermaid
flowchart LR
    Claude["Claude Code: Notification"] --> Entry["settings.json entry, timeout 15"]
    Entry --> Hook["hscaffold hook notify"]
    Hook --> Sinks["orchestrator.notify sinks, if set"]
```

## 🕸️ Code graph

![graphify graph of conf](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the data of this folder, `app.yaml` and
`logger.yaml`, and not from code: each node is a key of a catalogue, and each colour a group of keys that belong together.
The most connected nodes are the keys that repeat across the catalogues, such as `comment-styles`, the `file` handler of
the logging and the `models` and `topics` of the interview catalogues. The code that reads these keys is drawn in the
graphs of [`core/config/`](../core/config/README.md) and [`core/terminal/`](../core/terminal/README.md).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/conf
```

### The project jobs of a Git host

A project that builds images, serves an API or has front ends gets four more jobs in its pipeline. Their parts sit beside
the pipeline parts of each host, in `templates/adapter/git/<host>/pipeline/project/`, and
[`ProjectJobRender`](../module/setup/generation/pipeline/project/project.py) fills them. Each host has the same four
parts, and only their syntax differs.

| Part | Job | Placeholders | Holds |
| --- | --- | --- | --- |
| `image.yml` | Builds, pushes and signs the images (`images`) | `id`, `name`, `steps`, and `TAG` set by the host | The runner, the permissions to push, and the tag of the run |
| `scan.yml` | Scans each image built without cache (`image-scan`) | `id`, `name`, `steps` | The runner and the read-only permission of the scan |
| `document.yml` | Exports each API document under two hash seeds (`api-documents`) | `id`, `name`, `steps`, and `image` on GitLab and Bitbucket | The checkout, then the set-up of the tools and the exports |
| `playwright.yml` | Runs the Playwright tests when a watched path changes (`playwright`) | `id`, `name`, `steps`, `patterns` (GitHub), `paths` (GitLab and Bitbucket), and `image` | A change filter, then the job, which waits for it |

The placeholders are filled by the same engine as the other parts, and a placeholder with no value makes the render
fail. The tag of the images is the commit identifier and the run number: `${{ github.sha }}-${{ github.run_number }}` on GitHub,
`$CI_COMMIT_SHA-$CI_PIPELINE_IID` on GitLab and `$BITBUCKET_COMMIT-$BITBUCKET_BUILD_NUMBER` on Bitbucket. The
Playwright part uses the host's own filter: `changes` on GitLab, `includePaths` on Bitbucket, and a `git diff` matched
against the patterns on GitHub, as [D42](../../../docs/specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)
spends CI minutes where they find faults.

**To change a safeguard on a host,** edit its part of that host only. The engine has no branch on a host's name: every
host that has a pipeline must carry all four parts under `pipeline/project/`, and a missing part stops the render with
`SETextFileUnreadable` naming it.

## 📁 Structure

```text
src/hscaffold/conf/
├── README.md              # This page
├── app.yaml               # The catalogues of the engine, of the head-to-head and of the replay suite, one top-level section each
├── logger.yaml            # The logging: the console on stderr and a rotating file
└── templates/             # Every shipped template, one folder per owner
    ├── adapter/           # The AI coding tools (ai/<tool>/, ai/common/ for the common layer, and ai/command/ for the person commands) and the Git hosts (git/<host>/)
    ├── board/             # The release documents of hscaffold release: changelog, notes and test report (release/)
    ├── pack/              # The language packs: python/ and typescript/
    ├── qa/                # The prompt of the QA fleet's scenario compiler agent (scenario-compiler.md)
    ├── rule/              # The efficiency report of a phase (efficiency-report.md)
    ├── spec/              # The specification pages (pages/), the READMEs (readmes/) and the mock-up brief and skeleton (mockup/)
    └── ticket/            # The ticket page, the planner's and ticket writer's prompts, the run's prompts (run/) and the review templates (review/)
```

## 📖 Related documentation

- [`core/config/`, the reader of `app.yaml`](../core/config/README.md).
- [`core/terminal/`, the logging that reads `logger.yaml`](../core/terminal/README.md).
- [`engine/managed/`, the templates rendered into the files of a project](../engine/managed/README.md).
- [D56, the engine's data and templates in one conf folder](../../../docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md).
- [REQ-T01-04, the logs on stderr and a stable stdout](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md).
- [I-T07-01, the template and override layout](../../../docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
