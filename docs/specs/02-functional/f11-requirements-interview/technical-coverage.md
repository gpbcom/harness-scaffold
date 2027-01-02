🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🎤 [F11 Requirements interview](README.md) › 🧭 Technical coverage of the source project

# 🎤 Technical coverage of the source project

**Status:** ✅ specified

## 📑 Summary

This page proves that the technical part of the [question catalogue](question-catalogue.md) covers every technical
topic the project the engine was extracted from covers, as the owner decided
([D30](../../06-decisions/product/d30-requirements-interview-skill.md),
[BR-F11-02](../../02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).
Each row names one topic the source project covers, the file of the source project where it is stated, and the catalogue topics whose
questions cover it. The source project is another repository, so its paths are written as text, relative to its root, and not
linked. Functional topics met in the same sources map to `FT` topics.

How the mapping is kept:

- **Data shipped with the tool.** The mapping is the section `interview-coverage.<project>` of the engine's
  `src/hscaffold/conf/app.yaml`, one entry per row of this page; this page is rendered from it
  ([E-F11-05](../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md)).
- **A test keeps it.** A test of the tool fails when a listed topic of the source project maps to no catalogue topic, or to a topic
  ID the catalogue does not hold, so that no version of the catalogue drops a topic the source project covers.
- **Re-checked against the source project.** Phase P10, which moves the source project onto the tool, re-checks the list against
  the source project's specifications, design pages, rules and harness of that day, and adds a row for each new topic before the
  phase is done.
- **Scope of the rows.** The five source groups are those of the source project's technical coverage: its technical
  capabilities and challenges, its non-functional pages, its decisions, its design pages, and its coding rules, harness,
  CI, infrastructure and UX. Each technical capability is listed with its requirements; its entities, interfaces and
  screens serve those requirements and map with them.
- **Counts.** 572 rows: 143 for the technical capabilities, 21 for the non-functional pages, 108 for the decisions, 121
  for the design pages and 179 for the rules, harness, CI, infrastructure and UX. Every technical topic of the catalogue
  is reached by at least one row but `TT-26` and `TT-76`, which only an existing project is asked.

## ⚙️ 1. Technical capabilities and challenges

| SimpleERP topic | Source | Catalogue topic |
| --- | --- | --- |
| Technical capabilities: index and page shape | `docs/specs/03-technical/README.md` | [TT-22](question-catalogue.md#tt-22) |
| T1 Companies and data isolation (capability) | `docs/specs/03-technical/t01-companies-and-data-isolation/README.md` | [TT-29](question-catalogue.md#tt-29) |
| REQ-T01-01 A database, bucket and vector collection per company | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-01-company-stores.md` | [TT-29](question-catalogue.md#tt-29), [TT-34](question-catalogue.md#tt-34) |
| REQ-T01-02 The company context at every layer | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-02-company-context-everywhere.md` | [TT-29](question-catalogue.md#tt-29) |
| REQ-T01-03 Provider access visible and audited | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-03-provider-access-visible.md` | [TT-29](question-catalogue.md#tt-29), [TT-37](question-catalogue.md#tt-37), [TT-50](question-catalogue.md#tt-50) |
| REQ-T01-04 A dedicated namespace or cluster when needed | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-04-dedicated-plans.md` | [TT-29](question-catalogue.md#tt-29), [TT-58](question-catalogue.md#tt-58) |
| REQ-T01-05 Copies and scenario overlays isolated | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-05-copies-and-overlays.md` | [TT-43](question-catalogue.md#tt-43), [TT-29](question-catalogue.md#tt-29) |
| REQ-T01-06 A company created from a template in under a minute | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-06-company-from-template.md` | [TT-29](question-catalogue.md#tt-29) |
| REQ-T01-07 A whole company exported or deleted | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-07-company-export-and-deletion.md` | [TT-29](question-catalogue.md#tt-29), [TT-38](question-catalogue.md#tt-38) |
| REQ-T01-08 The analytics store kept apart and erasable | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-08-analytics-store-isolated.md` | [TT-40](question-catalogue.md#tt-40), [TT-38](question-catalogue.md#tt-38) |
| T2 Identity and access engine (capability) | `docs/specs/03-technical/t02-identity-and-access/README.md` | [TT-47](question-catalogue.md#tt-47), [TT-48](question-catalogue.md#tt-48) |
| REQ-T02-01 Keycloak for every user | `docs/specs/03-technical/t02-identity-and-access/requirements/req-t02-01-keycloak-sign-in.md` | [TT-47](question-catalogue.md#tt-47) |
| REQ-T02-02 Rights as policies in one library | `docs/specs/03-technical/t02-identity-and-access/requirements/req-t02-02-policies-one-library.md` | [TT-48](question-catalogue.md#tt-48) |
| REQ-T02-03 Scoped, short-lived tokens | `docs/specs/03-technical/t02-identity-and-access/requirements/req-t02-03-scoped-tokens.md` | [TT-48](question-catalogue.md#tt-48) |
| REQ-T02-04 Sessions revoked on deactivation | `docs/specs/03-technical/t02-identity-and-access/requirements/req-t02-04-sessions-revoked.md` | [TT-47](question-catalogue.md#tt-47) |
| REQ-T02-05 Service accounts, least privilege | `docs/specs/03-technical/t02-identity-and-access/requirements/req-t02-05-service-accounts.md` | [TT-47](question-catalogue.md#tt-47), [TT-48](question-catalogue.md#tt-48) |
| REQ-T02-06 Every refusal audited | `docs/specs/03-technical/t02-identity-and-access/requirements/req-t02-06-refusals-audited.md` | [TT-48](question-catalogue.md#tt-48), [TT-37](question-catalogue.md#tt-37) |
| REQ-T02-07 Office suites' identity federated | `docs/specs/03-technical/t02-identity-and-access/requirements/req-t02-07-suite-federation.md` | [TT-47](question-catalogue.md#tt-47), [TT-46](question-catalogue.md#tt-46) |
| T3 Audit trail (capability) | `docs/specs/03-technical/t03-audit-trail/README.md` | [TT-37](question-catalogue.md#tt-37) |
| REQ-T03-01 Every action recorded | `docs/specs/03-technical/t03-audit-trail/requirements/req-t03-01-everything-recorded.md` | [TT-37](question-catalogue.md#tt-37) |
| REQ-T03-02 Inalterable, hash-chained | `docs/specs/03-technical/t03-audit-trail/requirements/req-t03-02-hash-chained.md` | [TT-37](question-catalogue.md#tt-37) |
| REQ-T03-03 Kept as the law says, erasable where it must | `docs/specs/03-technical/t03-audit-trail/requirements/req-t03-03-retention-and-erasure.md` | [TT-37](question-catalogue.md#tt-37), [TT-38](question-catalogue.md#tt-38), [FT-23](question-catalogue.md#ft-23) |
| REQ-T03-04 AI and agent actions in full | `docs/specs/03-technical/t03-audit-trail/requirements/req-t03-04-ai-actions.md` | [TT-37](question-catalogue.md#tt-37), [TT-54](question-catalogue.md#tt-54) |
| REQ-T03-05 Searchable and exportable | `docs/specs/03-technical/t03-audit-trail/requirements/req-t03-05-search-and-export.md` | [TT-37](question-catalogue.md#tt-37) |
| REQ-T03-06 IT provider sessions shown | `docs/specs/03-technical/t03-audit-trail/requirements/req-t03-06-provider-sessions.md` | [TT-37](question-catalogue.md#tt-37), [TT-50](question-catalogue.md#tt-50), [TT-63](question-catalogue.md#tt-63) |
| T4 Plugin runtime (capability) | `docs/specs/03-technical/t04-plugin-runtime/README.md` | [TT-31](question-catalogue.md#tt-31) |
| REQ-T04-01 Sandbox by trust level | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-01-sandbox-by-trust.md` | [TT-31](question-catalogue.md#tt-31) |
| REQ-T04-02 Only the public API | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-02-public-api-only.md` | [TT-31](question-catalogue.md#tt-31), [TT-44](question-catalogue.md#tt-44) |
| REQ-T04-03 One click on or off | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-03-module-registry.md` | [TT-31](question-catalogue.md#tt-31) |
| REQ-T04-04 Signed packages only | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-04-signed-packages.md` | [TT-31](question-catalogue.md#tt-31), [TT-51](question-catalogue.md#tt-51) |
| REQ-T04-05 Migrations per plugin | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-05-plugin-migrations.md` | [TT-31](question-catalogue.md#tt-31), [TT-35](question-catalogue.md#tt-35) |
| REQ-T04-06 Declared screens | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-06-declared-screens.md` | [TT-31](question-catalogue.md#tt-31), [TT-73](question-catalogue.md#tt-73) |
| REQ-T04-07 Limits and metering per plugin | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-07-plugin-limits.md` | [TT-31](question-catalogue.md#tt-31), [TT-64](question-catalogue.md#tt-64) |
| REQ-T04-08 Planning and calculation workers | `docs/specs/03-technical/t04-plugin-runtime/requirements/req-t04-08-planning-and-calculation-workers.md` | [TT-33](question-catalogue.md#tt-33) |
| T5 API and webhooks (capability) | `docs/specs/03-technical/t05-api-and-webhooks/README.md` | [TT-44](question-catalogue.md#tt-44), [TT-32](question-catalogue.md#tt-32) |
| REQ-T05-01 REST with OpenAPI behind one gateway | `docs/specs/03-technical/t05-api-and-webhooks/requirements/req-t05-01-rest-openapi.md` | [TT-44](question-catalogue.md#tt-44) |
| REQ-T05-02 Paging, filters, idempotency | `docs/specs/03-technical/t05-api-and-webhooks/requirements/req-t05-02-paging-and-idempotency.md` | [TT-44](question-catalogue.md#tt-44) |
| REQ-T05-03 problem+json errors | `docs/specs/03-technical/t05-api-and-webhooks/requirements/req-t05-03-problem-json.md` | [TT-44](question-catalogue.md#tt-44), [TT-05](question-catalogue.md#tt-05) |
| REQ-T05-04 Signed webhooks | `docs/specs/03-technical/t05-api-and-webhooks/requirements/req-t05-04-signed-webhooks.md` | [TT-32](question-catalogue.md#tt-32) |
| REQ-T05-05 Contracts tested | `docs/specs/03-technical/t05-api-and-webhooks/requirements/req-t05-05-contract-tests.md` | [TT-44](question-catalogue.md#tt-44), [TT-71](question-catalogue.md#tt-71) |
| REQ-T05-06 Rate limits | `docs/specs/03-technical/t05-api-and-webhooks/requirements/req-t05-06-rate-limits.md` | [TT-44](question-catalogue.md#tt-44), [TT-50](question-catalogue.md#tt-50) |
| REQ-T05-07 Offline devices and sync | `docs/specs/03-technical/t05-api-and-webhooks/requirements/req-t05-07-offline-devices-and-sync.md` | [TT-75](question-catalogue.md#tt-75) |
| T6 MCP and A2A gateway (capability) | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/README.md` | [TT-45](question-catalogue.md#tt-45) |
| REQ-T06-01 One MCP endpoint, pods per domain | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/requirements/req-t06-01-mcp-endpoint-pods.md` | [TT-45](question-catalogue.md#tt-45), [TT-27](question-catalogue.md#tt-27) |
| REQ-T06-02 Tools from OpenAPI, tool search | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/requirements/req-t06-02-tools-from-openapi.md` | [TT-45](question-catalogue.md#tt-45), [TT-44](question-catalogue.md#tt-44) |
| REQ-T06-03 Writes confirmed | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/requirements/req-t06-03-writes-confirmed.md` | [TT-45](question-catalogue.md#tt-45), [FT-20](question-catalogue.md#ft-20) |
| REQ-T06-04 A2A agents per domain | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/requirements/req-t06-04-a2a-agents.md` | [TT-45](question-catalogue.md#tt-45) |
| REQ-T06-05 Outside servers and agents allow-listed | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/requirements/req-t06-05-outside-allow-listed.md` | [TT-45](question-catalogue.md#tt-45) |
| REQ-T06-06 Every call audited and metered | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/requirements/req-t06-06-audited-and-metered.md` | [TT-45](question-catalogue.md#tt-45), [TT-37](question-catalogue.md#tt-37), [TT-64](question-catalogue.md#tt-64) |
| REQ-T06-07 GitHub tools for the DevOps agents | `docs/specs/03-technical/t06-mcp-and-a2a-gateway/requirements/req-t06-07-github-tools.md` | [TT-56](question-catalogue.md#tt-56), [TT-10](question-catalogue.md#tt-10) |
| T7 AI providers and models (capability) | `docs/specs/03-technical/t07-ai-providers-and-models/README.md` | [TT-53](question-catalogue.md#tt-53) |
| REQ-T07-01 One AI gateway | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-01-one-gateway.md` | [TT-53](question-catalogue.md#tt-53) |
| REQ-T07-02 The gateway speaks Claude's Messages API | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-02-messages-api.md` | [TT-53](question-catalogue.md#tt-53) |
| REQ-T07-03 Metering, masking, tracing, fallback | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-03-meter-mask-trace.md` | [TT-53](question-catalogue.md#tt-53), [TT-52](question-catalogue.md#tt-52), [TT-62](question-catalogue.md#tt-62), [TT-64](question-catalogue.md#tt-64) |
| REQ-T07-04 Speech and embeddings local by default | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-04-speech-and-embeddings.md` | [TT-53](question-catalogue.md#tt-53) |
| REQ-T07-05 Evaluation sets gate releases | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-05-evaluation-sets.md` | [TT-54](question-catalogue.md#tt-54) |
| REQ-T07-06 Versioned prompts, policy outside | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-06-prompts-and-policy.md` | [TT-54](question-catalogue.md#tt-54) |
| REQ-T07-07 Any model, listed | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-07-any-model-listed.md` | [TT-53](question-catalogue.md#tt-53), [TT-51](question-catalogue.md#tt-51) |
| REQ-T07-08 Every managed LLM through LangChain-type calls | `docs/specs/03-technical/t07-ai-providers-and-models/requirements/req-t07-08-every-managed-llm.md` | [TT-53](question-catalogue.md#tt-53) |
| T8 RAG platform (Milvus) (capability) | `docs/specs/03-technical/t08-rag-platform/README.md` | [TT-55](question-catalogue.md#tt-55) |
| REQ-T08-01 Milvus collections | `docs/specs/03-technical/t08-rag-platform/requirements/req-t08-01-milvus-collections.md` | [TT-55](question-catalogue.md#tt-55), [TT-34](question-catalogue.md#tt-34) |
| REQ-T08-02 Rights at query time | `docs/specs/03-technical/t08-rag-platform/requirements/req-t08-02-rights-at-query.md` | [TT-55](question-catalogue.md#tt-55), [TT-48](question-catalogue.md#tt-48) |
| REQ-T08-03 Changes and erasures followed | `docs/specs/03-technical/t08-rag-platform/requirements/req-t08-03-changes-followed.md` | [TT-55](question-catalogue.md#tt-55), [TT-38](question-catalogue.md#tt-38) |
| REQ-T08-04 Hybrid search on CPU | `docs/specs/03-technical/t08-rag-platform/requirements/req-t08-04-hybrid-search.md` | [TT-55](question-catalogue.md#tt-55) |
| REQ-T08-05 Index rebuild | `docs/specs/03-technical/t08-rag-platform/requirements/req-t08-05-index-rebuild.md` | [TT-55](question-catalogue.md#tt-55) |
| REQ-T08-06 Retrieval quality measured | `docs/specs/03-technical/t08-rag-platform/requirements/req-t08-06-retrieval-quality.md` | [TT-55](question-catalogue.md#tt-55), [TT-54](question-catalogue.md#tt-54) |
| T9 Install, backups and updates (capability) | `docs/specs/03-technical/t09-install-backups-and-updates/README.md` | [TT-57](question-catalogue.md#tt-57), [TT-58](question-catalogue.md#tt-58), [TT-60](question-catalogue.md#tt-60), [TT-61](question-catalogue.md#tt-61) |
| REQ-T09-01 Fully CNCF | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-01-fully-cncf.md` | [TT-58](question-catalogue.md#tt-58) |
| REQ-T09-02 Compose and Helm everywhere | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-02-compose-and-helm.md` | [TT-57](question-catalogue.md#tt-57) |
| REQ-T09-03 The laptop profile within 8 GB | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-03-laptop-profile.md` | [TT-57](question-catalogue.md#tt-57), [TT-65](question-catalogue.md#tt-65) |
| REQ-T09-04 Backups: RPO 15 minutes, RTO 4 hours | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-04-backups-targets.md` | [TT-60](question-catalogue.md#tt-60) |
| REQ-T09-05 Upgrades on a copy, rollback | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-05-safe-upgrades.md` | [TT-61](question-catalogue.md#tt-61) |
| REQ-T09-06 GitOps for hosted clusters | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-06-gitops.md` | [TT-58](question-catalogue.md#tt-58) |
| REQ-T09-07 Read-only namespace access | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-07-read-only-namespace-access.md` | [TT-63](question-catalogue.md#tt-63), [TT-56](question-catalogue.md#tt-56) |
| REQ-T09-08 A Terraform project for OVHcloud and Scaleway | `docs/specs/03-technical/t09-install-backups-and-updates/requirements/req-t09-08-terraform-ovhcloud-scaleway.md` | [TT-58](question-catalogue.md#tt-58) |
| T10 Translations and notifications (capability) | `docs/specs/03-technical/t10-translations-and-notifications/README.md` | [TT-69](question-catalogue.md#tt-69), [TT-70](question-catalogue.md#tt-70) |
| REQ-T10-01 Translation catalogues reviewed | `docs/specs/03-technical/t10-translations-and-notifications/requirements/req-t10-01-translation-catalogues.md` | [TT-69](question-catalogue.md#tt-69) |
| REQ-T10-02 Legal documents exact | `docs/specs/03-technical/t10-translations-and-notifications/requirements/req-t10-02-legal-documents-exact.md` | [TT-69](question-catalogue.md#tt-69), [FT-23](question-catalogue.md#ft-23) |
| REQ-T10-03 Money as exact decimals | `docs/specs/03-technical/t10-translations-and-notifications/requirements/req-t10-03-money-decimals.md` | [TT-69](question-catalogue.md#tt-69), [TT-35](question-catalogue.md#tt-35) |
| REQ-T10-04 One notification service | `docs/specs/03-technical/t10-translations-and-notifications/requirements/req-t10-04-one-notification-service.md` | [TT-70](question-catalogue.md#tt-70) |
| REQ-T10-05 From events, grouped | `docs/specs/03-technical/t10-translations-and-notifications/requirements/req-t10-05-events-to-digests.md` | [TT-70](question-catalogue.md#tt-70), [TT-32](question-catalogue.md#tt-32) |
| REQ-T10-06 Mail delivery records checked | `docs/specs/03-technical/t10-translations-and-notifications/requirements/req-t10-06-mail-records.md` | [TT-70](question-catalogue.md#tt-70) |
| T11 Legal corpora (capability) | `docs/specs/03-technical/t11-legal-corpora/README.md` | [TT-41](question-catalogue.md#tt-41) |
| REQ-T11-01 Signed, versioned packs | `docs/specs/03-technical/t11-legal-corpora/requirements/req-t11-01-signed-packs.md` | [TT-41](question-catalogue.md#tt-41) |
| REQ-T11-02 One rules library by date | `docs/specs/03-technical/t11-legal-corpora/requirements/req-t11-02-rules-library.md` | [TT-41](question-catalogue.md#tt-41) |
| REQ-T11-03 Law ingested and versioned | `docs/specs/03-technical/t11-legal-corpora/requirements/req-t11-03-law-ingestion.md` | [TT-41](question-catalogue.md#tt-41) |
| REQ-T11-04 Changes flag rules | `docs/specs/03-technical/t11-legal-corpora/requirements/req-t11-04-change-flags.md` | [TT-41](question-catalogue.md#tt-41) |
| REQ-T11-05 Community packs reviewed | `docs/specs/03-technical/t11-legal-corpora/requirements/req-t11-05-community-packs.md` | [TT-41](question-catalogue.md#tt-41) |
| REQ-T11-06 Rules tested per date | `docs/specs/03-technical/t11-legal-corpora/requirements/req-t11-06-tests-per-date.md` | [TT-41](question-catalogue.md#tt-41), [TT-71](question-catalogue.md#tt-71) |
| T12 Connectors and scrapers (capability) | `docs/specs/03-technical/t12-connectors-and-scrapers/README.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-01 Connector catalogue | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-01-connector-catalogue.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-02 Static workflow mode | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-02-static-workflow-mode.md` | [TT-46](question-catalogue.md#tt-46), [TT-33](question-catalogue.md#tt-33) |
| REQ-T12-03 Agentic mode | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-03-agentic-mode.md` | [TT-46](question-catalogue.md#tt-46), [TT-56](question-catalogue.md#tt-56) |
| REQ-T12-04 One action contract | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-04-one-action-contract.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-05 Browser automation for tools without an API | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-05-browser-automation.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-06 Scraper and connector factory | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-06-scraper-factory.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-07 Fetch ladder | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-07-fetch-ladder.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-08 Credentials stored safely | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-08-credential-vault.md` | [TT-49](question-catalogue.md#tt-49) |
| REQ-T12-09 Sandbox for connectors and generated code | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-09-sandbox-isolation.md` | [TT-46](question-catalogue.md#tt-46), [TT-43](question-catalogue.md#tt-43) |
| REQ-T12-10 Audit and evidence | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-10-audit-and-evidence.md` | [TT-46](question-catalogue.md#tt-46), [TT-37](question-catalogue.md#tt-37) |
| REQ-T12-11 Health and drift | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-11-health-and-drift.md` | [TT-46](question-catalogue.md#tt-46), [TT-62](question-catalogue.md#tt-62) |
| REQ-T12-12 Lawful collection | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-12-lawful-collection.md` | [TT-46](question-catalogue.md#tt-46), [FT-23](question-catalogue.md#ft-23) |
| REQ-T12-13 Target discovery | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-13-target-discovery.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-14 Every connector in the fewest steps | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-14-fewest-steps.md` | [TT-46](question-catalogue.md#tt-46) |
| REQ-T12-15 Office suites' full APIs | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-15-office-suites-api.md` | [TT-46](question-catalogue.md#tt-46), [FT-19](question-catalogue.md#ft-19) |
| REQ-T12-16 The default 25 CRM and 25 ATS | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-16-fifty-ats-crm.md` | [TT-46](question-catalogue.md#tt-46), [FT-19](question-catalogue.md#ft-19) |
| REQ-T12-17 Connector contract tests daily | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-17-contract-tests-daily.md` | [TT-46](question-catalogue.md#tt-46), [TT-71](question-catalogue.md#tt-71) |
| REQ-T12-18 Meeting capture | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-18-meeting-capture.md` | [TT-46](question-catalogue.md#tt-46), [TT-39](question-catalogue.md#tt-39), [TT-52](question-catalogue.md#tt-52) |
| REQ-T12-19 E-invoicing platform connectors | `docs/specs/03-technical/t12-connectors-and-scrapers/requirements/req-t12-19-e-invoicing-platforms.md` | [TT-46](question-catalogue.md#tt-46), [FT-23](question-catalogue.md#ft-23) |
| T13 Maps and geodata (capability) | `docs/specs/03-technical/t13-maps-and-geodata/README.md` | [TT-42](question-catalogue.md#tt-42) |
| REQ-T13-01 Self-hosted map tiles | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-01-self-hosted-tiles.md` | [TT-42](question-catalogue.md#tt-42) |
| REQ-T13-02 Geocoding of every address | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-02-geocoding.md` | [TT-42](question-catalogue.md#tt-42) |
| REQ-T13-03 Routing and travel times | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-03-routing.md` | [TT-42](question-catalogue.md#tt-42) |
| REQ-T13-04 Areas and outlines (plots, zones) | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-04-areas-and-outlines.md` | [TT-42](question-catalogue.md#tt-42) |
| REQ-T13-05 Live positions: ingest, pause, retention | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-05-live-positions.md` | [TT-42](question-catalogue.md#tt-42), [TT-52](question-catalogue.md#tt-52) |
| REQ-T13-06 Map queries respect permissions | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-06-map-queries-respect-permissions.md` | [TT-42](question-catalogue.md#tt-42), [TT-48](question-catalogue.md#tt-48) |
| REQ-T13-07 Scheduling engine | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-07-scheduling-engine.md` | [TT-33](question-catalogue.md#tt-33), [TT-42](question-catalogue.md#tt-42) |
| REQ-T13-08 Floor and venue plans | `docs/specs/03-technical/t13-maps-and-geodata/requirements/req-t13-08-floor-and-venue-plans.md` | [TT-42](question-catalogue.md#tt-42) |
| Technical challenges from the functional side (index) | `docs/specs/03-technical/challenges/README.md` | [TT-22](question-catalogue.md#tt-22) |
| TC-01 Isolation of companies at every layer | `docs/specs/03-technical/challenges/tc-01-isolation-at-every-layer.md` | [TT-29](question-catalogue.md#tt-29) |
| TC-02 Modules switched on in one click, and a plugin-first core | `docs/specs/03-technical/challenges/tc-02-modules-and-plugins-at-runtime.md` | [TT-31](question-catalogue.md#tt-31) |
| TC-03 No-code configuration against schema and upgrades | `docs/specs/03-technical/challenges/tc-03-no-code-configuration-and-schema.md` | [TT-30](question-catalogue.md#tt-30) |
| TC-04 The country pack as a versioned rule engine | `docs/specs/03-technical/challenges/tc-04-country-pack-rule-engine.md` | [TT-41](question-catalogue.md#tt-41) |
| TC-05 Records that must never change, and those that must be erased | `docs/specs/03-technical/challenges/tc-05-inalterable-and-certified-records.md` | [TT-37](question-catalogue.md#tt-37), [TT-38](question-catalogue.md#tt-38) |
| TC-06 Offline devices and synchronisation | `docs/specs/03-technical/challenges/tc-06-offline-devices-and-sync.md` | [TT-75](question-catalogue.md#tt-75) |
| TC-07 The AI assistant can do everything, within the user's rights | `docs/specs/03-technical/challenges/tc-07-ai-everywhere-within-rights.md` | [TT-45](question-catalogue.md#tt-45), [TT-48](question-catalogue.md#tt-48), [FT-20](question-catalogue.md#ft-20) |
| TC-08 Search and RAG that respect rights and erasure | `docs/specs/03-technical/challenges/tc-08-permission-aware-search.md` | [TT-55](question-catalogue.md#tt-55) |
| TC-09 Local AI without a graphics card | `docs/specs/03-technical/challenges/tc-09-local-ai-without-a-graphics-card.md` | [TT-53](question-catalogue.md#tt-53) |
| TC-10 Capturing meetings on outside platforms | `docs/specs/03-technical/challenges/tc-10-meeting-capture.md` | [TT-46](question-catalogue.md#tt-46), [TT-39](question-catalogue.md#tt-39), [TT-52](question-catalogue.md#tt-52) |
| TC-11 Connectors, scrapers and the outside world | `docs/specs/03-technical/challenges/tc-11-connectors-and-generated-scrapers.md` | [TT-46](question-catalogue.md#tt-46) |
| TC-12 Code written by an AI, running in production | `docs/specs/03-technical/challenges/tc-12-generated-code-in-production.md` | [TT-56](question-catalogue.md#tt-56), [TT-31](question-catalogue.md#tt-31) |
| TC-13 Hosted operations helped by an AI | `docs/specs/03-technical/challenges/tc-13-operations-run-by-an-ai.md` | [TT-56](question-catalogue.md#tt-56), [TT-63](question-catalogue.md#tt-63) |
| TC-14 Planning and calculation engines | `docs/specs/03-technical/challenges/tc-14-planning-and-calculation-engines.md` | [TT-33](question-catalogue.md#tt-33) |
| TC-15 Large lists, reports and dashboards | `docs/specs/03-technical/challenges/tc-15-large-data-reports-and-lists.md` | [TT-40](question-catalogue.md#tt-40) |
| TC-16 Files, media and archives | `docs/specs/03-technical/challenges/tc-16-files-media-and-archives.md` | [TT-39](question-catalogue.md#tt-39) |
| TC-17 Security and compliance profiles | `docs/specs/03-technical/challenges/tc-17-security-and-compliance-profiles.md` | [TT-50](question-catalogue.md#tt-50) |
| TC-18 Install, upgrade and migrate without a consultant | `docs/specs/03-technical/challenges/tc-18-install-upgrade-and-migrate.md` | [TT-57](question-catalogue.md#tt-57), [TT-61](question-catalogue.md#tt-61), [TT-36](question-catalogue.md#tt-36) |
| TC-19 Languages, currencies and countries | `docs/specs/03-technical/challenges/tc-19-languages-currencies-and-countries.md` | [TT-69](question-catalogue.md#tt-69), [FT-22](question-catalogue.md#ft-22) |
| TC-20 Testing a very wide product | `docs/specs/03-technical/challenges/tc-20-testing-a-very-wide-product.md` | [TT-71](question-catalogue.md#tt-71) |
| TC-21 Metering every paid call, and stopping on a budget | `docs/specs/03-technical/challenges/tc-21-metering-every-paid-call.md` | [TT-64](question-catalogue.md#tt-64) |
| TC-22 Simulating the whole company on copies | `docs/specs/03-technical/challenges/tc-22-simulation-on-copies.md` | [TT-43](question-catalogue.md#tt-43), [TT-28](question-catalogue.md#tt-28) |
| TC-23 Many connectors, connected in few steps, kept working | `docs/specs/03-technical/challenges/tc-23-many-connectors-few-steps.md` | [TT-46](question-catalogue.md#tt-46) |
| TC-24 Agents that read production and write code | `docs/specs/03-technical/challenges/tc-24-agents-on-code-and-production.md` | [TT-56](question-catalogue.md#tt-56) |

## 🎚️ 2. Non-functional requirements

| SimpleERP topic | Source | Catalogue topic |
| --- | --- | --- |
| Non-functional requirements | `docs/specs/05-non-functional/README.md` | [TT-22](question-catalogue.md#tt-22) |
| Accessibility | `docs/specs/05-non-functional/accessibility.md` | [TT-68](question-catalogue.md#tt-68) |
| AI governance | `docs/specs/05-non-functional/ai-governance.md` | [TT-54](question-catalogue.md#tt-54), [FT-20](question-catalogue.md#ft-20), [FT-23](question-catalogue.md#ft-23) |
| Availability | `docs/specs/05-non-functional/availability.md` | [TT-67](question-catalogue.md#tt-67), [TT-75](question-catalogue.md#tt-75) |
| Backups | `docs/specs/05-non-functional/backups.md` | [TT-60](question-catalogue.md#tt-60) |
| Data isolation | `docs/specs/05-non-functional/data-isolation.md` | [TT-29](question-catalogue.md#tt-29) |
| Data retention | `docs/specs/05-non-functional/data-retention.md` | [TT-38](question-catalogue.md#tt-38) |
| E-invoicing platforms | `docs/specs/05-non-functional/e-invoicing-platforms.md` | [TT-46](question-catalogue.md#tt-46), [TT-41](question-catalogue.md#tt-41), [FT-23](question-catalogue.md#ft-23) |
| Installation | `docs/specs/05-non-functional/installation.md` | [TT-57](question-catalogue.md#tt-57), [TT-53](question-catalogue.md#tt-53) |
| Legal advice limits | `docs/specs/05-non-functional/legal-advice-limits.md` | [FT-23](question-catalogue.md#ft-23), [TT-54](question-catalogue.md#tt-54) |
| Legal rules in France | `docs/specs/05-non-functional/legal-france.md` | [FT-23](question-catalogue.md#ft-23), [TT-41](question-catalogue.md#tt-41) |
| Localisation | `docs/specs/05-non-functional/localisation.md` | [TT-69](question-catalogue.md#tt-69), [FT-22](question-catalogue.md#ft-22) |
| Meeting assistant benchmark | `docs/specs/05-non-functional/meeting-assistant-benchmark.md` | [FT-04](question-catalogue.md#ft-04), [TT-54](question-catalogue.md#tt-54) |
| Meeting recording | `docs/specs/05-non-functional/meeting-recording.md` | [TT-52](question-catalogue.md#tt-52), [FT-23](question-catalogue.md#ft-23) |
| Observability | `docs/specs/05-non-functional/observability.md` | [TT-62](question-catalogue.md#tt-62) |
| Performance | `docs/specs/05-non-functional/performance.md` | [TT-65](question-catalogue.md#tt-65) |
| Privacy and GDPR | `docs/specs/05-non-functional/privacy-gdpr.md` | [TT-52](question-catalogue.md#tt-52), [TT-38](question-catalogue.md#tt-38) |
| Scalability | `docs/specs/05-non-functional/scalability.md` | [TT-66](question-catalogue.md#tt-66) |
| Sector technical standards | `docs/specs/05-non-functional/sector-technical-standards.md` | [TT-41](question-catalogue.md#tt-41), [FT-24](question-catalogue.md#ft-24) |
| Security | `docs/specs/05-non-functional/security.md` | [TT-50](question-catalogue.md#tt-50), [TT-47](question-catalogue.md#tt-47), [TT-49](question-catalogue.md#tt-49) |
| Updates | `docs/specs/05-non-functional/updates.md` | [TT-61](question-catalogue.md#tt-61) |

## 📜 3. Decisions

The 36 technical decisions, then the technical-minded decisions of the foundations, security and compliance, vision
and UX areas.

| SimpleERP topic | Source | Catalogue topic |
| --- | --- | --- |
| D32 Several locations per company | `docs/specs/06-decisions/technical/d32-several-locations.md` | [FT-11](question-catalogue.md#ft-11), [TT-29](question-catalogue.md#tt-29) |
| D55 How users get an account | `docs/specs/06-decisions/technical/d55-user-onboarding.md` | [TT-47](question-catalogue.md#tt-47), [FT-21](question-catalogue.md#ft-21) |
| D146 Technical design interviews before T1 to T11 | `docs/specs/06-decisions/technical/d146-technical-interviews-placement.md` | [TT-22](question-catalogue.md#tt-22) |
| D147 Target design sections in docs/technical | `docs/specs/06-decisions/technical/d147-technical-docs-target-design.md` | [TT-22](question-catalogue.md#tt-22), [TT-24](question-catalogue.md#tt-24) |
| D148 The 15 technical design topics | `docs/specs/06-decisions/technical/d148-technical-interview-topics.md` | [TT-27](question-catalogue.md#tt-27), [TT-62](question-catalogue.md#tt-62), [TT-50](question-catalogue.md#tt-50), [TT-12](question-catalogue.md#tt-12), [TT-35](question-catalogue.md#tt-35), [TT-71](question-catalogue.md#tt-71), [TT-30](question-catalogue.md#tt-30), [TT-44](question-catalogue.md#tt-44), [TT-60](question-catalogue.md#tt-60), [TT-23](question-catalogue.md#tt-23), [TT-36](question-catalogue.md#tt-36), [TT-51](question-catalogue.md#tt-51), [TT-31](question-catalogue.md#tt-31), [TT-53](question-catalogue.md#tt-53), [TT-65](question-catalogue.md#tt-65) |
| D189 Step 19c becomes Storage | `docs/specs/06-decisions/technical/d189-storage-topic.md` | [TT-34](question-catalogue.md#tt-34), [TT-35](question-catalogue.md#tt-35) |
| D405 Architecture and scalability | `docs/specs/06-decisions/technical/d405-architecture-and-scalability.md` | [TT-27](question-catalogue.md#tt-27), [TT-66](question-catalogue.md#tt-66) |
| D406 Back end | `docs/specs/06-decisions/technical/d406-back-end.md` | [TT-28](question-catalogue.md#tt-28), [TT-44](question-catalogue.md#tt-44) |
| D407 Front end | `docs/specs/06-decisions/technical/d407-front-end.md` | [TT-73](question-catalogue.md#tt-73) |
| D408 Performance targets and resource profiles | `docs/specs/06-decisions/technical/d408-performance-and-profiles.md` | [TT-65](question-catalogue.md#tt-65) |
| D409 Storage choices | `docs/specs/06-decisions/technical/d409-storage-choices.md` | [TT-34](question-catalogue.md#tt-34) |
| D410 API style and authentication | `docs/specs/06-decisions/technical/d410-api-style-and-auth.md` | [TT-44](question-catalogue.md#tt-44), [TT-47](question-catalogue.md#tt-47) |
| D411 MCP server and client | `docs/specs/06-decisions/technical/d411-mcp-server-and-client.md` | [TT-45](question-catalogue.md#tt-45) |
| D412 A2A agents | `docs/specs/06-decisions/technical/d412-a2a-agents.md` | [TT-45](question-catalogue.md#tt-45) |
| D413 Configuration layers | `docs/specs/06-decisions/technical/d413-configuration-layers.md` | [TT-30](question-catalogue.md#tt-30) |
| D414 Security design | `docs/specs/06-decisions/technical/d414-security-design.md` | [TT-47](question-catalogue.md#tt-47), [TT-48](question-catalogue.md#tt-48), [TT-49](question-catalogue.md#tt-49) |
| D415 Supply chain controls | `docs/specs/06-decisions/technical/d415-supply-chain-controls.md` | [TT-51](question-catalogue.md#tt-51) |
| D416 Observability design | `docs/specs/06-decisions/technical/d416-observability-design.md` | [TT-62](question-catalogue.md#tt-62) |
| D417 AI operations design | `docs/specs/06-decisions/technical/d417-ai-operations-design.md` | [TT-53](question-catalogue.md#tt-53), [TT-54](question-catalogue.md#tt-54) |
| D419 CI/CD and the image registry | `docs/specs/06-decisions/technical/d419-ci-cd-and-registry.md` | [TT-12](question-catalogue.md#tt-12), [TT-59](question-catalogue.md#tt-59) |
| D420 DevOps practice | `docs/specs/06-decisions/technical/d420-devops-practice.md` | [TT-58](question-catalogue.md#tt-58), [TT-13](question-catalogue.md#tt-13), [TT-63](question-catalogue.md#tt-63) |
| D421 Infrastructure: fully CNCF compatible | `docs/specs/06-decisions/technical/d421-infrastructure-cncf.md` | [TT-58](question-catalogue.md#tt-58) |
| D422 Backups and recovery targets | `docs/specs/06-decisions/technical/d422-backups-and-recovery.md` | [TT-60](question-catalogue.md#tt-60) |
| D423 Release train and long-term support | `docs/specs/06-decisions/technical/d423-release-train-and-lts.md` | [TT-23](question-catalogue.md#tt-23) |
| D424 Importers from other ERPs | `docs/specs/06-decisions/technical/d424-importers.md` | [TT-36](question-catalogue.md#tt-36) |
| D425 Plugin SDK and developer tools | `docs/specs/06-decisions/technical/d425-plugin-sdk-and-cli.md` | [TT-31](question-catalogue.md#tt-31) |
| D426 Testing strategy | `docs/specs/06-decisions/technical/d426-testing-strategy.md` | [TT-71](question-catalogue.md#tt-71) |
| D438 Repository layout | `docs/specs/06-decisions/technical/d438-repository-layout.md` | [TT-02](question-catalogue.md#tt-02) |
| D444 Backup targets per edition | `docs/specs/06-decisions/technical/d444-backups-per-edition.md` | [TT-60](question-catalogue.md#tt-60), [FT-05](question-catalogue.md#ft-05) |
| D576 Repository layout after mega-trends | `docs/specs/06-decisions/technical/d576-repository-layout-after-mega-trends.md` | [TT-02](question-catalogue.md#tt-02), [TT-03](question-catalogue.md#tt-03), [TT-07](question-catalogue.md#tt-07), [TT-28](question-catalogue.md#tt-28) |
| D577 No `Any` and no `object` in type annotations | `docs/specs/06-decisions/technical/d577-no-any-and-no-object-in-type-annotations.md` | [TT-04](question-catalogue.md#tt-04) |
| D578 Every service and repository built like devops's | `docs/specs/06-decisions/technical/d578-every-service-and-repository-built-like-devops.md` | [TT-28](question-catalogue.md#tt-28) |
| D579 Product file names name the entity, not the layer | `docs/specs/06-decisions/technical/d579-product-file-names-name-the-entity-not-the-layer.md` | [TT-03](question-catalogue.md#tt-03) |
| D580 One folder per entity, in the back end and the front ends | `docs/specs/06-decisions/technical/d580-one-folder-per-entity.md` | [TT-03](question-catalogue.md#tt-03), [TT-73](question-catalogue.md#tt-73) |
| D581 A service package holds only its layers and `utils/` | `docs/specs/06-decisions/technical/d581-a-service-package-holds-only-its-layers-and-utils.md` | [TT-28](question-catalogue.md#tt-28), [TT-02](question-catalogue.md#tt-02) |
| D1 One company or an IT provider | `docs/specs/06-decisions/foundations/d01-runs-for-a-company-or-a-provider.md` | [FT-01](question-catalogue.md#ft-01), [TT-29](question-catalogue.md#tt-29) |
| D2 How SimpleERP is extended | `docs/specs/06-decisions/foundations/d02-extension-mechanisms.md` | [TT-31](question-catalogue.md#tt-31) |
| D5 Where the AI runs | `docs/specs/06-decisions/foundations/d05-where-the-ai-runs.md` | [TT-53](question-catalogue.md#tt-53) |
| D6 MCP and A2A in both directions | `docs/specs/06-decisions/foundations/d06-mcp-and-a2a-both-ways.md` | [TT-45](question-catalogue.md#tt-45) |
| D9 Licence | `docs/specs/06-decisions/foundations/d09-licence-agpl.md` | [FT-05](question-catalogue.md#ft-05) |
| D12 Permissions model | `docs/specs/06-decisions/foundations/d12-permissions-model.md` | [TT-48](question-catalogue.md#tt-48), [FT-13](question-catalogue.md#ft-13) |
| D13 Sign-in | `docs/specs/06-decisions/foundations/d13-sign-in.md` | [TT-47](question-catalogue.md#tt-47) |
| D15 Point of sale, shop, manufacturing and payroll as plugins | `docs/specs/06-decisions/foundations/d15-industry-areas-as-plugins.md` | [TT-31](question-catalogue.md#tt-31), [FT-24](question-catalogue.md#ft-24) |
| D16 The whole platform first | `docs/specs/06-decisions/foundations/d16-platform-first.md` | [FT-25](question-catalogue.md#ft-25), [TT-27](question-catalogue.md#tt-27) |
| D17 Portal sign-in | `docs/specs/06-decisions/foundations/d17-portal-sign-in.md` | [TT-47](question-catalogue.md#tt-47) |
| D18 Installation | `docs/specs/06-decisions/foundations/d18-installation.md` | [TT-57](question-catalogue.md#tt-57) |
| D19 One database per company | `docs/specs/06-decisions/foundations/d19-one-database-per-company.md` | [TT-29](question-catalogue.md#tt-29) |
| D20 No size limit | `docs/specs/06-decisions/foundations/d20-no-size-limit.md` | [TT-66](question-catalogue.md#tt-66) |
| D21 Languages | `docs/specs/06-decisions/foundations/d21-languages.md` | [TT-69](question-catalogue.md#tt-69), [FT-22](question-catalogue.md#ft-22) |
| D22 No graphics card needed | `docs/specs/06-decisions/foundations/d22-no-graphics-card-needed.md` | [TT-53](question-catalogue.md#tt-53) |
| D23 Meeting bot consent | `docs/specs/06-decisions/foundations/d23-meeting-bot-consent.md` | [TT-52](question-catalogue.md#tt-52) |
| D24 Backups and updates | `docs/specs/06-decisions/foundations/d24-backups-and-updates.md` | [TT-60](question-catalogue.md#tt-60), [TT-61](question-catalogue.md#tt-61) |
| D25 First-version targets | `docs/specs/06-decisions/foundations/d25-first-version-targets.md` | [TT-65](question-catalogue.md#tt-65), [TT-66](question-catalogue.md#tt-66) |
| D26 Technical and functional capabilities | `docs/specs/06-decisions/foundations/d26-technical-and-functional-capabilities.md` | [TT-22](question-catalogue.md#tt-22) |
| D27 RAG platform on Milvus | `docs/specs/06-decisions/foundations/d27-rag-platform-on-milvus.md` | [TT-55](question-catalogue.md#tt-55) |
| D496 One wording in charts and prose, reviewed first | `docs/specs/06-decisions/foundations/d496-one-wording-in-charts-and-prose-reviewed-first.md` | [FT-27](question-catalogue.md#ft-27) |
| D497 Every entity draws its states | `docs/specs/06-decisions/foundations/d497-every-entity-draws-its-states.md` | [FT-11](question-catalogue.md#ft-11), [TT-22](question-catalogue.md#tt-22) |
| D516 Naming rules and the seven classes of names | `docs/specs/06-decisions/foundations/d516-naming-rules-and-the-seven-classes-of-names.md` | [FT-27](question-catalogue.md#ft-27), [TT-04](question-catalogue.md#tt-04) |
| D573 Which page wins when two specification pages disagree | `docs/specs/06-decisions/foundations/d573-precedence-between-spec-pages.md` | [FT-28](question-catalogue.md#ft-28) |
| D574 Legal items no official source settles are reviewed by a lawyer before launch | `docs/specs/06-decisions/foundations/d574-lawyer-review-before-launch.md` | [FT-23](question-catalogue.md#ft-23), [FT-28](question-catalogue.md#ft-28) |
| D240 Customers' credentials in a vault | `docs/specs/06-decisions/security-and-compliance/d240-credential-vault.md` | [TT-49](question-catalogue.md#tt-49) |
| D241 Deployable under security frameworks | `docs/specs/06-decisions/security-and-compliance/d241-security-frameworks.md` | [TT-50](question-catalogue.md#tt-50) |
| D37 Remote access | `docs/specs/06-decisions/security-and-compliance/d37-remote-access.md` | [TT-50](question-catalogue.md#tt-50), [TT-63](question-catalogue.md#tt-63) |
| D446 Privacy and retention specified | `docs/specs/06-decisions/security-and-compliance/d446-privacy-specified.md` | [TT-52](question-catalogue.md#tt-52), [TT-38](question-catalogue.md#tt-38) |
| D450 Two factors for every user | `docs/specs/06-decisions/security-and-compliance/d450-two-factors-for-every-user.md` | [TT-47](question-catalogue.md#tt-47) |
| D373 Sovereign, AI-native, one suite that replaces the rest | `docs/specs/06-decisions/vision/d373-sovereign-ai-native-suite.md` | [FT-01](question-catalogue.md#ft-01), [TT-53](question-catalogue.md#tt-53) |
| D375 Managed hosting in the EU only | `docs/specs/06-decisions/vision/d375-managed-hosting-eu-only.md` | [TT-58](question-catalogue.md#tt-58), [TT-52](question-catalogue.md#tt-52) |
| D376 Contributions: DCO now, a foundation later | `docs/specs/06-decisions/vision/d376-contributions-dco-then-foundation.md` | [FT-05](question-catalogue.md#ft-05), [TT-11](question-catalogue.md#tt-11) |
| D377 Plugins and sector packs are AGPL too | `docs/specs/06-decisions/vision/d377-plugins-agpl-only.md` | [TT-31](question-catalogue.md#tt-31), [FT-05](question-catalogue.md#ft-05) |
| D388 Hosted edition: closed services around the open core | `docs/specs/06-decisions/vision/d388-hosted-edition-open-core.md` | [FT-05](question-catalogue.md#ft-05), [TT-51](question-catalogue.md#tt-51), [TT-02](question-catalogue.md#tt-02) |
| D440 Local by default, outside only by an administrator's choice | `docs/specs/06-decisions/vision/d440-local-by-default-outside-by-choice.md` | [TT-53](question-catalogue.md#tt-53) |
| D443 Paid plugins and features sell support, updates and hosting | `docs/specs/06-decisions/vision/d443-paid-plugins-sell-support-updates-hosting.md` | [FT-05](question-catalogue.md#ft-05) |
| D447 Country-pack updates free; hosted-only services named | `docs/specs/06-decisions/vision/d447-country-pack-updates-free-hosted-only-named.md` | [TT-41](question-catalogue.md#tt-41), [FT-05](question-catalogue.md#ft-05) |
| D451 A dated pilot before the release | `docs/specs/06-decisions/vision/d451-dated-pilot-before-the-release.md` | [FT-03](question-catalogue.md#ft-03), [TT-23](question-catalogue.md#tt-23) |
| D483 Roadmap: everything in V1, the DevOps agents first | `docs/specs/06-decisions/vision/d483-roadmap-devops-agents-first.md` | [FT-25](question-catalogue.md#ft-25), [TT-56](question-catalogue.md#tt-56) |
| D569 Roadmap option A, cut into twelve phases | `docs/specs/06-decisions/vision/d569-roadmap-option-a-in-twelve-phases.md` | [FT-25](question-catalogue.md#ft-25) |
| D120 PNG mockups of every flow step | `docs/specs/06-decisions/ux/d120-png-mockups.md` | [FT-15](question-catalogue.md#ft-15) |
| D121 Mockup sizes | `docs/specs/06-decisions/ux/d121-mockup-sizes.md` | [FT-15](question-catalogue.md#ft-15) |
| D122 Error message standard | `docs/specs/06-decisions/ux/d122-error-message-standard.md` | [TT-05](question-catalogue.md#tt-05) |
| D123 Mockup images in Git LFS | `docs/specs/06-decisions/ux/d123-mockups-in-git-lfs.md` | [TT-02](question-catalogue.md#tt-02), [FT-15](question-catalogue.md#ft-15) |
| D124 Mockups with each step | `docs/specs/06-decisions/ux/d124-mockups-with-each-step.md` | [FT-15](question-catalogue.md#ft-15), [TT-18](question-catalogue.md#tt-18) |
| D34 Full phone experience | `docs/specs/06-decisions/ux/d34-phone-experience.md` | [TT-75](question-catalogue.md#tt-75) |
| D38 Offline field tasks | `docs/specs/06-decisions/ux/d38-offline-field-tasks.md` | [TT-75](question-catalogue.md#tt-75), [TT-67](question-catalogue.md#tt-67) |
| D42 Density per role | `docs/specs/06-decisions/ux/d42-density-per-role.md` | [TT-74](question-catalogue.md#tt-74) |
| D43 Light and dark modes | `docs/specs/06-decisions/ux/d43-light-and-dark.md` | [FT-15](question-catalogue.md#ft-15), [TT-74](question-catalogue.md#tt-74) |
| D44 Typefaces | `docs/specs/06-decisions/ux/d44-typefaces.md` | [FT-16](question-catalogue.md#ft-16) |
| D45 Lucide icons | `docs/specs/06-decisions/ux/d45-lucide-icons.md` | [FT-16](question-catalogue.md#ft-16), [TT-74](question-catalogue.md#tt-74) |
| D46 Accessibility standard | `docs/specs/06-decisions/ux/d46-accessibility-standard.md` | [TT-68](question-catalogue.md#tt-68) |
| D47 App shell | `docs/specs/06-decisions/ux/d47-app-shell.md` | [TT-74](question-catalogue.md#tt-74) |
| D49 Assistant side panel | `docs/specs/06-decisions/ux/d49-assistant-side-panel.md` | [TT-74](question-catalogue.md#tt-74), [FT-20](question-catalogue.md#ft-20) |
| D484 Aggregated list view per record type and persona workspaces | `docs/specs/06-decisions/ux/d484-aggregated-list-view-per-record-type-and-persona-workspaces.md` | [FT-14](question-catalogue.md#ft-14), [TT-40](question-catalogue.md#tt-40) |
| D485 Every entity has an aggregated view | `docs/specs/06-decisions/ux/d485-every-entity-has-an-aggregated-view.md` | [FT-14](question-catalogue.md#ft-14) |
| D486 Plain-words filter, facets with counts, related-record filters | `docs/specs/06-decisions/ux/d486-plain-words-filter-facets-with-counts-related-record-filters.md` | [FT-14](question-catalogue.md#ft-14), [TT-40](question-catalogue.md#tt-40) |
| D487 KPI strip, default chart and the Chart button | `docs/specs/06-decisions/ux/d487-kpi-strip-default-chart-and-the-chart-button.md` | [FT-14](question-catalogue.md#ft-14), [FT-18](question-catalogue.md#ft-18) |
| D488 Totals, facets, charts, AI answers and exports on visible rows only | `docs/specs/06-decisions/ux/d488-totals-facets-charts-ai-answers-and-exports-on-visible-rows-only.md` | [TT-40](question-catalogue.md#tt-40), [FT-18](question-catalogue.md#ft-18) |
| D489 List actions: bulk, export, inline edit, ask about the list, open the record | `docs/specs/06-decisions/ux/d489-list-actions-bulk-export-inline-edit-ask-about-the-list-open-the-record.md` | [FT-14](question-catalogue.md#ft-14), [TT-40](question-catalogue.md#tt-40) |
| D490 Example images for every persona that can open a view | `docs/specs/06-decisions/ux/d490-example-images-for-every-persona-that-can-open-a-view.md` | [FT-15](question-catalogue.md#ft-15) |
| D491 On a phone the list keeps its table and scrolls sideways | `docs/specs/06-decisions/ux/d491-on-a-phone-the-list-keeps-its-table-and-scrolls-sideways.md` | [TT-74](question-catalogue.md#tt-74), [TT-75](question-catalogue.md#tt-75) |
| D492 View content derived by rules, reviewed per capability | `docs/specs/06-decisions/ux/d492-view-content-derived-by-rules-reviewed-per-capability.md` | [FT-14](question-catalogue.md#ft-14) |
| D493 Persona workspaces from the use cases | `docs/specs/06-decisions/ux/d493-persona-workspaces-from-the-use-cases.md` | [FT-14](question-catalogue.md#ft-14), [FT-06](question-catalogue.md#ft-06) |
| D494 Settings and technical records as admin lists | `docs/specs/06-decisions/ux/d494-settings-and-technical-records-as-admin-lists.md` | [FT-14](question-catalogue.md#ft-14) |
| D495 Views listed under each capability's menu | `docs/specs/06-decisions/ux/d495-views-listed-under-each-capabilitys-menu.md` | [FT-14](question-catalogue.md#ft-14) |
| D498 One screen with a variant per state | `docs/specs/06-decisions/ux/d498-one-screen-with-a-variant-per-state.md` | [FT-14](question-catalogue.md#ft-14) |
| D500 Images live in the specs folders | `docs/specs/06-decisions/ux/d500-images-live-in-the-specs-folders.md` | [FT-15](question-catalogue.md#ft-15), [TT-22](question-catalogue.md#tt-22) |
| D501 Maps: planning, list views, record pages, dashboards, in four domains | `docs/specs/06-decisions/ux/d501-maps-planning-list-views-record-pages-dashboards-in-four-domains.md` | [TT-42](question-catalogue.md#tt-42), [FT-14](question-catalogue.md#ft-14) |
| D502 Records on a map for planners and managers only | `docs/specs/06-decisions/ux/d502-records-on-a-map-for-planners-and-managers-only.md` | [TT-42](question-catalogue.md#tt-42), [TT-48](question-catalogue.md#tt-48) |
| D51 "Vous" in French | `docs/specs/06-decisions/ux/d51-vous-in-french.md` | [FT-16](question-catalogue.md#ft-16), [TT-69](question-catalogue.md#tt-69) |
| D53 Provider access to client data | `docs/specs/06-decisions/ux/d53-provider-access-always.md` | [TT-29](question-catalogue.md#tt-29), [TT-50](question-catalogue.md#tt-50) |

## 🖼️ 4. Design pages

The pages of `docs/technical/`, one row per topic of each page.

| SimpleERP topic | Source | Catalogue topic |
| --- | --- | --- |
| Technical documentation index and its "Target design" sections | `docs/technical/README.md` | [TT-24](question-catalogue.md#tt-24), [TT-22](question-catalogue.md#tt-22) |
| Architecture: layers | `docs/technical/architecture/architecture.md` | [TT-28](question-catalogue.md#tt-28) |
| Architecture: current and target layout | `docs/technical/architecture/architecture.md` | [TT-02](question-catalogue.md#tt-02) |
| Architecture: the harness's own code | `docs/technical/architecture/architecture.md` | [TT-17](question-catalogue.md#tt-17), [TT-03](question-catalogue.md#tt-03) |
| Architecture: services by business domain | `docs/technical/architecture/architecture.md` | [TT-27](question-catalogue.md#tt-27) |
| Architecture: tenancy | `docs/technical/architecture/architecture.md` | [TT-29](question-catalogue.md#tt-29) |
| Architecture: messaging | `docs/technical/architecture/architecture.md` | [TT-32](question-catalogue.md#tt-32), [TT-27](question-catalogue.md#tt-27) |
| Architecture: plugins | `docs/technical/architecture/architecture.md` | [TT-31](question-catalogue.md#tt-31) |
| Architecture: reference sizes | `docs/technical/architecture/architecture.md` | [TT-66](question-catalogue.md#tt-66), [TT-27](question-catalogue.md#tt-27) |
| Architecture: offline devices | `docs/technical/architecture/architecture.md` | [TT-75](question-catalogue.md#tt-75) |
| Architecture: country packs | `docs/technical/architecture/architecture.md` | [TT-41](question-catalogue.md#tt-41) |
| Architecture: long runs | `docs/technical/architecture/architecture.md` | [TT-33](question-catalogue.md#tt-33) |
| Architecture: metering | `docs/technical/architecture/architecture.md` | [TT-64](question-catalogue.md#tt-64) |
| Back end: language and framework | `docs/technical/architecture/backend.md` | [TT-28](question-catalogue.md#tt-28), [TT-01](question-catalogue.md#tt-01) |
| Back end: a regular application served by its factory | `docs/technical/architecture/backend.md` | [TT-08](question-catalogue.md#tt-08), [TT-28](question-catalogue.md#tt-28) |
| Back end: one service and one repository per entity | `docs/technical/architecture/backend.md` | [TT-28](question-catalogue.md#tt-28) |
| Back end: contracts generated from the API | `docs/technical/architecture/backend.md` | [TT-44](question-catalogue.md#tt-44) |
| Back end: shared code | `docs/technical/architecture/backend.md` | [TT-02](question-catalogue.md#tt-02), [TT-28](question-catalogue.md#tt-28) |
| Back end: business rules as pure functions | `docs/technical/architecture/backend.md` | [TT-28](question-catalogue.md#tt-28), [TT-43](question-catalogue.md#tt-43) |
| Configuration: workspaces | `docs/technical/architecture/configuration.md` | [TT-02](question-catalogue.md#tt-02), [TT-01](question-catalogue.md#tt-01) |
| Configuration: layers | `docs/technical/architecture/configuration.md` | [TT-30](question-catalogue.md#tt-30) |
| Configuration: configuration as code | `docs/technical/architecture/configuration.md` | [TT-30](question-catalogue.md#tt-30) |
| Configuration: module switches | `docs/technical/architecture/configuration.md` | [TT-31](question-catalogue.md#tt-31) |
| Configuration: no-code workflows | `docs/technical/architecture/configuration.md` | [TT-30](question-catalogue.md#tt-30), [TT-33](question-catalogue.md#tt-33) |
| Rules a test enforces | `docs/technical/architecture/conventions.md` | [TT-17](question-catalogue.md#tt-17), [TT-03](question-catalogue.md#tt-03), [TT-04](question-catalogue.md#tt-04), [TT-05](question-catalogue.md#tt-05), [TT-06](question-catalogue.md#tt-06), [TT-07](question-catalogue.md#tt-07), [TT-08](question-catalogue.md#tt-08), [TT-09](question-catalogue.md#tt-09) |
| Front end: error messages on screen | `docs/technical/architecture/frontend.md` | [TT-05](question-catalogue.md#tt-05), [TT-73](question-catalogue.md#tt-73) |
| Front end: where the texts live, the store keeps keys | `docs/technical/architecture/frontend.md` | [TT-69](question-catalogue.md#tt-69), [TT-73](question-catalogue.md#tt-73) |
| Front end: framework | `docs/technical/architecture/frontend.md` | [TT-73](question-catalogue.md#tt-73) |
| Front end: the applications | `docs/technical/architecture/frontend.md` | [TT-73](question-catalogue.md#tt-73), [FT-06](question-catalogue.md#ft-06) |
| Front end: mobile | `docs/technical/architecture/frontend.md` | [TT-75](question-catalogue.md#tt-75) |
| Front end: extensions declare their screens | `docs/technical/architecture/frontend.md` | [TT-31](question-catalogue.md#tt-31), [TT-74](question-catalogue.md#tt-74) |
| Repository layout | `docs/technical/architecture/repository-layout.md` | [TT-02](question-catalogue.md#tt-02), [TT-03](question-catalogue.md#tt-03), [TT-28](question-catalogue.md#tt-28) |
| The service and repository layers | `docs/technical/architecture/service-and-repository-layers.md` | [TT-28](question-catalogue.md#tt-28), [TT-03](question-catalogue.md#tt-03) |
| The service and repository layers: logs | `docs/technical/architecture/service-and-repository-layers.md` | [TT-06](question-catalogue.md#tt-06) |
| Data migration: importers | `docs/technical/data/data-migration.md` | [TT-36](question-catalogue.md#tt-36) |
| Data model: models | `docs/technical/data/data-model.md` | [TT-07](question-catalogue.md#tt-07) |
| Data model: where the data lives | `docs/technical/data/data-model.md` | [TT-34](question-catalogue.md#tt-34), [TT-29](question-catalogue.md#tt-29) |
| Data model: entities | `docs/technical/data/data-model.md` | [TT-35](question-catalogue.md#tt-35), [FT-11](question-catalogue.md#ft-11) |
| Data model: legal records | `docs/technical/data/data-model.md` | [TT-37](question-catalogue.md#tt-37) |
| Data model: other stores | `docs/technical/data/data-model.md` | [TT-34](question-catalogue.md#tt-34), [TT-40](question-catalogue.md#tt-40) |
| Storage: databases | `docs/technical/data/storage.md` | [TT-34](question-catalogue.md#tt-34) |
| Storage: custom data | `docs/technical/data/storage.md` | [TT-30](question-catalogue.md#tt-30), [TT-34](question-catalogue.md#tt-34) |
| Storage: files | `docs/technical/data/storage.md` | [TT-39](question-catalogue.md#tt-39) |
| Storage: vectors | `docs/technical/data/storage.md` | [TT-55](question-catalogue.md#tt-55) |
| Storage: encryption | `docs/technical/data/storage.md` | [TT-34](question-catalogue.md#tt-34), [TT-49](question-catalogue.md#tt-49) |
| CI/CD: branches | `docs/technical/delivery/ci-cd-and-stages.md` | [TT-11](question-catalogue.md#tt-11) |
| CI/CD: host applications and branch protection | `docs/technical/delivery/ci-cd-and-stages.md` | [TT-11](question-catalogue.md#tt-11), [TT-10](question-catalogue.md#tt-10), [TT-56](question-catalogue.md#tt-56) |
| CI/CD: workflows and pipeline | `docs/technical/delivery/ci-cd-and-stages.md` | [TT-12](question-catalogue.md#tt-12), [TT-59](question-catalogue.md#tt-59) |
| CI/CD: stages | `docs/technical/delivery/ci-cd-and-stages.md` | [TT-13](question-catalogue.md#tt-13) |
| CI/CD: releases | `docs/technical/delivery/ci-cd-and-stages.md` | [TT-23](question-catalogue.md#tt-23) |
| Development process: tracking | `docs/technical/delivery/development-process.md` | [TT-14](question-catalogue.md#tt-14) |
| Development process: a ticket's life, plan, run, done, push, groups | `docs/technical/delivery/development-process.md` | [TT-18](question-catalogue.md#tt-18), [TT-19](question-catalogue.md#tt-19) |
| Development process: agent team in CI | `docs/technical/delivery/development-process.md` | [TT-56](question-catalogue.md#tt-56), [TT-16](question-catalogue.md#tt-16) |
| Development process: rules, hooks and closing a harness gap | `docs/technical/delivery/development-process.md` | [TT-17](question-catalogue.md#tt-17) |
| Development process: customer issues | `docs/technical/delivery/development-process.md` | [TT-15](question-catalogue.md#tt-15) |
| Development process: progress | `docs/technical/delivery/development-process.md` | [TT-19](question-catalogue.md#tt-19) |
| Development process: release | `docs/technical/delivery/development-process.md` | [TT-23](question-catalogue.md#tt-23) |
| Release and versioning: versions | `docs/technical/delivery/release-and-versioning.md` | [TT-23](question-catalogue.md#tt-23) |
| Release and versioning: upgrade paths | `docs/technical/delivery/release-and-versioning.md` | [TT-23](question-catalogue.md#tt-23), [TT-61](question-catalogue.md#tt-61), [TT-35](question-catalogue.md#tt-35) |
| Tests: levels | `docs/technical/delivery/tests-and-traceability.md` | [TT-71](question-catalogue.md#tt-71) |
| Tests: Playwright configuration, projects, tags, accessibility, reports | `docs/technical/delivery/tests-and-traceability.md` | [TT-72](question-catalogue.md#tt-72), [TT-68](question-catalogue.md#tt-68) |
| Tests: API request collections | `docs/technical/delivery/tests-and-traceability.md` | [TT-44](question-catalogue.md#tt-44), [TT-71](question-catalogue.md#tt-71) |
| Tests: test helpers | `docs/technical/delivery/tests-and-traceability.md` | [TT-09](question-catalogue.md#tt-09) |
| Tests: tests first | `docs/technical/delivery/tests-and-traceability.md` | [TT-71](question-catalogue.md#tt-71), [TT-18](question-catalogue.md#tt-18) |
| Tests: evidence and kept reports | `docs/technical/delivery/tests-and-traceability.md` | [TT-71](question-catalogue.md#tt-71), [TT-72](question-catalogue.md#tt-72) |
| Tests: country-rules tests | `docs/technical/delivery/tests-and-traceability.md` | [TT-41](question-catalogue.md#tt-41), [TT-71](question-catalogue.md#tt-71) |
| Tests: coverage | `docs/technical/delivery/tests-and-traceability.md` | [TT-71](question-catalogue.md#tt-71) |
| Tests: load and resilience | `docs/technical/delivery/tests-and-traceability.md` | [TT-71](question-catalogue.md#tt-71), [TT-67](question-catalogue.md#tt-67) |
| Tests: test data | `docs/technical/delivery/tests-and-traceability.md` | [TT-71](question-catalogue.md#tt-71), [FT-07](question-catalogue.md#ft-07) |
| Deployment: Compose, values, install, check | `docs/technical/infrastructure/deployment.md` | [TT-57](question-catalogue.md#tt-57) |
| Deployment: targets | `docs/technical/infrastructure/deployment.md` | [TT-58](question-catalogue.md#tt-58) |
| Infrastructure: principle | `docs/technical/infrastructure/infrastructure.md` | [TT-58](question-catalogue.md#tt-58) |
| Infrastructure: data services | `docs/technical/infrastructure/infrastructure.md` | [TT-58](question-catalogue.md#tt-58) |
| Infrastructure: packaging | `docs/technical/infrastructure/infrastructure.md` | [TT-57](question-catalogue.md#tt-57), [TT-59](question-catalogue.md#tt-59) |
| Infrastructure: network | `docs/technical/infrastructure/infrastructure.md` | [TT-58](question-catalogue.md#tt-58), [TT-50](question-catalogue.md#tt-50) |
| Infrastructure: hosted clusters | `docs/technical/infrastructure/infrastructure.md` | [TT-58](question-catalogue.md#tt-58), [TT-66](question-catalogue.md#tt-66) |
| Performance and capacity: memory of the laptop profile | `docs/technical/infrastructure/performance-and-capacity.md` | [TT-57](question-catalogue.md#tt-57), [TT-65](question-catalogue.md#tt-65) |
| Performance and capacity: targets and resource profiles | `docs/technical/infrastructure/performance-and-capacity.md` | [TT-65](question-catalogue.md#tt-65) |
| Performance and capacity: reporting | `docs/technical/infrastructure/performance-and-capacity.md` | [TT-40](question-catalogue.md#tt-40) |
| Performance and capacity: cache | `docs/technical/infrastructure/performance-and-capacity.md` | [TT-65](question-catalogue.md#tt-65), [TT-34](question-catalogue.md#tt-34) |
| A2A | `docs/technical/interfaces/a2a.md` | [TT-45](question-catalogue.md#tt-45) |
| API: how a service is served | `docs/technical/interfaces/api.md` | [TT-08](question-catalogue.md#tt-08) |
| API: OpenAPI, request collection, typed client, refusals | `docs/technical/interfaces/api.md` | [TT-44](question-catalogue.md#tt-44), [TT-73](question-catalogue.md#tt-73), [TT-48](question-catalogue.md#tt-48) |
| API: company and user headers | `docs/technical/interfaces/api.md` | [TT-29](question-catalogue.md#tt-29), [TT-44](question-catalogue.md#tt-44) |
| API: style | `docs/technical/interfaces/api.md` | [TT-44](question-catalogue.md#tt-44) |
| API: authentication | `docs/technical/interfaces/api.md` | [TT-47](question-catalogue.md#tt-47) |
| MCP | `docs/technical/interfaces/mcp.md` | [TT-45](question-catalogue.md#tt-45) |
| Plugin SDK and developer experience | `docs/technical/interfaces/plugin-sdk.md` | [TT-31](question-catalogue.md#tt-31) |
| AI operations: serving | `docs/technical/operations/ai-operations.md` | [TT-53](question-catalogue.md#tt-53) |
| AI operations: speech and embeddings | `docs/technical/operations/ai-operations.md` | [TT-53](question-catalogue.md#tt-53) |
| AI operations: quality | `docs/technical/operations/ai-operations.md` | [TT-54](question-catalogue.md#tt-54) |
| AI operations: prompts and agents | `docs/technical/operations/ai-operations.md` | [TT-54](question-catalogue.md#tt-54) |
| DevOps: work contract | `docs/technical/operations/devops.md` | [TT-56](question-catalogue.md#tt-56) |
| DevOps: GitOps | `docs/technical/operations/devops.md` | [TT-58](question-catalogue.md#tt-58) |
| DevOps: environments | `docs/technical/operations/devops.md` | [TT-13](question-catalogue.md#tt-13) |
| DevOps: on-call | `docs/technical/operations/devops.md` | [TT-63](question-catalogue.md#tt-63) |
| DevOps: DevOps agents as a team | `docs/technical/operations/devops.md` | [TT-56](question-catalogue.md#tt-56) |
| Observability: signals | `docs/technical/operations/observability.md` | [TT-62](question-catalogue.md#tt-62) |
| Observability: what customers see | `docs/technical/operations/observability.md` | [TT-62](question-catalogue.md#tt-62) |
| Observability: service levels | `docs/technical/operations/observability.md` | [TT-62](question-catalogue.md#tt-62), [TT-67](question-catalogue.md#tt-67) |
| Observability: AI | `docs/technical/operations/observability.md` | [TT-62](question-catalogue.md#tt-62), [TT-53](question-catalogue.md#tt-53) |
| Operations: what runs | `docs/technical/operations/operations.md` | [TT-27](question-catalogue.md#tt-27), [TT-57](question-catalogue.md#tt-57) |
| Operations: images | `docs/technical/operations/operations.md` | [TT-59](question-catalogue.md#tt-59) |
| Operations: logs | `docs/technical/operations/operations.md` | [TT-06](question-catalogue.md#tt-06), [TT-62](question-catalogue.md#tt-62) |
| Operations: backups | `docs/technical/operations/operations.md` | [TT-60](question-catalogue.md#tt-60) |
| Operations: upgrades | `docs/technical/operations/operations.md` | [TT-61](question-catalogue.md#tt-61) |
| Security: sign-in | `docs/technical/security/security.md` | [TT-47](question-catalogue.md#tt-47) |
| Security: rights | `docs/technical/security/security.md` | [TT-48](question-catalogue.md#tt-48) |
| Security: secrets | `docs/technical/security/security.md` | [TT-49](question-catalogue.md#tt-49) |
| Security: compliance | `docs/technical/security/security.md` | [TT-50](question-catalogue.md#tt-50) |
| Supply chain: dependencies | `docs/technical/security/supply-chain-and-licences.md` | [TT-51](question-catalogue.md#tt-51) |
| Supply chain: integrity | `docs/technical/security/supply-chain-and-licences.md` | [TT-51](question-catalogue.md#tt-51), [TT-59](question-catalogue.md#tt-59) |
| Supply chain: the open-core boundary | `docs/technical/security/supply-chain-and-licences.md` | [TT-51](question-catalogue.md#tt-51), [FT-05](question-catalogue.md#ft-05) |
| Supply chain: AI models | `docs/technical/security/supply-chain-and-licences.md` | [TT-51](question-catalogue.md#tt-51), [TT-53](question-catalogue.md#tt-53) |
| Architecture: chapter index | `docs/technical/architecture/README.md` | [TT-24](question-catalogue.md#tt-24) |
| Data: chapter index | `docs/technical/data/README.md` | [TT-24](question-catalogue.md#tt-24) |
| Delivery: chapter index | `docs/technical/delivery/README.md` | [TT-24](question-catalogue.md#tt-24) |
| Infrastructure: chapter index | `docs/technical/infrastructure/README.md` | [TT-24](question-catalogue.md#tt-24) |
| Interfaces: chapter index | `docs/technical/interfaces/README.md` | [TT-24](question-catalogue.md#tt-24) |
| Operations: chapter index | `docs/technical/operations/README.md` | [TT-24](question-catalogue.md#tt-24) |
| Security: chapter index | `docs/technical/security/README.md` | [TT-24](question-catalogue.md#tt-24) |

## 📏 5. Coding rules, harness, CI, infrastructure and UX

`AGENT.md` section by section, `CLAUDE.md`, the 33 TKT rules, the harness in `.claude/`, the CI in `.github/`,
`infra/`, `compose.e2e.yaml`, the QA fleet, `docs/specs/04-ux/` and the index of `docs/specs/`.

| SimpleERP topic | Source | Catalogue topic |
| --- | --- | --- |
| Commands: install, lint, format, type check, test; format only edited files | `AGENT.md` | [TT-01](question-catalogue.md#tt-01) |
| CI runs every check for what the change touches | `AGENT.md` | [TT-12](question-catalogue.md#tt-12) |
| Layout: the api, service, storage layers of each service | `AGENT.md` | [TT-28](question-catalogue.md#tt-28) |
| Every service a regular application, no command line, the application way of each command | `AGENT.md` | [TT-08](question-catalogue.md#tt-08) |
| Models library: every model defined once, by kind; importers map | `AGENT.md` | [TT-07](question-catalogue.md#tt-07), [TT-02](question-catalogue.md#tt-02) |
| Mono-repo: back end and front end apart, workspaces, packs, infra, qa, tests | `AGENT.md` | [TT-02](question-catalogue.md#tt-02) |
| Mono-repo: services never import each other, call through the API, publish events | `AGENT.md` | [TT-27](question-catalogue.md#tt-27), [TT-32](question-catalogue.md#tt-32) |
| Mono-repo: one image per service and front end, multi-stage, root build context | `AGENT.md` | [TT-59](question-catalogue.md#tt-59) |
| Mono-repo: front ends, package scope, screens from mock-ups, Playwright on real images | `AGENT.md` | [TT-73](question-catalogue.md#tt-73), [TT-72](question-catalogue.md#tt-72) |
| Mono-repo: CI/CD steps in order | `AGENT.md` | [TT-12](question-catalogue.md#tt-12) |
| Rules a test enforces | `AGENT.md` | [TT-17](question-catalogue.md#tt-17) |
| File shape: one class per file, enums and exceptions grouped | `AGENT.md` | [TT-03](question-catalogue.md#tt-03), [TT-05](question-catalogue.md#tt-05), [TT-07](question-catalogue.md#tt-07) |
| File shape: shared public method names share a base class | `AGENT.md` | [TT-03](question-catalogue.md#tt-03) |
| File shape: five files per folder at most | `AGENT.md` | [TT-03](question-catalogue.md#tt-03) |
| File shape: one folder per entity | `AGENT.md` | [TT-03](question-catalogue.md#tt-03) |
| File shape: nothing at module level, constants as class attributes | `AGENT.md` | [TT-03](question-catalogue.md#tt-03) |
| File shape: member order, banners, async after sync | `AGENT.md` | [TT-03](question-catalogue.md#tt-03) |
| File shape: task graph nodes | `AGENT.md` | [TT-03](question-catalogue.md#tt-03), [TT-33](question-catalogue.md#tt-33) |
| Lifecycle and factories | `AGENT.md` | [TT-08](question-catalogue.md#tt-08) |
| Imports | `AGENT.md` | [TT-04](question-catalogue.md#tt-04) |
| Typing | `AGENT.md` | [TT-04](question-catalogue.md#tt-04) |
| Naming | `AGENT.md` | [TT-04](question-catalogue.md#tt-04) |
| Docstrings and comments | `AGENT.md` | [TT-04](question-catalogue.md#tt-04) |
| Exceptions | `AGENT.md` | [TT-05](question-catalogue.md#tt-05) |
| Messages | `AGENT.md` | [TT-05](question-catalogue.md#tt-05) |
| Logging | `AGENT.md` | [TT-06](question-catalogue.md#tt-06) |
| Pydantic models | `AGENT.md` | [TT-07](question-catalogue.md#tt-07) |
| Data and enums; secrets in a secret store | `AGENT.md` | [TT-07](question-catalogue.md#tt-07), [TT-49](question-catalogue.md#tt-49) |
| Tests | `AGENT.md` | [TT-09](question-catalogue.md#tt-09), [TT-71](question-catalogue.md#tt-71) |
| READMEs | `AGENT.md` | [TT-24](question-catalogue.md#tt-24) |
| Harness code | `AGENT.md` | [TT-17](question-catalogue.md#tt-17), [TT-03](question-catalogue.md#tt-03) |
| Formatting and prose | `AGENT.md` | [TT-04](question-catalogue.md#tt-04) |
| Class layout: async after sync | `CLAUDE.md` | [TT-03](question-catalogue.md#tt-03) |
| Layout decided once, the transition over | `CLAUDE.md` | [TT-02](question-catalogue.md#tt-02) |
| Rules: an index every session loads, a page per rule, enforcers, gaps closed | `CLAUDE.md` | [TT-17](question-catalogue.md#tt-17) |
| Specifications: one page per item, templates, mock-ups, design pages | `CLAUDE.md` | [TT-22](question-catalogue.md#tt-22), [FT-15](question-catalogue.md#ft-15) |
| Roadmap: a page per phase, the ticket graph | `CLAUDE.md` | [FT-25](question-catalogue.md#ft-25), [TT-18](question-catalogue.md#tt-18) |
| Tickets: plan, approval, run, code review, commit and pull request | `CLAUDE.md` | [TT-18](question-catalogue.md#tt-18) |
| Commands: tickets, board, release, publish | `CLAUDE.md` | [TT-19](question-catalogue.md#tt-19), [TT-14](question-catalogue.md#tt-14), [TT-23](question-catalogue.md#tt-23), [TT-11](question-catalogue.md#tt-11) |
| Progress every 2 minutes | `CLAUDE.md` | [TT-19](question-catalogue.md#tt-19) |
| Customer issues | `CLAUDE.md` | [TT-15](question-catalogue.md#tt-15) |
| GitFlow | `CLAUDE.md` | [TT-11](question-catalogue.md#tt-11) |
| Harness code | `CLAUDE.md` | [TT-17](question-catalogue.md#tt-17) |
| Agents: tiers, workflows, clean up, READMEs | `CLAUDE.md` | [TT-16](question-catalogue.md#tt-16), [TT-19](question-catalogue.md#tt-19), [TT-24](question-catalogue.md#tt-24) |
| TKT-1 Roadmap tickets, one folder each | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18) |
| TKT-2 TICKET.md | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18) |
| TKT-3 The plan and its approval | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18) |
| TKT-4 Parallel by design | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19) |
| TKT-5 Worktrees, hand-offs and one commit per ticket | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19) |
| TKT-6 Done | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18) |
| TKT-7 Models and cost (balanced tier) | `.claude/rules/tickets.md` | [TT-16](question-catalogue.md#tt-16) |
| TKT-8 No invented facts | `.claude/rules/tickets.md` | [TT-22](question-catalogue.md#tt-22), [TT-18](question-catalogue.md#tt-18) |
| TKT-9 Progress every 2 minutes | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19) |
| TKT-10 Elapsed time and tokens in PROGRESS.md | `.claude/rules/tickets.md` | [TT-20](question-catalogue.md#tt-20) |
| TKT-11 Re-running continues | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19) |
| TKT-12 The review converges | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18) |
| TKT-13 Hooks format and check before hand-back | `.claude/rules/tickets.md` | [TT-17](question-catalogue.md#tt-17) |
| TKT-14 EXPLAIN.md and IMPLEMENTATION.md | `.claude/rules/tickets.md` | [TT-24](question-catalogue.md#tt-24), [TT-18](question-catalogue.md#tt-18) |
| TKT-15 GitFlow on GitHub | `.claude/rules/tickets.md` | [TT-11](question-catalogue.md#tt-11) |
| TKT-16 Several tickets at once | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19) |
| TKT-17 The board | `.claude/rules/tickets.md` | [TT-14](question-catalogue.md#tt-14) |
| TKT-18 The person reviews the code before the push | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18) |
| TKT-19 Blocking files go back to their owner | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19) |
| TKT-20 An issue with its child issues, or a group of issues | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18) |
| TKT-21 Front-end tickets list their screens and test them with Playwright | `.claude/rules/tickets.md` | [TT-72](question-catalogue.md#tt-72) |
| TKT-22 Every rule names what enforces it | `.claude/rules/tickets.md` | [TT-17](question-catalogue.md#tt-17) |
| TKT-23 One definition of done, and commands that can run again | `.claude/rules/tickets.md` | [TT-18](question-catalogue.md#tt-18), [TT-19](question-catalogue.md#tt-19) |
| TKT-24 Harness scripts run anywhere | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19), [TT-10](question-catalogue.md#tt-10) |
| TKT-25 A branch lives as long as its work | `.claude/rules/tickets.md` | [TT-11](question-catalogue.md#tt-11) |
| TKT-26 A release reaches master by itself | `.claude/rules/tickets.md` | [TT-23](question-catalogue.md#tt-23) |
| TKT-27 The harness cleans up after itself | `.claude/rules/tickets.md` | [TT-19](question-catalogue.md#tt-19) |
| TKT-28 Always push with automerge | `.claude/rules/tickets.md` | [TT-11](question-catalogue.md#tt-11) |
| TKT-29 Every README explains its folder like the root one | `.claude/rules/tickets.md` | [TT-24](question-catalogue.md#tt-24) |
| TKT-30 A harness-efficiency report after each phase | `.claude/rules/tickets.md` | [TT-20](question-catalogue.md#tt-20) |
| TKT-31 In the CI, each agent acts as its role | `.claude/rules/tickets.md` | [TT-16](question-catalogue.md#tt-16), [TT-56](question-catalogue.md#tt-56), [TT-21](question-catalogue.md#tt-21) |
| TKT-32 Agent-team workers commit on own branches | `.claude/rules/tickets.md` | [TT-56](question-catalogue.md#tt-56), [TT-19](question-catalogue.md#tt-19) |
| TKT-33 Harness code follows AGENT.md | `.claude/rules/tickets.md` | [TT-17](question-catalogue.md#tt-17) |
| Agents of the harness and their kinds | `.claude/agents/` | [TT-16](question-catalogue.md#tt-16), [TT-19](question-catalogue.md#tt-19) |
| Hooks: format edited files, check touched layers, guard Git, ownership and role | `.claude/hooks/` | [TT-17](question-catalogue.md#tt-17) |
| Skills: board, efficiency, issue plan and run, README, release, ticket | `.claude/skills/` | [TT-14](question-catalogue.md#tt-14), [TT-20](question-catalogue.md#tt-20), [TT-18](question-catalogue.md#tt-18), [TT-24](question-catalogue.md#tt-24), [TT-23](question-catalogue.md#tt-23) |
| Workflows: ticket plan and ticket run | `.claude/workflows/` | [TT-18](question-catalogue.md#tt-18), [TT-19](question-catalogue.md#tt-19) |
| Agent roles in CI, their tools, limits and budgets | `.claude/roles.json` | [TT-16](question-catalogue.md#tt-16), [TT-56](question-catalogue.md#tt-56), [TT-20](question-catalogue.md#tt-20) |
| Settings and permissions of the AI coding tool | `.claude/settings.json` | [TT-16](question-catalogue.md#tt-16) |
| Load control of checks | `docs/harness/check-load.md` | [TT-19](question-catalogue.md#tt-19) |
| Progress report | `docs/harness/progress-report.md` | [TT-19](question-catalogue.md#tt-19) |
| Rule pages | `docs/harness/rules/` | [TT-17](question-catalogue.md#tt-17) |
| Workflow Agent check | `.github/workflows/agent-check.yml` | [TT-56](question-catalogue.md#tt-56) |
| Workflow agent-draft-pull-request | `.github/workflows/agent-draft-pull-request.yml` | [TT-56](question-catalogue.md#tt-56) |
| Workflow Agent fix | `.github/workflows/agent-fix.yml` | [TT-56](question-catalogue.md#tt-56) |
| Workflow Agent | `.github/workflows/agent.yml` | [TT-56](question-catalogue.md#tt-56) |
| Workflow approval-guard | `.github/workflows/approval-guard.yml` | [TT-15](question-catalogue.md#tt-15), [TT-21](question-catalogue.md#tt-21) |
| Workflow automerge | `.github/workflows/automerge.yml` | [TT-11](question-catalogue.md#tt-11) |
| Workflow Bug | `.github/workflows/bug.yml` | [TT-15](question-catalogue.md#tt-15), [TT-56](question-catalogue.md#tt-56), [TT-43](question-catalogue.md#tt-43) |
| Workflow ci | `.github/workflows/ci.yml` | [TT-12](question-catalogue.md#tt-12) |
| Workflow Feature study | `.github/workflows/feature-study.yml` | [TT-15](question-catalogue.md#tt-15), [TT-56](question-catalogue.md#tt-56) |
| Workflow gitflow | `.github/workflows/gitflow.yml` | [TT-11](question-catalogue.md#tt-11) |
| Workflow helm | `.github/workflows/helm.yml` | [TT-12](question-catalogue.md#tt-12), [TT-57](question-catalogue.md#tt-57) |
| Workflow images | `.github/workflows/images.yml` | [TT-12](question-catalogue.md#tt-12), [TT-59](question-catalogue.md#tt-59), [TT-51](question-catalogue.md#tt-51), [TT-72](question-catalogue.md#tt-72) |
| Workflow python | `.github/workflows/python.yml` | [TT-12](question-catalogue.md#tt-12), [TT-01](question-catalogue.md#tt-01) |
| Workflow qa-ci | `.github/workflows/qa-ci.yml` | [TT-25](question-catalogue.md#tt-25) |
| Workflow rebase-branches | `.github/workflows/rebase-branches.yml` | [TT-11](question-catalogue.md#tt-11) |
| Workflow release | `.github/workflows/release.yml` | [TT-23](question-catalogue.md#tt-23) |
| Workflow Revisions | `.github/workflows/revisions.yml` | [TT-56](question-catalogue.md#tt-56) |
| Workflow Spec checks | `.github/workflows/spec-checks.yml` | [TT-22](question-catalogue.md#tt-22), [TT-56](question-catalogue.md#tt-56) |
| Workflow Spec pull request | `.github/workflows/spec-pull-request.yml` | [TT-56](question-catalogue.md#tt-56), [TT-22](question-catalogue.md#tt-22) |
| Workflow Specs feature | `.github/workflows/specs-feature.yml` | [TT-56](question-catalogue.md#tt-56), [TT-14](question-catalogue.md#tt-14) |
| Workflow stage | `.github/workflows/stage.yml` | [TT-13](question-catalogue.md#tt-13) |
| Workflow terraform | `.github/workflows/terraform.yml` | [TT-12](question-catalogue.md#tt-12), [TT-58](question-catalogue.md#tt-58) |
| Workflow Triage | `.github/workflows/triage.yml` | [TT-15](question-catalogue.md#tt-15), [TT-56](question-catalogue.md#tt-56) |
| Workflow typescript | `.github/workflows/typescript.yml` | [TT-12](question-catalogue.md#tt-12), [TT-01](question-catalogue.md#tt-01) |
| Workflow Work contract gate | `.github/workflows/work-contract-gate.yml` | [TT-56](question-catalogue.md#tt-56) |
| Workflow Work contract | `.github/workflows/work-contract.yml` | [TT-56](question-catalogue.md#tt-56) |
| Issue forms for bugs and feature requests | `.github/ISSUE_TEMPLATE/` | [TT-15](question-catalogue.md#tt-15) |
| Private reporting of vulnerabilities | `.github/ISSUE_TEMPLATE/config.yml` | [TT-50](question-catalogue.md#tt-50), [TT-15](question-catalogue.md#tt-15) |
| Host applications of the agents and allowed bots | `.github/apps/` | [TT-56](question-catalogue.md#tt-56), [TT-10](question-catalogue.md#tt-10) |
| Composite actions: agents' token, run checkpoint and resume | `.github/actions/` | [TT-56](question-catalogue.md#tt-56) |
| Agents' prompts for triage and bugs | `.github/prompts/` | [TT-56](question-catalogue.md#tt-56) |
| Protected branches ruleset | `.github/rulesets/protected-branches.json` | [TT-11](question-catalogue.md#tt-11) |
| Weekly dependency updates, pinned actions | `.github/dependabot.yml` | [TT-12](question-catalogue.md#tt-12), [TT-51](question-catalogue.md#tt-51) |
| Pull request template | `.github/pull_request_template.md` | [TT-11](question-catalogue.md#tt-11) |
| CI scripts and their package | `.github/scripts/` | [TT-12](question-catalogue.md#tt-12), [TT-17](question-catalogue.md#tt-17) |
| Compose profiles: one server and laptop, install, machine check, memory measure | `infra/compose/` | [TT-57](question-catalogue.md#tt-57), [TT-65](question-catalogue.md#tt-65) |
| Helm charts of the services and of the CI runners | `infra/helm/` | [TT-57](question-catalogue.md#tt-57), [TT-12](question-catalogue.md#tt-12) |
| Terraform: clouds, DNS, network, Kubernetes cluster, registry, storage, releases, runner groups | `infra/terraform/` | [TT-58](question-catalogue.md#tt-58), [TT-12](question-catalogue.md#tt-12), [TT-59](question-catalogue.md#tt-59) |
| Throwaway stack of the real images for end-to-end tests | `compose.e2e.yaml` | [TT-72](question-catalogue.md#tt-72), [TT-13](question-catalogue.md#tt-13) |
| QA persona fleet | `qa/docs/SIMPLEERP-QA-FLEET.md` | [TT-25](question-catalogue.md#tt-25) |
| UX principles | `docs/specs/04-ux/principles.md` | [FT-16](question-catalogue.md#ft-16), [TT-74](question-catalogue.md#tt-74) |
| Visual identity: Brand | `docs/specs/04-ux/visual-identity/brand.md` | [FT-16](question-catalogue.md#ft-16) |
| Visual identity: Colours | `docs/specs/04-ux/visual-identity/colours.md` | [FT-16](question-catalogue.md#ft-16) |
| Visual identity: Iconography | `docs/specs/04-ux/visual-identity/iconography.md` | [FT-16](question-catalogue.md#ft-16) |
| Visual identity: Imagery | `docs/specs/04-ux/visual-identity/imagery.md` | [FT-16](question-catalogue.md#ft-16) |
| Visual identity: Logo | `docs/specs/04-ux/visual-identity/logo.md` | [FT-16](question-catalogue.md#ft-16) |
| Visual identity: Motion | `docs/specs/04-ux/visual-identity/motion.md` | [FT-16](question-catalogue.md#ft-16) |
| Visual identity: Tone of voice | `docs/specs/04-ux/visual-identity/tone-of-voice.md` | [FT-16](question-catalogue.md#ft-16) |
| Visual identity: Typography | `docs/specs/04-ux/visual-identity/typography.md` | [FT-16](question-catalogue.md#ft-16) |
| Design system: Accessibility | `docs/specs/04-ux/design-system/accessibility.md` | [TT-68](question-catalogue.md#tt-68) |
| Design system: Layout grid | `docs/specs/04-ux/design-system/layout-grid.md` | [TT-74](question-catalogue.md#tt-74) |
| Design system: Responsive | `docs/specs/04-ux/design-system/responsive.md` | [TT-74](question-catalogue.md#tt-74), [TT-75](question-catalogue.md#tt-75) |
| Design system: Tokens | `docs/specs/04-ux/design-system/tokens.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-01 Button | `docs/specs/04-ux/design-system/components/c-01-button.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-02 Form field | `docs/specs/04-ux/design-system/components/c-02-form-field.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-03 Data table | `docs/specs/04-ux/design-system/components/c-03-data-table.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-04 Card | `docs/specs/04-ux/design-system/components/c-04-card.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-05 Modal | `docs/specs/04-ux/design-system/components/c-05-modal.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-06 Toast | `docs/specs/04-ux/design-system/components/c-06-toast.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-07 Tabs | `docs/specs/04-ux/design-system/components/c-07-tabs.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-08 Navigation | `docs/specs/04-ux/design-system/components/c-08-navigation.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-09 Chart | `docs/specs/04-ux/design-system/components/c-09-chart.md` | [TT-74](question-catalogue.md#tt-74), [FT-18](question-catalogue.md#ft-18) |
| Component: C-10 Empty state | `docs/specs/04-ux/design-system/components/c-10-empty-state.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-11 Chat panel | `docs/specs/04-ux/design-system/components/c-11-chat-panel.md` | [TT-74](question-catalogue.md#tt-74), [FT-20](question-catalogue.md#ft-20) |
| Component: C-12 File upload | `docs/specs/04-ux/design-system/components/c-12-file-upload.md` | [TT-74](question-catalogue.md#tt-74), [TT-39](question-catalogue.md#tt-39) |
| Component: C-13 Stepper | `docs/specs/04-ux/design-system/components/c-13-stepper.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-14 Timeline | `docs/specs/04-ux/design-system/components/c-14-timeline.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-15 Facet panel | `docs/specs/04-ux/design-system/components/c-15-facet-panel.md` | [TT-74](question-catalogue.md#tt-74) |
| Component: C-16 KPI strip | `docs/specs/04-ux/design-system/components/c-16-kpi-strip.md` | [TT-74](question-catalogue.md#tt-74), [FT-18](question-catalogue.md#ft-18) |
| Component: C-17 Map | `docs/specs/04-ux/design-system/components/c-17-map.md` | [TT-74](question-catalogue.md#tt-74), [TT-42](question-catalogue.md#tt-42) |
| Component: C-18 Plan | `docs/specs/04-ux/design-system/components/c-18-plan.md` | [TT-74](question-catalogue.md#tt-74), [TT-42](question-catalogue.md#tt-42) |
| Pattern: Aggregated list view | `docs/specs/04-ux/design-system/patterns/aggregated-list-view.md` | [FT-14](question-catalogue.md#ft-14), [TT-40](question-catalogue.md#tt-40) |
| Pattern: Approval | `docs/specs/04-ux/design-system/patterns/approval.md` | [TT-74](question-catalogue.md#tt-74), [FT-10](question-catalogue.md#ft-10) |
| Pattern: Bulk actions | `docs/specs/04-ux/design-system/patterns/bulk-actions.md` | [TT-74](question-catalogue.md#tt-74) |
| Pattern: Error messages | `docs/specs/04-ux/design-system/patterns/error-messages.md` | [TT-05](question-catalogue.md#tt-05), [TT-74](question-catalogue.md#tt-74) |
| Pattern: Import export | `docs/specs/04-ux/design-system/patterns/import-export.md` | [TT-74](question-catalogue.md#tt-74), [TT-36](question-catalogue.md#tt-36) |
| Pattern: List detail | `docs/specs/04-ux/design-system/patterns/list-detail.md` | [TT-74](question-catalogue.md#tt-74) |
| Pattern: Search and filter | `docs/specs/04-ux/design-system/patterns/search-and-filter.md` | [FT-14](question-catalogue.md#ft-14), [TT-40](question-catalogue.md#tt-40) |
| Pattern: Wizard | `docs/specs/04-ux/design-system/patterns/wizard.md` | [TT-74](question-catalogue.md#tt-74) |
| Views and journeys per persona | `docs/specs/04-ux/views/` | [FT-14](question-catalogue.md#ft-14), [FT-06](question-catalogue.md#ft-06) |
| HTML mock-ups of every screen state | `docs/specs/04-ux/mockups/` | [FT-15](question-catalogue.md#ft-15) |
| Specifications index: vision | `docs/specs/README.md` | [FT-01](question-catalogue.md#ft-01), [FT-02](question-catalogue.md#ft-02), [FT-03](question-catalogue.md#ft-03), [FT-04](question-catalogue.md#ft-04), [FT-05](question-catalogue.md#ft-05), [FT-25](question-catalogue.md#ft-25), [FT-27](question-catalogue.md#ft-27) |
| Specifications index: users, roles and example companies | `docs/specs/README.md` | [FT-06](question-catalogue.md#ft-06), [FT-07](question-catalogue.md#ft-07) |
| Specifications index: functional capabilities | `docs/specs/README.md` | [FT-08](question-catalogue.md#ft-08), [FT-09](question-catalogue.md#ft-09), [FT-10](question-catalogue.md#ft-10), [FT-11](question-catalogue.md#ft-11), [FT-12](question-catalogue.md#ft-12) |
| Specifications index: technical capabilities | `docs/specs/README.md` | [TT-22](question-catalogue.md#tt-22) |
| Specifications index: UX | `docs/specs/README.md` | [FT-14](question-catalogue.md#ft-14), [FT-15](question-catalogue.md#ft-15), [FT-16](question-catalogue.md#ft-16), [TT-74](question-catalogue.md#tt-74) |
| Specifications index: non-functional requirements | `docs/specs/README.md` | [TT-65](question-catalogue.md#tt-65), [TT-66](question-catalogue.md#tt-66), [TT-67](question-catalogue.md#tt-67), [TT-68](question-catalogue.md#tt-68), [TT-50](question-catalogue.md#tt-50), [TT-52](question-catalogue.md#tt-52), [TT-60](question-catalogue.md#tt-60) |
| Specifications index: decisions and questions | `docs/specs/README.md` | [TT-22](question-catalogue.md#tt-22), [FT-28](question-catalogue.md#ft-28) |
| Specifications index: sectors | `docs/specs/README.md` | [FT-24](question-catalogue.md#ft-24) |
| Specifications index: waiting for the owner and the lawyer | `docs/specs/README.md` | [FT-28](question-catalogue.md#ft-28), [FT-23](question-catalogue.md#ft-23) |
| Specifications index: country packs | `docs/specs/README.md` | [TT-41](question-catalogue.md#tt-41), [FT-23](question-catalogue.md#ft-23) |
| Specifications index: templates, the status board | `docs/specs/README.md` | [TT-22](question-catalogue.md#tt-22), [FT-25](question-catalogue.md#ft-25) |
| Per-capability pages: AI, integrations, notifications, permissions, regulatory, reports, open questions | `docs/specs/02-functional/` | [FT-20](question-catalogue.md#ft-20), [FT-19](question-catalogue.md#ft-19), [FT-17](question-catalogue.md#ft-17), [FT-13](question-catalogue.md#ft-13), [FT-23](question-catalogue.md#ft-23), [FT-18](question-catalogue.md#ft-18), [FT-28](question-catalogue.md#ft-28) |

## 🚧 Gaps

None: every topic found in the five source groups maps to at least one catalogue topic. Some are generalised rather
than copied, and the catalogue holds the source project's choice as an option or an example, never as the tool's default:

| Source project topic | Generalised as |
| --- | --- |
| Companies and data isolation (T1) | Multi-tenancy and data isolation, `TT-29` |
| Legal corpora and country packs (T11, TC-04) | Reference corpora and domain rules by date, `TT-41` |
| Legal rules in France, e-invoicing platforms, sector technical standards | The domain's legal obligations, `FT-23`, and the licences of reference sources, `TT-41` |
| Named products (Keycloak, Milvus, PostgreSQL, OpenBao, Loki, Argo CD, OVHcloud, Scaleway) | Options of their topics, for example a self-hosted identity provider in `TT-47` |
| The AGPL licence of the product and its plugins (D9, D377) | The licence questions of `FT-05` and `TT-31` |
| The hosted edition's closed services (D388) | Editions in `FT-05`, the open-core boundary in `TT-51` |
| The DevOps agents (F25, TC-24) | AI agents on the code and in operations, `TT-56` |
| `master` and `develop` | The main and the development branches, `TT-11` |

---

⬅️ [Question catalogue](question-catalogue.md) · ⬆️ [Up](README.md)
