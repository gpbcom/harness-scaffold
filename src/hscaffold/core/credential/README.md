<p align="center">
  <h1 align="center">🔐 <code>credential/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  <b>Credentials</b> are the tokens the engine uses to sign in to a Git host or a project manager. They are read from
  the <b>operating system's keyring</b>, and an environment variable <b>overrides</b> the keyring when it is set, as in
  CI. No token is ever written to a file, a log or a message.
</p>

> [!NOTE]
> **Status:** the store, its models and its errors exist, and are tested (`tests/core/credential/`). The `doctor` report
> comes with the doctor ticket. The `hscaffold credentials` commands call the store, and so do the clients of the Git
> host and project manager adapters. The
> service name, the variable pattern and the empty-variable warning are **Proposed**, waiting for the owner's
> confirmation.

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

This folder holds the store that reads, stores, removes and prints the credential tokens of the engine. It is used by
the `hscaffold credentials` commands and by the HTTP clients of the adapters under
[`extension/adapter/`](../../extension/adapter/) (GitHub, GitLab, Bitbucket, Jira, Linear, Notion, Shortcut and
Trello), which read their token through it. Its
models are in [`model/credential/`](../../model/core/credential/), and its errors are in
[`exception/`](exception/).

| Delivers | Specification |
| --- | --- |
| Credentials in the operating system's keyring | [REQ-T08-01](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md) |
| Environment variables override the keyring in CI | [REQ-T08-02](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md) |
| No credential in a configuration file or a log | [REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| The decision behind both sources | [D19](../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md) |

The technical chapter of the capability is [T8](../../../../docs/specs/03-technical/t08-credentials-and-safety/README.md).

## 💼 Business logic

- **A person signs in once.** A token is stored in the keyring of the operating system, so the engine never asks for
  it again on that machine ([REQ-T08-01](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)).
- **CI runs without a keyring.** A variable such as `HSCAFFOLD_GITHUB_TOKEN` wins over the keyring, so a pipeline
  signs in with its own secret ([REQ-T08-02](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
- **No secret leaks.** A token is never written to `harness.yaml`
  ([BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)),
  never logged, and is registered with the log masks, so that a log line shows `********` in its place
  ([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

The credentials and their variables are **Proposed**:

| Credential | Variable (Proposed) | Keyring entry |
| --- | --- | --- |
| `github` | `HSCAFFOLD_GITHUB_TOKEN` | service `hscaffold`, username `github` |
| `gitlab` | `HSCAFFOLD_GITLAB_TOKEN` | service `hscaffold`, username `gitlab` |
| `bitbucket` | `HSCAFFOLD_BITBUCKET_TOKEN` | service `hscaffold`, username `bitbucket` |
| `jira` | `HSCAFFOLD_JIRA_TOKEN` | service `hscaffold`, username `jira` |
| `linear` | `HSCAFFOLD_LINEAR_TOKEN` | service `hscaffold`, username `linear` |
| `notion` | `HSCAFFOLD_NOTION_TOKEN` | service `hscaffold`, username `notion` |
| `shortcut` | `HSCAFFOLD_SHORTCUT_TOKEN` | service `hscaffold`, username `shortcut` |
| `trello` | `HSCAFFOLD_TRELLO_TOKEN` | service `hscaffold`, username `trello` |
| `trello-key` | `HSCAFFOLD_TRELLO_KEY_TOKEN` | service `hscaffold`, username `trello-key` |

The variable of a credential is `HSCAFFOLD_`, then the name in capitals with each `-` as `_`, then `_TOKEN`. An empty variable gives a
warning and the keyring is read instead. Both are **Proposed**.

## ⚙️ How it works

```mermaid
sequenceDiagram
    participant Command as hscaffold credentials
    participant Store as CredentialStore
    participant Env as Environment variables
    participant Keyring as OS keyring
    participant Mask as SecretMask
    Command->>Store: read_token(name)
    Store->>Env: get HSCAFFOLD_<NAME>_TOKEN
    alt variable set and not blank
        Env-->>Store: token
        Store->>Mask: register(token)
        Store-->>Command: CredentialToken, source environment
    else variable empty or not set
        Store->>Keyring: get_password(hscaffold, name)
        Keyring-->>Store: token or nothing
        Store->>Mask: register(token)
        Store-->>Command: CredentialToken, source keyring
    end
```

1. **The variable is read first.** When [`CredentialStore.read_token`](store.py) finds the variable set and not blank,
   it returns the token from the environment, and the keyring is never called.
2. **An empty variable is a warning.** A variable that is set but blank logs a warning, and the keyring is read.
3. **The keyring is read last.** [`CredentialStore`](store.py) asks the keyring for the entry of the credential. A
   keyring that is unavailable or fails raises `SECredentialKeyringError`. A missing entry raises
   `SECredentialMissingError`.
4. **Every token is masked.** Each token read or stored is registered with the `SecretMask` filters of the log
   handlers, or with the masks given to the store.
5. **An unusable token is refused.** A token that holds a line break, a control character or a character outside ASCII
   cannot be sent in a request, and the HTTP library would quote it whole in its error. `CredentialToken` refuses it,
   and the store raises `SECredentialUnusableError`, which never quotes it, when it reads the token and before it
   stores it. An adapter handles it as a missing credential.
6. **Storing.** `save_token` strips the token, refuses an empty one with `SECredentialEmptyError`, and writes it to the
   keyring under the `hscaffold` service.
7. **Printing.** `set_token` prints that the token is stored, and never the token itself. `show_token` prints the
   masked token, its source and its variable. `remove_token` removes the keyring entry and leaves the variable alone:
   a second run prints that there was nothing to remove and does nothing else.

The errors, with their exit codes, are in [`credential_errors.py`](exception/credential_errors.py):

| Error | Exit code | Names |
| --- | --- | --- |
| `SECredentialEmptyError` | 2, usage | A token to store that is empty or blank |
| `SECredentialKeyringError` | 1, failure | The keyring that is unavailable or fails, with the kind of error |
| `SECredentialMissingError` | 1, failure | The credential, its variable, and the command that stores it |
| `SECredentialUnusableError` | 2, usage | A subclass of `SECredentialMissingError`, so that an adapter handles it as a missing credential. The credential, where its token was read, its variable, and the command that stores it |

The models are in [`model/credential/`](../../model/core/credential/): `CredentialName` and `CredentialSource` in its
`enums.py`, and `CredentialToken` in `token/token.py`. Its `value` is a `SecretStr`, which no `str` or `repr` shows.

### The methods of `CredentialStore`

| Method | Does | Raises |
| --- | --- | --- |
| `read_token(name)` | Returns a `CredentialToken` from the variable, else the keyring, and registers the token with the masks | `SECredentialMissingError`, `SECredentialUnusableError`, `SECredentialKeyringError` |
| `save_token(name, token)` | Strips the token, refuses an empty or unusable one, registers it and writes it to the keyring | `SECredentialEmptyError`, `SECredentialUnusableError`, `SECredentialKeyringError` |
| `delete_token(name)` | Removes the keyring entry and leaves the variable alone: `True` when it was removed, `False` when there was none | `SECredentialKeyringError` |
| `set_token(name, token)` | `save_token`, then prints `Stored the <name> token in the keyring.` | As `save_token` |
| `show_token(name)` | `read_token`, then prints `<name>: <masked>, from the <source>. Variable: <variable>.` | As `read_token` |
| `remove_token(name)` | `delete_token`, then prints that the token was removed, or that there was nothing to remove | `SECredentialKeyringError` |

The constructor takes the environment (`os.environ` by default), the keyring backend (`keyring.get_keyring()` at first
use), the masks (those of the `hscaffold` log handlers by default), a `TerminalConsole` and a logger, so that a test
passes its own and never touches the real keyring. A `KeyringError` becomes `SECredentialKeyringError`, which names
the kind of error and never its text.

### Reading a keyring entry

`CredentialStore.read_entry` reads one entry of the keyring, under the service name of the store, whose username is the
key that `harness.yaml` gives as a `url-key`. The webhook sink reads its address this way
([REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

- The value is stripped and registered with the masks, so that it never appears in a log.
- Only the key is logged, never the value.
- A missing or blank entry raises `SECredentialMissingError`. A keyring that is unavailable or fails raises
  `SECredentialKeyringError`.
- No environment variable overrides an entry.

```mermaid
flowchart LR
    Config["harness.yaml url-key"] --> Read["CredentialStore.read_entry"]
    Read --> Keyring[("OS keyring")]
    Keyring --> Value["Stripped value, masked"]
    Read -- "missing or blank" --> Missing["SECredentialMissingError"]
    Read -- "keyring fails" --> Failure["SECredentialKeyringError"]
```

## 🕸️ Code graph

![graphify graph of credentials](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected node is `CredentialStore`, then its errors.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/core/credential
```

## 📁 Structure

```text
credential/
├── README.md                 # This page
├── __init__.py               # Package marker
├── store.py                  # CredentialStore: read, save, delete, set, show and remove a token
└── exception/
    ├── __init__.py           # Re-exports the credential errors
    └── credential_errors.py  # SECredentialError and its four subclasses
```

## 🚀 Usage

```python
from hscaffold.core.credential.store import CredentialStore
from hscaffold.model.core.credential.enums import CredentialName

store = CredentialStore()
token = store.read_token(CredentialName.GITHUB)
print(token.source)  # environment or keyring, never the token
```

## ✅ Testing

```bash
uv run pytest tests/core/credential -n 2
HSCAFFOLD_REAL_KEYRING=1 uv run pytest tests/core/credential/real/keyring
```

- `tests/core/credential/keyring/` holds a stand-in keyring and a refusing one, so the other tests never touch the real
  keyring of the machine.
- `tests/core/credential/leak/` checks that no token reaches a log or a message, even one that an adapter cannot send.
- `tests/core/credential/harness/file/` checks that no token reaches a file.
- The real keyring round trip runs only when `HSCAFFOLD_REAL_KEYRING=1`, which the `keyring` job of the CI sets on
  each system it covers.

## 📖 Related documentation

- [T8, credentials and safety](../../../../docs/specs/03-technical/t08-credentials-and-safety/README.md): the technical
  capability.
- [REQ-T08-01](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md),
  [REQ-T08-02](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)
  and [REQ-T08-03](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md):
  the requirements.
- [D19](../../../../docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md): the OS keyring and the
  environment variables.
- [BR-F1-06](../../../../docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md):
  no credential is written to `harness.yaml`.
- [The repository layout](../../../../docs/specs/03-technical/repository-layout.md): where this folder sits.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP harness · Apache-2.0</sub></p>
