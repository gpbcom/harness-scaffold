# 🎫 T3.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A project with no graphical interface gets no GUI template, and `spec new s` exits 2 and writes nothing (criteria 2 and 6 of [TICKET.md](TICKET.md), BR-F10-01).
- A bad `kind` or a device with no size that is not a default is refused, naming the key (criterion 3).
- An override of a screen template is kept when the templates are added again (criterion 4).
- One class per file, no module-level code, no `@classmethod`, folders of at most five files, models never log (the rules of [`AGENT.md`](../../../AGENT.md)).
- The planned names `--variant list` and the keys under `gui` are Proposed in UC-F10-01 and UC-F10-02 and are taken as written.
- Other tasks own other files, so a helper shared across the tests of one folder was not allowed (plan briefs).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Reader of the screen templates | `SpecScreenTemplate` subclasses `SpecPageTemplate` | A separate reader or a copy of the parsing | The base constructor sets a logger that is replaced |
| [📜 D2](#d2) | Choosing the template when checking | Fewest findings among the template and its alternatives | A page marker or title, or one merged heading set | The page check runs once per candidate |
| [📜 D3](#d3) | Where the check alternatives are built | A private `_alternatives` in `SpecCheck` | Logic in `SpecScreenTemplate`, or `_templates` returning both | The helper changes the dict it is given |
| [📜 D4](#d4) | Variant conversion | Validator builds `SpecPageVariant`, message lists the enum | Compare with a hard-coded `list`, or Pydantic's enum validation | One join per failure |
| [📜 D5](#d5) | Where the variant request is built | `model_validate` on a dict | Convert by hand in `creation.py` | A dict literal |
| [📜 D6](#d6) | Screen kind with no interface | `kind_for` refuses before owner checks and lock | Refuse later | Other kinds unchanged, the screen kind refused early |
| [📜 D7](#d7) | Unknown `gui.capture` and `gui.adopt` keys | Refused as unknown keys | Placeholder fields | A generic message |
| [📜 D8](#d8) | Picture sections | One `PictureConfig` base, subclasses override `SECTION` | One validator per subclass | Subclass tests repeat about 40 lines |
| [📜 D9](#d9) | Default devices and states | `default_factory` and a `DEFAULT_STATES` constant | `None` with a validator, or a module constant | Defaults built at each call |
| [📜 D10](#d10) | Device name errors | `validate_size` raises the name error itself | Pass bad names to the base | The check lives in the size validator |
| [📜 D11](#d11) | Duplicate interface names | Before-validator on raw dicts and models | `model_validator(mode="after")` | A broken interface is left to its own errors |
| [📜 D12](#d12) | Install of GUI templates | Given to the renderer only when declared | Always load both sets | A second template list in `render` |
| [📜 D13](#d13) | Batch with a variant | Refused before the lock | Ignored or merged into each item | Stricter |
| [📜 D14](#d14) | Where the documentation of `gui` lives | Existing READMEs, targeted rows and sections | A README for `interface/` or a rewrite | Longer pages |
| [📜 D15](#d15) | Test layout for variants | Sub-folder `tests/command/spec/variant/` | Merge into `test_new.py` or exempt the folder | The done-when path differs |
| [📜 D16](#d16) | Test style | Real objects, parametrised tables, private helpers per file | One test per case, shared `helpers.py`, mocks | Some duplication |

## <a id="d1"></a>📜 D1: Reader of the screen templates

**Chosen:** `SpecScreenTemplate` extends `SpecPageTemplate` and overrides `SECTION` · **Where:** [`src/hscaffold/module/spec/screen/screen.py:17`](../../../src/hscaffold/module/spec/screen/screen.py#L17) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | Reuses the entry validation, the override and section checks | The base constructor sets a logger, replaced at [`screen.py:45`](../../../src/hscaffold/module/spec/screen/screen.py#L45) |
| Separate reader class | No inherited constructor | Would copy the entry parsing; classes sharing public method names must share a base class ([`AGENT.md`](../../../AGENT.md)) |

**Trade-off:** a small logger replacement for no duplicated logic.

**Revisit when:** the base constructor takes the logger.

## <a id="d2"></a>📜 D2: Choosing the template when checking

**Chosen:** judge a page against the template then each alternative and keep the fewest findings, the first on a tie · **Where:** [`src/hscaffold/module/spec/check/structure/page/section.py:158-163`](../../../src/hscaffold/module/spec/check/structure/page/section.py#L158-L163) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Best fit | A page names no template, so no new marker is needed | Runs the page check once per candidate |
| A marker or the title | Exact | Needs a new marker in every page |
| One merged heading set | One pass | Would accept a mix of the screen and the list headings |

**Trade-off:** extra passes over a page, only for the screen kind when an interface is declared.

**Revisit when:** pages carry the id of their template.

## <a id="d3"></a>📜 D3: Where the check alternatives are built

**Chosen:** a private `_alternatives` in `SpecCheck` · **Where:** [`src/hscaffold/module/spec/check/check.py:95`](../../../src/hscaffold/module/spec/check/check.py#L95) · **Source:** K14, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `_alternatives` | `_templates` and the public API stay unchanged; the change stays in the allowed files | It changes the `templates` dict it is given |
| GUI logic in `SpecScreenTemplate` | Closer to the screen code | Outside the files of the task |
| `_templates` returns both | No mutation | Changes its signature |

**Trade-off:** a mutation, recorded as a follow-up.

**Revisit when:** `_templates` is next touched.

## <a id="d4"></a>📜 D4: Variant conversion

**Chosen:** the validator calls `SpecPageVariant(...)`, catches `ValueError` and raises `SESpecPageRequestInvalidVariant` from it, listing the accepted values · **Where:** [`src/hscaffold/model/module/spec/page/request.py:119`](../../../src/hscaffold/model/module/spec/page/request.py#L119) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Validator with enum | The message stays right when members are added; the model's own exception family | A join on each failure |
| Hard-coded `list` | Short | Drifts from the enum |
| Pydantic's enum validation | No code | Not the model's own exception, which [`AGENT.md`](../../../AGENT.md) asks for each field |

**Trade-off:** a little code for a message built from the enum.

**Revisit when:** a second variant arrives.

## <a id="d5"></a>📜 D5: Where the variant request is built

**Chosen:** `SpecPageRequest.model_validate` on a dict · **Where:** [`src/hscaffold/module/spec/page/creation.py:313`](../../../src/hscaffold/module/spec/page/creation.py#L313) · **Source:** K12, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | The model refuses unknown variants once | A dict literal |
| Convert by hand | Typed call | Duplicates the validator; mypy rejects a `str` in the constructor |

**Trade-off:** an untyped dict for one source of truth.

**Revisit when:** the command passes the enum itself.

## <a id="d6"></a>📜 D6: Screen kind with no interface

**Chosen:** `create_all` calls `kind_for` before the owner folder and the lock · **Where:** [`src/hscaffold/module/spec/page/creation.py:461`](../../../src/hscaffold/module/spec/page/creation.py#L461) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Early refusal | Criterion 6 holds: exit 2, no file | Capability refused before owner problems are reported |
| A subclass of the flow for screens | Separation | Duplicates the flow |

**Trade-off:** the capability error wins over an owner error.

**Revisit when:** the owner asks that terminal screens stay creatable (follow-up in [EXPLAIN.md](EXPLAIN.md)).

## <a id="d7"></a>📜 D7: Unknown `gui.capture` and `gui.adopt` keys

**Chosen:** refused by the unknown-key check, documented in the README · **Where:** [`src/hscaffold/model/core/config/interface/gui/config.py`](../../../src/hscaffold/model/core/config/interface/gui/config.py) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse as unknown | No dead field or new exception; conservative (TKT-8) | A generic message; a file written from E-F10-01 fails |
| Placeholder fields | Accepts the spec's keys | Dead fields before T3.11 and P7 |

**Trade-off:** the reader must read the README to learn why.

**Revisit when:** T3.11 or P7 read these keys.

## <a id="d8"></a>📜 D8: Picture sections

**Chosen:** `PictureConfig` builds its refusal from `cls.SECTION`; `MockupConfig` and `ScreenshotConfig` override only `SECTION` · **Where:** [`src/hscaffold/model/core/config/interface/picture/config.py:34`](../../../src/hscaffold/model/core/config/interface/picture/config.py#L34) · **Source:** K08, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared base | One validator and one exception family | The base itself reports section `gui` |
| One validator per subclass | Explicit | Duplicated validation |

**Trade-off:** the tests repeat about 40 lines per subclass to keep one test class per file.

**Revisit when:** a third picture kind appears.

## <a id="d9"></a>📜 D9: Default devices and states

**Chosen:** `default_factory` lambdas, and a `DEFAULT_STATES` `ClassVar` copied by the factory and the validator · **Where:** [`src/hscaffold/model/core/config/interface/config.py:49`](../../../src/hscaffold/model/core/config/interface/config.py#L49), [`gui/config.py:41`](../../../src/hscaffold/model/core/config/interface/gui/config.py#L41) · **Source:** K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Factory and constant | Typed fields, no module-level code, no shared mutable list | Built at each call |
| `None` plus a validator | Simple | The field would no longer be typed as a list |
| Module constant | Short | Forbidden by the module-level-code rule |

**Trade-off:** none worth noting.

**Revisit when:** the defaults move into the catalogue.

## <a id="d10"></a>📜 D10: Device name errors

**Chosen:** `validate_size` raises `SEDeviceConfigInvalidName` itself when a name key is present but invalid, and `scale_factor` also refuses `nan` and `inf` · **Where:** [`src/hscaffold/model/core/config/interface/device/config.py:59`](../../../src/hscaffold/model/core/config/interface/device/config.py#L59) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Raise in `validate_size` | The tests expect `InvalidName` for `5`, `''` or `my phone`, which the base would refuse as a missing key first | Departs from the brief, which passed them through |
| Pass to the base | As briefed | Wrong error for the person |

**Trade-off:** a missing name key still goes to the base. The `nan` and `inf` refusal is the conservative option, since neither is a valid pixel ratio.

**Revisit when:** the base reports names in its own order.

## <a id="d11"></a>📜 D11: Duplicate interface names

**Chosen:** a before-validator on raw dicts and `InterfaceConfig` instances · **Where:** [`src/hscaffold/model/core/config/interface/gui/config.py:54`](../../../src/hscaffold/model/core/config/interface/gui/config.py#L54) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Before | Raises `SEGuiConfigInvalidInterfaces` naming the repeat | A missing or invalid name is left to `InterfaceConfig` |
| After-validator | Works on built models | Would not run when an item already failed |

**Trade-off:** one more path through raw input.

**Revisit when:** another cross-interface rule is added.

## <a id="d12"></a>📜 D12: Install of GUI templates

**Chosen:** the screen templates are given to the renderer only when entries are declared · **Where:** [`src/hscaffold/module/spec/folder/folder.py:234-238`](../../../src/hscaffold/module/spec/folder/folder.py#L234-L238) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Only when declared | No GUI template loaded without an interface (criterion 2) | A second template list in `render` |
| Always both sets | Simpler | Loads what is never used |

A related choice: `SpecFolder.screen` is always a new `SpecScreenTemplate()`, so the constructor signature is unchanged but tests cannot inject one. The report line is printed before the up-to-date return, so it shows on every run ([`folder.py:288`](../../../src/hscaffold/module/spec/folder/folder.py#L288)).

**Trade-off:** no injection point.

**Revisit when:** a test needs a custom screen set.

## <a id="d13"></a>📜 D13: Batch with a variant

**Chosen:** `_requests` raises when a variant comes with a batch · **Where:** [`src/hscaffold/module/spec/page/creation.py:299`](../../../src/hscaffold/module/spec/page/creation.py#L299) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | Conservative; the message says to write it in each object | Stricter |
| Ignore | Lenient | Hides a mistake |
| Merge into each object | Convenient | Overrides what a batch item says |

**Trade-off:** a refused call the person fixes at once.

**Revisit when:** batches commonly hold only screens.

## <a id="d14"></a>📜 D14: Documentation of `gui`

**Chosen:** targeted rows and sections in the existing READMEs (`core/config`, `conf`, `module/spec`, `command`), with the T3.09 sentence in the Overview of `core/config` so a merge with T3.26 stays clean · **Where:** [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md), [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) · **Source:** K15, K16, K17, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the pages | One place for the `harness.yaml` keys; keeps links and prose | The pages grow (that of `module/spec` is 78 KB) |
| A README for `interface/` | Local | Splits the keys from their section |
| Rewrite from the template | Uniform | Loses existing content |

K16 first noted that `spec new` did not pass the variant; the review found this false, since [`spec.py:126-151`](../../../src/hscaffold/command/spec/spec.py#L126-L151) passes it, and the README now says so.

**Trade-off:** longer pages.

**Revisit when:** the README check (TKT-29) asks for a split.

## <a id="d15"></a>📜 D15: Test layout for variants

**Chosen:** [`tests/command/spec/variant/test_variant.py`](../../../tests/command/spec/variant/test_variant.py) in a new sub-folder · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folder | Keeps the five-file limit without touching other tasks' files | The done-when pytest path differs from the brief |
| Merge into `test_new.py` | Fewer files | Owned by another task |
| Exempt the folder | None | Design fixes beat exemptions (project memory) |

**Trade-off:** a path to remember.

**Revisit when:** `tests/command/spec/` is reorganised.

## <a id="d16"></a>📜 D16: Test style

**Chosen:** real objects (real `HarnessConfig`, the shipped catalogue, the Typer app through `ErrorReport.guard`), parametrised tables per behaviour, and private helpers inside each file, as in [`test_folder.py`](../../../tests/module/spec/screen/test_folder.py) and [`test_creation.py`](../../../tests/module/spec/screen/test_creation.py) · **Source:** K01 to K06

| Option | For | Against |
| --- | --- | --- |
| ✅ As chosen | Follows "prefer real things to mocks" in [`AGENT.md`](../../../AGENT.md); the plan forbade a shared `helpers.py` | Duplication; a failure names a row, not a test; tests depend on the shipped catalogue having kind `s` |
| One test per case | Failures named | More code |
| Mocks or built `SpecKind` | Isolated | Against the repository rule |

Bad kinds are tested through `SEInterfaceConfigInvalidKind` with its cause prefix and the three kinds in its action, which pins criterion 3 tighter ([`test_config.py`](../../../tests/model/core/config/interface/test_config.py)). The screen check is tested end to end through `CheckProject.run`, filtered to the `sections` findings ([`test_check.py`](../../../tests/module/spec/screen/test_check.py)). `GuiConfig`'s round-trip asserts keys and `validate(dump) == config` without pinning the dumped interfaces.

**Trade-off:** some duplication for isolation between tasks.

**Revisit when:** one task owns the whole folder.

## 🧐 Assumptions behind the choices

None.
