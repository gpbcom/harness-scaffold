# 🎫 T0.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- `--version` prints the version and exits 0, and the metadata declares one console script ([REQ-T01-01](../../specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), [I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- A command class holds no logic and calls a module; nothing reads `sys.argv`; nothing sits at module level ([`AGENT.md`](../../../AGENT.md), rules `command-logic`, `sys-argv`, `module-level-code`).
- `from __future__ import annotations` comes first in every file ([`AGENT.md`](../../../AGENT.md), rule `future-import`).
- The version line is on stdout only ([I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- No ticket ID or fact is invented (TKT-8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the one `if` of `--version` sits | In `VersionFlag.show` | In `_root` | One more class and file |
| [📜 D2](#d2) | How the option help is written under the future import | `HscaffoldCommand.VERSION_HELP` | Bare `VERSION_HELP` | A longer annotation |
| [📜 D3](#d3) | How the flag stops the command | A stop callable (`ctx.exit`) | A click callback | A recording callable in tests |
| [📜 D4](#d4) | How the CLI tests read output and set the environment | `result.stdout`, `env` on each `invoke` | `result.output`, `CliRunner(env=...)` | Env repeated per call |
| [📜 D5](#d5) | README graph and badges | Commands graph image, Typer badge | "No code graph" line, template badges | Graph may go stale |
| [📜 D6](#d6) | How the empty folders are described | By technical capability | Roadmap ticket IDs | Less precise timing |
| [📜 D7](#d7) | Testing command in the package README | `tests/commands tests/terminal` | `tests/commands` only | May name a folder not yet present |
| [📜 D8](#d8) | Where `PackageVersion` sits | In `commands/` | A module | Breaks the layout's reservation (follow-up) |

## <a id="d1"></a>📜 D1: Where the one `if` of `--version` sits

**Chosen:** `VersionFlag.show` · **Where:** [`src/hscaffold/terminal/version_flag.py:41`](../../../src/hscaffold/terminal/version_flag.py#L41) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `VersionFlag.show` in `terminal/` | The command class holds no branch, as the `command-logic` rule and criterion 5 ask | One more class |
| `if` in `_root` | Fewer files | Breaks `command-logic` |

**Trade-off:** an extra class buys a command class that calls a module.

**Revisit when:** the command-logic rule is relaxed (see the review follow-up on the `or` default).

## <a id="d2"></a>📜 D2: How the option help is written under the future import

**Chosen:** `HscaffoldCommand.VERSION_HELP` · **Where:** [`src/hscaffold/commands/hscaffold_command.py:47`](../../../src/hscaffold/commands/hscaffold_command.py#L47) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Qualified name | Resolves at call time and keeps the future-import rule | Longer line |
| Bare `VERSION_HELP` (the brief) | Shorter | The annotations become strings that Typer evaluates in module globals, where the name is undefined (`NameError`) |
| Drop the future import in this file | Bare name works | Breaks `future-import` |

**Trade-off:** a qualified name in an annotation.

**Revisit when:** the help moves out of the class.

## <a id="d3"></a>📜 D3: How the flag stops the command

**Chosen:** a stop callable, `ctx.exit`, passed to `show` · **Where:** [`src/hscaffold/commands/hscaffold_command.py:56`](../../../src/hscaffold/commands/hscaffold_command.py#L56) · **Source:** plan change approved by the person (review note)

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop callable | Typer 0.29 ships without click, so no click callback is available | Tests pass a recording callable |
| Click callback | The usual Typer pattern | Not available with Typer 0.29 as installed |

**Trade-off:** a hand-made stop in tests, a real callable and no mock ([`tests/terminal/test_version_flag.py`](../../../tests/terminal/test_version_flag.py)).

**Revisit when:** Typer's own version option is usable without click.

## <a id="d4"></a>📜 D4: How the CLI tests read output and set the environment

**Chosen:** `result.stdout`, and `env` passed on each `invoke` · **Where:** [`tests/commands/test_hscaffold_command.py:17-25`](../../../tests/commands/test_hscaffold_command.py#L17-L25) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `result.stdout`, env on `invoke` | stdout excludes stderr, so "exactly on stdout" is checked precisely; one place sets the env | Env passed on every call |
| `result.output` | Shorter | Mixes stderr in |
| `CliRunner(env=...)` | Env set once | Departs from the brief's wording |

**Trade-off:** precision over brevity.

**Revisit when:** a test needs the combined stream.

## <a id="d5"></a>📜 D5: README graph and badges

**Chosen:** the commands graph as an image with its report summary, a Typer badge and the Apache-2.0 licence · **Where:** [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Graph image, Typer badge | README complete under TKT-29; badges match what the folder uses and [`pyproject.toml`](../../../pyproject.toml) | The graph must stay fresh |
| "No code graph" line | No staleness | The folder has code to draw |
| Template badges (Pydantic, AGPL) | No edit | Wrong for this folder |

**Trade-off:** a graph to redraw when the code changes.

**Revisit when:** `commands/` gains sub-commands (redraw).

## <a id="d6"></a>📜 D6: How the empty folders are described

**Chosen:** by technical capability (T1, T2 to T9, F1 to F8) from [the repository layout](../../specs/03-technical/repository-layout.md) · **Where:** [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ By capability | Stated by the layout page; no invented ID (TKT-8) | Less precise on timing |
| Roadmap ticket IDs | Precise | The worker could not verify them |
| Omit | Shorter | Leaves the empty folders unexplained |

**Trade-off:** timing stays vague.

**Revisit when:** the folders get code.

## <a id="d7"></a>📜 D7: Testing command in the package README

**Chosen:** `uv run pytest tests/commands tests/terminal` · **Where:** [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Both folders | Covers every test this ticket adds | Names a folder that may not exist in another checkout |
| `tests/commands` only | Always present | Misses the flag tests |

**Trade-off:** a command that is only right while `tests/terminal` exists.

**Revisit when:** the folder set changes.

## <a id="d8"></a>📜 D8: Where `PackageVersion` sits

**Chosen:** in `commands/` · **Where:** [`src/hscaffold/commands/package_version.py`](../../../src/hscaffold/commands/package_version.py) · **Source:** read from the diff, and the review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `commands/` | Next to its only caller | The layout reserves `commands/` for command classes |
| A module (`modules/` or `terminal/`) | Matches the layout | The reason this was not done is not recorded: open point |

**Trade-off:** a layout deviation, listed as a follow-up.

**Revisit when:** `modules/` gets its first code, or with T0.09.

## 🧐 Assumptions behind the choices

- Typer's command info shape and the recording stop callable: support [D3](#d3) and [D4](#d4).
- The graphs are drawn before the README text and left to integrate: support [D5](#d5).
- Capability names rather than invented ticket IDs: support [D6](#d6).
- Apache-2.0 from [`pyproject.toml`](../../../pyproject.toml): supports [D5](#d5).
