# 🎫 T2.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One class per file, nothing at module level but imports and classes, and no `@classmethod` in `src/` ([`AGENT.md`](../../../AGENT.md)).
- A pack imports the engine's interfaces and never another pack, and the contract suite must pass ([TICKET.md](TICKET.md), AC 10).
- Three toolchains `default`, `npm`, `jest`, and the generated project passes its commands on three systems (AC 2 to 6, NFR-PLAT-09).
- CI minutes are budgeted by the scope job (D42).
- The pack adds no new dependency to the engine, which the settings and scanner choices respect.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | CI job scope | Follows the scope job | Fixed three-system matrix | A PR runs on Linux only |
| [📜 D2](#d2) | Playwright port clash | One process for generated projects | One port per project | Slower step |
| [📜 D3](#d3) | Tool versions | TypeScript 5.9, ESLint 9, Vite 7, Vitest 3 | Latest majors | Later bump |
| [📜 D4](#d4) | Command tables | ClassVar tables, jest reuses pnpm | match/case, dict of dicts | Jest on pnpm in this ticket |
| [📜 D5](#d5) | `checks_of` | Filter the default commands | A second table | Small filtering per call |
| [📜 D6](#d6) | ESLint settings | Own tokenizer | Regex, node evaluation | Regex literals ignored |
| [📜 D7](#d7) | tsconfig settings | Own blanking pass then `json.loads` | json5 dependency | Two scanners |
| [📜 D8](#d8) | Prettier lines | YAML key nodes | Text search, custom scanner | Composes twice |
| [📜 D9](#d9) | Code item scanner | Own tokenizer and regexes | tree-sitter, raw regexes | Nested templates approximated |
| [📜 D10](#d10) | Tokenizer result and `.vue` | Tuple, blank outside `<script>` | Result class, block extraction | Less self-describing tuple |
| [📜 D11](#d11) | Pack helpers | Public attributes, three recognition helpers | Underscore attributes | Helpers built once |
| [📜 D12](#d12) | Skeleton details | RelativePath checker, order-stable dedupe | Own path rules | Dependency on the models helper |
| [📜 D13](#d13) | Templates | Playwright on `vite preview`, `.cjs` override in ESLint | Dev server, ignore the file | `npm run build` first |
| [📜 D14](#d14) | Tests | Contract checks as explicit tests, tables and samples as test-class constants | Shared parametrisation, conftest | Duplicated lines and generic contract run |
| [📜 D15](#d15) | Node tools in the generated-project test | Check once, fail | Skip | Fails without Node |

## <a id="d1"></a>📜 D1: Scope of the CI job

**Chosen:** `needs: scope`, `if` code changed, matrix from `fromJSON(systems)` · **Where:** [`.github/workflows/ci.yml:187-196`](../../../.github/workflows/ci.yml#L187-L196) · **Source:** K12 first, then review round 1 fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Follow the scope | Linux only on a PR, three systems at night, at a release and on `full-matrix`; D42 | AC 2 is judged by CI runs that are not on every PR |
| Fixed three-system matrix, independent of scope | The brief and NFR-PLAT-09 met on every run | More minutes, against D42 |

**Trade-off:** a PR does not run macOS and Windows. A test now guards it ([`tests/ci/workflows/test_ci_workflow.py:161-175`](../../../tests/ci/workflows/test_ci_workflow.py#L161-L175)).

**Revisit when:** the budget of D42 changes, or a Windows-only break reaches `develop`.

## <a id="d2"></a>📜 D2: Port clash of the generated projects

**Chosen:** run them in one process with `-p no:xdist` · **Where:** [`.github/workflows/ci.yml:215-218`](../../../.github/workflows/ci.yml#L215-L218) · **Source:** review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ One process, own CI step | No change to templates or the test helper; the other pack tests stay on `-n 2` | The three projects run one after another |
| One port per project | Parallel | Changes [`src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl`](../../../src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl) and [`tests/packs/typescript/generated_projects/generated_project.py`](../../../tests/packs/typescript/generated_projects/generated_project.py) |

**Trade-off:** a slower step for no change outside the workflow.

**Revisit when:** the step's duration becomes the slowest of the job.

## <a id="d3"></a>📜 D3: Pinned tool versions

**Chosen:** TypeScript 5.9.3, ESLint 9.39.5, Vite 7.3.8, Vitest 3.2.7 · **Where:** [`src/hscaffold/packs/typescript/templates/vitest/package.json.tpl:14-22`](../../../src/hscaffold/packs/typescript/templates/vitest/package.json.tpl#L14-L22) and [`src/hscaffold/packs/typescript/templates/jest/package.json.tpl`](../../../src/hscaffold/packs/typescript/templates/jest/package.json.tpl) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Older majors | typescript-eslint 8.75.0 and ts-jest 29.4.15 accept TypeScript only below 6.1 and below 7: this is the set that installs and passes together | They will need a bump |
| TypeScript 7, ESLint 10, Vite 8, Vitest 5 (latest on npm) | Newest | The pinned typescript-eslint and ts-jest refuse them |

**Trade-off:** a project generated now is not on the newest majors.

**Revisit when:** typescript-eslint and ts-jest accept TypeScript 6 and later.

## <a id="d4"></a>📜 D4: Command tables

**Chosen:** tuples as ClassVars, one `TABLES` dict by toolchain name, jest reusing the pnpm table · **Where:** [`src/hscaffold/packs/typescript/toolchains/toolchain.py:46-76`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L46-L76) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Tuples and one lookup | One branch for an unknown name; no duplicated jest table; immutable data | Jest runs on pnpm commands, so the README says so |
| `match`/`case` on the name | AGENT.md prefers it for enums | More branches |
| A dict of dicts, as in PythonPack | Same shape as the Python pack | Not stated why it lost |

**Trade-off:** if the owner decides jest runs on npm, the table changes (the `npm` and `jest` toolchains are Proposed in D39).

**Revisit when:** the owner confirms the toolchains.

## <a id="d5"></a>📜 D5: Checks derived from the default commands

**Chosen:** `checks_of` filters `commands_of('default')` by `CHECK_NAMES`, with a private `_counts` helper using `fnmatchcase` and a `node_modules` test · **Where:** [`src/hscaffold/packs/typescript/toolchains/toolchain.py:99-122`](../../../src/hscaffold/packs/typescript/toolchains/toolchain.py#L99-L122) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter | Checks stay equal to lint, typecheck and test; no duplicated data; case-sensitive matching | A little work per call |
| A second table | Direct | Two tables to keep equal |
| Inline logic or regexes | Fewer helpers | Longer `checks_of` |

**Trade-off:** filtering on each call. **Revisit when:** checks must differ from the default commands.

## <a id="d6"></a>📜 D6: Reading ESLint settings

**Chosen:** a single-pass tokenizer, then a walk of the `rules` object at depth 1 · **Where:** [`src/hscaffold/packs/typescript/settings/setting_eslint.py:78`](../../../src/hscaffold/packs/typescript/settings/setting_eslint.py#L78) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Tokenizer | Robust to comments and strings, bracket errors with lines | Ignores regex literals and spreads |
| Regex over the text | Short | Not robust to comments and strings |
| Evaluate the config with node | Exact | Needs Node to read a setting |

An unclosed bracket reports the outermost opener ([`src/hscaffold/packs/typescript/settings/setting_eslint.py:133`](../../../src/hscaffold/packs/typescript/settings/setting_eslint.py#L133)), which matches the test and the brief.

**Trade-off:** configs using spreads give fewer rules. **Revisit when:** a real config's rules go missing.

## <a id="d7"></a>📜 D7: Reading tsconfig

**Chosen:** blank comments and trailing commas in one string-aware pass, then `json.loads`, then a second scan for each option's line · **Where:** [`src/hscaffold/packs/typescript/settings/setting_tsconfig.py:36`](../../../src/hscaffold/packs/typescript/settings/setting_tsconfig.py#L36) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Own passes | No new dependency; exact line numbers | Two hand-written scanners |
| `json5` or `commentjson` | Less code | A new dependency |
| Regex stripping | Short | Not string-aware |

**Trade-off:** more code to maintain. **Revisit when:** a parser dependency is accepted for the engine.

## <a id="d8"></a>📜 D8: Reading Prettier settings

**Chosen:** lines from `yaml.compose` key nodes, values from `yaml.safe_load` · **Where:** [`src/hscaffold/packs/typescript/settings/setting_prettier.py:62`](../../../src/hscaffold/packs/typescript/settings/setting_prettier.py#L62) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ YAML nodes | Exact lines for JSON and YAML, no custom parser | Composes the document twice |
| Search the text for each key | Simple | Not exact |
| Custom scanner | Control | More code |

**Trade-off:** double parse of a small file. **Revisit when:** large Prettier configs are slow.

## <a id="d9"></a>📜 D9: Scanning code items

**Chosen:** a hand-written tokenizer that blanks comments and literals but keeps newlines, then ClassVar regexes · **Where:** [`src/hscaffold/packs/typescript/code_items/code_item_scanner.py:129`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L129) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Tokenizer and regexes | No new dependency; offsets and lines equal the source | Nested template literals only approximated; JSX apostrophes (follow-up) |
| tree-sitter | A real parser | A new dependency |
| Regexes on the raw text | Short | Match inside comments and strings |

Methods are skipped by testing whether a name lies inside a class body ([`:240`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L240), [`:258`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L258)), and items are sorted by name offset with `operator.itemgetter(0)`, avoiding a lambda ([`:316`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L316)).

**Trade-off:** exotic syntax and `.tsx` text with apostrophes are misread. **Revisit when:** the follow-up on `.tsx` is taken.

## <a id="d10"></a>📜 D10: Tokenizer result and `.vue` files

**Chosen:** the tokenizer returns a tuple, and for `.vue` everything outside `<script>` is replaced by spaces · **Where:** [`src/hscaffold/packs/typescript/code_items/code_item_scanner.py:129`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L129), [`:200`](../../../src/hscaffold/packs/typescript/code_items/code_item_scanner.py#L200) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Tuple; blank outside script | One class per file, no new exception file; lines stay correct without offset arithmetic | Tuple is less self-describing; a text copy the size of the file |
| Result class or an `SE` exception | Self-describing | One more class file or exception file |
| Extract blocks and add an offset | Smaller text | Offset arithmetic |

**Trade-off:** readability of the tuple. **Revisit when:** the tokenizer returns more than three values.

## <a id="d11"></a>📜 D11: Shape of the pack facade

**Chosen:** helpers as public attributes built without a logger, recognition split into `_owned_folders`, `_lock_manager` and `_field_manager` · **Where:** [`src/hscaffold/packs/typescript/typescript_pack.py:111-125`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L111-L125), [`:132-190`](../../../src/hscaffold/packs/typescript/typescript_pack.py#L132-L190) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Public attributes | One instance each; each helper makes its own logger | Public names |
| Underscore attributes | Hides them | Banned by AGENT.md |
| Build helpers on each call | No state | Rebuilt per call |

**Trade-off:** more small methods, each logging. **Revisit when:** the helpers need the pack's logger.

## <a id="d12"></a>📜 D12: Skeleton folder checks and repeats

**Chosen:** `RelativePath` checker with a private `_clean_folder`, and a `seen` list in `files_of` · **Where:** [`src/hscaffold/packs/typescript/skeletons/skeleton.py:71-97`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L71-L97), [`:128-134`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L128-L134) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared checker, `seen` list | One definition of a relative path; order kept; explicit | Dependency on the models helper; slightly longer |
| Own path rules, or PythonPack's inline loop | No dependency | A second definition |
| `dict.fromkeys` or a set | Short | A set loses order |

**Trade-off:** coupling to the helper. **Revisit when:** the path rules change.

## <a id="d13"></a>📜 D13: Template choices

**Chosen:** Playwright serves `vite preview --port 4173 --strictPort` from `dist/`, and `eslint.config.js` treats `*.cjs` as CommonJS · **Where:** [`src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl:5-10`](../../../src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl#L5-L10), [`src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl:9-12`](../../../src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl#L9-L12) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Preview and a `.cjs` override | One config for the three toolchains, tests what ships; `jest.config.cjs` lints without leaving lint | `npm run build` must run first; override unused for vitest |
| Per-package-manager command, or vite dev server | No build needed | Not one shared config, not what ships |
| Ignore `jest.config.cjs`, disable `no-undef`, or write the jest config as ESM or TS | Simpler ESLint | Drops a file from lint, weaker rule, or departs from the brief |

**Trade-off:** the build precedes Playwright. **Revisit when:** the port clash of [D2](#d2) is solved by a per-project port.

## <a id="d14"></a>📜 D14: Test organisation

**Chosen:** the contract checks are explicit tests on `TypeScriptPack`, the config built inside each class, tables and samples as ClassVars where the scanner allows · **Where:** [`tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py:35`](../../../tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py#L35), [`tests/packs/typescript/code_items/test_code_item_scanner.py:15`](../../../tests/packs/typescript/code_items/test_code_item_scanner.py#L15) · **Source:** K02 to K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit tests, local setup | A failing check is named in this folder; a hand-off without `conftest.py` is accepted; tests stay on the public interface | Duplicates the generic contract run and a few lines across two classes; helpers have no direct coverage from the pack files |
| Rely on `tests/contracts/language_packs` or its fixtures | No duplication | Fixtures not visible from this folder |
| `conftest.py` fixture | Written once | Refused by the hand-off |

Open point: K05 first reported using one `harness_config` fixture in `conftest.py`, then reported none; the diff has no `conftest.py` in that folder. The review also notes `test_toolchain.py` keeps its tables at module level ([`tests/packs/typescript/toolchains/test_toolchain.py:14-50`](../../../tests/packs/typescript/toolchains/test_toolchain.py#L14-L50)), which K04's file avoids.

**Trade-off:** duplication for standalone files. **Revisit when:** a shared conftest is accepted by the hand-off.

## <a id="d15"></a>📜 D15: Missing Node tools in the generated-project test

**Chosen:** check the tools once up front and fail with the tool's name; identify the test step by `is` on one command list · **Where:** [`tests/packs/typescript/generated_projects/test_generated_project.py:55`](../../../tests/packs/typescript/generated_projects/test_generated_project.py#L55), [`:75`](../../../tests/packs/typescript/generated_projects/test_generated_project.py#L75) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One up-front check | Fails before the long install; the brief wants fail over skip when the variable is 1 | Needs Node when the variable is 1 |
| Check before each command, or skip | Finer or lenient | Slower failure, or hides a missing tool |
| Equal-list comparison | Plain | A wrong match if another command had equal arguments |

**Trade-off:** none locally unless `HSCAFFOLD_NODE_PROJECTS=1`, so no evidence of a run is saved (follow-up). **Revisit when:** the evidence is saved.

## 🧐 Assumptions behind the choices

- AC 2 is judged by the nightly, release and `full-matrix` runs, and a PR runs on Linux only: supports [D1](#d1).
