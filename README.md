# CCAR-F Learning Vault

## Open the tracker

https://ibtissamlou.github.io/ccar-f-study-tracker/ (Chrome or Edge)

- **Tracker only:** just open the link. The diagnostic, schedule, checklist and Pomodoro timer work on their own, and progress is saved in your browser.
- **Full version (study agent + Obsidian):** click **Code → Download ZIP**, unzip it, open a terminal in the folder, run `python3 scripts/agent_server.py`, then use the link above. The agent buttons and *Connect vault folder* now work. Needs Python 3.

A persistent, searchable record of how you study for the Claude Certified Architect – Foundations exam and build your productivity app. Everything is plain markdown, so Obsidian, scripts and a local AI agent can all read it.

## Setup (10 minutes)

1. **Open the vault.** In Obsidian choose *Open folder as vault* and select this folder.
2. **Install Dataview.** Settings → Community plugins → Browse → *Dataview* → Install → Enable. Then in Dataview's settings turn on *Enable JavaScript Queries* (the dashboard uses them).
3. **Connect the tracker.** Open the tracker link above in Chrome or Edge, open the *Pomodoro & Obsidian log* panel, click **Connect vault folder**, and pick this folder. After that every completed Pomodoro, captured note and checked task is written into the vault automatically. In other browsers use the download buttons and drop the files into `Daily Logs/` yourself.
   - You re-connect once per browser session (browsers don't remember folder access).
4. **Check the dashboard.** Open `00 Dashboard.md` in reading view after your first logged session.
5. **Start the agent and take the diagnostic.** In the vault folder open a terminal (on a Mac: right-click the folder, *New Terminal at Folder*) and run `python3 scripts/agent_server.py`. Leave it running.
6. **Try the tools** (needs Python 3; `matplotlib` is optional for the chart):
   ```
   python scripts/vault_tools.py stats --days 14
   python scripts/vault_tools.py search stop_reason
   python scripts/vault_tools.py weak
   ```

## Step 0: the diagnostic

Before studying, start the agent (`python scripts/agent_server.py`) and open `http://localhost:8765/diagnostic` (or click **take the diagnostic** in the tracker). It is 25 closed-book scenario questions, 5 per domain. The result ranks domains by exam weight x what you missed, lists the lessons to read first, and is saved to `Notes/Diagnostic (CCAR-F).md`. The tracker reads it and reorders your steps and daily schedule (weak lessons are marked with a warning sign). Retake it before the mocks to see progress. aicertguides also has a free 10-question diagnostic you can use as a second opinion.

## Notes on the Architect exam

- Source 2 on the agent page is an optional second source (Anthropic docs page, your notes). There are no official Skilljar prep modules for the Architect exam.

## Folder layout

| Folder / file | What goes there | Who writes it |
|---|---|---|
| `Daily Logs/YYYY-MM-DD.md` | Pomodoro sessions + quick-captured notes, resources, weak spots | The tracker (generated, overwritten) |
| `Study Plan.md` | Plan with live checkbox state and progress | The tracker (generated, overwritten) |
| `Notes/` | Your own concept notes (use `_templates/Concept Note.md`) | You |
| `Resources/` | One note per article, video, repo, course | You (use `_templates/Resource.md`) |
| `Insights/` | Reports and charts from `vault_tools.py stats` | The script or your agent |
| `_templates/` | Note templates and the daily log format spec | You |
| `scripts/vault_tools.py` | Stats, search and weak-spot tools | Run by you or your agent |
| `AGENTS.md` | Instructions for a local AI agent working in this vault | You |
| `00 Dashboard.md` | Dataview dashboard | You |

Rule of thumb: **generated files are overwritten, so write your own thoughts in `Notes/`.**

## Study agent (interactive, one per plan step)

Each step in the plan has a **✦ agent** button. It opens a page where you give the agent the course (a link, or pasted text) and it returns what to focus on, a summary, the traps, and an interactive quiz that marks each answer right or wrong straight away. You can also ask it follow-up questions, get 10 more questions, and reopen earlier sessions.

**Read the course first, then use the agent as a filter.** The *output* menu defaults to **Cheat sheet (short)**: about 350 words per lesson with only what to remember (rules, numbers, defaults, names), the traps, a few "if the question says X, think Y" cues and, only when useful, one comparison table or one small diagram. Pick **Full resume** only for a lesson you have not read. Quizzes include multiple-response questions ("Which TWO...", five options) because the exam has them.

**Resume with NotebookLM (default mode).** Pick a lesson, add the sources, click *Build the NotebookLM kit*. You get (1) the lesson as one merged `.txt` to upload as a source in a new NotebookLM notebook, (2) a resume prompt that asks for a coverage map first, then the content in whatever form fits (bullets, tables, Mermaid diagrams, short paragraphs), (3) a gap-check prompt that hunts for details the resume left out, and (4) a quiz prompt that returns JSON. Paste the resume and the JSON back into the page: the resume is shown with tables and diagrams rendered, saved into the lesson's note in `Notes/Digests/`, and the JSON becomes the interactive quiz. The exam style the quiz prompt uses lives in `scripts/agent/notebooklm_style.md`; edit it as you learn more about the real exam. NotebookLM can also make a Mind Map, Data Table or Infographic from the same sources in its Studio panel.

**Lesson by lesson.** The agent page lists every lesson of the step (30 across the five domains, read from aicertguides). Pick one, then add its two sources: the aicertguides link is prefilled and read automatically, and an optional second source (an Anthropic docs page, your own notes) can be pasted in. You get one resume of the important details plus a short quiz for that lesson only, then *Next lesson →*. The list shows ✓ once you score 80% or more. Each lesson is saved as its own note in `Notes/Digests/`, and misses carry a `[lesson:: 2.3]` tag.

**No API key? Use Claude chat mode (free).** Start the server with `python scripts/agent_server.py` (no key needed). On the agent page keep **✦ Claude chat · free, no key** selected, click *Build the prompt*, copy it into a new chat on claude.ai, then paste Claude's JSON reply back. You get the same summary and interactive quiz. It uses your normal Claude chat allowance, not API credits. "10 more questions" works the same way; the Ask tab copies your question so you can paste it into that chat.

One-time setup for the API mode (optional):
1. Copy `scripts/.env.example` to `scripts/.env` and paste your `ANTHROPIC_API_KEY` into it. (Only the local server reads it; it never goes to the browser.)
2. Start the server from the vault folder and leave it running: `python scripts/agent_server.py` (no packages to install). Use `--mock` to try the interface without spending API credits.
3. Open the plan in your browser and click **✦ agent** on a step. If the server isn't running you'll get a reminder instead of a broken page.

Good to know:
- A whole aicertguides domain page (the default link) reads every lesson in it. Any second source can be pasted: paste its transcript or your notes into the text box instead.
- What the agent "already knows" (exam facts, domain weights, question style, how distractors are built, five style examples) lives in `scripts/agent/exam_brief.md`. Edit it as you learn more about the real exam; it's visible on the agent page too.
- Everything is saved in the vault: the digest as a note in `Notes/Digests/`, and every question you miss as a line in `Notes/Quiz Misses (CCAR-F).md`. `python scripts/vault_tools.py weak` lists those together with your tracker weak spots.
- If you start the server on another port (`--port 9000`), change `AGENT_BASE` near the bottom of the plan's script to match.
- The server only listens on your own machine and rejects requests from other websites.

## Course digests (move through the courses faster)

`Notes/Digests/` holds one digest per course: the points worth remembering, the traps, and exam-style practice questions with foldable answers (click the green "Answer" bar).

Make one for another domain (needs `pip install anthropic` and an `ANTHROPIC_API_KEY`):

```
python scripts/course_digest.py aic D5                    # public lessons from aicertguides
python scripts/course_digest.py aic D5 --dry-run          # fetch only, no API call
python scripts/course_digest.py file my-notes/m4.txt --name "My notes" --domain D3 --step s3
```

For any other source, save the transcript or your own notes to a text file and use `file`. The model is pinned with the `CCARF_MODEL` environment variable. `--style-file` takes a few questions you've already seen in your own mock-exam account, used only to match style. Downloaded lesson text is kept in `Notes/Digests/_sources/` for your own study, so don't share it.

## Pointing a local AI agent at the vault

Run your agent with this folder as its working directory (or give it read access to it) and tell it to read `AGENTS.md` first. That file explains the log format, the tools it can run, and where it is allowed to write. Good first questions:

- "I forgot how prompt caching breakpoints work. What did I note about it?"
- "Which domains am I under-studying compared with exam weight?"
- "Graph my focus time for the last two weeks and suggest what to change."
- "Quiz me on my weak spots from this week."

Any agent that can read files and run a shell command works. If yours supports MCP, you can also expose the folder through a filesystem-style server instead.
yours supports MCP, you can also expose the folder through a filesystem-style server instead.
