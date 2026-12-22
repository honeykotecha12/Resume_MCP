---
name: role-market-intelligence
description: >
  Works out, for any job role in any field and market, what hiring managers actually select on: the
  problem the role exists to solve, how success in it is measured, the must-have and differentiating
  skills, the vocabulary and title variants recruiters search for, what separates levels, and what
  disqualifies. Produces a compact role brief that drives resume writing, tailoring, and keyword
  optimisation. Use when the user names a target role ("I want to be a product manager", "optimise my
  resume for DevOps roles", "make it rank for data scientist jobs in Bangalore"), when a resume needs
  role-specific keywords, when the user is switching fields, or before tailoring to a job description.
---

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
