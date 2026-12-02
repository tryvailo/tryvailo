# Aleksandr Tryvailo

**AI Product Leader · Hands-on Agentic AI Builder · Former CPO / COO · UK**

I lead product strategy and build agentic AI systems hands-on. My work spans AI agent orchestration, multi-agent workflows, source-grounded generation, and LLM evaluation.

**I personally built ClinGEO, RightCareHome and Cognac Nation**, owning the proposition, roadmap, user experience and AI implementation. **Nolina AI is a co-built product**, with my contribution identified separately below.

**[Product leadership portfolio — strategy, scale and business outcomes](https://atryvailo.vercel.app/)** · [LinkedIn](https://www.linkedin.com/in/trivaylo/)

## Product leadership in practice

- **Commercial product direction:** as CPO/COO at ORANGEAR/TapMedia, I led a Product organisation of up to 20 PMs and owned pricing, packaging, go-to-market and P&L. I helped evolve an internal platform into a commercial B2B SaaS proposition in response to customer demand.
- **From idea to a paid AI product:** at AUTODOC, I conceived and personally built the original AI Mechanic prototype, then led the team's production delivery and paid launch across 22 markets. Usage was associated with approximately 23% higher average order value.

## Products I build and co-build

### ClinGEO — AI visibility and agentic content operations

[Website](https://www.clingeo.com/en)

A healthcare SEO and AI visibility platform that helps clinic marketing teams understand how their services appear in AI search, identify opportunities and prepare content for expert review.

**My contribution: Product leadership & hands-on AI engineering. Built by me.**

**AI capabilities I have built into the product:**

- **AI visibility intelligence:** AI-response analysis, competitor presence and prioritised growth actions.
- **Agentic content operations:** orchestrated research, writing, revision and generative imagery informed by clinic context.
- **Human-in-the-loop editorial work:** reviewer feedback, version history and approval before publication.
- **Guardrails and evaluation:** source checks, output validation, quality assessment and model evaluation tooling.

**Product focus:** connecting visibility analysis, actionable priorities and content operations in one clinic-marketing product, balancing customer value, quality, human oversight and operating cost.

#### Multi-agent communication, visualised

**Medically grounded content, built through coordinated AI work.** ClinGEO connects specialist research, writing and review around shared clinic context. Tasks carry scope, results carry evidence, and review notes send weak claims back for revision.

**01 · Audit agents exchange tasks and evidence**

Watch the Audit Lead delegate specialist work, receive page-level findings and pass a prioritised content opportunity to Content Hub. Each moving message names its sender, recipient and payload; the detailed audit network stays visible underneath.

![Animated ClinGEO agent communication: labelled task messages move from the Audit Lead to specialist agents, results return with evidence, and a prioritised finding is handed to Content Hub.](assets/clingeo-multi-agent-audit.gif)

**02 · Research, writing and review become a conversation**

Research hands source passages to the writer. Quality and evidence reviewers send findings and revision notes back through the workflow. Source recovery and rechecks feed the next draft before human editorial approval.

**Multi-agent workflows · Structured outputs · Claim-to-source validation · LLM evaluation harness · Human-in-the-loop publishing**

![Animated ClinGEO medical-content workflow with moving sender-to-recipient messages: research results reach the writer, reviewers return feedback, source recovery supplies revision material, and the current draft reaches a human editor.](assets/clingeo-multi-agent-content.gif)

**Guardrails:** clinic-specific restrictions, structured-output validation, source and citation checks, version-aware rechecks and human editorial approval.

**Evals:** a separate evaluation harness compares prompt/model profiles using versioned briefs and source snapshots, critic assessments and human labels, with acceptance, latency and cost reporting.

*Illustrative exchanges based on the implementation; role names represent orchestration stages and specialist workstreams. The underlying maps retain 58 audit checks/signals and 55 content-workflow elements.* [Full-size audit view](assets/clingeo-multi-agent-audit.png) · [Full-size content view](assets/clingeo-multi-agent-content.png) · [Architecture, guardrails and evals](case-studies/clingeo-workflow-architecture.md)

### RightCareHome — AI intelligence for care and funding decisions

[Website](https://www.rightcarehome.co.uk/)

A UK care intelligence platform that turns fragmented information into clearer choices for families, combining LLM-powered analysis with care matching and funding tools.

**My contribution: Product leadership & hands-on AI engineering. Built by me.**

**AI capabilities I have built into the product:**

- **Semantic intelligence:** themes, sentiment, contrasting experiences and concerns in family and staff-related reviews.
- **Customer decision support:** surfacing what families value and bringing evidence into care assessment and matching reports.
- **Personalised funding explanations:** LLM-powered interpretation of care-funding scenarios and practical next steps.
- **Guardrails and evaluation:** factual consistency, uncertainty and the suitability of generated guidance.

**Product focus:** turning fragmented care information into understandable decision journeys, with trust and uncertainty treated as product requirements.

### Nolina AI — evidence-grounded AI orchestration for B2B prospecting

I co-built Nolina, contributing product direction, core AI workflows and integrations. Its TypeScript/PostgreSQL engine orchestrates specialist LLM stages for source discovery, account qualification, message drafting and reply classification.

Research hands off URLs, source readers return verbatim excerpts, and the qualifier selects evidence and assesses account fit and timing. A separate rules engine checks signal freshness and supported numerical claims before drafts can advance.

#### Evidence in motion

**LLM orchestration · Tool-assisted web research · Evidence provenance · Deterministic validation · Human review gates**

![Animated Nolina workflow showing labelled handoffs between research, source reading, qualification, drafting, validation and human review.](assets/nolina-evidence-in-motion.gif)

*Illustrative workflow showing how evidence, qualification decisions and validation results move between stages.* [Architecture, evidence and validation](case-studies/nolina-workflow-architecture.md)

### Cognac Nation — personalised discovery and AI-assisted selection

[Website](https://cognacnation.com/)

A specialist discovery and marketplace platform combining a structured cognac catalogue, personalised selection and AI-assisted explanations.

**My contribution: Product leadership & hands-on AI engineering. Built by me.**

**AI capabilities I have built into the product:**

- **Preference-led discovery:** helping people navigate a specialist catalogue around their tastes and interests.
- **Grounded AI explanations:** making choices understandable through relevant catalogue information.
- **Evaluation and guardrails:** quality checks for recommendations and generated explanations.

**Product focus:** making specialist product discovery accessible and connecting personalised recommendations with a marketplace experience.

## Product leadership & applied AI

**Product strategy · Discovery & value proposition · Roadmaps & prioritisation · Customer journeys · Pricing & go-to-market · Commercial ownership**

**AI agents & orchestration · Semantic analysis · Context grounding · Generative AI · Guardrails · Evaluation & regression testing · Human-in-the-loop workflows · AI cost and quality trade-offs**

Hands-on development with **TypeScript, JavaScript, Node.js, Next.js, Supabase/PostgreSQL and LLM APIs**, using **Claude Code and OpenAI Codex** throughout my development workflow.

## Explore the work

The implementation repositories are private because these are commercial products. I can discuss product decisions, demonstrate selected AI capabilities and walk through technical trade-offs. Demos are agreed per project.

**Request a demo or technical conversation. For products I own, selected code access can be discussed where appropriate, under NDA.**

[Explore my product leadership portfolio](https://atryvailo.vercel.app/) · [Get in touch on LinkedIn](https://www.linkedin.com/in/trivaylo/)
