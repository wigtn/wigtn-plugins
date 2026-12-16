# WIGTN Claude Code Plugin Tools

## Project Overview

A unified Claude Code plugin enabling AI-powered Vibe Coding: idea to production with minimal friction.

**Version**: 0.1.36
**License**: Apache-2.0
**Repository**: https://github.com/wigtn/wigtn-plugins

## Architecture

```
wigtn-plugins/
├── .claude-plugin/           # Marketplace metadata
├── plugins/
│   └── wigtn-plugins/         # Unified plugin: 11 agents, 5 commands, 12 skills, 20 design styles
│       ├── .claude-plugin/   # Plugin metadata
│       ├── agents/           # 11 agent definitions
│       ├── commands/         # 5 commands (/prd, /screen-spec, /implement, /auto-commit, /review-pr)
│       ├── skills/           # 12 skills (code-review-levels, design-system-reference, architecture-diagram, demo-video, knowledge-wiki, paper-scout, paper-workflow-figure, screen-spec, team-memory-protocol, wigtn-artifact, wigtn-html, wigtn-ppt)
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

## Pipeline Flow

```
/prd <feature>
  → PRD.md + PLAN_{feature}.md  (9절: Overview · Goals · User Scenarios · Metrics/KPIs · Features & Requirements · Technical Requirements · Timeline · Q&A · References. §3.3 User Roles, §6.9 Pages, §6.9.1 State Matrix, §6.10 User Flow 포함)
     내놓을 곳을 먼저 묻는다: Confluence(MCP 있을 때) | .docx | Markdown. 마크다운 원본은 늘 남긴다. 한국어면 내놓기 전에 표현 다듬기
    → digging (`prd-reviewer`: 4-lens 적대적 분석 + completeness-critic; 조건부 external-grounding)
      → /screen-spec <feature>  (FE 페이지가 있을 때만; IA / Flow / Spec / Wireframe / Handoff 5종 생성)
        → /implement (triage → quick-fix: 경량 단일 에이전트 | feature/greenfield: DESIGN → BUILD
                       → [Frontend? → design-discovery → style select]
                       → [Linear 연동? → Epic/하위 이슈 등록 → 이슈 단위 순차 BUILD | 미연동? → BUILD team parallel])
          → /auto-commit (변경 규모에 비례한 리뷰 → findings 롤업 게이트 → commit)
```

`/implement`는 진입 시 **작업 규모 triage**로 라우팅한다: `quick-fix`(버그픽스·소규모 수정)는 디깅·팀빌드·별도 verifier를 스킵하고 단일 에이전트가 인라인 구현(설계-구현 분리·커밋 확인은 유지). `feature`/`greenfield`만 풀 DESIGN→BUILD 파이프라인. `--quick`/`--full`로 강제 가능.

`/screen-spec`은 PRD §6.9에 `Has FE Components: Yes` 행이 1개+ 있을 때만 실행. 백엔드/API 전용 PRD에서는 스킵하고 바로 `/implement`로 진행.

PRD 리뷰(digging)는 4렌즈 전부 **코드베이스 grounding**만 하던 것에 더해, 조건부 **external-grounding**을 수행한다(deep-research 패턴 축소 이식). PRD가 외부 세계에 의존하는 주장(3rd-party API 동작·가격·한도, 라이브러리 능력, 규제, 경쟁사)을 담고 Scale Grade ≥ Startup 또는 3rd-party 연동 ≥1일 때만 발화 — 그 주장만 골라 WebSearch로 `confirmed/contradicted/unverifiable` 태깅하고, **모순 주장만 3표 적대 재검증**해 Feasibility/Security의 Critical 씨앗으로 넣는다. Hobby·refactor·외부주장 0·WebSearch 불가 시 무마찰 스킵(웹 호출 0). 정의는 `prd-reviewer`에 **자립적으로** 들어 있다(위임 없음).

`/implement`는 Step 0.5에서 이슈 트래커(Linear MCP, `mcp__linear__*`)를 감지한다. 연동 시 Step 6에서 1회 확인 후 PRD의 FR을 하위 이슈로(의존성은 FR 테이블 기준) 등록하고 의존성 순서대로 이슈 단위 순차 개발한다. 미연동/`--no-tracker`이면 기존 원큐 플로우. 이슈 트래커는 보조 기능이라 연동 실패 시 원큐로 graceful degradation.

### Quality Gate (findings 롤업 — 결정론적)

게이트는 합산 점수가 아니라 **findings 롤업**으로 정한다(같은 코드가 78/85로 튀는 노이즈 제거). 100점 점수는 참고 표시값.

- **FAIL** (커밋 차단): critical ≥1 (high/med confidence)
- **WARN** (auto-fix 후 재평가): critical 0 AND (major ≥1 OR minor ≥5)
- **PASS** (커밋): critical 0 AND major 0 AND minor <5
- **Security Critical**: critical의 부분집합 → 항상 FAIL (zero-tolerance, no score-cap hack)
- **정밀도**: major+ finding은 게이트 반영 전 adversarial refute 1회로 오탐 강등
- **하드 게이트 (hook 강제)**: 게이트가 프롬프트라 컨텍스트가 차면 스킵될 수 있으므로, `hooks.json`의 PreToolUse가 `git commit`을 가로채 강제한다. 롤업 PASS 시 `/auto-commit`이 repo 루트(`git rev-parse --show-toplevel`)의 `.wigtn/gate-pass`(mtime = PASS 시각)를 기록하고, 커밋 메시지에 `Quality Score:` 신호가 있는데 30분 내 아티팩트가 없으면 hook이 커밋을 **차단(exit 2)**한다. 수동 커밋(신호 없음)·`--no-review`(신호 제거)는 무마찰. hook·auto-commit 모두 toplevel 기준이라 하위 디렉토리 cwd에서도 일치한다.
- **객관 체크 게이트 (기본-on, PASS 날조 방어)**: gate-pass는 모델이 쓰는 아티팩트라 리뷰 날조 시 함께 써질 수 있다. Step 3.5가 빠른 검증 명령(`package.json`의 `typecheck`/`lint`, 또는 `tsconfig.json`)을 감지하면 `.wigtn/checks.sh`를 **자동 생성**하고, hook이 커밋 직전 **직접 실행**해 non-zero면 차단 — 모델이 못 꾸미는 exit code에 게이트를 바인딩("리뷰가 좋았음" → "객관 검증 통과"). 감지 실패 시 무마찰. `.wigtn/checks.sh` 편집(전체 테스트 추가)·삭제로 커스터마이즈/opt-out.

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

## Key Paths

| Path | Purpose |
|------|---------|
| `plugins/wigtn-plugins/skills/code-review-levels/` | Deep review (Level 3) + architecture review (Level 4) |
| `plugins/wigtn-plugins/skills/design-system-reference/` | 20 design style guides + common patterns |
| `plugins/wigtn-plugins/skills/design-system-reference/styles/` | Individual style guide files |
| `plugins/wigtn-plugins/skills/screen-spec/` | Screen specs (IA / User Flow / Screen Spec / Wireframe HTML / Dev Handoff) generator |
| `plugins/wigtn-plugins/skills/screen-spec/templates/` | 5 boilerplate artifacts |
| `plugins/wigtn-plugins/skills/screen-spec/references/` | state-checklist, microcopy-patterns, handoff-checklist |
| `plugins/wigtn-plugins/skills/team-memory-protocol/` | Cross-agent shared context management |
| `plugins/wigtn-plugins/skills/architecture-diagram/` | Hand-drawn architecture/flow diagrams: JSON spec → `scripts/render.sh` (ELK layout + rough.js) → SVG with embedded fonts + PNG, with layout checks |
| `plugins/wigtn-plugins/skills/wigtn-ppt/` | Talk/briefing builder: `deck.json` → storyline checks → editable `.pptx` (16 layouts on a fixed 960×540pt grid, native charts, SVG + PNG pictures, speaker notes) → LibreOffice render for review. Templates (`templates/<name>/`: `template.json` frame switches, required fields, allowed layouts, tone, skeleton; `theme.json`; `README.md` rules; `example.json`) are loaded with `--template` or `meta.template`: `talk` (default), `briefing` (eyebrow, ☞ takeaway, source + status line), `_starter/` to copy. Structure / flow figures default to `architecture-diagram`, with `paper-workflow-figure` for reusing a paper figure. HTML output kept as an option |
| `plugins/wigtn-plugins/skills/wigtn-ppt/references/` | `storyline.md` (agenda skeleton per deck type, slide anatomy, flow/source rules), `layout.md` (grid, header/footer coordinates, type scale, 16 layouts, color meaning), `deck-spec.md` (fields), `brand.md` (WIGTN palette, logo, purple dot), `templates.md` (using templates, turning a reference deck into one), `figures.md` (structure / flow figure tools, placing them in the deck), `design-guide.md` (HTML only) |
| `plugins/wigtn-plugins/skills/wigtn-ppt/scripts/` | `deck.sh` (runs with uv, pinned python-pptx/fonttools) → `deck.py` (`check`/`outline`/`build`/`render`/`svg2png`/`templates`), `story.py` (storyline checks), `layout.py` (grid + layouts, measured line breaks), `writer.py` (pptx), `fonts.py` (pinned Pretendard + widths). The numbers in `layout.py` and `references/layout.md` must change together. |
| `plugins/wigtn-plugins/skills/wigtn-ppt/themes/` | `wigtn-light`, `wigtn-dark`, `neutral`. Other brands' themes live outside this public repo and are passed by path |
| `plugins/wigtn-plugins/skills/wigtn-artifact/` | Document-style claude.ai artifacts, polished one layer at a time at the same URL: `scripts/start.py` (assembles `assets/base.html` tokens + one of five format skeletons in `assets/formats/`, fetches pinned Pretendard by checksum, places the team's local WIGTN logo (trimmed and checked with ImageMagick) in `brand/` for formats with a left contents list or falls back to the CSS wordmark; `research` is the default for pages that summarize research: equal-width tabs per study, a per-tab contents list from `assets/tabs.html`, rules in `references/research.md`), `scripts/diagram.mjs` (JSON spec → ELK layout → token-styled SVG, fails on overlap, detours, unmarked cycles), `scripts/measure.py` (format numbers of a page). `references/corpus/` holds anonymized measurements only (`ref-NN`); never add a reference's organization, client name or body text |
| `plugins/wigtn-plugins/skills/wigtn-html/` | Talk as one self-contained `.html` file presented from the browser: `scripts/deck.py` assembles `wigtn-artifact`'s tokens + `assets/deck.html` (1280×720 stage scaled to the window, seven slide layouts, inline script for navigation, step reveals, tabs, diagram highlight, outline, notes, print-to-PDF CSS), `scripts/shot.py` captures web pages with headless Chrome as evidence images, `scripts/pack.py` subsets Pretendard to the glyphs in use (fonttools via uv, pinned) and inlines font and images. Also exports scrolling documents via `wigtn-artifact`'s `start.py --standalone`. Reads `wigtn-artifact` (tokens, diagram script) and `wigtn-ppt/references/storyline.md` by relative path, so the three folders ship together |
| `plugins/wigtn-plugins/skills/demo-video/` | Demo video builder (Remotion): constraints → script (`src/narration.ts`, single source for captions and optional TTS) → fact-check table → capture slots → still-frame review → render → `scripts/check-video.mjs` (ffprobe: duration, size, fps, audio). `scripts/new.sh` copies `template/`; `references/` holds `script-format.md`, `capture-guide.md`, `motion-guide.md`. Profiles `paper-demo` and `showcase`. The template's `scripts/gen-tts.mjs` calls a paid API and needs `--confirm`; `src/core.mjs` holds the rules the renderer and the scripts share (stale-audio check, narration layout). Offline tests: `tests/`, run by `.github/scripts/test_demo_video.sh` |
| `plugins/wigtn-plugins/skills/paper-scout/` | Recent arXiv paper triage: `scripts/fetch_papers.py` (collect, HF upvotes, seen-state) + `scripts/fetch_source.py` (TeX source and figures for the detail mode); interest profile in `~/.config/wigtn/paper-scout/profile.md` (private, wins) or `references/profile.md` (public template) |
| `plugins/wigtn-plugins/skills/paper-workflow-figure/` | Research-paper overview figure ("Figure 1"): a Python gen script calls `scripts/figkit.py`, which writes TikZ from `assets/preamble.tex` and compiles it with `pdflatex`; outputs a vector PDF, a colour preview and a grayscale print-size proof (`pdftoppm`). `references/` holds the design rules and the review checklist; `examples/release_gate.py` is the runnable sample (a made-up system); `scripts/ensure_tex.sh` checks pdflatex, TikZ, font packages and poppler (exit 2 when something is missing) and `--install` installs only what is missing |
| `plugins/wigtn-plugins/skills/knowledge-wiki/` | Team knowledge wiki: settings, field legend, diagnosis, manual runs |
| `plugins/wigtn-plugins/scripts/prd_wording.py` | Finds heavy or jargon wording in a Korean PRD (prints JSON with line numbers; the model rewrites). Used by `/prd` before delivery |
| `plugins/wigtn-plugins/scripts/prd_docx.py` | Converts a PRD Markdown file to .docx (headings, tables, lists; python-docx via uv, pinned). Used by `/prd` for the Google Docs target |
| `plugins/wigtn-plugins/scripts/knowledge_wiki/` | Hook entries and gates (accumulate, recall/sync, compile, gates, publish, config) |
| `plugins/wigtn-plugins/contracts/INGEST-POLICY.md` | What may enter the team wiki, the four gates, publish and recall boundaries |
| `assets/readme/` | README images: `banner.jpg` (top of all three READMEs), `pipeline-flow.jpg` (The Pipeline), `agent-memory-tiers.jpg` (above the Agents list). The banner shows the version and the agent/command/skill/style counts, so a version bump or a count change needs a new banner |
| `plugins/wigtn-plugins/agents/prd-reviewer.md` | PRD digging — 4 adversarial lenses + conditional external grounding (self-contained) |
| `plugins/wigtn-plugins/agents/team-build-coordinator.md` | Team-based parallel build orchestration |

## Important Notes

- All skills and commands use Korean (한국어) for user-facing content
- Design style files follow a consistent pattern: philosophy, typography, layout, color, components, anti-patterns
- Fan-out is proportional to change size — a single reviewer is the default; splitting by category is the exception, not the rule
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
- WIGTN logos are obtained out-of-band by team members (see `skills/wigtn-ppt/assets/logo/README.md`); `wigtn-ppt` falls back to a CSS/SVG wordmark when binaries are absent, so the public plugin stays fully functional without them.
