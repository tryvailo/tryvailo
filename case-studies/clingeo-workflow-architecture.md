# ClinGEO workflow architecture

The portfolio illustrations preserve the multi-level catalog implemented in
ClinGEO's Agent Atlas: workstreams → check groups → individual checks and signals.
The content map also shows the generation spine and feedback paths confirmed by
server code. The diagrams present functional architecture; animated packet timing
is illustrative.

## What the maps count

The audit map contains **5 workstreams, 15 groups and 58 checks/signals**. The
content map contains **5 workstreams, 15 groups and 55 workflow elements**.
These inventories combine agentic/LLM work, computed checks, tools and artifacts;
they are not counts of autonomous agents or checks that necessarily run for every
article. Configuration, content type, available evidence and workflow state affect
execution.

## Implementation mapping

Source inspection: 30 November 2026, local implementation snapshot
`ffbd5d4bf83ca2cc061696123cf83a29af52ee47`. The implementation repository is private.

| Area | Code inspected | Relationship represented |
| --- | --- | --- |
| Hierarchical map | `agent-atlas/atlas-scenario.ts`, `atlas-map.ts` | Five families per map; three groups per family; individual catalog items and convergence paths. |
| Audit execution | `lib/actions/tech-audit.ts`, `content-audit.ts`, `eeat-audit.ts` | Detailed technical/content/trust assessments; technical checks include parallel page and signal work. |
| Generation | `lib/server/content-hub/generation-service.ts` and `pipeline/step-*.ts` | Outline, research, body, SEO, quality, personalization, editorial shield and final evidence processing. |
| Quality fan-out | `pipeline/step-quality.ts` | Computed readability and SEO alongside LLM E-E-A-T, factual and optional schema checks; clinic/content-type rules are appended. |
| Revision and rechecks | `generation-service.ts`, `quality-remediation-service.ts` | A score-gated revision pass, re-scoring, and quality reruns after later text changes. |
| Source evidence | `source-evidence.ts` | Retrieved documents, canonical URLs, claim categories, matching excerpts, citation alignment and content-bound evidence. |
| Coverage pass | `evidence-coverage-review.ts`, `evidence-coverage.ts` | A separate error-finding pass over article segments, checked for complete coverage and current content hash. |
| Recovery | `evidence-recovery-service.ts`, `evidence-editor-service.ts` | Source recovery, revised claims, manual claim review and saved-version handling. |
| Approval | `publication-policy.ts`, `clinical-review.ts` | Human editorial approval. Historical clinical-review records are distinct from the current editorial approval requirement. |

The original Atlas catalog's “Clinical handoff” group is labelled **Editorial
handoff** here to match the current approval model. The topology is a functional
workstream map: it does not imply that every mapped item is a separately deployed
agent, that all workstreams execute concurrently, or that automated checks
establish clinical correctness.

## Full catalogs

### Audit network

**Technical**

- **Crawl & indexing:** robots.txt, Sitemap coverage, llms.txt, Meta noindex, AI crawler rules, X-Robots-Tag.
- **Speed & access:** Desktop PageSpeed, Mobile PageSpeed, HTTPS, Mobile friendliness, External link status, Broken links.
- **Markup & metadata:** Clinic & physician schema, FAQ & review schema, Language attribute, Title quality, Description quality, Canonical validity.

**Content**

- **Service coverage:** Specialty pages, Service pages, Service detail, Pricing information, Doctor profiles, Procedure schema.
- **Site architecture:** Click depth, Internal links, Orphan pages, Blog footprint, Duplicate pages, Before / after gallery.
- **Text & resources:** Text uniqueness, Filler content, Authoritative links, FAQ coverage, Contact information, Clickable phone.

**E-E-A-T**

- **Experience & expertise:** Article authors, Physician expertise, Clinic experience, Case studies.
- **Trust signals:** Reputation, Licenses, Transparency, Scientific sources.
- **Additional signals:** Privacy policy, Community involvement, Geodata & NAP.

**Local signals**

- **Clinic profile:** Google Business Profile, Reviews, Review responses.
- **Off-site presence:** Local backlinks, Social profiles.
- **On-site signals:** Local business schema.

**Competitors**

- **AI responses:** Recommended clinics, Positions in responses.
- **Service-level analysis:** Service overlap, Competitor mentions.
- **Benchmark:** Relative AI visibility.

### Content orchestration

**Research & brief**

- **Clinic context:** Specialty, Service inventory, Clinic facts, Audience questions.
- **Research inputs:** Audit-derived topics, Research source candidates, PubMed lookup, Source excerpts.
- **Brief package:** Search intent, Article scope, Outline goals, Editorial constraints.

**Draft & links**

- **Draft assembly:** Outline, Body draft, Personalization, Clinic terminology.
- **Internal links:** Relevant service pages, Anchor placement, Related articles.
- **Presentation:** SEO title, Meta description, Target keyword, Structured data.

**Medical quality**

- **E-E-A-T review:** Experience, Expertise, Authoritativeness, Trustworthiness.
- **Clinical content:** Factual accuracy, Clinic-specific quality rules, Medical wording, Editorial shield.
- **Editorial checks:** Readability, Keyword alignment, Schema review.

**Evidence & citations**

- **Claim extraction:** Clinical claims, Clinic claims, Coverage of article sections.
- **Source validation:** Source retrieval, Canonical URLs, Relevant excerpts, Source accessibility.
- **Claim-to-source review:** Match claim to excerpt, Unsupported claims, Verified source entries, Citation placement, Evidence freshness.

**Revision & review**

- **Remediation:** Source recovery, Revise flagged claims, Manual claim review.
- **Version checks:** Saved content hash, Rerun quality checks, Current evidence.
- **Editorial handoff:** Version-specific review, Article & evidence, Open review notes.

## Assets and reproduction

[Audit animation](../assets/clingeo-multi-agent-audit.gif) ·
[Content animation](../assets/clingeo-multi-agent-content.gif) ·
[Full-size audit map](../assets/clingeo-multi-agent-audit.png) ·
[Full-size content map](../assets/clingeo-multi-agent-content.png)

The renderer uses the committed [catalog snapshot](../assets/source/clingeo-workflow-map.json).
With Python 3, Pillow and NumPy installed, regenerate from the repository root:

```sh
python3 assets/source/render_clingeo_workflows.py
```

The default typeface is macOS Avenir Next. For another platform, pass `--font`
with a suitable TTC/TTF path and its `--regular-index` and `--bold-index` (both
usually `0` for a standalone TTF). `--preview` renders the PNG maps only.
