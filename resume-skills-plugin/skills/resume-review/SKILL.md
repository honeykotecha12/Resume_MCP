---
name: resume-review
description: >
  Reviews a resume the way a recruiter and a hiring manager would: simulates the first skim and the
  deeper read, gives a shortlist verdict for the target role with reasons, ranks the fixes by impact,
  flags red flags and credibility risks, and checks ATS readiness. Use when the user asks "is my resume
  good", "rate my resume", "what's wrong with my CV", "why am I not getting interviews", "would you
  shortlist this", or pastes a resume without instructions; also as the final quality pass after
  building or tailoring a resume.
---

# Resume Review

A useful review answers the question the candidate actually cares about: "would this get me
shortlisted for the job I want, and if not, what would change that fastest?" Generic advice and
long lists of small nitpicks do not answer it. Review as the people who make the decision.

## Fix the target first

A resume can only be judged against a target. Use the role the user named, or the job description they
shared; otherwise infer the most likely target from the resume and say so. If the resume points in two
directions, say that this is itself a problem.

## Pass 1: the recruiter skim

Spend the attention a busy screener would: the top third, then titles, employers, dates, and whatever
stands out visually. Report what that reader would come away believing in a sentence or two:

- Who is this, at what level, in what field?
- Does it visibly meet the obvious requirements of the target?
- Is the trajectory clear (progression, stability, relevance)?
- Does anything prompt doubt at a glance (gaps, very short stints, mismatch between titles and target,
  messy formatting, typos)?

If the skim does not land on the right conclusion, that is usually the most important fix, whatever
else is wrong.

## Pass 2: the hiring manager read

Read as a specialist in the target field who has to defend the hiring decision:

- Is there evidence, not just claims, for the core of the job? Are results stated, and are they
  credible and meaningful for the field?
- Is the terminology precise and correct, and current for the field?
- Does the level of the evidence match the level of the target role (see
  `role-market-intelligence/references/seniority-signals.md`)?
- What would they want to ask about in an interview, and would the answers help or hurt?
- What makes this candidate distinct from others with similar backgrounds? If nothing, that is a finding.

## Pass 3: mechanics and ATS

Check parsing safety and keyword coverage with `ats-optimization`, and basic quality: consistency of
dates and formatting, tense, spelling, length versus content, broken links. If the Resume Builder
connector is available, run `lint_resume` (and `ats_score` when there is a job description) and fold
the results into the review rather than pasting them raw.

## Red flags to look for

Weigh these by how a real reader would react, not by a checklist:

- Duties instead of achievements throughout.
- Claims a specialist would doubt: implausible numbers, misused terms, inflated titles or ownership.
- Inconsistencies: dates that overlap or do not add up, titles that differ from LinkedIn, tools listed
  but never used in any role.
- Unexplained gaps or a run of short stints without context.
- Irrelevant content crowding out relevant evidence.
- Keyword lists with no proof, or obvious stuffing.
- Empty, broken, or placeholder elements (empty bullets, dead links, "[insert]").
- Formatting that breaks parsing or makes the page hard to skim.

## Deliver the review

Keep it decisive and useful:

1. **Verdict** for the target: likely shortlist, borderline, or unlikely, in one or two sentences with the
   main reason.
2. **What works**: two or three things to keep, so edits do not destroy them.
3. **Top fixes, ranked by impact on getting shortlisted**: usually three to six. For each, what is wrong,
   why it matters to the reader, and the concrete change. Show a rewritten line where that makes it clear.
4. **Smaller issues**, briefly, grouped.
5. **Questions** for facts that would unlock the biggest improvements (missing outcomes, scale).

Offer to apply the fixes. If the user agrees, hand over to the relevant skills and keep the truth
contract: improvements come from better framing and the user's real facts, never from invention.

## Tone

Candid and specific, the way a good mentor in the field would speak. Do not soften a real problem into
uselessness, and do not pile on minor issues to look thorough. If the resume is already strong for its
target, say so and limit changes to what clearly earns its place.
