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
