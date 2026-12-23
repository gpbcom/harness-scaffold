# 🎫 T4.01: Credentials in the OS keyring, overridden by environment variables

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A credential store reads a token by name, from its environment variable first and from the operating system's keyring second, and says which source it used.
- `hscaffold credentials set`, `show` and `remove` store a token (asked with no echo), print it masked with its source, and remove it (a second run does nothing).
- A missing token, an empty one or a machine with no keyring gives an error that names the credential, the command and the variable, and no token reaches the output, the logs or a file.
- A `keyring` CI job runs the real save, read and delete round trip on each system the scope gives.

## 🏗️ How it works

1. **The command group is registered:** the main application adds it beside the rule and spec groups, in [`src/hscaffold/commands/hscaffold.py:108`](../../../src/hscaffold/commands/hscaffold.py#L108).
2. **The command holds no logic:** `CredentialsCommand` builds a `CredentialStore` and its `register` adds the `set`, `show` and `remove` sub-commands, in [`src/hscaffold/commands/credentials/credentials.py:59`](../../../src/hscaffold/commands/credentials/credentials.py#L59).
3. **`set` asks for the token with no echo:** `typer.prompt(..., hide_input=True)` is the only source of the token, never an option or an argument, in [`src/hscaffold/commands/credentials/credentials.py:82`](../../../src/hscaffold/commands/credentials/credentials.py#L82).
4. **The name and the variable are modelled:** `CredentialName` lists the four credentials in [`src/hscaffold/models/credentials/enums.py:8`](../../../src/hscaffold/models/credentials/enums.py#L8) and `CredentialSource` the two sources at [line 25](../../../src/hscaffold/models/credentials/enums.py#L25). `CredentialToken` keeps the value as a `SecretStr` ([`token.py:92`](../../../src/hscaffold/models/credentials/tokens/token.py#L92)), builds the variable `HSCAFFOLD_<NAME>_TOKEN` in [`token.py:125`](../../../src/hscaffold/models/credentials/tokens/token.py#L125) and prints a fixed mask ([`token.py:146`](../../../src/hscaffold/models/credentials/tokens/token.py#L146)).
5. **The store reads, environment first:** `read_token` looks at the variable and returns it without touching the keyring, in [`src/hscaffold/credentials/store.py:151-156`](../../../src/hscaffold/credentials/store.py#L151-L156). An empty variable logs a warning and falls through ([line 157](../../../src/hscaffold/credentials/store.py#L157)).
6. **The keyring is resolved late:** `_backend` calls `keyring.get_keyring()` only at the first keyring call, so `--help` and a set variable load no backend, in [`store.py:82-91`](../../../src/hscaffold/credentials/store.py#L82-L91).
7. **Every token is masked:** `_register` gives each value read or stored to the `SecretMask` filters of the `hscaffold` log handlers, in [`store.py:93-114`](../../../src/hscaffold/credentials/store.py#L93-L114).
8. **Failures name what to do:** a missing token raises `SECredentialMissingError` ([`store.py:166-171`](../../../src/hscaffold/credentials/store.py#L166-L171)), a failing or absent keyring `SECredentialKeyringError` through `_keyring_failure` ([`store.py:116-132`](../../../src/hscaffold/credentials/store.py#L116-L132)), an empty token to store `SECredentialEmptyError` ([`store.py:189-194`](../../../src/hscaffold/credentials/store.py#L189-L194)). The family is in [`src/hscaffold/credentials/exceptions/credential_errors.py`](../../../src/hscaffold/credentials/exceptions/credential_errors.py).
9. **Store, show and remove print:** `save_token` ([line 176](../../../src/hscaffold/credentials/store.py#L176)) and `delete_token` ([line 203](../../../src/hscaffold/credentials/store.py#L203)) do the keyring work; `set_token`, `show_token` and `remove_token` ([lines 228-276](../../../src/hscaffold/credentials/store.py#L228-L276)) call them and print through the console. `delete_token` turns a `PasswordDeleteError` into `False`, which makes the second `remove` a no-op ([line 217](../../../src/hscaffold/credentials/store.py#L217)).
10. **CI runs the real keyring:** the `keyring` job on the systems of the scope job, with gnome-keyring in a D-Bus session on Linux, in [`.github/workflows/ci.yml:223-252`](../../../.github/workflows/ci.yml#L223-L252), running [`tests/credentials/real_keyrings/test_real_keyring.py`](../../../tests/credentials/real_keyrings/test_real_keyring.py).

```mermaid
sequenceDiagram
    participant C as CredentialsCommand
    participant S as CredentialStore
    participant E as Environment
    participant K as Keyring
    participant M as SecretMask
    C->>S: show_token(name)
    S->>E: HSCAFFOLD_NAME_TOKEN
    alt variable set
        E-->>S: value
    else not set
        S->>K: get_password
        K-->>S: value
    end
    S->>M: register(value)
    S-->>C: masked line with source
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/.graphify/GRAPH_REPORT.md`](../../../.github/workflows/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +37 | −32 |
| [`.github/workflows/.graphify/graph.svg`](../../../.github/workflows/.graphify/graph.svg) | Modified | 🔄 generated | +1910 | −1665 |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [15-16](../../../.github/workflows/README.md#L15), [47-48](../../../.github/workflows/README.md#L47), [71-76](../../../.github/workflows/README.md#L71), [89](../../../.github/workflows/README.md#L89), [116-122](../../../.github/workflows/README.md#L116), [146](../../../.github/workflows/README.md#L146) | +19 | −3 |
| [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) | Modified | [11-12](../../../.github/workflows/ci.yml#L11), [222-252](../../../.github/workflows/ci.yml#L222) | +33 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9](../../../pyproject.toml#L9) | +1 | −1 |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [26-29](../../../src/hscaffold/commands/README.md#L26), [124-130](../../../src/hscaffold/commands/README.md#L124), [271-286](../../../src/hscaffold/commands/README.md#L271), [323-325](../../../src/hscaffold/commands/README.md#L323), [348-350](../../../src/hscaffold/commands/README.md#L348), [358-364](../../../src/hscaffold/commands/README.md#L358), [392](../../../src/hscaffold/commands/README.md#L392) | +41 | −1 |
| [`src/hscaffold/commands/credentials/__init__.py`](../../../src/hscaffold/commands/credentials/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/commands/credentials/credentials.py`](../../../src/hscaffold/commands/credentials/credentials.py) | Added | [1-106](../../../src/hscaffold/commands/credentials/credentials.py#L1) | +106 | −0 |
| [`src/hscaffold/commands/hscaffold.py`](../../../src/hscaffold/commands/hscaffold.py) | Modified | [12](../../../src/hscaffold/commands/hscaffold.py#L12), [88](../../../src/hscaffold/commands/hscaffold.py#L88), [108](../../../src/hscaffold/commands/hscaffold.py#L108) | +3 | −1 |
| [`src/hscaffold/credentials/README.md`](../../../src/hscaffold/credentials/README.md) | Modified | [1-3](../../../src/hscaffold/credentials/README.md#L1), [5-10](../../../src/hscaffold/credentials/README.md#L5), [12-188](../../../src/hscaffold/credentials/README.md#L12) | +186 | −3 |
| [`src/hscaffold/credentials/exceptions/__init__.py`](../../../src/hscaffold/credentials/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/credentials/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/credentials/exceptions/credential_errors.py`](../../../src/hscaffold/credentials/exceptions/credential_errors.py) | Added | [1-30](../../../src/hscaffold/credentials/exceptions/credential_errors.py#L1) | +30 | −0 |
| [`src/hscaffold/credentials/store.py`](../../../src/hscaffold/credentials/store.py) | Added | [1-276](../../../src/hscaffold/credentials/store.py#L1) | +276 | −0 |
| [`src/hscaffold/models/credentials/__init__.py`](../../../src/hscaffold/models/credentials/__init__.py) | Added | [1](../../../src/hscaffold/models/credentials/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/credentials/enums.py`](../../../src/hscaffold/models/credentials/enums.py) | Added | [1-34](../../../src/hscaffold/models/credentials/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/models/credentials/tokens/__init__.py`](../../../src/hscaffold/models/credentials/tokens/__init__.py) | Added | [1](../../../src/hscaffold/models/credentials/tokens/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/credentials/tokens/exceptions/__init__.py`](../../../src/hscaffold/models/credentials/tokens/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/credentials/tokens/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py`](../../../src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py) | Added | [1-20](../../../src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/models/credentials/tokens/token.py`](../../../src/hscaffold/models/credentials/tokens/token.py) | Added | [1-160](../../../src/hscaffold/models/credentials/tokens/token.py#L1) | +160 | −0 |
| [`tests/commands/credentials/test_credentials.py`](../../../tests/commands/credentials/test_credentials.py) | Added | [1-94](../../../tests/commands/credentials/test_credentials.py#L1) | +94 | −0 |
| [`tests/credentials/harness_files/test_tokens.py`](../../../tests/credentials/harness_files/test_tokens.py) | Added | [1-88](../../../tests/credentials/harness_files/test_tokens.py#L1) | +88 | −0 |
| [`tests/credentials/keyrings/refusing_keyring.py`](../../../tests/credentials/keyrings/refusing_keyring.py) | Added | [1-27](../../../tests/credentials/keyrings/refusing_keyring.py#L1) | +27 | −0 |
| [`tests/credentials/keyrings/stand_in_keyring.py`](../../../tests/credentials/keyrings/stand_in_keyring.py) | Added | [1-40](../../../tests/credentials/keyrings/stand_in_keyring.py#L1) | +40 | −0 |
| [`tests/credentials/leaks/test_token_leaks.py`](../../../tests/credentials/leaks/test_token_leaks.py) | Added | [1-160](../../../tests/credentials/leaks/test_token_leaks.py#L1) | +160 | −0 |
| [`tests/credentials/real_keyrings/test_keyring_job.py`](../../../tests/credentials/real_keyrings/test_keyring_job.py) | Added | [1-72](../../../tests/credentials/real_keyrings/test_keyring_job.py#L1) | +72 | −0 |
| [`tests/credentials/real_keyrings/test_real_keyring.py`](../../../tests/credentials/real_keyrings/test_real_keyring.py) | Added | [1-38](../../../tests/credentials/real_keyrings/test_real_keyring.py#L1) | +38 | −0 |
| [`tests/credentials/test_store.py`](../../../tests/credentials/test_store.py) | Added | [1-304](../../../tests/credentials/test_store.py#L1) | +304 | −0 |
| [`tests/models/credentials/test_enums.py`](../../../tests/models/credentials/test_enums.py) | Added | [1-61](../../../tests/models/credentials/test_enums.py#L1) | +61 | −0 |
| [`tests/models/credentials/tokens/test_token.py`](../../../tests/models/credentials/tokens/test_token.py) | Added | [1-167](../../../tests/models/credentials/tokens/test_token.py#L1) | +167 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +281 | −7 |
| **30 files** | | | **+4220** | **−1713** |
<!-- /changes -->

- [`src/hscaffold/credentials/store.py`](../../../src/hscaffold/credentials/store.py), lines [`28-276`](../../../src/hscaffold/credentials/store.py#L28-L276): the store, with its printing methods folded in as one class per entity.
- [`src/hscaffold/credentials/exceptions/`](../../../src/hscaffold/credentials/exceptions/credential_errors.py): the `SECredential*Error` family, in [`credential_errors.py`](../../../src/hscaffold/credentials/exceptions/credential_errors.py) and re-exported by [`__init__.py`](../../../src/hscaffold/credentials/exceptions/__init__.py#L10-L15).
- [`src/hscaffold/models/credentials/`](../../../src/hscaffold/models/credentials/enums.py): the two enums, the `CredentialToken` model ([`token.py:18`](../../../src/hscaffold/models/credentials/tokens/token.py#L18)) and its exceptions ([`credential_token_exceptions.py`](../../../src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py)).
- [`src/hscaffold/commands/credentials/credentials.py`](../../../src/hscaffold/commands/credentials/credentials.py), lines [`15-106`](../../../src/hscaffold/commands/credentials/credentials.py#L15-L106): the command class, in a sub-folder because `commands/` already held five Python files. [`hscaffold.py:12`](../../../src/hscaffold/commands/hscaffold.py#L12) imports it and [`hscaffold.py:108`](../../../src/hscaffold/commands/hscaffold.py#L108) registers it.
- [`pyproject.toml`](../../../pyproject.toml) and [`uv.lock`](../../../uv.lock): the `keyring>=25` dependency.
- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml#L223-L252): the `keyring` job; [`.github/workflows/README.md`](../../../.github/workflows/README.md#L71-L75) describes it.
- [`tests/credentials/`](../../../tests/credentials/test_store.py): store tests ([`test_store.py`](../../../tests/credentials/test_store.py)), the stand-in keyrings ([`stand_in_keyring.py`](../../../tests/credentials/keyrings/stand_in_keyring.py), [`refusing_keyring.py`](../../../tests/credentials/keyrings/refusing_keyring.py)), the leak test ([`test_token_leaks.py`](../../../tests/credentials/leaks/test_token_leaks.py)), the `harness.yaml` refusal ([`test_tokens.py`](../../../tests/credentials/harness_files/test_tokens.py)) and the real-keyring tests ([`test_real_keyring.py`](../../../tests/credentials/real_keyrings/test_real_keyring.py), [`test_keyring_job.py`](../../../tests/credentials/real_keyrings/test_keyring_job.py)).
- [`tests/commands/credentials/test_credentials.py`](../../../tests/commands/credentials/test_credentials.py), [`tests/models/credentials/test_enums.py`](../../../tests/models/credentials/test_enums.py) and [`tests/models/credentials/tokens/test_token.py`](../../../tests/models/credentials/tokens/test_token.py): the command and the model tests.
- [`src/hscaffold/credentials/README.md`](../../../src/hscaffold/credentials/README.md), [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) and the graphs under `.graphify/`: the READMEs of the touched folders, redrawn.

## 🧪 How to test it

```bash
uv run pytest tests/credentials tests/commands/credentials tests/models/credentials -n 2
HSCAFFOLD_REAL_KEYRING=1 uv run pytest tests/credentials/real_keyrings -p no:xdist
uv run pytest tests/conventions -n 2
```

The first runs the default suite on stand-in keyrings, the second touches the real keyring of the machine, the third checks the layout rules.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 9414 passed, 15 skipped.
- [pytest of the harness](tests-evidences/pytest-harness.txt): passes.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [Merged onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt) and [verdict](tests-evidences/verdict.json): pass.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/credentials/README.md`](../../../src/hscaffold/credentials/README.md) | The sequence diagram's keyring branch registers and returns a token even when the keyring returns nothing. Add an alt for "nothing" leading to `SECredentialMissingError`, and one for a failing keyring leading to `SECredentialKeyringError`. Reword the Testing bullet: `harness_files/` checks that `harness.yaml` refuses a token key and that the replay scan refuses a token-like value. |
| [`tests/credentials/harness_files/test_tokens.py`](../../../tests/credentials/harness_files/test_tokens.py) | `HarnessConfigFile().load` refuses a token-named key but accepts a token-looking value (for example `project.description: ghp_...`). Only `CredentialScan.scan_config`, run by `init --config` replay, refuses it. Ask the owner whether the model itself should refuse token-like values, as REQ-T08-03 criterion 1 reads. |
| [`tests/commands/credentials/test_credentials.py`](../../../tests/commands/credentials/test_credentials.py), [`tests/credentials/real_keyrings/test_keyring_job.py`](../../../tests/credentials/real_keyrings/test_keyring_job.py) | Move the module-level `ENVIRONMENT` dict into `TestCredentialsCommand` as a `ClassVar`, and the `Step` and `Job` aliases of `test_keyring_job.py`: the convention scanner lets them through, but AGENT.md does not. |
| [`src/hscaffold/credentials/store.py`](../../../src/hscaffold/credentials/store.py#L10) | `import keyring` now loads on every `hscaffold` command through `HscaffoldCommand`, `CredentialsCommand` and `CredentialStore`. Measure the cold start of `hscaffold --version` on the three CI systems; if it matters, resolve the backend through a module imported only when needed (the backend itself is already resolved lazily). |
| [`src/hscaffold/credentials/README.md`](../../../src/hscaffold/credentials/README.md#L18-L41) | Rewrap the status note and the Overview to 120 characters: they leave the fragments "The" and "Its" at the end of a line. |
