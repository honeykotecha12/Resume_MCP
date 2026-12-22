# Worked Reasoning

These examples show how to think from a plain description to a strong line. They are deliberately
from different fields so the pattern, not the wording, is what transfers. Do not reuse their verbs or
structure by default; each new line should come from its own evidence and target.

---

## 1. An intern who "made some dashboards"

**What the user said:** "During my internship I made some Power BI dashboards for the sales team, they
used to do it in Excel."

**Thinking:**
- Missing: how many people used them, how often, what changed (time saved, decisions made), what data.
- Signals already present: replaced a manual process; built something a business team adopted.
- Target (data analyst): cares about data modelling, stakeholder use, and decision impact.

**Questions asked:** How many people used the dashboards and how often? How long did the Excel version
take to prepare? What data sources did they pull from?

**User answered:** About 25 sales managers, weekly; Excel took one person roughly a day each week;
sources were the CRM and an order database.

**Line:** Built Power BI sales dashboards on CRM and order data for 25 regional managers, replacing a
manual Excel report that took a full day each week.

**Why this works:** Specific tool and sources (credible), scale (25 managers), and a before and after
the user stated. No invented percentage.

---

## 2. A nurse moving into a leadership role

**What the user said:** "I'm a staff nurse on a 30-bed ward. I'm usually the one who trains new nurses
and I started a handover checklist that the ward now uses."

**Thinking:**
- Target (charge nurse or ward manager): judged on patient safety, team capability, process reliability.
- The checklist is the strongest evidence: initiative, safety, and adoption.
- Ask about outcomes the ward tracks: incidents, audit results, missed handover items.

**Line options:**
- Emphasising safety: Introduced a structured shift-handover checklist adopted across a 30-bed ward,
  [ask: any change in handover-related incidents or audit findings?].
- Emphasising team development: Trained and mentored new nursing staff joining a 30-bed acute ward,
  [ask: roughly how many?].

**Why:** The bracketed parts are questions to the user, never left in the final resume. Two framings
offered because the target values both, and the user knows which one they can evidence better.

---

## 3. A student ML project with a weak headline metric

**What the user said:** "Built a sentiment model with an LSTM on YouTube comments, got about 70%
accuracy, three classes."

**Thinking:**
- An ML hiring manager will read "70% accuracy" on three-class sentiment as unremarkable unless there is
  context. Showcasing it alone may hurt.
- Better evidence may exist: the baseline it beat, data size, the engineering around it (real-time API,
  retraining), or what the tool enabled.
- Ask: What was the baseline (majority class or a simple model)? How many comments? Is it deployed or
  used by anyone?

**User answered:** Majority class was about 45%; trained on around 20,000 comments; it runs behind a
Flask app that pulls live comments through the YouTube API.

**Line:** Built a 3-class Bi-LSTM sentiment classifier on ~20K YouTube comments (70% accuracy vs. 45%
majority baseline), served through a Flask app that analyses live comments via the YouTube Data API.

**Why:** The baseline turns a weak-looking number into evidence of real lift; the serving pipeline shows
engineering beyond a notebook.

---

## 4. A sales rep who "hit target"

**What the user said:** "I always hit my targets and I'm good with clients."

**Thinking:**
- "Always hit targets" is the most common sales claim; it needs size and rank to mean anything.
- Ask: quota size, attainment percentage, ranking on the team, deal sizes, notable accounts, retention.

**User answered:** 112% of a $1.2M annual quota last year, 2nd of 14 reps; won the company's largest
new logo that year.

**Line:** Closed 112% of a $1.2M annual quota (ranked 2nd of 14 reps), including the largest new-logo
deal of the year.

**Why:** Attainment, absolute size, and rank answer the three questions a sales manager asks. "Good with
clients" is now proven rather than claimed.

---

## 5. A teacher moving into instructional design

**What the user said:** "I teach maths and made all the online materials for my department during
COVID."

**Thinking:**
- Target is corporate instructional design: judged on designing learning experiences, tools (LMS,
  authoring tools), measuring learning outcomes, working with subject experts.
- Translate the evidence into the target's vocabulary without inventing tools the user did not use.
- Ask: which platform, how many learners or courses, any outcome data (completion, grades), did others
  adopt the materials?

**Line:** Designed and built the maths department's online course materials in Google Classroom for
6 teachers and ~400 students during the shift to remote learning, later adopted as the department's
standard blended-learning resources.

**Why:** It speaks the target field's language (designed, built, adopted, blended learning) while every
fact stays the user's.

---

## The common thread

1. Find what the experience proves for the target.
2. Identify the missing fact that would most change how it reads, and ask for it.
3. Choose the verb and metric that a practitioner in the target field would respect.
4. Remove anything the evidence does not support.
