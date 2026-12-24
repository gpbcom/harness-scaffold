# 🎫 T7.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No existing file is changed without a backup and a confirmation ([BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), acceptance criteria 1, 3 to 7 of [TICKET.md](TICKET.md)).
- A second run changes no file, and a failed install leaves the backups and names the folder ([reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- Stored paths use forward slashes ([platforms](../../specs/05-non-functional/platforms.md#measure)).
- No credential in a configuration file or a log ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)), and an agent never takes a person's action ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- Written files are listed in the manifest with their hash ([REQ-T07-02](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)).
- Layers, Pydantic models, one class per file and no raw dictionary returned ([`AGENT.md`](../../../AGENT.md)).
- T7.05 held `AdoptState` when the ticket was planned ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How nothing is written before the preview | Render on a draft stage | Write the rule files first | A second rendering area to discard |
| [📜 D2](#d2) | When a report is written | Only when something was written | A report for every run | A refused or dry run leaves no report |
| [📜 D3](#d3) | IDs and enforcers of adopted rules | `AR-4`, empty registry entry | Register the tool names as enforcers | The IDs differ from the extraction's |
| [📜 D4](#d4) | How options reach the steps | `AdoptOptions` set on each step | A field of `AdoptState` | An attribute set after construction |
| [📜 D5](#d5) | What a second run does | Stops in the flow | Run the installation and compare | Drift is not looked at |
| [📜 D6](#d6) | The existing enforcement registry | Keep it and add what is missing | Overwrite it | A re-adopted rule keeps old enforcers |
| [📜 D7](#d7) | The existing rule index | Append in memory | Render it whole again | Header and newline handling repeated |
| [📜 D8](#d8) | Doctor after the writes | No Git host checks | Check the Git host | Host problems are not found here |
| [📜 D9](#d9) | No registered Git host | Plain Git | Raise an error | The person may correct it later |
| [📜 D10](#d10) | Merging the two renderings | One dictionary by path | Two lists with a duplicate check | A collision is silent |
| [📜 D11](#d11) | Unreadable review file | Warn and go on | Let it fail | The rejected count can be low |
| [📜 D12](#d12) | Title of a rule | First sentence | First line | An abbreviation can cut it |
| [📜 D13](#d13) | Rendered rule files model | Strict paths and texts | Any string mapping | Stricter than the interface needs |
| [📜 D14](#d14) | Reading the agent variable | `os.environ` | The console probe | Not injectable through the probe |
| [📜 D15](#d15) | Name of the preview attribute | `changes` | Rename the method | Departs from the interface |
| [📜 D16](#d16) | Command test for plain `adopt` | Expect exit 1 | Add `--dry-run` | The test now covers the refusal |
| [📜 D17](#d17) | Proving the rule was adopted | Check the adapter's and harness paths | Keep the [`CLAUDE.md`](../../../CLAUDE.md) assertion | The test imports an adapter |
| [📜 D18](#d18) | Hiding AI tools in e2e | `PATH` of git's folder | Keep the machine's `PATH` | Inference not exercised |
| [📜 D19](#d19) | Isolating the e2e run | Temporary home and closed proxy | Inherit the environment | No real Git host check |
| [📜 D20](#d20) | The e2e samples | Python strings | Committed sample folders | Less readable |
| [📜 D21](#d21) | Reading the report in e2e | Raw JSON with typed readers | Validate as the model | Shape checked in part |
| [📜 D22](#d22) | Narrowing the optional manifest | `assert` it is not `None` | `typing.cast` | Two more lines per use |
| [📜 D23](#d23) | Typing of the report test helpers | A wider union | Dump each value first | A longer signature |
| [📜 D24](#d24) | Typing in `test_round_trip` | `List[JsonValue]` variables | Widen the helpers' union | Two extra lines |
| [📜 D25](#d25) | Module README layout | One subsection | A line in each section | Some repetition |
| [📜 D26](#d26) | Drawing the report model | A class diagram | A flowchart | Main fields only |
| [📜 D27](#d27) | Describing where `INSTALL` runs | Before the screen and importer steps | "The last step" | A longer sentence |
| [📜 D28](#d28) | Describing the unchanged paths | Two separate cases | One sentence | More text |
| [📜 D29](#d29) | Command README | A new bullet | Extend the scan bullet | A longer list |
| [📜 D30](#d30) | e2e README | One page for all folders | A README for `adoption/` | A longer page |

## <a id="d1"></a>📜 D1: How nothing is written before the preview

**Chosen:** render on a draft stage · **Where:** [`src/hscaffold/module/adoption/install/install.py:352-356`](../../../src/hscaffold/module/adoption/install/install.py#L352-L356) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `ScopeRender` on a `RuleDraftStage` holding the adopted rule texts | The instruction files include the adopted rules while the project is untouched, as acceptance criteria 3 to 5 need | A stage to build and discard |
| Write the rule files into the project, then render | No stage | Changes the project before the confirmation, against BR-F2-01 |

**Trade-off:** one more moving part, the price of a preview that writes nothing.

**Revisit when:** the managed files engine can render from texts in memory.

## <a id="d2"></a>📜 D2: When a report is written

**Chosen:** only when something was written · **Where:** [`src/hscaffold/module/adoption/install/install.py:408-432`](../../../src/hscaffold/module/adoption/install/install.py#L408-L432) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A report after an installed, partial or failed run only | A refused confirmation, a dry run and a run with no terminal write nothing (criteria 3 to 5) | The ticket says the report is also written after a cancelled run, which a refusal does not get |
| A report after every run, refusals included | Matches "also after a cancelled or failed run" word for word | Writes files where the criteria require none |

**Trade-off:** the two files sit at fixed paths, are rewritten by a later installing run and are not listed in the manifest. Keeping old reports and listing them were left open in the plan.

**Revisit when:** the specification says where a report of a cancelled run goes, or the report joins the manifest.

## <a id="d3"></a>📜 D3: IDs and enforcers of adopted rules

**Chosen:** `AR-04` becomes `AR-4`, its registry entry empty, its enforcing tools in the page's Check text · **Where:** [`src/hscaffold/module/adoption/install/rule/rule.py:169-178`](../../../src/hscaffold/module/adoption/install/rule/rule.py#L169-L178) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Renumber and keep tool names as text | `RuleEntry.ID_PATTERN` refuses a leading zero, and an extracted rule's enforcers are tool names, not E-F7-02 enforcers | The ID differs from the one the review showed |
| Keep `AR-04` | Same ID as the review | The index model refuses it |
| Register the tool names as enforcers | The registry would name them | They are not enforcers in the sense of E-F7-02 |

**Trade-off:** the registry says these rules have no enforcer, while their pages name the tools.

**Revisit when:** enforcers can be derived from an extracted rule.

## <a id="d4"></a>📜 D4: How the options reach the steps

**Chosen:** a frozen `AdoptOptions`, set on each step by the factory · **Where:** [`src/hscaffold/module/adoption/step/factory/factory.py:66-68`](../../../src/hscaffold/module/adoption/step/factory/factory.py#L66-L68) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ An attribute of `AdoptStep` set by the factory | No step constructor changes, and `AdoptState` is left alone while T7.05 held it | The attribute is assigned after construction |
| A field of `AdoptState` | Every step already receives the state | The file was held by T7.05 |
| A constructor argument of every step | Explicit | Changes each step's constructor |

**Trade-off:** a little hidden wiring for no change to the other steps.

**Revisit when:** more options are added and `AdoptState` is free to hold them.

## <a id="d5"></a>📜 D5: What a second run does

**Chosen:** the flow stops on a managed project and prints two lines · **Where:** [`src/hscaffold/module/adoption/flow/flow.py:209-213`](../../../src/hscaffold/module/adoption/flow/flow.py#L209-L213) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop before any step | No file changes and no backup is made (criterion 2), with the existing check | The line claims "already adopted" for every managed project, and no report file is written |
| Run the installation's comparison | Knows whether files differ | More work on a managed project, where drift belongs to the drift check |

**Trade-off:** a simple stop, with the wording gap recorded as a follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** that follow-up is taken up.

## <a id="d6"></a>📜 D6: The existing enforcement registry

**Chosen:** keep its entries and add only the missing kept rules · **Where:** [`src/hscaffold/module/adoption/install/rule/rule.py:146-163`](../../../src/hscaffold/module/adoption/install/rule/rule.py#L146-L163) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep and add | Nothing the project declares is lost | A re-adopted rule keeps enforcers already registered for its ID |
| Overwrite with the kept rules only | The registry matches the review | Drops the project's own entries |

**Trade-off:** stale enforcers over lost ones.

**Revisit when:** an adoption can tell which entries an earlier adoption wrote.

## <a id="d7"></a>📜 D7: The existing rule index

**Chosen:** append the missing entries to the text in memory with `render_entry` · **Where:** [`src/hscaffold/module/adoption/install/rule/rule.py:118-144`](../../../src/hscaffold/module/adoption/install/rule/rule.py#L118-L144) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Append in memory | Existing prose is kept byte for byte and nothing is written before the preview | Repeats the header and newline handling of `append_text` |
| `RuleIndexFile.append_text` once per rule | Reuses the writer's handling | Reads the file on disk each time, so it cannot gather several entries without writing |
| Render the whole index from the parsed entries | One path | Loses the existing prose |

**Trade-off:** a few duplicated lines.

**Revisit when:** `RuleIndexFile` can append several entries to a text.

## <a id="d8"></a>📜 D8: The doctor after the writes

**Chosen:** project scope, `git_host=False` · **Where:** [`src/hscaffold/module/adoption/install/install.py:125-130`](../../../src/hscaffold/module/adoption/install/install.py#L125-L130) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No Git host checks | The installation needs no network and no credential | Host problems are not reported here |
| With Git host checks | A fuller diagnosis | Needs network access and a credential |

**Trade-off:** the person runs `hscaffold doctor` for the host.

**Revisit when:** the installation is allowed to use a credential.

## <a id="d9"></a>📜 D9: No registered Git host in the scan

**Chosen:** `GitHost.PLAIN` with a warning · **Where:** [`src/hscaffold/module/adoption/install/config/config.py:74-80`](../../../src/hscaffold/module/adoption/install/config/config.py#L74-L80) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain Git | Goes on without assuming a vendor | The person may have to correct the host |
| Raise `SEInstallError` | No wrong value | A project with an unknown host could not be adopted |
| Default to GitHub | Often right | Assumes a vendor nobody stated |

**Trade-off:** a conservative default that may need a later edit.

**Revisit when:** the flow can ask the person for the host.

## <a id="d10"></a>📜 D10: Merging the rule texts and the managed files

**Chosen:** one dictionary by path, `ScopeRender` winning, the stage discarded in `finally` · **Where:** [`src/hscaffold/module/adoption/install/install.py:344-359`](../../../src/hscaffold/module/adoption/install/install.py#L344-L359) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ One dictionary | Paths are unique and sorted by construction | A collision is silent |
| Two lists and a duplicate check | A collision is seen | More code |

**Trade-off:** no collision report.

**Revisit when:** a pack renders a file at a rule file's path.

## <a id="d11"></a>📜 D11: A review file that cannot be read

**Chosen:** recover from `SEReviewFileError` when counting rejected rules · **Where:** [`src/hscaffold/module/adoption/install/install.py:226-230`](../../../src/hscaffold/module/adoption/install/install.py#L226-L230) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn and count zero | The report is always written after the files | The rejected count can be too low |
| Let it propagate | No wrong count | The files are written and no report follows |

**Trade-off:** an approximate count with a `WARNING`.

**Revisit when:** the review's decisions are held in the state.

## <a id="d12"></a>📜 D12: The title of an adopted rule

**Chosen:** the first sentence, after joining lines · **Where:** [`src/hscaffold/module/adoption/install/rule/rule.py:75`](../../../src/hscaffold/module/adoption/install/rule/rule.py#L75) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Split on `.`, `?` or `!` followed by a space | Dots in file names and versions do not cut it | An abbreviation followed by a space would |
| The first line | Simple | A wrapped statement gives half a title |
| Up to the first full stop | Simple | A file name or a version cuts it |

**Trade-off:** a rare wrong cut.

**Revisit when:** a real statement is cut wrongly.

## <a id="d13"></a>📜 D13: The model of the rendered rule files

**Chosen:** reject non-relative paths and blank texts, never strip a text · **Where:** [`src/hscaffold/model/module/adoption/install/rendering/rendering.py:30-63`](../../../src/hscaffold/model/module/adoption/install/rendering/rendering.py#L30-L63) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Strict | An unsafe path cannot reach the writer, and file contents stay exact | Stricter than the interface asks |
| Any string mapping | Less code | No guard on paths |
| Strip texts as other string fields are | Consistent with the string rule of [`AGENT.md`](../../../AGENT.md) | Changes file contents |

**Trade-off:** a model that departs from the strip rule for texts, on purpose.

**Revisit when:** a rule file may rightly be empty.

## <a id="d14"></a>📜 D14: Reading the agent variable

**Chosen:** `os.environ` · **Where:** [`src/hscaffold/module/adoption/install/install.py:155`](../../../src/hscaffold/module/adoption/install/install.py#L155) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `os.environ` | Meets the test and the brief's wording | Differs from the other guards and cannot be injected through the probe |
| `console.probe.environment`, as `RuleAddition` and the push gate do | Consistent and injectable | Not chosen by the worker |

**Trade-off:** an inconsistency, recorded as a follow-up.

**Revisit when:** the follow-up is taken up.

## <a id="d15"></a>📜 D15: The name of the preview attribute

**Chosen:** `changes` · **Where:** [`src/hscaffold/module/adoption/install/install.py:134`](../../../src/hscaffold/module/adoption/install/install.py#L134) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `changes` | Does not clash with the `preview` method | Departs from the interface's attribute name |
| Rename the method | Keeps the attribute name | Breaks the tests |
| Assign over the method on the instance | Keeps both names | The method is lost on the instance |

**Trade-off:** no code or test reads that attribute.

**Revisit when:** a caller needs the interface's name.

## <a id="d16"></a>📜 D16: The command test for a plain `adopt`

**Chosen:** expect exit code 1 and the unattended line · **Where:** [`tests/command/adoption/test_adopt.py:78-80`](../../../tests/command/adoption/test_adopt.py#L78-L80) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Expect 1 | Tests what a person without a terminal gets | Changes an existing expectation |
| Run it with `--dry-run` | Keeps exit 0 | Tests another path |

**Trade-off:** the older assertion changes with the behaviour.

**Revisit when:** the refusal's exit code changes.

## <a id="d17"></a>📜 D17: Proving the rule was adopted

**Chosen:** assert the statement in the Claude Code adapter's rule file, the harness index and the first page · **Where:** [`tests/module/adoption/install/install/test_preview.py:78-80`](../../../tests/module/adoption/install/install/test_preview.py#L78-L80) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClaudeCodeRuleLayout.PATH`, the index and the first page | Follows the adapter if the path moves | The test imports an adapter and is tied to Claude Code, the sample's tool |
| Keep the [`CLAUDE.md`](../../../CLAUDE.md) assertion | No change to the test | Needs adapter changes outside the ticket |
| Write the path as a literal | No adapter import | Goes stale if the path moves |
| Assert that some rendered file holds the statement | Tool-neutral | Does not say which file |

**Trade-off:** coupling to one adapter in one test.

**Revisit when:** the sample project uses another tool.

## <a id="d18"></a>📜 D18: Hiding AI coding tools in the e2e run

**Chosen:** a `PATH` reduced to git's folder · **Where:** [`tests/e2e/adoption/sample.py:67-77`](../../../tests/e2e/adoption/sample.py#L67-L77) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ git's folder only | Repeatable and never starts a real agent | Inference is not exercised end to end, and the test is skipped when a tool sits beside git |
| The machine's `PATH` | The real environment | Depends on the machine |
| A stand-in agent on `PATH` | Exercises inference | More test code, not written |

**Trade-off:** no end-to-end inference.

**Revisit when:** the inference needs end-to-end cover.

## <a id="d19"></a>📜 D19: Isolating the e2e run

**Chosen:** temporary home, stand-in token, null keyring and closed local proxy · **Where:** [`tests/e2e/adoption/sample.py:79-99`](../../../tests/e2e/adoption/sample.py#L79-L99) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Isolate | No network call and no real credential | The doctor's Git host checks never meet a real host |
| Inherit the environment | Nothing to set up | Uses the person's credentials and settings |

**Trade-off:** host checks are left to other tests.

**Revisit when:** a test host is available to CI.

## <a id="d20"></a>📜 D20: The e2e samples

**Chosen:** Python strings in one `AdoptionSample` class · **Where:** [`tests/e2e/adoption/sample.py:105-138`](../../../tests/e2e/adoption/sample.py#L105-L138) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Strings | Satisfies the data-placement convention | Less readable than real files |
| Committed sample folders under `tests/` | Readable | Meets the data-placement rule less easily |

**Trade-off:** readability.

**Revisit when:** the samples grow past what strings show well.

## <a id="d21"></a>📜 D21: Reading the report in the e2e tests

**Chosen:** `report()` returns the raw JSON, narrowed by `backed_up` and `installed` with `TypeAdapter` · **Where:** [`tests/e2e/adoption/sample.py:173-181`](../../../tests/e2e/adoption/sample.py#L173-L181) · **Source:** K08 (two decisions)

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw JSON and typed readers | The forward-slash test checks every key and string as written on disk, and a wrong shape raises | Only backups and installed are checked, and two key names are repeated |
| Validate as `AdoptionReport` (through `model_validate_json` or `AdoptionReportFile`) | Whole shape checked, attributes read directly | The raw strings are no longer what is tested |
| `isinstance` or `typing.cast` in each test | No new method | Repeated in each test |

**Trade-off:** a partial shape check. The K07 suggestion to switch to the model was no longer needed for mypy.

**Revisit when:** a test needs more report fields.

## <a id="d22"></a>📜 D22: Narrowing the optional manifest in tests

**Chosen:** `assert manifest is not None` before reading `.files` · **Where:** [`tests/module/adoption/install/install/test_confirmation.py:87-88`](../../../tests/module/adoption/install/install/test_confirmation.py#L87-L88) and [`tests/module/adoption/install/install/test_confirmation.py:138-139`](../../../tests/module/adoption/install/install/test_confirmation.py#L138-L139) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `assert` | A missing manifest fails on a clear assertion, no type check is silenced | Two more lines per use |
| `ManifestFile().parse(...)`, which returns a non-optional `Manifest` | No narrowing | Longer call |
| `typing.cast` or `# type: ignore` | Short | Silences the type check |

**Trade-off:** a few lines.

**Revisit when:** `ManifestFile` offers a read that requires the file.

## <a id="d23"></a>📜 D23: Typing of the report test helpers

**Chosen:** widen `changes` to a union of JSON values, `datetime` and models · **Where:** [`tests/model/module/adoption/report/test_report.py:46-62`](../../../tests/model/module/adoption/report/test_report.py#L46-L62) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Wider union | Model instances still reach the validators, so the secret and naive-time tests keep their real objects | A longer signature |
| Dump each model and time to JSON at each call | Narrow signature | Changes what the tests exercise |
| `type: ignore` comments | Short | Silences the type check |

**Trade-off:** a longer signature.

**Revisit when:** the helpers are shared and need a named type.

## <a id="d24"></a>📜 D24: Typing in `test_round_trip`

**Chosen:** dumped rules and gaps held in `List[JsonValue]` variables · **Where:** [`tests/model/module/adoption/report/test_report.py:187-189`](../../../tests/model/module/adoption/report/test_report.py#L187-L189) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Two typed variables | Local to one test | Two extra lines |
| Add `Sequence[Dict[str, JsonValue]]` to the helpers' union | No variables | A wider union on every helper |

**Trade-off:** two lines.

**Revisit when:** several tests need the same shape.

## <a id="d25"></a>📜 D25: Layout of the module README

**Chosen:** one subsection, "The installation (T7.07)", with a flowchart and a numbered order · **Where:** [`src/hscaffold/module/adoption/README.md:673-690`](../../../src/hscaffold/module/adoption/README.md#L673-L690) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ One subsection | The whole order in one place | Repeats some of the flow diagram, about 90 more lines |
| A line in each existing section | Shorter | The order is scattered |
| A README under `install/` | Separate | A further README with its own graph |

**Trade-off:** length.

**Revisit when:** the module README is split.

## <a id="d26"></a>📜 D26: Drawing the report model

**Chosen:** a Mermaid class diagram · **Where:** [`src/hscaffold/model/module/adoption/README.md:480-482`](../../../src/hscaffold/model/module/adoption/README.md#L480-L482) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `classDiagram` | Shows containment and matches the folder's other diagrams | Main fields only |
| Flowchart of the fields | Familiar | Does not show containment |
| Table of the fields | Every field | No picture |

**Trade-off:** some fields are left to the code.

**Revisit when:** readers need every field listed.

## <a id="d27"></a>📜 D27: Describing where `INSTALL` runs

**Chosen:** after the review and before the screen, capture, draw and importer steps · **Where:** [`src/hscaffold/module/adoption/README.md:676`](../../../src/hscaffold/module/adoption/README.md#L676) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the neighbours | Matches the order of `AdoptStage` | A longer sentence |
| "The last step", with the later steps as exceptions | Short | Contradicts the enum |

**Trade-off:** length.

**Revisit when:** the order of the stages changes.

## <a id="d28"></a>📜 D28: Describing the unchanged paths

**Chosen:** "Nothing to change." of the installation applies when every rendered file matches, and the early exit of a second run belongs to `AdoptFlow` · **Where:** [`src/hscaffold/module/adoption/README.md:713-716`](../../../src/hscaffold/module/adoption/README.md#L713-L716) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Two cases | Matches the flow and the installation | More text |
| One sentence saying the view prints the line on every second run | Short | Wrong: the flow stops before the view |

**Trade-off:** length.

**Revisit when:** [D5](#d5) changes.

## <a id="d29"></a>📜 D29: Command README

**Chosen:** a new bullet for the confirmation, `--yes`, `--dry-run` and exit codes · **Where:** [`src/hscaffold/command/README.md:190-201`](../../../src/hscaffold/command/README.md#L190-L201) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ New bullet | The scan wording stays stable and the install rules are easy to find | A longer list |
| Extend the scan bullet | No new item | Mixes scan and install |
| A separate section for `adopt` | Room | Unlike the other commands on the page |

**Trade-off:** a longer list.

**Revisit when:** `adopt` gains more options.

## <a id="d30"></a>📜 D30: Documenting the adoption tests

**Chosen:** an `adoption/` part of the e2e README · **Where:** [`tests/e2e/README.md:26-27`](../../../tests/e2e/README.md#L26-L27) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ The one e2e page | One place for every e2e folder | A longer page |
| Mention it in Usage only | Short | No overview |
| A README under the adoption folder | Separate | Needs its own Code graph section |

**Trade-off:** length.

**Revisit when:** the e2e README is split.

## 🧐 Assumptions behind the choices

None.
