# 🎫 T3.24: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The engine is reached only through one interface and the choice is an assumption, as Q15 is open ([TICKET.md](TICKET.md), acceptance criterion 2).
- Existing tests pass as they are, so today's behaviour is unchanged ([TICKET.md](TICKET.md), criterion 3).
- No module-level code, no `unittest.mock`, at most five files per folder, and a file name never starts with its folder's name ([`AGENT.md`](../../../AGENT.md)).
- No file outside a pack names a language ([`PLAN.md`](PLAN.md), the plan change of 2026-12-18).
- A pack written before `tree_languages()` must still pass the registry's check ([`pack.py:87`](../../../src/hscaffold/extension/pack/pack.py#L87)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the languages are declared | Each pack's `TREE_LANGUAGES`, read by `PackTreeLanguages` | Suffixes in an enum of the engine | A pack must be built to add a language |
| [📜 D2](#d2) | Is `tree_languages()` abstract | Concrete, empty, outside `OPERATIONS` | Abstract and in `OPERATIONS` | The contract does not list it |
| [📜 D3](#d3) | Freezing the grammars | `frozen_packages()` reads the packs | Hard-coded names in `PACKAGES` | A new shipped pack is added by hand |
| [📜 D4](#d4) | Failure of a grammar load | Broad `except Exception` re-raised as a run error | Catch three named errors | A broad catch |
| [📜 D5](#d5) | Registry reading in the lookup | No cache, skip a non-pack class after a WARNING | Cache, or raise | Packs rebuilt per call |
| [📜 D6](#d6) | Validation in `TreeLanguage` | `ClassVar` patterns and `re.fullmatch`; suffixes lower-cased | Compiled module-level regexes | Patterns re-matched per call |
| [📜 D7](#d7) | Status note of the rule README | Develop's text, no T3.24 sentence | A separate paragraph | The note is less current |
| [📜 D8](#d8) | Test technique | Real classes, `ModuleType`, `sys.modules`, `ast` | `unittest.mock`, text search | Denser tests, depth-dependent path |
| [📜 D9](#d9) | Where the frozen test sits | `grammar/test_frozen.py` | `freeze/test_grammar_packages.py` | The planned file name is not used |
| [📜 D10](#d10) | Where the grammar rule is documented | A paragraph in step 2 of [`packaging/README.md`](../../../packaging/README.md) | A new section, or a row in the Business logic list | A longer step 2 |
| [📜 D11](#d11) | Overview and Structure of [`packaging/README.md`](../../../packaging/README.md) | Left unchanged | A grammar row in the Delivers table | The rule lives in one step only |

## <a id="d1"></a>📜 D1: Where the languages are declared

**Chosen:** `TREE_LANGUAGES` in each pack ([`python.py:92`](../../../src/hscaffold/extension/pack/python/python.py#L92), [`typescript.py:67`](../../../src/hscaffold/extension/pack/typescript/typescript.py#L67)), read by [`language.py:39`](../../../src/hscaffold/module/rule/structure/language/language.py#L39) · **Source:** PLAN.md change of 2026-12-18, K15, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Pack declarations | The engine names no language, as the guard test of language names requires. I-T02-01 proposes `tree_languages()`. | The structure rules depend on the pack registry. |
| Suffixes as a property of an enum of the engine (the first plan) | One place to read. | Superseded: it named languages outside a pack folder. |

**Trade-off:** a language needs a pack. **Revisit when:** a language with no pack needs structure rules (T3.28, the generic pack).

## <a id="d2"></a>📜 D2: Is `tree_languages()` abstract

**Chosen:** concrete, returns `[]`, not in `OPERATIONS` · **Where:** [`pack.py:87`](../../../src/hscaffold/extension/pack/pack.py#L87) · **Source:** K15, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Concrete and optional | A pack written before it still passes the registry's check. | The base class answers an empty list silently. |
| Abstract, in `OPERATIONS` | The contract lists the Proposed operation. | Changes the registry check of every older pack. |

**Trade-off:** the contract does not list the operation. **Revisit when:** I-T02-01 moves the operation from Proposed to accepted.

## <a id="d3"></a>📜 D3: Freezing the grammars

**Chosen:** [`freeze_setup.py:101`](../../../packaging/freeze/freeze_setup.py#L101) adds the module of each language of `PACKS` · **Source:** K05, review round 1 (blocking)

| Option | For | Against |
| --- | --- | --- |
| ✅ Read from the packs | No file outside a pack names a language. | A new shipped pack with grammars is added to `PACKS` by hand. |
| Names in `PACKAGES` | Simple. | Breaks the guard test of language names and drifts. |
| Scan the pack folder | Automatic. | Named by K05 as an option; the reason it lost is not recorded. |

**Trade-off:** one manual list of packs. **Revisit when:** a third shipped pack is added.

## <a id="d4"></a>📜 D4: Failure of a grammar load

**Chosen:** `except Exception` re-raised as `SERuleEnforcerRunError`, logging only `type(error).__name__` · **Where:** [`sitter.py:41`](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py#L41) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Broad catch | A pack's function may fail in any way (the test uses `RuntimeError`), and each must be reported as a run error. | AGENT.md prefers specific types. |
| `(ImportError, AttributeError, TypeError)` | Specific. | Misses other failures. |

**Trade-off:** a broad catch, in the one place a third-party function runs. **Revisit when:** the failures a grammar can raise are known to be few.

## <a id="d5"></a>📜 D5: Registry reading in the lookup

**Chosen:** no cache; a registered class that is no `LanguagePack` is skipped after a WARNING ([`language.py:39-57`](../../../src/hscaffold/module/rule/structure/language/language.py#L39-L57)) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ No cache, skip | A registry reload is seen; one bad entry does not stop every structure rule. | Packs are built on each call. |
| Cache after the first call | Cheaper. | A reload is missed. |
| Raise on a non-pack class | Strict. | One bad entry stops every structure rule. |

**Trade-off:** the review found that a pack that fails its contract or raises is still not caught (follow-up). **Revisit when:** that follow-up is done, or the per-file cost shows.

## <a id="d6"></a>📜 D6: Validation in `TreeLanguage`

**Chosen:** patterns as `ClassVar` strings applied with `re.fullmatch` ([`language.py:36-39`](../../../src/hscaffold/model/extension/pack/tree/language/language.py#L36-L39)); suffixes stripped and lower-cased before the duplicate check ([`language.py:67`](../../../src/hscaffold/model/extension/pack/tree/language/language.py#L67)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` patterns | Respects the module-level-code rule; short. | Re-matched on each call. |
| Compiled module-level regexes | Faster. | Forbidden by the rule. |
| `isidentifier()` and splitting | No regex. | More code. |

**Trade-off:** case-only variants (`.py`, `.PY`) are refused as duplicates, which matches the stored-in-lower-case behaviour. **Revisit when:** validation shows in a profile.

## <a id="d7"></a>📜 D7: Status note of the rule README

**Chosen:** develop's text for the conflicting hunk, no T3.24 sentence ([`README.md:28-29`](../../../src/hscaffold/module/rule/README.md#L28-L29)) · **Source:** FIX-K10+K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Develop's text | The brief forbids lines beside a conflicting hunk. | The note says the structural rules come next. |
| A paragraph after the hunk, or in the Overview | Current note. | Both still conflicted. |

**Trade-off:** the table and section document the rules; only the note is stale (first follow-up). **Revisit when:** develop holds the same hunk.

## <a id="d8"></a>📜 D8: Test technique

**Chosen:** real classes with constructor injection, `type()`, `ModuleType` and `monkeypatch.setitem` on `sys.modules` ([`test_lookup.py`](../../../tests/module/rule/structure/language/test_lookup.py), [`test_grammar.py`](../../../tests/module/rule/structure/engine/sitter/test_grammar.py)); the sitter import check parses `sitter.py` with `ast` from `Path(__file__).parents[6]`; the pack argument is typed `Type[LanguagePack]` · **Source:** K12, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ As chosen | No mock, no new file; `ast` sees both import forms; `Type` follows the builtin-generics rule with no exemption. | Denser tests; depends on the test file's depth and on `sys.modules`. |
| `unittest.mock` | Short. | Forbidden. |
| A helper or stand-in file | Clearer. | Not in the worker's files; the folder holds few files. |
| A text search for the import | Simple. | Breaks with formatting. |
| Count calls of a made-up function | None. | Proves nothing, since the constructor knows no language. |

K12 also chose `model_fields[field].is_required()` over building a model with a field left out, and the grammar test calls each declared function over importing `tree_sitter_python` directly: both check what the pack declares, not that tree-sitter accepts it. **Revisit when:** a frozen-binary test exists (follow-up).

## <a id="d9"></a>📜 D9: Where the frozen test sits

**Chosen:** [`test_frozen.py`](../../../tests/packaging/freeze/grammar/test_frozen.py), loading `freeze_setup.py` by path with a stand-in `cx_Freeze` · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folder `grammar/` | A flat folder would hold six files and fail files-per-folder. | The file name of the brief is not used. |
| `ast` reading of `PACKAGES` | No stub. | Does not run the real method that reads the packs. |

**Trade-off:** the plan names a file that does not exist. **Revisit when:** a frozen-binary test is added.

## <a id="d10"></a>📜 D10: Where the grammar rule is documented

**Chosen:** a paragraph that continues step 2 of How it works, beside the `freeze_setup` description, in [`packaging/README.md`](../../../packaging/README.md) lines [83-87](../../../packaging/README.md#L83-L87) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Continue step 2 | The freeze mechanism is described there already, and the text matches `FreezeSetup.frozen_packages()`. | Step 2 gets longer. |
| A new section on grammars | Easy to find. | Splits one mechanism over two places. |
| A row in the Business logic list | Short. | The reason (a grammar is loaded by name, which the freezer cannot follow) does not fit a row. |

**Trade-off:** a longer step 2 for keeping the freeze mechanism in one place. **Revisit when:** the frozen build gains more steps that are not about `hscaffold` itself.

## <a id="d11"></a>📜 D11: Overview and Structure of [`packaging/README.md`](../../../packaging/README.md)

**Chosen:** leave both unchanged, since the freeze set-up still imports `hscaffold` and the tree lists no new file · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Unchanged | No new file or spec row was needed. | The grammar rule lives in step 2 only. |
| Grammar references in the Delivers table | Visible from the overview. | Nothing new is delivered there: the freeze set-up is the same file. |

**Trade-off:** one place to read the rule, not two. **Revisit when:** packaging gets a file of its own for grammars.

## 🧐 Assumptions behind the choices

- Q15 is open, so tree-sitter (0.25 series) with `tree-sitter-python` and `tree-sitter-typescript` is the engine, behind `SyntaxTreeEngine` ([`engine.py:11`](../../../src/hscaffold/module/rule/structure/engine/engine.py#L11)): supports [D1](#d1) and [D4](#d4).
- `tree_languages()` is not abstract and not in `OPERATIONS`: supports [D2](#d2).
- The plan change of K18 is approved by the person and recorded in [`PLAN.md`](PLAN.md): supports [D10](#d10) and [D11](#d11).
