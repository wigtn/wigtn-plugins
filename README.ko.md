<div align="center">

[English](README.md) | [한국어](README.ko.md) | [中文](README.cn.md)

<img src="assets/readme/banner.jpg" width="100%" alt="WIGTN Plugins: 하나의 플러그인, 11개 에이전트, 아이디어에서 검증된 커밋까지. /prd, /screen-spec, 병렬 /implement, /auto-commit">

**하나의 플러그인. 11개 에이전트. 아이디어에서 검증된 커밋까지.**

![Version](https://img.shields.io/badge/v0.1.36-Unified_Plugin-FF6B6B?style=for-the-badge)
![Agents](https://img.shields.io/badge/11-Agents-5A67D8?style=for-the-badge)
![Commands](https://img.shields.io/badge/5-Commands-38B2AC?style=for-the-badge)
![Skills](https://img.shields.io/badge/12-Skills-00D4AA?style=for-the-badge)
![Styles](https://img.shields.io/badge/20-Design_Styles-F59E0B?style=for-the-badge)

[![GitHub Stars](https://img.shields.io/github/stars/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/stargazers)
[![License](https://img.shields.io/badge/license-Apache_2.0-blue?style=flat-square)](LICENSE)
[![Contributors](https://img.shields.io/github/contributors/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/graphs/contributors)
[![Last Commit](https://img.shields.io/github/last-commit/wigtn/wigtn-plugins?style=flat-square)](https://github.com/wigtn/wigtn-plugins/commits/main)

</div>

---

## 왜 WIGTN Plugins인가?

**이 플러그인 없이:**
Claude Code 열기 → 두루뭉술한 프롬프트 작성 → 범용적인 코드 생성 → 30분 동안 수정 → 반복.

**WIGTN Plugins와 함께:**
`/prd` 실행 → 구조화된 계약 생성 → 필요하면 화면정의서 작성 → 구현 → 설정된 검증이 통과한 변경만 커밋.

---

## 뭘 하는 플러그인인가

WIGTN Plugins는 요구사항, 아키텍처, 구현, 리뷰를 담당하는 11개 전문 에이전트로 구성된 Claude Code 플러그인입니다. 독립적인 작업만 병렬로 실행하고, 하나의 계약을 PRD부터 커밋까지 이어갑니다.

WIGTN 팀원에게는 팀 지식 위키도 제공합니다. WIGTN 저장소에서 배운 것을 모아 두었다가 다음 작업에서 다시 꺼내 줍니다([자세히](#팀-지식-위키)).

```
/prd "OAuth 기반 SaaS 대시보드"  →  계약 기반 PRD + 작업 계획
/screen-spec dashboard           →  (UI 있을 때) IA + 플로우 + 화면 명세 + 클릭 가능한 HTML 와이어프레임
/implement --parallel            →  백엔드 + 프론트엔드 + AI + 운영 팀이 동시 빌드
/auto-commit                     →  findings 롤업 + 객관 검증 + 커밋
```

---

## 빠른 시작

```bash
# 설치
/plugin marketplace add wigtn/wigtn-plugins
/plugin install wigtn-plugins@wigtn-plugins

# 체험 — 이게 전체 워크플로우입니다
/prd 모던 디자인의 AI 스타트업 랜딩 페이지
/implement ai-landing
/auto-commit
```

끝입니다. 플러그인이 PRD 생성, 4카테고리 품질 분석, 아키텍처 결정, 디자인 스타일 선택, 병렬 빌드, 코드 리뷰, 커밋까지 전부 처리합니다.

---

## 파이프라인

<img src="assets/readme/pipeline-flow.jpg" width="100%" alt="전체 파이프라인: /prd(컨텍스트, 규모 등급, 적대적 렌즈 4개) → /screen-spec(IA, 사용자 흐름, lo-fi 와이어프레임 HTML) → /implement --parallel(Backend·Frontend·AI Server·Ops 팀이 SHARED_CONTEXT 공유) → /auto-commit(근거 있는 findings, 객관 검사, PR)">

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  /prd "OAuth 기반 SaaS 대시보드"                                             │
│                                                                             │
│  1. 컨텍스트 수집 ──── 프로젝트 구조, 기술 스택, package.json 스캔           │
│  2. AskUserQuestion ── 스케일 등급? (Hobby / Startup / Growth / Enterprise)  │
│  3. PRD 생성 ────────── PRD_{feature}.md  (7개 섹션, Gherkin 스토리)         │
│  4. 작업 계획 ────────── PLAN_{feature}.md (단계별 + 태스크)                  │
│                                                                             │
│  ┌─── prd-reviewer — 4개 적대적 렌즈 ─────────────────────────────────┐    │
│  │  Phase 0: 컨텍스트 수확 (CLAUDE.md, 코드 패턴, 의존성)              │    │
│  │  Phase 1: PRD 구조 파싱                                            │    │
│  │  Phase 2: ═════════════ 4개 적대적 렌즈 적용 ════════════           │    │
│  │           │ 완전성       │ 실현가능성    │ 보안        │ 일관성    │   │    │
│  │           │ FR/NFR/엣지  │ 스택 적합도   │ OWASP       │ 네이밍   │   │    │
│  │           │ 케이스, 중복  │ 변경 영향도   │ 인증/인가    │ PRD↔코드 │   │    │
│  │  Phase 3: 교차 카테고리 종합 (복합 위험 탐지)                        │    │
│  │  Phase 4: 품질 게이트 ─── PASS / WARN / BLOCKED                    │    │
│  └────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                          BLOCKED → 중단
                                    │ PASS / WARN
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  /implement ai-landing                                                      │
│                                                                             │
│  ┌─── DESIGN 단계 ───────────────────────────────────────────────────┐     │
│  │  ═══════════════ 3개 에이전트 병렬 실행 ═══════════════            │     │
│  │  │ Agent A          │ Agent B              │ Agent C          │   │     │
│  │  │ PRD 로드 +       │ architecture-decision│ 프로젝트 스캔 +  │   │     │
│  │  │ 품질 게이트      │ Mono/Modular/MSA     │ 갭 분석          │   │     │
│  │  ══════════════════════════════════════════════════════════════    │     │
│  │                          │                                        │     │
│  │  팀 배정 ─────────────── 파일 패턴 매칭 → 팀 결정                 │     │
│  │    api/, services/   → 백엔드                                     │     │
│  │    components/, app/ → 프론트엔드                                  │     │
│  │    ai/, llm/         → AI 서버                                    │     │
│  │    Dockerfile, CI/   → 운영                                       │     │
│  │                                                                   │     │
│  │  디자인 디스커버리 (프론트엔드 전용, 기존 스타일 없을 시) ────────  │     │
│  │    VS 기법: 4개 질문 → 스타일별 적합도 % → 선택                   │     │
│  │                                                                   │     │
│  │  ✋ 체크포인트: AskUserQuestion ── 진행 / 상세 검토 / 취소         │     │
│  └───────────────────────────────────────────────────────────────────┘     │
│                                                                             │
│  ┌─── BUILD 단계 ─── team-build-coordinator ─────────────────────────┐     │
│  │                                                                   │     │
│  │  Phase 0: 셋업 ─── SHARED_CONTEXT_{feature}.md + PLAN 원장       │     │
│  │           컨텍스트 수확: 기존 코드 샘플링 → 패턴 학습              │     │
│  │                                                                   │     │
│  │  Phase 1: 기반 구축 (백엔드 + 의존 팀 존재 시)                    │     │
│  │           백엔드: DB 스키마, 공유 타입, API 계약서 작성             │     │
│  │                    ↓ 다른 팀 언블록                                │     │
│  │                                                                   │     │
│  │  Phase 2: ════════════ 최대 4개 팀 병렬 실행 ════════════          │     │
│  │           │ 백엔드          │ 프론트엔드     │ AI 서버    │ 운영  │     │
│  │           │ backend-       │ frontend-      │ ai-agent   │ gen  │     │
│  │           │ architect      │ developer      │            │ pur  │     │
│  │           │                │ + 스타일 가이드 │            │      │     │
│  │           │ API, 서비스    │ 페이지, 컴포넌트│ LLM, STT  │ CI   │     │
│  │           │ DB, 미들웨어   │ 상태, 스타일링  │ 프롬프트   │ CD   │     │
│  │           ════════════════════════════════════════════════════     │     │
│  │           ▲ 읽기                   │ 쓰기                         │     │
│  │           └──── SHARED_CONTEXT ────┘                              │     │
│  │                                                                   │     │
│  │  Phase 3: 통합 검증 ─── API 계약 매칭, 타입 일관성,               │     │
│  │           Phase 0 학습 패턴 대비 패턴 검증                         │     │
│  │                                                                   │     │
│  │  Phase 4: 빌드 & 테스트 ─── typecheck + test + build              │     │
│  └───────────────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  /auto-commit                                                               │
│                                                                             │
│  Step 1: 브랜치 전략                                                        │
│          피처 브랜치 → 재사용 │ main + PLAN → feat/<name>                   │
│                                                                             │
│  Step 2: 품질 게이트                                                        │
│  ┌─── code-reviewer — 근거가 있는 findings ─────────────────────┐         │
│  │  각 finding: 파일 + 라인 + severity + confidence + 근거       │         │
│  │                                                               │         │
│  │  FAIL  ← critical ≥1                                          │         │
│  │  WARN  ← critical 0 AND (major ≥1 OR minor ≥5)                │         │
│  │  PASS  ← critical 0 AND major 0 AND minor <5                  │         │
│  └───────────────────────────────────────────────────────────────┘         │
│                                                                             │
│  Step 3: 객관 검증 ─── typecheck / lint / 설정된 검사                       │
│          non-zero exit → 차단                                               │
│  Step 4: 커밋 메시지 ─── <type>(<scope>): <subject> + 게이트 결과          │
│  ✋ 체크포인트: AskUserQuestion ── PR / Draft PR / 커밋만 / 취소            │
│  Step 5: git commit → git push -u → gh pr create                           │
└─────────────────────────────────────────────────────────────────────────────┘

공유 메모리 (3계층):
  Layer 1 — MEMORY.md ─────────── 세션 간 지속되는 프로젝트 컨벤션
  Layer 2 — SHARED_CONTEXT ────── 세션 스코프 API 계약, 타입, 패턴
  Layer 3 — PLAN 원장 ─────────── 태스크 체크박스 + 실행 로그
```

독립적인 단계는 병렬로, 의존성이 있는 단계는 순서대로 실행합니다. 실행 시간은 작업·모델·설정된 검사에 따라 달라집니다.

---

## 명령어

| 명령어 | 기능 |
|--------|------|
| `/prd <기능>` | 기능 아이디어로부터 PRD + 단계별 작업 계획 생성. 아홉 절(Overview, Goals, User Scenarios, Metrics / KPIs, Features & Requirements, Technical Requirements, Timeline, Q&A, References)로 쓰고 한국어와 영어 가운데 고릅니다. 내놓을 곳을 먼저 묻습니다: Confluence 페이지(Confluence MCP가 연결돼 있을 때), Google Docs용 .docx, Markdown. 한국어 문서는 내놓기 전에 표현을 다듬습니다 |
| `/screen-spec <기능>` | 선택적 UI 게이트: IA + 유저 플로우 + 화면별 명세 + 클릭 가능한 HTML 와이어프레임 + Dev Handoff. 흑백 + 의미색 lo-fi 와이어프레임 (스타일 결정은 `/implement` 단계) |
| `/implement <기능>` | 자동 병렬 모드 감지, 설계 + 빌드 (screen-spec 산출물이 있으면 입력으로 사용) |
| `/auto-commit` | 근거가 있는 findings → 결정론적 롤업 → 객관 검증 → 커밋 + PR |
| `/review-pr <PR>` | 터미널에서 GitHub PR 리뷰: diff 분석, severity findings, 인라인 코멘트 |

---

## 팀 지식 위키

WIGTN 팀원용 기능입니다. 직접 위키를 설정하지 않는 한 `github.com/wigtn/` 저장소 밖에서는 아무것도 모으지 않습니다.

| 시점 | 하는 일 |
|------|---------|
| 응답이 끝날 때 | 세션에서 배운 것(한 일이 아니라)을 짧은 글로 다시 쓰고, 시크릿·개인정보·고객 식별 정보를 4단 게이트로 거른 뒤 `wigtn/wigtn-team-wiki`(private)의 `per-user/<사용자>/`에 push |
| 프롬프트마다 | 관련 글 최대 3건(제목 + 요약 한 줄)을 컨텍스트에 붙임 |
| 세션 시작 | 팀원들의 새 글을 받고, 지난 세션에 못 보낸 커밋을 push |

- 글마다 고정 범례(AI, MLOps, Back-End, Front-End, DevOps, DataBase, Design-Pattern, SRE, Algorithm, Math, Research)에서 분야 하나와 태그 몇 개가 붙습니다. 위키는 이것으로 `INDEX.md`와 분야·project·태그 페이지를 만들고, `openwiki visualize`로 그래프를 볼 수 있습니다.
- 참여하려면 위키 저장소 쓰기 권한과 GitHub git 인증이 필요합니다. `~/.wigtn/knowledge-wiki.yml`의 `exclude`와 `enabled: false`가 항상 우선합니다.
- 정책: [`contracts/INGEST-POLICY.md`](plugins/wigtn-plugins/contracts/INGEST-POLICY.md). 설정·진단: [`skills/knowledge-wiki/SKILL.md`](plugins/wigtn-plugins/skills/knowledge-wiki/SKILL.md).

---

<img src="assets/readme/agent-memory-tiers.jpg" width="100%" alt="에이전트 계층: 코디네이터(team-build-coordinator, architecture-decision), 개발자(frontend-developer, backend-architect, mobile-developer, ai-agent), 품질·가드레일(code-reviewer, pr-reviewer, prd-reviewer, code-formatter, design-discovery)이 3층 공유 메모리(MEMORY.md, SHARED_CONTEXT, PLAN 원장)에 연결됨">

<details>
<summary><b>에이전트 (11개)</b> — 클릭하여 펼치기</summary>

### 코디네이터

| 에이전트 | 역할 |
|---------|------|
| `team-build-coordinator` | 백엔드, 프론트엔드, AI, 운영 팀을 병렬 배정 |
| `architecture-decision` | MSA vs 모놀리식 vs 모듈러 모놀리스 |

### 개발자

| 에이전트 | 역할 |
|---------|------|
| `frontend-developer` | React 19, Next.js 16+, 20개 디자인 스타일 |
| `backend-architect` | API 설계, 데이터베이스 스키마, 백엔드 패턴 |
| `mobile-developer` | React Native / Expo, 네이티브 모듈 |
| `ai-agent` | WhisperX STT, OpenAI/Anthropic 통합 |

### 품질

| 에이전트 | 역할 |
|---------|------|
| `code-reviewer` | 근거가 있는 findings와 결정론적 PASS/WARN/FAIL 롤업 |
| `pr-reviewer` | GitHub PR diff 리뷰, severity findings, 인라인 리뷰 코멘트 (`/review-pr`에서 사용) |
| `prd-reviewer` | 완전성, 실현가능성, 보안, 일관성에서 갭 탐지 |
| `code-formatter` | 다중 언어 자동 포맷팅 및 린트 수정 |
| `design-discovery` | VS 기법 기반 Web/Mobile 스타일 추천 |

</details>

<details>
<summary><b>스킬 (12개)</b> — 클릭하여 펼치기</summary>

| 스킬 | 제공하는 것 |
|------|-----------|
| `code-review-levels` | 심층 리뷰 (Level 3: 호출 체인, 에지 케이스, 동시성) 및 아키텍처 리뷰 (Level 4: SOLID, 계층 위반, 확장성) |
| `design-system-reference` | 20개 스타일 가이드 — 타이포그래피, 색상, 컴포넌트, 모션, 안티패턴. design-discovery와 연동하여 컨텍스트 기반 추천 |
| `architecture-diagram` | 아키텍처/플로우 다이어그램을 커밋 가능한 손그림 SVG + PNG로 생성(Excalidraw·Mermaid 손그림 톤: 거친 윤곽선, 파스텔 해칭, 한글 손글씨 제목. clean 스타일도 지원). 실제 브라우저에서 글자 크기를 잰 뒤 ELK로 배치해 글자가 잘리지 않고, 폰트를 SVG에 내장하며, 넘침·겹침이 있으면 레이아웃 검사가 실패 처리 |
| `demo-video` | 제품·시스템 데모 영상을 Remotion으로 만듭니다. 길이 제한과 해상도를 먼저 정하고 대본 한 벌로 자막과 (선택) TTS 음성을 함께 만듭니다. 대본의 주장과 숫자는 코드·결과 파일과 대조한 뒤 녹화합니다. 실제 화면 녹화는 capture slot에 넣습니다(빈 slot은 placeholder). 스틸 프레임을 체크리스트로 검토한 뒤 전체를 렌더하고 ffprobe로 결과를 잽니다. 논문 시연용 `paper-demo`와 소개용 `showcase` 프로필 |
| `knowledge-wiki` | 팀 지식 위키의 설정·정책 확인·진단·수동 축적. 수집과 회상은 훅이 자동으로 하고, 이 스킬은 확인과 조정에 씁니다 |
| `paper-scout` | 최근 arXiv 논문을 가져와 Hugging Face Daily Papers 업보트를 인기 신호로 붙이고, 이미 보여 준 논문은 빼고, 관심 프로필(`~/.config/wigtn/paper-scout/profile.md`, 없으면 `references/profile.md`)과 맞는 논문만 골라 한국어로 정리합니다. 요청하면 한 편의 TeX 소스와 그림까지 읽고 분석합니다. Semantic Scholar·OpenReview는 아직 연동하지 않았습니다 |
| `paper-workflow-figure` | 논문의 아키텍처·워크플로우 그림(Figure 1)을 Python 스크립트에서 생성한 TikZ 벡터 그림으로 만듭니다. 그림 요소, 컬러 미리보기, 인쇄 폭 흑백 교정본, 디자인 검토 루프가 들어 있습니다. TikZ가 되는 `pdflatex`와 poppler(`pdftoppm`)가 필요하며, `scripts/ensure_tex.sh`가 확인하고 설치 명령을 보여 주거나 실행합니다. 없으면 래스터 그림으로 대신하지 않고 멈춥니다 |
| `screen-spec` | PRD로부터 5종 UI 산출물 생성 — IA, User Flow, 화면별 명세, 클릭 가능한 Wireframe HTML, Dev Handoff. 흑백 + 의미색 lo-fi 와이어프레임(스타일은 `/implement`에서 결정). `/screen-spec`에서 호출 |
| `team-memory-protocol` | 병렬 빌드 중 에이전트 간 공유 컨텍스트(SHARED_CONTEXT) 관리 |
| `wigtn-artifact` | 문서형 페이지를 claude.ai 아티팩트로 만들고 같은 주소에서 한 층씩 다듬습니다(구조 → 간격과 글 → 색 → 세부). 형식(한 장 요약, 긴 안내서, 수치 소개서, 현황판)을 먼저 묻습니다. 연구를 정리하는 페이지는 묻지 않고 연구 보고서 형식으로 만듭니다. 제목 아래에 연구마다 tab을 두고 목차는 tab마다 달라집니다. 연구마다 Story(Loophole → Approach → Finding), Research Questions, 원고 figure 전부와 설명, Technical Depth, 출처를 붙인 Results, Unique Insight, Bottlenecks · Scalability가 들어갑니다. 그다음 행간·자간·문단 간격을 넉넉하게 잡은 light 전용 시작 파일을 Pretendard 본문 글꼴과 WIGTN 색 토큰으로 조립합니다. 왼쪽 목차가 있는 페이지는 목차 맨 위에 WIGTN 로고를 둡니다(팀 로컬 로고 파일, 없으면 CSS 워드마크). 연구 보고서의 Overview 카드에는 연구마다 진행률 막대가 들어갑니다. 도식은 JSON 입력을 ELK로 배치하고 겹침·돌아가는 선·표시 없는 순환이 있으면 멈춥니다 |
| `wigtn-html` | 발표 자료를 브라우저에서 넘기는 `.html` 파일 한 개로 만듭니다. pptx 자리에 쓰는 파일입니다. 창 크기에 맞춰 커지고 작아지는 1280×720 무대의 16:9 장표, 키보드·밀기 넘김, 단계 공개, 탭, 노드를 누르면 이어진 선만 남는 도식, 찍어 온 웹 화면을 넣는 근거 칸, 막대 비교, 큰 숫자 줄, 목차, 발표자 메모가 들어 있고 브라우저 인쇄로 장표 한 장이 한 쪽인 PDF가 나옵니다. 이야기 규칙은 `wigtn-ppt`, 글자와 색 토큰은 `wigtn-artifact`의 것을 씁니다. Pretendard를 쓰인 글자만 남겨 그림과 함께 파일 안에 넣으므로 네트워크 없이 열리고 메일로 보내도 깨지지 않습니다. 스크롤하는 문서를 파일 한 개로 내보낼 수도 있습니다 |
| `wigtn-ppt` | 발표·브리핑 자료를 이야기부터 설계해 편집 가능한 .pptx로 생성. 한 문장 주장과 단계 지도(목차)를 먼저 세우고 장마다 주장형 제목·부제·근거·큰 숫자·출처를 정함. 주제형 제목, 출처 없는 숫자, 반론 없는 제안, 넘치는 글자, 한글 띄어쓰기 오류는 빌드 전에 검사기가 막음. 고정 격자 위 16가지 레이아웃(제목 28pt, 부제 16pt, 읽는 글자 14pt 이상), 기본 차트, PowerPoint에서 도형으로 풀 수 있는 SVG, 발표자 노트, LibreOffice 렌더 확인. WIGTN Light/Dark·중립 테마 또는 테마 파일. HTML 출력도 유지. 템플릿이 덱 한 종류의 문법(장 틀, 테마, 뼈대, 권장 배치, 말투 규칙, 예제)을 묶음: `talk`(기본), `briefing`(결론 먼저, 장마다 머리말·주장 제목·☞ 결론·출처와 상태), 새 템플릿 시작 파일과 레퍼런스 덱으로 템플릿을 만드는 안내. 구조·흐름 그림은 기본으로 `architecture-diagram`, 논문 그림을 다시 쓸 때 `paper-workflow-figure` |

</details>

<details>
<summary><b>디자인 스타일 (20개)</b> — 클릭하여 펼치기</summary>

각 스타일 가이드는 철학, 타이포그래피, 레이아웃, 색상, 컴포넌트, 모션, 안티패턴 체크리스트를 포함합니다.

| 스타일 | 분위기 |
|--------|--------|
| Editorial | 매거진 레이아웃, 강렬한 세리프 타이포그래피 |
| Brutalist | 날것의 대담함, 파격적 |
| Glassmorphism | 블러와 투명도의 젖빛 유리 효과 |
| Swiss Minimal | 그리드 기반, 타이포그래피 중심 |
| Neomorphism | 소프트 UI, 인셋/아웃셋 그림자 |
| Bento Grid | 카드 기반 그리드 (Apple 스타일) |
| Dark Mode First | 처음부터 다크 인터페이스로 설계 |
| Minimal Corporate | 깔끔한 비즈니스 감성 |
| Retro Pixel | CRT 효과, 모노스페이스, 터미널 향수 |
| Organic Shapes | 블롭, 자연 곡선, 대지 색감 |
| Maximalist | 대담한 타이포, 강렬한 색상, 레이어드 |
| 3D Immersive | CSS 3D 변환, 패럴랙스, 깊이감 |
| Liquid Glass | 유체 반투명 유리, 동적 반사 |
| Claymorphism | 부드러운 3D 클레이, 파스텔 톤 |
| Minimalism | 극도의 단순, 여백 중심 |
| Neobrutalism | 컬러풀 악센트, 대담한 보더 |
| Skeuomorphism | 현실적 텍스처, 물리적 메타포 |
| Aurora / Gradient Mesh | 메시 그라디언트, 앰비언트 글로우, 몽환적 |
| Terminal / Hacker | 모노스페이스 중심, 정보 밀도 높은, 시맨틱 컬러 |
| Kinetic Typography | 스크롤 기반 텍스트 애니메이션, 분할 리빌 |

`design-discovery` 에이전트가 VS (Verbalized Sampling) 기법으로 프로젝트에 최적의 스타일을 추천합니다.

</details>

<details>
<summary><b>훅 (6개)</b> — 클릭하여 펼치기</summary>

| 훅 | 트리거 | 기능 |
|----|--------|------|
| 위험 명령 차단 | `Bash` PreToolUse | `rm -rf /`, `git push --force`, `git reset --hard`, `DROP TABLE` 차단 |
| 커밋 품질 게이트 | `Bash` PreToolUse (`git commit`) | `hooks/gate.sh` 실행: 최근 게이트 PASS 없는 `/auto-commit` 커밋을 막고, `.wigtn/checks.sh`(typecheck/lint)가 실패하면 커밋 차단 |
| 게이트 상태 경고 | SessionStart | 게이트 스크립트 경로를 못 찾으면(검사 없이 커밋이 통과하는 상태) 사용자와 Claude에게 경고 |
| 지식 위키 축적 | Stop (비동기) | 세션에서 배운 것을 정책 게이트를 거쳐 팀 위키에 축적. `github.com/wigtn/` repo 작업은 폴더 위치와 무관하게 `wigtn-team-wiki`로, 그 외 repo는 설정된 경우에만 |
| 지식 위키 회상 | UserPromptSubmit | 관련 위키 글 최대 3건(제목 + 요약 한 줄, 1,200자 이내)을 컨텍스트에 붙임. 이 repo가 기록을 보내는 위키에서만 읽어서 exclude 된 repo에는 붙이지 않음 |
| 지식 위키 동기화 | SessionStart (비동기) | 팀원들의 새 글을 pull 하고, 지난 세션에 못 보낸 커밋을 push. 첫 실행 때 위키를 clone |

</details>

---

## 시나리오

<details>
<summary><b>풀스택 SaaS 처음부터</b></summary>

```bash
/prd 칸반 보드와 팀 협업이 있는 프로젝트 관리 도구
# → 4-렌즈 분석: "누락: 실시간 동기화, 역할 권한"

/implement --parallel project-management
# 백엔드: API 엔드포인트, Prisma 스키마, 인증 미들웨어
# 프론트엔드: 칸반 보드, 팀 뷰, 대시보드
# 운영: Dockerfile, GitHub Actions CI/CD

/auto-commit
# findings 롤업 PASS + 객관 검증 통과 → 자동 커밋
```

</details>

<details>
<summary><b>React Native 모바일 앱</b></summary>

```bash
/prd 운동 기록, 진행 차트, Apple Health 동기화가 있는 피트니스 트래커

/implement fitness-tracker
# Expo Router + Zustand + MMKV + React Query
# 생체 인증, 햅틱 피드백, 오프라인 동기화
```

</details>

<details>
<summary><b>디자인 주도 랜딩 페이지</b></summary>

```bash
/prd 모던 디자인의 AI 스타트업 랜딩 페이지

/implement ai-landing
# design-discovery 활성화 → Glassmorphism 또는 Liquid Glass 추천
# 프론트엔드 팀: Hero, Features, Pricing, CTA — 선택된 스타일 적용
```

</details>

<details>
<summary><b>백엔드 API + AI 기능</b></summary>

```bash
/prd WhisperX STT와 LLM 요약이 있는 전사 서비스

/implement --parallel transcription-service
# 백엔드 → API + DB + 인증
# AI → WhisperX + OpenAI/Anthropic 패턴
# 프론트엔드 → 업로드 UI + 전사 뷰어
```

</details>

---

## 기술 스택

| 도메인 | 기술 |
|--------|------|
| 프론트엔드 | React 19, Next.js 16+, Tailwind CSS, Radix UI |
| 백엔드 | NestJS, Express, FastAPI, Prisma, Drizzle |
| 모바일 | React Native 0.73+, Expo SDK 52+ |
| AI | WhisperX, OpenAI GPT, Anthropic Claude |
| DevOps | Docker, Kubernetes, GitHub Actions |
| 디자인 | 20개 스타일 시스템, VS 기반 디스커버리, HIG, MD3 |

---

## 기여하기

구조·규칙·버전 관리는 [CONTRIBUTING.md](CONTRIBUTING.md)를 봅니다. PR 전에 CI와 같은 검사를 돌립니다:

```bash
python3 .github/scripts/validate_plugin.py      # manifests, counts, version
python3 .github/scripts/check_contracts.py      # prompt contracts, hooks schema
python3 .github/scripts/test_knowledge_wiki.py  # knowledge-wiki boundaries (no model calls)
bash .github/scripts/test_gate.sh && bash .github/scripts/test_danger_hook.sh && bash .github/scripts/test_context_scripts.sh
```

---

## 라이선스

Apache License 2.0 — [LICENSE](LICENSE) 참조.

---

<div align="center">

**Built by [WIGTN](https://wigtn.com)**

고객을 위해 만들고, 배운 것을 공개하는 한국의 독립 AI 팀입니다.

</div>
