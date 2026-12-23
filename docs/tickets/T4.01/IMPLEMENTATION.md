# 🎫 T4.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The environment variable wins and the keyring is not called then; the token is read back on three systems in CI (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md)).
- No token in stdout, stderr, the log or a file, at DEBUG and after a failure; zero secrets found (criterion 6, NFR-SEC-01 and NFR-SEC-02 in [`docs/specs/05-non-functional/security.md`](../../specs/05-non-functional/security.md)).
- One class and one file per entity, at most five Python files per folder, a command class that holds no logic, Typer only in `commands/` ([`AGENT.md`](../../../AGENT.md)).
- A second `credentials remove` does nothing (REQ-T01-03, criterion 4).
- The default suite uses a stand-in keyring, so the real one runs only in CI (assumption of [TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the printing lives | In `CredentialStore` | A `CredentialManager` class | A store that also prints |
| [📜 D2](#d2) | How `set` gets the token | `typer.prompt` with no echo | A `--token` option | A token cannot be piped as an option |
| [📜 D3](#d3) | Base of the command class | Plain class, no base | Subclass `LifecycleCommand` | No exit helpers of that base |
| [📜 D4](#d4) | Where the command lives | `commands/credentials/` sub-folder | Flat `commands/credentials.py` | One more folder |
| [📜 D5](#d5) | When the keyring backend is resolved | At the first keyring call | In the constructor | A lazy attribute to check |
| [📜 D6](#d6) | Type of the parametrised enum argument in tests | `Type[Enum]` | `type` with `type: ignore` | A wider type than needed |
| [📜 D7](#d7) | Shape of the README diagrams | A sequence diagram | A flowchart | Branches drawn less compactly |
| [📜 D8](#d8) | Wording of the `keyring` CI job | Independent round trip per system | Cross-system read-back | No cross-system guarantee |
| [📜 D9](#d9) | Where the `harness.yaml` refusal sits | Existing code, acceptance tests only | Move the prefix check into the model | A token-like value loads |

## <a id="d1"></a>📜 D1: Where the printing lives

**Chosen:** the print methods go under the Publicly Exposed banner of `CredentialStore`, with the console built in the constructor · **Where:** [`src/hscaffold/credentials/store.py:228-276`](../../../src/hscaffold/credentials/store.py#L228-L276) · **Source:** K12, and the plan change approved after the first run stopped on `one-class-per-entity`

| Option | For | Against |
| --- | --- | --- |
| ✅ Methods on `CredentialStore` | One class per entity, as [`AGENT.md`](../../../AGENT.md) and the approved plan require | The store reads, stores and prints |
| A separate `CredentialManager` class | Keeps the store free of the console | Two classes of one folder differing only in their last word fail `one-class-per-entity` (the first run stopped on it) |
| A manager in a sub-folder | Would pass the scanner | No reason is recorded for it beyond the scanner; the plan chose to fold |

**Trade-off:** a store that also prints, for one class per entity.

**Revisit when:** a second front end (not the command line) needs the store without a console.

## <a id="d2"></a>📜 D2: How `set` gets the token

**Chosen:** `typer.prompt(..., hide_input=True)` · **Where:** [`src/hscaffold/commands/credentials/credentials.py:82`](../../../src/hscaffold/commands/credentials/credentials.py#L82) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Hidden prompt | Keeps the token out of shell history and process lists, never echoed (criterion 1) | Needs a terminal or piped input |
| A `--token` option | Scriptable | The token lands in shell history and process lists |
| An argument | Scriptable | Same exposure |

**Trade-off:** no non-interactive `set`; CI uses the environment variable instead.

**Revisit when:** a scripted store of a token is asked for.

## <a id="d3"></a>📜 D3: Base of the command class

**Chosen:** a plain class taking `store or CredentialStore()` · **Where:** [`src/hscaffold/commands/credentials/credentials.py:15`](../../../src/hscaffold/commands/credentials/credentials.py#L15) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain class | The brief pins no callback or exit handling; SE errors reach `ErrorReport.guard` | No shared helpers |
| Subclass `LifecycleCommand`, as `RuleCommand` does | Same shape as the rule group | Its exit helpers are not needed here |

**Trade-off:** small divergence from `RuleCommand`.

**Revisit when:** the group needs a callback or its own exit codes.

## <a id="d4"></a>📜 D4: Where the command lives

**Chosen:** `commands/credentials/credentials.py` · **Where:** [`src/hscaffold/commands/credentials/credentials.py`](../../../src/hscaffold/commands/credentials/credentials.py) · **Source:** PLAN.md, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folder | `commands/` already held five Python files, the `files-per-folder` limit | [`TICKET.md`](TICKET.md) words the path as `commands/credentials.py`; one more folder |
| Flat file | The path of TICKET.md | Breaks the five-file limit |

**Trade-off:** the ticket's path differs; the plan records it as an assumption.

**Revisit when:** `commands/` is reorganised.

## <a id="d5"></a>📜 D5: When the keyring backend is resolved

**Chosen:** at the first keyring call · **Where:** [`src/hscaffold/credentials/store.py:82-91`](../../../src/hscaffold/credentials/store.py#L82-L91) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Lazy | `--version` and `--help` load no backend; a set variable makes 0 keyring calls (REQ-T08-02) | `import keyring` itself still loads at start (see follow-up) |
| In the constructor | Simpler | `CredentialStore()` is built on every `hscaffold` command, so every command would resolve a backend |

**Trade-off:** one `None` check at each call.

**Revisit when:** the cold start of `hscaffold --version` is measured on the three CI systems (follow-up of [EXPLAIN.md](EXPLAIN.md)).

## <a id="d6"></a>📜 D6: Type of the parametrised enum argument

**Chosen:** `Type[Enum]` · **Where:** [`tests/models/credentials/test_enums.py:43`](../../../tests/models/credentials/test_enums.py#L43) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `Type[Enum]` | mypy iterates and reads `__members__` with no ignore | Wider than `StrEnum` |
| `type` with `type: ignore` | Short | An ignore |
| `Type[StrEnum]` | Exact | Narrower than needed, per K02 |

**Trade-off:** a slightly wider type in a test.

**Revisit when:** the scanner or mypy changes how it reads enums.

## <a id="d7"></a>📜 D7: Shape of the README diagrams

**Chosen:** a sequence diagram in the credentials README · **Where:** [`src/hscaffold/credentials/README.md`](../../../src/hscaffold/credentials/README.md) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Sequence diagram | Shows the order of calls and the alternative paths | Less compact; its keyring branch omits the failure paths (follow-up) |
| Flowchart | Compact | Hides who calls whom (K15's reason for its final choice) |
| Class diagram | Shows the models | Does not show the read order |

**Trade-off:** the diagram needs two more `alt` branches (follow-up).

**Revisit when:** the follow-up is done.

## <a id="d8"></a>📜 D8: Wording of the `keyring` CI job

**Chosen:** each system runs its own save, read and delete round trip · **Where:** [`.github/workflows/README.md:71-75`](../../../.github/workflows/README.md#L71-L75) · **Source:** K17, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Independent round trip per system | Matches what [`ci.yml`](../../../.github/workflows/ci.yml#L223-L252) runs | Claims no cross-system guarantee |
| Cross-system read-back | Matches the wording of criterion 1 read broadly | Would need a job that shares a credential across systems, which a system's own keyring cannot do |
| Dropping the NFR-PLAT-09 citation | Shorter | It is the platforms budget the job meets |

**Trade-off:** the README claims only what the job does.

**Revisit when:** a shared credential service is part of the roadmap.

## <a id="d9"></a>📜 D9: Where the `harness.yaml` refusal sits

**Chosen:** existing code, with acceptance tests only · **Where:** [`tests/credentials/harness_files/test_tokens.py:54`](../../../tests/credentials/harness_files/test_tokens.py#L54) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Tests on existing code | `HarnessConfigFile` refuses a token key (T0.06) and `CredentialScan` refuses a token-like value on replay (T2.08), so criterion 7 is already met | `load` accepts a token-looking value |
| Move the prefix check into the model | Reads as REQ-T08-03 criterion 1 | Replaces `SESetupReplayCredentialError` with `SEHarnessConfigCredential` in existing tests outside this ticket |

**Trade-off:** the reading is the approved plan's; it is a follow-up question for the owner.

**Revisit when:** the owner answers the follow-up.

## 🧐 Assumptions behind the choices

- No assumption was accepted by the reviewer; the plan's own are listed in [`PLAN.md`](PLAN.md): supports [D4](#d4), [D5](#d5) and [D9](#d9).
