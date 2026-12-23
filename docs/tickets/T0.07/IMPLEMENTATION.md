# 🎫 T0.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The registry finds first-party and third-party packs through the same entry points, and the engine holds no list of names (REQ-T01-05, NFR-MAINT-02, acceptance criterion 3 of [TICKET.md](TICKET.md)).
- An unknown name gives an error that names it and lists the installed ones; an unsupported interface version is refused with the versions needed and spoken (criteria 2 and 4, I-T01-03).
- Models are Pydantic, in `models/registry/`, import only `models` and `exceptions` and never log; no `@classmethod` (D37). Errors derive from T0.08's `SEError`.
- Data names are kebab-case, Python names snake_case (D38).
- Listing the first-party packs should take under 1 second (NFR-PERF-01, Proposed, a budget and not a gate).
- Method banners, one class per file, a method name shared in one layer means a shared base class (AGENT.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How an installed package is found | Entry points read from distribution metadata, no import | Import every candidate module | A broken package shows only when asked for |
| [📜 D2](#d2) | Where the group comes from | Derived from the kind value | A table of groups in Python | Group naming is fixed to one pattern |
| [📜 D3](#d3) | How the throw-away package is installed in tests | A `dist-info` folder on `sys.path` | Install with pip or uv | The test writes what an installer writes |
| [📜 D4](#d4) | How a class declares its interface version | Class attribute `INTERFACE_VERSION` | Not decided by I-T01-03 | The name is the plan's own, to confirm with P1 |
| [📜 D5](#d5) | What `describe()` returns | The scanned `RegistryEntry` with its version filled | A separate model | One entity, an optional field |
| [📜 D6](#d6) | Same package seen twice | One entry | A duplicate error | Only two packages clash |
| [📜 D7](#d7) | Is the registry a `Runnable` | Plain library class | `Runnable` | No lifecycle hooks |
| [📜 D8](#d8) | Name of the verifier's method | `verify` | `check` | Two words for a similar idea |
| [📜 D9](#d9) | Entry-point groups and kind values | Kebab-case | Snake_case | Old snake_case groups are not found |
| [📜 D10](#d10) | Where the errors live | Family in `registry/exceptions/`, model errors beside the models | One exceptions folder | Two places to look |
| [📜 D11](#d11) | First-party entry points in [`pyproject.toml`](../../../pyproject.toml) | None declared yet | Declare placeholders | Criterion 3 is proved by test, not by a real pack |

## <a id="d1"></a>📜 D1: How an installed package is found

**Chosen:** read the entry-point metadata of the distributions, import only on `get` and `check` · **Where:** [`src/hscaffold/registry/entry_point_scanner.py:54`](../../../src/hscaffold/registry/entry_point_scanner.py#L54) and [`src/hscaffold/registry/registry.py:120-122`](../../../src/hscaffold/registry/registry.py#L120-L122) · **Source:** plan K12, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Metadata only, load on demand | Listing imports nothing, which keeps NFR-PERF-01 reachable; one bad package cannot break the list | An import error shows only when the name is asked for |
| Import every target when listing | Errors appear early | Every installed pack is imported for a listing; one failing package breaks all |

**Trade-off:** the import error comes late, as `SERegistryImportError`. **Revisit when:** `doctor` must report every broken package at once (I-T01-03 leaves this to a later ticket).

## <a id="d2"></a>📜 D2: Where the entry-point group comes from

**Chosen:** the `group` property of the kind, `hscaffold.` + value + `s` · **Where:** [`src/hscaffold/models/registry/enums.py:30`](../../../src/hscaffold/models/registry/enums.py#L30) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Derived from the value | Gives the four groups of I-T01-03 exactly; no second list to keep in step with the enum (NFR-MAINT-02) | A kind whose plural is irregular would need a change |
| A table of groups | Free naming | A second list in Python |

**Trade-off:** one naming pattern. **Revisit when:** a kind is added whose plural is not value + `s`.

## <a id="d3"></a>📜 D3: How the throw-away package is installed in tests

**Chosen:** write a `dist-info` folder with `METADATA` and `entry_points.txt` and its module into a temporary folder on `sys.path` · **Where:** [`tests/registry/throw_away_package.py`](../../../tests/registry/throw_away_package.py) · **Source:** plan K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Hand-written `dist-info` | This is how `importlib.metadata` finds any package; fast; no network; the plan says it runs on Windows, macOS and Linux | Reproduces what an installer writes, not the installer |
| pip or uv install | A real install | Slow, needs network or an index, touches the environment |

**Trade-off:** the installer itself is not tested. **Revisit when:** a test must prove a real wheel installs and registers.

## <a id="d4"></a>📜 D4: How a class declares its interface version

**Chosen:** a `str` class attribute `INTERFACE_VERSION` · **Where:** [`src/hscaffold/registry/contract_verifier.py:25`](../../../src/hscaffold/registry/contract_verifier.py#L25) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Class attribute | I-T01-03 says an implementation declares a version but not how; the name follows AGENT.md's `UPPER_CASE` constants | Not fixed by the specification |
| Another mechanism | Not recorded in the plan or the review | Not known |

**Trade-off:** P1 and P2 packs must use this name. **Open point:** whether I-T01-03 should state the name; the reason for no other option is not recorded. **Revisit when:** the first pack interface (I-T02-01) is built.

## <a id="d5"></a>📜 D5: What `describe()` returns

**Chosen:** the scanned `RegistryEntry` with `interface_version` filled · **Where:** [`src/hscaffold/registry/registry.py:193`](../../../src/hscaffold/registry/registry.py#L193), [`src/hscaffold/models/registry/entries/entry.py:43`](../../../src/hscaffold/models/registry/entries/entry.py#L43) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One model, optional version | I-T01-03 describes name, package, package version and interface version, which is one entity | The field is `None` until described |
| A second model | A version that is never `None` | Two models for one entity (D37 folders per entity) |

**Trade-off:** a nullable field. **Revisit when:** callers need a type that guarantees the version.

## <a id="d6"></a>📜 D6: One distribution found twice

**Chosen:** one entry; only two different packages with one name are a duplicate · **Where:** [`src/hscaffold/registry/entry_point_scanner.py:80-90`](../../../src/hscaffold/registry/entry_point_scanner.py#L80-L90) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Same package, one entry | The same package can appear twice on a path; the clash is real only across packages | A true duplicate in one package goes unreported |
| Error on any repeat | Strict | Refuses a harmless double path |

**Trade-off:** the first one found wins. **Revisit when:** REQ-T01-05's Proposed duplicate criterion is settled.

## <a id="d7"></a>📜 D7: Is the registry a `Runnable`

**Chosen:** a plain class · **Where:** [`src/hscaffold/registry/registry.py:21`](../../../src/hscaffold/registry/registry.py#L21) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain class | D36 applies to classes that run; the registry runs nothing | No `execute()` |
| `Runnable` | Uniform lifecycle | Empty `initialize` and `close` |

**Trade-off:** none that matters. **Revisit when:** the registry holds a resource to close.

## <a id="d8"></a>📜 D8: Name of the verifier's method

**Chosen:** `verify` · **Where:** [`src/hscaffold/registry/contract_verifier.py:97`](../../../src/hscaffold/registry/contract_verifier.py#L97) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `verify` | Classes of one layer sharing a public method name must share a base class (AGENT.md); `Registry.check` exists | A second verb |
| `check` | Matches `Registry.check` | Would force a shared base class for two unlike classes |

**Trade-off:** a slightly different word. **Revisit when:** a base class for checkers appears.

## <a id="d9"></a>📜 D9: Kebab-case groups and values

**Chosen:** `language-pack`, `hscaffold.language-packs` · **Where:** [`src/hscaffold/models/registry/enums.py:15-18`](../../../src/hscaffold/models/registry/enums.py#L15-L18) · **Source:** review, D38 merged during the ticket

| Option | For | Against |
| --- | --- | --- |
| ✅ Kebab-case | D38 and I-T01-03 line 22 state it | A package declaring a snake_case group is no longer found |
| Snake_case | What the first version used | Breaks D38 |

**Trade-off:** accepted by the reviewer. **Revisit when:** D38 changes.

## <a id="d10"></a>📜 D10: Where the errors live

**Chosen:** the `SERegistryError` family in [`src/hscaffold/registry/exceptions/registry_errors.py`](../../../src/hscaffold/registry/exceptions/registry_errors.py), the model exceptions beside each model · **Source:** the owner, 2026-12-04, in [TICKET.md](TICKET.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ Split by layer | `models` imports only `models` and `exceptions` (D37) | Two places to look |
| One folder | One place | Would make `models` import the domain package |

**Trade-off:** two places. **Revisit when:** D37 changes.

## <a id="d11"></a>📜 D11: No first-party entry point declared yet

**Chosen:** [`pyproject.toml`](../../../pyproject.toml) unchanged · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ None declared | First-party packs have no class yet (P1 and P2) | Criterion 3 is proved by a test with a throw-away package and by [`tests/registry/test_name_list.py`](../../../tests/registry/test_name_list.py), not by a real first-party pack |
| Placeholder entries | A real example | Would point at classes that do not exist |

**Trade-off:** no real pack yet. **Revisit when:** P1 adds the first pack.

## 🧐 Assumptions behind the choices

- Kebab-case values and groups follow D38 and I-T01-03: supports [D9](#d9).
- The parent README edit was made through T0.06's owner (TKT-19): supports the documentation only, no decision.
- Kind names, groups, error names and the version string are Proposed in I-T01-03: supports [D2](#d2) and [D4](#d4).
