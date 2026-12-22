# SKILL: ats-optimization

# ATS Optimization

An applicant tracking system mostly does three things: it **parses** the resume into fields
(name, contact, titles, employers, dates, skills, education), it lets recruiters **search and filter**
candidates by words and criteria, and in some setups it **ranks or scores** candidates against a
posting. Optimising means making sure the parse is correct and that the words a recruiter would search
for are present, in context, where they carry weight. Popular claims that most resumes are
"auto-rejected by robots" are exaggerated; in practice, a bad parse or missing search terms make a
resume invisible, and human screeners still decide. Optimise for both.

## Parsing: make the structure predictable

Software reads structure, not appearance. The safest resume is one a simple parser cannot misread.
Read `references/parsing-checklist.md` (in this skill's folder) for the full
checklist; the reasoning behind it:

- **Reading order must match visual order.** Multi-column layouts, text boxes, and tables used for
  layout can be read across columns or skipped. A single column is the safest choice; if the design
  uses columns, keep essential content (titles, employers, dates) in the main flow.
- **Standard section headings** that systems recognise (Experience, Education, Skills, Projects,
  Certifications). Creative headings risk content being filed in the wrong place.
- **Contact details in the body**, not in a page header or footer, which some parsers ignore.
- **Consistent, recognisable dates** in one format throughout, with both start and end.
- **Real text.** No text inside images, no icons standing in for words, no skill bars or ratings that
  only make sense visually.
- **A text-based PDF or a DOCX**, as the application requests. Check that text in the PDF can be
  selected and copied in the right order, and that special characters survive (ligatures, bullets,
  and symbol fonts can turn into garbage when extracted).

For LaTeX resumes, make sure the PDF has a proper text layer with Unicode mapping (in pdfLaTeX,
`\pdfgentounicode=1` with `glyphtounicode`), avoid putting critical text in icon fonts alone, and check
that tabular layouts used for titles and dates extract in a sensible order.

## Keywords: be findable for the right searches

Recruiters search with the words they expect qualified people to use: job titles, core skills, tools,
certifications, and domain terms. The goal is that a recruiter's reasonable search for the target role
finds this resume, and that a matching system sees strong coverage of the posting.

1. **Get the vocabulary from evidence**, not from memory: the job description, and for a role in
   general, recurring terms across current postings (see `role-market-intelligence`). Weight terms by
   how often and how prominently they appear.
2. **Match exact forms.** Use the posting's spelling and phrasing for skills and titles. Where both are
   common, include the acronym and the full form once each.
3. **Put the most important terms where they count**: the target title (in the summary or headline when
   it truthfully describes the candidate), the most recent role's bullets, and the skills section.
   A skill demonstrated in a bullet is more convincing to a human and to systems that weigh context than
   the same word only in a list.
4. **Keep it natural.** Repeat a core term where it genuinely occurs in the work; do not stack synonyms
   or repeat phrases to raise density. Hidden text, white-font keyword blocks, or copying the posting
   are detected, and a recruiter who notices them rejects the candidate.
5. **Only true terms.** A keyword the candidate cannot back up gets them screened in and then screened
   out, at a cost to their credibility. Missing terms are prompts to look for real evidence, or gaps to
   report.

## Titles

Titles are heavily weighted in search. If the candidate's official title is idiosyncratic ("Ninja",
"Member of Technical Staff") and the work matches a standard title, it is common and acceptable to
show the recognised equivalent alongside the official one (for example "Member of Technical Staff
(Software Engineer)"). Never claim a more senior title than the person held.

## Verify

- **Plain-text test.** Extract or copy the resume as plain text. Is everything there, in order, with no
  garbled characters? Are the sections and dates where a parser would expect them?
- **Coverage check.** Compare the resume's terms with the posting's priority terms. If the Resume
  Builder connector is available, `ats_score` gives coverage with matched and missing terms, and
  `lint_resume` / `build_resume` catch LaTeX problems that can break the PDF. Treat the score as a
  guide, not a goal: reaching 100 by stuffing is worse than 75 with honest, well-placed terms.
- **Human skim.** After optimisation, read the top third as a recruiter would. If it now reads like a
  keyword list, rebalance.

## Report back

Tell the user briefly: what was changed for parsing, which priority terms are now covered and where,
which important terms are missing and whether they have evidence for them, and anything about the
format they should not change when editing later.


---
# REFERENCE: ats-optimization/parsing-checklist.md

# Parsing Checklist

Go through this before delivering any resume intended for online applications. Each item explains
the failure it prevents, so judgement can be applied when a design choice conflicts with it.

## Structure
- [ ] Single-column main flow, or columns that never split a role's title, employer, and dates apart.
  (Prevents text from different columns being merged into nonsense.)
- [ ] No text boxes, floating frames, or layout tables in DOCX files. (Often skipped or reordered.)
- [ ] Standard section headings: Experience (or Work Experience), Education, Skills, Projects,
  Certifications, and similar. (Lets the parser file content correctly.)
- [ ] Each role shows title, employer, location if relevant, and dates in a consistent arrangement.
- [ ] Reverse-chronological order within sections unless there is a deliberate reason not to.

## Contact block
- [ ] Name, phone, email, location (city and country or region is enough), and relevant profile links,
  all in the body text, not only in a page header or footer.
- [ ] Links written so the visible text is readable on its own (for example `linkedin.com/in/name`),
  because some systems keep only the text.
- [ ] Personal details (photo, date of birth, marital status, nationality) only where the target market
  expects them and the user wants them.

## Text quality
- [ ] All content is selectable text; no words embedded in images or conveyed only by icons.
- [ ] No skill bars, star ratings, or charts; use words if proficiency matters.
- [ ] Standard bullet characters; no unusual symbol fonts that extract as garbage.
- [ ] Dates in one consistent format with month and year, or year only throughout.
- [ ] Spelling and capitalisation of tools and technologies match how the industry writes them.

## File
- [ ] File type matches the application instructions; text-based PDF or DOCX when unspecified.
- [ ] A sensible file name (name and role), not "resume_final_v3".
- [ ] For PDFs: copy all text into a plain editor and confirm order and characters are intact.
- [ ] For LaTeX PDFs: Unicode mapping enabled so ligatures and special characters extract correctly;
  check that icons next to contact details do not replace the text itself.

## Content signals for search
- [ ] The target title (or its honest equivalent) appears where a recruiter sees it first.
- [ ] Priority skills from the posting or role brief appear in context in recent experience, and in the
  skills section.
- [ ] Acronym and full form both present once for important terms that are written both ways.
- [ ] No hidden text, no copied job description, no repeated keyword blocks.
