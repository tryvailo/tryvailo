# Nolina AI — agent orchestration and evidence validation

I co-built Nolina, contributing product direction, AI workflows and integrations. Its TypeScript/PostgreSQL engine orchestrates specialist LLM stages for web research, account qualification, drafting and reply classification.

## Multi-agent workflows and evidence provenance

Research returns URLs. A separate reader extracts verbatim quotes and timestamps. The qualifier selects evidence by reference and assesses **account fit** and **why now** separately. The engine rejects unknown references. In the company-first workflow, human approval unlocks buyer discovery.

## Deterministic validation and human review

Drafting receives evidence, hypotheses and claim constraints. The validator checks freshness, source grounding and numerical claims. Model-generated summaries cannot substantiate their own numbers. Blocked drafts retain the reason, and role-based drafts require human review. Each draft records its model, prompt fingerprint, evidence snapshot and validation report.

## Regression testing

Fixtures cover fabricated evidence references, expired signals and unsupported numbers. Invalid reply classifications resolve to `unclear`. Provider failures leave replies unclassified for retry.

[**Evidence in motion**](https://github.com/tryvailo#evidence-in-motion) shows the data handoffs and the blocked-draft branch.
