# 🎫 T9.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No source module changes: the ticket writes documentation and tests only ([PLAN.md](PLAN.md)).
- A page's signatures must agree with the abstract class, and a changed signature must fail a test (REQ-T11-04, criterion 3, proposed).
- Every guide command and sample must work (REQ-T11-05), and credentials are in the keyring (REQ-T08-01).
- The strict site build stays free of warnings, and `src/` and `tests/` are outside `docs_dir` ([`mkdocs.yml`](../../../mkdocs.yml)).
- One class per file and the layout rules of [`AGENT.md`](../../../AGENT.md) apply to the helper classes of the tests.
- `host.py` (held by T7.01) and `HarnessConfig` (held by T3.37) are read and never changed (PLAN.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a page's signatures stay true | Parse the page's block and the class with `ast` and compare | Review by reading only | A page must keep a strict block format |
| [📜 D2](#d2) | How the guides are proved | Run their marked file blocks as a throw-away installed package | Check only the text of the guides | Only the contract run of the guide's commands is executed |
| [📜 D3](#d3) | Where the sample pack and adapter live | In the guides' fenced blocks | A sample package in the repository | The samples are extracted at test time |
| [📜 D4](#d4) | How a page links code | Absolute `github.com/.../blob/develop/` URLs, resolved on disk by a test | Relative links | The test must map URLs to files |
| [📜 D5](#d5) | The sample adapter kind | An AI coding tool adapter | One sample per kind | Git host and project-management kinds are prose only |
| [📜 D6](#d6) | Credential names in the adapter guide | The closed `CredentialName` set | A claim that adapters may add their own | Whether they may is an open point |
| [📜 D7](#d7) | Scope | The four named interfaces | All seven of REQ-T11-04 | Three interface pages are left out |

## <a id="d1"></a>📜 D1: How a page's signatures stay true

**Chosen:** `InterfaceSignature` · **Where:** [`tests/layout/documentation/technical/signature/signature.py:8`](../../../tests/layout/documentation/technical/signature/signature.py#L8) · **Source:** plan K02, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare by `ast` | Changing one side only fails [`test_interface.py:88`](../../../tests/layout/documentation/technical/test_interface.py#L88); criterion 8 is met | The block must be written in a parseable form; inherited methods and class variables are left out |
| Reading only | No helper to write | Nothing fails when a signature drifts; criterion 8 not met |

**Trade-off:** compares only the methods the class defines itself (public ones, `__init__`, abstract private hooks). That is what an implementer overrides.

**Revisit when:** T7.01 or another ticket changes an interface and the page needs more than signatures checked.

## <a id="d2"></a>📜 D2: How the guides are proved

**Chosen:** `GuideScript.install` · **Where:** [`tests/contract/guide/script.py:113`](../../../tests/contract/guide/script.py#L113) · **Source:** plan K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Install the blocks and run the contract | Registry and contract tests prove the guide ([`test_pack.py:64`](../../../tests/contract/guide/test_pack.py#L64), [`test_adapter.py:123`](../../../tests/contract/guide/test_adapter.py#L123)); no pip or network | Only the contract run is executed among the guide's commands |
| Check text only | Simple | A guide could rot while the tests pass |

**Trade-off:** REQ-T11-05 criterion 4 (every command runs) is covered only as far as the contract run, as the plan records.

**Revisit when:** TICKET.md adds that criterion.

## <a id="d3"></a>📜 D3: Where the samples live

**Chosen:** `<!-- file: path -->` blocks in the guides · **Where:** [`tests/contract/guide/script.py:85`](../../../tests/contract/guide/script.py#L85) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Blocks in the guide | `src/` holds no third-party code; no Markdown in `tests/` | Samples are rebuilt at each run |
| Package in the repository | Importable directly | Third-party code in `src/`, which the layout rules do not allow |

**Trade-off:** a guide has a stricter shape. **Revisit when:** a sample must be shipped.

## <a id="d4"></a>📜 D4: How a page links code

**Chosen:** absolute repository URLs · **Where:** [`page.py:97`](../../../tests/layout/documentation/technical/page/page.py#L97) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ `blob/develop/` URLs | Match `index.md` and `github.md`; the strict build has no warning | A test must resolve them on disk |
| Relative links | Resolve directly | `src/` and `tests/` are outside `docs_dir`, so the strict build warns |

**Trade-off:** URLs name `develop`, so a page cannot link a file before it is merged there. The link test checks the checkout instead.

**Revisit when:** the site is published (T9.10) and relative links into `specs/` are fixed (a known follow-up in PROGRESS.md).

## <a id="d5"></a>📜 D5: The sample adapter kind

**Chosen:** AI coding tool · **Where:** [`tests/contract/guide/test_adapter.py:26`](../../../tests/contract/guide/test_adapter.py#L26) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ AI tool | Its scopes and lacks are the degradations of REQ-T05-07 | The other two kinds are not run |
| One sample per kind | Full coverage | Three samples to keep true; more tests |

**Trade-off:** the Git host and project-management kinds appear in prose and short excerpts. **Revisit when:** one of them changes often.

## <a id="d6"></a>📜 D6: Credential names in the adapter guide

**Chosen:** the closed `CredentialName` set · **Where:** [`docs/technical/guides/adapter.md:366`](../../../docs/technical/guides/adapter.md#L366), [`test_adapter.py:85`](../../../tests/contract/guide/test_adapter.py#L85) · **Source:** reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Closed set (`hscaffold credentials set github`, `HSCAFFOLD_GITHUB_TOKEN`) | Matches the code and REQ-T08-01; a test ties the example to the enum | A third-party adapter may need a name that is not in it |
| Worker's claim that adapters add their own | Friendlier to third parties | The code does not allow it |

**Trade-off:** the guide leaves open whether a third-party adapter may add its own name. Nothing in `docs/specs/07-questions/` asks it yet, so it is an open point (see the follow-ups of EXPLAIN.md).

**Revisit when:** the question is specified.

## <a id="d7"></a>📜 D7: Scope

**Chosen:** four interfaces · **Where:** [`docs/technical/index.md`](../../../docs/technical/index.md) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ I-T02-01, I-T03-01, I-T04-01, I-T05-01 | What the roadmap row names | REQ-T11-04 also lists I-T06-01, I-T07-01, I-T12-01 |
| All seven | Complete | Beyond the ticket |

**Trade-off:** three interface pages are not written. **Revisit when:** a later ticket names them.

## 🧐 Assumptions behind the choices

- The scope covers four interfaces, and the Proposed items are built as proposed: supports [D1](#d1), [D7](#d7).
- Workers' assumptions K01 to K15, with K13's credentials text replaced by the closed `CredentialName` set: supports [D2](#d2), [D3](#d3), [D4](#d4), [D5](#d5), [D6](#d6).
