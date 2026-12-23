# 🎫 T3.24: Structural rules through a multi-language syntax-tree engine

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A rule can now have an enforcer of the kind `structure`: its path is a tree-sitter query file, and a match of the query on a file is a break of the rule.
- A broken file fails naming the file and a clean file passes, in Python and in TypeScript (TSX included).
- The syntax-tree engine sits behind one interface, so the open question Q15 stays open and the engine chosen (tree-sitter) is an assumption.
- Each language pack declares the languages whose trees can be queried, so the engine names no language.
- The frozen build carries the grammar modules, so the structure enforcers can run in it.

## 🏗️ How it works

1. **A pack declares its tree languages:** each `TreeLanguage` holds an id, suffixes, a grammar module and a function, validated at [`src/hscaffold/model/extension/pack/tree/language/language.py:19`](../../../src/hscaffold/model/extension/pack/tree/language/language.py#L19). Python lists one in [`python.py:92`](../../../src/hscaffold/extension/pack/python/python.py#L92) and TypeScript two (`typescript` and `tsx`) in [`typescript.py:67`](../../../src/hscaffold/extension/pack/typescript/typescript.py#L67). `tree_languages()` returns a new list of them ([`python.py:153`](../../../src/hscaffold/extension/pack/python/python.py#L153), [`typescript.py:212`](../../../src/hscaffold/extension/pack/typescript/typescript.py#L212)); the base class answers an empty list in [`pack.py:87`](../../../src/hscaffold/extension/pack/pack.py#L87).
2. **The enforcer dispatches on the new kind:** `EnforcerKind.STRUCTURE` is added in [`enums.py:31`](../../../src/hscaffold/model/module/rule/enums.py#L31), is provable in [`enforcer.py:207`](../../../src/hscaffold/model/module/rule/enforcer/enforcer.py#L207), and `RuleEnforcer` sends it to `StructureEnforcer.outcome` in [`enforcer.py:462`](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L462).
3. **The language of the file is found from its suffix:** [`structure.py:83`](../../../src/hscaffold/module/rule/structure/structure.py#L83) asks `PackTreeLanguages`, which walks the registry's language packs and collects their languages ([`language.py:39`](../../../src/hscaffold/module/rule/structure/language/language.py#L39)). An unclaimed suffix is a run error.
4. **The query and the source are read and judged:** `outcome` refuses an enforcer with no path, reads both files and asks the engine for the matching lines ([`structure.py:103`](../../../src/hscaffold/module/rule/structure/structure.py#L103)). Any match is `failed=True` naming the file.
5. **The engine is one interface:** [`engine.py:11`](../../../src/hscaffold/module/rule/structure/engine/engine.py#L11) declares `SyntaxTreeEngine.lines`; the only implementation is `TreeSitterEngine` ([`sitter.py:17`](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py#L17)).
6. **The grammar loads lazily:** `_grammar` imports the module the pack names and calls its function, turning any failure into `SERuleEnforcerRunError` ([`sitter.py:41`](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py#L41)). `lines` refuses an empty query, a query that does not compile and a query with no capture, then parses the source and returns the 1-based start lines of the matches ([`sitter.py:67`](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py#L67)). Neither source nor query is logged.
7. **The frozen build keeps the grammars:** `frozen_packages()` adds the top-level module of each grammar the shipped packs name to `PACKAGES` ([`freeze_setup.py:101`](../../../packaging/freeze/freeze_setup.py#L101)).

```mermaid
flowchart LR
    Pack[LanguagePack.tree_languages] --> Lookup[PackTreeLanguages]
    Lookup --> Structure[StructureEnforcer]
    RuleEnforcer --> Structure
    Structure --> Engine[SyntaxTreeEngine]
    Engine --> Sitter[TreeSitterEngine]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`packaging/.graphify/graph.svg`](../../../packaging/.graphify/graph.svg) | Modified | 🔄 generated | +635 | −525 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [83-87](../../../packaging/README.md#L83) | +5 | −0 |
| [`packaging/freeze/freeze_setup.py`](../../../packaging/freeze/freeze_setup.py) | Modified | [8](../../../packaging/freeze/freeze_setup.py#L8), [13-17](../../../packaging/freeze/freeze_setup.py#L13), [25](../../../packaging/freeze/freeze_setup.py#L25), [35-36](../../../packaging/freeze/freeze_setup.py#L35), [42](../../../packaging/freeze/freeze_setup.py#L42), [80](../../../packaging/freeze/freeze_setup.py#L80), [101-115](../../../packaging/freeze/freeze_setup.py#L101) | +26 | −2 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9](../../../pyproject.toml#L9) | +1 | −1 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +262931 | −260842 |
| [`src/hscaffold/extension/.graphify/graph.svg`](../../../src/hscaffold/extension/.graphify/graph.svg) | Modified | 🔄 generated | +47798 | −47578 |
| [`src/hscaffold/extension/pack/.graphify/graph.svg`](../../../src/hscaffold/extension/pack/.graphify/graph.svg) | Modified | 🔄 generated | +5316 | −5096 |
| [`src/hscaffold/extension/pack/README.md`](../../../src/hscaffold/extension/pack/README.md) | Modified | [19-20](../../../src/hscaffold/extension/pack/README.md#L19), [48](../../../src/hscaffold/extension/pack/README.md#L48), [131](../../../src/hscaffold/extension/pack/README.md#L131), [136-150](../../../src/hscaffold/extension/pack/README.md#L136) | +19 | −1 |
| [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py) | Modified | [21](../../../src/hscaffold/extension/pack/pack.py#L21), [87-98](../../../src/hscaffold/extension/pack/pack.py#L87) | +13 | −0 |
| [`src/hscaffold/extension/pack/python/.graphify/graph.svg`](../../../src/hscaffold/extension/pack/python/.graphify/graph.svg) | Modified | 🔄 generated | +1522 | −1438 |
| [`src/hscaffold/extension/pack/python/README.md`](../../../src/hscaffold/extension/pack/python/README.md) | Modified | [204-209](../../../src/hscaffold/extension/pack/python/README.md#L204) | +6 | −0 |
| [`src/hscaffold/extension/pack/python/python.py`](../../../src/hscaffold/extension/pack/python/python.py) | Modified | [31](../../../src/hscaffold/extension/pack/python/python.py#L31), [50](../../../src/hscaffold/extension/pack/python/python.py#L50), [92-94](../../../src/hscaffold/extension/pack/python/python.py#L92), [147-154](../../../src/hscaffold/extension/pack/python/python.py#L147) | +13 | −0 |
| [`src/hscaffold/extension/pack/typescript/.graphify/graph.svg`](../../../src/hscaffold/extension/pack/typescript/.graphify/graph.svg) | Modified | 🔄 generated | +3006 | −2922 |
| [`src/hscaffold/extension/pack/typescript/README.md`](../../../src/hscaffold/extension/pack/typescript/README.md) | Modified | [309-316](../../../src/hscaffold/extension/pack/typescript/README.md#L309), [391](../../../src/hscaffold/extension/pack/typescript/README.md#L391) | +9 | −1 |
| [`src/hscaffold/extension/pack/typescript/typescript.py`](../../../src/hscaffold/extension/pack/typescript/typescript.py) | Modified | [28](../../../src/hscaffold/extension/pack/typescript/typescript.py#L28), [43](../../../src/hscaffold/extension/pack/typescript/typescript.py#L43), [67-75](../../../src/hscaffold/extension/pack/typescript/typescript.py#L67), [206-213](../../../src/hscaffold/extension/pack/typescript/typescript.py#L206) | +19 | −0 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +109309 | −108613 |
| [`src/hscaffold/model/extension/pack/tree/__init__.py`](../../../src/hscaffold/model/extension/pack/tree/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/pack/tree/language/__init__.py`](../../../src/hscaffold/model/extension/pack/tree/language/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/pack/tree/language/exception/__init__.py`](../../../src/hscaffold/model/extension/pack/tree/language/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/extension/pack/tree/language/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/extension/pack/tree/language/exception/tree_language_exceptions.py`](../../../src/hscaffold/model/extension/pack/tree/language/exception/tree_language_exceptions.py) | Added | [1-24](../../../src/hscaffold/model/extension/pack/tree/language/exception/tree_language_exceptions.py#L1) | +24 | −0 |
| [`src/hscaffold/model/extension/pack/tree/language/language.py`](../../../src/hscaffold/model/extension/pack/tree/language/language.py) | Added | [1-128](../../../src/hscaffold/model/extension/pack/tree/language/language.py#L1) | +128 | −0 |
| [`src/hscaffold/model/module/rule/.graphify/graph.svg`](../../../src/hscaffold/model/module/rule/.graphify/graph.svg) | Modified | 🔄 generated | +1 | −1 |
| [`src/hscaffold/model/module/rule/README.md`](../../../src/hscaffold/model/module/rule/README.md) | Modified | [40-44](../../../src/hscaffold/model/module/rule/README.md#L40), [96](../../../src/hscaffold/model/module/rule/README.md#L96), [153-154](../../../src/hscaffold/model/module/rule/README.md#L153), [272](../../../src/hscaffold/model/module/rule/README.md#L272), [429-432](../../../src/hscaffold/model/module/rule/README.md#L429) | +13 | −5 |
| [`src/hscaffold/model/module/rule/enforcer/enforcer.py`](../../../src/hscaffold/model/module/rule/enforcer/enforcer.py) | Modified | [207-208](../../../src/hscaffold/model/module/rule/enforcer/enforcer.py#L207), [211](../../../src/hscaffold/model/module/rule/enforcer/enforcer.py#L211) | +3 | −2 |
| [`src/hscaffold/model/module/rule/enums.py`](../../../src/hscaffold/model/module/rule/enums.py) | Modified | [19](../../../src/hscaffold/model/module/rule/enums.py#L19), [31](../../../src/hscaffold/model/module/rule/enums.py#L31) | +2 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +70149 | −68827 |
| [`src/hscaffold/module/rule/.graphify/graph.svg`](../../../src/hscaffold/module/rule/.graphify/graph.svg) | Modified | 🔄 generated | +11511 | −10179 |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | Modified | [158-160](../../../src/hscaffold/module/rule/README.md#L158), [204-205](../../../src/hscaffold/module/rule/README.md#L204), [247-325](../../../src/hscaffold/module/rule/README.md#L247), [507-535](../../../src/hscaffold/module/rule/README.md#L507), [604-610](../../../src/hscaffold/module/rule/README.md#L604) | +120 | −2 |
| [`src/hscaffold/module/rule/enforcer/enforcer.py`](../../../src/hscaffold/module/rule/enforcer/enforcer.py) | Modified | [29](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L29), [38](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L38), [49-54](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L49), [59](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L59), [63](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L63), [82](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L82), [462-463](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L462) | +13 | −2 |
| [`src/hscaffold/module/rule/structure/__init__.py`](../../../src/hscaffold/module/rule/structure/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/rule/structure/engine/__init__.py`](../../../src/hscaffold/module/rule/structure/engine/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/rule/structure/engine/engine.py`](../../../src/hscaffold/module/rule/structure/engine/engine.py) | Added | [1-37](../../../src/hscaffold/module/rule/structure/engine/engine.py#L1) | +37 | −0 |
| [`src/hscaffold/module/rule/structure/engine/sitter/__init__.py`](../../../src/hscaffold/module/rule/structure/engine/sitter/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/rule/structure/engine/sitter/sitter.py`](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py) | Added | [1-112](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py#L1) | +112 | −0 |
| [`src/hscaffold/module/rule/structure/language/__init__.py`](../../../src/hscaffold/module/rule/structure/language/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/rule/structure/language/language.py`](../../../src/hscaffold/module/rule/structure/language/language.py) | Added | [1-57](../../../src/hscaffold/module/rule/structure/language/language.py#L1) | +57 | −0 |
| [`src/hscaffold/module/rule/structure/structure.py`](../../../src/hscaffold/module/rule/structure/structure.py) | Added | [1-129](../../../src/hscaffold/module/rule/structure/structure.py#L1) | +129 | −0 |
| [`tests/extension/pack/python/tree/test_language.py`](../../../tests/extension/pack/python/tree/test_language.py) | Added | [1-21](../../../tests/extension/pack/python/tree/test_language.py#L1) | +21 | −0 |
| [`tests/extension/pack/typescript/tree/test_language.py`](../../../tests/extension/pack/typescript/tree/test_language.py) | Added | [1-27](../../../tests/extension/pack/typescript/tree/test_language.py#L1) | +27 | −0 |
| [`tests/model/extension/pack/tree/language/test_language.py`](../../../tests/model/extension/pack/tree/language/test_language.py) | Added | [1-116](../../../tests/model/extension/pack/tree/language/test_language.py#L1) | +116 | −0 |
| [`tests/model/module/rule/enforcer/test_structure.py`](../../../tests/model/module/rule/enforcer/test_structure.py) | Added | [1-80](../../../tests/model/module/rule/enforcer/test_structure.py#L1) | +80 | −0 |
| [`tests/model/module/rule/test_enums.py`](../../../tests/model/module/rule/test_enums.py) | Modified | [24](../../../tests/model/module/rule/test_enums.py#L24) | +1 | −0 |
| [`tests/module/rule/structure/engine/sitter/test_grammar.py`](../../../tests/module/rule/structure/engine/sitter/test_grammar.py) | Added | [1-87](../../../tests/module/rule/structure/engine/sitter/test_grammar.py#L1) | +87 | −0 |
| [`tests/module/rule/structure/engine/sitter/test_sitter.py`](../../../tests/module/rule/structure/engine/sitter/test_sitter.py) | Added | [1-119](../../../tests/module/rule/structure/engine/sitter/test_sitter.py#L1) | +119 | −0 |
| [`tests/module/rule/structure/engine/test_engine.py`](../../../tests/module/rule/structure/engine/test_engine.py) | Added | [1-38](../../../tests/module/rule/structure/engine/test_engine.py#L1) | +38 | −0 |
| [`tests/module/rule/structure/language/test_language.py`](../../../tests/module/rule/structure/language/test_language.py) | Added | [1-42](../../../tests/module/rule/structure/language/test_language.py#L1) | +42 | −0 |
| [`tests/module/rule/structure/language/test_lookup.py`](../../../tests/module/rule/structure/language/test_lookup.py) | Added | [1-36](../../../tests/module/rule/structure/language/test_lookup.py#L1) | +36 | −0 |
| [`tests/module/rule/structure/stand_in_engine.py`](../../../tests/module/rule/structure/stand_in_engine.py) | Added | [1-49](../../../tests/module/rule/structure/stand_in_engine.py#L1) | +49 | −0 |
| [`tests/module/rule/structure/test_check.py`](../../../tests/module/rule/structure/test_check.py) | Added | [1-141](../../../tests/module/rule/structure/test_check.py#L1) | +141 | −0 |
| [`tests/module/rule/structure/test_proof.py`](../../../tests/module/rule/structure/test_proof.py) | Added | [1-170](../../../tests/module/rule/structure/test_proof.py#L1) | +170 | −0 |
| [`tests/module/rule/structure/test_structure.py`](../../../tests/module/rule/structure/test_structure.py) | Added | [1-128](../../../tests/module/rule/structure/test_structure.py#L1) | +128 | −0 |
| [`tests/packaging/freeze/grammar/test_frozen.py`](../../../tests/packaging/freeze/grammar/test_frozen.py) | Added | [1-46](../../../tests/packaging/freeze/grammar/test_frozen.py#L1) | +46 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +73 | −0 |
| **53 files** | | | **+514118** | **−506037** |
<!-- /changes -->

- [`src/hscaffold/model/extension/pack/tree/`](../../../src/hscaffold/model/extension/pack/tree/language/language.py): the `TreeLanguage` model, its patterns as `ClassVar` strings ([`language.py:36-39`](../../../src/hscaffold/model/extension/pack/tree/language/language.py#L36-L39)), four validators from line 47 and their exceptions in [`tree_language_exceptions.py`](../../../src/hscaffold/model/extension/pack/tree/language/exception/tree_language_exceptions.py).
- [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py), [`python.py`](../../../src/hscaffold/extension/pack/python/python.py), [`typescript.py`](../../../src/hscaffold/extension/pack/typescript/typescript.py): the optional operation `tree_languages()` and the declared languages.
- [`src/hscaffold/model/module/rule/enums.py`](../../../src/hscaffold/model/module/rule/enums.py) and the model [`enforcer.py`](../../../src/hscaffold/model/module/rule/enforcer/enforcer.py): the new kind and its provability.
- [`src/hscaffold/module/rule/enforcer/enforcer.py`](../../../src/hscaffold/module/rule/enforcer/enforcer.py): the `structure` collaborator ([`line 49`](../../../src/hscaffold/module/rule/enforcer/enforcer.py#L49)), the dispatch and the wording of the refusal.
- [`src/hscaffold/module/rule/structure/`](../../../src/hscaffold/module/rule/structure/structure.py): the enforcer, the engine interface, the tree-sitter engine and the lookup of languages.
- [`packaging/freeze/freeze_setup.py`](../../../packaging/freeze/freeze_setup.py), [`pyproject.toml`](../../../pyproject.toml) ([line 9](../../../pyproject.toml#L9)), [`uv.lock`](../../../uv.lock): the three tree-sitter dependencies and the frozen grammars.
- [`packaging/README.md`](../../../packaging/README.md), lines [`83-87`](../../../packaging/README.md#L83-L87): step 2 now says the frozen build also carries the grammar modules the shipped packs name, found by `FreezeSetup.frozen_packages()` from `FreezeSetup.PACKS`. Its graph was redrawn.
- READMEs of [`extension/pack`](../../../src/hscaffold/extension/pack/README.md), its [Python](../../../src/hscaffold/extension/pack/python/README.md) and [TypeScript](../../../src/hscaffold/extension/pack/typescript/README.md) packs, [`module/rule`](../../../src/hscaffold/module/rule/README.md) and [`model/module/rule`](../../../src/hscaffold/model/module/rule/README.md), and the code graphs (`.graphify/graph.svg`): documentation of the above. The rule module's status note was left as develop has it.
- Tests: [`tests/module/rule/structure/`](../../../tests/module/rule/structure/test_structure.py) (engine, grammar, lookup, check, proof), [`tests/extension/pack/`](../../../tests/extension/pack/python/tree/test_language.py), [`tests/model/`](../../../tests/model/extension/pack/tree/language/test_language.py), [`test_enums.py`](../../../tests/model/module/rule/test_enums.py) (the one existing test edited, as the list of kinds gains `structure`) and [`test_frozen.py`](../../../tests/packaging/freeze/grammar/test_frozen.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/rule/structure tests/extension/pack tests/model/extension/pack/tree tests/packaging/freeze -n 2
uv run pytest tests/model/module/rule -n 2
```

The first runs the engine, the lookup, the two packs' languages and the frozen list. The second shows the existing rule tests still pass.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 19183 passed, 21 skipped.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt), [mypy](tests-evidences/mypy.txt): passed.
- [verdict](tests-evidences/verdict.json): passed; [harness tests](tests-evidences/pytest-harness.txt), [onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt).

## 🧐 Assumptions accepted

- Q15 is open: tree-sitter (0.25 Python binding, with `tree-sitter-python` and `tree-sitter-typescript`) is the engine, reached only through `SyntaxTreeEngine` and recorded as an assumption for the owner. It is the first family Q15 lists and all three packages are MIT.
- The two languages are Python and TypeScript, with TSX added because the same grammar package ships it.
- The query file format is tree-sitter's S-expression query, recorded as Proposed.
- A `.vue` file, or any suffix no pack declares, is reported as `enforcer-unrunnable` and never passes (BR-F7-06).
- `tree_languages()` is a non-abstract method of `LanguagePack` and not in `OPERATIONS`, so third-party packs written before it stay valid.
- K18: the person's approval of the plan change ("Yes, approve the T3.24 plan change") is taken as given, and [`PLAN.md`](PLAN.md) records the change.
- K18: the packaging graph was redrawn and matched the ticket's copy, so only [`packaging/README.md`](../../../packaging/README.md) was handed off.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/rule/README.md`](../../../src/hscaffold/module/rule/README.md) | Delete one of the two identical sections "Adding a rule from a draft" ([line 509](../../../src/hscaffold/module/rule/README.md#L509) and [line 537](../../../src/hscaffold/module/rule/README.md#L537)). |
| [`src/hscaffold/module/rule/structure/structure.py`](../../../src/hscaffold/module/rule/structure/structure.py), [`sitter.py`](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py), [`test_structure.py`](../../../tests/module/rule/structure/test_structure.py), [`test_sitter.py`](../../../tests/module/rule/structure/engine/sitter/test_sitter.py) | Each judged file runs `PackTreeLanguages.languages()` again, reloads the grammar and recompiles the query, and the backlog judges every covered file. Keep the languages once per `StructureEnforcer`, cache grammars and compiled queries per (language, query) in `TreeSitterEngine`, and test that the registry is read once across several files. |
| [`pyproject.toml`](../../../pyproject.toml), [`uv.lock`](../../../uv.lock) | `tree-sitter-python>=0.25` and `tree-sitter-typescript>=0.23` have no upper bound: give each one, as the binding has. |
| [`src/hscaffold/module/rule/structure/engine/sitter/sitter.py`](../../../src/hscaffold/module/rule/structure/engine/sitter/sitter.py), [`test_grammar.py`](../../../tests/module/rule/structure/engine/sitter/test_grammar.py) | `_grammar` catches every `Exception`: narrow it to `ImportError`, `AttributeError`, `TypeError` and `ValueError`, or say under `Notes:` why every failure becomes `SERuleEnforcerRunError`. |
| [`src/hscaffold/module/rule/structure/language/language.py`](../../../src/hscaffold/module/rule/structure/language/language.py), [`test_language.py`](../../../tests/module/rule/structure/language/test_language.py) | A third-party pack whose constructor or `tree_languages()` raises crashes the proof. Log a warning and skip that pack. |
| [`tests/packaging/freeze/grammar/test_frozen.py`](../../../tests/packaging/freeze/grammar/test_frozen.py) | It checks only the list of frozen packages: add a test that runs one structure enforcer in the real frozen build once the packaging CI job can build it. |
