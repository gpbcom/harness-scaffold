# 🎫 T9.13: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One plugin for Claude Code and one for Codex, built from the engine's own skills, at the engine's version, installing only after a confirmation and through a package manager the person has ([TICKET.md](TICKET.md), [REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)). The formats and the confirmation are marked Proposed.
- No change for someone who does not use the plugin ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- No public method of `src/` or `packaging/` returns a dictionary; one class per file; five Python files per folder; no `unittest.mock` ([`AGENT.md`](../../../AGENT.md)).
- The workflow files and the parent packaging README were held by T7.05, and the roadmap gives this ticket only the marketplaces folder ([PLAN.md](PLAN.md)).
- The command skill templates of T6.13 are read and never changed ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the engine gets installed | An install skill the person calls | A hook that installs | One more step for the person |
| [📜 D2](#d2) | What to do with an existing install | Stop and change nothing | Offer to replace it | The person upgrades themselves |
| [📜 D3](#d3) | Where tool formats live | A data file | Constants in Python | One more file to read and validate |
| [📜 D4](#d4) | How documents are typed | Five Pydantic models | Plain dictionaries | More files in `src/` |
| [📜 D5](#d5) | How the scripts run | Run by path in the project environment | A package or command of the engine | Loading by path |
| [📜 D6](#d6) | Publication and workflows | Build and check only | Wire the release pipeline | Nothing is published yet |
| [📜 D7](#d7) | Order of the destructive write | Validate, then remove | Remove first | Documents held in memory |
| [📜 D8](#d8) | Refusing shell operators | A character set | A regular expression | Only five characters covered |
| [📜 D9](#d9) | Repeated validators | Each model has its own | A shared base | Repetition |
| [📜 D10](#d10) | Validating the plugin list | Build entries in the validator | Leave items to Pydantic | An explicit validation call |
| [📜 D11](#d11) | Reading front matter in the builder | Patterns | A YAML parser | A dense pattern |
| [📜 D12](#d12) | Front matter in the check | Its own patterns | Reuse the builder's | Two patterns to keep in step |
| [📜 D13](#d13) | A manifest with a missing or bad key | Report it alone | Also validate the model | Other faults show later |
| [📜 D14](#d14) | Wording of a model refusal | Keys or exception name | The full error text | The rejected value is hidden |
| [📜 D15](#d15) | Calling the validator | The resolved path | The bare name | Command differs from the layout |
| [📜 D16](#d16) | Test files import the models | At the top | Loaded by name in a helper | Files did not collect before K08 |
| [📜 D17](#d17) | Expected values in builder tests | Plain data against `model_dump()` | Model against model | One extra assertion |
| [📜 D18](#d18) | Layouts in the check tests | Written in the test | Read the data file or the builder | Layouts repeated |
| [📜 D19](#d19) | What check tests assert | Number of problems | Key words of each sentence | A wrong sentence goes unseen |
| [📜 D20](#d20) | Standing in for the tool's check | An executable script on `PATH` | A shell script | Skipped on Windows |
| [📜 D21](#d21) | How the release build is tested | Real scripts as child processes | Load and call `main()` | Slower |
| [📜 D22](#d22) | Proof that nothing is written in the tree | `git status` before and after | Hashing the tree | Ignored files unseen |
| [📜 D23](#d23) | An existing build test | Keep it | Rewrite it | None named |
| [📜 D24](#d24) | Round trip of the manifest | JSON | YAML | Departs from the model test file |
| [📜 D25](#d25) | Manifest keys in tests | As a set | With their order | Order not pinned |
| [📜 D26](#d26) | Type of a test constant | Annotate it | Widen the helper | None of weight |
| [📜 D27](#d27) | Unconfirmed behaviour in the README | Marked Proposed | Stated as settled | None of weight |
| [📜 D28](#d28) | Where the README puts the run contract | Under How it works | Under Usage or omitted | None of weight |

## <a id="d1"></a>📜 D1: How the engine gets installed

**Chosen:** a `hscaffold-install` skill that shows the command and waits for a yes, `uv` first and `pipx` otherwise, nothing when neither is there · **Where:** [`packaging/marketplaces/install.md.template:17-39`](../../../packaging/marketplaces/install.md.template#L17-L39) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ A skill the person calls | Nothing runs on its own; meets the confirmation of REQ-T10-08 in the most conservative way (D47, TKT-8) | The person must call it, and the confirmation is an instruction in text that an agent follows, not a code guard |
| A hook that installs | Would need no call from the person | The plan rules it out: no hook installs anything on its own |

**Trade-off:** a step more for the person, in exchange for no unasked install.

**Revisit when:** the requirement's Proposed confirmation is settled, or a marketplace documents a confirmed install step.

## <a id="d2"></a>📜 D2: What to do with an existing install

**Chosen:** stop whenever `hscaffold --version` answers · **Where:** [`packaging/marketplaces/install.md.template:14-15`](../../../packaging/marketplaces/install.md.template#L14-L15) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop and change nothing | Never makes a second copy or replaces an install from another D17 channel | The plugin's version and the installed one may differ |
| Offer the plugin's version over a different one, after confirmation | Keeps plugin and engine at one version | Could replace an install made by another channel |

**Trade-off:** the person upgrades themselves.

**Revisit when:** a requirement asks the plugin to upgrade an install.

## <a id="d3"></a>📜 D3: Where the formats of the tools live

**Chosen:** a JSON data file read by both scripts, validated as `ToolLayout` · **Where:** [`packaging/marketplaces/tools.json:2-3`](../../../packaging/marketplaces/tools.json#L2-L3) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A data file | [`AGENT.md`](../../../AGENT.md) asks for no hard-coded data; a wrong Proposed format is corrected in one place | It must be validated, and its tool names are not (see the follow-up) |
| Constants in the scripts | No file to load | A format correction means a code change |

**Trade-off:** a layer of validation for a cheap correction.

**Revisit when:** a marketplace needs a part the four layout fields cannot express, such as more manifest keys for Codex.

## <a id="d4"></a>📜 D4: How the documents are typed

**Chosen:** five frozen models in [`src/hscaffold/model/core/packaging/marketplace/`](../../../src/hscaffold/model/core/packaging/marketplace/), with `license` spelt as the marketplaces document it · **Where:** [`src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py:21-43`](../../../src/hscaffold/model/core/packaging/marketplace/manifest/manifest.py#L21-L43) · **Source:** plan, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Pydantic models | Meets `public-raw-dict`; follows the release models of T7.05; unknown keys are refused | Many small files, and scripts must run in the project environment |
| Dictionaries, dataclasses or named tuples | Lighter, and no dependency on `hscaffold` | A public method may not return a dictionary, and models are Pydantic (D37) |

**Trade-off:** more code for two small documents, as the convention requires.

**Revisit when:** not expected while the rule stands.

## <a id="d5"></a>📜 D5: How the scripts run

**Chosen:** two scripts run by path with `uv run --locked --no-dev python`, never a package; the check loads the builder by path · **Where:** [`packaging/marketplaces/check.py:287`](../../../packaging/marketplaces/check.py#L287) and [`packaging/marketplaces/check.py:307`](../../../packaging/marketplaces/check.py#L307) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Scripts run by path | The shape of the T7.05 release script; the check reads the version, tools and layouts the builder reads | Loading a module by path is indirect, and `checks.py` did not lint the two scripts |
| A command of the engine or a package | Normal imports | These are release tooling, and the engine's commands live in `command/` |

**Trade-off:** indirection in exchange for the existing release pattern.

**Revisit when:** the release pipeline (T9.07) needs one entry point for all channels.

## <a id="d6"></a>📜 D6: Publication and workflows

**Chosen:** build and check only, with no workflow changed · **Where:** [`packaging/marketplaces/README.md:18-23`](../../../packaging/marketplaces/README.md#L18-L23) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave publication to T9.07 and checksums to T9.06 | Matches the roadmap's scope; the workflow files were held by T7.05 | REQ-T10-08 asks the release pipeline to publish, and no specification names the ticket that wires it |
| Add the build and publication to the release workflow | Would cover the whole requirement | Outside this ticket's folder, and on a file another ticket held |

**Trade-off:** the requirement is only partly delivered until the pipeline ticket.

**Revisit when:** T9.07 is planned.

## <a id="d7"></a>📜 D7: Order of the destructive write

**Chosen:** read and validate every input before removing the earlier build · **Where:** [`packaging/marketplaces/plugin.py:275-283`](../../../packaging/marketplaces/plugin.py#L275-L283) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate, then remove | A bad input leaves the last good build in place | The files are held in memory, which is small here |
| Remove the tool's folder first, then generate | Simpler flow | A bad input would leave no build or half of one |

**Trade-off:** a little memory for a safe failure.

**Revisit when:** a plugin grows too large to hold in memory.

## <a id="d8"></a>📜 D8: How shell operators are refused

**Chosen:** a `frozenset` of five characters · **Where:** [`src/hscaffold/model/core/packaging/marketplace/layout/layout.py:30`](../../../src/hscaffold/model/core/packaging/marketplace/layout/layout.py#L30) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ A character set | Simple to read; the command also runs with no shell | Covers only the five characters the brief lists, not newlines or `$` |
| A regular expression | Could cover more cases | Harder to read |

**Trade-off:** a narrow refusal, acceptable because the data file is trusted and no shell is used.

**Revisit when:** the validator could come from anything but the repository's own file.

## <a id="d9"></a>📜 D9: Repeated validators

**Chosen:** each model declares its own `KEBAB_CASE` and validators · **Where:** [`src/hscaffold/model/core/packaging/marketplace/skill/skill.py:27`](../../../src/hscaffold/model/core/packaging/marketplace/skill/skill.py#L27) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Per model | The same shape as other packaging models; touches only the task's files | Repeated in four models, against the rule that similar logic is written once (D36) |
| A shared base or helper in `model/core` | One place for the rule | Needs a file outside the task's list |

**Trade-off:** repetition now, with a follow-up to remove it.

**Revisit when:** a shared place in `model/core` is free to change.

## <a id="d10"></a>📜 D10: Validating the catalogue's plugins

**Chosen:** check each item is a mapping or an entry, then build the entries · **Where:** [`src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py:95-96`](../../../src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py#L95-L96) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate items in the field validator | A non-mapping item raises the field's own exception | An explicit `model_validate` call |
| Check only for a non-empty list and let Pydantic validate items | Less code | A non-mapping item raises `pydantic.ValidationError` instead |

**Trade-off:** a few lines for consistent exceptions.

**Revisit when:** the model's error contract changes.

## <a id="d11"></a>📜 D11: Reading front matter in the builder

**Chosen:** one pattern whose lookaheads require a name and a description and capture the name · **Where:** [`packaging/marketplaces/plugin.py:74-80`](../../../packaging/marketplaces/plugin.py#L74-L80) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One pattern | One constant, no YAML dependency in the script | Dense to read |
| Match the block, then search lines with two more patterns | Easier to read | Three constants |
| Parse the front matter with `yaml` | A real parser | A YAML dependency in the script |

**Trade-off:** readability for compactness.

**Revisit when:** front matter needs more than these two keys.

## <a id="d12"></a>📜 D12: Front matter in the check

**Chosen:** the check has patterns of its own · **Where:** [`packaging/marketplaces/check.py:52-54`](../../../packaging/marketplaces/check.py#L52-L54) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Its own patterns | Independent of the builder it judges; can report a missing name or description | A second pattern to keep in step |
| Reuse the builder's pattern | One definition | A fault in it would pass both build and check |

**Trade-off:** duplication for an independent judge.

**Revisit when:** the two patterns are found to disagree.

## <a id="d13"></a>📜 D13: A manifest with a missing key or bad name

**Chosen:** report it alone, without also validating the model · **Where:** [`packaging/marketplaces/check.py:140`](../../../packaging/marketplaces/check.py#L140) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Report alone | One fault gives one problem | Other model faults show only once the first is fixed |
| Always validate and report both | All faults at once | One fault reported twice |

**Trade-off:** a second run for some faults.

**Revisit when:** plugins carry enough faults for repeated runs to cost time.

## <a id="d14"></a>📜 D14: Wording of a model refusal

**Chosen:** the refused keys or the exception class name · **Where:** [`packaging/marketplaces/check.py:104`](../../../packaging/marketplaces/check.py#L104) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Short reason | One line and one sentence per problem | The rejected value is not shown |
| Put `str(error)` in the problem | More detail | Several lines per problem |

**Trade-off:** less detail for readable output.

**Revisit when:** a refusal cannot be diagnosed from its keys.

## <a id="d15"></a>📜 D15: Calling the validator

**Chosen:** run the path that `shutil.which` resolved · **Where:** [`packaging/marketplaces/check.py:255-261`](../../../packaging/marketplaces/check.py#L255-L261) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolved path | Also runs a `.cmd` shim on Windows without a shell | The command line differs from the layout's by the full path |
| Pass the bare program name | Matches the layout exactly | Would not run such a shim |

**Trade-off:** a slightly different command for portability (NFR-PLAT-01 asks for the same behaviour on every system).

**Revisit when:** a tool's check needs to be invoked by its bare name.

## <a id="d16"></a>📜 D16: How test files import the models

**Chosen:** at the top, so collection failed until the models existed · **Where:** [`tests/packaging/marketplace/test_plugin.py:12-21`](../../../tests/packaging/marketplace/test_plugin.py#L12-L21) and [`tests/packaging/marketplace/test_check.py:16`](../../../tests/packaging/marketplace/test_check.py#L16) · **Source:** K01, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Top imports | Follows `import-placement` and hides nothing from its scanner | The files did not collect before K08 |
| Load with `importlib` or import inside a helper | Every test collects at once | Breaks or hides from the import rule |

**Trade-off:** a red collection during wave 1.

**Revisit when:** not needed, the models now exist.

## <a id="d17"></a>📜 D17: Expected values in the builder tests

**Chosen:** compare `model_dump()` with plain data, plus an `isinstance` check · **Where:** [`tests/packaging/marketplace/test_plugin.py:290`](../../../tests/packaging/marketplace/test_plugin.py#L290) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain data | Pins the exact JSON keys the marketplaces document | One extra assertion |
| Compare with a model built in the test | Shorter | A renamed key would pass in both |

**Trade-off:** an extra line for pinned keys.

**Revisit when:** the formats are no longer Proposed and change often.

## <a id="d18"></a>📜 D18: Layouts in the check tests

**Chosen:** build each `ToolLayout` from entries written in the test · **Where:** [`tests/packaging/marketplace/test_check.py:78-80`](../../../tests/packaging/marketplace/test_check.py#L78-L80) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Written in the test | Depends on neither the builder nor the data file | The layouts are repeated |
| Call the builder's `layout()` | No repetition | A builder fault would leak into the check tests |
| Read the data file | No repetition | The test follows the file it should judge |

**Trade-off:** repetition for independence.

**Revisit when:** tools are added often.

## <a id="d19"></a>📜 D19: What the check tests assert

**Chosen:** the number of problems per fault · **Where:** [`tests/packaging/marketplace/test_check.py:236`](../../../tests/packaging/marketplace/test_check.py#L236) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Count | Wording stays free for the implementer | One wrong sentence for a fault would not be caught |
| Match key words in each sentence | Catches a wrong sentence | Ties tests to wording |

**Trade-off:** weaker assertions for free wording.

**Revisit when:** something parses the sentences.

## <a id="d20"></a>📜 D20: Standing in for the tool's own check

**Chosen:** an executable Python script named `claude`, first on `PATH` · **Where:** [`tests/packaging/marketplace/test_check.py:85-103`](../../../tests/packaging/marketplace/test_check.py#L85-L103) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Python script | Runs a real process and records its arguments | Skipped on Windows |
| `unittest.mock` on `subprocess` | Portable | Not allowed by [`AGENT.md`](../../../AGENT.md) |
| A shell script | Real process | Named by K02 as the other form; no advantage was stated |

**Trade-off:** no Windows coverage of the own check.

**Revisit when:** CI runs these tests on Windows.

## <a id="d21"></a>📜 D21: How the release build is tested

**Chosen:** run each script as a child process from the repository root, with `HSCAFFOLD_*` cleared but for the output folder · **Where:** [`tests/packaging/marketplace/test_build.py:26-39`](../../../tests/packaging/marketplace/test_build.py#L26-L39) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Child processes | Exercises the release's real entry points and inputs | Slower, and the build repeats in each test |
| Load the scripts and call `main()` | Faster | Does not exercise the entry points |

**Trade-off:** test time for realism.

**Revisit when:** the build becomes slow enough to matter.

## <a id="d22"></a>📜 D22: Proof that nothing is written in the repository

**Chosen:** `git status --porcelain --untracked-files=all` before and after · **Where:** [`tests/packaging/marketplace/test_build.py:69`](../../../tests/packaging/marketplace/test_build.py#L69) and [`tests/packaging/marketplace/test_build.py:154`](../../../tests/packaging/marketplace/test_build.py#L154) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `git status` | Cheap, lists each new file | Ignored folders such as `build/` are not seen |
| Hash the whole tree before and after | Sees every file | Costly |

**Trade-off:** ignored files go unchecked.

**Revisit when:** a script could write into an ignored folder by mistake.

## <a id="d23"></a>📜 D23: An existing build test

**Chosen:** keep it unchanged, as it matched the brief · **Where:** [`tests/packaging/marketplace/test_build.py:15`](../../../tests/packaging/marketplace/test_build.py#L15) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep | No churn | None named |
| Rewrite from the brief | A fresh file | Churn with no change in coverage |

**Trade-off:** none named.

**Revisit when:** the brief and the tests diverge.

## <a id="d24"></a>📜 D24: Round trip of the manifest

**Chosen:** through JSON · **Where:** [`tests/model/core/packaging/marketplace/manifest/test_manifest.py:86-91`](../../../tests/model/core/packaging/marketplace/manifest/test_manifest.py#L86-L91) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ JSON | The format the marketplaces document and the scripts write | Departs slightly from the model test used as example |
| YAML, as in the `ChannelState` test | Same as that example | Not the format written here |

**Trade-off:** consistency with the output over consistency with the example.

**Revisit when:** not expected.

## <a id="d25"></a>📜 D25: Manifest keys in the model tests

**Chosen:** assert the keys as a set, values through dictionary equality elsewhere · **Where:** [`tests/model/core/packaging/marketplace/manifest/test_manifest.py:52`](../../../tests/model/core/packaging/marketplace/manifest/test_manifest.py#L52) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ A set | The brief pins the keys, not their order; files are written with sorted keys | Order not pinned |
| Also assert the order | Stricter | Pins something nothing needs |

**Trade-off:** none of weight.

**Revisit when:** a marketplace requires a key order.

## <a id="d26"></a>📜 D26: Type of the `MANIFEST` test constant

**Chosen:** annotate it as `Dict[str, JsonValue]` · **Where:** [`tests/packaging/marketplace/test_plugin.py:40`](../../../tests/packaging/marketplace/test_plugin.py#L40) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate the constant | One line fixes both call sites and matches the other JSON helpers | None of weight |
| Widen the helper to `Mapping[str, JsonValue]` | Also works | Leaves the constant typed more narrowly than the data it stands for |
| Cast or copy at the two call sites | Local | Two changes instead of one |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## <a id="d27"></a>📜 D27: Unconfirmed behaviour in the README

**Chosen:** describe the confirmation and the absence of `uv` and `pipx` as Proposed · **Where:** [`packaging/marketplaces/README.md:66-68`](../../../packaging/marketplaces/README.md#L66-L68) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Mark as Proposed | Matches the markers of REQ-T10-08 | None of weight |
| State as settled | Simpler prose | A reader would take it as confirmed (TKT-8) |

**Trade-off:** none of weight.

**Revisit when:** the requirement drops its Proposed markers.

## <a id="d28"></a>📜 D28: Where the README documents the run contract

**Chosen:** exit codes and environment variables under How it works · **Where:** [`packaging/marketplaces/README.md:108-120`](../../../packaging/marketplaces/README.md#L108-L120) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Under How it works | Beside the mechanism; Usage stays short | A user looking in Usage does not see it |
| Under Usage | Found by users | A longer Usage section |
| Omit | Shorter page | The run contract would be undocumented |

**Trade-off:** none of weight.

**Revisit when:** the release pipeline documents these scripts.

## 🧐 Assumptions behind the choices

- The marketplace formats are Proposed and held only in the data file: supports [D3](#d3).
- The confirmation before the install is the most conservative reading (D47, TKT-8); `uv` is preferred over `pipx`, and nothing is installed with neither: supports [D1](#d1).
- An installed engine of any version is reported and left unchanged: supports [D2](#d2).
- Publishing and checksums are left to T9.07 and T9.06: supports [D6](#d6).
- A backslash is not treated as a separator and the layouts file is trusted data: supports [D8](#d8).
- A plugin with no format problem but a failing own check prints "passed (own check: failed)" and returns 1; the own check runs only for a plugin without problems: supports [D13](#d13) and [D15](#d15).
- Each fault counts as exactly one problem and the wording is not pinned: supports [D19](#d19).
- The test files import the models at the top and could not collect before K08: supports [D16](#d16).
