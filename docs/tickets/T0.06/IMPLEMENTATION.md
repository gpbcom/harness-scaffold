# 🎫 T0.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A valid file loads and writes back byte for byte, and no value of a credential is ever printed or logged (AC1 and AC5 of [TICKET.md](TICKET.md)).
- Pydantic models, no `@classmethod`, `models` never logs and imports only `models` and `exceptions` (D37, [AGENT.md](../../../AGENT.md)).
- Keys, enum values and messages are kebab-case, Python names stay snake_case (D38).
- Every model's exceptions sit beside it, and file errors are an `SEError` family ([TICKET.md](TICKET.md)).
- One class per file, one folder per entity, and only the two method banners ([AGENT.md](../../../AGENT.md), L-64).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How kebab-case keys map to snake_case fields | Alias generator, by alias only | Hand-written alias on each field, or validate by name too | Snake_case keys are refused as unknown |
| [📜 D2](#d2) | How a credential is detected | By the key's name, never its value | Inspect values | A secret under an innocent key is not caught |
| [📜 D3](#d3) | How the byte-for-byte round trip holds | Canonical form written by the writer | Preserve the author's comments and layout | Only canonical files are identical |
| [📜 D4](#d4) | Where model refusals get the file path | Loader re-raises the same class with the path | A new file-aware exception | The path is in the cause text only |
| [📜 D5](#d5) | Where the shared README and graph live | One shared README for T0.06 and T0.07 | A README for T0.06 only | The two tickets must ship together |

## <a id="d1"></a>📜 D1: How kebab-case keys map to snake_case fields

**Chosen:** an alias generator on the base class, with `validate_by_alias=True`, `validate_by_name=False` and `serialize_by_alias=True` · **Where:** [`harness_section.py:29-36`](../../../src/hscaffold/models/config/harness_section.py#L29-L36) · **Source:** read from the diff, applied on the owner's request (D38)

| Option | For | Against |
| --- | --- | --- |
| ✅ Alias generator, by alias only | Written once for every section (D38); a new section needs nothing; the writer dumps kebab-case without extra code | `main_branch` is now an unknown key |
| An alias on each field | Explicit per field | Repeats the rule in every model; a new field can forget it |
| Validate by name and by alias | Both spellings load | Two spellings of one file, which a canonical round trip cannot keep |

**Trade-off:** snake_case keys are refused, which D38 asks for.

**Revisit when:** D38 changes.

## <a id="d2"></a>📜 D2: How a credential is detected

**Chosen:** by the words of the key, with a key ending `-key` always allowed · **Where:** [`harness_section.py:97-107`](../../../src/hscaffold/models/config/harness_section.py#L97-L107) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Key name | The value is never inspected or quoted, so AC5 holds; `-key` is the keyring name (BR-F1-06) | A secret under an innocent key name passes |
| Inspect values | Could catch a pasted token | Needs the value in memory and in messages; guesses what a secret looks like |

**Trade-off:** `is_credential` splits on `-` only, so `api_token` is reported as unknown, not as a credential (follow-up).

**Revisit when:** a later ticket adds the keyring (P4).

## <a id="d3"></a>📜 D3: How the byte-for-byte round trip holds

**Chosen:** the writer produces one canonical form (every field, `None` left out, field order, block style, UTF-8, `\n`) · **Where:** [`harness_config_writer.py:71-92`](../../../src/hscaffold/config/harness_config_writer.py#L71-L92) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Canonical form | Plain PyYAML, and NFR-PLAT-04's same bytes on every platform | A hand-edited file with comments or other order is rewritten |
| Round-trip editing that keeps comments | Keeps the author's layout | Needs another dependency; nobody asked for it |

**Trade-off:** AC1 holds for canonical files only.

**Revisit when:** the wizard has to edit a file a person annotated.

## <a id="d4"></a>📜 D4: Where model refusals get the file path

**Chosen:** `load` catches the model's exception and raises the same class with the path in its cause · **Where:** [`harness_config_loader.py:104-126`](../../../src/hscaffold/config/harness_config_loader.py#L104-L126) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Same class, path in the cause | Tests assert the specific exception; the message names the file (REQ-T01-02); the models stay free of paths | The path is text, not a field |
| A new file-aware exception | Path as a field | Hides the model's specific exception |

**Trade-off:** one extra raise in the loader.

**Revisit when:** a caller needs the path as data.

## <a id="d5"></a>📜 D5: Where the shared README and graph live

**Chosen:** one [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) and its graph for T0.06 and T0.07 · **Where:** [`README.md`](../../../src/hscaffold/README.md) · **Source:** reviewer, owner's decision of 12:33 in PROGRESS.md

| Option | For | Against |
| --- | --- | --- |
| ✅ One README for both | The package graph covers all its code (TKT-29) | True only if both commits reach develop together |
| T0.06 only | Self-contained | Another README rewrite when T0.07 lands; the owner chose against it |

**Trade-off:** the push is held until T0.07 is committed in the same pull request.

**Revisit when:** the two tickets stop finishing back to back.

## 🧐 Assumptions behind the choices

- The shared README and graph cover T0.06 and T0.07 together: supports [D5](#d5).
- D38 is applied by hand on the owner's request, merged on develop (#176): supports [D1](#d1).
- The Validators banners are removed, as L-64 allows only the two method banners: supports [D1](#d1).
