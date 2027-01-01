🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P4: Git hosts, project management and credentials

# 🛣️ P4: Git hosts, project management and credentials

**Status:** ✅ specified

> [!NOTE]
> P4 builds the adapters that let the harness talk to a team's Git host (GitHub, GitLab, Bitbucket, plain Git) and project-management tool (GitHub Projects, Jira, GitLab issues and boards), and the keyring that holds their credentials.
> It builds the interfaces and their first implementations only. The orchestrator that uses them is P5, and the board and GitFlow commands that use them are P6.
> Besides GitHub Projects, Jira and GitLab, it adds four project-management tools (Linear, Trello, Notion, Shortcut), the scan of the skills and hooks before they are written, and the pipelines of projects with images, an API or front ends. A project that chooses none of them sees no change ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## <a id="goal"></a>🎯 Goal

At the end of P4, a [platform engineer](../../../01-users/personas/u04-platform-engineer.md) can store a token once in the
operating system's keyring, point `harness.yaml` at a Git host and a project-management tool, and run
`hscaffold doctor` to see that each adapter reaches its service with the least privilege it needs. An
[adapter contributor](../../../01-users/personas/u07-adapter-contributor.md) can read the two interfaces and add a host or a
tool without changing the engine.

- **Credentials never leave the keyring.** Tokens live in Keychain, Windows Credential Manager or Secret Service,
  environment variables override them in CI, and no token appears in a file or a log
  ([T8](../../../03-technical/t08-credentials-and-safety/README.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- **One interface for every Git host.** GitHub, GitLab, Bitbucket and plain Git answer the same calls: branches, pull
  requests, labels, automerge, CI status, branch protection and issue forms
  ([T3](../../../03-technical/t03-git-host-adapters/README.md), [D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md)).
- **One CI pipeline per host.** The pipeline file of each host is generated and managed like any other generated file
  ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/README.md)).
- **One interface for every project-management tool.** GitHub Projects, Jira and GitLab issues and boards create,
  link, move and read items, with columns mapped in `harness.yaml`, and a project with no tool keeps its roadmap in
  files ([T4](../../../03-technical/t04-project-management-adapters/README.md), [D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md)).
- **Seven project-management tools.** Linear, Trello, Notion and Shortcut answer the same calls as GitHub Projects, Jira and GitLab ([REQ-T04-08](../../../03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md), [REQ-T04-09](../../../03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md), [REQ-T04-10](../../../03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md), [REQ-T04-11](../../../03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md)), and every item carries its assignee ([REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- **Skills and hooks scanned before they are written.** The commands they run, their network access and their secrets are reported as questions to the person before the write ([REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).
- **Every adapter is proven by one contract test suite** that each implementation must pass, in `tests/contract/`.

## <a id="scope"></a>🧺 Scope

**Capabilities**

- [⚙️ T3 Git host adapters](../../../03-technical/t03-git-host-adapters/README.md)
- [⚙️ T4 Project-management adapters](../../../03-technical/t04-project-management-adapters/README.md)
- [⚙️ T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md)

**Technical requirements and interfaces touched**

| Item | What P4 builds | Closed in |
| --- | --- | --- |
| REQ-T08-01 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | Store and read a token in the operating system's keyring on the three systems | P4 |
| REQ-T08-02 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | An environment variable overrides the keyring | P4 |
| REQ-T08-03 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | No token in `harness.yaml`, a log line or an error message | P4 |
| REQ-T08-04 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | The adapter calls an agent may make are separate from the ones only a person makes (merge, push to a long-lived branch, release, approve) | P5, where the agents run |
| REQ-T08-05 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | The least-privilege token scopes of each adapter, documented and checked by `doctor` | P4 |
| REQ-T03-01 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The Git host interface and its contract tests | P4 |
| REQ-T03-02 to REQ-T03-04 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The GitHub, GitLab and Bitbucket adapters | P4 |
| REQ-T03-05 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The plain Git adapter, with the hosting features off and said so | P4 |
| REQ-T03-06 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The CI pipeline of each host, generated | P4 |
| I-T03-01 ([T3](../../../03-technical/t03-git-host-adapters/README.md)) | The Git host adapter interface | P4 |
| REQ-T04-01 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | The project-management interface and its contract tests | P4 |
| REQ-T04-02 to REQ-T04-04 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | The GitHub Projects, Jira and GitLab issues and boards adapters | P4 |
| REQ-T04-05 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | The columns mapped in `harness.yaml` to each tool's states, read by every adapter | P6, where cards are moved |
| REQ-T04-06 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | A "no tool" adapter, so that the roadmap stays in files only | P4 |
| I-T04-01 ([T4](../../../03-technical/t04-project-management-adapters/README.md)) | The project-management adapter interface | P4 |
| [📌 REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) | The assignee of an item, read and set, in the project-management interface (the claim of D44 uses it in P5) | P4 (T4.08) |
| [📌 REQ-T04-08](../../../03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md) to [REQ-T04-11](../../../03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md) | The Linear, Trello, Notion and Shortcut adapters | P4 (T4.12 to T4.15) |
| [📌 REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) | Skills and hooks scanned before they are written | P4 (T4.16) |
| [📌 REQ-T03-08](../../../03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) | The pipelines of projects with images, an API or front ends | P4 (T4.17) |

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E4.1 | Credentials | A credential store on the OS keyring, overridden by environment variables, with no token in files or logs, and the scan of skills and hooks before they are written | `src/hscaffold/core/credential/`, `src/hscaffold/command/credential/credential.py`, `src/hscaffold/engine/managed/generation/scan/`, `tests/core/credential/`, `tests/engine/managed/generation/scan/` | 2: T4.01, T4.16 | Keyring wrapper per platform, environment override, log and error redaction, tests on three systems; the scanner beside it |
| E4.2 | Git hosts | The Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends | `src/hscaffold/extension/adapter/git/`, `tests/contract/git/host/`, `tests/extension/adapter/git/`, `docs/technical/adapters/` | 7: T4.02 to T4.07, T4.17 | One agent per adapter once the interface and its contract tests exist, one agent for the pipelines |
| E4.3 | Project management | The project-management interface and seven adapters | `src/hscaffold/extension/adapter/pm/`, `tests/contract/pm/` | 8: T4.08 to T4.15 | One agent per adapter once the interface and its contract tests exist |

**Total: 3 epics, 17 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

A sprint groups tickets for reading, with no fixed length or dates: a ticket starts as soon as its own prerequisites (the ticket graph) are merged and the start rule allows it, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md), [D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)). Sprints
are numbered across the whole roadmap, so P4 holds S11 to S13.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S11](#s11) | T4.01 Credentials in the OS keyring, overridden by environment variables · T4.02 Git host adapter interface · T4.03 GitHub adapter · T4.08 Project-management adapter interface · T4.16 Skills and hooks scanned before they are written | The keyring and the two interfaces, with GitHub first | A token stored and read back on three systems, never in a log. GitHub contract tests pass. A skill that reads a secret is shown as a question before it is written |
| [🗓️ S12](#s12) | T4.04 GitLab adapter · T4.05 Bitbucket adapter · T4.09 GitHub Projects adapter · T4.10 Jira adapter · T4.12 Linear adapter · T4.13 Trello adapter · T4.14 Notion adapter · T4.15 Shortcut adapter | Two more hosts and six project-management tools | The same contract suite passes on GitLab, Bitbucket, GitHub Projects, Jira, Linear, Trello, Notion and Shortcut |
| [🗓️ S13](#s13) | T4.06 Plain Git adapter · T4.07 CI pipeline per Git host · T4.11 GitLab issues and boards adapter · T4.17 Pipelines of projects with images, an API or front ends | Plain Git, the pipelines and the last tool | The [demo](#demo) of this page |

**Total: 17 tickets** (S11 5, S12 8, S13 4).

### <a id="s11"></a>S11: the keyring and the two interfaces

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T4.01 Credentials in the OS keyring, overridden by environment variables | A credential store that reads and writes a token by name in the operating system's keyring ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/README.md)), reads an environment variable first when it is set ([REQ-T08-02](../../../03-technical/t08-credentials-and-safety/README.md)), and keeps every token out of the configuration, the logs and the error messages ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)). A `hscaffold credentials` command (the layout lists no such command yet) stores, shows (masked) and removes a token | `src/hscaffold/core/credential/`, `src/hscaffold/model/core/credential/`, `src/hscaffold/command/credential/credential.py`, `tests/core/credential/` | A token stored with the command is read back through the store on Windows, macOS and Linux in CI. With the environment variable set, the variable wins. A test that logs at DEBUG and fails on any line holding the token passes. `harness.yaml` refuses a field that holds a token ([T1](../../../03-technical/t01-engine-core/README.md)) |
| T4.02 Git host adapter interface | The adapter interface ([I-T03-01](../../../03-technical/t03-git-host-adapters/README.md), [REQ-T03-01](../../../03-technical/t03-git-host-adapters/README.md)): branches, pull requests, labels, automerge, CI status, branch protection and issue forms, registered through the entry points of the registry. A reusable contract test suite that every adapter runs. The calls reserved to a person are marked apart from the ones an agent may make ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)) | `src/hscaffold/extension/adapter/git/`, `src/hscaffold/model/extension/adapter/git/`, `tests/contract/git/host/` | A stand-in adapter registered by entry point is found by the registry and passes the contract suite. An adapter that lacks a call fails the suite by name. The type check and the convention tests pass on three systems |
| T4.03 GitHub adapter | [REQ-T03-02](../../../03-technical/t03-git-host-adapters/README.md): the interface implemented on the GitHub API with the token of the store, labels, automerge, CI status and branch protection read and set, issue forms written | `src/hscaffold/extension/adapter/git/github/`, `tests/contract/git/host/github/`, `docs/technical/adapters/github.md` | The contract suite passes against a recorded GitHub API on three systems. With the token missing, the adapter raises an error that names the credential and not its value. The token scopes it needs are listed in `docs/technical/` ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/README.md)) |
| T4.08 Project-management adapter interface | The adapter interface ([I-T04-01](../../../03-technical/t04-project-management-adapters/README.md), [REQ-T04-01](../../../03-technical/t04-project-management-adapters/README.md)): create the items of phases, epics and tickets, link them, move them between columns, read their state, and read and set the assignee of an item as a Must ([REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)). A contract suite. The "no tool" adapter that leaves the roadmap in files ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/README.md)), placed in this ticket | `src/hscaffold/extension/adapter/pm/`, `src/hscaffold/model/extension/adapter/pm/`, `tests/contract/pm/` | A stand-in adapter is found by the registry and passes the suite. The "no tool" adapter passes it with every call a no-op that says so. An adapter that lacks a call fails the suite by name. An adapter that cannot read and set the assignee of an item fails the suite by name. Today's behaviour is unchanged: the existing tests pass as they are. |
| T4.16 Skills and hooks scanned before they are written | [REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md): every generated or imported skill and hook is scanned for the commands it runs, its network access and its secrets before it is written, and each finding is asked about before the write | `src/hscaffold/engine/managed/generation/scan/`, `src/hscaffold/engine/managed/generation/`, `tests/engine/managed/generation/scan/` | A fixture skill that runs `curl` to a host, one that reads a secret and a clean one: the first two are each shown as a question naming the file and the line, the clean one is written. With no terminal the findings print as warnings. A finding never refuses a write nor changes an exit code, and the person's answer is applied only with their approval. Today's behaviour is unchanged: the existing tests pass as they are. |

### <a id="s12"></a>S12: two more hosts and two tools

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T4.04 GitLab adapter | [REQ-T03-03](../../../03-technical/t03-git-host-adapters/README.md): merge requests as pull requests, labels, merge when the pipeline succeeds as automerge, pipeline status, protected branches | `src/hscaffold/extension/adapter/git/gitlab/`, `tests/contract/git/host/gitlab/`, `docs/technical/adapters/gitlab.md` | The contract suite passes against a recorded GitLab API on three systems. Its token scopes are documented |
| T4.05 Bitbucket adapter | [REQ-T03-04](../../../03-technical/t03-git-host-adapters/README.md): pull requests, automerge as the host allows it, build status, branch restrictions. What Bitbucket lacks is reported as a degradation, never dropped silently, as [REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/README.md) does for AI coding tools | `src/hscaffold/extension/adapter/git/bitbucket/`, `tests/contract/git/host/bitbucket/` | The contract suite passes against a recorded Bitbucket API on three systems. A call Bitbucket cannot do returns a reported degradation that a test reads |
| T4.09 GitHub Projects adapter | [REQ-T04-02](../../../03-technical/t04-project-management-adapters/README.md): a project with one item per phase, epic and ticket, moved between its columns, read back | `src/hscaffold/extension/adapter/pm/github/`, `tests/contract/pm/github/` | The contract suite passes against a recorded GitHub GraphQL API on three systems. It reads its token through the store of T4.01 |
| T4.10 Jira adapter | [REQ-T04-03](../../../03-technical/t04-project-management-adapters/README.md): issues for phases, epics and tickets with their links, moved by transition between the workflow's states | `src/hscaffold/extension/adapter/pm/jira/`, `tests/contract/pm/jira/` | The contract suite passes against a recorded Jira API on three systems. A transition the workflow does not allow is reported and does not crash |
| T4.12 Linear adapter | [REQ-T04-08](../../../03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md): the interface of T4.08 implemented on Linear, one item per phase, epic and ticket, moved between its states and read back, with the token of the store of T4.01 and the item assignees of [REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) | `src/hscaffold/extension/adapter/pm/linear/`, `tests/contract/pm/linear/` | The contract suite passes against a recorded Linear API on three systems. A state the workspace does not have is reported and does not crash. With the token missing, the error names the credential and never its value. A project that does not choose Linear sees no change. Today's behaviour is unchanged: the existing tests pass as they are. |
| T4.13 Trello adapter | [REQ-T04-09](../../../03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md): the interface of T4.08 implemented on Trello, one card per phase, epic and ticket, moved between its lists and read back, with the token of the store of T4.01 and the item assignees of [REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) | `src/hscaffold/extension/adapter/pm/trello/`, `tests/contract/pm/trello/` | The contract suite passes against a recorded Trello API on three systems. A list the board does not have is reported and does not crash. With the token missing, the error names the credential and never its value. A project that does not choose Trello sees no change. Today's behaviour is unchanged: the existing tests pass as they are. |
| T4.14 Notion adapter | [REQ-T04-10](../../../03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md): the interface of T4.08 implemented on Notion, one page of a database per phase, epic and ticket, moved between its statuses and read back, with the token of the store of T4.01 and the item assignees of [REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) | `src/hscaffold/extension/adapter/pm/notion/`, `tests/contract/pm/notion/` | The contract suite passes against a recorded Notion API on three systems. A status the database does not have is reported and does not crash. With the token missing, the error names the credential and never its value. A project that does not choose Notion sees no change. Today's behaviour is unchanged: the existing tests pass as they are. |
| T4.15 Shortcut adapter | [REQ-T04-11](../../../03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md): the interface of T4.08 implemented on Shortcut, one story per phase, epic and ticket, moved between its workflow states and read back, with the token of the store of T4.01 and the item assignees of [REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) | `src/hscaffold/extension/adapter/pm/shortcut/`, `tests/contract/pm/shortcut/` | The contract suite passes against a recorded Shortcut API on three systems. A state the workflow does not have is reported and does not crash. With the token missing, the error names the credential and never its value. A project that does not choose Shortcut sees no change. Today's behaviour is unchanged: the existing tests pass as they are. |

### <a id="s13"></a>S13: plain Git, the pipelines and the last tool

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T4.06 Plain Git adapter | [REQ-T03-05](../../../03-technical/t03-git-host-adapters/README.md): branches and commits through Git alone, every hosting call (pull request, label, automerge, protection) answering that the feature is off, reported once | `src/hscaffold/extension/adapter/git/plain/`, `tests/contract/git/host/plain/` | The contract suite passes on a local bare repository on three systems, with each hosting call returning the "off" answer. No network is used |
| T4.07 CI pipeline per Git host | [REQ-T03-06](../../../03-technical/t03-git-host-adapters/README.md): the pipeline file of each host, rendered from templates that live beside its adapter and registered as managed files ([T7](../../../03-technical/t07-templates-and-managed-files/README.md)): GitHub Actions, GitLab CI and Bitbucket Pipelines, each running the language packs' checks, and none for plain Git | `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, `tests/extension/adapter/git/` | For each host, the rendered pipeline passes its host's own syntax check or schema, is listed in the manifest, and is flagged by the drift check when hand-edited ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)) |
| T4.11 GitLab issues and boards adapter | [REQ-T04-04](../../../03-technical/t04-project-management-adapters/README.md): issues with their labels and links, and a board whose lists follow the mapped columns | `src/hscaffold/extension/adapter/pm/gitlab/`, `tests/contract/pm/gitlab/` | The contract suite passes against a recorded GitLab API on three systems. It shares the GitLab token of T4.04 through the store |
| T4.17 Pipelines of projects with images, an API or front ends | [REQ-T03-08](../../../03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md): the generated pipelines give one image tag per CI run with its signing retried, run Playwright only when a front end, an API document or the stack changed, export each `openapi.json` under two hash seeds and compare them byte for byte, and make the local image scan force a fresh package layer | `src/hscaffold/conf/templates/adapter/git/github/pipeline/`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/`, `tests/extension/adapter/git/` | A rendered pipeline for a project with images, an API and a front end shows each of the four behaviours, and passes its host's syntax check. A project with none of them gets the pipeline of T4.07 byte for byte. Today's behaviour is unchanged: the existing tests pass as they are. |

## <a id="demo"></a>📽️ Demo

At the end of S13, a [platform engineer](../../../01-users/personas/u04-platform-engineer.md) shows:

1. **A token that stays secret.** `hscaffold credentials set github` asks for the token with no echo. `hscaffold credentials show github` prints it masked. The operating system's keyring tool shows the entry. A grep of the log folder for the token finds nothing.
2. **CI overrides the keyring.** With the environment variable of the credential set, `hscaffold doctor` reports that the variable is used and not the keyring (the variable names are fixed in T4.01).
3. **Four hosts, one contract.** `uv run pytest tests/contract -k git-host` passes for GitHub, GitLab, Bitbucket and plain Git.
4. **Seven tools, one contract.** `uv run pytest tests/contract -k project-management` passes for GitHub Projects, Jira, GitLab, Linear, Trello, Notion, Shortcut and the "no tool" adapter.
5. **Plain Git says what it lacks.** With `git: plain` in `harness.yaml`, `hscaffold doctor` lists the hosting features that are off.
6. **Pipelines.** `hscaffold upgrade --dry-run` shows the pipeline file of the configured host. Editing it by hand makes the drift check fail.
7. **A scan before the write.** A generated skill that runs `curl` to a host is shown as a question naming the file and the line before it is written. With no terminal it is printed as a warning. Nothing changes for a clean skill.

## <a id="exit"></a>🚪 Exit criteria

**Credentials**

- [x] A token is stored, read and removed through the keyring on Windows, macOS and Linux in CI.
- [ ] An environment variable overrides the keyring, and the override is reported by `doctor`. _(not met: `hscaffold credentials show` reports the source of a token, but `doctor` does not report the override)_
- [x] No test finds a token in `harness.yaml`, a log file or an error message ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md)).
- [x] The least-privilege token scopes of every adapter are documented ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/README.md)).

**Git hosts**

- [x] GitHub, GitLab, Bitbucket and plain Git pass the Git host contract suite on three systems.
- [x] Every call reserved to a person is marked in the interface ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)).
- [x] The pipeline of each host is generated, managed and checked for drift, and a project with images, an API or front ends gets the extra pipeline behaviour of T4.17 only then.

**Project management**

- [x] GitHub Projects, Jira, GitLab, Linear, Trello, Notion, Shortcut and the "no tool" adapter pass the project-management contract suite on three systems, and each reads and sets the assignee of an item.
- [x] A new adapter registered by entry point is found with no change to the engine.

**Safety**

- [x] Every generated skill and hook is scanned before it is written, and a finding is a question that never refuses the write nor changes an exit code ([REQ-T08-06](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)).

**Quality**

- [ ] The convention tests, type check and tests pass on Windows, macOS and Linux, and every test of P0 to P2 passes unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). _(not met: no nightly CI run has passed on Windows since 2026-12-18: the tests failed there on 2026-12-19 and the type check has failed there since 2026-12-20)_
- [ ] Every adapter has its page in `docs/technical/`. _(not met: `docs/technical/adapters/` holds pages for GitHub, GitHub Projects, GitLab and GitLab issues only)_

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** [P0](01-p0-foundations.md) only: the `harness.yaml` model (T0.06), the registry (T0.07), logging
and error messages (T0.08), the terminal kit (T0.09) and the CI on three systems (T0.03). P4 does not wait for P1 to P3
and can run beside them. T4.07 and T4.16 need the managed files of [P1](02-p1-managed-files-and-ai-tools.md), and T4.07 the packs of [P2](03-p2-language-packs-and-init.md). Each ticket waits only for the tickets it uses ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)), so P4 tickets start with no P3 ticket merged.

**Decisions:** [D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md), [D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md), [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md).

**What P4 hands to the next phases**

| Phase | Takes from P4 |
| --- | --- |
| P5 Orchestrator and tickets | The Git host interface for pull requests and CI status, the credential store, the marking of calls reserved to a person, and the assignee of an item (T5.23) |
| P6 Board, GitFlow and release | Both interfaces and every adapter, for the board, the automerge pull request and the release |
| P7 Project adoption | The Git host adapters, to read branch protection and CODEOWNERS ([T3](../../../03-technical/t03-git-host-adapters/README.md)) |
| P8 QA persona fleet | The project-management interface, to file bugs |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The keyring is missing on a headless Linux machine | `credentials set` fails where no Secret Service runs | The environment variable is always read first, and the error names it as the way out |
| A host's API changes | An adapter breaks silently | Contract tests run on recorded responses in CI, and the adapter names the API version it was written for |
| Bitbucket and plain Git lack features | The harness behaves differently per host | The lack is reported, never dropped, and each call says whether it is on or off |
| Linear, Trello, Notion and Shortcut model states differently | Columns do not map to every tool's states | Columns are mapped in `harness.yaml` and a state the tool lacks is reported, as for Jira |
| A scan reads a harmless skill as fishy | The person is asked too often | A finding is only a question, the recommended answer comes first, and no write is refused ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) |
| Jira workflows differ per team | Columns do not map to transitions | Columns are mapped in `harness.yaml` ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/README.md)), and a transition that is not allowed is reported |
| Live accounts for tests | Real tokens in CI would risk leaks | Contract tests use recorded responses. Live runs are opt-in and use CI secrets through the environment override |

---

⬅️ [P3: Rules and specifications](04-p3-rules-and-specifications.md) · ⬆️ [Up](README.md) · ➡️ [P5: Orchestrator and tickets](06-p5-orchestrator-and-tickets.md)
