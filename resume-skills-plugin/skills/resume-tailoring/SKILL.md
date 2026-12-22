---
name: resume-tailoring
description: >
  Tailors a resume to a specific job description, company, or posting: decodes what the employer is
  really hiring for, maps the candidate's evidence to each requirement, re-selects and re-angles
  content truthfully, aligns language with the posting, and reports remaining gaps and fit honestly.
  Use when the user shares a job description or job link, names a company and role they are applying
  to, asks to "tailor", "customise", "target", or "match" their resume, or asks whether they are a good
  fit for a job.
---

# Resume Tailoring

A tailored resume is the same person and the same facts, selected and framed so that the reader of
this particular posting sees, quickly, that their real requirements are met. It is not a different
person, and it is not the posting's words pasted into the resume.

## Start from the full picture

Tailoring selects from everything the candidate has, so start from the ledger or master resume
(`career-evidence-intake`), not only from the current one-page version. Facts that were cut from a
general resume are often exactly what a specific posting needs.

## Decode the posting

Job descriptions mix real requirements with boilerplate and wish lists. Read it like a hiring manager
who wrote it under time pressure:

- **The real job.** What problem is this hire meant to solve? Look at the first responsibilities, what
  is repeated, and anything unusually specific. That is usually what the manager actually cares about.
- **Must-haves versus nice-to-haves.** Explicit "required", hard credentials, and things repeated across
  sections are must-haves. "Preferred", "bonus", and long tool lists are usually negotiable.
- **Repetition and placement.** Terms that recur, or appear in the title and the first lines, carry the
  most weight with both the recruiter and any matching software.
- **Implicit requirements.** Phrases signal context: "fast-paced" and "wear many hats" suggest ambiguity
  and breadth; "stakeholders across the business" suggests communication and influence; "build from the
  ground up" suggests zero-to-one experience.
- **Level.** Scope, autonomy, and reporting lines in the text often say more about level than the title.
- **Company context.** Size, stage, industry, and product shape what evidence lands. If browsing is
  available and it would change the framing, look at the company briefly; do not narrate it.

Combine this with the role brief from `role-market-intelligence` so that general expectations for the
role fill in what the posting leaves unsaid.

## Map evidence to requirements

Build a requirement map, internally or shown to the user when it helps them decide:

```
Requirement (weight)        Evidence from ledger                 Strength
Must: ...                   ...                                  strong / partial / none
Nice: ...                   ...                                  ...
```

This makes three things visible: what to emphasise, what to translate, and what is genuinely missing.

## Tailor the resume

Work in this order, because each step constrains the next:

1. **Positioning.** Rewrite the summary or headline (if the resume has one) to speak to the real job
   in a sentence or two. If the candidate's actual title differs from the target title and the
   substance matches, the summary is the honest place to bridge them.
2. **Selection.** Choose which roles, projects, and bullets earn space for this posting. Promote what
   proves must-haves; shrink or cut what proves nothing here. A strong but irrelevant achievement may
   still be worth one line if it shows level or impact.
3. **Order.** Within each role, lead with the bullet that best answers the posting. Consider whether a
   section (projects, a specific skill area) should move up for this application.
4. **Re-angling.** Rewrite bullets so the part of the work that matters to this employer comes first,
   using the same facts. One project can honestly emphasise stakeholder work for one posting and
   technical depth for another.
5. **Language.** Use the posting's terminology where it accurately describes the candidate's work,
   especially for must-haves, tools, and the title, so that a recruiter scanning for those words finds
   them and a matching system counts them. Include both acronym and full form when the posting does.
   Never claim a tool, skill, or credential the candidate does not have because the posting mentions it.
6. **Skills section.** Reorder so the posting's priorities come first; remove items that add noise
   for this role.
7. **Checks.** Run `ats-optimization` on the result. If the Resume Builder connector's `ats_score` tool
   is available, run it before and after and use the missing-terms list as prompts to look for
   truthful evidence, not as a list to paste in.

## Gaps and fit

Be honest with the user; it saves them time and protects their credibility.

- For a **partial** match, find the closest true evidence (adjacent tools, transferable work, a project)
  and frame it accurately.
- For a **missing must-have**, do not paper over it. Tell the user, and if they want, suggest how to
  address it (a short line in the summary about current learning, a relevant project, or mentioning it
  in a cover letter).
- Give a short, candid **fit read**: strong, reasonable stretch, or long shot, and the one or two factors
  that drive it. A long shot is still worth applying to sometimes; the user decides.

## Deliver

- The tailored resume in full, in the same format as the source unless asked otherwise.
- A short change note: positioning in one line, the main changes and why, the gaps, and any facts to
  confirm. Keep it brief.
- If the user is applying to many similar roles, suggest keeping one tailored version per role family
  and adjusting lightly per posting, rather than rebuilding each time.
