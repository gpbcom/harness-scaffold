# 🎫 T9.14: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Telemetry is opt-in and off by default, with zero calls when off (D50, REQ-T01-08, [Privacy](../../specs/05-non-functional/privacy.md#measure)).
- The event holds four fields only, and no code, path, name or error text (REQ-T01-08 criteria 3 and 4).
- A slow or unreachable collector changes neither output, duration nor exit code (criterion 6).
- Existing behaviour and tests are unchanged without the key (criterion 8, D47).
- Code lives in the layers of D54, models in Pydantic with no `@classmethod` (D37), one class per file, and a command class holds no logic ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the code lives | Layered folders | `src/hscaffold/telemetry/` | The ticket's stated path is not used |
| [📜 D2](#d2) | What counts as consent | Key plus machine consent | The key alone | Stricter than the specifications |
| [📜 D3](#d3) | When events leave | Queue at end, send by the next command in a daemon thread | Send at the end of the same command | The last events may never be sent |
| [📜 D4](#d4) | Shape of the command | A `telemetry on/off` group | Two top-level commands | One more Typer object |
| [📜 D5](#d5) | The shared `Telemetry` instance | One instance from `HscaffoldCommand` | A separate one in `main` or in `TelemetryCommand` | Tests inject it, production shares it |
| [📜 D6](#d6) | Refusing a non-boolean in `write_keys` | Guard in the file class | Make the model refuse None | Key name special-cased |
| [📜 D7](#d7) | Test isolation of the keyring | Monkeypatch the keyring backend | Set a token variable or `set_keyring` | Reaches a private attribute |
| [📜 D8](#d8) | Detecting a group in the test walk | `hasattr(command, "commands")` | Import `Group` from Typer's vendored click | Duck typing may over-match |
| [📜 D9](#d9) | README edits | Additions only | Rewrite the layout | A longer page |

## <a id="d1"></a>📜 D1: Where the code lives

**Chosen:** `model/module/telemetry`, `module/telemetry`, `command/telemetry` · **Where:** [`src/hscaffold/module/telemetry/telemetry.py`](../../../src/hscaffold/module/telemetry/telemetry.py) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Layered folders | D54 and the `layer-imports` test refuse a folder beside the layers | Differs from the path in TICKET.md and the ticket graph |
| `src/hscaffold/telemetry/` | The path the roadmap names | Fails the convention test |

**Trade-off:** the acceptance tests stay in `tests/telemetry/` while unit tests mirror the source.

**Revisit when:** the roadmap path is updated.

## <a id="d2"></a>📜 D2: What counts as consent

**Chosen:** the key must be true and the person must have agreed on this machine · **Where:** [`src/hscaffold/module/telemetry/queue/queue.py`](../../../src/hscaffold/module/telemetry/queue/queue.py) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Key plus machine consent | `harness.yaml` is shared through Git, so the key cannot mean everyone agreed | A teammate who set the key by hand is asked once |
| The key alone | Simpler, no record per machine | One person's commit would turn it on for others, against opt-in |

**Trade-off:** stricter than the specifications, which say only "a project and a machine that never turned it on".

**Revisit when:** the specifications define consent per project.

## <a id="d3"></a>📜 D3: When events leave

**Chosen:** queue at the end, deliver in the next command from a daemon thread · **Where:** [`src/hscaffold/module/telemetry/telemetry.py:269`](../../../src/hscaffold/module/telemetry/telemetry.py#L269), [`src/hscaffold/module/telemetry/delivery/delivery.py:77`](../../../src/hscaffold/module/telemetry/delivery/delivery.py#L77) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Queue, then a thread nobody waits for | Criterion 6: output, duration and exit code are untouched | Events of a person who stops using the engine are never sent, and one may rarely be sent twice |
| Send at the end of the same command | Fewer lost events | The command would wait for the 5 s timeout or the collector |

**Trade-off:** completeness is given up for a command that never waits.

**Revisit when:** a measured loss of events matters.

## <a id="d4"></a>📜 D4: Shape of the command

**Chosen:** a sub-Typer group `telemetry` with `on` and `off` · **Where:** [`src/hscaffold/command/telemetry/telemetry.py:50`](../../../src/hscaffold/command/telemetry/telemetry.py#L50) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Group | Matches `hscaffold telemetry on|off` and the `CredentialsCommand` pattern | One more Typer object |
| `telemetry-on`, `telemetry-off` | No group | Does not match the specified form |

**Trade-off:** one more object for consistency.

**Revisit when:** a third subcommand needs a different layout.

## <a id="d5"></a>📜 D5: The shared `Telemetry` instance

**Chosen:** `HscaffoldCommand.telemetry` defaults to `Telemetry(version=self.version)` and goes to `TelemetryCommand` and `main` · **Where:** [`src/hscaffold/command/hscaffold.py:67`](../../../src/hscaffold/command/hscaffold.py#L67) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared instance | The recorded command and the guard agree, and tests can inject it | `TelemetryCommand` alone defaults to a version-less instance |
| A separate instance in `main` | Simple | The guard would not see the name recorded by the callback |
| One built in `TelemetryCommand` | Local | Same split |

**Trade-off:** production must always pass the shared instance.

**Revisit when:** a second entry point builds the application.

## <a id="d6"></a>📜 D6: Refusing a non-boolean in `write_keys`

**Chosen:** an explicit `isinstance(bool)` guard · **Where:** [`src/hscaffold/core/config/file.py:446-448`](../../../src/hscaffold/core/config/file.py#L446-L448) · **Source:** K11, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Guard in the file class | Stays in one file, and `load()` keeps turning None into the default | The key name is special-cased |
| Make the model refuse None | One place | Breaks the None-to-default rule of [`AGENT.md`](../../../AGENT.md) and is another task's file |
| Check in `_check_section` | Generic | Not chosen, no reason recorded |

K02 removed None from the refused values of its test ([`tests/core/config/test_telemetry_key.py:105`](../../../tests/core/config/test_telemetry_key.py#L105)), since the model turns None into the default. No test now pins the None refusal (follow-up).

**Trade-off:** a special case for a test gap to close.

**Revisit when:** more boolean keys need the same guard.

## <a id="d7"></a>📜 D7: Test isolation of the keyring

**Chosen:** an autouse `quiet_keyring` that patches `keyring.get_keyring`, and in the leak test `keyring.core._keyring_backend` set to None through monkeypatch · **Where:** [`tests/telemetry/conftest.py:18`](../../../tests/telemetry/conftest.py#L18), [`tests/core/credential/leak/test_token_leaks.py:46`](../../../tests/core/credential/leak/test_token_leaks.py#L46) · **Source:** K09, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Monkeypatch | Restored by pytest with no cleanup code, and it restores the true prior state | The leak test reaches a private keyring attribute |
| Set `HSCAFFOLD_GITHUB_TOKEN` | Simple | A token could make `doctor` open a GitHub connection and break the no-connection check |
| `set_keyring` and restore | Public API | The old code froze an auto-picked test backend into global state |

**Trade-off:** a private attribute for exact restoration, no assertion changed.

**Revisit when:** the keyring library exposes a public reset.

## <a id="d8"></a>📜 D8: Detecting a group in the test walk

**Chosen:** `hasattr(command, "commands")`, with `Command` of `typer._click.core` for the annotation · **Where:** [`tests/telemetry/conftest.py`](../../../tests/telemetry/conftest.py) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Duck typing | Works with plain click and Typer's vendored click, no private import for the check | Matches any object with a `commands` attribute |
| Import `Group` from the vendored class | Exact | Private module |
| `isinstance` against both | Exact | Verbose |

**Trade-off:** acceptable in a test; the annotation does rely on a private module so mypy passes.

**Revisit when:** Typer stops vendoring click.

## <a id="d9"></a>📜 D9: README edits

**Chosen:** a new subsection and added lines only · **Where:** [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Additions only | Mergeable with the other open ticket that edits it (TKT-16) | A longer page |
| Rewrite the layout | A tidier page | Conflicts with the other ticket |

The exit codes are named from the consent flow's error classes (busy 1, project missing and unattended 2), not the generic mapping, which makes them depend on those classes keeping their codes. The diagram shows `Telemetry.guard` before `ErrorReport.guard`.

**Trade-off:** a longer page for a clean merge.

**Revisit when:** the other ticket merges.

## 🧐 Assumptions behind the choices

- A consent recorded on the machine is also required: supports [D2](#d2).
- No production collector address, and events sent by the next command with at most 500 per project: supports [D3](#d3).
- The model turns None into the default while `write_keys` refuses a non-boolean: supports [D6](#d6).
- The keyring failures were test pollution: supports [D7](#d7).
- The exit codes come from the error classes: supports [D9](#d9).
