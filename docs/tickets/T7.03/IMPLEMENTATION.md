# 🎫 T7.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every extracted rule cites its source file and line (BR-F2-02), and a rule with no enforcer is listed as unenforced (BR-F2-04); the same rule from several sources is one rule with all its sources (BR-F2-05), as [PLAN.md](PLAN.md) lists.
- A new reader must need no change to the engine (REQ-T02-01): the step only calls the pack's `config_files` and `read_settings`.
- A setting that holds a secret is never copied into a rule, a log or an error (TKT-8 and the brief of the workers, "Logging" of [`AGENT.md`](../../../AGENT.md)).
- One class per file, one entity per folder, no `@classmethod`, no module-level code, no mocks in tests ([`AGENT.md`](../../../AGENT.md)).
- The step must fit the registry T7.01 left, where each step lives in its own folder, without touching `AdoptState` ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | A file with no reader | A new unsupported error, a subclass of the unreadable one | A sibling of `SELanguagePackError` | Catching the unreadable error also catches the unsupported one |
| [📜 D2](#d2) | What a setting holds | `command` optional, new `key` and `tool` | Keep `command` required | Three near-identical validators |
| [📜 D3](#d3) | A flagged secret in ESLint and Prettier | Show the key `rules`, log no name | Keep `rules.<name>` | Key and logs are less precise |
| [📜 D4](#d4) | Merging rules | Dict keyed by language and statement, `model_copy` | Rebuild each merged `ExtractedRule` | Merged lists are not validated again |
| [📜 D5](#d5) | Packs in the step | Reuse the scan's `PluginRoll`, pass pairs to the extraction | Registry inside the extraction | Depends on the scan's plugin module |
| [📜 D6](#d6) | Secret text in a rule | Replace the statement and the cause by a hidden text | Drop the rule or mask the part | Their text is lost |
| [📜 D7](#d7) | Is the tool installed | First word of the command, injectable `which` | `shlex` or no check | An environment prefix is misjudged |
| [📜 D8](#d8) | Python readers' parsing | TOML parse in a base class, INI by `RawConfigParser`, editorconfig by hand | Duplicate parsing, `ConfigParser` | Base class shared by three readers |
| [📜 D9](#d9) | Mypy options reported | A fixed set of boolean checks | Every boolean option | Some checks are not reported |
| [📜 D10](#d10) | Line of a key | `KeyLines.find` returns `Optional[int]` | `line_of` with 1 as not found | Callers must handle `None` |
| [📜 D11](#d11) | Unmatched and unsupported names | `fnmatch` on patterns first, refuse a match with no reader | Return nothing when no reader accepts | A listed pattern with no reader is an unread file |
| [📜 D12](#d12) | Models for the outcome | Pydantic validates items | Validate each item by hand | Item errors carry the item's exception |
| [📜 D13](#d13) | Test layout | One file per module, inline cases, a stand-in pack | Fixture files, one big test, a mock | Helpers repeat |
| [📜 D14](#d14) | Split of the None test | Two tests, required and optional fields | One test for all | One more test name |
| [📜 D15](#d15) | READMEs | Edit in place, add a Linter section | Rewrite from the template | Sections not all re-checked |

## <a id="d1"></a>📜 D1: A file with no reader

**Chosen:** `SELanguagePackSettingsUnsupportedError` subclasses the unreadable error · **Where:** [`src/hscaffold/model/extension/pack/exception/language_pack_errors.py:44`](../../../src/hscaffold/model/extension/pack/exception/language_pack_errors.py#L44) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass of the unreadable error | `read_settings` already promises the unreadable error, so the contract stays true | The extraction must catch the subclass first, as it does in [`extraction.py:88`](../../../src/hscaffold/module/adoption/linter/extraction/extraction.py#L88) |
| Sibling of `SELanguagePackError` | A clean split of the two causes | Code that catches the unreadable error would miss it |

**Trade-off:** one except clause must come before the other. **Revisit when:** a caller needs to treat the two apart in more places.

## <a id="d2"></a>📜 D2: What a setting holds

**Chosen:** `command` optional, new optional `key` and `tool`, one validator shape each · **Where:** [`src/hscaffold/model/extension/pack/settings/setting.py:103`](../../../src/hscaffold/model/extension/pack/settings/setting.py#L103) · **Source:** K06, K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Three validators of one shape | Each raises its own exception, as the brief asks; no module-level helper | Three near copies |
| A shared helper function | Less code | A module-level function breaks the file shape rule of [`AGENT.md`](../../../AGENT.md) |
| One validator on all three fields | Shortest | Could not raise a field's own exception |

**Trade-off:** repeated code for the exceptions. **Revisit when:** a base for optional strings exists in the models.

## <a id="d3"></a>📜 D3: A flagged secret in ESLint and Prettier

**Chosen:** statement and key both show `rules`, and logs no longer hold the rule or option name · **Where:** [`src/hscaffold/extension/pack/typescript/settings/eslint.py`](../../../src/hscaffold/extension/pack/typescript/settings/eslint.py), [`prettier.py`](../../../src/hscaffold/extension/pack/typescript/settings/prettier.py) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Key `rules`, no name in logs | A name read from a file never reaches a `PackSetting` or a log | The key no longer names the rule |
| Key `rules.<name>`, as the brief says | Precise | The brief's format would have leaked the token |

**Trade-off:** less precise key and logs. **Revisit when:** a safe way to tell a name from a secret exists. The same leak through `RuleSource.setting` is a follow-up ([EXPLAIN.md](EXPLAIN.md)).

## <a id="d4"></a>📜 D4: Merging rules

**Chosen:** a dict keyed by (language, statement), merged with `model_copy(update=...)` · **Where:** [`src/hscaffold/module/adoption/linter/merge/merge.py:34`](../../../src/hscaffold/module/adoption/linter/merge/merge.py#L34) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Dict and `model_copy` | Keeps the order and the first id simply | Skips validation of the merged lists, whose items were already validated |
| Build a new `ExtractedRule` | Full validation | More code for no new check |

**Trade-off:** no second validation. **Revisit when:** `ExtractedRule` gains a rule across its sources.

## <a id="d5"></a>📜 D5: Packs in the step

**Chosen:** reuse `PluginRoll`; `LinterExtraction.extract` takes (finding, pack) pairs · **Where:** [`step.py:97`](../../../src/hscaffold/module/adoption/linter/step/step.py#L97), [`extraction.py:114`](../../../src/hscaffold/module/adoption/linter/extraction/extraction.py#L114) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `PluginRoll` and pairs | Reuses the scan's failure handling; tests pass a stand-in pack ([`stand_in_pack.py`](../../../tests/module/adoption/linter/extraction/stand_in_pack.py)) | Depends on the scan's plugin module |
| A `Registry` inside the extraction | Self-contained | Extraction would know the registry and load failures |

**Trade-off:** a dependency on the scan. **Revisit when:** another step needs packs, then move the roll to a shared place.

## <a id="d6"></a>📜 D6: Secret text in a rule

**Chosen:** `HIDDEN_FORMAT` replaces a statement holding a secret, `HIDDEN_MESSAGE` a cause · **Where:** [`rule.py:50`](../../../src/hscaffold/module/adoption/linter/rule/rule.py#L50), [`extraction.py:73`](../../../src/hscaffold/module/adoption/linter/extraction/extraction.py#L73) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace the text | The rule and the unread file stay visible and countable | Their text is lost |
| Drop the rule or file | Simplest | The user would not know it existed |
| Mask the secret part only | Keeps more text | Finding the exact part is unreliable |

**Trade-off:** text lost. **Revisit when:** `SecretText` can mask a span.

## <a id="d7"></a>📜 D7: Is the tool installed

**Chosen:** the first word of the command, through an injectable `which` defaulting to `shutil.which` · **Where:** [`rule.py:65`](../../../src/hscaffold/module/adoption/linter/rule/rule.py#L65) · **Source:** K10, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ First word, injected `which` | Simple, testable with a plain function (no mocks) | A leading environment assignment is misjudged |
| Parse with `shlex` | Handles quoting | No reason was given that quoting occurs in the commands |
| No check | None | The "tool not installed" mark of UC-F2-03 would be missing |

**Trade-off:** rare misjudgement. **Revisit when:** a pack gives a command with an environment prefix.

## <a id="d8"></a>📜 D8: Python readers' parsing

**Chosen:** TOML parse and table walk in `PythonSettingReader`, error raised `from None`; INI with `RawConfigParser`; `.editorconfig` by hand · **Where:** [`reader.py:124`](../../../src/hscaffold/extension/pack/python/linter/reader.py#L124), [`mypy.py:105`](../../../src/hscaffold/extension/pack/python/linter/mypy/mypy.py#L105), [`editorconfig.py:88`](../../../src/hscaffold/extension/pack/python/linter/editorconfig/editorconfig.py#L88) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Base class, `RawConfigParser`, own editorconfig parser | No duplicated parsing; no failure on `%`; no file text in a cause; keys before any section are read | One base shared by three readers |
| Duplicate parsing in each reader | Independent readers | Similar logic written more than once, against [`AGENT.md`](../../../AGENT.md) |
| `ConfigParser` with interpolation | Standard | Fails on `%` in values and may quote a value |
| Chain the `TOMLDecodeError` | Keeps the cause | The error text can hold file text |

**Trade-off:** a base class couples the readers. **Revisit when:** a reader needs a different parse.

## <a id="d9"></a>📜 D9: Mypy options reported

**Chosen:** `strict` and a fixed set of boolean checks · **Where:** [`mypy.py:33`](../../../src/hscaffold/extension/pack/python/linter/mypy/mypy.py#L33) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ A fixed set | No non-check flag is stated as a rule | A check outside the set is not reported |
| Every boolean option set to true | Complete | Would state a flag that is no check as a rule |

**Trade-off:** conservative (TKT-8). **Revisit when:** a check is found missing.

## <a id="d10"></a>📜 D10: Line of a key

**Chosen:** `KeyLines.find` returns `Optional[int]`, `line_of` is `find` or 1 · **Where:** [`source.py:51`](../../../src/hscaffold/extension/pack/python/linter/source/source.py#L51) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `find` and `line_of` | Ruff can tell "not found" from line 1 and try the dotted, inline and sub-table forms | Two methods |
| `line_of` only | One method | Cannot tell line 1 from not found |

**Trade-off:** one more method. **Revisit when:** the inline-table gap of the follow-ups is closed.

## <a id="d11"></a>📜 D11: Unmatched and unsupported names

**Chosen:** `fnmatch` against `PATTERNS` first, a match with no reader raises the unsupported error · **Where:** [`typescript/linter/linter.py:68`](../../../src/hscaffold/extension/pack/typescript/linter/linter.py#L68), [`python/linter/linter.py:68`](../../../src/hscaffold/extension/pack/python/linter/linter.py#L68) · **Source:** K09, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Match first, then refuse | The brief wants a found file with no reader listed as not read (`pytest.ini`, `.eslintrc.js`) | One more check |
| Return nothing when no reader accepts | Shorter | The file would vanish silently |

**Trade-off:** a pattern with no reader always shows as unread. **Revisit when:** a reader is added for such a file.

## <a id="d12"></a>📜 D12: Models for the outcome

**Chosen:** `LinterOutcome` checks the container and the item type, and lets Pydantic validate the items; `UnreadFile.validate_path` strips then calls `RelativePath().is_relative(allow_root=False)` · **Where:** [`outcome.py:46`](../../../src/hscaffold/model/module/adoption/linter/outcome/outcome.py#L46), [`file.py:50`](../../../src/hscaffold/model/module/adoption/linter/file/file.py#L50) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Pydantic validates items; path checked in the field validator | Less code; the path is checked when read | A bad item's content raises the item's exception, not the outcome's |
| Validate each item by hand | One exception family | Duplicates the item's own rules |
| `model_validator(mode="after")` for the path, as `RuleSource` | Same style as `RuleSource` | A second pass after the field is read |

**Trade-off:** two exception sources. **Revisit when:** callers need a single exception for the outcome.

## <a id="d13"></a>📜 D13: Test layout

**Chosen:** one test file per source module, cases built under `tmp_path` from inline strings, a stand-in pack extending `GenericPack`, output checked through `TtyProbe`, plain functions in place of mocks, the token assembled in the test and checked also through `caplog` at DEBUG · **Where:** [`test_ruff.py:19`](../../../tests/extension/pack/python/linter/ruff/test_ruff.py#L19), [`stand_in_pack.py:17`](../../../tests/module/adoption/linter/extraction/stand_in_pack.py#L17) · **Source:** K02 to K05

| Option | For | Against |
| --- | --- | --- |
| ✅ As chosen | Public behaviour only; each case beside its assertion; no mock; follows T7.01's style; stricter on secrets | `_write` repeats; the stand-in relies on `GenericPack` |
| Test the base's private helpers | Direct coverage | Pins private names the brief does not require |
| Fixture files or `helpers.py` | Reuse | Input far from its assertion, and a sixth file in a folder |
| `unittest.mock` | Quick | Forbidden by [`AGENT.md`](../../../AGENT.md) |
| A literal token | Simple | A secret scanner may flag it |

**Trade-off:** `_shown` and `_lines` of the base are covered only indirectly. **Revisit when:** `GenericPack` changes its defaults.

## <a id="d14"></a>📜 D14: Split of the None test

**Chosen:** `test_none_is_refused_for_a_required_field` and `test_none_becomes_the_default` · **Where:** [`tests/model/extension/pack/settings/test_setting.py`](../../../tests/model/extension/pack/settings/test_setting.py) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Two tests | `command` is optional now, so one test cannot hold both; the six model tests stay | One more test |
| One test for all fields | Fewer tests | Cannot say both things |

**Trade-off:** a seventh test. **Revisit when:** none.

## <a id="d15"></a>📜 D15: READMEs

**Chosen:** edit the four READMEs in place and add a Linter section; describe the output in prose; name the Python hooks as built · **Where:** [`src/hscaffold/module/adoption/README.md:92-94`](../../../src/hscaffold/module/adoption/README.md#L92-L94) · **Source:** K11, K12, fix after review

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit in place | Small diff; links stay | Not every section re-checked against the template |
| Rewrite from the template | Uniform | Large diff |
| Quote the exact console lines | Detailed | Goes stale when [`view.py`](../../../src/hscaffold/module/adoption/linter/view/view.py) changes |

The container README [`src/hscaffold/extension/pack/README.md`](../../../src/hscaffold/extension/pack/README.md) was left untouched, as the brief held it for T9.09 (open point: it may be out of date).

**Trade-off:** a possibly stale container README. **Revisit when:** the follow-up on the interface page is done.

## 🧐 Assumptions behind the choices

None.
