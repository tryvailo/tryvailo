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

## Multi-agent workflows, visualised

These two animations illustrate the communication behind ClinGEO's multi-agent workflows: task delegation, evidence handoffs, parallel checks and revision loops. They connect the visibility problem to a content decision and keep human editorial review visible at the end of the process.

### Audit intelligence

Shared clinic context connects the Audit Lead with five specialist roles: technical, content, medical trust, local signals and AI visibility. Tasks travel out; structured findings and supporting context travel back. Prioritised findings inform the next content brief.

![Animated radial visualisation of ClinGEO's multi-agent audit, showing delegation to five specialist roles, returning evidence and a prioritised handoff.](../assets/clingeo-multi-agent-audit.gif)

### Content operations

The Editorial Lead coordinates site and evidence research before passing a brief to the Medical Writer. Clinical Quality and Source Critic roles check the draft in parallel and return notes for revision. A human clinic reviewer receives the revised draft, citations and review context.

![Animated visualisation of ClinGEO's multi-agent content workflow, showing parallel research, a brief-to-draft handoff, quality and source feedback loops, and human editorial review.](../assets/clingeo-multi-agent-content.gif)

*Illustrative multi-agent workflow visualisations. Agent roles and message paths are simplified for presentation.* Static alternatives: [audit intelligence](../assets/clingeo-multi-agent-audit.png) · [content operations](../assets/clingeo-multi-agent-content.png).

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
