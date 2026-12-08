🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P4: Git hosts, project management and credentials

# 🛣️ P4: Git hosts, project management and credentials

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

> [!NOTE]
> P4 builds the adapters that let the harness talk to a team's Git host (GitHub, GitLab, Bitbucket, plain Git) and project-management tool (GitHub Projects, Jira, GitLab issues and boards), and the keyring that holds their credentials.
> It builds the interfaces and their first implementations only. The orchestrator that uses them is P5, and the board and GitFlow commands that use them are P6.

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
- **Every adapter is proven by one contract test suite** that each implementation must pass, in `tests/contracts/`
  (Proposed).

## <a id="scope"></a>🧺 Scope

**Capabilities**

- [T3 Git host adapters](../../../03-technical/t03-git-host-adapters/README.md)
- [T4 Project-management adapters](../../../03-technical/t04-project-management-adapters/README.md)
- [T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md)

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

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E4.1 | Credentials | A credential store on the OS keyring, overridden by environment variables, with no token in files or logs | `src/hscaffold/credentials/`, `tests/credentials/` | 1: T4.01 | Keyring wrapper per platform, environment override, log and error redaction, tests on three systems |
| E4.2 | Git hosts | The Git host interface, four adapters and one CI pipeline per host | `src/hscaffold/adapters/git/`, `tests/contracts/`, `docs/technical/` | 6: T4.02 to T4.07 | One agent per adapter once the interface and its contract tests exist, one agent for the pipelines |
| E4.3 | Project management | The project-management interface and three adapters | `src/hscaffold/adapters/pm/`, `tests/contracts/`, `docs/technical/` | 4: T4.08 to T4.11 | One agent per adapter once the interface and its contract tests exist |

**Total: 3 epics, 11 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

Sprints are ordering groups with no fixed length or dates: a ticket starts as soon as the start rule and the machine allow, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Sprints
are numbered across the whole roadmap, so P4 holds S11 to S13.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [S11](#s11) | T4.01 Credentials in the OS keyring, overridden by environment variables · T4.02 Git host adapter interface · T4.03 GitHub adapter · T4.08 Project-management adapter interface | The keyring and the two interfaces, with GitHub first | A token stored and read back on three systems, never in a log. GitHub contract tests pass |
| [S12](#s12) | T4.04 GitLab adapter · T4.05 Bitbucket adapter · T4.09 GitHub Projects adapter · T4.10 Jira adapter | Two more hosts and two project-management tools | The same contract suite passes on GitLab, Bitbucket, GitHub Projects and Jira |
| [S13](#s13) | T4.06 Plain Git adapter · T4.07 CI pipeline per Git host · T4.11 GitLab issues and boards adapter | Plain Git, the pipelines and the last tool | The [demo](#demo) of this page |

**Total: 11 tickets** (S11 4, S12 4, S13 3). Eleven tickets over three sprints cannot all hold four to six.

### <a id="s11"></a>S11: the keyring and the two interfaces

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T4.01 Credentials in the OS keyring, overridden by environment variables | A credential store that reads and writes a token by name in the operating system's keyring ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/README.md)), reads an environment variable first when it is set ([REQ-T08-02](../../../03-technical/t08-credentials-and-safety/README.md)), and keeps every token out of the configuration, the logs and the error messages ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)). A `hscaffold credentials` command (Proposed, the layout lists no such command yet) stores, shows (masked) and removes a token | `src/hscaffold/credentials/`, `src/hscaffold/commands/`, `tests/credentials/` | A token stored with the command is read back through the store on Windows, macOS and Linux in CI. With the environment variable set, the variable wins. A test that logs at DEBUG and fails on any line holding the token passes. `harness.yaml` refuses a field that holds a token ([T1](../../../03-technical/t01-engine-core/README.md)) |
| T4.02 Git host adapter interface | The adapter interface ([I-T03-01](../../../03-technical/t03-git-host-adapters/README.md), [REQ-T03-01](../../../03-technical/t03-git-host-adapters/README.md)): branches, pull requests, labels, automerge, CI status, branch protection and issue forms, registered through the entry points of the registry. A reusable contract test suite that every adapter runs. The calls reserved to a person are marked apart from the ones an agent may make ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)) | `src/hscaffold/adapters/git/`, `src/hscaffold/registry/`, `tests/contracts/` | A stand-in adapter registered by entry point is found by the registry and passes the contract suite. An adapter that lacks a call fails the suite by name. The type check and the convention tests pass on three systems |
| T4.03 GitHub adapter | [REQ-T03-02](../../../03-technical/t03-git-host-adapters/README.md): the interface implemented on the GitHub API with the token of the store, labels, automerge, CI status and branch protection read and set, issue forms written | `src/hscaffold/adapters/git/github/`, `tests/contracts/` | The contract suite passes against a recorded GitHub API on three systems. With the token missing, the adapter raises an error that names the credential and not its value. The token scopes it needs are listed in `docs/technical/` ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/README.md)) |
| T4.08 Project-management adapter interface | The adapter interface ([I-T04-01](../../../03-technical/t04-project-management-adapters/README.md), [REQ-T04-01](../../../03-technical/t04-project-management-adapters/README.md)): create the items of phases, epics and tickets, link them, move them between columns, read their state. A contract suite. The "no tool" adapter that leaves the roadmap in files ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/README.md)), placed in this ticket (Proposed) | `src/hscaffold/adapters/pm/`, `src/hscaffold/registry/`, `tests/contracts/` | A stand-in adapter is found by the registry and passes the suite. The "no tool" adapter passes it with every call a no-op that says so. An adapter that lacks a call fails the suite by name |

### <a id="s12"></a>S12: two more hosts and two tools

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T4.04 GitLab adapter | [REQ-T03-03](../../../03-technical/t03-git-host-adapters/README.md): merge requests as pull requests, labels, merge when the pipeline succeeds as automerge, pipeline status, protected branches | `src/hscaffold/adapters/git/gitlab/`, `tests/contracts/` | The contract suite passes against a recorded GitLab API on three systems. Its token scopes are documented |
| T4.05 Bitbucket adapter | [REQ-T03-04](../../../03-technical/t03-git-host-adapters/README.md): pull requests, automerge as the host allows it, build status, branch restrictions. What Bitbucket lacks is reported as a degradation, never dropped silently, as [REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/README.md) does for AI coding tools (Proposed) | `src/hscaffold/adapters/git/bitbucket/`, `tests/contracts/` | The contract suite passes against a recorded Bitbucket API on three systems. A call Bitbucket cannot do returns a reported degradation that a test reads |
| T4.09 GitHub Projects adapter | [REQ-T04-02](../../../03-technical/t04-project-management-adapters/README.md): a project with one item per phase, epic and ticket, moved between its columns, read back | `src/hscaffold/adapters/pm/github_projects/`, `tests/contracts/` | The contract suite passes against a recorded GitHub GraphQL API on three systems. It reads its token through the store of T4.01 |
| T4.10 Jira adapter | [REQ-T04-03](../../../03-technical/t04-project-management-adapters/README.md): issues for phases, epics and tickets with their links, moved by transition between the workflow's states | `src/hscaffold/adapters/pm/jira/`, `tests/contracts/` | The contract suite passes against a recorded Jira API on three systems. A transition the workflow does not allow is reported and does not crash |

### <a id="s13"></a>S13: plain Git, the pipelines and the last tool

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T4.06 Plain Git adapter | [REQ-T03-05](../../../03-technical/t03-git-host-adapters/README.md): branches and commits through Git alone, every hosting call (pull request, label, automerge, protection) answering that the feature is off, reported once | `src/hscaffold/adapters/git/plain/`, `tests/contracts/` | The contract suite passes on a local bare repository on three systems, with each hosting call returning the "off" answer. No network is used |
| T4.07 CI pipeline per Git host | [REQ-T03-06](../../../03-technical/t03-git-host-adapters/README.md): the pipeline file of each host, rendered from templates that live beside its adapter and registered as managed files ([T7](../../../03-technical/t07-templates-and-managed-files/README.md)): GitHub Actions, GitLab CI and Bitbucket Pipelines, each running the language packs' checks, and none for plain Git | `src/hscaffold/adapters/git/github/templates/`, `src/hscaffold/adapters/git/gitlab/templates/`, `src/hscaffold/adapters/git/bitbucket/templates/`, `tests/adapters/git/` | For each host, the rendered pipeline passes its host's own syntax check or schema, is listed in the manifest, and is flagged by the drift check when hand-edited ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)) |
| T4.11 GitLab issues and boards adapter | [REQ-T04-04](../../../03-technical/t04-project-management-adapters/README.md): issues with their labels and links, and a board whose lists follow the mapped columns | `src/hscaffold/adapters/pm/gitlab/`, `tests/contracts/` | The contract suite passes against a recorded GitLab API on three systems. It shares the GitLab token of T4.04 through the store |

## <a id="demo"></a>🎤 Demo

At the end of S13, a [platform engineer](../../../01-users/personas/u04-platform-engineer.md) shows:

1. **A token that stays secret.** `hscaffold credentials set github` asks for the token with no echo. `hscaffold credentials show github` prints it masked. The operating system's keyring tool shows the entry. A grep of the log folder for the token finds nothing.
2. **CI overrides the keyring.** With the environment variable of the credential set, `hscaffold doctor` reports that the variable is used and not the keyring (the variable names are fixed in T4.01, Proposed).
3. **Four hosts, one contract.** `uv run pytest tests/contracts -k git-host` passes for GitHub, GitLab, Bitbucket and plain Git.
4. **Three tools, one contract.** `uv run pytest tests/contracts -k project-management` passes for GitHub Projects, Jira, GitLab and the "no tool" adapter.
5. **Plain Git says what it lacks.** With `git: plain` in `harness.yaml`, `hscaffold doctor` lists the hosting features that are off.
6. **Pipelines.** `hscaffold upgrade --dry-run` shows the pipeline file of the configured host. Editing it by hand makes the drift check fail.

## <a id="exit"></a>🚪 Exit criteria

**Credentials**

- [ ] A token is stored, read and removed through the keyring on Windows, macOS and Linux in CI.
- [ ] An environment variable overrides the keyring, and the override is reported by `doctor`.
- [ ] No test finds a token in `harness.yaml`, a log file or an error message ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md)).
- [ ] The least-privilege token scopes of every adapter are documented ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/README.md)).

**Git hosts**

- [ ] GitHub, GitLab, Bitbucket and plain Git pass the Git host contract suite on three systems.
- [ ] Every call reserved to a person is marked in the interface ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/README.md)).
- [ ] The pipeline of each host is generated, managed and checked for drift.

**Project management**

- [ ] GitHub Projects, Jira, GitLab and the "no tool" adapter pass the project-management contract suite on three systems.
- [ ] A new adapter registered by entry point is found with no change to the engine.

**Quality**

- [ ] The convention tests, type check and tests pass on Windows, macOS and Linux.
- [ ] Every adapter has its page in `docs/technical/`.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** [P0](01-p0-foundations.md) only: the `harness.yaml` model (T0.06), the registry (T0.07), logging
and error messages (T0.08), the terminal kit (T0.09) and the CI on three systems (T0.03). P4 does not wait for P1 to P3
and can run beside them (Proposed). T4.07 needs the managed files of [P1](02-p1-managed-files-and-ai-tools.md).

**Decisions:** [D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md), [D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md).

**What P4 hands to the next phases**

| Phase | Takes from P4 |
| --- | --- |
| P5 Orchestrator and tickets | The Git host interface for pull requests and CI status, the credential store, and the marking of calls reserved to a person |
| P6 Board, GitFlow and release | Both interfaces and every adapter, for the board, the automerge pull request and the release |
| P7 Project adoption | The Git host adapters, to read branch protection and CODEOWNERS ([T3](../../../03-technical/t03-git-host-adapters/README.md)) |
| P8 QA persona fleet | The project-management interface, to file bugs |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The keyring is missing on a headless Linux machine | `credentials set` fails where no Secret Service runs | The environment variable is always read first, and the error names it as the way out |
| A host's API changes | An adapter breaks silently | Contract tests run on recorded responses in CI, and the adapter names the API version it was written for (Proposed) |
| Bitbucket and plain Git lack features | The harness behaves differently per host | The lack is reported, never dropped, and each call says whether it is on or off |
| Jira workflows differ per team | Columns do not map to transitions | Columns are mapped in `harness.yaml` ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/README.md)), and a transition that is not allowed is reported |
| Live accounts for tests | Real tokens in CI would risk leaks | Contract tests use recorded responses. Live runs are opt-in and use CI secrets through the environment override (Proposed) |

---

⬅️ [P3: Rules and specifications](04-p3-rules-and-specifications.md) · ⬆️ [Up](README.md) · ➡️ [P5: Orchestrator and tickets](06-p5-orchestrator-and-tickets.md)
