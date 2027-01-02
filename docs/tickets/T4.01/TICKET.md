# 🎫 T4.01: Credentials in the OS keyring, overridden by environment variables

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), no fixed dates (sprints are ordering groups): The keyring and the two interfaces, with GitHub first
- **Epic:** [E4.1 Credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): a credential store on the OS keyring, overridden by environment variables, with no token in files or logs, and the scan of skills and hooks before they are written

## 🔭 What it delivers

- A credential store in `src/hscaffold/credentials/` that reads and writes a token by name in the operating system's keyring (Keychain, Credential Manager, Secret Service), as [REQ-T08-01](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md) states.
- The environment override: the store reads the variable of a credential first when it is set, reports the source it used without printing the value, and does not call the keyring then, as [REQ-T08-02](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md) states.
- No token in the configuration, the logs or the error messages: the store registers each value it reads with a filter that masks it in every log handler, errors name the credential and never its value, and `harness.yaml` refuses a field that holds a token, as [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) and [D19](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md) state.
- A `hscaffold credentials` command (Proposed in the roadmap row, the layout lists no such command yet) that stores (`set`, no echo), shows (masked, with its source) and removes (`remove`, a second run does nothing) a token, in `src/hscaffold/commands/credentials.py`, a Typer command class that holds no logic and calls the store.
- The Pydantic models of the credential in `src/hscaffold/models/credentials/`, with their enums and exceptions, and the tests in `tests/credentials/`, as the [repository layout](../../specs/03-technical/repository-layout.md) places them.

## 📚 Features, use cases and business rules

- [📌 REQ-T08-01 Credentials in the operating system's keyring](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)
- [📌 REQ-T08-02 Environment variables override the keyring in CI](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📜 D19 Credentials in the OS keyring, overridden by environment variables](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)

## 🏗️ Technical pages it builds on

- [⚙️ T8 Credentials and safety](../../specs/03-technical/t08-credentials-and-safety/README.md): the capability whose REQ-T08-01 to REQ-T08-03 this ticket closes in P4.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/credentials/` holds the keyring and environment variables (T8).
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md): the model of `harness.yaml` refuses a field that holds a token, naming the field.
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): a second `credentials remove` does nothing.
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): one class per file, models in `src/hscaffold/models/`, the command class holds no logic.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a store and a command line, and no screen page describes them.

## 📊 Budgets touched

- [🔐 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run: 0 (NFR-SEC-01, NFR-SEC-02).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests run on the 3 systems of the CI matrix (Windows, macOS, Linux).

## ☑️ Acceptance criteria

1. **Given** a credential name, **when** `hscaffold credentials set <name>` runs, **then** it asks for the token with no echo and stores it in the keyring, and an adapter that asks the store for it reads back the same value on Windows, macOS and Linux in CI. ([📌 REQ-T08-01](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [📜 D19](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md))
2. **Given** the environment variable of a credential is set and the keyring holds another value, **when** the store reads the token, **then** the variable wins and the keyring is not called. ([📌 REQ-T08-02](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md), [📜 D19](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md))
3. **Given** a stored token, **when** `hscaffold credentials show <name>` runs, **then** it prints the token masked and the source it comes from, never in full. ([📌 REQ-T08-01](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [📌 REQ-T08-02](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md))
4. **Given** a stored token, **when** `hscaffold credentials remove <name>` runs twice, **then** the entry is removed the first time and the second run does nothing. ([📌 REQ-T08-01](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md))
5. **Given** a credential that is neither stored nor in the environment, or a Linux machine with no Secret Service, **when** the store is asked for it, **then** the error names the credential, the command `hscaffold credentials set` and the environment variable that can replace it, prints no secret, and the token is never written to a file instead. ([📌 REQ-T08-01](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
6. **Given** a test that logs at DEBUG with a known token, including after a forced failure, **when** the stdout, the stderr, the log and the written files are searched, **then** no line holds the token. ([📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [📜 D19](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md))
7. **Given** a `harness.yaml` with a field that holds a token, **when** it is loaded, **then** it is refused naming the field and never the value, and a credential name or a variable name is accepted. ([📏 BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))

## 🚫 Out of scope

- The adapter calls an agent may make apart from the ones only a person makes, see [REQ-T08-04](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics), closed in P5.
- The least-privilege token scopes of each adapter and their check by `doctor`, see [T4.03](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The scan of skills and hooks before they are written, see [T4.16](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The adapters that read their token through the store, see [T4.03](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11) and [T4.09](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).

## 🧐 Assumptions

- The name `hscaffold credentials` and its `set`, `show` and `remove` actions, the keyring service `hscaffold`, the credential names (`github`, `gitlab`, `bitbucket`, `jira`) and the variable `HSCAFFOLD_<NAME>_TOKEN` are Proposed in the specifications and the roadmap row; this ticket fixes them as written there, to be confirmed by the owner.
- An empty environment variable is treated as not set, with a warning that names the variable (Proposed in REQ-T08-02).
- The known token prefixes that `harness.yaml` refuses (Proposed in REQ-T08-03) are the hosts' documented ones, and a field name that ends `-key` and names a keyring entry stays allowed (Proposed in BR-F1-06).
- The `hscaffold doctor` report of the source in use belongs to the doctor ticket of the phase that builds `doctor`; this ticket exposes the source through the store and `credentials show` only.
- The default test suite uses a stand-in keyring; the real keyring runs only in the CI jobs of the three systems.
