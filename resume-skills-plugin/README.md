# Resume Skills Plugin

Skills that teach an AI assistant (Claude or Codex) how a senior hiring manager thinks about resumes. They help it:
- turn plain descriptions of work into strong lines;
- shape each resume around the person's actual evidence;
- understand any role in the market;
- tailor to a posting, keep it ATS friendly, and review it as a recruiter would.

The skills give the assistant ways of reasoning, not fixed content to copy. They don't include role keyword
lists, bullet templates or a one-size layout. It derives those per person, per role and per market
from the user's facts, the job description and, where browsing is available, current postings.

## Skills

| Skill | Purpose |
|---|---|
| `resume-strategist` | Entry point. Works out the target and the job to be done, holds the candidate's facts across the conversation, enforces the truth contract, and coordinates the other skills. |
| `career-evidence-intake` | Turns plain-language experience into a career evidence ledger. Draws out hidden achievements, ownership, scale and honest numbers. |
| `achievement-bullet-writing` | Writes and rewrites bullets, project lines and summaries that are specific, technically sound and quantified where honest. |
| `role-market-intelligence` | Builds a role brief for any role, level and market: what it is judged on, the search vocabulary, level signals and red flags. |
| `resume-architecture` | Chooses sections, order, space and length from the person's evidence and career shape, not from a template. |
| `resume-tailoring` | Decodes a job description, maps evidence to requirements, re-selects and re-angles content truthfully, and reports gaps and fit. |
| `ats-optimization` | Makes the resume parse cleanly, and get found in recruiter searches through honest keyword placement. |
| `resume-review` | Recruiter skim plus hiring-manager read. Gives a shortlist verdict and fixes ranked by impact. |

## Principles every skill follows

- **Truth contract:** sharpen, reframe and derive, but never invent facts, numbers, tools, titles or ownership.
- **Target first:** quality is judged against a specific role, level and market.
- **Hiring-manager point of view:** each line must change the reader's opinion or it gives up its space.
- **Keep the candidate in mind:** facts go into a running ledger, and tailored versions select from it.

---

# Setup guide

Pick your tool. All paths below assume you cloned this repository and are in its **root folder**
(the one containing `resume-skills-plugin/`, `.claude-plugin/` and `.agents/`).

| I use... | Go to |
|---|---|
| Claude Code (terminal) | [A1](#a1-claude-code-cli) |
| Claude Desktop / Cowork / claude.ai (UI) | [A2](#a2-claude-desktop-cowork-and-claudeai-ui) |
| Codex CLI (terminal) | [B1](#b1-codex-cli) |
| Codex app / IDE extension (UI) | [B2](#b2-codex-app-and-ide-extension-ui) |

## A. Claude

### A1. Claude Code CLI

**Option 1: install as a plugin (recommended)**

1. Start Claude Code in the repo root: `claude`
2. Add the local marketplace:
   ```
   /plugin marketplace add .
   ```
   (Use the full path instead of `.` if you run it from elsewhere. A GitHub repo also works: `/plugin marketplace add <owner>/<repo>`.)
3. Install:
   ```
   /plugin install resume-skills-plugin@resume-tools
   ```
4. Reload: `/reload-plugins` (or restart `claude`).
5. Verify: `/plugin` shows it as enabled, and typing `/` lists skills such as `resume-skills-plugin:resume-strategist`.

**Option 2: try without installing (one session)**
```
claude --plugin-dir ./resume-skills-plugin
```

**Option 3: plain skills, no plugin**

Copy the skill folders to your personal skills folder (all projects) or a project's `.claude/skills/`:
```powershell
Copy-Item -Recurse resume-skills-plugin\skills\* $HOME\.claude\skills\
```
```bash
cp -r resume-skills-plugin/skills/* ~/.claude/skills/
```

**Use it:** just talk, e.g. "here's my resume, make it good for a senior data analyst role", or call a skill directly:
```
/resume-skills-plugin:resume-strategist review my resume.pdf
```
(When installed as plain skills the name is just `/resume-strategist`.)

**Connector (optional):**
```
claude mcp add --transport http resume-builder https://resume.yourdomain.com/mcp
```
Then run `/mcp` in Claude Code and authenticate `resume-builder` (sign in with Overleaf, see the main README).

### A2. Claude Desktop, Cowork and claude.ai (UI)

**Skills (claude.ai and Claude Desktop):**

1. Zip each skill folder **separately** (the zip must contain the skill folder with its `SKILL.md` at the top level).
   From PowerShell in `resume-skills-plugin/`:
   ```powershell
   Get-ChildItem skills -Directory | ForEach-Object { Compress-Archive -Path $_.FullName -DestinationPath "$($_.Name).zip" -Force }
   ```
2. Open **Settings -> Capabilities** (on some versions **Customize -> Skills**) and make sure Skills / code execution is on.
3. Click **Upload skill** and upload each of the 8 zips.
4. Toggle each skill on. Start a new chat and say "review my resume" (attach the file if you like).

**Plugin in Cowork (Claude Desktop):**

1. Open the **Cowork** tab, then **Customize** (or **Plugins**).
2. Add a marketplace from this repo (GitHub URL, or upload the `resume-skills-plugin` folder as a zip if your version offers it).
3. Install **resume-skills-plugin** and enable it.

**Connector (optional):** **Settings -> Connectors -> Add custom connector** -> `https://resume.yourdomain.com/mcp`,
then sign in with Overleaf. Enable it in the chat's tools menu.

UI labels move around between releases; if one differs, look for "Skills" or "Plugins" under Settings/Customize.

## B. Codex

The same `skills/` folder is read by Codex. Codex plugin manifest: `.codex-plugin/plugin.json`; marketplace: `.agents/plugins/marketplace.json` (repo root).

### B1. Codex CLI

**Option 1: plain skills (most reliable)**

1. From the repo root:
   ```powershell
   python resume-skills-plugin/scripts/install_codex_skills.py
   ```
   Installs to `~/.agents/skills`. Variations:
   - `--repo C:\path\to\project`: install into that project's `.agents/skills` and append the routing hint to its `AGENTS.md`;
   - `--legacy`: also install to `~/.codex/skills` (older Codex versions);
   - `--link`: symlink instead of copy, so edits apply immediately (Windows needs Developer Mode).
2. Restart `codex`.
3. Verify with `/skills` (all 8 should be listed).

**Option 2: as a plugin**

1. From the repo root: `codex plugin marketplace add .`
2. Start `codex`, run `/plugins`, choose **Resume Tools -> Resume Skills -> Install**.
3. Restart `codex`.

**Use it:** just describe the task, or name the skill with `$`:
```
$resume-strategist review my resume and fix it for a senior backend role
$resume-tailoring tailor my resume to the job description below ...
$achievement-bullet-writing rewrite: "I worked on the payments API"
```
Non-interactive: `codex exec "Use \$resume-review on ./resume.md"`.

If a skill doesn't trigger by itself, copy `AGENTS.md` (in this folder) into your project's `AGENTS.md`; it tells Codex to start from `resume-strategist`.

**Connector (optional):** either run
```
codex mcp add resume_builder --url https://resume.yourdomain.com/mcp
codex mcp login resume_builder
```
or add to `~/.codex/config.toml`:
```toml
[mcp_servers.resume_builder]
url = "https://resume.yourdomain.com/mcp"
```
Check with `/mcp` inside Codex.

### B2. Codex app and IDE extension (UI)

The app and the VS Code/Cursor extension share the same config and skills folders as the CLI.

1. Install the skills once with the script in B1 (Option 1). Use `--repo <project>` if you only want them in one project.
2. Restart the app / reload the IDE window.
3. In the chat box type `$` and pick a resume skill from the list, or open the **Skills** / **Plugins** page in the
   app sidebar to see and toggle them. For the plugin route, open **Plugins**, add the marketplace folder
   (this repo's root), and install **Resume Skills**.
4. Connector: open **Settings -> MCP servers -> Add**, set the URL to `https://resume.yourdomain.com/mcp`
   (or edit `~/.codex/config.toml` as in B1) and sign in.

## C. ChatGPT (Custom GPT or Project)

ChatGPT has no `SKILL.md` plugin format, so use the prebuilt bundle in `chatgpt/`:
`instructions.md` (5k chars, fits the 8000 limit) and `knowledge/` (one file per skill, references included).
Rebuild after editing skills: `python scripts/build_chatgpt_bundle.py`.

1. ChatGPT -> **Explore GPTs -> Create** -> **Configure** tab (or **Projects -> New project -> Instructions**).
2. Name: *Resume Strategist*. Paste `chatgpt/instructions.md` into **Instructions**.
3. **Knowledge:** upload all 8 files from `chatgpt/knowledge/`.
4. Turn off anything you don't need; keep Web Search on if you want live job-posting research.
5. Optional tools: in a Project or chat, enable the Resume Builder connector
   (Settings -> Connectors -> Advanced -> Developer mode -> Create, URL `https://<your-domain>/mcp`, OAuth).
   Custom GPT "Actions" need an OpenAPI schema instead of MCP, so use the connector in a normal chat or Project.
6. Test: "Here's my resume, review it for a senior data analyst role."

---

## Works with the Resume Builder connector

If the Resume Builder MCP connector (the `app/` server in this repository) is connected, the skills
use its tools:
- `import_template` and `build_resume` to produce LaTeX, PDF and Overleaf links;
- `lint_resume` and `ats_score` for checks;
- `overleaf_list_projects`, `overleaf_get_project` and `overleaf_update_file` to edit existing Overleaf projects.

Without the connector, the skills still work and deliver text the user can paste anywhere.

## Troubleshooting

| Problem | Fix |
|---|---|
| Skills not listed | Restart the tool; check the folder is `<skills dir>/<skill-name>/SKILL.md` (not nested one level deeper). |
| Claude `/plugin marketplace add .` fails | Run it from the repo root; `.claude-plugin/marketplace.json` must be there. |
| Codex doesn't see skills | Rerun the installer with `--legacy`; confirm with `/skills`. |
| claude.ai upload rejected | The zip must have the skill folder as its root, with `SKILL.md` inside; folder name must match the `name:` in the frontmatter. |
| Connector tools missing | Confirm the URL ends in `/mcp`, you signed in, and the connector is enabled for the chat. |
| Reference files not found | Skills reference `references/*.md` relative to their own folder; copy the whole skill folder, not just `SKILL.md`. |

## Layout

```
(repo root)
  .claude-plugin/marketplace.json     Claude marketplace
  .agents/plugins/marketplace.json    Codex marketplace
  resume-skills-plugin/
    .claude-plugin/plugin.json        Claude manifest
    .codex-plugin/plugin.json         Codex manifest (same skills/)
    AGENTS.md                         Codex routing hint
    skills/
      resume-strategist/SKILL.md
      career-evidence-intake/SKILL.md, references/quantification-guide.md
      achievement-bullet-writing/SKILL.md, references/worked-reasoning.md
      role-market-intelligence/SKILL.md, references/role-family-lenses.md, references/seniority-signals.md
      resume-architecture/SKILL.md
      resume-tailoring/SKILL.md
      ats-optimization/SKILL.md, references/parsing-checklist.md
      resume-review/SKILL.md
    scripts/validate_plugin.py        checks manifests, frontmatter, referenced files and skill names
    scripts/install_codex_skills.py   installs the skills for Codex
```

After editing any skill, run `python scripts/validate_plugin.py` from this folder.
