# 🎫 T2.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Two toolchains, `default` first, and the five commands of each ([D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [REQ-T02-05](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)).
- A generated project passes its five commands for each toolchain ([REQ-T02-02](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)).
- The commands pass on Windows, macOS and Linux, judged by CI ([Platforms](../../specs/05-non-functional/platforms.md)).
- `skeleton(config, folders)` takes no toolchain, and `HarnessConfig` holds no `{id, toolchain}` entry yet ([`python.py:142-152`](../../../src/hscaffold/packs/python/python.py#L142-L152)).
- AGENT.md: nothing at module level but classes, so data is `ClassVar`s, and files that are not Python are kebab-case.
- Q1 (the Python version) is open, and the project name may be any string of 1 to 100 characters (E-F1-01).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | The `[project] name` of the generated pyproject | Fixed `generated-project` | The pack supplies a normalised name | The generated file does not carry the project's name |
| [📜 D2](#d2) | Which toolchain the skeleton uses | `skeleton()` is `default`, plus `toolchain_skeleton()` | Add a toolchain argument to the interface | An extra public method, to be removed later |
| [📜 D3](#d3) | Where the toolchain data lives | `ClassVar`s of the pack | A YAML catalogue in the pack's folder | A code change to add a variant |
| [📜 D4](#d4) | How the generated project is tested | Parametrise one test over two names | A separate test for the awkward name | None beyond more runs |
| [📜 D5](#d5) | CI and Poetry | Install Poetry with `pipx`, fail when missing under `CI` | Skip the Poetry cases | A longer job |
| [📜 D6](#d6) | The Python version of the templates | `3.11`, written in each template | One shared value | Six places to change |
| [📜 D7](#d7) | Cost class of the commands | `install`, `typecheck`, `test` heavy | All light | Slow commands count as heavy |

## <a id="d1"></a>📜 D1: The `[project] name` of the generated pyproject

**Chosen:** a fixed `generated-project` · **Where:** [`pyproject-default.toml.tpl:2`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl#L2) and [`pyproject-poetry.toml.tpl:2`](../../../src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl#L2) · **Source:** task FIX-K07+K06+K04+K09, after the round 1 blocking finding

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixed name | Valid PEP 508 and TOML for every name of 1 to 100 characters. No change to `python.py` or the renderer. Neither toolchain builds the project, so the name is never published | The file no longer carries the project's own name |
| The pack supplies a normalised distribution name | Keeps a name close to the project's | Needs a new method and a normalisation rule the specifications do not state |
| Escape and normalise in the template | Keeps the template as the one place | The renderer substitutes only values of the configuration, so it cannot escape or normalise |

**Trade-off:** the project name appears only in the package folder, derived by [`package_name()`](../../../src/hscaffold/packs/python/python.py#L308-L326). That is the price of not inventing a rule.

**Revisit when:** a toolchain builds or publishes the generated project, or a specification fixes a distribution-name rule.

## <a id="d2"></a>📜 D2: Which toolchain the skeleton uses

**Chosen:** `skeleton()` calls `toolchain_skeleton(..., "default")` · **Where:** [`python.py:142-195`](../../../src/hscaffold/packs/python/python.py#L142-L195) · **Source:** PLAN.md, and the review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `default` in `skeleton()`, public `toolchain_skeleton()` | Meets REQ-T02-05 criterion 2 (default when none is chosen). The tests reach the `poetry` skeleton | The interface has one extra public method |
| Add a toolchain argument to `skeleton()` | One method | Changes the interface of T2.01, which the other packs share |

**Trade-off:** the configured toolchain does not reach the skeleton yet.

**Revisit when:** T2.06 adds the `{id, toolchain}` entry to `HarnessConfig`. T2.06 and T2.07 should then make `skeleton()` read it.

## <a id="d3"></a>📜 D3: Where the toolchain data lives

**Chosen:** `ClassVar`s · **Where:** [`python.py:52-81`](../../../src/hscaffold/packs/python/python.py#L52-L81) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar`s | The AI adapters keep their data this way. Nothing at module level | Adding a variant is a code change, against REQ-T02-05 |
| A catalogue in the pack's folder | Adding a variant needs no code | AGENT.md says data goes in YAML catalogues, and it needs a loader this ticket does not have. The plan left the question to review |

**Trade-off:** hard-coded data, kept by review (AGENT.md).

**Revisit when:** T2.03 adds the TypeScript toolchains.

## <a id="d4"></a>📜 D4: How the generated project is tested

**Chosen:** parametrise the five-commands test over `demo` and `My "Shop" \ Ltd`, and generate into a folder named `generated` · **Where:** [`test_generated_project.py:70-75`](../../../tests/packs/python/python/test_generated_project.py#L70-L75) · **Source:** task FIX-K07+K06+K04+K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrise | The same assertions cover both names. The folder name no longer depends on the project name | Four real installs instead of two |
| A separate test for the awkward name | Explicit | Repeats the assertions |

**Trade-off:** more minutes of CI, for a case that failed in round 1.

**Revisit when:** the 20-minute job timeout is near (see the follow-ups of [EXPLAIN.md](EXPLAIN.md)).

## <a id="d5"></a>📜 D5: CI and Poetry

**Chosen:** `pipx install poetry` in the `checks` job, and a failure rather than a skip under `CI` · **Where:** [`ci.yml:126-127`](../../../.github/workflows/ci.yml#L126-L127), [`test_generated_project.py:81-83`](../../../tests/packs/python/python/test_generated_project.py#L81-L83) · **Source:** PLAN.md (K08)

| Option | For | Against |
| --- | --- | --- |
| ✅ Install and fail when missing | The `poetry` toolchain is judged on every system, as NFR-PLAT-09 asks. CI never skips it silently | One more step, and Poetry uses the Python on PATH |
| Skip the Poetry cases | No CI change | The toolchain would never be shown to work |

**Trade-off:** a longer job. The local run skips the Poetry cases, so the evidence shows the `default` toolchain only.

**Revisit when:** the nightly Windows and macOS runs pick the wrong Python.

## <a id="d6"></a>📜 D6: The Python version of the templates

**Chosen:** `3.11` written in each template, six times · **Where:** [`pyproject-default.toml.tpl:4`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl#L4), [`:16`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl#L16), [`:22`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl#L22) and the same lines of the Poetry one · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ A literal in each template | Q1 is open, and 3.11 is the lowest version the engine supports, the conservative choice (TKT-8). The renderer substitutes only configuration values | Six places change together |
| One value in one place | One edit when Q1 is answered | The renderer has no value to give it. Not shown possible here, so this is an open point |

**Trade-off:** a manual change in six lines.

**Revisit when:** Q1 is answered.

## <a id="d7"></a>📜 D7: Cost class of the commands

**Chosen:** `install`, `typecheck` and `test` heavy, `format` and `lint` light · **Where:** [`python.py:72`](../../../src/hscaffold/packs/python/python.py#L72) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Three heavy | BR-F5-09 classifies no command, so the conservative choice protects a machine that must not be saturated | May serialise work that could run at once |
| All light | Faster scheduling | Risks saturating the machine |

**Trade-off:** slower scheduling for safety.

**Revisit when:** BR-F5-09 or a measurement classifies the commands. No measurement was made in this ticket.

## 🧐 Assumptions behind the choices

- The generated project's `[project] name` is the fixed `generated-project`, since neither toolchain builds it: supports [D1](#d1).
- The Python version is the lowest the engine supports, while Q1 is open: supports [D6](#d6).
- `HarnessConfig` holds no toolchain entry until T2.06: supports [D2](#d2).
