# 🎫 T1.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A second generation of the same input changes no file and not the manifest, REQ-T01-03 ([TICKET.md](TICKET.md)).
- Only a file of the manifest is managed, BR-F3-01 ([TICKET.md](TICKET.md)).
- Models are Pydantic, never log, import only `hscaffold.models` and `hscaffold.exceptions`, and use no `@classmethod`; data keys are kebab-case (D37, D38, [AGENT.md](../../../AGENT.md)).
- One class per file and per entity, no module-level code, no `object` or `Any` in an annotation, a docstring and a log on every function of several statements ([AGENT.md](../../../AGENT.md)).
- The plan fixes the interfaces word for word, and adds no dependency ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Recovery after a failed batch | Remove the files this call created, save a manifest of what is on disk | Snapshot and restore the scope, or write to a temporary folder | An overwritten existing file is not restored |
| [📜 D2](#d2) | How `ManifestEntry` relates to `ManagedFile` | Subclass | Duplicate the five fields | The hash validator stays self-contained |
| [📜 D3](#d3) | `Manifest` base | Plain `BaseModel` with the config copied | Subclass `HarnessSection` | A duplicated config block |
| [📜 D4](#d4) | Path rule shared by path and override | A private helper returning `None` | A helper that raises, or two copies | Validators test for `None` |
| [📜 D5](#d5) | Writing the manifest | Compare bytes, then `write_bytes` | `write_text`, or always rewrite | One extra read |
| [📜 D6](#d6) | Sorting entries | Sort the dumped dict at write time | Sort the model's `files` | The model keeps file order as given |
| [📜 D7](#d7) | Duplicate detection | Seen-set loop in a model validator | Counter or sorting | Linear, first duplicate only |
| [📜 D8](#d8) | Refusal on parse | Re-raise the model exception with the file name | One new wrapper class | Messages are rebuilt with `type(error)` |
| [📜 D9](#d9) | Unlisted file at a batch path | Overwrite and give a full entry | Report a conflict | A person's file could be overwritten |
| [📜 D10](#d10) | Unknown keys in tests | Assert pydantic `ValidationError` | An SE exception | Follows pydantic as no SE exception is pinned |
| [📜 D11](#d11) | Failure test | `c.md` made a directory | A read-only folder | None for root |

## <a id="d1"></a>📜 D1: Recovery after a failed batch

**Chosen:** track created files and folders, remove them, then save a manifest of the entries really on disk · **Where:** [`src/hscaffold/managed/generations/generation.py:184`](../../../src/hscaffold/managed/generations/generation.py#L184) · **Source:** K08 and PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Track and remove | Touches only the batch's files and keeps the modification time of unchanged ones | An overwritten existing file is not restored |
| Snapshot and restore the scope | Would restore overwritten files | Reads and writes the whole scope; named by K08 only |
| Write to a temporary folder, then move | Atomic in appearance | Named by K08 only; the reason it lost is not recorded (open point) |

**Trade-off:** a file that existed and was overwritten stays overwritten; the manifest stays true to the disk.

**Revisit when:** a ticket needs a full rollback (T1.10, upgrade).

## <a id="d2"></a>📜 D2: How `ManifestEntry` relates to `ManagedFile`

**Chosen:** subclass · **Where:** [`src/hscaffold/models/managed/manifest_entries/manifest_entry.py:15`](../../../src/hscaffold/models/managed/manifest_entries/manifest_entry.py#L15) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | No duplicated validators; its exception base subclasses `SEInvalidManagedFileException` | The hash validator cannot reuse the private helper |
| Duplicate the five fields | Independent classes | Five fields and their validators twice |

**Trade-off:** coupling of the entry to the file model.

**Revisit when:** the entry needs fields the file must not have.

## <a id="d3"></a>📜 D3: `Manifest` base

**Chosen:** plain `BaseModel` with the `HarnessSection` config copied · **Where:** [`src/hscaffold/models/managed/manifests/manifest.py:40`](../../../src/hscaffold/models/managed/manifests/manifest.py#L40) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain model | Avoids `HarnessSection`'s `harness.yaml` exceptions and credential checks; `extra="forbid"` already refuses credentials | Duplicates the config block |
| Subclass `HarnessSection` | No duplication | Brings exceptions about another file |

**Trade-off:** one repeated block of config.

**Revisit when:** a shared base for file models appears.

## <a id="d4"></a>📜 D4: Path rule shared by path and override

**Chosen:** private `_inside_root` returning `None` · **Where:** [`src/hscaffold/models/managed/managed_files/managed_file.py:64`](../../../src/hscaffold/models/managed/managed_files/managed_file.py#L64) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Return `None` | Exception-agnostic; one rule for two fields | Validators test for `None` |
| Raise with a parameterised exception class | No `None` check | Couples the helper to exception classes |
| Duplicate the rule | Simple | Two rules to keep equal |

Validators call it as `cls._stripped(cls, value)` with a `type: ignore`, as `RegistryEntry` does, because module functions and static methods are banned. **Trade-off:** one suppression. **Revisit when:** a third field needs the rule.

## <a id="d5"></a>📜 D5: Writing the manifest

**Chosen:** compare encoded bytes with the disk, write with `write_bytes` · **Where:** [`src/hscaffold/managed/manifests/manifest_file.py:196`](../../../src/hscaffold/managed/manifests/manifest_file.py#L196) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare then `write_bytes` | Exact bytes, untouched modification time when equal (REQ-T01-03) | One extra read |
| `write_text(newline="\n")` | Shorter | Does not skip an equal file |
| Always rewrite | Simplest | Changes the modification time |

**Trade-off:** one read per save. **Revisit when:** manifests grow large.

## <a id="d6"></a>📜 D6: Sorting entries

**Chosen:** sort the dumped dict by path, then `json.dumps(sort_keys=True)` · **Where:** [`src/hscaffold/managed/manifests/manifest_file.py:182`](../../../src/hscaffold/managed/manifests/manifest_file.py#L182) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Sort at write time | The model stays unsorted as the interface says; a lambda is no nested `def` | Order lives in the writer |
| Sort the model's `files` | Order in the model | Differs from the pinned interface |
| `operator.itemgetter` | No lambda | No reason against is recorded (open point) |

**Trade-off:** a hand-edited unsorted manifest is accepted on reading. **Revisit when:** a criterion refuses unsorted files.

## <a id="d7"></a>📜 D7: Duplicate detection

**Chosen:** seen-set loop in an `after` model validator · **Where:** [`src/hscaffold/models/managed/manifests/manifest.py:150`](../../../src/hscaffold/models/managed/manifests/manifest.py#L150) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Seen-set loop | Stops at the first duplicate, keeps file order | Case-sensitive (see the follow-up on REQ-T07-05) |
| Counter comparison | Short | Finds all, not the first |
| Sort the files | Adjacent compare | Changes order |

`is_managed` ([line 186](../../../src/hscaffold/models/managed/manifests/manifest.py#L186)) delegates to `entry`, a linear scan that is fine for a manifest's size. **Trade-off:** case-folded duplicates pass. **Revisit when:** the ticket for REQ-T07-05 criterion 4 lands.

## <a id="d8"></a>📜 D8: Refusal on parse

**Chosen:** `type(error)(f"{path}: {cause}", action)` over the two base exceptions · **Where:** [`src/hscaffold/managed/manifests/manifest_file.py:135`](../../../src/hscaffold/managed/manifests/manifest_file.py#L135) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Re-raise the same class | Keeps the exact subclass the tests expect; same as `HarnessConfigFile` | Relies on the constructor signature |
| One new wrapper class | One type to catch | Loses the field's subclass |

**Trade-off:** coupled to the exception constructor. **Revisit when:** exceptions change shape.

## <a id="d9"></a>📜 D9: Unlisted file at a batch path

**Chosen:** overwrite and give it a full entry · **Where:** [`src/hscaffold/managed/generations/generation.py:153`](../../../src/hscaffold/managed/generations/generation.py#L153) · **Source:** PLAN.md and reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Overwrite | The approved plan assumption; the README says so | BR-F3-01 asks for a conflict report |
| Report a conflict | Matches BR-F3-01 | Deferred by the plan |

**Trade-off:** a person's file at a batch path is overwritten. **Revisit when:** T1.10 (upgrade and install) adds the conflict check.

## <a id="d10"></a>📜 D10: Unknown keys in tests

**Chosen:** assert pydantic `ValidationError` · **Where:** [`tests/models/managed/manifests/test_manifest.py`](../../../tests/models/managed/manifests/test_manifest.py) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `ValidationError` | The brief pins no SE exception, so the conservative option follows pydantic | Not an `SE` type |
| An SE exception | Consistent | Invented, the brief names none |

**Trade-off:** the type is pydantic's. **Revisit when:** an SE exception for extra keys is specified.

## <a id="d11"></a>📜 D11: Test style and failure provocation

**Chosen:** parametrised tests, real files, `c.md` made a directory to force the failure · **Where:** [`tests/managed/generations/test_generation.py`](../../../tests/managed/generations/test_generation.py) · **Source:** K01, K03, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised, real `tmp_path`, a directory in the way | Compact; works as root; follows "real things, no mock" (AGENT.md) | Long test ids |
| One test per case or field | Individually named | Longer |
| Read-only folder | Direct | Fails when run as root |

Helpers sit at module level in each test file, since the plan allows one file per task; types use `JsonValue` and `Type[SEException]` instead of `object` or `type: ignore`. **Revisit when:** helpers are shared by several test classes (then `helpers.py`).

## 🧐 Assumptions behind the choices

- Generation overwrites an unlisted batch file and gives it a full entry: supports [D9](#d9).
