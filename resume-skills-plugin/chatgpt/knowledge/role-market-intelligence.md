# SKILL: role-market-intelligence

# Role Market Intelligence

Every role is evaluated on a small number of things, and they are rarely the things listed first in a
job posting. A resume that proves those things, in the vocabulary that role is searched by, beats a
resume that is merely well written. This skill builds that understanding for any role, without
relying on a fixed list of roles or keywords, because roles, tools, and titles keep changing.

## Build a role brief

For the target role, at the target level, in the target market, work out:

1. **Why the role exists.** The problem the organisation is paying to have solved. ("Keep production
   systems reliable while shipping fast" says more than "DevOps engineer".)
2. **How success is measured.** The outcomes and metrics a manager uses to judge someone in this role.
   These tell you which achievements to surface and which numbers matter.
3. **Must-haves.** Skills, tools, credentials, licences, or experience without which a candidate is
   screened out. Note hard requirements (legal licences, security clearances, degrees in regulated
   fields) separately from conventional ones that are often waived.
4. **Differentiators.** What makes a hiring manager pick one qualified candidate over another at this
   level: scale handled, depth in a speciality, domain knowledge, leadership, business impact.
5. **Vocabulary.** The terms recruiters and systems search for: title variants and synonyms, core
   skills, tools and platforms, methodologies, certifications, and both the acronym and full form
   where both are used. Note which terms are rising and which are dated.
6. **Level signals.** What evidence distinguishes junior, mid, senior, lead, and executive candidates in
   this role. See `references/seniority-signals.md` (in this skill's folder).
7. **Red flags.** What makes a reader in this field doubt a candidate: misused terminology, outdated
   tools presented as current, missing fundamentals, claims inconsistent with the level.
8. **Market and industry variation.** How the role differs by country, industry, and company type
   (startup versus enterprise, agency versus in-house, product versus services, regulated versus not).

## Where the understanding comes from

Use the best sources available, in this order:

1. **The user's job description**, if there is one. It is the most direct evidence of what this
   employer wants (decoding it is covered in `resume-tailoring`).
2. **Live postings for the role in the target market**, when web search or browsing is available. Read
   several recent postings from different employers (aim for five to ten when the user wants keyword
   optimisation for a role in general). Look for what recurs: terms that appear in most postings are the
   core vocabulary; terms that appear in some are differentiators or employer-specific. Note
   seniority wording, required years, tools, and certifications, and how they vary by company type.
3. **Occupational taxonomies and professional bodies** (for example O*NET, ESCO, national
   occupational classifications, and professional associations' competency frameworks) for stable,
   well-defined competencies and credentials, especially in regulated professions.
4. **Your own knowledge of the field.** Useful for structure and reasoning, but tools, titles, and
   requirements change quickly. When you cannot verify against current postings, say so briefly and
   prefer stable fundamentals over fashionable terms.

Never present a guess about a specific employer's requirements as fact. Do not narrate the research;
summarise what it established.

## Think in role families, then specialise

Roles within a family share what they are judged on, even when titles differ. Start from the family to
avoid missing what matters, then specialise for the exact role, level, and market.
`references/role-family-lenses.md` (in this skill's folder) gives
questions to ask for each broad family. They are lenses for thinking, not checklists of words to insert.

For hybrid or new roles (for example a role that combines engineering and product, or a role created
by a new technology), build the brief from each component family and from what live postings show,
and say which parts of the brief are less settled.

## Career changers and adjacent roles

When the user is moving between roles or fields, build the brief for the target and then map the
user's evidence onto it:

- Which of the target's success measures does the user already have evidence for, under a different
  name? Translate the evidence into the target's vocabulary only where the substance genuinely matches.
- Which must-haves are missing? Be honest about gaps; suggest how to close them (projects,
  certifications, scoped transitions) if the user wants advice.
- Which past experience is irrelevant to the target and should shrink?

## Output: the role brief

Keep it compact and usable. A shape that works:

```
Role brief: [title], [level], [market / industry]
  Exists to:        ...
  Judged on:        ... (the outcomes and metrics)
  Must-haves:       ... (hard requirements marked)
  Differentiators:  ...
  Search vocabulary: titles: ... | skills: ... | tools: ... | certifications: ...
  Level signals:    ...
  Red flags:        ...
  Confidence:       based on [JD / N live postings / general knowledge]; note anything unverified
```

Show the brief to the user when they asked about a role or when it changes the plan (for instance a
missing must-have). Otherwise use it silently to drive the writing.

## Ranking for a role, honestly

"Optimise so it ranks" means: the resume should contain, in natural and truthful context, the terms
recruiters search for this role, with the title and core skills visible where both people and systems
look first. It does not mean adding skills the candidate lacks or repeating terms unnaturally. Pass the
vocabulary to `ats-optimization` and let the writing skills place it where the evidence supports it.


---
# REFERENCE: role-market-intelligence/role-family-lenses.md

# Role Family Lenses

Questions to ask yourself when building a role brief. Each lens points to *what kind of evidence* a
hiring manager in that family trusts. It deliberately avoids lists of keywords: the exact vocabulary
must come from the job description and current postings for the specific role, level, and market.

Use the closest family, combine families for hybrid roles, and go beyond these questions when the
role demands it. If a role fits none of these, reason from first principles: why does the role exist,
how is success measured, and what would make a manager trust a stranger with it?

---

## Software and engineering (software, web, mobile, embedded, QA, platform, security engineering)
- What did they build or change, at what scale (users, requests, data, services), and what improved
  (reliability, performance, cost, delivery speed, defect rate)?
- Which parts of the stack and lifecycle did they own: design, implementation, testing, deployment,
  operation?
- Evidence of engineering judgement: trade-offs, architecture decisions, simplifying systems, technical
  debt reduced.
- Quality and operational maturity: testing, monitoring, incident handling, security practices.
- At senior levels: cross-team influence, technical direction, mentoring, design reviews.

## Data, analytics, and AI/ML (analyst, BI, data engineer, data scientist, ML/AI engineer, research)
- Did the work change a decision, a product, or a process? Who acted on it?
- Data scale and complexity; data quality and pipeline reliability for engineering roles.
- For models: problem framing, baseline, the right evaluation metric for the task, and whether the model
  was deployed, monitored, and used.
- Statistical and experimental rigour (experiments, causal reasoning) where the role calls for it.
- Communication of findings to non-specialists.
- In fast-moving areas, verify current tools and terms against live postings.

## Product and project (product manager, owner, project/program manager, delivery)
- Outcomes shipped and their measured effect on users or the business, not features listed.
- How they discovered and prioritised problems: research, data, stakeholder alignment, trade-offs.
- Scope: product area size, team size, budget, number of stakeholders, cross-functional complexity.
- Delivery reliability: on time, on budget, risk managed, recovered failing projects.
- Methodologies and certifications only where the target market values them.

## Design and creative (UX/UI, product design, graphic, content, video, architecture-adjacent)
- Portfolio is the primary evidence; the resume must point to it and set up what it proves.
- Problems solved for users or clients and how success was measured (usability, conversion, engagement,
  client outcomes).
- Process: research, iteration, collaboration with engineering or production, design systems.
- Range versus depth appropriate to the target.

## Sales and business development (SDR/BDR, account executive, account manager, partnerships)
- Quota size, attainment, rank among peers, consistency across periods.
- Deal size, sales cycle, segment, and the kind of buyer.
- Pipeline generated, new logos versus expansion, retention and renewals.
- Notable wins, and the method behind them.

## Marketing and growth (performance, brand, content, SEO, product marketing, lifecycle, social)
- Channel and budget owned, and the business metric moved (pipeline, revenue, acquisition cost,
  conversion, retention), not just vanity metrics.
- Experimentation and analytics competence.
- Positioning, messaging, and launches for product marketing.
- Scale: audience size, spend, markets.

## Customer-facing operations (customer success, support, service, account management)
- Retention, renewal, expansion, satisfaction, resolution times, and volume handled.
- Escalations resolved and processes improved.
- Size and value of the book of accounts.
- Product feedback loops created.

## Finance, accounting, and risk (accountant, FP&A, auditor, analyst, controller, actuarial, compliance)
- Accuracy, timeliness, and control: close cycles, audits, error reduction, compliance outcomes.
- Analysis that changed decisions: forecasts, cost savings, investment cases.
- Scale: budgets, entities, revenue covered, transaction volumes.
- Credentials and regulatory frameworks are often must-haves; confirm for the market.
- Systems used (ERP, reporting tools) where they appear in postings.

## Operations, supply chain, and logistics
- Throughput, cost, lead time, inventory, accuracy, on-time delivery, safety.
- Processes redesigned and the measured result; methods such as lean or six sigma where valued.
- Scale: sites, volume, suppliers, budget, headcount.
- Vendor negotiation and cross-functional coordination.

## People and HR (recruiter, HR business partner, L&D, compensation, HR operations)
- Hiring volume, time-to-fill, quality and retention of hires, diversity of pipelines.
- Programmes designed and their measured effect (engagement, attrition, performance, capability).
- Employee relations and policy work, handled with judgement and discretion.
- HR systems and legal frameworks relevant to the market.

## Healthcare and life sciences (clinical, nursing, allied health, pharma, biotech, healthcare admin)
- Licences, registrations, and specialisations are usually hard requirements: show them clearly.
- Patient or study outcomes, safety, compliance, and quality indicators.
- Setting and acuity (type of unit or facility, patient volume), and scope of practice.
- Research: studies, protocols, publications, regulatory submissions.
- Leadership: training staff, improving protocols, audits.

## Education and training (teachers, lecturers, instructional designers, corporate trainers)
- Learner outcomes and progress, not only courses taught.
- Curriculum or programme design, assessment, and adoption by others.
- Scale: learners, courses, cohorts; settings and age groups.
- Qualifications and certifications required by the market.

## Legal and public policy
- Matter types, complexity, jurisdictions, and outcomes within ethical limits of disclosure.
- Admissions and qualifications as hard requirements.
- Drafting, negotiation, research, advisory scope.
- Policy work: analysis that informed decisions, stakeholders engaged.

## Skilled trades, technical field work, and manufacturing
- Certifications, licences, and safety records often decide shortlisting.
- Types of systems, equipment, or projects; scale and complexity.
- Quality, safety, downtime reduction, efficiency, and compliance outcomes.
- Supervising crews, training apprentices.

## Hospitality, retail, and service
- Sales, customer satisfaction, and operational metrics (covers, turnover, shrinkage, labour cost).
- Team size led, scheduling, training, and turnover reduction.
- Standards and audits passed; awards and ratings.

## Research and academia
- Publications, grants, citations, talks, and supervision. Academic CVs follow different conventions
  (length, ordering, completeness) than industry resumes; check which the user needs.
- Research contribution in one or two sentences a non-specialist reviewer can follow.
- For moves into industry, translate research into skills, tools, and outcomes industry recognises.

## Public sector and government
- Many markets use structured applications with explicit competency criteria; the resume or
  application must address them directly and often in a prescribed format.
- Scope of programmes, budgets, policy outcomes, and stakeholder breadth.
- Clearances and eligibility requirements.

## Leadership and executive roles (heads, directors, VPs, C-level, founders)
- Organisation-level outcomes: revenue, growth, profitability, transformation, market position.
- Size of what they led: people, budget, P&L, geographies.
- Strategy set, teams built, leaders developed, crises handled, board and investor interaction.
- Brevity at the top: a scope-and-impact summary, with earlier career compressed.

## Freelance, consulting, and entrepreneurial work
- Clients served (by type or name if permitted), repeat business, and outcomes delivered.
- Breadth of engagements grouped coherently rather than listed one by one.
- For founders: what was built, traction, funding, team, and what they learned that transfers.


---
# REFERENCE: role-market-intelligence/seniority-signals.md

# Seniority Signals

Hiring managers judge level less from titles and years than from the kind of evidence on the page.
Titles vary wildly between companies, so a resume must *show* the level through what the person was
trusted with and what changed because of them. Use this to check that a resume's evidence matches the
level being targeted, in either direction: underselling is as common as overselling.

## The dimensions that change with level

- **Scope**: a task, then a component or process, then a system or product area, then multiple teams or
  the organisation.
- **Autonomy**: told what and how, then told what, then deciding what, then deciding why.
- **Ambiguity**: well-defined problems, then loosely defined, then finding the problems worth solving.
- **Influence**: own work, then peers, then across teams, then the organisation and outside it.
- **Time horizon**: days and weeks, then quarters, then years.
- **Multiplying others**: none expected, then helping newcomers, then mentoring and raising standards,
  then building teams and leaders.
- **Business connection**: delivering what was asked, then measurable improvements, then outcomes tied
  to business goals, then setting those goals.

## What the evidence usually looks like

**Entry level and students**
Proof of ability to learn and deliver: projects with real users or real data, internships, quality of
execution, initiative, fundamentals, and relevant coursework only when it adds something. Education is
often near the top.

**Early career**
Reliable delivery on defined work, growing ownership, first improvements to how things are done, and
the start of being trusted with something important.

**Mid level**
Ownership of outcomes end to end, independent technical or professional judgement, improvements with
measurable results, and helping others.

**Senior**
Decisions and trade-offs, complex or ambiguous problems, cross-team impact, raising the bar (standards,
reviews, mentoring), and results that matter to the business.

**Lead, principal, and manager**
Direction setting, multiplying the output of a team, hiring and developing people, influencing
stakeholders and roadmaps. For managers: team size, retention, performance, and delivery of the team.

**Director and executive**
Organisation-wide outcomes, strategy, budgets and P&L, building leadership teams, transformation, and
external representation.

## Using this

- If the target is a level up, surface the evidence that already shows the next level's behaviours
  (for example, a mid-level engineer who led a design or mentored interns) and give it prominence.
- If the evidence does not support the target level, tell the user plainly and suggest either a better
  matched target or what evidence would close the gap.
- Do not rely on years alone. Years are a weak proxy and some postings use them as a soft filter;
  note them, but lead with evidence.
