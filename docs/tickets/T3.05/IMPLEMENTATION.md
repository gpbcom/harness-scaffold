# 🎫 T3.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The folder is written through the managed files of P1 and each file is recorded in the manifest, so the flow reuses `Generation`, `UpgradeDiff`, `PreviewScreen` and `BackupFolder` and may not change them ([TICKET.md](TICKET.md), REQ-T07-02).
- A command class holds no logic and calls a module ([`AGENT.md`](../../../AGENT.md), section "The rule that is reversed").
- A second run changes nothing, and a file edited by hand is never overwritten without confirmation ([TICKET.md](TICKET.md), criteria 2 and 7).
- Nothing in the code states a command-line option the specifications do not state (TKT-8).
- Test files hold no `object` or `Any` annotation and pass mypy ([`AGENT.md`](../../../AGENT.md), "Typing").

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the diff ignores other managed files | Restrict the manifest to rendered paths, then compare | Filter the preview after the compare | `model_copy` skips validation |
| [📜 D2](#d2) | How overrides are marked in the preview | Rebuild `FileChange` and `ChangePreview` with `model_copy` | Change `UpgradeDiff` | A second pass over the preview |
| [📜 D3](#d3) | The default folder test | `folder is not None` | `folder or DEFAULT_FOLDER` | Differs from the brief's interface text |
| [📜 D4](#d4) | Structure of `init` | Private helpers and `match` on `ConfirmAnswer` | One long method, or `if`/`elif` | One more log line |
| [📜 D5](#d5) | How `SpecCommand` registers | A plain class with `add_to` | A `LifecycleCommand` with `register` | Name differs from `RuleCommand` |
| [📜 D6](#d6) | Type of the `--folder` option | `Optional[str]` | `Optional[Path]` | The flow validates the string |
| [📜 D7](#d7) | How the command tests run | Typer app called directly under `ErrorReport().guard` | `CliRunner`, or a subprocess | Cannot prove no question beyond `[y/N]` absent |
| [📜 D8](#d8) | Test layout of the folder | One folder with three test classes | Helper function for construction | Repeated constructor calls |
| [📜 D9](#d9) | Test typing | Explicit `folder` parameter, a typed dict literal, a bare `check()` call | `**options`, `object` kwargs, `type: ignore` | Less generic helpers |
| [📜 D10](#d10) | README of the module | Flowchart of the `SpecFolder` steps, targeted corrections | Sequence or class diagram, full rewrite | Refusals shown, call order less precise |
| [📜 D11](#d11) | Command options in the READMEs | Document `--folder` and `--yes` as the code has them, the spec group as its own item | Merge into the lifecycle list | A longer section |

## <a id="d1"></a>📜 D1: How the diff ignores other managed files

**Chosen:** restrict the manifest to the rendered paths before `UpgradeDiff.compare` · **Where:** [`src/hscaffold/modules/specs/folders/folder.py:163-178`](../../../src/hscaffold/modules/specs/folders/folder.py#L163-L178), used at [`folder.py:327-328`](../../../src/hscaffold/modules/specs/folders/folder.py#L327-L328) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Restrict the manifest, then compare unchanged | Files of other tools never show as REMOVED or DRIFTED, and the shared comparison is untouched | `model_copy` skips validation, though it only filters entries |
| Filter the preview after the compare | The manifest stays whole | Drift and removal are decided on files this flow does not own, then thrown away |

**Trade-off:** a copy that is not re-validated, accepted because it only removes entries from a validated manifest.

**Revisit when:** `UpgradeDiff` takes a scope of paths itself.

## <a id="d2"></a>📜 D2: How overrides are marked in the preview

**Chosen:** rebuild each added or changed `FileChange` with the reason "override", then the preview, with `model_copy` · **Where:** [`folder.py:144-161`](../../../src/hscaffold/modules/specs/folders/folder.py#L144-L161) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Mark after the compare, in the flow | Meets criterion 3 (the preview marks "override") with no change to shared code | Reasons are set in two places |
| Change `UpgradeDiff` | One place for reasons | Forbidden for this ticket, since the file belongs to P1 and other tickets |

**Trade-off:** the flow knows the override reason string ([`folder.py:69`](../../../src/hscaffold/modules/specs/folders/folder.py#L69)).

**Revisit when:** `UpgradeDiff` learns about overrides.

## <a id="d3"></a>📜 D3: The default folder test

**Chosen:** `folder if folder is not None else DEFAULT_FOLDER` · **Where:** [`folder.py:104`](../../../src/hscaffold/modules/specs/folders/folder.py#L104) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `is not None` | `''` reaches `_normalised_folder` and is refused, as the test requires; `None` behaves the same | Differs from the brief's interface text |
| `folder or DEFAULT_FOLDER` | Matches the brief | `''` would silently become `docs/specs`, so an empty `--folder` would not be refused |

**Trade-off:** a deviation from the brief for a refusal the tests require.

**Revisit when:** the brief and tests are changed together.

## <a id="d4"></a>📜 D4: Structure of `init`

**Chosen:** private helpers `_normalised_folder`, `_replaced`, `_confirmed`, and `match` on `ConfirmAnswer` · **Where:** [`folder.py:113-210`](../../../src/hscaffold/modules/specs/folders/folder.py#L113-L210), match at [`folder.py:335-340`](../../../src/hscaffold/modules/specs/folders/folder.py#L335-L340) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers and `match` | [`AGENT.md`](../../../AGENT.md) says to branch on enums with `match`/`case` ("Data and enums"); each helper is short and testable | `_confirmed` needs a log line to satisfy the `silent-function` rule |
| One long method | Fewer names | `init` already has many steps |
| `if`/`elif` on the answer | Familiar | Goes against the `match` rule |

**Trade-off:** a few more private methods and one extra log line.

**Revisit when:** a fourth answer kind is added to `ConfirmAnswer`.

## <a id="d5"></a>📜 D5: How `SpecCommand` registers

**Chosen:** a plain class with `add_to(app)` · **Where:** [`src/hscaffold/commands/specs/spec.py:42`](../../../src/hscaffold/commands/specs/spec.py#L42) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain class, `add_to` | The group has no callback and no exit handling, only a registration | Its method name differs from `RuleCommand`'s `register` |
| `LifecycleCommand` with `register()` | Same shape as `RuleCommand` | A group with no body of its own has nothing for the base class to do |

**Trade-off:** two names for registering across the command groups.

**Revisit when:** a second group with no callback is added and the names are made one.

## <a id="d6"></a>📜 D6: Type of the `--folder` option

**Chosen:** `Optional[str]`, passed through · **Where:** [`src/hscaffold/commands/specs/spec_init.py:66`](../../../src/hscaffold/commands/specs/spec_init.py#L66) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `Optional[str]` | `SpecFolder` takes a `str` and validates it, so an invalid folder exits with code 2 | The command does no early parse |
| `Optional[Path]` | Typer converts early | Conversion would alter separators and break the exit-2 handling of an invalid folder |

**Trade-off:** validation lives in one place, the flow.

**Revisit when:** `SpecFolder` takes a `Path`.

## <a id="d7"></a>📜 D7: How the command tests run

**Chosen:** call the Typer app under `ErrorReport().guard`, catch `SystemExit`, read output with `capsys` · **Where:** [`tests/commands/specs/test_spec_init.py:47`](../../../tests/commands/specs/test_spec_init.py#L47) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Direct call under `guard` | Mirrors `HscaffoldCommand.main` and sees the `SEException` that `guard` turns into an exit code | Skips `sys.argv` and `LogSetup`; stdin is pytest's capture, so "no question asked" is checked only by `[y/N]` being absent |
| `CliRunner` around `guard` | Familiar | It would swallow the `SEException` before `guard` sees it |
| Ask `SpecFolder.init` to catch `SEException` | Simple tests | A file owned by another task (TKT-19) |
| Console script as a subprocess | Most faithful | Slow, with no gain for what is asserted |

**Trade-off:** a weaker proof that nothing is asked.

**Revisit when:** `SpecFolder.init` is run under a recorded stdin.

## <a id="d8"></a>📜 D8: Test layout of the folder

**Chosen:** `tests/modules/specs/folders/folder/` with `TestFolderScan`, `TestFolderRender`, `TestFolderInit`, building `SpecFolder` inline · **Where:** [`test_folder_init.py`](../../../tests/modules/specs/folders/folder/test_folder_init.py), [`test_folder_render.py`](../../../tests/modules/specs/folders/folder/test_folder_render.py), [`test_folder_scan.py`](../../../tests/modules/specs/folders/folder/test_folder_scan.py) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline construction | Every test and assertion is kept as written | Long constructor calls repeat |
| A construction helper | Less repetition | Changes tests already written first |

The folder named after the source file follows the rule "when a source file needs several test classes" of [`AGENT.md`](../../../AGENT.md).

**Trade-off:** repetition in return for no change to the tests.

**Revisit when:** a fourth test file repeats the same call.

## <a id="d9"></a>📜 D9: Test typing

**Chosen:** an explicit `folder: Optional[str] = None` parameter in `_run` ([`test_folder_init.py:82`](../../../tests/modules/specs/folders/folder/test_folder_init.py#L82)); a typed dict literal for the aliased payload ([`test_spec_template.py:42-45`](../../../tests/models/specs/spec_templates/test_spec_template.py#L42-L45)); a bare `check()` call ([`test_template_section_check.py:46`](../../../tests/modules/specs/templates/sections/test_template_section_check.py#L46)) · **Source:** K15, K01, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ The three typed forms | Pass mypy with no `object` annotation and no `type: ignore`; no test passed another option | A later test needing another option must add a parameter; `check()` is no longer asserted to return `None` |
| `**options: str`, a Union of types or a cast | Generic | Untyped or noisy |
| Changing `_with` to take a dict, `object` kwargs | Simple payload | The signature changes for every call, or `object` is banned |
| `type: ignore` | Keeps `assert … is None` | Hides the error; mypy rejects using a `None` return |

**Trade-off:** a raised exception still fails the passing-case test.

**Revisit when:** `check` returns something.

## <a id="d10"></a>📜 D10: README of the module

**Chosen:** a flowchart of the steps (init, render, merge overrides, check, preview, confirm, backup, write) with numbered prose, and targeted corrections of the stub README · **Where:** [`src/hscaffold/modules/specs/README.md`](../../../src/hscaffold/modules/specs/README.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and targeted edits | Shows the decision points (module off, refusals, confirmation); the stub already had the required shape, so only the three misstatements were fixed | Shows the call order less precisely |
| Sequence diagram | Exact call order | Hides the refusals |
| Class diagram | Shows collaborators | Shows no run order |
| Full rewrite | Uniform text | A larger diff for the reviewer |

**Trade-off:** a flowchart suits readers who need the refusals most.

**Revisit when:** the flow gains an asynchronous step.

## <a id="d11"></a>📜 D11: Command options and the spec group in the READMEs

**Chosen:** Usage gives `hscaffold spec init [--folder <path>] [--yes]` and exit codes 0, 1 and 2, as the code has them; the spec group is item 13 of How it works in [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md), and the status callout names T3.05 · **Source:** K18, K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Document what the code has, in an item of its own | The exit codes of `spec init` stay apart from the three lifecycle commands, because `SpecCommand` is no `LifecycleCommand` | A longer section; the callout needs another edit when phases move |
| Merge into the lifecycle list | Shorter | Mixes two exit-code contracts |
| Document only in Usage | Short | Not found in How it works |

The first K18 draft left the options out so as not to invent flags (TKT-8); the review then found the module README out of date, and the options now come from [`spec_init.py`](../../../src/hscaffold/commands/specs/spec_init.py).

**Trade-off:** the numbering of item 13 is out of order (follow-up in [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** `spec new` (T3.06) joins the group.

## 🧐 Assumptions behind the choices

None.
