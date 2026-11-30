# ClinGEO

**AI visibility and content operations for clinics**

[Explore ClinGEO](https://www.clingeo.com/en) · [Explore Content Hub](https://www.clingeo.com/en/content-hub) · [Back to portfolio](../README.md)

## The product problem

Clinic teams need to understand how their services appear in AI-generated answers and what they should improve next. Visibility analysis becomes more useful when it connects to concrete technical fixes, content priorities and a controlled publishing workflow.

ClinGEO brings those activities into a specialist SaaS product for clinics.

## What the product does

- Analyses clinic and service visibility by location, extracting mentions, domains, positions and competing providers from AI responses.
- Combines technical, content, local and credibility assessments with actionable recommendations.
- Turns audit findings, competitor gaps and manual priorities into content opportunities and briefs.
- Supports research-backed article generation, editing, rendered previews, version comparison and reviewer approval.
- Checks publishing readiness, integrates with WordPress and retains publication history and performance context.

Human review stays in the editorial workflow. Visibility signals inform decisions; they do not guarantee recommendations by an AI provider.

## Product and technical work

My contribution spans the proposition, product logic, APIs, analytics, automation, content workflows and releases. A central product decision is to connect diagnosis to action: the same clinic context should help explain visibility gaps and inform what the team writes or changes next.

The implementation separates reusable visibility logic and content components from application orchestration. The content pipeline keeps briefs, research context, drafts, review state and publication readiness connected across stages.

**Technology:** TypeScript, Next.js, React, Supabase/PostgreSQL, LLM APIs, retrieval patterns, WordPress integrations and Vercel.

## Multi-agent communication, visualised

ClinGEO connects specialist research, writing and review around shared clinic context. The communication is the focus here: **who assigns the task, what evidence comes back, which reviewer requests a revision and what reaches the human editor**. Labelled messages move across the detailed workstream maps.

### Audit agents: delegate, return, hand off

The Audit Lead delegates technical, content, E-E-A-T, local and competitor work. Specialist results bring page-level findings and evidence back into the shared context. A prioritised opportunity then passes to content orchestration. The underlying map preserves **15 groups and 58 audit checks/signals**.

![Animated communication across ClinGEO audit workstreams, with moving sender, recipient and payload labels for tasks, results and the content handoff.](../assets/clingeo-multi-agent-audit.gif)

### Content agents: research, challenge, revise

Research passes a brief and prepared source passages to the writer. Parallel quality checks return feedback, evidence verification hands the current article to a separate coverage review, and flagged claims can lead to recovery and revision. Changed drafts receive fresh checks before the article and evidence reach a human editor. The underlying map preserves **15 groups and 55 workflow elements**.

![Animated ClinGEO content-agent communication showing source handoffs, quality feedback, coverage review, source recovery, revision and human editorial approval.](../assets/clingeo-multi-agent-content.gif)

### Guardrails for medical content

The workflow combines clinic-specific restrictions and structured-output contracts with claim-to-source verification, citation checks and article-wide coverage review. Version-bound evidence and rechecks help keep review attached to the current draft. Human editorial approval remains an explicit publishing requirement.

### Evaluation beyond the individual article

A separate evaluation harness compares prompt/model profiles on versioned briefs and source snapshots. Its structure separates tuning and holdout cases, writer and research modes, critic assessments and human acceptance labels. Reporting includes supported-claim coverage, failure types, review coverage, acceptance, latency and cost. These are evaluation capabilities; no benchmark scores or clinical performance claims are asserted here.

*Illustrative exchanges derived from the implementation. Role names are presentation aliases for orchestration stages and specialist workstreams; feedback and recovery paths are conditional.* [Full-size audit view](../assets/clingeo-multi-agent-audit.png) · [Full-size content view](../assets/clingeo-multi-agent-content.png) · [Architecture, guardrails and evaluation structure](clingeo-workflow-architecture.md).

## Public preview

![ClinGEO Content Hub public page](../assets/clingeo-content-hub.jpg)

Public Content Hub page, captured on 13 October 2026. This is the public product presentation; authenticated clinic workspaces are not shown.

## Implementation scale

| Measure                                         |                Count |
| ----------------------------------------------- | -------------------: |
| Selected visibility and content modules         |  88,718 source lines |
| Application source, including shared foundation | 294,688 source lines |
| Separate test source                            | 163,522 source lines |

The measured snapshot was committed on 9 October 2026. The selected-module count covers the visibility engine, reusable Content Hub components and selected content/assistant libraries. It excludes much of the surrounding application UI, API routing and infrastructure.

[Read the measurement methodology](../metrics/README.md). Codebase size is reported separately from authorship, adoption and commercial outcomes. The implementation repository is private.
