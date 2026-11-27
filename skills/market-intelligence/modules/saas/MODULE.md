---
id: saas
name: SaaS and B2B software
version: 0.1.0
domains: [saas, software, b2b software, subscription software, web app, developer tools]
description: Minimal example module for subscription software markets — pricing pages, review sites, funnel-based finance.
finance_model: finance-model.json
---

# SaaS module (minimal)

A deliberately small second module that proves the core is not tied to one domain. It has no
collector: data comes from public pages read during the study.

## Phase guide

| Core workflow | SaaS specifics |
|---|---|
| landscape | Define the segment by job-to-be-done and buyer (solo, SMB, mid-market, enterprise). Size bottom-up: count of target companies × realistic annual price `[H]`, next to any analyst figure `[E]`. |
| competitor-benchmark | Metrics from vendors' own pages: pricing tiers, free plan, trial length, integrations count, public customer counts `[V]`; traffic or revenue only from third parties `[E]`. Features: core job features, pricing model, onboarding, integrations, support. |
| sentiment | Review sites (G2, Capterra, Trustpilot), Reddit, Hacker News, Product Hunt comments. Codes: price/value, missing feature, onboarding, reliability, support, lock-in. |
| monetization-finance | Pricing models: per seat, usage, tiered, freemium. Model: [finance-model.json](finance-model.json). Payment-processor fees vary by provider and country; cite the provider's page. |
| opportunity-scoring | Core weights. |
| feasibility-mvp | Components: auth, billing, core feature, integrations, admin, compliance (e.g. GDPR, SOC 2 expectations). |

Sources: [sources.md](sources.md).
