---
description: |
  Generate structured PRD documents from vague feature requests, and deliver them
  where the team reads documents: a Confluence page, a .docx for Google Docs, or Markdown.

  Trigger keywords:
  - Commands: "/prd", "PRD 작성해줘", "기능 정의서", "요구사항 문서"

  - Natural language (바이브 코더 친화):
    - "~하는거 만들고 싶어", "~하는 기능 필요해"
    - "~할 수 있게 해줘", "~하는 앱 만들어줘"
    - "~하는 서비스 기획해줘", "이런 거 가능해?"
    - "아이디어가 있는데", "기능 추가하고 싶어"
    - "~하는 사이트 만들어줘", "~하는 시스템 구축해줘"
    - "컨플루언스에 PRD 올려줘", "PRD 워드로 뽑아줘", "PRD 영어로 써줘"
---

# PRD Generation

모호한 기능 요청을 구조화된 PRD 문서로 바꾸고, 팀이 문서를 읽는 곳에 내놓는다.

파이프라인: `/prd` → `prd-reviewer` → (FE 페이지 있으면) `/screen-spec` → `/implement` → `/auto-commit`

PRD는 엔지니어만 읽는 문서가 아니다. 기획자와 의사결정권자가 앞의 네 절(Overview, Goals,
User Scenarios, Metrics / KPIs)만 읽고도 이 일을 할지 판단할 수 있어야 한다. 그래서 왜 하는지를
먼저 쓰고 어떻게 만드는지를 뒤에 쓴다.

## Step 1 — 계약을 먼저 읽는다 (건너뛰지 않는다)

**`${CLAUDE_PLUGIN_ROOT}/contracts/PRD-CONTRACT.md`를 Read한다.**
PRD 골격·섹션 조건·Critical 항목은 전부 그 파일에 있다. 이 커맨드는 그것을 재진술하지 않는다.

## Step 2 — 내놓을 곳, 언어, 유형, 규모를 한 번에 묻는다

쓰기 전에 AskUserQuestion 한 번으로 묻는다. 사용자가 이미 말한 것은 질문에서 뺀다.

**① 내놓을 곳.** 묻기 전에 Confluence에 쓸 수 있는 MCP 도구가 있는지 본다. 도구 이름에
`confluence`나 `atlassian`이 들어 있고 페이지를 만드는 동작이 있으면 쓸 수 있는 것이다
(도구 이름은 서버마다 다르다. 지연 로드되는 도구는 ToolSearch로 찾는다).

| 선택지 | 내놓는 것 | 선택지에 넣는 조건 |
|---|---|---|
| Confluence | Confluence 페이지 + 마크다운 원본 | Confluence MCP 도구가 있을 때만. 있으면 맨 앞에 두고 "(추천)" |
| Google Docs (.docx) | `.docx` 파일 + 마크다운 원본 | 늘. Confluence가 없으면 맨 앞에 두고 "(추천)" |
| Markdown | `.md` 파일만 | 늘. 사내망에서 LLM으로 옮기거나 등록할 때 알맞다 |

어느 쪽을 골라도 마크다운 원본은 저장소에 남긴다. `prd-reviewer`, `/screen-spec`, `/implement`가
그 파일을 읽는다. Confluence 페이지와 `.docx`는 그 원본에서 만든 사본이다.

**② 언어.** `한국어` | `English`. 절 제목은 어느 쪽이든 계약의 영문 제목을 그대로 쓴다.
본문만 고른 언어로 쓴다. 헤더 `> **Language**:` 에 `ko`나 `en`을 적는다.

**③ 문서 유형.** `product-feature` | `internal-backend` | `refactor` (섹션 활성 규칙은 계약 §문서 유형).
요청에서 드러나면 묻지 않는다. 판정 결과를 헤더 `> **Type**:` 에 쓴다.

**④ Scale Grade.** `Hobby | Startup | Growth | Enterprise` (`refactor`는 생략). 등급 경계는 계약 §6.0.

AskUserQuestion을 쓸 수 없는 환경이면 같은 선택지를 글로 한 번 묻는다.

## Step 3 — 프로젝트 컨텍스트와 근거

기존 PRD(`prd/`, `docs/prd/`), 기술 스택(`package.json` 등), API·컴포넌트·스키마 구조를 확인해
PRD가 실제 코드베이스와 어긋나지 않게 한다.

Overview와 Metrics / KPIs에는 근거 수치가 들어간다. 대화나 저장소에서 찾지 못한 수치는
지어내지 않는다. 아래 가운데 빠진 것을 **한 번에 모아** 묻는다. 사용자가 모른다고 하면 계약이
정한 대로 "측정 안 됨"이나 "미정"으로 쓴다.

- 지금 무엇이 얼마나 문제인가(지금 값)
- 무엇이 얼마가 되면 성공인가(목표 값과 기한)
- 맞춰야 하는 날짜가 있는가
- 우리가 통제하지 못하는 외부 시스템이 있는가

## Step 4 — 작성

계약의 골격대로 PRD를 쓴다. 문장 규칙:

1. **구체적으로** — "카테고리별 필터링" (O) / "검색 가능" (X)
2. **측정 가능하게** — "p95 < 200ms" (O) / "빠른 응답" (X)
3. **검증 가능하게** — 모든 시나리오에 수용 기준
4. **읽는 사람의 말로** — Overview부터 Metrics / KPIs까지는 엔지니어가 아닌 사람도 읽는다.
   내부 식별자와 약어를 풀어 쓴다. 기술 용어는 Technical Requirements에서 쓴다.
5. API 명세는 Request / Response / Error를 모두 정의한다.
   REST 외(GraphQL / gRPC / WebSocket / OpenAPI) 템플릿이 필요하면
   `${CLAUDE_PLUGIN_ROOT}/commands/references/prd-api-templates.md`를 읽는다.

영어로 쓸 때도 같은 규칙이다. 한국어 초안을 옮기지 않고 처음부터 영어로 쓴다.

## Step 5 — 원본 저장

AskUserQuestion으로 위치 확인: `docs/prd/` (권장) | `prd/` | 루트. 파일 이름은 `PRD_{feature-name}.md`.

이어서 실행 계획을 `docs/todo_plan/PLAN_{feature-name}.md`로 생성한다.
PRD의 §7.2 Implementation Phases를 Phase로, §5 FR을 Task로 매핑하고 **의존성 순서대로** 배치한다.
각 Task는 `- [ ]` 체크박스로 쓴다 — 이 파일이 `/implement`의 진행 원장(ledger)이다.

## Step 6 — 검증 (Quality Gate)

`prd-reviewer` 에이전트를 실행한다. 판정은 **findings 롤업**이다:

| 결과 | 조건 | 다음 |
|---|---|---|
| ❌ BLOCKED | Critical ≥1 | 수정 후 재검증 |
| ✅ PASS | Critical 0 | 다음 단계로 |

Critical은 위치 / 문제 / 영향 / 개선안 4줄로 제시한다. Major·Minor는 건수만 요약한다.

## Step 7 — 표현 다듬기 (한국어일 때는 건너뛰지 않는다)

게이트를 통과한 뒤, 내놓기 직전에 한다. 내용을 고친 뒤에 다듬어야 다시 다듬을 일이 없다.

`Language`가 `ko`면 아래를 돌린다.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/prd_wording.py" <PRD.md 경로>
```

무거운 한자어, 상투어, 영어를 소리만 옮긴 말, 줄표, 번역투를 줄 번호와 함께 알려 준다.
스크립트는 찾기만 한다. 고치는 일은 문맥을 보고 직접 한다.

- 알려 준 표현을 읽는 사람이 바로 알아듣는 말로 바꾼다. 바꿀 말이 "수치로 쓴다"면 수치를 넣고,
  수치가 없으면 그 표현을 뺀다.
- 낱말만 바꿔 끼우지 않는다. 문장이 어색해지면 문장을 다시 쓴다.
- 절 제목, Role Key, FR ID, 코드, API 경로, 수치, 인용한 말은 건드리지 않는다.
- 뜻이 달라지는 고침은 하지 않는다. 표현만 고친다.
- 고친 뒤 스크립트를 다시 돌려 남은 것을 본다. 일부러 남긴 표현은 이유를 한 줄로 알린다.

`Language`가 `en`이면 스크립트를 돌리지 않는다. 대신 한 번 읽으며 뜻 없는 강조어
(seamless, robust, leverage, cutting-edge 등)와 수치 없는 주장을 덜어 낸다.

## Step 8 — 내놓기

원본 마크다운은 이미 저장돼 있다. Step 2에서 고른 곳에 따라 더 한다.

**Confluence.** 페이지를 만드는 일은 팀이 보는 곳에 글을 올리는 일이다. 만들기 전에 스페이스,
상위 페이지, 제목을 사용자에게 확인한다. 모르면 MCP 도구로 스페이스 목록을 보여 주고 고르게 한다.

- 같은 제목의 페이지가 이미 있으면 덮어쓰지 않는다. 새 판으로 고칠지, 다른 제목으로 만들지 묻는다.
- 본문은 원본 마크다운을 그대로 보낸다(도구가 마크다운을 받지 않으면 그 도구가 요구하는 형식으로 바꾼다).
- Mermaid 블록은 Confluence에서 그림으로 보이지 않을 수 있다. 코드 블록으로 남기고 그 사실을 알린다.
- 만든 뒤 페이지 주소를 원본 헤더에 `> **Confluence**: <주소>` 로 적는다.
- 도구 호출이 실패하면 `.docx`로 넘어가지 않고 실패한 이유와 함께 묻는다.

**Google Docs (.docx).**

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/prd_docx.py" <PRD.md 경로> --out <PRD.md와 같은 폴더>/PRD_{feature-name}.docx
```

제목은 Heading 스타일, 표는 표로 들어간다. Google Drive에 올리면 Google Docs로 열린다.
Mermaid 블록은 그림이 아니라 원문으로 들어간다. Google Drive MCP 도구가 있어도 올리기 전에
사용자에게 묻는다. `.docx`는 원본에서 다시 만들 수 있는 사본이라 저장소에 커밋할지는 사용자가 정한다.

**Markdown.** 더 할 일이 없다. 원본이 결과물이다.

원본을 고치면 사본도 다시 만든다. 사본만 고치지 않는다.

## Step 9 — 다음 단계

§6.9 Pages에 `Has FE Components: Yes` 행이 **1개 이상이면** `/screen-spec {feature}` 권장,
아니면 곧바로 `/implement {feature}`.

아래를 함께 보고한다.

- PRD 원본 경로, PLAN 경로
- 내놓은 곳(Confluence 페이지 주소나 `.docx` 경로)
- 게이트 결과, 감지된 FE 페이지 수
- 표현 다듬기에서 고친 건수(한국어일 때)
- "측정 안 됨"이나 "미정"으로 남은 항목. 누가 채워야 하는지 함께
