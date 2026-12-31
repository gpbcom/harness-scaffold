<p align="center">
  <h1 align="center">🤝 <code>contract/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The contract suite</b> holds the checks that every adapter and every language pack of a kind passes, first-party and
  third-party alike. It covers the <b>AI coding tool adapters</b>, one set of checks that an adapter for Claude Code,
  Codex, Cursor, Gemini or any other tool must pass before the harness trusts it, the <b>language packs</b>, one set
  of checks that a pack for Python, TypeScript or any other language must pass before the engine uses it, and the
  <b>Git host adapters</b>, one set of checks that an adapter for GitHub, GitLab, Bitbucket or any other host must pass
  before the harness uses it, and the <b>project-management adapters</b>, one set of checks that an adapter for GitHub
  Projects, GitLab, Jira or any other board must pass before the harness uses it. The <b>key words</b> are in bold.
</p>

> [!NOTE]
> **Status:** the AI coding tool contract suite exists, built by ticket `T1.05` (`ai/`). The MCP server contract
> suite exists too, built by ticket `T9.35` (`mcp/`): `mcp/catalog/` checks the tool catalogue of `conf/app.yaml`,
> and `mcp/server/` drives the read-only server over standard input and output, checking that no tool writes, that
> the text from outside the engine is set apart and that secrets are masked (REQ-T06-24, D60). The language pack
> contract suite exists too, built by ticket `T2.01` (`language/pack/`). The interview skill contract, built by
> ticket `T2.11` (`interview/skill/`), checks the `interview` skill that each AI coding tool receives. The Git host
> contract suite, built by ticket `T4.02` (`git/host/`), checks every Git host adapter. The project-management
> contract suite, built by ticket `T4.08` (`pm/`), checks every project-management adapter, and the Jira adapter's
> run of it, built by ticket `T4.10` (`pm/jira/`), runs against a recorded Jira Cloud stand-in. The headless contract
> suite, built by ticket `T5.02` (`ai/headless/`), runs each AI coding tool end to end against a stand-in
> executable. Its `ai/opencode/` folder holds the OpenCode run tests and the `opencode` stand-in executable, built by ticket `T5.26` (task K02). The plain Git adapter's suite, built by ticket `T4.06` (`git/host/plain/`), runs its checks on local
> repositories, offline. The other kinds of
> adapter come with their phases on the [roadmap](../../docs/specs/00-vision/roadmap/README.md).
> The Shortcut suite, built by ticket `T4.15` (`pm/shortcut/`), checks the Shortcut adapter against a recorded REST API.
> The Trello contract run, built by ticket `T4.13` (`pm/trello/`), runs the project-management contract on Trello's
> recorded API.
> The GitLab issues suite, built by ticket `T4.11` (`pm/gitlab/`), runs the project-management contract on GitLab's
> issues, epics and boards, against a stand-in written from GitLab's documented answers. It is not the Git host suite
> of `git/host/gitlab/`, which checks GitLab's merge requests.
> The catalog suite, built by ticket `T5.16` (`ai/catalog/`), checks the headless command of each adapter for every tier
> and level against the same stand-in.
> The pack suite, built by ticket `T5.17` (`ai/pack/`), checks the workflow packs that name no provider, tool or model,
> the agent pack that each adapter renders, and the run of each shipped pack on every headless adapter's stand-in.
> The QA fleet contract suite, built by ticket `T8.01` (`qa/`), checks the JSON Schema files and the examples of the
> fleet's contracts, and that each example loads into its model.
> The guide suite, built by ticket `T9.09` (`guide/`), follows the two guides that teach a person to write a language
> pack or an adapter, builds their sample pack and sample adapter from the guides' own blocks, and runs the contract
> suites on them.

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

`tests/contract/` holds the contract tests of the adapters and of the language packs. An adapter is the piece of code
that lets the harness drive one AI coding tool or one Git host, and a language pack is the piece that teaches the engine
one language. Every AI coding tool adapter subclasses `AiToolAdapter`
([`tool.py`](../../src/hscaffold/extension/adapter/ai/tool.py)), every Git host adapter subclasses `GitHostAdapter`
([`host.py`](../../src/hscaffold/extension/adapter/git/host.py)), every project-management adapter subclasses
`ProjectToolAdapter` ([`tool.py`](../../src/hscaffold/extension/adapter/pm/tool.py)), and every pack subclasses
`LanguagePack`
([`pack.py`](../../src/hscaffold/extension/pack/pack.py)). The contract suite runs the same checks on each of
them, so a new tool, host, board or language is accepted by the same rules as the others. The suite is run by the test runner
only: it is not shipped in the engine. It sits beside the tests of the packages it checks, and it imports the engine but
never the other way round.

| Delivers | Specification |
| --- | --- |
| One interface for every AI coding tool | [REQ-T05-01](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md) |
| The adapter interface, version 1 | [I-T05-01](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) |
| Project and global scopes | [REQ-T05-06](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) |
| One model catalogue per provider | [REQ-T05-10](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) |
| A missing capability is degraded and reported | [REQ-T05-07](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| The installation scope of a file | [E-F3-03](../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md) |
| One interface for every Git host | [REQ-T03-01](../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md) |
| The Git host adapter interface | [I-T03-01](../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) |
| Agents never take the actions reserved to a person | [REQ-T08-04](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |
| The Git hosts of the first release | [D5](../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md) |
| A language is added by a pack, never by changing the engine | [REQ-T02-01](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md) |
| The language pack interface | [I-T02-01](../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| Packs and adapters found through a registry | [REQ-T01-05](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |
| The registry of packs and adapters | [I-T01-03](../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) |
| Language packs, decision | [D3](../../docs/specs/06-decisions/product/d3-language-packs.md) |
| The interview skill is installed for each AI coding tool, at its paths | [UC-F11-01](../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) |
| The interview is a skill of the AI coding tool, not a program | [D30](../../docs/specs/06-decisions/product/d30-requirements-interview-skill.md) |
| One question at a time, with the recommended option first | [BR-F11-04](../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) |
| Only the person answers: a proposal stays a proposal until chosen | [BR-F11-03](../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) |
| One interface for every project-management tool | [REQ-T04-01](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md) |
| The project-management adapter interface | [I-T04-01](../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) |
| No tool is the roadmap: the roadmap stays in files | [REQ-T04-06](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) |
| Shortcut, a project-management tool of the Shortcut REST API | [REQ-T04-11](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md) |
| The assignees of the board items | [REQ-T04-07](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |
| The project-management tools of the first release | [D6](../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md) |
| A verified assignee before a ticket is planned or run | [D44](../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) |
| A QA persona: who the fleet plays, with its skill and its specification references | [E-F8-01](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) |
| A scenario: one test design tied to one rule of the specifications | [E-F8-02](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) |
| A verdict: what the fleet concludes from a run | [E-F8-03](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) |
| A bug report: a failed result, with the specification it contradicts | [E-F8-04](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) |
| Every bug cites the specification item it contradicts | [BR-F8-03](../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md) |
| The platforms the tests run on: Windows, macOS and Linux | [Platforms](../../docs/specs/05-non-functional/platforms.md) |
| Guides to write a language pack or an adapter | [REQ-T11-05](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md) |

## 💼 Business logic

The suite protects the company from an adapter or a language pack that would quietly damage its work. Each rule below is
checked for every adapter or pack, the fakes included.

- **Scopes are declared and honest.** An adapter declares each scope it uses, with the kinds of file it writes there,
  and its description lists the same scopes (REQ-T05-06).
- **The rendered commands are the ones the tests check.** The skill checks of the AI coding tools (`ai/skill/`, the
  generation, the form and the lack) take their commands from `rendered_commands()`, so a command that needs a
  scheduler is checked only for a tool that names one, and the same list yields the command files.
- **Nothing escapes the root of its scope.** Every target path stays inside the root of its scope, with `/` as the
  separator on every system, so that the same adapter writes the same paths wherever it runs (REQ-T05-06,
  [Platforms](../../docs/specs/05-non-functional/platforms.md), NFR-PLAT-09).
- **A scope the tool does not support is refused, and writes nothing.** The refusal names the scope and the supported
  ones.
- **What belongs to one repository never goes to the global scope.** A repository-only kind of file is refused at global
  scope (BR-F3-05).
- **No capability is lost in silence.** Every capability is either implemented or listed in `lacks()`, with a
  replacement and a message, and never both (REQ-T05-07).
- **A rate-limit answer is told or its lack is listed.** An AI coding tool either marks a rate-limit answer its output
  reader can tell, declaring `rate-limit-answer`, or lists the lack of it in `lacks()`. `check_rate_limit` of
  [`contract.py`](ai/contract.py) fails any adapter that does neither, or that claims the answer without a reader for
  it, naming the adapter and the capability. The fake `blind-fake` ([`blind_ai_tool.py`](ai/fake/blind_ai_tool.py))
  neither tells nor lists it, and `claim-fake` ([`claim_ai_tool.py`](ai/fake/claim_ai_tool.py)) declares it without
  telling it; both must fail, as [`test_failures.py`](ai/test_failures.py) checks (REQ-T05-07, REQ-T06-22).
- **A headless run is always complete.** Each tier, and the read-only and the editing agent, gets a headless command with
  arguments, an environment, a working folder and stdin text. A tool with no headless mode says so by raising
  `SEAdapterHeadlessUnavailable`.
- **A missing tool is reported, never raised.** Without its executable, `check_available()`, a coroutine, answers "not installed".
- **Reading writes nothing.** An empty folder holds no instruction file, and reading one does not create anything in it.
- **The interview skill reaches every tool at its paths.** Each AI coding tool of the table in
  [`test_skill.py`](interview/skill/test_skill.py) gets its `interview/SKILL.md` at the project or
  the global path it names (D30).
- **The skill is in the manifest, and the doctor finds no fault with it.** The generation lists the skill, every path
  exists, and `Doctor` reports each path `ok` and no `FAIL` anywhere.
- **The skill opens with its front matter and holds the rules of the interview.** Its text names `docs/INTERVIEW.md`,
  asks one question at a time, marks the `(Recommended)` and `(Proposed)` options, lets a topic be `not applicable`, and
  states that only the person answers (BR-F11-03, BR-F11-04).
- **The Claude Code skill names the question tool.** Its test checks that the skill text names the tool the agent uses
  to ask a question.
- **Every Git host operation is present, and a missing one is named.** Each operation of `GitHostAdapter.OPERATIONS`,
  and each hook of the reserved and the long-lived operations, is present, callable and not abstract, and the adapter
  speaks an interface version the contract accepts (REQ-T03-01, I-T03-01).
- **A Git host operation of a missing capability says so.** Each operation of a capability the host lacks returns a
  `Degradation` that names that operation, and never fails in silence (REQ-T05-07 applied to hosts, I-T03-01).
- **An agent never runs a reserved Git host operation.** Merging a pull request, setting branch protection, starting a
  workflow and creating a release are refused for an agent, with the operation and the adapter named, and allowed for a
  person (REQ-T08-04).
- **A long-lived branch is never pushed or deleted.** The main and the development branches are refused by `push_branch`
  and `delete_branch` for every caller.
- **A second pull request for a branch is the first one.** A second `open_pull_request` for the same branch returns the
  pull request already open, and opens no other.
- **A Git host is found by its name and checked against the contract.** An adapter declared in `hscaffold.git_hosts` is
  listed and loaded, and is checked against `GitHostAdapter.CONTRACT`. An adapter missing an operation is refused by the
  registry, naming that operation (REQ-T01-05, I-T01-03).
- **A language pack has every operation.** Each operation of `LanguagePack.OPERATIONS` is present, callable and not
  abstract, and the pack speaks an interface version the contract accepts (REQ-T02-01, I-T02-01).
- **A language pack answers the same way twice.** Two calls of each operation on the same input give equal answers.
- **A language pack's commands are complete.** Each declared toolchain has every command of `LanguagePack.COMMAND_NAMES`,
  each with arguments and a working folder, and an undeclared toolchain is refused with
  `SELanguagePackToolchainUnknownError`.
- **A language pack stays in its folders.** Its skeleton and its commands write nothing into the root folder, and every
  target of its skeleton stays inside the folders it was given.
- **Every project-management operation is present, and a missing one is named.** Each operation of
  `ProjectToolAdapter.OPERATIONS` is present, callable and not abstract, and a missing one fails naming the adapter.
- **The interface version is one the contract accepts.** `describe()` gives the adapter's ID and an interface version
  of the contract (REQ-T04-01, I-T04-01).
- **Creating one roadmap ID twice gives one item.** The second `create_item` returns the same item, or both calls
  degrade, and the adapter lists one item for that roadmap ID.
- **A link is kept, its closest equivalent used, or degraded.** Each kind of link gives an item link of its kind with a
  tool link, or a degradation.
- **A move uses the column mapping only.** The item sits in the column of each state in turn, and a transition the tool
  refuses with `SEProjectToolTransitionError` is accepted, naming the adapter.
- **A forbidden transition is no crash.** Any other error raised by a move fails the check, naming the state.
- **The assignee survives a move and a close.** The account assigned is read back, and it is still the same after
  `move_item` and after `close_item`. An adapter that degrades `assign` must not declare `ASSIGNEES`.
- **A second claim is refused, naming the claimant.** A second account that takes a claimed item gets
  `SEProjectToolClaimedError`, naming the adapter, the operation `assign`, and the first account.
- **One fingerprint gives one issue.** Filing the same fingerprint twice gives one issue, or two degradations.
- **Every degradation is named, and none hides a declared capability.** A degradation names the adapter and the
  operation, with a reason and an alternative, and a capability the adapter declares is never reported as degraded
  (REQ-T05-07 applied to boards, I-T04-01).
- **A pack that is registered is found by its name.** A pack declared in the `hscaffold.language_packs` group is listed
  and loaded, and a pack missing an operation is refused by the registry, naming that operation (REQ-T01-05, I-T01-03).
- **Every example of the QA fleet validates against its schema and loads into its model.** Each contract of the fleet
  (persona, scenario, verdict, bug report, release manifest and event) has an example that has no problem against its
  schema, loads into its model, and writes back to the same JSON (E-F8-01 to E-F8-04).
- **A file that breaks its schema fails.** An unknown key, a missing required key, an empty specification reference, a
  `judge` oracle outside a `ux` scenario, a `then` line with no citation, or a degraded verdict that passes is refused,
  and the checker names the place of the problem (BR-F8-03).
- **A schema uses only the keywords the checker knows.** A keyword outside the checker's list is named as unsupported,
  so that no schema relies on a rule that nothing checks.

**A headless run is checked end to end.** Before the agents of a ticket start, each AI coding tool is run the way the
harness runs it: the command line of Claude Code (`claude -p`), Codex (`codex exec`), Gemini CLI (`gemini -p`) and
Cursor (`grok -p`) and OpenCode (`opencode run --format json`) are checked, as is the model of each tier and the read-only and editing tool limits. The answer is
read back, and a malformed answer is refused. A tool that is not installed is refused before the start, with the tool
and the fix named, while Cursor's configuration stays complete without its agent (REQ-T06-02, I-T06-01, BR-F5-10,
UC-F5-04). The suite runs on Windows, macOS and Linux ([Platforms](../../docs/specs/05-non-functional/platforms.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    suite[Test classes] --> contract[AiAdapterContract]
    conftest[conftest.py] -->|parametrises adapter_class| suite
    registry[(Registry, kind ai-tool)] --> conftest
    fake[FakeAiToolAdapter] --> conftest
    silent[SilentAiToolAdapter] -.->|refused by the failure tests| contract
    project[ProjectOnlyAiToolAdapter] --> conftest
    contract -->|checks| adapter[AiToolAdapter]
    fake -->|subclasses| adapter
    silent -->|subclasses| fake
    project -->|subclasses| fake

    lp_suite[Test classes] --> lp_contract[LanguagePackContract]
    lp_conftest[conftest.py] -->|parametrises pack_class| lp_suite
    lp_registry[(Registry, group language_packs, LanguagePack.CONTRACT)] --> lp_conftest
    lp_fake[FakeLanguagePack] --> lp_conftest
    incomplete[IncompleteLanguagePack] -.->|builds a fake missing one operation| lp_contract
    lp_contract -->|checks| lp_pack[LanguagePack]
    lp_fake -->|subclasses| lp_pack

    git_suite[Test classes] --> git_contract[GitHostContract]
    git_conftest[conftest.py] -->|parametrises adapter_class| git_suite
    git_registry[(Registry, group hscaffold.git_hosts, GitHostAdapter.CONTRACT)] --> git_conftest
    git_fake[FakeGitHost] --> git_conftest
    git_limited[LimitedGitHost] --> git_conftest
    git_incomplete[IncompleteGitHost] -.->|builds a fake missing one operation| git_contract
    git_contract -->|checks| git_host[GitHostAdapter]
    git_fake -->|subclasses| git_host
    git_limited -->|subclasses| git_fake
    gh_suite[TestGitHubContract and TestGitHubSecrecy] --> gh_conftest[github/conftest.py]
    gh_replay[(GitHubReplay, recording/contract.json)] --> gh_conftest
    gh_conftest -->|builds GitHubAdapter on its replay| gh_adapter[GitHubAdapter]
    gh_contract[GitHostContract] -->|checks| gh_adapter
    plain_suite[TestPlainGitContract and the plain test classes] --> plain_conftest[plain/conftest.py]
    plain_bare[(bare, local remote)] --> plain_conftest
    plain_clone[(clone, main and develop)] --> plain_conftest
    plain_conftest -->|builds PlainGitAdapter offline| plain_adapter[PlainGitAdapter]
    plain_contract[GitHostContract] -->|checks| plain_adapter

    skill_suite[Test classes] --> skill_conftest[conftest.py]
    skill_conftest -->|parametrises interview_case| skill_suite
    skill_suite -->|ScopeRender renders| skill_render[interview/SKILL.md per tool and scope]
    skill_render -->|Generation lists| skill_manifest[(Manifest)]
    skill_render -->|Doctor checks| skill_doctor[Doctor: ok, no fault]

    pm_suite[Test classes] --> pm_contract[PmAdapterContract]
    pm_conftest[conftest.py] -->|parametrises adapter_class| pm_suite
    pm_registry[(Registry, group hscaffold.pm_tools, ProjectToolAdapter.CONTRACT)] --> pm_conftest
    pm_fake[FakePmToolAdapter] --> pm_conftest
    pm_none[NoToolAdapter, entry point none] --> pm_registry
    pm_forgetful[ForgetfulPmToolAdapter] -.->|refused by the failure tests| pm_contract
    pm_incomplete[IncompletePmTool] -.->|builds a fake missing one operation| pm_contract
    pm_registration[test_registration.py] -->|installs a throw-away package| pm_registry
    pm_contract -->|checks| pm_adapter[ProjectToolAdapter]
    pm_fake -->|subclasses| pm_adapter
    pm_forgetful -->|subclasses| pm_fake
    linear_suite[Test classes] --> linear_conftest[linear/conftest.py]
    linear_recording[(workspace.json recording)] --> linear_stand[LinearStandIn]
    linear_stand -->|answers GraphQL from the recording| linear_workspace[LinearWorkspace]
    linear_tools[RecordedTools] -->|builds the adapter on the stand-in| linear_conftest
    linear_conftest -->|builds LinearAdapter over the stand-in| linear_adapter[LinearAdapter]
    linear_contract[PmAdapterContract] -->|checks| linear_adapter
    sc_suite[TestShortcutContract and the Shortcut test classes] --> sc_conftest[pm/shortcut/conftest.py]
    sc_recording[(recording/workspace.json)] --> sc_workspace[ShortcutWorkspace]
    sc_conftest -->|starts on 127.0.0.1| sc_stand[ShortcutStandIn]
    sc_stand -->|serves through| sc_handler[ShortcutStandInHandler]
    sc_handler -->|answers from| sc_workspace
    sc_conftest -->|builds ShortcutAdapter on its client| sc_adapter[ShortcutAdapter]
    sc_adapter -->|calls over HTTP| sc_stand
    sc_contract[PmAdapterContract] -->|checks| sc_adapter
    sc_suite -->|scripted failures, forbidden moves, refused objectives| sc_stand
    nt_suite[TestNotionContract, TestNotionBoard, TestNotionFailures and TestNotionRegistration] --> nt_conftest[notion/conftest.py]
    nt_conftest -->|starts| nt_stand[NotionStandIn]
    nt_stand -->|answers recorded JSON from recording/| nt_adapter[NotionAdapter]
    nt_conftest -->|builds on the stand-in URL| nt_adapter
    nt_adapter -->|checked by| pm_contract
    gp_suite[TestGitHubProjectContract and the GitHub Projects test classes] --> gp_conftest[github/project/conftest.py]
    gp_recorded[(RecordedGitHubApi, 127.0.0.1)] --> gp_conftest
    gp_store[CredentialStore, token from the environment] --> gp_conftest
    gp_conftest -->|builds GitHubProjectAdapter on the recording| gp_adapter[GitHubProjectAdapter]
    gp_recorded -->|answers GraphQL and REST| gp_client[GitHubApiClient]
    gp_client --> gp_adapter
    trello_suite[TestTrelloContract, TestTrelloRegistration, TestTrelloWorkflow and TestTrelloSecrets] --> trello_conftest[pm/trello/conftest.py]
    trello_recording[(recording/trello-api.json)] --> trello_stand[TrelloStandIn, server/]
    trello_stand -->|answers in the recorded shape| trello_conftest
    trello_conftest -->|builds TrelloAdapter on TrelloApi| trello_adapter[TrelloAdapter]
    trello_contract[PmAdapterContract] -->|checks| trello_adapter
    trello_stand -.->|forbids a move, drops a list| trello_adapter
    trello_registration[pm/trello/test_registration.py] -->|finds trello in hscaffold.pm_tools| pm_registry
    gl_suite[TestGitLabIssueContract, TestGitLabBoard, TestGitLabLink, TestGitLabMove, TestGitLabToken and the item and assignee classes] --> gl_conftest[pm/gitlab/conftest.py]
    gl_recording[(recording/project.json)] --> gl_workspace[GitLabWorkspace]
    gl_conftest -->|starts on 127.0.0.1| gl_stand[GitLabStandIn]
    gl_stand -->|serves through| gl_handler[GitLabStandInHandler]
    gl_handler -->|answers from| gl_workspace
    gl_conftest -->|builds GitLabIssueAdapter on its client| gl_adapter[GitLabIssueAdapter]
    gl_adapter -->|calls over HTTP| gl_stand
    gl_contract[PmAdapterContract] -->|checks| gl_adapter
    gl_suite -->|switches: without_boards, without_epics, without_blocking, without_scopes, in_user_namespace| gl_stand
```

1. **The adapters under test are collected.** `pytest_generate_tests` in
   [`conftest.py`](ai/conftest.py) runs every test that takes `adapter_class` once per adapter: the
   `FakeAiToolAdapter` first, then each adapter the `Registry` lists under the `ai-tool` kind.
2. **Each test calls one check.** [`test_contract.py`](ai/test_contract.py) holds one
   `TestAiAdapterContract` class with a test per rule. Each test hands the adapter to a `check_*` method of
   [`contract.py`](ai/contract.py) (`AiAdapterContract`).
3. **The checks raise on the first failure.** Each `check_*` method raises `AssertionError` with the adapter's ID and
   the problem, so the failing test names the adapter that broke the rule.
4. **The fixtures give each check its inputs.** `conftest.py` supplies the `HarnessConfig` of one project, an agent
   request builder, and a project and a home folder under `tmp_path`, so that no check writes into the working tree.
5. **The failure tests prove the checks bite.** [`test_failures.py`](ai/test_failures.py)
   feeds the contract the broken fakes, and each must fail with its own message.
6. **The language packs under test are collected.** `pytest_generate_tests` in
   [`language/pack/conftest.py`](language/pack/conftest.py) builds a `Registry` with `LanguagePack.CONTRACT` and runs
   every test that takes `pack_class` once for `FakeLanguagePack`, then once for each pack the registry lists under the
   `hscaffold.language_packs` group. One `LanguagePackContract` run therefore covers the fake and every registered pack.
   The generic pack takes its five commands from the project's `harness.yaml`, and it has only those the project
   declares, so the suite builds it from [`stand_in_project_pack.py`](language/pack/fake/stand_in_project_pack.py)
   (`StandInProjectPack`), a generic pack of a stand-in project whose five commands are each `stand-in <name>`. The
   generic pack is then checked under the id `GenericPack` ([REQ-T02-06](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)).
7. **Each language pack check is one method.** [`contract.py`](language/pack/contract.py)
   (`LanguagePackContract`) has a `check_*` method per rule, and
   [`test_contract.py`](language/pack/test_contract.py) calls each of them on the pack class.
8. **A missing operation is named.** [`incomplete_language_pack.py`](language/pack/fake/incomplete_language_pack.py)
   (`IncompleteLanguagePack`) builds a class from `FakeLanguagePack` that lacks exactly one operation, given by name, so
   that one builder stands in for every operation. The failure tests check that the suite names the missing operation.
9. **The entry point is tested.** [`test_registration.py`](language/pack/test_registration.py)
   installs a throw-away package that declares a pack in the `hscaffold.language_packs` group, and checks that the
   registry lists and loads it with `LanguagePack.CONTRACT`, and refuses a pack missing `scan`.
10. **The Git hosts under test are collected.** `pytest_generate_tests` in
    [`git/host/conftest.py`](git/host/conftest.py) runs every test that takes `adapter_class` once for `FakeGitHost`,
    once for `LimitedGitHost`, then once for each Git host the `Registry` lists under the `hscaffold.git_hosts` group,
    but for a first-party host that has a suite of its own (see the next point).
11. **Each Git host check is one method.** [`contract.py`](git/host/contract.py)
    (`GitHostContract`) has a `check_*` method per rule: the operations, the interface version, the description, the
    degradations of a missing capability, the reserved operations, the marking of the operations apart and the idempotent
    pull request. [`test_contract.py`](git/host/test_contract.py) calls each of them on the adapter
    class. A check that needs a branch or a pull request calls the adapter itself, so the fake answers the calls.
12. **A missing operation is named for a Git host.** [`incomplete_git_host.py`](git/host/fake/incomplete_git_host.py)
    (`IncompleteGitHost`) builds a class from `FakeGitHost` that lacks exactly one operation, given by name, or its
    hook. The failure tests check that the suite names the missing operation and the class.
13. **The entry point of a Git host is tested.** [`test_registration.py`](git/host/test_registration.py)
    installs a throw-away package that declares a host in the `hscaffold.git_hosts` group, and checks that the registry
    lists and loads it and that the contract passes. It refuses a host missing `enable_automerge`, naming it.
14. **The interview skill is collected per tool and scope.** [`conftest.py`](interview/skill/conftest.py)
   parametrises `interview_case` over six cases: Claude Code, Codex, Gemini and Cursor at project scope, and Claude
   Code and Gemini at global scope, each with its expected paths.
15. **The interview skill is rendered and checked.** [`test_skill.py`](interview/skill/test_skill.py)
   (`TestInterviewSkill`) renders each scope with `ScopeRender`, keeps the `interview/SKILL.md` files, and checks their
   paths, the manifest written by `Generation`, the `Doctor` diagnosis and the text of the skill. It runs on the real
   templates, with no fake.
16. **The project-management adapters under test are collected.** `pytest_generate_tests` in
    [`pm/conftest.py`](pm/conftest.py) runs every test that takes `adapter_class` once for
    `FakePmToolAdapter`, then once for each adapter the `Registry` lists under the `hscaffold.pm_tools` group. The
    `none` entry point, `NoToolAdapter`, is one of them. Each adapter is built with the column mapping of the fixtures.
    A first-party adapter that calls a real tool is left out when it has a suite of its own, as the next part says.
17. **Each project-management check is one method.** [`contract.py`](pm/contract.py)
    (`PmAdapterContract`) has a `check_*` method per rule, and `check_all` runs them all on a fresh adapter.
    [`test_contract.py`](pm/test_contract.py) calls each of them on the adapter class.
    The stand-ins of the failure tests are [`forgetful_pm_tool.py`](pm/fake/forgetful_pm_tool.py)
    (`ForgetfulPmToolAdapter`), a subclass of the fake that breaks each check, and
    [`incomplete_pm_tool.py`](pm/fake/incomplete_pm_tool.py) (`IncompletePmTool`), a builder that lacks one
    operation given by name. [`test_failures.py`](pm/test_failures.py)
    checks that each of them fails, naming the operation or the adapter.
18. **The entry point of a project-management adapter is tested.**
    [`test_registration.py`](pm/test_registration.py) installs a throw-away package that
    declares an adapter in the `hscaffold.pm_tools` group, and checks that the registry lists and loads it and that the
    contract passes. It refuses an adapter missing `assign`, naming it.
19. **The GitHub adapter runs against its recording.** [`github/conftest.py`](git/host/github/conftest.py) starts
    `GitHubReplay`, which answers the calls of the adapter from [`recording/contract.json`](git/host/github/recording/contract.json)
    on a local port, and gives the adapter a token from the environment. [`test_contract.py`](git/host/github/test_contract.py)
    runs the Git host checks on `GitHubAdapter` and asserts that no call went unmatched. [`test_secret.py`](git/host/github/test_secret.py)
    checks that the token is in no log record, no answer and no error. The `AdapterSuite` finds that `conftest.py`, so
    the generic Git host suite leaves `GitHubAdapter` out.
20. **The Bitbucket adapter runs against its recording.** [`bitbucket/conftest.py`](git/host/bitbucket/conftest.py)
    starts a local stand-in server on `127.0.0.1` that replays the YAML recordings of [`bitbucket/recording/`](git/host/bitbucket/recording/)
    (`RecordedBitbucketServer`), and gives the adapter a token from the environment. [`test_contract.py`](git/host/bitbucket/test_contract.py)
    runs the Git host checks on `BitbucketAdapter`, with the failure, degradation, access and per-operation tests beside
    it, on Windows, macOS and Linux. The `AdapterSuite` finds that `conftest.py`, so the generic Git host suite leaves
    `BitbucketAdapter` out.

21. **The plain Git adapter runs on local repositories, offline.** [`plain/conftest.py`](git/host/plain/conftest.py)
    builds the `HarnessConfig` of a project with `git.host` set to `plain`, and gives four fixtures: `bare` is an empty
    bare repository in `tmp_path`, which stands in for the remote; `clone` is a clone of `bare` with a `main` and a
    `develop` branch, both pushed; `lonely` is a repository with no remote; and `offline` makes any socket connection an
    error, so that no test can reach a network. [`test_contract.py`](git/host/plain/test_contract.py) runs every Git host
    check on `PlainGitAdapter` and checks that each hosting call answers off, with the feature named.
    [`test_branches.py`](git/host/plain/test_branches.py) checks the branch listing from the remote, from the local
    branches when there is no remote, or when the remote's address is broken, and the deletion of a branch on the
    remote. [`test_push.py`](git/host/plain/test_push.py) checks that a push puts the branch in the remote, that a push
    with no remote degrades without raising, that an open pull request answers off with the merge instructions, and
    that a non-fast-forward push is refused. [`test_done.py`](git/host/plain/test_done.py) checks the base branch, which
    is `develop` when it exists locally or on the remote and `main` otherwise, the refusal when neither exists, and
    `is_merged` before and after a `--no-ff` merge and after a fast-forward. The plain adapter is registered as `plain`
    in the `hscaffold.git_hosts` group, and the generic suite leaves it out, as it does GitHub and Bitbucket, because
    its folder has a `conftest.py`: its checks run here, in its own folder, on the three systems of the CI matrix.

22. **The Linear adapter runs against its recorded API.** [`linear/conftest.py`](pm/linear/conftest.py) starts
    `LinearStandIn` ([`server.py`](pm/linear/fake/server.py)), a local HTTP stand-in that answers Linear's GraphQL
    operations from [`recording/workspace.json`](pm/linear/recording/workspace.json), through the in-memory
    [`LinearWorkspace`](pm/linear/fake/workspace.py) and its handler ([`handler.py`](pm/linear/fake/handler.py)). The
    stand-in can fail the next calls with scripted errors, forbid a move between two states and refuse projects.
    [`recorded/tools.py`](pm/recorded/tools.py) (`RecordedTools`) builds the adapter on that stand-in, so the
    `recorded_tools` and `adapter` fixtures never reach the network. [`test_contract.py`](pm/linear/test_contract.py)
    runs the project-management checks on `LinearAdapter`, [`test_board.py`](pm/linear/test_board.py) checks the
    items, links, milestones, labels and the access check, [`test_move.py`](pm/linear/test_move.py) the columns and
    the refused moves, [`test_assignee.py`](pm/linear/test_assignee.py) the accounts and the assignee, and
    [`test_token.py`](pm/linear/test_token.py) the token, its sources, its retries and its masking. The suite runs on
    Windows, macOS and Linux, as [the platforms](../../docs/specs/05-non-functional/platforms.md) list. The
    generic project-management suite leaves `LinearAdapter` out, because its folder holds a `conftest.py`. The
    adapter is specified by [REQ-T04-08, Linear](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md)
    and [I-T04-01, the project-management adapter interface](../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
    (its Tests section).

23. **The Shortcut adapter runs against a recorded REST API.** [`pm/shortcut/`](pm/shortcut/) starts a stand-in server on
    `127.0.0.1` that answers in the shapes of Shortcut's REST API v3, from [`recording/workspace.json`](pm/shortcut/recording/workspace.json).
    [`fake/server.py`](pm/shortcut/fake/server.py) (`ShortcutStandIn`) runs the server, with its scripted failures (`fail_next`),
    its workflow that forbids a move (`forbid`) and its refused objectives (`refuse_objectives`). The handler
    ([`fake/handler.py`](pm/shortcut/fake/handler.py)) passes each request to the workspace
    ([`fake/workspace.py`](pm/shortcut/fake/workspace.py), `ShortcutWorkspace`), which keeps the stories, epics, objectives,
    labels and links in memory, starting from the recording's members, group and workflow. [`conftest.py`](pm/shortcut/conftest.py) gives the token from the
    environment, and builds `ShortcutAdapter` on the stand-in. [`test_contract.py`](pm/shortcut/test_contract.py) runs the
    project-management checks on it, and [`test_board.py`](pm/shortcut/test_board.py), [`test_move.py`](pm/shortcut/test_move.py),
    [`test_assignee.py`](pm/shortcut/test_assignee.py) and [`test_token.py`](pm/shortcut/test_token.py) check the board items,
    the moves, the assignees and the token, with the refusals and the rate limits of the stand-in.
24. **The Notion adapter runs against a local stand-in.** [`notion/conftest.py`](pm/notion/conftest.py) starts
    `NotionStandIn`, a local server that answers Notion's recorded JSON from [`recording/`](pm/notion/recording/),
    and gives the adapter a token from the environment. [`test_contract.py`](pm/notion/test_contract.py) runs the
    project-management checks of `PmAdapterContract` on `NotionAdapter`, and [`test_board.py`](pm/notion/test_board.py),
    [`test_failures.py`](pm/notion/test_failures.py) and [`test_registration.py`](pm/notion/test_registration.py)
    add the board, failure and registration tests. The stand-in also serves a workflow that forbids a move, and a
    database that lacks the relation properties, so that both refusals are tested. Nothing leaves the machine and no
    real token is needed, so the folder runs on Windows, macOS and Linux, as the platform rule
    [NFR-PLAT-01](../../docs/specs/05-non-functional/platforms.md) requires. The adapter is specified by
    [I-T04-01](../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
    and [REQ-T04-10](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md).
25. **The GitHub Projects adapter runs against a recorded API.** [`github/project/conftest.py`](pm/github/conftest.py)
    starts `RecordedGitHubApi`, a stand-in for the GitHub GraphQL and REST APIs on `127.0.0.1`, built on the standard
    library only, and gives the adapter a token from the environment, through a `CredentialStore` with a stand-in keyring.
    The fixtures are `recorded_api`, `credential_store`, `github_client`, `project_config` and the adapter itself. The
    board is the in-memory state of [`recording/board.py`](pm/github/recording/board.py) (`RepositoryBoard`), and
    [`recording/answers.json`](pm/github/recording/answers.json) holds its canned answers by name. Each test file
    checks one part of the adapter: [`test_contract.py`](pm/github/test_contract.py) runs every check of the
    contract on `GitHubProjectAdapter`, [`test_board.py`](pm/github/test_board.py) checks the project, the items
    and the idempotent creation, [`test_move.py`](pm/github/test_move.py) checks the columns, the three requests
    of a move and the assignee kept through a move, [`test_link.py`](pm/github/test_link.py) checks the sub-issue,
    its task list fallback and the blocked-by mentions, and [`test_token.py`](pm/github/test_token.py) checks that
    the token is sent as a bearer token, never printed, and that the scopes are reported.
    [`api/test_client.py`](pm/github/api/test_client.py) checks the retries, the failures and the errors of the
    client, [`query/test_document.py`](pm/github/query/test_document.py) checks that each `.graphql` document
    declares its operation, and [`scope/test_page.py`](pm/github/scope/test_page.py) checks the scope page against
    the scopes the adapter declares. The `AdapterSuite` finds that `conftest.py`, so the generic project-management suite
    leaves `GitHubProjectAdapter` out.
26. **The Trello adapter runs against a stand-in of its recorded API.** [`trello/conftest.py`](pm/trello/conftest.py)
    starts `TrelloStandIn` on a local port: [`server/`](pm/trello/server/) answers each request in the shape of the
    recorded Trello answers of [`recording/trello-api.json`](pm/trello/recording/trello-api.json), with the board
    `Harness roadmap` and its six lists. It gives the adapter a key and a token from the store, and
    [`test_contract.py`](pm/trello/test_contract.py) runs every `PmAdapterContract` check on `TrelloAdapter`, as the
    generic suite does for the fake. [`test_workflow.py`](pm/trello/test_workflow.py) checks a workflow that forbids a
    move to `Done`: the contract still passes its move check, and the forbidden move raises a transition error and
    leaves the card in its list. It also checks that a board with no `In review` list is named by `check_columns`, and
    that a move to that missing list raises a column error and creates no list. [`test_registration.py`](pm/trello/test_registration.py)
    checks that the registry lists `trello` under `hscaffold.pm_tools` and that a `trello` configuration gives a
    `TrelloAdapter` on the named board, with no network. [`test_secret.py`](pm/trello/test_secret.py) checks that
    neither the key nor the token appears in a log line of the contract run, in a returned model, in a claim error, or
    in a refused credentials error or log. The `AdapterSuite` finds that `conftest.py`, so the generic project-management
    suite leaves `TrelloAdapter` out. The Trello tests run on Windows, macOS and Linux, as the platforms require
    ([platforms](../../docs/specs/05-non-functional/platforms.md)). They cite [REQ-T04-09](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md),
    and [REQ-T08-03](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
27. **The GitLab issues adapter runs against a stand-in written from GitLab's documented answers.** [`pm/gitlab/conftest.py`](pm/gitlab/conftest.py)
    starts `GitLabStandIn` ([`fake/server.py`](pm/gitlab/fake/server.py)) on `127.0.0.1`, which answers in the shapes of
    GitLab's REST API v4 from [`recording/project.json`](pm/gitlab/recording/project.json), through the in-memory
    `GitLabWorkspace` ([`fake/workspace.py`](pm/gitlab/fake/workspace.py)) and its handler
    ([`fake/handler.py`](pm/gitlab/fake/handler.py)). The workspace keeps the issues, labels, milestones, epics, boards
    and issue links. Its switches remove the features an instance may lack: `without_boards`, `without_epics`,
    `without_blocking`, `without_scopes` and `in_user_namespace`. The stand-in makes no scoped label exclusive, as GitLab
    Free does not. It is written from GitLab's documented answers and calls no live instance. The adapter is specified by
    [REQ-T04-04, GitLab issues and boards](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)
    and [I-T04-01](../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
    [`test_contract.py`](pm/gitlab/test_contract.py) runs the project-management checks on `GitLabIssueAdapter`,
    [`test_board.py`](pm/gitlab/test_board.py) the board, its states and the access check, [`test_link.py`](pm/gitlab/test_link.py)
    the epic parent and the blocked-by links, [`test_move.py`](pm/gitlab/test_move.py) the column labels and the closing,
    [`test_token.py`](pm/gitlab/test_token.py) the token, its retries and its secrecy, [`item/`](pm/gitlab/item/) the
    issues as items and their assignees, and [`scope/test_page.py`](pm/gitlab/scope/test_page.py) the scope page. The
    generic project-management suite leaves `GitLabIssueAdapter` out, because its folder holds a `conftest.py`. This is
    the issues suite, apart from the Git host suite of [`git/host/gitlab/`](git/host/gitlab/), which checks merge requests.

### The headless suite
### The headless suite

[`ai/headless/`](ai/headless/) runs each AI coding tool adapter through an `AgentRun`, built by
`AgentRunFactory` and executed once, as the orchestrator does for an agent (REQ-T06-02), against a stand-in executable instead of a real tool. No
tool needs to be installed or signed in, and nothing leaves the machine.

```mermaid
flowchart LR
    hsuite[TestHeadlessContract] -->|parametrised by tool_case| hconf[headless/conftest.py]
    hconf -->|writes a launcher named after the tool| launcher[sh script, or .cmd on Windows]
    launcher -->|execs Python on| stand[StandInTool]
    stand -->|appends arguments and stdin| record[(record.jsonl)]
    stand -->|prints a canned answer| runner[AgentRun.execute]
    hconf -->|builds| hadapter[Claude Code, Codex, Gemini or Cursor adapter]
    hadapter -->|runs the launcher| launcher
    runner -->|calls| hadapter
    hunavail[TestHeadlessUnavailable] -->|points at a missing executable| hadapter
```

1. **The stand-in.** [`stand_in_tool.py`](ai/headless/stand_in_tool.py) holds `StandInTool`. Its `main` prints
   its version for `--version`. Otherwise it reads the prompt from stdin, appends the arguments and the prompt to the
   file named by `HSCAFFOLD_STAND_IN_RECORD`, and prints the answer of the tool named by `HSCAFFOLD_STAND_IN_TOOL`. The
   mode `malformed` prints an answer that is not one, and any other mode prints nothing.
2. **The launcher.** [`conftest.py`](ai/headless/conftest.py) writes, in a folder of the test, a launcher named
   after the tool's executable (`claude`, `codex`, `gemini` or `grok`). On Linux and macOS it is a `sh` script that
   runs the Python interpreter on the stand-in, and on Windows a `.cmd` file that does the same. The `PYTHONPATH` of
   the test is the root of the repository, so the stand-in imports cleanly. The adapter is then built with that path
   as its executable, and `missing_adapter` builds one with a path that does not exist.
3. **TestHeadlessContract** ([`test_contract.py`](ai/headless/test_contract.py)) runs each
   tool end to end and checks what the tool was given: the tool's own headless arguments first, the prompt on stdin
   (as an argument for Gemini), the model of the tier when the tool takes one, the reading limit for a planner and the
   editing limit for an implementer. It then checks that the answer is read back with status `done`, that the lacks of
   the run are the tool's, and that an unreadable or empty answer raises `SEAgentOutputUnreadable`.
4. **TestHeadlessUnavailable** ([`test_unavailable.py`](ai/headless/test_unavailable.py))
   checks that a missing executable raises `SEAgentUnavailable` before anything is recorded, naming the tool and
   `Install <tool> and sign in.`, and that Cursor's files are all listed without its agent.

### The catalog suite

[`ai/catalog/`](ai/catalog/) checks how each AI coding tool adapter uses its provider's model catalogue
([`src/hscaffold/extension/catalog/`](../../src/hscaffold/extension/catalog/README.md)), with the same stand-in as the headless suite:

1. **The adapters under test are collected.** [`conftest.py`](ai/catalog/conftest.py) runs each test once per adapter,
   with its tier and level cases, and writes the launchers of the stand-in.
2. **TestCatalog** ([`test_catalog.py`](ai/catalog/test_catalog.py)) checks that each adapter has the catalogue of its
   provider, that a tier gives the model of today, that the models match the expected list of the case, and that every
   tier's model has an entry whose unknown figures are `not-known`.
3. **TestCommand** ([`test_command.py`](ai/catalog/test_command.py)) builds the headless command of each adapter for
   every tier and level, and checks that a turn limit goes where the tool takes it. A request without the new keys
   builds the command of today.
4. **TestReasoning** ([`test_reasoning.py`](ai/catalog/test_reasoning.py)) checks that a level gives the setting of the
   provider, that the levels are `low`, `medium` and `high` in that order, and that Cursor gives none for every level.
5. **TestLack** ([`test_lack.py`](ai/catalog/test_lack.py)) checks that a level or a turn limit the tool has no setting
   for is reported as a lack, in order, with the level first and then the turns, and that a request without the new
   keys has no lack.

### The pack suite

[`ai/pack/`](ai/pack/) checks the workflow packs, which are provider-neutral data
([REQ-T05-09](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md),
[D43](../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)). A pack names no model, provider
or tool ([BR-F5-13](../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)),
and a tool that lacks a capability the pack needs is reported, never silently dropped
([REQ-T05-07](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
The adapter interface is [I-T05-01](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

```mermaid
flowchart LR
    pconf[conftest.py] -->|builds stand-in adapters| padapter[Claude Code, Codex, Gemini or Cursor adapter]
    pcheck[TestShippedPackCheck] -->|reads| pfile[WorkflowPackFile]
    pcheck -->|refuses a model, provider or tool word| pcheckrule[WorkflowPackCheck]
    prender[TestAgentPackRendering] -->|calls files| padapter
    prun[TestShippedPackRun] -->|runs each pack| pfactory[WorkflowPackRunFactory]
    pfactory -->|steps performed by| pperformer[StandInStepPerformer]
    pperformer -->|agent steps| padapter
    padapter -->|launches| ptool[PackStandInTool]
    plack[TestPackLack] -->|reports lacks| pfactory
```

1. **The shipped packs pass the check.** [`test_check.py`](ai/pack/test_check.py) (`TestShippedPackCheck`) checks that
   `default`, `quick` and `thorough` pass `WorkflowPackCheck`, that a neutral pack of a folder passes it too, and that a
   pack naming `opus`, `openai` or `codex` is refused, with the pack, the line and the word.
2. **The agent pack is rendered for every adapter.** [`test_rendering.py`](ai/pack/test_rendering.py)
   (`TestAgentPackRendering`) renders the agent pack of each registered adapter through `files()`. The neutral text names
   no provider, tool or model, and holds no tool's own name: the generic tools `read`, `search`, `edit`, `write` and
   `shell` are the only ones used.
3. **Each shipped pack runs on every headless adapter.** [`test_run.py`](ai/pack/test_run.py) (`TestShippedPackRun`) runs
   `default`, `quick` and `thorough` on each headless adapter's stand-in, [`fake/tool.py`](ai/pack/fake/tool.py)
   (`PackStandInTool`), with [`fake/performer.py`](ai/pack/fake/performer.py) (`StandInStepPerformer`) performing the
   agent steps. Every step ends `done`, and the results are the same on every adapter. An adapter without a headless mode
   must stop the run before any step.
4. **A lack is reported, and a lacking headless does not start.** [`test_lack.py`](ai/pack/test_lack.py) (`TestPackLack`)
   checks that the lacks are exactly the needed capabilities the adapter misses, that the run still finishes its steps, and
   that an adapter with no headless mode stops the pack before any step.

### The Git host and rule folders the walk-through leaves out

| Folder or file | What it proves |
| --- | --- |
| [`ai/rule/test_layout.py`](ai/rule/test_layout.py) (`TestRuleLayouts`) | For the four rule layouts (`ClaudeCodeRuleLayout` at `.claude/rules/index.md`, `CodexRuleLayout` at `AGENTS.md`, `GeminiRuleLayout` at `GEMINI.md`, `CursorRuleLayout` at `.cursor/rules/index.mdc`): the `TOOL_ID` is the adapter's `ID`, the path is relative, has no backslash and no `..`, is a managed file of the tool, a new file holds the block once, an existing text is kept, placing twice equals once, a changed block replaces the old one, the Cursor file opens with the always-apply front matter, and the adapter gives its own layout |
| [`git/host/github/test_doctor.py`](git/host/github/test_doctor.py) (`TestDoctor`) | Runs `Doctor.diagnose()` against a `GitHubReplay` serving `GET /api/v3/user`. A classic token (`X-OAuth-Scopes: repo`) without `workflow` gives one `WARN` in the Git host section that names `workflow` and never the token. A fine-grained token that reports no scopes gives one `INFO` saying the scopes were "not read" |
| [`git/host/gitlab/`](git/host/gitlab/) | The GitLab adapter against its recorded REST API v4. [`conftest.py`](git/host/gitlab/conftest.py) sets `HSCAFFOLD_GITLAB_TOKEN`, starts `RecordedGitLab` on the cassette [`cassette/contract.yaml`](git/host/gitlab/cassette/contract.yaml) and builds a `GitConfig` (`host: gitlab`, `site` the stand-in, `repository: hscaffold/demo`). [`test_contract.py`](git/host/gitlab/test_contract.py) (`TestGitLabContract`) runs the Git host checks, plus two registry checks: the default registry lists `gitlab`, and the lookup gives `GitLabAdapter` for a GitLab host. [`test_secrecy.py`](git/host/gitlab/test_secrecy.py) (`TestGitLabSecrecy`): the token is in no answer, log record or error and travels only in the header. [`test_documentation.py`](git/host/gitlab/test_documentation.py) (`TestGitLabDocumentation`): `docs/technical/adapters/gitlab.md` exists and names in backticks each scope of `GitLabAdapter.NEEDED_SCOPES` and each operation of `DEGRADED_OPERATIONS` |
| [`git/host/gitlab/recorded/`](git/host/gitlab/recorded/) | The stand-in. `RecordedGitLab` ([`server.py`](git/host/gitlab/recorded/server.py)) loads a cassette of `interactions` (method, path, optional query, a list of `responses`), serves it on `127.0.0.1` through `RecordedHandler` ([`handler.py`](git/host/gitlab/recorded/handler.py): `do_GET`, `do_POST`, `do_PUT`, `do_PATCH`, `do_DELETE`), and records `received`, `tokens`, `bodies` and `unmatched`. A GET matches whatever the order of its query (extra `per_page`, `page`, `sort`, `order_by` are ignored); a sequence of responses repeats its last; an unmatched request gets 404. [`test_server.py`](git/host/gitlab/recorded/test_server.py) (`TestRecordedGitLab`) proves each of those, and that stopping twice is safe. [`cassette/sample.yaml`](git/host/gitlab/recorded/cassette/sample.yaml) is the small cassette it uses |
| [`git/host/bitbucket/`](git/host/bitbucket/) | The Bitbucket adapter against recorded Bitbucket Cloud answers. See the table below |
| [`git/host/plain/test_offline.py`](git/host/plain/test_offline.py) (`TestOfflineFixture`) | The `offline` fixture itself: the standard library's fallback socket pair still works (skipped when Python has none), and `connect`, `connect_ex` and `create_connection` to a non-loopback address (IPv4, a name, IPv6) fail with `AssertionError` |

**Bitbucket.** [`bitbucket/conftest.py`](git/host/bitbucket/conftest.py) offers `serve(name)`: it starts a
`RecordedBitbucketServer` ([`fake/server/server.py`](git/host/bitbucket/fake/server/server.py), with
[`fake/handler/handler.py`](git/host/bitbucket/fake/handler/handler.py) answering GET, POST, PUT and DELETE) on the YAML
`recording/<name>.yaml`, and points `RecordedBitbucketHost.SITE_URL`
([`fake/adapter/adapter.py`](git/host/bitbucket/fake/adapter/adapter.py)) at it, so the real adapter talks to the stand-in.

| Test file | Class | What it proves | Recording |
| --- | --- | --- | --- |
| [`test_contract.py`](git/host/bitbucket/test_contract.py) | `TestBitbucketContract` | The ID is `bitbucket`, the capabilities are exactly the four Bitbucket has, and the generic Git host checks pass | [`contract.yaml`](git/host/bitbucket/recording/contract.yaml) |
| [`test_registration.py`](git/host/bitbucket/test_registration.py) | `TestBitbucketRegistration` | The installed registry loads the adapter, the lookup gives it for the Bitbucket host, and `pyproject.toml` declares it in the Git hosts group | none |
| [`access/test_access.py`](git/host/bitbucket/access/test_access.py) | `TestBitbucketAccess` | `check_access` reports the scopes held against the ones needed (none header: all missing), the request carries the bearer token, and the current account is a person, automation or unknown | [`access.yaml`](git/host/bitbucket/recording/access.yaml) |
| [`branch/test_branch.py`](git/host/bitbucket/branch/test_branch.py) | `TestBitbucketBranch` | Listing follows the next address in order, a person deletes a short-lived branch with one DELETE, a reserved branch is refused and nothing is sent | [`branch.yaml`](git/host/bitbucket/recording/branch.yaml) |
| [`degradation/test_degradation.py`](git/host/bitbucket/degradation/test_degradation.py) | `TestBitbucketDegradation` | An operation Bitbucket cannot do returns a degradation naming it, with a reason and an alternative; automerge names the pipeline and the person left as the mechanisms; labels say pull requests have none; an agent still gets the reserved error | none |
| [`failure/test_failure.py`](git/host/bitbucket/failure/test_failure.py) | `TestBitbucketFailure` | Each host failure is its own error naming the adapter and operation, a refusal quotes the host's message, a rate limit that lifts succeeds, an off-site next page is refused and never requested, a closed port is unreachable, a missing credential is unauthorised and names the command and variable, a repository that is not `workspace/slug` is not found, and the token leaks nowhere | [`failure/`](git/host/bitbucket/recording/failure/): `not-found.yaml`, `off-site-next.yaml`, `rate-limited.yaml`, `rate-limit-recovered.yaml`, `refused.yaml`, `server-error.yaml`, `unauthorized.yaml` |
| [`pull/test_pull.py`](git/host/bitbucket/pull/test_pull.py) | `TestBitbucketPullRequest` | Opening posts the branch, base, title, body and draft flag; a second open posts nothing; no pull request is found when none is open; a pull request is read with approvals and checks; closed ones ask for `DECLINED`; a person merges | [`pull-request.yaml`](git/host/bitbucket/recording/pull-request.yaml) |
| [`restriction/test_restriction.py`](git/host/bitbucket/restriction/test_restriction.py) | `TestBitbucketRestriction` | The restrictions of `main` map to fields and notes, no restriction allows a force push, a forbidden read is a degradation, a person sets protection with a PUT and POSTs, signed commits degrade, an agent is refused | [`branch-restriction.yaml`](git/host/bitbucket/recording/branch-restriction.yaml), [`branch-restriction-forbidden.yaml`](git/host/bitbucket/recording/branch-restriction-forbidden.yaml) |
| [`status/test_status.py`](git/host/bitbucket/status/test_status.py) | `TestBitbucketStatus` | Each build is one named, sorted check; the latest status wins; in progress is pending and stopped is failure; the check address is the status URL; both pages are read; an empty name falls back to the key; a ref that is no branch falls back to commit statuses | [`check-status.yaml`](git/host/bitbucket/recording/check-status.yaml) |

**Review comments and the lease push.** The `review-comments` capability is tested per host, against the same kind of
stand-in as the rest of each adapter. A reply never resolves a thread, and a host's refusal of a reply is a refused error.

| Test file | Class | What it proves | Recording |
| --- | --- | --- | --- |
| [`github/test_comment.py`](git/host/github/test_comment.py) | `TestGitHubComment` | The inline and conversation comments are listed in the order posted; an inline comment gives its author, body, place, thread and time; a reply joins its comment's thread; an edited comment is marked; an outdated one keeps its path and has no line; `since` keeps the comments posted or changed at or after it; a reply never resolves a thread; a refused reply is a refused error; a missing pull request is not found; the token is in no answer, log or error | [`recording/comment.json`](git/host/github/recording/comment.json) |
| [`gitlab/test_comment.py`](git/host/gitlab/test_comment.py) | `TestGitLabComment` | The capability is named; every page is read and system notes are skipped; an inline comment has its author, file, line, thread and time; a reply is in its discussion; an edited comment is marked with its change; `since` filters; a reply is posted to the discussion and never resolves it; a refused reply is a refused error; the token is in no answer, log or error | [`cassette/comment.yaml`](git/host/gitlab/cassette/comment.yaml) |
| [`bitbucket/comment/test_comment.py`](git/host/bitbucket/comment/test_comment.py) | `TestBitbucketComment` | Every page is read and the comments are sorted by the time posted; an inline comment has its author, body, file, line, thread and time; a reply stays in its thread across pages; only an edited comment is marked edited; a deleted comment is skipped; `since` filters; a reply is posted under its comment and never resolves the thread; a refused reply raises the refused error | [`comment.yaml`](git/host/bitbucket/recording/comment.yaml) |
| [`plain/comment/test_comment.py`](git/host/plain/comment/test_comment.py) | `TestPlainComment` | The two comment calls answer off, naming the operation and the `review-comments` feature; plain Git declares no review-comments capability; the feature is logged once at `INFO` per adapter and at `DEBUG` after | none |
| [`plain/lease/test_lease.py`](git/host/plain/lease/test_lease.py) | `TestPlainLease` | A matching lease pushes the new commits; a remote that moved since the lease is refused and left as it is; a rewritten branch is refused and nothing is pushed; a lease push with no remote degrades as a push without one does; a long-lived branch is refused even with a matching lease | none, against a local bare remote |

**Small helpers the walk-through does not name.**
[`language/pack/fake/no_comment_style_pack.py`](language/pack/fake/no_comment_style_pack.py) (`NoCommentStylePack`) is a
`FakeLanguagePack` whose `describe` declares no comment style, so `test_failures.py` can show the contract refuses it.
[`pm/linear/fake/graphql_selection.py`](pm/linear/fake/graphql_selection.py) (`GraphqlSelection`: `parse`, `first_at`,
`apply`) reads the selection set of a GraphQL document, with its `first` page sizes, so the Linear stand-in returns only
the fields the adapter asked for. The Notion stand-in answers from one JSON file per response in
[`pm/notion/recording/`](pm/notion/recording/): `bot.json` (the bot user), `database.json` (a database with `Name`, `Status`, `Kind`, `Labels`, `Assignee` and the
relations `Parent` and `Blocked by`) and `database-without-relation.json` (the same database with `Name` and `Status`
only), `users.json` (three people and the bot),
`forbidden-move.json` and `validation-error.json` (HTTP 400), `unauthorized.json` (401), `not-found.json` (404) and
`rate-limited.json` (429).

**What each recording holds**, read from the files:

| Recording | Holds |
| --- | --- |
| [`git/host/github/recording/contract.json`](git/host/github/recording/contract.json) | A list of 20 exchanges (`method`, `path`, `status`, and where needed `query`, `headers`, `body`, `repeat`) on `/api/v3/repos/octo/demo`: the user, the repository, pull requests (list, open, read, files, reviews, merge), the `automerge` label (missing, then created, then present), the check runs and the combined status of one commit, branch protection, a workflow dispatch and its runs, and a release |
| [`git/host/gitlab/cassette/contract.yaml`](git/host/gitlab/cassette/contract.yaml) | `interactions` on `/api/v4`: the user, the token's own details, a user lookup that answers 401, the merge requests of `hscaffold/demo` (a list read twice, a creation, a merge), a protected branch that is missing and then created, a pipeline and a release. [`recorded/cassette/sample.yaml`](git/host/gitlab/recorded/cassette/sample.yaml) holds three interactions for the stand-in's own tests (a list, a creation, and a pipeline read twice) |
| [`git/host/github/recording/comment.json`](git/host/github/recording/comment.json) | The review comments of `octo/demo` pull request 1 (`GET` on `pulls/1/comments`, with their `path` and thread), the conversation comments of issue 1, and the reply posted to comment 101 (`POST .../comments/101/replies`) |
| [`git/host/gitlab/cassette/comment.yaml`](git/host/gitlab/cassette/comment.yaml) | The discussions of merge request 7 of `hscaffold/demo` (`GET`, twice), with their `position` (`new_path`, `new_line`, `old_path`, `old_line`), and the two notes posted to discussions `1a1a1a` and `4d4d4d` |
| [`git/host/bitbucket/recording/comment.yaml`](git/host/bitbucket/recording/comment.yaml) | The comments of pull request 1 of `acme/demo` (`GET` twice, then a `POST`), with their `path` and their parents, read by `serve("comment")` |
| [`git/host/bitbucket/recording/`](git/host/bitbucket/recording/) | One YAML list per topic of `method`, `path`, `status` and a body, all on `/repositories/acme/demo`, or `/user` and `/users/...` for `access.yaml` and `contract.yaml`. `branch-restriction-forbidden.yaml` is one answer, 403. The `failure/` files each hold the one status their name says (404, a 200 with an off-site `next`, 429 three times, 429 then 200, a 200 then a 400, 503, 401) |
| [`pm/jira/recording/project.json`](pm/jira/recording/project.json) | The project `HS` (Harness Scaffold), five issue types (`Initiative`, `Epic`, `Task`, `Bug`, `Sub-task`), six statuses from `Backlog` to `Done`, three users and the account of the caller (`Harness Bot`) |
| [`pm/linear/recording/workspace.json`](pm/linear/recording/workspace.json) | The organisation, the viewer, the team `ENG`, seven states from `Backlog` to `Canceled` and four users. Its labels, projects and issues start empty |
| [`pm/gitlab/recording/project.json`](pm/gitlab/recording/project.json) | The project `acme/tools/demo` in a group namespace, five users, six labels (`Backlog` to `Done`), one board, and empty milestones, issues, epics and links. It is the issues suite's recording, apart from the merge requests of [`git/host/gitlab/cassette/contract.yaml`](git/host/gitlab/cassette/contract.yaml) |
| [`pm/shortcut/recording/workspace.json`](pm/shortcut/recording/workspace.json) | The member, one group, one workflow of six states, and five members (one named `Gone Member`). Its labels, stories, epics, objectives and story links start empty |
| [`pm/trello/recording/trello-api.json`](pm/trello/recording/trello-api.json) | One example answer for each of 13 requests, such as `GET /1/members/me` and `POST /1/cards/{id}/attachments`, for the board `Harness roadmap` and its first list `Backlog`. `TrelloStandIn` builds the six lists itself |
| [`pm/github/recording/answers.json`](pm/github/recording/answers.json) | Twelve named answers: an issue, a user, a project, a milestone, the known users, and the errors `not-found`, `user-not-found`, `label-exists`, `sub-issues-off`, `unknown-operation`, `rest-not-found` and `milestone-exists` |

### The common layer

The common layer, `agents-md`, serves the AI coding tools that have no adapter of their own. It is not registered:
`AgentsMdAdapter` is built directly by its tests, so the contract runs on it without the registry, and the lookup
names it by its ID alone (REQ-T05-11). Its suite is in [`ai/common/`](ai/common/), and it proves:

- **The contract on a layer that is not registered.** `test_md.py` runs every check of `AiAdapterContract`, the
  scopes, the target paths, the capabilities, the headless command and the instruction files, on `AgentsMdAdapter`.
- **Its files and its lacks.** It writes `AGENTS.md` and one `SKILL.md` per skill. Each capability it does not
  implement is one lack, found in `test_lack.py`, and its message names the replacement, which is what the doctor
  reports as a warning (REQ-T05-07). A file left to a full adapter is removed from the layer, and the layer's other
  files stay.
- **The skills call `hscaffold`.** `test_skill.py` checks the six skills, `hscaffold`, `board`, `interview`,
  `release`, `ticket-plan` and `ticket-run`: each holds its front matter, names an `hscaffold` command in backticks,
  holds no script, and never tells the agent to pass `--yes`. No file names a product.
- **The byte limit.** The instructions file is at most 12000 bytes, counted in UTF-8. When the rules of the project
  are longer, `test_upgrade.py` checks that they are cut to fit and that the rules left out are named in the file.
- **The five full adapters are unchanged beside it.** For `claude-code`, `codex`, `gemini`, `cursor` and
  `antigravity`, the files of the tool are the same bytes whether or not the common layer is configured, in either
  order, so adding the layer changes none of them.

### The fakes

The fakes are in [`ai/fake/`](ai/fake/), [`language/pack/fake/`](language/pack/fake/) and
[`git/host/fake/`](git/host/fake/). None of them is a real tool, a real language or a real host, and each one exists
for a test:

| Fake | Role |
| --- | --- |
| [`tool.py`](ai/fake/tool.py) (`FakeAiToolAdapter`) | The reference adapter. It is correct, implements the capabilities it claims and lists the others in `lacks()`, and every adapter is checked against it too. |
| [`silent_ai_tool.py`](ai/fake/silent_ai_tool.py) (`SilentAiToolAdapter`) | A broken adapter that neither implements a capability nor reports it lacking. The contract must refuse it. |
| [`project_only_ai_tool.py`](ai/fake/project_only_ai_tool.py) (`ProjectOnlyAiToolAdapter`) | An adapter whose tool has only the project scope. The suite checks that it refuses the global scope without writing. |
| [`pack.py`](language/pack/fake/pack.py) (`FakeLanguagePack`) | The reference language pack. It is correct, and it is checked against the contract before any real pack. |
| [`incomplete_language_pack.py`](language/pack/fake/incomplete_language_pack.py) (`IncompleteLanguagePack`) | A builder of packs that miss one operation each, so the contract must name the missing operation. |
| [`stand_in_project_pack.py`](language/pack/fake/stand_in_project_pack.py) (`StandInProjectPack`) | The generic pack of a stand-in project, with its five commands declared as `stand-in <name>`. The suite checks the generic pack through it. |
| [`host.py`](git/host/fake/host.py) (`FakeGitHost`) | The reference Git host. It is complete and in memory, with no network, and it has every capability. Every host is checked against it too. |
| [`limited_git_host.py`](git/host/fake/limited_git_host.py) (`LimitedGitHost`) | A host that lacks five capabilities (automerge, accounts, workflows, issue forms and branch protection) and degrades each of their operations, so the degradation rule is checked. |
| [`incomplete_git_host.py`](git/host/fake/incomplete_git_host.py) (`IncompleteGitHost`) | A builder of Git host classes that miss one operation or hook each, so the contract must name the missing one. |
| [`tool.py`](pm/fake/tool.py) (`FakePmToolAdapter`) | The reference project-management adapter. It is in memory, with no network, and it is complete. Every adapter is checked against it too. |
| [`forgetful_pm_tool.py`](pm/fake/forgetful_pm_tool.py) (`ForgetfulPmToolAdapter`) | A broken adapter that the contract must fail on each check, naming the operation. |
| [`incomplete_pm_tool.py`](pm/fake/incomplete_pm_tool.py) (`IncompletePmTool`) | A builder of project-management classes that miss one operation each, so the contract must name the missing one. |

### The QA fleet contracts

The `qa/` folder checks the JSON Schema files of the QA fleet and their examples. The schemas live in
[`schema/`](../../src/hscaffold/module/qa/contract/schema/) and the examples in
[`example/`](../../src/hscaffold/module/qa/contract/example/), one pair per contract of the fleet, and
[`FleetContract`](../../src/hscaffold/module/qa/contract/contract.py) gives the schema, the example and the model of each.

```mermaid
flowchart LR
    Schema[schema file] --> Checker[SchemaChecker]
    Example[example file] --> Checker
    Checker -->|problems| Schema_test[test_schema.py]
    Checker -->|problems and load| Example_test[test_example.py]
    Checker -->|broken copies| Failures[test_failures.py]
```

- [`checker.py`](qa/checker.py) (`SchemaChecker`) validates a value against a schema. It knows the keywords the fleet's
  contracts use, such as `type`, `enum`, `pattern`, `properties`, `required`, `additionalProperties`, `items`, `anyOf`,
  `if` and `then`, and a local `$ref` into `$defs`. Its `unsupported()` names any keyword outside that list, and its
  `problems()` returns one line per problem, as `<JSON pointer>: <what is wrong>`, the root being the empty pointer.
- [`test_schema.py`](qa/test_schema.py) (`TestSchema`) checks the shape of each schema: draft 2020-12, a title, a
  description, an object that forbids additional properties, a description on every property, and a `required` list
  that is exactly the required fields of the model.
- [`test_example.py`](qa/test_example.py) (`TestExample`) checks that each example has no problem against its schema,
  loads into its model, and is written back to the same JSON, with no backslash in a path and one final newline.
- [`test_failures.py`](qa/test_failures.py) (`TestSchemaFailures`) checks that a broken copy of each example fails, naming
  the place, and that the model refuses it, so the contract is not a schema that accepts everything.
- [`test_checker.py`](qa/test_checker.py) (`TestSchemaChecker`) checks the checker itself, one case per supported keyword.

No JSON Schema library is used. None is a dependency of the repository, and the fleet's contracts use a small set of
keywords, so a checker of about two hundred lines of standard Python is enough, and it refuses any keyword it does not
know rather than skipping it.

### The hook contract

The hook folder (`hook/`) checks the hook contract of [I-T13-01](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md),
which [REQ-T13-02](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)
asks of every AI coding tool: one hook contract, the same on every tool. [`contract.py`](hook/contract.py)
(`HookContract`) holds one `check_*` method per rule, and the five test files of the folder call them:

1. [`test_event.py`](hook/test_event.py) (`TestHookEvent`): a recorded event of each wired hook is read into the same
   `HookEvent` whatever the tool, and an event the tool could not have sent is unreadable.
2. [`test_answer.py`](hook/test_answer.py) (`TestHookAnswer`): a refusal gives the tool's blocking answer, with the
   rule and the allowed way in its message, and an allowance exits 0 and writes nothing.
3. [`flow/test_broken.py`](hook/flow/test_broken.py) (`TestBrokenEvent`): a guard refuses a broken event, and the
   other hooks allow it with a warning.
4. [`test_wiring.py`](hook/test_wiring.py) (`TestHookWiring`): each hook is wired to the event it names, or lacks it
   with a replacement, and the shipped templates call each wired hook and no other.
5. [`flow/test_secret.py`](hook/flow/test_secret.py) (`TestSecret`): a credential planted in the environment and in
   each event is in no output and no log.
6. [`failure/test_failure.py`](hook/failure/test_failure.py) (`TestGuardFailure`): each tool declares its own fail-closed
   form, which `check_fail_closed` of [`contract.py`](hook/contract.py) checks in the templates. A failing guard refuses
   its action, a template that loses the setting fails the suite, and a tool with no such form reports the lack.

**How the adapters are found.** `HookContract.discover()` asks the `Registry` for every `ai-tool` adapter, and keeps
the mapping of each adapter whose `hook_mapping()` is not `None`, by the adapter's `ID`. The `conftest.py` of the folder
parametrises every test over those mappings, so a new adapter with a mapping joins the five tests without any change to
them. The first-party tools with a mapping are Claude Code, Codex, Gemini CLI and Cursor. Antigravity has no hook
mapping today, so it is not judged by this folder: the contract covers what a tool declares, and a tool that declares
nothing is left out rather than failed.

**The recordings.** Each tool has one file in [`hook/recording/`](hook/recording), named after its `ID`
(`claude-code.json`, `codex.json`, `cursor.json`, `gemini.json`). It holds one event per wired hook, in the tool's own
shape, with the working folder written as `<cwd>`. The contract fills that placeholder with the test's own folder, and
it checks that the recording holds one event for each wired hook and no other.

**Adding a recording for a new adapter.** Once the adapter has a `hook_mapping()`:

1. Write its recording as `hook/recording/<ID>.json`, with one event for each hook it wires, in the tool's own event
   shape, and `<cwd>` where the working folder goes.
2. Add its shipped template files to `HookContract.TEMPLATES`, under its `ID`, so that the template check finds them.
3. Run the folder. The new mapping appears in the parametrised tests by its `ID`.

**Running one tool.** The tests are parametrised by the tool's `ID`, so `-k` selects one tool's cases, for example
`uv run pytest tests/contract/hook -k codex -n 2`.

### The brief suite

The brief suite, `brief/`, checks that text from outside the engine is data and never an instruction
([REQ-T08-09](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
`PlantedTool` is a stand-in executable that records what it was asked and answers nothing else. `conftest.py` launches it
through every headless AI adapter (Claude Code, Codex, Gemini, Cursor, OpenCode and Antigravity), with a `sh` launcher on
Linux and macOS and a `.cmd` launcher on Windows. `test_planted.py` plants one instruction in each of four outside texts:
an issue body, a tracker comment, a captured page and an MCP result. It checks that the run asks for nothing beyond the
request, that the worktree and the remote are left as they were, and that the progress event holds no planted text.
`test_delimiter.py` checks that a closing `</untrusted>` written inside an issue body does not end the block early, so the
planted text stays inside it. `test_template.py` checks the shipped brief templates through `BriefTemplateCheck`: each
untrusted text sits in its block, and the `untrusted-briefs` section of [`app.yaml`](../../src/hscaffold/conf/app.yaml) lists
the same templates and fields. The suite runs on Windows, macOS and Linux, as [the platforms](../../docs/specs/05-non-functional/platforms.md) require.

### The guide suite

[`guide/`](guide/) checks the two guides that teach a person to write a language pack or an adapter, under
[`docs/technical/guides/`](../../docs/technical/guides/) ([REQ-T11-05](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)).
A guide is a Markdown page whose sample files are fenced blocks, each opened by a `<!-- file: <path> -->` marker. The
suite follows each guide step by step, so the sample that a guide describes is the one that the tests run:

1. **GuideScript** ([`script.py`](guide/script.py)) reads one page. It lists its second-level headings outside fenced
   blocks, returns the text of one section, and collects each marked block by its path, refusing a path given twice.
   It lists the non-empty lines of the bash blocks and the entry points of the page's `pyproject.toml`. `install` writes
   the `src/` files of the page into a folder without their `src/` prefix, then installs the package with its entry
   points declared.
2. **The fixtures** ([`conftest.py`](guide/conftest.py)) give a throw-away `site` folder, removed from the import path
   and from `sys.modules` after each test, and the harness configuration and the agent request that the adapter checks
   need.
3. **TestPackGuide** ([`test_pack.py`](guide/test_pack.py)) checks that the pack guide has its eight headings in order
   and names the `hscaffold.language_packs` group and the contract command. It installs the sample pack
   `hscaffold-sample-pack`, then checks that the registry lists `sample` and loads `SamplePack`. It runs every check of
   `LanguagePackContract` on that pack, and runs the language pack contract suite on it in a child process, which must pass.
4. **TestAdapterGuide** ([`test_adapter.py`](guide/test_adapter.py)) does the same for the adapter guide: its eight
   headings in order, its kind table with the three kinds and their entry-point groups, the scopes and credentials
   sections, and the single entry point `sample`. The registry loads `SampleToolAdapter`, which runs every check of
   `AiAdapterContract`, and the AI tool contract suite runs on it in a child process.
5. **TestGuideScript** ([`test_script.py`](guide/test_script.py)) tests the script on a small guide written in the test:
   headings outside fences, sections, a missing section, the markers, a path given twice, the commands, the entry points,
   a guide without a `pyproject.toml`, and that `install` writes only the sources and loads through the registry.

### Adding an adapter or a pack to the suite

A new adapter or pack joins the suite with no change to the tests:

1. Write it in its own folder: an adapter under `src/hscaffold/extension/adapter/ai/<tool>/`, subclassing `AiToolAdapter`, with
   its `ID`; a Git host adapter under `src/hscaffold/extension/adapter/git/<host>/`, subclassing `GitHostAdapter` of
   [`host.py`](../../src/hscaffold/extension/adapter/git/host.py), with its `ID`; a pack
   under `src/hscaffold/extension/pack/<name>/`, subclassing `LanguagePack`, with its `INTERFACE_VERSION`.
2. Register it: an AI coding tool adapter under the `ai-tool` kind of the `Registry`, a Git host adapter under the
   `hscaffold.git_hosts` group of its package's entry points, named after its `git.host` value, and a pack under the
   `hscaffold.language_packs` group of its package's entry points.
3. Run the suite. `conftest.py` parametrises every test over it, so its scopes, paths, capabilities, commands, operations
   and reserved operations are checked the first time.

A project-management adapter follows the same steps: it is written in `src/hscaffold/extension/adapter/pm/<tool>/`, subclassing
`ProjectToolAdapter` of [`tool.py`](../../src/hscaffold/extension/adapter/pm/tool.py) with its `ID`, and it is
registered under the `hscaffold.pm_tools` group of its package's entry points. The suite then checks it with the others.

A first-party Git host or project-management adapter that calls a real service runs the contract against its own
recording instead, in the test folder that mirrors its package: `hscaffold.extension.adapter.pm.jira.adapter` runs in
`pm/jira/`, `hscaffold.extension.adapter.pm.github.adapter` in `pm/github/project/`, and
`hscaffold.extension.adapter.pm.notion.notion` in `pm/notion/`. That folder's `conftest.py`
builds the adapter on its recording, and its tests call the checks of the contract. `AdapterSuite` of
[`suite.py`](suite.py) finds that `conftest.py`, and the generic `conftest.py` then leaves the adapter out, so that it
never builds it without its recording and never reaches the real service. An adapter of another package, or one with
no such folder, such as `NoToolAdapter`, stays in the generic suite. The GitLab adapter, `hscaffold.extension.adapter.git.gitlab.gitlab`,
is an example: it runs in [`git/host/gitlab/`](git/host/gitlab/), against the recorded GitLab API of that folder.

## 🕸️ Code graph

![graphify graph of tests/contract](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `RecordedJiraApi` (107 edges),
`RecordedGitHubApi` (85), `GitLabStandIn` (70), `TrelloStandIn` (63), `RecordedBitbucketServer` (62), `RepositoryBoard` (51)
and `ShortcutStandIn` (50).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/contract
```

## 📁 Structure

```text
tests/contract/
├── README.md                            # This page
├── suite.py                             # AdapterSuite: tells whether an adapter runs the contract in a folder of its own
├── test_suite.py                        # TestAdapterSuite: the folder it mirrors and the conftest it looks for
├── ai/
│   ├── conftest.py                      # Parametrises adapter_class over the fakes and the registry
│   ├── contract.py                      # AiAdapterContract: the checks, one check_* per rule
│   ├── test_contract.py                 # TestAiAdapterContract: runs every check on every adapter
│   ├── test_failures.py                 # TestAiAdapterContractFailures: the broken fakes must fail
│   ├── catalog/                         # The catalog suite: the command of each tier and level, and the lacks
│   │   ├── conftest.py                  # Parametrises the adapters and their tier and level cases
│   │   ├── test_catalog.py              # TestCatalog: the catalogue of each provider and its models
│   │   ├── test_command.py              # TestCommand: the headless command for every tier and level
│   │   ├── test_lack.py                 # TestLack: the levels and turn limits a tool lacks are reported
│   │   └── test_reasoning.py            # TestReasoning: each level gives the provider's setting
│   ├── fake/                            # The reference, silent and project-only adapters
│   │   ├── project_only_ai_tool.py
│   │   ├── silent_ai_tool.py
│   │   └── tool.py
│   ├── pack/                            # The pack suite: the workflow packs, neutral and run on every headless adapter
│   │   ├── conftest.py                  # Parametrises the adapters and the stand-in adapter builder
│   │   ├── test_check.py                # TestShippedPackCheck: the shipped packs pass, a named model, provider or tool is refused
│   │   ├── test_lack.py                 # TestPackLack: the lacks are reported, and a lacking headless does not start
│   │   ├── test_rendering.py            # TestAgentPackRendering: the agent pack is provider-neutral for every adapter
│   │   ├── test_run.py                  # TestShippedPackRun: default, quick and thorough give the same results everywhere
│   │   └── fake/                        # The stand-in executable and the performer of agent steps
│   │       ├── performer.py
│   │       └── tool.py
│   └── headless/                        # The headless suite: each tool run end to end against a stand-in
│       ├── conftest.py                  # Parametrises tool_case over the four tools and writes the launchers
│       ├── stand_in_tool.py             # StandInTool: records the call and prints a canned answer
│       ├── test_contract.py             # TestHeadlessContract: the command line, the limits and the answer
│       └── test_unavailable.py          # TestHeadlessUnavailable: a missing tool is refused with its fix
├── ai/rule/test_layout.py               # TestRuleLayouts: the four rule layouts place one block, once
├── ai/common/                         # The common layer, agents-md: its contract, its files and its limit
│   ├── test_md.py                       # TestAgentsMdAdapter: the contract checks on the layer, and its files
│   ├── test_lack.py                     # TestAgentsMdLack: each capability it lacks is reported with its replacement
│   ├── test_skill.py                    # TestAgentSkills: the six skills, their front matter and their commands
│   ├── test_upgrade.py                  # TestCommonLayerUpgrade: the upgrade, the byte limit and the five full adapters
│   ├── output/test_output.py            # TestAgentsMdOutputReader: the output of the layer is always refused
│   └── rule/test_layout.py              # TestAgentsMdRuleLayout: the layout of the instructions file and its limit
├── brief/                               # The brief suite: text from outside the engine is data, never an instruction
│   ├── conftest.py                      # Parametrises the headless adapters and launches the planted stand-in
│   ├── planted_tool.py                  # PlantedTool: the stand-in executable that records the planted instructions
│   ├── test_planted.py                  # TestPlantedInstruction: the four planted texts through every headless adapter
│   ├── test_delimiter.py                # TestDelimiter: a closing delimiter inside an issue body stays in its block
│   └── test_template.py                 # TestBriefTemplates: the shipped brief templates hold their untrusted fields in blocks
├── guide/                               # The guide suite: the two guides, followed step by step
│   ├── conftest.py                      # The throw-away site, the harness configuration and the agent request
│   ├── script.py                        # GuideScript: reads a guide's headings, sections, files and entry points
│   ├── test_adapter.py                  # TestAdapterGuide: the adapter guide, its sample and the AI tool contract
│   ├── test_pack.py                     # TestPackGuide: the pack guide, its sample and the language pack contract
│   └── test_script.py                   # TestGuideScript: the script, on a small guide of its own
├── hook/                                # The hook contract of I-T13-01, for every adapter with a hook mapping
│   ├── conftest.py                      # Parametrises mapping over the adapters that have one, and the folder fixtures
│   ├── contract.py                      # HookContract: the checks, one check_* per rule, and the recorded events
│   ├── test_answer.py                   # TestHookAnswer: the blocking answer of a refusal and the silent allowance
│   ├── test_event.py                    # TestHookEvent: each recorded event is read the same way for every tool
│   ├── test_wiring.py                   # TestHookWiring: the wiring of each hook and the shipped templates
│   ├── flow/                            # The hook flow with a broken or a secret-bearing event
│   │   ├── test_broken.py               # TestBrokenEvent: a guard refuses a broken event, the others warn
│   │   └── test_secret.py               # TestSecret: a planted credential reaches no output and no log
│   └── recording/                       # One recorded event per wired hook, for each tool
├── git/host/
│   ├── conftest.py                      # Parametrises adapter_class over the fakes and the hosts with no suite of their own
│   ├── contract.py                      # GitHostContract: the checks, one check_* per rule
│   ├── test_contract.py                 # TestGitHostContract: runs every check on every Git host
│   ├── test_failures.py                 # TestGitHostContractFailures: the incomplete hosts must fail, naming the operation
│   ├── test_registration.py             # TestGitHostRegistration: the entry-point registration
│   ├── fake/                            # The reference and limited hosts, and the builder of incomplete hosts
│   │   ├── host.py
│   │   ├── incomplete_git_host.py
│   │   └── limited_git_host.py
│   ├── bitbucket/                       # The Bitbucket adapter, run against its recorded API (see its table above)
│   │   ├── conftest.py                  # serve(name): starts the recorded server and points the adapter at it
│   │   ├── test_contract.py             # TestBitbucketContract
│   │   ├── test_registration.py         # TestBitbucketRegistration
│   │   ├── access/test_access.py        # TestBitbucketAccess
│   │   ├── branch/test_branch.py        # TestBitbucketBranch
│   │   ├── degradation/test_degradation.py  # TestBitbucketDegradation
│   │   ├── failure/test_failure.py      # TestBitbucketFailure
│   │   ├── pull/test_pull.py            # TestBitbucketPullRequest
│   │   ├── restriction/test_restriction.py  # TestBitbucketRestriction
│   │   ├── status/test_status.py        # TestBitbucketStatus
│   │   ├── fake/                        # adapter/adapter.py, handler/handler.py, server/server.py
│   │   └── recording/                   # access, branch, branch-restriction(-forbidden), check-status, contract, pull-request .yaml, and failure/*.yaml
│   ├── gitlab/                          # The GitLab adapter, run against its recorded API
│   │   ├── conftest.py                  # The token, the recorded server and the GitConfig
│   │   ├── test_contract.py             # TestGitLabContract
│   │   ├── test_documentation.py        # TestGitLabDocumentation
│   │   ├── test_secrecy.py              # TestGitLabSecrecy
│   │   ├── cassette/contract.yaml       # The recorded GitLab REST v4 answers of the contract
│   │   └── recorded/                    # handler.py, server.py, test_server.py and cassette/sample.yaml
│   ├── github/                          # The GitHub adapter, run against its recorded API
│   │   ├── test_doctor.py               # TestDoctor: the scope warning of the doctor
│   │   ├── conftest.py                  # Builds GitHubAdapter on the replay, with the token and the config of one project
│   │   ├── test_contract.py             # TestGitHubContract: runs the Git host checks on GitHubAdapter
│   │   ├── test_secret.py               # TestGitHubSecrecy: the token is in no log, answer or error
│   │   ├── recording/
│   │   │   └── contract.json            # The recorded GitHub exchanges the replay serves
│   │   └── replay/                      # The replay server: answers each request from the recording
│   │       ├── handler.py
│   │       └── server.py
│   └── plain/                           # The plain Git adapter, run on local repositories, offline
│       ├── conftest.py                  # Builds PlainGitAdapter on bare, clone and lonely repositories, with the offline fixture
│       ├── test_branches.py             # TestPlainGitBranches: the branch listing and the deletion on the remote
│       ├── test_contract.py             # TestPlainGitContract: runs the Git host checks, and the hosting calls answer off
│       ├── test_offline.py              # TestOfflineFixture: the offline fixture refuses a non-loopback connection
│       ├── test_done.py                 # TestPlainGitDone: the base branch and the merged check from Git alone
│       └── test_push.py                 # TestPlainGitPush: the push, the no-remote answer and the refused push
├── interview/skill/
│   ├── conftest.py                      # Parametrises interview_case over the six tool and scope cases
│   └── test_skill.py                    # TestInterviewSkill: the skill's paths, manifest, doctor and text
├── language/pack/
│   ├── conftest.py                      # Parametrises pack_class over the fake and the registered packs
│   ├── contract.py                      # LanguagePackContract: the checks, one check_* per rule
│   ├── test_contract.py                 # TestLanguagePackContract: runs every check on every pack
│   ├── test_failures.py                 # TestLanguagePackContractFailures: the broken packs must fail
│   ├── test_registration.py             # TestLanguagePackRegistration: the entry-point registration
│   └── fake/                            # The reference pack and the builder of incomplete packs
│       ├── incomplete_language_pack.py
│       ├── no_comment_style_pack.py
│       ├── pack.py
│       └── stand_in_project_pack.py
├── pm/
    ├── conftest.py                      # Parametrises adapter_class over the fake and the adapters with no suite of their own
    ├── contract.py                      # PmAdapterContract: the checks, one check_* per rule
    ├── test_contract.py                 # TestPmAdapterContract: runs every check on every adapter
    ├── test_failures.py                 # TestPmAdapterContractFailures: the broken stand-ins must fail
    ├── test_registration.py             # TestPmAdapterRegistration: the entry-point registration
    ├── fake/                            # The reference and forgetful adapters, and the builder of incomplete ones
    │   ├── forgetful_pm_tool.py
    │   ├── incomplete_pm_tool.py
    │   └── tool.py
    ├── github/                          # The adapters of GitHub's own tools
    │   │                                # The GitHub Projects adapter, run against its recorded API
    │   ├── conftest.py                  # Builds GitHubProjectAdapter on the recording, with the token and the config of one project
    │   ├── test_board.py                # TestGitHubProjectBoard: the project, the items and the idempotent creation
    │   ├── test_contract.py             # TestGitHubProjectContract: runs the project-management checks on the adapter
    │   ├── test_link.py                 # TestGitHubProjectLink: the sub-issue, the task list and the blocked-by mentions
    │   ├── test_move.py                 # TestGitHubProjectMove: the columns, the three requests and the assignee kept
    │   ├── test_token.py                # TestGitHubProjectToken: the bearer token, the scopes and the secrecy of the token
    │   ├── api/
    │   │   └── test_client.py           # TestGitHubApiClient: the retries, the failures and the errors of the client
    │   ├── query/
    │   │   └── test_document.py         # TestGitHubApiClientDocuments: one document per operation, read by name
    │   ├── recording/
    │   │   ├── answers.json             # The recorded answers of the stand-in, by operation
    │   │   ├── api.py                   # RecordedGitHubApi: the stand-in GitHub API on 127.0.0.1
    │   │   ├── board.py                 # RepositoryBoard: the in-memory state of one repository
    │   │   └── handler.py               # ApiRequestHandler: answers each request of the stand-in
    │   └── scope/
    │       └── test_page.py             # TestGitHubProjectScopePage: the scope page matches the declared scopes
    ├── gitlab/                          # The GitLab issues adapter, run against a stand-in written from GitLab's documented answers
    │   ├── conftest.py                  # Starts GitLabStandIn and builds GitLabIssueAdapter on its client, with the token and the project
    │   ├── item/                        # The issues as items, and their assignees
    │   │   ├── test_assignee.py         # TestGitLabAssignee: the users, the claims and the assignee across moves
    │   │   └── test_item.py             # TestGitLabItem: the issues as items, their labels, milestones and fingerprints
    │   ├── fake/                        # The stand-in server, its handler and its workspace
    │   │   ├── handler.py               # GitLabStandInHandler: routes each request to the workspace
    │   │   ├── server.py                # GitLabStandIn: the server, its scripted failures and its switches
    │   │   └── workspace.py             # GitLabWorkspace: the issues, labels, milestones, epics and boards in memory
    │   ├── recording/
    │   │   └── project.json             # The recorded GitLab project, its users, labels and board
    │   ├── scope/
    │   │   └── test_page.py             # TestGitLabIssueScopePage: the scope page matches the declared scopes
    │   ├── test_board.py                # TestGitLabBoard: the roadmap's issues, milestones, labels, board and access check
    │   ├── test_contract.py             # TestGitLabIssueContract: runs the project-management checks on GitLabIssueAdapter
    │   ├── test_link.py                 # TestGitLabLink: the epic parent and the blocked-by links, with their fallbacks
    │   ├── test_move.py                 # TestGitLabMove: the column labels, closing and reopening, and the refused moves
    │   └── test_token.py                # TestGitLabToken: the token, the rate limits, the keyring and the secrecy
    ├── jira/                            # The Jira adapter, run against its recorded Jira Cloud stand-in
    │   ├── conftest.py                  # Builds JiraAdapter on the stand-in, with the credential and the configuration of one project
    │   ├── test_board.py                # TestJiraBoard: items, links, versions, labels, accounts and the claim
    │   ├── test_contract.py             # TestJiraContract: runs the project-management checks on JiraAdapter
    │   ├── test_credential.py           # TestJiraCredential: the permissions and the credential, never leaked
    │   ├── test_registration.py         # TestJiraRegistration: the entry-point registration
    │   ├── test_workflow.py             # TestJiraWorkflow: the moves on the open and the linear workflows
    │   ├── api/                         # The recorded Jira Cloud stand-in: the server and its handler
    │   │   ├── handler.py
    │   │   ├── server.py
    │   │   └── test_server.py           # TestRecordedJiraApi: the stand-in answers as the recording says
    │   └── recording/
    │       └── project.json             # The recorded Jira Cloud project, its statuses, types and users
    ├── linear/                          # The Linear adapter, run against its recorded API
    │   ├── conftest.py                  # Builds LinearAdapter on the stand-in, with the client, the token and the fixtures
    │   ├── test_assignee.py             # TestLinearAssignee: the accounts and the assignee across moves
    │   ├── test_board.py                # TestLinearBoard: items, links, milestones, labels and the access check
    │   ├── test_contract.py             # TestLinearContract: runs the project-management checks on LinearAdapter
    │   ├── test_move.py                 # TestLinearMove: the columns and the refused moves
    │   ├── test_token.py                # TestLinearToken: the token sources, retries, errors and masking
    │   ├── fake/                        # Linear's stand-in server, its handler and its workspace
    │   │   ├── handler.py               # LinearStandInHandler: answers one POST of the stand-in
    │   │   ├── server.py                # LinearStandIn: a local HTTP stand-in that answers from the recording
    │   │   └── workspace.py             # LinearWorkspace: the in-memory workspace and its GraphQL operations
    │   └── recording/                   # Linear's recorded workspace
    │       └── workspace.json           # The recorded Linear API the stand-in answers from
    ├── notion/                          # The Notion adapter, run against a local stand-in server
    │   ├── conftest.py                  # Starts NotionStandIn and builds NotionAdapter on it, with a token from the environment
    │   ├── test_board.py                # TestNotionBoard: the board, its items and their links
    │   ├── test_contract.py             # TestNotionContract: runs the project-management checks on NotionAdapter
    │   ├── test_failures.py             # TestNotionFailures: the forbidden move and the missing relation properties
    │   ├── test_registration.py         # TestNotionRegistration: the entry-point registration
    │   ├── recording/                   # Notion's recorded JSON answers, one file per response
    │   └── server/                      # NotionStandIn and its request handler
    ├── recorded/                        # The adapters built on the recorded API of their tool
    │   └── tools.py                     # RecordedTools: builds adapters on the recorded API of their tool
    ├── shortcut/                        # The Shortcut adapter, run against a recorded REST API, on a local stand-in server
    │   ├── conftest.py                  # Starts the stand-in and builds ShortcutAdapter on its client, with the token
    │   ├── test_assignee.py             # TestShortcutAssignee: the members, the claims and the owners
    │   ├── test_board.py                # TestShortcutBoard: the items, the epics, the links, the labels and the issues
    │   ├── test_contract.py             # TestShortcutContract: runs the project-management checks on ShortcutAdapter
    │   ├── test_move.py                 # TestShortcutMove: the columns, the moves, the forbidden moves and the closing
    │   ├── test_token.py                # TestShortcutToken: the token, the refusals and the rate limits
    │   ├── fake/                        # The stand-in server, its handler and its workspace
    │   │   ├── handler.py               # ShortcutStandInHandler: routes each request to the workspace
    │   │   ├── server.py                # ShortcutStandIn: the server, its scripted failures and its refusals
    │   │   └── workspace.py             # ShortcutWorkspace: the stories, epics, objectives and labels in memory
    │   └── recording/                   # Shortcut's recorded workspace
    │       └── workspace.json           # The recorded workspace the stand-in answers from
    └── trello/                          # The Trello adapter, run against a stand-in of its recorded API
        ├── conftest.py                  # Starts TrelloStandIn and builds TrelloAdapter on TrelloApi, with the key and token of the store
        ├── test_contract.py             # TestTrelloContract: runs every check on TrelloAdapter
        ├── test_registration.py         # TestTrelloRegistration: the entry point, and a trello configuration
        ├── test_secret.py               # TestTrelloSecrets: neither the key nor the token in a log, answer or error
        ├── test_workflow.py             # TestTrelloWorkflow: a forbidden move, and a board with a missing list
        ├── recording/                   # Trello's recorded answers
        │   └── trello-api.json          # The recorded Trello answers that the stand-in follows
        └── server/                      # Trello's stand-in server and its handler
            ├── handler.py               # RecordedApiHandler: answers each request in the recorded shape
            ├── server.py                # TrelloStandIn: the board, its lists, its cards and the forbidden moves
            └── test_server.py           # TestTrelloStandIn: the stand-in answers in the recorded shape
└── qa/                                  # The QA fleet contracts: the schemas and the examples of the fleet
    ├── checker.py                       # SchemaChecker: the JSON Schema keywords the fleet's contracts use
    ├── test_checker.py                  # TestSchemaChecker: one case per supported keyword
    ├── test_example.py                  # TestExample: each example validates and loads into its model
    ├── test_failures.py                 # TestSchemaFailures: each broken copy fails, naming its place
    └── test_schema.py                   # TestSchema: the shape of each schema
```

## 🚀 Usage

The suite runs with the other tests of the repository. To run it on its own, from the root of the repository:

```bash
uv run pytest tests/contract -n 2
```

A failure names the adapter, the host or the pack and the rule, for instance `Adapter 'claude-code': the global scope allows the
repository-only kind ...`, `Git host adapter 'UnguardedMerge (fake)': the reserved operation 'merge_pull_request' did not
refuse an agent.`, or `Language pack 'Without_scan': the operation 'scan' is missing.`, so the fix is in that adapter, host or
pack, never in the check.

## ✅ Testing

```bash
uv run pytest tests/contract -n 2
```

The catalog suite alone runs with `uv run pytest tests/contract/ai/catalog -n 2`, and it uses the same stand-in.

The pack suite alone runs with `uv run pytest tests/contract/ai/pack -n 2`. Its run tests start the stand-in executable
in the same way as the headless suite, so they need the packages of the repository installed, as `uv sync` does.

The brief suite alone runs with `uv run pytest tests/contract/brief -n 2`. Its planted-instruction tests start the stand-in
executable in a child process, so they need the packages of the repository installed, as `uv sync` does.

The guide suite alone runs with `uv run pytest tests/contract/guide -n 2`. Its two guide tests start the contract
suites in child processes, so they need the packages of the repository installed, as `uv sync` does.

The headless suite alone runs with `uv run pytest tests/contract/ai/headless -n 2`. It starts real
subprocesses, so it is the one part of the suite that depends on the operating system: the launcher is a `sh`
script on Linux and macOS and a `.cmd` file on Windows, and the suite runs on all three.

The Linear suite alone runs with `uv run pytest tests/contract/pm/linear -n 2`. It makes no network call: its
stand-in answers from the recording on a local port, and the suite runs on Windows, macOS and Linux.

The plain Git suite alone runs with `uv run pytest tests/contract/git/host/plain -n 2`. It makes no network call: its
repositories are local, under `tmp_path`, and the `offline` fixture turns any socket connection into an error. Its
`bare` remote and `clone` are built with the `git` command, so Git must be installed; the suite runs in the CI matrix
on Linux, Windows and macOS.

The Shortcut suite alone runs with `uv run pytest tests/contract/pm/shortcut -n 2`. It makes no network call: the
stand-in server listens on `127.0.0.1` and answers from [`recording/workspace.json`](pm/shortcut/recording/workspace.json),
so the suite runs on Windows, macOS and Linux ([Platforms](../../docs/specs/05-non-functional/platforms.md)). Its token
comes from the environment or from the keyring stand-in, never from a file.

The GitLab issues suite alone runs with `uv run pytest tests/contract/pm/gitlab -n 2`. It calls no live instance: the
stand-in listens on `127.0.0.1` and answers from [`recording/project.json`](pm/gitlab/recording/project.json). It is not
the Git host suite of `git/host/gitlab/`, which runs on its own cassette.

The Jira run alone runs with `uv run pytest tests/contract/pm/jira -n 2`. It calls no live site: its stand-in answers
from the recording, and the `no_proxy` fixture clears the proxy variables, so the calls reach that stand-in only.

The GitHub Projects suite runs with `uv run pytest tests/contract/pm/github -n 2`. It calls no real service: the
stand-in is `RecordedGitHubApi`, on `127.0.0.1`, and the token is a fixture that the tests check never reaches a log record,
an answer or an error.

The failure tests check the contract itself: a contract that passes a broken adapter, host or pack would be a gap in the
suite, not in the adapter.

The Trello suite alone runs with `uv run pytest tests/contract/pm/trello -n 2`. It talks to the local stand-in only, on
`127.0.0.1`, with the key and token of `TrelloStandIn`, so it needs no Trello account and runs on Windows, macOS and
Linux.

The hook suite alone runs with `uv run pytest tests/contract/hook -n 2`. It makes no network call: each tool's events
come from its recording in [`hook/recording/`](hook/recording), and the hooks run in the test's own folder. The
requirement asks for the same result on Windows, macOS and Linux ([Platforms](../../docs/specs/05-non-functional/platforms.md)),
which the folder does not yet prove on each system. One tool's cases run with `-k`, as in [How it works](#the-hook-contract).

The QA fleet suite alone runs with `uv run pytest tests/contract/qa -n 2`. It makes no network call, and it reads only the
schema and example files of the module, so it runs the same way on Windows, macOS and Linux
([Platforms](../../docs/specs/05-non-functional/platforms.md)).

## 📖 Related documentation

- [REQ-T04-11, Shortcut](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md)
- [REQ-T04-04, GitLab issues and boards](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)
- [REQ-T04-09, the Trello adapter](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md)
- [REQ-T13-02, one hook contract for every AI coding tool](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)
- [I-T13-01, hook contract](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)
- [Platforms](../../docs/specs/05-non-functional/platforms.md)
- [REQ-T08-03, no credential in a configuration file or a log](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [I-T04-01, the project-management adapter interface](../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [REQ-T04-01, one interface for every project-management tool](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [REQ-T04-06, no tool: the roadmap stays in files](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [REQ-T04-08, Linear](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md)
- [REQ-T04-07, assignees of the board items](../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [D6, the project-management tools of the first release](../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [D44, a verified assignee before a ticket is planned or run](../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [I-T05-01, the adapter interface](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [REQ-T05-01, one interface for every AI coding tool](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)
- [REQ-T05-06, project and global scopes](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [REQ-T05-07, what a tool lacks is degraded and reported](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [E-F3-03, installation scope](../../docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [BR-F3-05, what belongs to one repository never goes to the global scope](../../docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [REQ-T03-01, one interface for every Git host](../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [GitHub Projects adapter: least-privilege scopes](../../docs/technical/adapters/github-projects.md)
- [I-T03-01, the Git host adapter interface](../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [REQ-T08-04, agents never take the actions reserved to a person](../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [D5, the Git hosts of the first release](../../docs/specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)
- [REQ-T03-05, plain Git with the hosting features off](../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [REQ-T03-06, the CI pipeline of each host](../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [UC-F6-04, publish a branch with its automerge pull request](../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)
- [UC-F5-05, verify a ticket](../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [I-T02-01, the language pack interface](../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [REQ-T02-01, a language is added by a pack](../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
- [I-T01-03, the registry of packs and adapters](../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [REQ-T01-05, packs and adapters found through a registry](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [D3, language packs](../../docs/specs/06-decisions/product/d3-language-packs.md)
- [Platforms](../../docs/specs/05-non-functional/platforms.md)
- [I-T06-01, the agent run contract](../../docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [REQ-T06-02, agents started through the AI coding tool adapter](../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
- [REQ-T05-02, Claude Code](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md)
- [REQ-T05-03, Codex](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md)
- [REQ-T05-04, Gemini CLI](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md)
- [REQ-T05-05, Cursor](../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md)
- [BR-F5-10, each agent kind runs on its tier](../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [UC-F5-04, run a ticket in waves](../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [Platforms](../../docs/specs/05-non-functional/platforms.md)
- [The adapters of the AI coding tools](../../src/hscaffold/extension/adapter/ai/README.md)
- [The adapters of the Git hosts](../../src/hscaffold/extension/adapter/git/README.md)
- [E-F8-01, QA persona](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [E-F8-02, scenario](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [E-F8-03, verdict](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [E-F8-04, bug report](../../docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [BR-F8-03, every bug cites the specification it contradicts](../../docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [The QA fleet module](../../src/hscaffold/module/qa/README.md)
- [The QA fleet contract schemas](../../src/hscaffold/module/qa/contract/schema/)

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of SimpleERP's ticket harness · Apache-2.0</sub></p>
