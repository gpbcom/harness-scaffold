# 🎫 T9.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One chapter for each of F1 to F11 with commands and what they print, each command run on a sample project with volatile parts masked, every command and option present, plain form shown, no token (acceptance criteria 1 to 7 of [TICKET.md](TICKET.md)).
- Each page is in the site navigation, held in [`mkdocs.yml:39-52`](../../../mkdocs.yml#L39-L52), which another ticket held ([TICKET.md](TICKET.md), criterion 8, and [PLAN.md](PLAN.md)).
- No invented facts (TKT-8), with [Q1](../../specs/07-questions/q1-minimum-python-version.md) and [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) open.
- The documentation must stay true (NFR-MAINT-08 of [maintainability](../../specs/05-non-functional/maintainability.md)), and the test runs on three systems ([platforms](../../specs/05-non-functional/platforms.md)).
- One class per file and per entity, no scanner exemption ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a chapter shows what a command prints | real masked output from the sandbox in `console` blocks | Keep the `--help` transcripts and describe the output in prose | A full install, a findings list or a generation is not shown, because the sample cannot produce them offline. |
| [📜 D2](#d2) | Where `--help` stays | only for commands that need an AI coding tool, a Git host, an account or a terminal | Show their refusal on the sample, as `ticket open` does | The success output of planning, running, claiming, rule packs and the interview is missing from the manual. |
| [📜 D3](#d3) | The sample project has a configuration file | a literal text in the `HARNESS` class variable, written by `create()` | Build it with `HarnessConfigFile.write_keys()` | A second place to update when the schema changes, caught by a failing test. |
| [📜 D4](#d4) | Log records in the output | one pattern that matches the whole prefix of the project's log format and keeps level and message | Cut everything up to the last " - " | A page shows `ERROR <message>`, which is not byte for byte what a terminal prints (a follow-up asks to say so). |
| [📜 D5](#d5) | Which blocks are run and what a shell block may hold | run only `console` blocks, and fail on an `hscaffold` line in a `shell` or `powershell` block | Run every `shell` block too | Install commands are checked only through `hscaffold --version`. |
| [📜 D6](#d6) | One fence parser | `_blocks` takes the languages to collect and serves both transcripts and `shell_commands()` | Move the old shell reader's own fence loop into `shell_commands()` as it was | A small change of signature for less code. |
| [📜 D7](#d7) | What the run compares | standard output then standard error, not the exit code | Also compare the exit code | A wrong exit code in the prose would go unnoticed. |
| [📜 D8](#d8) | The sample project and its isolation | a Python sample with only Git on the `PATH`, a closed proxy, the null keyring, a stand-in token and a fixed Git identity and date | Run in the caller's environment | The isolation is a list of dropped variables, not a clean environment. |
| [📜 D9](#d9) | Describing that environment in the READMEs | list what is dropped, kept and set | Keep "the caller's environment is kept except a list" | Length for accuracy. |
| [📜 D10](#d10) | Documenting the shell-block rule | through `ManualTranscript.shell_commands()` and the `TestManualRun` check it feeds | Keep a `ManualShell` class | The README names code. |
| [📜 D11](#d11) | Where the tests live and no new page | tests under `tests/layout/documentation/manual/`, and the thirteen existing pages only | Put them beside the end-to-end tests | Long chapters, such as F4 and F7. |
| [📜 D12](#d12) | Coverage of options | an option counts only on a page that names its command | Count an option anywhere in the manual | Weaker than per section, which would need a fixed page shape. |
| [📜 D13](#d13) | How the rich form is shown | plain transcripts and a `> **In a terminal:**` line that describes the rich form | Show the coloured output | The descriptions can drift from the real terminal form. |
| [📜 D14](#d14) | `adopt` in F2 | real transcripts of `adopt --scan-only` and `adopt --dry-run`, with the option names in prose | Keep `adopt --help` | No findings list in the manual. |
| [📜 D15](#d15) | `adopt --from` in F2 | named in prose only, with no console block | Run it in the sandbox and show its error | The import is described, not shown. |
| [📜 D16](#d16) | `spec generate` in F4 | the real run that stops on the missing interview record, with prose saying generation needs an AI tool | Keep `--help` with one sentence | Only the refusal is visible. |
| [📜 D17](#d17) | The first page `spec new` creates | a decision (`spec new d`), with the owner error described in prose | Create an owner folder in the sample for a use case with `--owner F4` | A simpler example than a use case. |
| [📜 D18](#d18) | `retro gate` in F4 | `--base HEAD` on a Python file | Show the default base error | The default base stays in prose. |
| [📜 D19](#d19) | Non-breaking spaces in F4 links | plain spaces in the three chapter link texts | Keep the non-breaking spaces | A wrapped link would not be read. |
| [📜 D20](#d20) | `ticket open` in F5 | a transcript of its real refusal on the sample, which has no roadmap | Keep only the `--help` transcript | Only the refusal is shown. |
| [📜 D21](#d21) | `whoami` and `claim` in F9 | `--help` transcripts, with prose saying they need the team section and a verified account | Show the sample's "no team section" error | A reader does not see the error. |
| [📜 D22](#d22) | A long paragraph in F9 | rewrapped to 120 characters | Leave the long lines | None. |
| [📜 D23](#d23) | The rule commands in F7 | `rule new`, `enforce`, `check` and `budget` run in sequence on one rule, `RULE-1` | Show only the help of `check` and `budget` | A reader must follow the order. |
| [📜 D24](#d24) | The status line help in F7 | dropped, keeping its one-line real output | Keep the help as a second transcript | None. |
| [📜 D25](#d25) | The `spec gui check` prose in F10 | the real text output, "nothing to check" with exit 0, instead of the word "off" | Keep the wording that the check reports it is off | None. |
| [📜 D26](#d26) | The sample sentence in F11 | say that the sample declares no AI tool and has no record, so `--report` shows the missing record | Keep "the sample has no configuration file" | None. |

## <a id="d1"></a>📜 D1: How a chapter shows what a command prints

**Chosen:** real masked output from the sandbox in `console` blocks · **Where:** [`docs/manual/f04-specifications.md:35-36`](../../../docs/manual/f04-specifications.md#L35-L36), [`docs/manual/f07-rules-and-enforcement.md:96-107`](../../../docs/manual/f07-rules-and-enforcement.md#L96-L107) · **Source:** K14, K15, K16 and K19; review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Real masked output from the sandbox in `console` blocks | The manual test checks each block on every run; meets AC1 and AC3, which round 1 found unmet with help-only pages | Longer chapters (the `spec init` output is about 40 lines); shows sample-project results, such as nothing to upgrade or already adopted |
| Keep the `--help` transcripts and describe the output in prose | They pass the run test and need no sandbox configuration | Rejected by the review: offline commands never showed what they print |
| Hand-write plausible output | Could show a full install or a scan with findings | Unverified, so it would state what the program may not do (TKT-8) |
| Show only the commands that succeed | Shorter pages | Refusals are real behaviour a reader meets |

**Trade-off:** A full install, a findings list or a generation is not shown, because the sample cannot produce them offline.

**Revisit when:** a sample can produce those results offline, for example a second sample with no configuration for `adopt`.

## <a id="d2"></a>📜 D2: Where `--help` stays

**Chosen:** only for commands that need an AI coding tool, a Git host, an account or a terminal · **Where:** [`docs/manual/f05-tickets.md:5-12`](../../../docs/manual/f05-tickets.md#L5-L12), [`docs/manual/f07-rules-and-enforcement.md:131-151`](../../../docs/manual/f07-rules-and-enforcement.md#L131-L151) · **Source:** K17, K18 and K19, following rule 2 of the K14 to K19 briefs

| Option | For | Against |
| --- | --- | --- |
| ✅ Only for commands that need an AI coding tool, a Git host, an account or a terminal | Help runs offline, so the block is still checked; no success output is guessed | The reader does not see what those commands print |
| Show their refusal on the sample, as `ticket open` does | Real output | Shows a refusal rather than what the command does, for these commands |
| Write them as inline code only | No help text to keep up to date | The options would be seen only in prose |
| Drop every `--help` | One kind of block | Some commands would have no checked block at all |

**Trade-off:** The success output of planning, running, claiming, rule packs and the interview is missing from the manual.

**Revisit when:** the sandbox can give a stand-in AI tool or host.

## <a id="d3"></a>📜 D3: The sample project has a configuration file

**Chosen:** a literal text in the `HARNESS` class variable, written by `create()` · **Where:** [`tests/layout/documentation/manual/sandbox/sandbox.py:55-61`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L55-L61) · **Source:** K13, after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ A literal text in the `HARNESS` class variable, written by `create()` | Exact, readable bytes that do not depend on the code being documented; lets offline commands run for real | A schema change must be copied here (the sandbox test loads the file and would fail) |
| Build it with `HarnessConfigFile.write_keys()` | Follows the schema by itself | The sample would depend on the code under documentation |
| No configuration, as first built | Nothing to maintain | Offline commands stopped on the missing file, which left the chapters with help only |

**Trade-off:** A second place to update when the schema changes, caught by a failing test.

**Revisit when:** the configuration schema changes often enough for the copy to cost more than it protects.

## <a id="d4"></a>📜 D4: Log records in the output

**Chosen:** one pattern that matches the whole prefix of the project's log format and keeps level and message · **Where:** [`tests/layout/documentation/manual/mask/mask.py:32-36`](../../../tests/layout/documentation/manual/mask/mask.py#L32-L36) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One pattern that matches the whole prefix of the project's log format and keeps level and message | A message holding " - " and ordinary lines are kept; process ids, threads, file and line and times never reach a page | A change of the format in [`src/hscaffold/conf/logger.yaml:11`](../../../src/hscaffold/conf/logger.yaml#L11) needs the pattern changed too (the manual runs then fail) |
| Cut everything up to the last " - " | Shorter pattern, independent of the format | Would cut a message that holds " - " |
| Match only the timestamp and level, then drop up to the function name loosely | Tolerates small format changes | Looser, so it can eat part of a line |

**Trade-off:** A page shows `ERROR <message>`, which is not byte for byte what a terminal prints (a follow-up asks to say so).

**Revisit when:** the log format changes.

## <a id="d5"></a>📜 D5: Which blocks are run and what a shell block may hold

**Chosen:** run only `console` blocks, and fail on an `hscaffold` line in a `shell` or `powershell` block · **Where:** [`tests/layout/documentation/manual/transcript/transcript.py:96`](../../../tests/layout/documentation/manual/transcript/transcript.py#L96), [`tests/layout/documentation/manual/run/test_run.py:21`](../../../tests/layout/documentation/manual/run/test_run.py#L21) · **Source:** plan (K02) and K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Run only `console` blocks, and fail on an `hscaffold` line in a `shell` or `powershell` block | Install commands stay copyable and are never run on the machine; a command cannot hide from the test in a shell block | `bash` or `sh` fences and `hscaffold.exe` are not reported (follow-up) |
| Run every `shell` block too | Nothing escapes the run | Install commands would change the machine |
| Leave shell blocks unchecked | Simpler reader | Round 1 found 9 commands in `shell` blocks that nothing ran |

**Trade-off:** Install commands are checked only through `hscaffold --version`.

**Revisit when:** the follow-up on other fence languages is taken up.

## <a id="d6"></a>📜 D6: One fence parser

**Chosen:** `_blocks` takes the languages to collect and serves both transcripts and `shell_commands()` · **Where:** [`tests/layout/documentation/manual/transcript/transcript.py:41`](../../../tests/layout/documentation/manual/transcript/transcript.py#L41) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `_blocks` takes the languages to collect and serves both transcripts and `shell_commands()` | One parser; fixes the `one-class-per-entity` convention failure without an exemption | A private signature changed |
| Move the old shell reader's own fence loop into `shell_commands()` as it was | No change to `_blocks` | Two parsers to keep in step |

**Trade-off:** A small change of signature for less code.

**Revisit when:** the two readers need different fence rules.

## <a id="d7"></a>📜 D7: What the run compares

**Chosen:** standard output then standard error, not the exit code · **Where:** [`tests/layout/documentation/manual/sandbox/outcome.py:18-25`](../../../tests/layout/documentation/manual/sandbox/outcome.py#L18-L25), [`tests/layout/documentation/manual/run/test_run.py:25`](../../../tests/layout/documentation/manual/run/test_run.py#L25) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Standard output then standard error, not the exit code | The page shows what a person reads | Exit codes stated in prose are not checked |
| Also compare the exit code | Would check the exit codes the prose states | The transcript format has no place for one |

**Trade-off:** A wrong exit code in the prose would go unnoticed.

**Revisit when:** exit codes become part of the manual's promise.

## <a id="d8"></a>📜 D8: The sample project and its isolation

**Chosen:** a Python sample with only Git on the `PATH`, a closed proxy, the null keyring, a stand-in token and a fixed Git identity and date · **Where:** [`tests/layout/documentation/manual/sandbox/sandbox.py:136-164`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L136-L164) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A Python sample with only Git on the `PATH`, a closed proxy, the null keyring, a stand-in token and a fixed Git identity and date | No real token, AI agent or network call in a run; the same result on each machine | Skips where an AI tool sits beside Git |
| Run in the caller's environment | No code to write | Output would differ by machine, and a real token or agent could be used |
| Start from an empty environment | Stronger isolation | Not chosen: why the caller's other variables are kept is not recorded, an open point |

**Trade-off:** The isolation is a list of dropped variables, not a clean environment.

**Revisit when:** a caller variable is found that changes output or reaches the network.

## <a id="d9"></a>📜 D9: Describing that environment in the READMEs

**Chosen:** list what is dropped, kept and set · **Where:** [`docs/manual/README.md:85-92`](../../../docs/manual/README.md#L85-L92) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ List what is dropped, kept and set | Matches `ManualSandbox.environment()` and does not overstate the isolation | A longer paragraph; it still omits the keyring backend and the date variables (follow-up) |
| Keep "the caller's environment is kept except a list" | Shorter | Says less than the code does |
| Name only the dropped variables | Short | Silent on what the sandbox sets |

**Trade-off:** Length for accuracy.

**Revisit when:** the environment code changes.

## <a id="d10"></a>📜 D10: Documenting the shell-block rule

**Chosen:** through `ManualTranscript.shell_commands()` and the `TestManualRun` check it feeds · **Where:** [`tests/layout/README.md:136-140`](../../../tests/layout/README.md#L136-L140) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Through `ManualTranscript.shell_commands()` and the `TestManualRun` check it feeds | A reader can find the method that enforces the rule | The text must follow a rename |
| Keep a `ManualShell` class | A name of its own for the rule | The class no longer exists, per the one-class-per-entity rule |
| Name only the test | Shorter | Does not say what decides |

**Trade-off:** The README names code.

**Revisit when:** the method moves.

## <a id="d11"></a>📜 D11: Where the tests live and no new page

**Chosen:** tests under `tests/layout/documentation/manual/`, and the thirteen existing pages only · **Where:** [`tests/layout/documentation/manual/run/test_run.py:17`](../../../tests/layout/documentation/manual/run/test_run.py#L17), [`mkdocs.yml:39-52`](../../../mkdocs.yml#L39-L52) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Tests under `tests/layout/documentation/manual/`, and the thirteen existing pages only | Beside the site tests; the navigation and [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py), held by T5.27, stay unchanged | The navigation is checked by a new test rather than by the site test alone |
| Put them beside the end-to-end tests | Near the sample they are modelled on | Their README was held by T5.27 |
| Add pages to the manual | More room per topic | Would need the navigation and the site test, held by another ticket |

**Trade-off:** Long chapters, such as F4 and F7.

**Revisit when:** a chapter grows too long to read.

## <a id="d12"></a>📜 D12: Coverage of options

**Chosen:** an option counts only on a page that names its command · **Where:** [`tests/layout/documentation/manual/help/test_coverage.py:36-44`](../../../tests/layout/documentation/manual/help/test_coverage.py#L36-L44) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ An option counts only on a page that names its command | A shared option name such as `--folder` cannot cover another command by accident | It is checked per page, not per section |
| Count an option anywhere in the manual | Simpler | Almost every common option would pass for every command |

**Trade-off:** Weaker than per section, which would need a fixed page shape.

**Revisit when:** an option is documented on the right page but for the wrong command.

## <a id="d13"></a>📜 D13: How the rich form is shown

**Chosen:** plain transcripts and a `> **In a terminal:**` line that describes the rich form · **Where:** [`tests/layout/documentation/manual/test_chapter.py:95-99`](../../../tests/layout/documentation/manual/test_chapter.py#L95-L99), [`docs/manual/f07-rules-and-enforcement.md:86`](../../../docs/manual/f07-rules-and-enforcement.md#L86) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain transcripts and a `> **In a terminal:**` line that describes the rich form | The transcripts are what a run with no terminal and `NO_COLOR` prints (REQ-T09-03), so they can be run | The rich form is described and not checked on a terminal |
| Show the coloured output | Looks like the terminal | Escape characters in Markdown, which AC5 and the test refuse |

**Trade-off:** The descriptions can drift from the real terminal form.

**Revisit when:** a test can run the program on a terminal.

## <a id="d14"></a>📜 D14: `adopt` in F2

**Chosen:** real transcripts of `adopt --scan-only` and `adopt --dry-run`, with the option names in prose · **Where:** [`docs/manual/f02-project-adoption.md:23-38`](../../../docs/manual/f02-project-adoption.md#L23-L38) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Real transcripts of `adopt --scan-only` and `adopt --dry-run`, with the option names in prose | Checked output of the two commands | Only the "already adopted" message is shown, so the findings list of the specification is not |
| Keep `adopt --help` | It passes | Shows nothing the command does |
| Show a simulated scan of an unmanaged project | Shows the findings | States what the sandbox does not show |

**Trade-off:** No findings list in the manual.

**Revisit when:** a second sample with no configuration exists (follow-up).

## <a id="d15"></a>📜 D15: `adopt --from` in F2

**Chosen:** named in prose only, with no console block · **Where:** [`docs/manual/f02-project-adoption.md:34-35`](../../../docs/manual/f02-project-adoption.md#L34-L35) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Named in prose only, with no console block | The page keeps to commands that run offline on the sample | The reader does not see the import's output |
| Run it in the sandbox and show its error | A checked block | Shows only a refusal, since the sample holds no BMAD or OpenSpec project |

**Trade-off:** The import is described, not shown.

**Revisit when:** the sample holds a BMAD or OpenSpec project.

## <a id="d16"></a>📜 D16: `spec generate` in F4

**Chosen:** the real run that stops on the missing interview record, with prose saying generation needs an AI tool · **Where:** [`docs/manual/f04-specifications.md:167-180`](../../../docs/manual/f04-specifications.md#L167-L180) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ The real run that stops on the missing interview record, with prose saying generation needs an AI tool | The reader sees a real run | The full generation is not shown |
| Keep `--help` with one sentence | Shows the options | Shows nothing of the run |
| Omit the command | Shorter page | The help coverage test requires it |

**Trade-off:** Only the refusal is visible.

**Revisit when:** the sandbox can stand in for an AI tool.

## <a id="d17"></a>📜 D17: The first page `spec new` creates

**Chosen:** a decision (`spec new d`), with the owner error described in prose · **Where:** [`docs/manual/f04-specifications.md:91-97`](../../../docs/manual/f04-specifications.md#L91-L97) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ A decision (`spec new d`), with the owner error described in prose | The sample stays as the sandbox defines it, and a real creation is shown | The owner error is not shown |
| Create an owner folder in the sample for a use case with `--owner F4` | Shows the usual case of an owned page | Changes the sandbox for one page |
| Show the owner error as a transcript | Checked error text | One more block for a failure path |

**Trade-off:** A simpler example than a use case.

**Revisit when:** the sample holds specification folders.

## <a id="d18"></a>📜 D18: `retro gate` in F4

**Chosen:** `--base HEAD` on a Python file · **Where:** [`docs/manual/f04-specifications.md:262-268`](../../../docs/manual/f04-specifications.md#L262-L268) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `--base HEAD` on a Python file | Runs on a sample with no `develop` branch; its `SKIP` output is real and offline | The default base is not shown |
| Show the default base error | Shows the default | An error rather than the gate |
| Run it with no file | Shorter command | Nothing to gate |

**Trade-off:** The default base stays in prose.

**Revisit when:** the sample gains a `develop` branch.

## <a id="d19"></a>📜 D19: Non-breaking spaces in F4 links

**Chosen:** plain spaces in the three chapter link texts · **Where:** [`docs/manual/f04-specifications.md:3-4`](../../../docs/manual/f04-specifications.md#L3-L4) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain spaces in the three chapter link texts | The page tests and the strict site build pass without the workaround | Those links must stay on one line for the line-based link reader |
| Keep the non-breaking spaces | Allowed the links to be wrapped as one word | An invisible character in the source |

**Trade-off:** A wrapped link would not be read.

**Revisit when:** the link reader accepts a link spread over two lines.

## <a id="d20"></a>📜 D20: `ticket open` in F5

**Chosen:** a transcript of its real refusal on the sample, which has no roadmap · **Where:** [`docs/manual/f05-tickets.md:25-32`](../../../docs/manual/f05-tickets.md#L25-L32) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ A transcript of its real refusal on the sample, which has no roadmap | The reader sees what the command prints, and the test checks it | The success output is not shown |
| Keep only the `--help` transcript | Simpler | Shows nothing of the run |
| Add a roadmap to the sample | Would show success | The sample belonged to K13, another task |

**Trade-off:** Only the refusal is shown.

**Revisit when:** the sample gains a roadmap.

## <a id="d21"></a>📜 D21: `whoami` and `claim` in F9

**Chosen:** `--help` transcripts, with prose saying they need the team section and a verified account · **Where:** [`docs/manual/f09-team-collaboration.md:9-11`](../../../docs/manual/f09-team-collaboration.md#L9-L11) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `--help` transcripts, with prose saying they need the team section and a verified account | States why, and the block is checked | The refusal text is not shown |
| Show the sample's "no team section" error | Real output | One more gap stays in the reader's view either way, and it shows only the refusal |

**Trade-off:** A reader does not see the error.

**Revisit when:** the sample gains a team section.

## <a id="d22"></a>📜 D22: A long paragraph in F9

**Chosen:** rewrapped to 120 characters · **Where:** [`docs/manual/f09-team-collaboration.md:140-148`](../../../docs/manual/f09-team-collaboration.md#L140-L148) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrapped to 120 characters | Keeps the chapter's style; no meaning changes | None of substance |
| Leave the long lines | No edit | Breaks the style; a round 1 follow-up |

**Trade-off:** None.

**Revisit when:** never, unless the line limit changes.

## <a id="d23"></a>📜 D23: The rule commands in F7

**Chosen:** `rule new`, `enforce`, `check` and `budget` run in sequence on one rule, `RULE-1` · **Where:** [`docs/manual/f07-rules-and-enforcement.md:50-127`](../../../docs/manual/f07-rules-and-enforcement.md#L50-L127) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ `rule new`, `enforce`, `check` and `budget` run in sequence on one rule, `RULE-1` | The chapter reads as one run and each block is checked in that order | The later blocks depend on the earlier ones |
| Show only the help of `check` and `budget` | Independent blocks | Shows nothing they print |
| Run each in a fresh sample | Independent blocks | No rule would exist for `enforce` or `check`, and the run test uses one sample per page |

**Trade-off:** A reader must follow the order.

**Revisit when:** the blocks need to be moved or reused.

## <a id="d24"></a>📜 D24: The status line help in F7

**Chosen:** dropped, keeping its one-line real output · **Where:** [`docs/manual/f07-rules-and-enforcement.md:293-302`](../../../docs/manual/f07-rules-and-enforcement.md#L293-L302) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Dropped, keeping its one-line real output | The command has no option, so the help adds nothing | None of substance |
| Keep the help as a second transcript | Consistent with other commands | Adds only `--help` itself |

**Trade-off:** None.

**Revisit when:** the command gains an option.

## <a id="d25"></a>📜 D25: The `spec gui check` prose in F10

**Chosen:** the real text output, "nothing to check" with exit 0, instead of the word "off" · **Where:** [`docs/manual/f10-ui-mock-ups-and-screenshots.md:25-26`](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md#L25-L26), [`docs/manual/f10-ui-mock-ups-and-screenshots.md:44-59`](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md#L44-L59) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ The real text output, "nothing to check" with exit 0, instead of the word "off" | The prose matches the output; the JSON form shows the `off` flag | None of substance |
| Keep the wording that the check reports it is off | Shorter | The text output does not say "off" |

**Trade-off:** None.

**Revisit when:** the message changes.

## <a id="d26"></a>📜 D26: The sample sentence in F11

**Chosen:** say that the sample declares no AI tool and has no record, so `--report` shows the missing record · **Where:** [`docs/manual/f11-requirements-interview.md:14-16`](../../../docs/manual/f11-requirements-interview.md#L14-L16) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Say that the sample declares no AI tool and has no record, so `--report` shows the missing record | States what the sandbox really holds | Must follow the sandbox |
| Keep "the sample has no configuration file" | No edit | The sandbox now has one, so it is false |

**Trade-off:** None.

**Revisit when:** the sample changes.

## 🧐 Assumptions behind the choices

- Inline code in the prose is accepted for commands the sandbox cannot run: supports [D2](#d2) and [D15](#d15).
- The sample's configuration invents no value and is the smallest file that loads: supports [D3](#d3).
- The exit codes stated in prose are not compared by the test: supports [D7](#d7).
