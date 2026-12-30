<div align="center">

[English](README.md) | [한국어](README.ko.md) | [中文](README.cn.md)

<img src="assets/readme/banner.jpg" width="100%" alt="WIGTN Plugins: one plugin, 7 agents, from idea to a verified commit. /prd, /screen-spec, parallel /implement, /auto-commit">

![Version](https://img.shields.io/badge/v0.1.37-Unified_Plugin-FF6B6B?style=for-the-badge)
![Agents](https://img.shields.io/badge/7-Agents-5A67D8?style=for-the-badge)
![Commands](https://img.shields.io/badge/5-Commands-38B2AC?style=for-the-badge)
![Skills](https://img.shields.io/badge/13-Skills-00D4AA?style=for-the-badge)

[![GitHub Stars](https://img.shields.io/github/stars/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/stargazers)
[![License](https://img.shields.io/badge/license-Apache_2.0-blue?style=flat-square)](LICENSE)
[![Contributors](https://img.shields.io/github/contributors/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/graphs/contributors)
[![Last Commit](https://img.shields.io/github/last-commit/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/commits/main)

</div>

---

## Why WIGTN Plugins?

**Without this plugin:**
You open Claude Code → write a vague prompt → get generic code → spend 30 min fixing → repeat.

**With WIGTN Plugins:**
You run `/prd` → get a structured contract → generate screen specifications when needed → implement → commit only after the configured checks pass.

---

## What it does

WIGTN Plugins is a Claude Code plugin with 7 specialized agents for requirements, architecture, implementation, and review. It uses parallel work only where tasks are independent, and carries one contract from PRD through commit.

For WIGTN members it also keeps a team knowledge wiki: what you learn in WIGTN repos is collected and comes back as context in later work ([details](#team-knowledge-wiki)).

```
/prd "SaaS dashboard with OAuth"  →  Contract-based PRD + task plan
/screen-spec dashboard            →  (if UI) IA + flow + screen spec + clickable wireframe HTML
/implement --parallel             →  Backend + Frontend + AI + Ops teams build simultaneously
/auto-commit                      →  Findings rollup + objective checks + commit
```

---

## Quick Start

```bash
# Install
/plugin marketplace add wigtn/wigtn-plugins
/plugin install wigtn-plugins@wigtn-plugins

# Try it — this is the full workflow
/prd landing page for an AI startup with modern design
/implement ai-landing
/auto-commit
```

That's it. The plugin handles PRD generation, 4-category quality analysis, architecture decisions, design style selection, parallel build, code review, and commit.

---

## The Pipeline

<img src="assets/readme/pipeline-flow.jpg" width="100%" alt="End-to-end pipeline: /prd (context, scale grade, four adversarial lenses) → /screen-spec (IA, user flow, lo-fi wireframe HTML) → /implement --parallel (Backend, Frontend, AI Server and Ops teams sharing SHARED_CONTEXT) → /auto-commit (evidence findings, objective checks, PR)">

| Step | What happens | Stops when |
|---|---|---|
| `/prd` | Gathers project context, asks scale and output target, writes the PRD and a PLAN ledger. `prd-reviewer` reads it through four lenses (completeness, feasibility, security, consistency) | A Critical item is open |
| `/screen-spec` | Only when the PRD has frontend pages: IA, user flow, screen spec, wireframe, handoff | State matrix or user flow is missing |
| `/implement` | Sizes the work (quick-fix / feature / greenfield), plans, and asks you to confirm before writing code. Teams run in parallel only when two or more have large, independent work with no shared files; otherwise one context builds it in order. A separate verifier runs only when tests cannot cover the change or it touches auth, payments, or data | You do not confirm |
| `/auto-commit` | Findings with file, line, severity, and evidence → rollup (critical ≥1 fails, major ≥1 or minor ≥5 warns) → typecheck/lint run by a hook → commit and PR | Rollup fails or a check exits non-zero |

Teams share contracts through code, `SHARED_CONTEXT`, and the PLAN ledger; decisions worth keeping go to `MEMORY.md`.

---

## Commands

| Command | What it does |
|---------|-------------|
| `/prd <feature>` | Generate a PRD + phased task plan from a feature idea. Nine fixed sections (Overview, Goals, User Scenarios, Metrics / KPIs, Features & Requirements, Technical Requirements, Timeline, Q&A, References), in Korean or English. Asks where the document should live: a Confluence page (when a Confluence MCP is connected), a .docx for Google Docs, or Markdown. Korean documents get a wording pass before delivery |
| `/screen-spec <feature>` | Optional UI gate: IA + User Flow + Screen Spec + clickable HTML wireframe + Dev Handoff. Lo-fi wireframe (grayscale + semantic colors); style is decided later at `/implement` |
| `/implement <feature>` | Design + build with automatic parallel team dispatch (consumes screen-spec output if present) |
| `/auto-commit` | Evidence-backed findings → deterministic rollup → objective checks → commit + PR |
| `/review-pr <PR>` | Review a GitHub PR from terminal: diff analysis, severity findings, inline comments |

---

## Team Knowledge Wiki

For WIGTN members. The plugin collects nothing outside `github.com/wigtn/` repos unless you configure a wiki yourself.

| When | What happens |
|------|--------------|
| End of each response | The session is rewritten as a short note on what was learned (not what was done), screened by a four-step gate for secrets, personal data, and client identifiers, then pushed to `per-user/<you>/` in `wigtn/wigtn-team-wiki` (private) |
| Each prompt | Up to 3 related notes (title + one-line summary) are added to the context |
| Session start | Pulls teammates' notes and pushes anything a previous session could not push |

- Each note gets one field from a fixed legend (AI, MLOps, Back-End, Front-End, DevOps, DataBase, Design-Pattern, SRE, Algorithm, Math, Research) and a few tags. The wiki builds `INDEX.md` and field, project, and tag pages from them, and can be viewed as a graph with `openwiki visualize`.
- To take part you need write access to the wiki repo and git credentials for GitHub. `exclude` and `enabled: false` in the settings file always win. The `knowledge-wiki` skill lists where that file is looked up.
- Policy: [`contracts/INGEST-POLICY.md`](plugins/wigtn-plugins/contracts/INGEST-POLICY.md). Setup and diagnosis: [`skills/knowledge-wiki/SKILL.md`](plugins/wigtn-plugins/skills/knowledge-wiki/SKILL.md).

---

<img src="assets/readme/agent-memory-tiers.jpg" width="100%" alt="Agent tiers: Coordinators (team-build-coordinator), Developers (frontend-developer, backend-architect, mobile-developer, ai-agent), Quality and Guardrails (code-reviewer, prd-reviewer), all connected to three layers of shared memory: MEMORY.md, SHARED_CONTEXT, PLAN ledger">

<details>
<summary><b>Agents (7)</b> — click to expand</summary>

### Coordinators

| Agent | Role |
|-------|------|
| `team-build-coordinator` | Dispatches Backend, Frontend, AI, Ops teams in parallel |

### Developers

| Agent | Role |
|-------|------|
| `frontend-developer` | React 19, Next.js 16+, the project's own design system |
| `backend-architect` | API design, database schema, backend patterns |
| `mobile-developer` | React Native / Expo, native modules |
| `ai-agent` | WhisperX STT, OpenAI/Anthropic integration |

### Quality

| Agent | Role |
|-------|------|
| `code-reviewer` | Evidence-backed findings and a deterministic PASS/WARN/FAIL rollup, for `/auto-commit` and `/review-pr` |
| `prd-reviewer` | Finds gaps across completeness, feasibility, security, consistency |

</details>

<details>
<summary><b>Skills (13)</b> — click to expand</summary>

| Skill | What it provides |
|-------|-----------------|
| `code-review-levels` | Deep review (Level 3: call chains, edge cases, concurrency) and architecture review (Level 4: dependency direction, boundaries, scale) |
| `frontend-design` | Anthropic's design skill, bundled unmodified (Apache-2.0). `/implement` uses it for new screens when the project has no design system and you gave no mockup |
| `wigtn-writing` | Keeps AI-sounding wording out of Korean and English text. The other skills follow it for UI copy, documents, and decks |
| `architecture-diagram` | Draws architecture / flow diagrams as committable hand-drawn SVG + PNG (Excalidraw / Mermaid handDrawn look: rough outlines, pastel hachure, Korean handwriting titles; a clean style too). Labels are measured in a real browser before ELK layout so text never clips, fonts are embedded in the SVG, and a layout check fails the render on overflow or overlap |
| `demo-video` | Builds a product or system demo video with Remotion. Fixes the length limit and resolution first, keeps one script as the single source for captions and optional TTS audio, checks every claim and number against code or result files before recording, drops real screen recordings into capture slots (an empty slot renders a placeholder), reviews still frames against a checklist before the full render, and measures the output with ffprobe. Two profiles: `paper-demo` for system demonstration papers and `showcase` |
| `knowledge-wiki` | Settings, policy, diagnosis, and manual runs for the team knowledge wiki. The hooks collect and recall automatically; this skill is for checking and adjusting them |
| `paper-scout` | Fetches recent arXiv papers, adds Hugging Face Daily Papers upvotes as a popularity signal, and skips ones already shown, and picks the ones that match your interest profile (`~/.config/wigtn/paper-scout/profile.md`, falling back to `references/profile.md`), summarized in Korean. On request it reads one paper's TeX source and figures in depth. Semantic Scholar and OpenReview are not wired in |
| `paper-workflow-figure` | Builds the architecture / workflow figure of a research paper ("Figure 1") as vector TikZ generated from a Python script, with illustrated items, a colour preview, a grayscale proof at print width and a design review loop. Requires `pdflatex` with TikZ and poppler (`pdftoppm`); `scripts/ensure_tex.sh` checks them and prints or runs the install commands, and without them it stops instead of falling back to a raster image |
| `screen-spec` | Generates 5 UI artifacts from PRD — IA, User Flow, Screen Spec, clickable Wireframe HTML, Dev Handoff. Lo-fi wireframe (grayscale + semantic colors); style decisions deferred to `/implement`. Invoked by `/screen-spec` |
| `team-memory-protocol` | SHARED_CONTEXT management for cross-agent coordination during parallel builds |
| `wigtn-artifact` | Builds document-style pages as claude.ai artifacts and polishes them at the same URL, one layer at a time (structure → spacing and copy → color → details). Asks for the format first (one-page brief, long guide, data-led overview, status board); pages that summarize research skip the question and use the research report format (a tab per study under the title, a contents list that changes with the tab, and per study Story (Loophole → Approach → Finding), research questions, every paper figure with its caption beside or below it, technical depth, results with sources, unique insight, bottlenecks and scalability). It then assembles a light-only starting file with generous line height, letter spacing and paragraph gaps, Pretendard body type and WIGTN color tokens. Pages with a left contents list put the WIGTN logo at its top (the team's local logo file, or a CSS wordmark when the file is absent), and research overview cards show a progress bar per study. Diagrams come from a JSON spec laid out by ELK and fail on overlaps, detours and unmarked cycles |
| `wigtn-html` | Builds a talk as one self-contained `.html` file that you present from the browser, in place of a .pptx. 16:9 slides on a fixed 1280×720 stage that scales to the window, keyboard and swipe navigation, step-by-step reveals, tabs, diagrams whose nodes highlight their connections on click, evidence panels with captured web pages, bar comparisons and big-number rows, an outline panel, speaker notes, and browser print to a one-slide-per-page PDF. Story rules come from `wigtn-ppt`, type and color tokens from `wigtn-artifact`. Pretendard is subset to the glyphs in use and inlined with the images, so the file opens offline and survives being mailed. Can also export a scrolling document as a single file |
| `wigtn-ppt` | Builds a talk or briefing as an editable .pptx, story first: a one-sentence thesis and a stage map (the agenda), then each slide's claim title, lead, evidence, hero number and source. A checker blocks topic-only titles, numbers without a source, a proposal with no counter-argument before it, text that overflows, and Korean spacing errors before anything is built. 16 layouts on a fixed grid (title 28pt, lead 16pt, readable text 14pt or more); native charts, SVG pictures PowerPoint can convert to shapes, speaker notes; LibreOffice render for review. WIGTN Light/Dark and neutral themes, or a theme file. HTML output is still available. Templates bundle one kind of deck (slide frame, theme, skeleton, allowed layouts, tone rules, example): `talk` (default) and `briefing` (conclusion first, eyebrow, claim title, ☞ takeaway, source and status on every slide), plus a starter folder and a guide for turning a reference deck into a new template. Structure and flow figures default to `architecture-diagram`; `paper-workflow-figure` is the option for reusing a paper figure |

</details>

<details>
<summary><b>Hooks (6)</b> — click to expand</summary>

| Hook | Trigger | What it does |
|------|---------|-------------|
| Dangerous Command Blocker | `Bash` PreToolUse | Blocks `rm -rf /`, `git push --force`, `git reset --hard`, `DROP TABLE` |
| Commit Quality Gate | `Bash` PreToolUse (`git commit`) | Runs `hooks/gate.sh`: blocks an `/auto-commit` commit without a fresh gate PASS, and runs `.wigtn/checks.sh` (typecheck/lint) — non-zero blocks the commit |
| Gate Health Check | SessionStart | Warns you and Claude when the gate script can't be resolved (commits would pass unchecked) |
| Knowledge Wiki | Stop (async) | Accumulates session learnings into the team wiki through the policy gate. Work in `github.com/wigtn/` repos goes to `wigtn-team-wiki` wherever the folder lives; other repos only when configured |
| Knowledge Wiki Recall | UserPromptSubmit | Adds up to 3 related wiki notes (title + one-line summary, 1,200 chars max) to the context. Reads only the wiki this repo writes to, so excluded repos get nothing |
| Knowledge Wiki Sync | SessionStart (async) | Pulls teammates' new notes and pushes commits a previous session could not push. Clones the wiki on first run |

</details>

---

## Scenarios

<details>
<summary><b>Full-Stack SaaS from scratch</b></summary>

```bash
/prd project management tool with kanban boards and team collaboration
# → 4-lens analysis catches: "Missing: real-time sync, role permissions"

/implement --parallel project-management
# Backend: API endpoints, Prisma schema, auth middleware
# Frontend: Kanban board, team views, dashboard
# Ops: Dockerfile, GitHub Actions CI/CD

/auto-commit
# findings rollup PASS + objective checks pass → auto-commit
```

</details>

<details>
<summary><b>Mobile app with React Native</b></summary>

```bash
/prd fitness tracker with workout logging, progress charts, Apple Health sync

/implement fitness-tracker
# Expo Router + Zustand + MMKV + React Query
# Biometric auth, haptic feedback, offline sync
```

</details>

<details>
<summary><b>Design-driven landing page</b></summary>

```bash
/prd AI startup landing page with modern design

/implement ai-landing
# no design system yet → frontend-design drafts a direction from the product's subject, you confirm it
# Frontend team builds Hero, Features, Pricing, CTA with chosen style
```

</details>

<details>
<summary><b>Backend API + AI features</b></summary>

```bash
/prd transcription service with WhisperX STT and LLM summarization

/implement --parallel transcription-service
# Backend → API + DB + auth
# AI → WhisperX + OpenAI/Anthropic patterns
# Frontend → Upload UI + transcription viewer
```

</details>

---

## Tech Stack

| Domain | Technologies |
|--------|-------------|
| Frontend | React 19, Next.js 16+, Tailwind CSS, Radix UI |
| Backend | NestJS, Express, FastAPI, Prisma, Drizzle |
| Mobile | React Native 0.73+, Expo SDK 52+ |
| AI | WhisperX, OpenAI GPT, Anthropic Claude |
| DevOps | Docker, Kubernetes, GitHub Actions |
| Design | Anthropic `frontend-design` skill (bundled), HIG, MD3 |

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for layout, conventions, and versioning. Before opening a PR, run the checks CI runs:

```bash
python3 .github/scripts/validate_plugin.py      # manifests, counts, version
python3 .github/scripts/check_contracts.py      # prompt contracts, hooks schema
python3 .github/scripts/test_knowledge_wiki.py  # knowledge-wiki boundaries (no model calls)
python3 .github/scripts/test_brand.py           # logo lookup and trimming
bash .github/scripts/test_gate.sh && bash .github/scripts/test_danger_hook.sh && bash .github/scripts/test_context_scripts.sh
```

---

## License

Apache License 2.0 — see [LICENSE](LICENSE).

---

<div align="center">

**Built by [WIGTN](https://wigtn.com)**

An independent AI team in Korea that builds for clients and publishes in the open.

</div>
