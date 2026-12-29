# WIGTN Claude Code Plugin Tools

## Project Overview

A unified Claude Code plugin enabling AI-powered Vibe Coding: idea to production with minimal friction.

**Version**: 0.1.37
**License**: Apache-2.0
**Repository**: https://github.com/wigtn/wigtn-plugins

## Architecture

```
wigtn-plugins/
├── .claude-plugin/           # Marketplace metadata
├── plugins/
│   └── wigtn-plugins/         # Unified plugin: 7 agents, 5 commands, 13 skills
│       ├── .claude-plugin/   # Plugin metadata
│       ├── agents/           # 7 agent definitions
│       ├── commands/         # 5 commands (/prd, /screen-spec, /implement, /auto-commit, /review-pr)
│       ├── skills/           # 13 skills (code-review-levels, frontend-design, architecture-diagram, demo-video, knowledge-wiki, paper-scout, paper-workflow-figure, screen-spec, team-memory-protocol, wigtn-artifact, wigtn-html, wigtn-ppt, wigtn-writing)
│       ├── contracts/        # INGEST-POLICY.md (knowledge wiki), PRD-CONTRACT.md
│       ├── scripts/          # Bundled shell scripts + knowledge_wiki/ (Python, hook entries)
│       └── hooks/            # Hooks configuration
├── .github/scripts/          # CI checks and regression tests (no model calls)
├── CLAUDE.md                 # This file
├── CONTRIBUTING.md           # Layout, conventions, versioning, checks
└── README.md / README.ko.md / README.cn.md
```

### Plugin Structure

```
plugins/wigtn-plugins/
├── .claude-plugin/plugin.json  # Plugin metadata
├── agents/                     # Agent definitions (.md)
├── commands/                   # User-invocable commands (.md)
├── skills/                     # Skills with SKILL.md + reference files
├── contracts/                  # Policies the code enforces (INGEST-POLICY.md, PRD-CONTRACT.md)
├── scripts/                    # Bundled scripts invoked via ${CLAUDE_PLUGIN_ROOT}
│   └── knowledge_wiki/         # accumulate.py (Stop), recall.py (UserPromptSubmit / SessionStart --sync)
└── hooks/hooks.json            # Hooks configuration
```

## Working on this repo

- The product here is prompts. Keep what the model cannot know (WIGTN contracts, paths, the gate) and cut what it already knows (textbook principles, generic checklists, step-by-step narration).
- Examples in prompts are invented. Never paste wording, names, or jargon from a client or internal project.
- State each rule in one file and point to it from the others. The same rule in two places has drifted here before.
- Subagents cannot ask the user questions and have no task tools. Ask in the command, track progress in the PLAN file. See `.github/probes/HARNESS_FACTS.md` before relying on harness behavior.
- In agents and commands, reference bundled files as `${CLAUDE_PLUGIN_ROOT}/...`; a bare `skills/...` path does not resolve in the user's project. Inside a skill, paths relative to that skill's folder also work.
- Run the check that covers what you changed, once. Run the full list in `CONTRIBUTING.md` once before the PR.
- Do what was asked. List other problems you notice at the end instead of fixing them.

## Pipeline

`/prd` → `prd-reviewer` → `/screen-spec` (only when PRD §6.9 has a frontend page) → `/implement` → `/auto-commit` → `/review-pr`

- `/implement` triages into quick-fix, feature, or greenfield. Parallel teams and the separate verifier run only under the conditions written there.
- The gate is a findings rollup, not a score: critical ≥1 fails, major ≥1 or minor ≥5 warns, otherwise it passes. `commands/auto-commit.md` and `agents/code-reviewer.md` define it.
- `hooks/gate.sh` enforces two independent checks on `git commit`: `.wigtn/checks.sh` runs on every commit, and a message that claims `Quality Gate: PASS` needs a `.wigtn/gate-pass` written in the last 30 minutes. Opting out takes a reason in `.wigtn-optout`; deleting `checks.sh` does not opt out.
- `contracts/PRD-CONTRACT.md` is the only definition of the PRD structure and its Critical items.

## Knowledge Wiki (팀 위키 자동 축적·회상)

`github.com/wigtn/` repo 작업만 대상이다. 그 밖에서는 설정 파일에 경로를 적지 않는 한 파일도 LLM 호출도 없다.

| 훅 | 스크립트 | 하는 일 |
|---|---|---|
| Stop (async) | `knowledge_wiki/accumulate.py` | G0 테넌트 판정 → G1 결정론 차단 → G2 LLM 컴파일(분야는 `compile.FIELDS` 범례에서 하나, 태그는 기존 것 우선) → G3 LLM 감사 → G4 결정론 재검사 → `wigtn-team-wiki/per-user/<user>/` 커밋·push (거부되면 pull --rebase 후 한 번 더) |
| UserPromptSubmit (sync, 5s) | `knowledge_wiki/recall.py` | 이 repo가 쓰는 위키에서만 BM25로 관련 글 최대 3건(제목·요약 한 줄, 1,200자)을 컨텍스트에 붙인다. clone·네트워크 없음 |
| SessionStart (async) | `knowledge_wiki/recall.py --sync` | 위키 pull, 밀린 커밋 push, 위키가 없으면 clone |

- 팀 repo 판정은 폴더가 아니라 remote(origin/upstream)가 `github.com/wigtn/` 인지로 한다. 팀 위키를 못 받으면 다른 위키로 넘기지 않고 거부한다.
- 전역 `exclude`·`enabled: false`(`~/.wigtn/knowledge-wiki.yml`)는 팀 라우팅보다 강하다. push 보류 글은 커밋하지 않는다.
- 위키 쪽(`wigtn/wigtn-team-wiki`)은 GitHub Action이 `INDEX.md`와 `catalog/`(분야·project·태그 허브)를 만든다. 그래프는 `openwiki visualize`.
- 정책 정본: `plugins/wigtn-plugins/contracts/INGEST-POLICY.md`. 경계는 `.github/scripts/test_knowledge_wiki.py` 가 지킨다.

## Conventions

### Skill Frontmatter

```yaml
---
name: skill-name
description: Brief description of the skill
disable-model-invocation: true    # Optional: for heavy skills (600+ lines)
allowed-tools: Read, Write, Edit  # Optional: restrict available tools
context: fork                     # Optional: run in isolated subagent
agent: general-purpose            # Optional: agent type for fork
---
```

### Command Frontmatter

```yaml
---
argument-hint: "<feature name>"   # Optional: autocomplete hint for $ARGUMENTS
---
```

### Hooks

Hooks are defined in `plugins/wigtn-plugins/hooks/hooks.json` and follow the Claude Code hooks schema.

## Where things are

Each skill's `SKILL.md` documents its own scripts, references, and templates. Only cross-file constraints are listed here.

| Path | Constraint |
|------|------------|
| `skills/wigtn-ppt/scripts/layout.py`, `references/layout.md` | The numbers must change together |
| `skills/wigtn-ppt`, `wigtn-artifact`, `wigtn-html` | Share tokens, storyline rules, and `wigtn-ppt/scripts/brand.py` by relative path, so the three folders ship together |
| `skills/wigtn-ppt/scripts/brand.py` | The only code that finds or trims the logo. Logos install to `~/.config/wigtn/brand`, never into the plugin folder |
| `skills/wigtn-artifact/references/corpus/` | Anonymized measurements only (`ref-NN`). Never add a reference's organization, client name, or body text |
| `skills/wigtn-ppt/themes/`, `templates/` | Other brands' themes and reference decks stay outside this public repo |
| `skills/demo-video/template/scripts/gen-tts.mjs` | Calls a paid API and needs `--confirm` |
| `skills/frontend-design/` | Vendored from `anthropics/skills`. Do not edit; replace it from upstream (see its `SOURCE.md`) |
| `skills/wigtn-writing/` | The only list of AI-sounding wording. `scripts/prd_wording.py` holds the PRD word list. Other skills point here |
| `skills/knowledge-wiki/SKILL.md` | Its field table must match `compile.FIELDS` |
| `assets/readme/banner.jpg` | Prints the version and the counts, so a change to either needs a new banner |

## Important Notes

- All skills and commands use Korean (한국어) for user-facing content
- One reviewer is the default. Split by independent module, never by review category
- Async hooks are the knowledge-wiki Stop (accumulate) and SessionStart `--sync`. The commit gate, the dangerous-command blocker, knowledge-wiki recall (UserPromptSubmit), and the gate-health SessionStart warning are synchronous by design (the warning must be delivered, recall must land before the prompt)
- Commands can be used without plugin prefix (e.g., `/prd` instead of `wigtn-plugins:prd`)

## Repository Hygiene — team-private artifacts (NEVER commit)

This is a **public** plugin repo (Apache-2.0). The following are **team-private** and must never be staged or committed. They are `.gitignore`d, but ignore rules don't catch already-tracked files — so this rule is the backstop:

| Path | What | Why private |
|------|------|-------------|
| `docs/` | Brand logos, PPT templates & data, internal PRD / PLAN / migration notes | Internal working artifacts, not part of the published plugin |
| `docs/images/*.png` | WIGTN brand logo binaries | Brand assets, team-only |
| `plugins/wigtn-plugins/skills/wigtn-ppt/assets/logo/*.png` | Bundled WIGTN logos for the skill | Brand assets, team-only (only `README.md` is committed) |

**Rules for any agent/contributor:**
- Before committing, run `git status` and confirm nothing under `docs/` or any brand `*.png` is staged. Never `git add docs/` or `git add -A` without checking.
- If you find such files already **tracked** (a teammate added them by accident), untrack with `git rm -r --cached <path>` (keeps the file on disk) — do **not** commit them.
- WIGTN logos are installed once per machine from the team Drive (see `skills/wigtn-ppt/assets/logo/README.md`). Without them the document skills fall back to a text wordmark and say so.
