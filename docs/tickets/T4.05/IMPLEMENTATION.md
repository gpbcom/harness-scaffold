# 🎫 T4.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements every operation of the Git host interface, and a missing one is a `Degradation`, never silent (criterion 4 of [TICKET.md](TICKET.md)).
- A pack or adapter never imports another adapter (layout rule of [AGENT.md](../../../AGENT.md)); one class and one file per entity.
- Nothing at module level but classes, so the texts are `ClassVar`s (File shape of [AGENT.md](../../../AGENT.md)).
- The token stays with the configured site (I-T03-01, I-T03-01 security point recorded in the review).
- The doctor reports scopes needed against held (criterion 7, REQ-T08-05).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Off-site next page | Refuse by string prefix, in `pages` | Parse and compare host | Also rejects another port or prefix |
| [📜 D2](#d2) | Scopes needed | Four, with `repository:admin` | Leave it out and document it | A token without admin reads as incomplete |
| [📜 D3](#d3) | Degradation texts | Two `ClassVar` maps and `_degraded` | One inline call per method | No YAML catalogue |
| [📜 D4](#d4) | `{branch}` placeholder | `str.format` for every text | A separate push method | No other text may hold braces |
| [📜 D5](#d5) | Checks on a pull request | `model_copy(update=...)` | Rebuild with `model_validate` | Update not validated |
| [📜 D6](#d6) | Branch name in the path | `quote(name, safe='/')` | `safe=''` or no quoting | Other reserved characters encoded |
| [📜 D7](#d7) | Narrowing `Union` results in tests | `assert isinstance` | `typing.cast` | One extra line |
| [📜 D8](#d8) | Entry point | Entry point, no re-export | Re-export from `__init__.py` | Empty `__init__.py` stays |
| [📜 D9](#d9) | README degradation table | Twelve brief rows, two in a sentence | All fourteen rows | Two less prominent |
| [📜 D10](#d10) | Contract README and usage | Item 20 beside GitHub; usage in prose | Overview line; code sample | Usage less concrete |

## <a id="d1"></a>📜 D1: Off-site next page

**Chosen:** refuse a `next` link not starting with `site + "/"` · **Where:** [`api.py:420`](../../../src/hscaffold/adapter/git/bitbucket/api/api.py#L420) · **Source:** FIX-K09+K07, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ String prefix in `pages` | Simple, and the same rule as `GitHubClient.pages` | Also rejects a different port or path prefix |
| Parse the URL, compare scheme and host | Exact | More code for a case Bitbucket's absolute links never produce |
| Check in `_send` for every request | Covers calls outside `pages` | Those are built from `self.site` already |

**Trade-off:** strictness over flexibility; no real page is lost. **Revisit when:** a Bitbucket Server site with another link shape is supported.

## <a id="d2"></a>📜 D2: Scopes needed

**Chosen:** `account`, `pullrequest:write`, `repository:admin`, `repository:write` · **Where:** [`account.py:31`](../../../src/hscaffold/adapter/git/bitbucket/account/account.py#L31) · **Source:** FIX-K10+K16+K06, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Add `repository:admin` to the one list | One list drives the report and `check_access`, so the missing scope is named | A token without admin reads as incomplete even if branch protection is unused |
| Report it as a separate extra scope | Does not penalise users who skip protection | A second path in the doctor |
| Leave it out and document it | Smaller grant | The doctor passes a token that cannot read restrictions |

**Trade-off:** the least-privilege reading of REQ-T08-05 for the operations built, to be confirmed by the owner. PLAN.md still states three scopes, and the recording now holds `account`, `pullrequest:write`, `repository:write` so the test isolates the new scope as the only one missing ([`access.yaml`](../../../tests/contract/git/host/bitbucket/recording/access.yaml#L6)). **The person should confirm this final set.** **Revisit when:** Bitbucket documents narrower scopes for restrictions.

## <a id="d3"></a>📜 D3: Where degradation texts live

**Chosen:** `REASONS` and `INSTEAD` maps read by `_degraded` · **Where:** [`bitbucket.py:63`](../../../src/hscaffold/adapter/git/bitbucket/bitbucket.py#L63) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Two `ClassVar` maps | Texts in one place, each method a one-liner; the brief asked for it | Data in code |
| One inline call per method | Obvious locally | Texts scattered |
| A `conf/catalogs` YAML | Closer to the "data not in code" rule | Not what the brief asked for |

**Trade-off:** the catalogue rule is bent for brevity. **Revisit when:** another adapter needs the same texts, or they are translated.

## <a id="d4"></a>📜 D4: The `{branch}` placeholder

**Chosen:** one `str.format` in `_degraded` for every operation · **Where:** [`bitbucket.py:131`](../../../src/hscaffold/adapter/git/bitbucket/bitbucket.py#L131) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Placeholder, one path | One code path for all degradations | No other "instead" text may contain braces |
| Separate method for push | No placeholder | Two paths |
| f-string in `_push_branch` | Local | Text leaves the map |

**Trade-off:** a hidden constraint on the texts. **Revisit when:** a text needs braces.

## <a id="d5"></a>📜 D5: Adding checks to a pull request

**Chosen:** `pull.model_copy(update={"checks": checks})` · **Where:** [`bitbucket.py:292`](../../../src/hscaffold/adapter/git/bitbucket/bitbucket.py#L292) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_copy` | Short | Skips validation of the update |
| `model_validate` rebuild | Validated | Longer |
| Pull class reads statuses | One call | Couples two entities |

**Trade-off:** safe because `BitbucketStatuses` already builds validated `CheckRun` objects. **Revisit when:** the update carries data not built by a validated model.

## <a id="d6"></a>📜 D6: Branch name in the delete path

**Chosen:** `quote(name, safe='/')` · **Where:** [`branch.py:71`](../../../src/hscaffold/adapter/git/bitbucket/branch/branch.py#L71) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `safe='/'` | Matches the recorded path `refs/branches/feature/a`; other characters encoded | The same care is missing in `of_ref` (follow-up) |
| No quoting | Simplest | Breaks on reserved characters |
| `safe=''` | Strictest | Does not match the recording |

**Trade-off:** slashes kept. **Revisit when:** Bitbucket changes how it reads branch paths.

## <a id="d7"></a>📜 D7: Narrowing results in tests

**Chosen:** `assert isinstance(..., list)` (or `dict`), in a `_checks` helper for statuses · **Where:** [`test_pull.py:103`](../../../tests/contract/git/host/bitbucket/pull/test_pull.py#L103), [`test_status.py:15`](../../../tests/contract/git/host/bitbucket/status/test_status.py#L15), [`test_access.py:45`](../../../tests/contract/git/host/bitbucket/access/test_access.py#L45) · **Source:** K03, K04, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `assert isinstance` | A `Degradation` (iterable) still fails the test; same pattern as `failure/test_failure.py` | One extra line |
| `typing.cast` | No extra line | Hides a wrong answer |
| `type: ignore` | Quick | Hides the type |

**Trade-off:** a line per test for honest typing. **Revisit when:** the interface gives a typed result without the union.

## <a id="d8"></a>📜 D8: Registration without a re-export

**Chosen:** entry point in [`pyproject.toml:23`](../../../pyproject.toml#L23), `__init__.py` left empty · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Entry point only | Nothing needs a re-export | Import path is the full module |
| Re-export from `__init__.py` | Shorter import | Not needed |

**Trade-off:** none worth noting. **Revisit when:** a caller imports the class by package.

## <a id="d9"></a>📜 D9: Degradation table in the README

**Chosen:** twelve rows, the two branch-protection degradations in a sentence · **Where:** [`README.md`](../../../src/hscaffold/adapter/git/bitbucket/README.md) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Twelve rows | Matches the brief's measure | Two less prominent |
| All fourteen keys | Complete | Beyond the brief |
| Bullet list | Simple | Loses the table |

**Trade-off:** completeness for the brief. **Revisit when:** the brief changes.

## <a id="d10"></a>📜 D10: Contract README and usage section

**Chosen:** item 20 in [`tests/contract/README.md`](../../../tests/contract/README.md), god-node sentence updated to the redrawn graph; usage described in prose · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Item 20, prose usage | Keeps the per-adapter pattern; asserts no constructor signature that was not checked | Usage less concrete |
| Overview line, `GitConfig` example | Concrete | Unverified signature |

**Trade-off:** vagueness over a possibly wrong sample. **Revisit when:** the engine's use of the adapter is wired.

## 🧐 Assumptions behind the choices

- `repository:admin` is needed for the branch restrictions, and the owner is still to confirm it: supports [D2](#d2).
- A `next` page is followed only under the configured site, as Bitbucket's links are absolute under that site: supports [D1](#d1).
