---
description: |
  Implement a feature from a PRD (design, confirm, build, verify). Use when the user runs /implement,
  names a PRD or FR id to build, or asks to build a described feature.
  Not for "계속해", "진행해줘" on work already under way, or for questions about code.
  Trigger keywords: "/implement", "구현해줘", "PRD대로 만들어줘", "개발 시작", "바로 구현".
---

# Implement

PRD에 정의된 기능을 구현한다.

파이프라인: `/prd` → `prd-reviewer` → (FE 있으면 `/screen-spec`) → **`/implement`** → `/auto-commit`

**핵심 원칙 — 설계-구현 분리**: DESIGN → **사용자 확인(Y/n)** → BUILD. 확인 없이 구현을 시작하지 않는다. 이것은 오버헤드가 아니라 안전장치다.

## 진행 원장 (ledger)

`docs/todo_plan/PLAN_{feature}.md`의 `- [ ]` 체크박스가 진행 상태의 **정본**이다. task 완료마다 `[ ]` → `[x]`로 갱신하고, Phase 완료 시 Progress 표와 Execution Log(시각은 `YYYY-MM-DD HH:MM`)를 기록한다.

서브에이전트에는 작업 추적 도구가 없어서 원장이 유일한 공유 수단이다.

PLAN 파일이 없으면 PRD 기반으로 계획을 세우고, 구현 완료 후 PLAN 생성을 제안한다.

## 작업 규모 triage — 진입 시 최초 1회

| 분류 | 정의 | 신호 |
|------|------|------|
| **quick-fix** | 버그픽스·소규모 수정·문구/설정 변경. 단일 관심사, 새 아키텍처 결정 불요. | "버그", "고쳐", "오타", "~만 바꿔", "롤백"; 예상 변경 ≤2 파일; 기존 코드 국소 수정 |
| **feature** | 기존 코드베이스에 기능 추가. 기존 스택/패턴 위에서 구현. | 단일~소수 팀; 새 모듈 소수; 기존 아키텍처 재사용 |
| **greenfield** | 새 프로젝트 또는 대형 기능. 아키텍처를 새로 정해야 함. | 새 레포/앱; 다수 팀·도메인; 아키텍처 미정; PRD 필수 |

요청 문구 + PRD 존재 여부 + 예상 변경 범위 + 새 아키텍처 필요 여부를 함께 본다. 애매하면 가벼운 쪽으로 시작하고, 아키텍처 결정이 필요하다는 것이 드러나면 올린다. 판정은 한 줄로 알린다(예: `triage: quick-fix — 단일 파일 버그픽스로 판단, 경량 경로 진행`).

| 단계 | quick-fix | feature | greenfield |
|------|-----------|---------|-----------|
| PRD 품질 게이트 (Step 0) | PRD 있을 때만 | 예 | 예 |
| 아키텍처 결정 (Step 2) | 스킵 | 조건부(기존 스택 있으면 스킵) | 항상 |
| DESIGN Step 3~5 | 인라인 경량(영향 파일만) | 예 | 예 |
| 디깅 상세검토 (`prd-reviewer`) | 스킵 | 사용자 선택 시만 | 사용자 선택 시만 |
| 사용자 확인 (Step 6) | 예(요약 1줄 + Y/n) | 예 | 예 |
| BUILD | 인라인 | 인라인. 독립된 팀이 둘 이상이면 병렬 | 인라인 또는 병렬 (아래 조건) |
| 별도 verifier (Step 4.5) | 아니요 | 조건부 | 조건부 |

quick-fix가 스킵하는 것은 **오케스트레이션 오버헤드지 안전장치가 아니다** — Step 6 확인과 커밋 전 확인은 그대로 유지한다.

**수동 오버라이드**: `--full`(풀 파이프라인 강제) · `--quick`(경량 경로 강제, greenfield에 쓰면 경고 후 진행). `--parallel`/`--sequential`은 feature/greenfield의 BUILD 모드에만 적용된다.

## 병렬 모드

- **전제**: `feature`/`greenfield`만. `quick-fix`는 항상 단일 에이전트.
- **기본값**: sequential.
- **켜는 조건**: 서로의 결과를 기다리지 않고, 같은 파일을 고치지 않으며, 각각 혼자 하기에 큰 팀이 둘 이상일 때만 켠다.
  순서가 있는 작업을 나누면 조율 비용이 이득보다 커진다. Phase 수나 파일 수는 조건이 아니다.
- DESIGN은 나누지 않는다. Step 0·0.5·1·3의 읽기 호출만 한 메시지에서 함께 보낸다.
- 활성화 시 현재 모드와 활성 에이전트 수를 한 줄로 표시하고 `--sequential`로 끌 수 있음을 안내한다.

## Usage

```bash
/implement 사용자 인증
/implement FR-006              # PRD 기능 ID로 직접 지정
/implement --parallel 사용자 인증
/implement --quick 오타 수정
/implement --full 로그인 버그
/implement --no-tracker 사용자 인증
```

## Parameters

- `feature-name or FR-ID`: 기능명 또는 기능 ID (required)
- `--quick`: triage를 무시하고 경량 경로(quick-fix) 강제
- `--full`: triage를 무시하고 풀 파이프라인 강제
- `--parallel`: 병렬 모드 강제 활성화 (feature/greenfield BUILD)
- `--sequential`: 순차 모드 강제
- `--full-stack`: (deprecated) 모든 팀 강제 활성화로 매핑
- `--no-tracker`: 이슈 트래커(Linear) 연동을 무시하고 원큐 플로우로 진행
- `--resume`: 저장된 진행 상태에서 마지막 실패 지점부터 재개 (인자 없이 `/implement {feature}` 와 동일)
- `--restart`: 저장된 진행 상태를 버리고 처음부터 다시 실행

---

## DESIGN Phase

> `quick-fix`는 이 Phase를 **인라인 최소 수행**한다 — 영향 파일 Read → 계획 1~3줄 → Step 6 확인. Step 2와 디깅은 건너뛴다.

### Step 0: PRD 품질 검증 (Quality Gate)

`/prd` 실행 시 저장된 prd-reviewer 결과 또는 PRD 메타데이터에서 검증 상태를 읽는다.

| Critical 이슈 | 상태 | 액션 |
|--------------|------|------|
| **0개** | PASS | Step 1로 진행 |
| **1개 이상** | BLOCKED | 구현 중단 |

BLOCKED이면 Critical 이슈(번호·위치·영향)를 나열하고 ① PRD 수정 후 재실행 ② 강제 진행("Critical 무시하고 진행" 입력, 보안 취약점·구현 실패 위험 경고) 중 선택하게 한다.

### Step 0.5: 이슈 트래커 감지 (읽기 전용)

이름에 `linear`가 들어간 MCP 도구가 있으면(대소문자 무관, 지연 로드 도구는 ToolSearch로 찾는다) `issue_tracker = linear`, 없거나 `--no-tracker`면 `none`(원큐 플로우).

연동 감지 시 읽기 전용으로 수집한다. 도구 이름은 서버마다 다르니 아래 이름은 하는 일로 보고 맞는 도구를 쓴다:

- `mcp__linear__list_teams` → 팀 1개면 자동 선택, 여러 개면 Step 6에서 선택 요청.
- `mcp__linear__list_projects` → Epic을 어디에 둘지 판단 (Step 7에서 사용).
- `mcp__linear__list_issue_statuses` → **상태 이름은 팀마다 다르므로 글자가 아닌 `type`으로 매칭한다**:
  - `started_state` = `type: "started"` (예: "In Progress", "In Dev")
  - `done_state` = `type: "completed"` (예: "Done", "Shipped")
  - 같은 type이 여러 개면 워크플로우 순서상 첫 번째. 없으면 가장 가까운 상태로 폴백하고 경고.
  - BUILD의 상태 전환은 이 두 변수만 쓴다 — 이름을 하드코딩하지 않는다.

> **쓰기 금지**: 실제 에픽/이슈 생성은 Step 6 승인 이후(Step 7)에만 한다. 이 단계는 읽기만 한다.

결과는 한 줄 요약(예: `Linear 연결됨 · 팀: Engineering`). 미연동이면 "이슈 트래커 미연동 → 원큐 플로우로 진행".

### Step 1: PRD 검색

기능명 또는 `FR-XXX`로 `prd/`, `docs/prd/`, `requirements/`, `specs/` 등에서 PRD를 찾는다. 못 찾으면 ① `/prd [기능명]` 먼저 작성 ② 경로 직접 지정 ③ PRD 없이 진행(권장하지 않음) 중 선택하게 한다.

### Step 2: 아키텍처 결정

> `greenfield`만 항상 수행. `feature`는 기존 스택/아키텍처가 감지되면 그것을 존속하고 스킵. `quick-fix`는 스킵.

PRD와 Scale Grade(PRD §6.0, 없으면 Hobby)를 보고 여기서 직접 정한다. 유형, 스택, 폴더 구조를 근거와 함께 짧게 적어 Step 6에서 확인받는다.

- 요구사항을 만족하는 가장 단순한 구조를 고른다. 서비스 분리는 PRD가 독립 배포나 독립 확장을 요구할 때만 한다.
- 규모보다 과하거나 부족한 기술은 대안과 함께 제안한다. PRD에 사용자가 적은 선택은 그대로 둔다.
- 인증, 암호화, 요청 제한은 규모가 작아도 뺄 대상으로 보지 않는다.
- 가격과 한도는 기억으로 적지 않는다. 확인하지 못했으면 그렇게 표시한다.

### Step 3~4: 프로젝트 상태 분석

레포 상태 조회는 스크립트가 한 번에 처리한다. **`ls`/`find`/`cat package.json`/`git log`/`node -v` 같은 조회 명령을 따로 실행하지 말 것.**

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/repo-context.sh"
```

반환 JSON에 파일 목록·디렉터리 구조·`package.json` 스크립트·**검증 명령(`verify_commands`, 감지 여부는 `verify_detected`)**·PRD/PLAN 경로·런타임 버전·git 상태가 들어 있다. 파일 목록은 tracked·untracked 를 모두 담되 200개에서 자르고, 잘리면 `files_truncated`가 true다(`file_count`는 자르기 전 전체 수).

**`verify_detected`가 true면 검증은 `verify_commands`에 적힌 명령만 쓴다.** `npm test`가 실패한다고 다른 테스트 러너 호출 방식(node --test 변형 등)을 시도하지 말 것 — 명령이 틀린 게 아니라 코드가 틀린 것이다.

**`verify_detected`가 false면 검증을 건너뛰지 말고 직접 찾는다.** 스크립트가 감지하는 것은 npm/pnpm/yarn/bun 스크립트, `pyproject.toml`(pytest·ruff·mypy), `go.mod`, `Cargo.toml`, Makefile 타깃까지다. 그 밖의 빌드 체계는 레포에서 검증 방법을 찾아 실행하고, 정말 없으면 없다는 사실을 보고한다.

이 JSON으로 기존 구현 여부, 관련 파일 위치, 사용 중인 패턴·컨벤션을 파악해 **이미 된 부분은 다시 만들지 않는다**. 파일 내용이 더 필요하면 그때 Read 한다. 새 코드는 발견한 컨벤션을 따른다.

**화면정의서가 있으면 읽는다.** `docs/prd/screens/{feature}/` 가 존재하면
`03-SCREEN-SPEC.md`(화면별 상태·컴포넌트)와 `05-DEV-HANDOFF.md`(FR ↔ 화면 ↔ 컴포넌트 매핑, §7 미결 질문)를
Read해 Step 5 계획의 입력으로 쓴다. 없으면 PRD만으로 진행한다.
`/screen-spec` 이 산출물을 내놓아도 여기서 읽지 않으면 그 단계는 값을 하지 못한다.

### Step 5: 구현 계획 수립

생성/수정할 파일을 표로 정리하고 **각 파일에 담당 `FR`을 매핑한다**. 이 매핑이 Step 5.7 이슈 본문의 "구현 범위(파일)"과 BUILD 루프의 작업 범위를 결정하므로, 이슈 트래커 연동 시에는 필수다. 여러 FR이 한 파일을 건드리면 의존성 순서상 **나중 FR 이슈**가 그 파일을 마지막에 커밋한다(앞 FR은 자기 범위만 부분 작성).

### Step 5.5: 팀 할당

| 팀 | 활성화 조건 | Agent |
|-----|-----------|-------|
| Backend | api/, services/, models/, prisma/ 파일 존재 | `backend-architect` |
| Frontend | components/, pages/, app/, styles/ 파일 존재 | `frontend-developer` |
| AI Server | ai/, llm/, stt/, ml/ 파일 또는 PRD에 AI 키워드 | `ai-agent` |
| Mobile | app.json, ios/, android/, React Native 의존성 | `mobile-developer` |
| Ops | Dockerfile, .github/, k8s/ 파일 존재 | `general-purpose` |

팀별 활성 여부·task 수·담당 에이전트를 Step 6 확인에 포함한다.

### Step 5.6: 디자인 결정 (새 화면이 있을 때)

위에서부터 보고 처음 맞는 것으로 정한다.

1. 프로젝트에 디자인 시스템, 토큰, 기존 화면이 있으면 그것을 따른다. 새 방향을 만들지 않는다.
2. 사용자가 시안, 스크린샷, 브랜드 가이드를 줬으면 그것이 정본이다.
3. 둘 다 없으면 `wigtn-plugins:frontend-design` 스킬을 불러 설계안(색, 글꼴, 배치, 원칙)을 세운다. PRD에 스타일 이름이 있으면 그 말을 조건으로 넣는다.

사용자가 다른 디자인 스킬을 쓰자고 했으면 3에서 그것을 대신 쓴다. 디자인 스킬 둘을 함께 부르지 않는다.
화면 문구는 어느 경우든 `${CLAUDE_PLUGIN_ROOT}/skills/wigtn-writing/SKILL.md`를 따른다.
설계안은 Step 6에서 함께 확인받고, 화면을 만드는 쪽에 그대로 넘긴다.

### Step 5.7: 이슈 구조 설계 (`issue_tracker = linear` 일 때만)

PRD 구조를 그대로 매핑해 **제안만** 만든다 (생성은 Step 7).

| Linear | 소스 |
|--------|------|
| Epic (부모 이슈) | 기능명 / PRD 제목 — 1개 |
| 하위 이슈 | PRD §FR 각 1개, `parentId` = Epic |
| 의존성 | FR 테이블 Dependencies 컬럼. `FR-002 → FR-001` 이면 FR-002가 FR-001에 `blockedBy` |
| 우선순위 (선택) | FR Priority (Must→Urgent, Should→High, Could→Medium) |
| 라벨 (선택) | Implementation Phase (MVP/Enhancement 등) |

하위 이슈 본문: **기능**(FR 설명) / **구현 범위(파일)**(Step 5 매핑) / **완료 조건**(acceptance criteria) + `Generated from PRD §{FR-ID}`.

FR 의존성 그래프를 **위상 정렬**해 BUILD 실행 순서를 정한다. 순환이 있으면 경고하고 해당 의존성을 무시하고 진행할지 묻는다.

### Step 6: 사용자 확인 (CHECKPOINT)

1)을 끝낸 다음 2)를 한다.

**1) 미결 질문** — `05-DEV-HANDOFF.md` §7에 답이 없는 `- [ ]` 항목이 있을 때만 한다. 화면정의서가 없거나 그런 항목이 없으면
아무것도 묻거나 적지 않고 바로 2)로 간다.

항목을 빠짐없이 보여 주고 권장안을 붙여 묻는다. AskUserQuestion 한 번에 다 들어가지 않으면 나눠 묻는다. 받은 답은 그 줄에 적는다.

- 정했으면 `- [x] {질문} → {결정}`
- 사용자가 미루면 `- [ ] {질문} → 보류, 지금은 {임시로 정한 값}`. 답을 받은 것으로 보고 다시 묻지 않는다

**2) 승인** — 기능명, PRD 경로, 생성/수정 파일 목록, 팀 할당, (Frontend 활성 시) 디자인 결정, (있으면) §7에 적힌 결정과
보류·임시값을 요약한 뒤 AskUserQuestion으로 묻는다: **진행(권장)** / **상세 검토** / **수정 필요** / **취소**.
화면정의서가 있으면 이번에 1)을 건너뛰었어도 §7을 읽는다. `--restart`나 중단 뒤 재실행이면 앞선 실행에서 적은 결정과 임시값이 남아 있고, 그 값도 계획에 반영한다.

"상세 검토"를 고르면 `prd-reviewer`를 호출해 파일별 예상 구현·의존성·질문·리스크를 받고, 질문에 대한 답변으로 계획을 보완한 뒤 2)를 다시 한다.

**`issue_tracker = linear` 일 때 추가 확인** (승인과 함께 묻는다):

| 질문 | 선택 | 다음 |
|------|------|------|
| "이번 작업을 Linear 이슈로 관리할까요?" | 예 (권장) | Step 7 → Issue-driven 순차 BUILD |
| | 아니요, 원큐로 진행 | `issue_tracker = none` 전환 → Team/Sequential BUILD |
| "어느 팀에 이슈를 만들까요?" (팀 여러 개일 때만) | `list_teams` 결과로 동적 생성 | — |

### Step 7: 이슈 등록 (Step 6 승인 시에만)

여기서 **처음으로** Linear에 쓰기를 한다.

```
0. Project 결정 — Step 0.5의 list_projects 결과 사용
   기능/레포명과 일치하는 기존 프로젝트 재사용 → 없으면 save_project(name, addTeams=[팀])
   → 워크스페이스가 Project를 안 쓰면 생략하고 Epic만으로 진행
1. save_issue(team, project?, title=<기능명>, description=<PRD 요약 + PRD 경로>) → epic_id
2. for FR in topological_order(FRs):
     save_issue(team, project?, title="FR-XXX <설명>", description=<Step 5.7 템플릿>,
                parentId=epic_id, priority=<매핑>) → fr_issue_id[FR]
3. for FR with deps:
     save_issue(id=fr_issue_id[FR], blockedBy=[fr_issue_id[dep] …])
```

> Linear엔 Jira식 "Epic" 타입이 없다 — **Epic = 부모 이슈**로 표현하고, Project는 그 Epic을 담는 선택적 상위 컨테이너다.

> **Linear 특성**: ① description 마크다운은 Linear가 일부 문자(`~`, `[`, `]`)를 자동 이스케이프하므로 본문은 단순하게 쓴다. ② 하드삭제 API가 없어 롤백·정리는 상태 `Canceled`로 처리한다.

**멱등성(재실행 안전)**: 생성된 이슈 ID를 PLAN 파일 `## Issue Tracker` 섹션(Provider/Team/Project/Epic + `FR | Issue | Depends on | State` 표)에 즉시 기록하고, 재실행 시 이 매핑으로 reconcile 한다.

| 재실행 시 상황 | 동작 |
|---|---|
| 매핑된 이슈가 Linear에 존재 | 새로 만들지 않고 제목/본문/의존성만 업데이트 |
| PRD에 새 FR 추가됨 | 그 FR만 하위 이슈 신규 생성 후 매핑에 추가 |
| PRD에서 FR 사라짐 | 기존 이슈를 자동 삭제하지 않음 (정리는 사용자가 Cancel) |
| 매핑된 이슈가 Canceled/삭제됨 | 사용자에게 알리고 재생성 여부 확인 |

등록 완료 후 Epic + 하위 이슈 트리(식별자·FR·의존 관계)를 요약한다. 등록에 실패하면 원큐 플로우로 진행한다.

---

## BUILD Phase

### Issue-driven 순차 BUILD (`issue_tracker = linear` + Step 7 완료 시)

의존성 위상 순서대로 이슈를 **하나씩** 처리한다:

```
for issue in topological_order(sub_issues):   # blockedBy 가 모두 완료된 이슈부터
  1. save_issue(id=issue, state=started_state)      # Step 0.5의 type=started
  2. 해당 FR의 구현 범위(파일) 작성 — Step 5의 FR↔파일 매핑이 범위
     직접 구현한다. 혼자 하기에 큰 이슈만 팀 에이전트 1개에 맡긴다
  3. 검증: typecheck / test / build (해당 시)
  4. 커밋 — 이 이슈 변경분만. 메시지에 Linear 식별자 포함(예: "feat: 로그인 API (WIG-101)")
     → Linear가 커밋/PR을 이슈에 자동 연결. 브랜치는 이슈의 gitBranchName 사용 시 연결이 확실
  5. save_issue(id=issue, state=done_state)         # Step 0.5의 type=completed
  6. PLAN 파일 Issue Tracker 표 State 갱신 + Execution Log 기록
```

**왜 순차인가**: 선행 이슈가 Done이 된 뒤 다음을 시작해야 의존성이 지켜진다. 독립 이슈끼리도 기본은 순차 — 이력 추적을 단순하게 유지한다.

**한 이슈 실패 시**: 그 이슈는 시작 상태로 유지 + Execution Log에 오류 기록. 그 이슈에 의존하는 후속은 보류하고, 독립 이슈를 계속 진행할지 사용자에게 확인한다.

**커밋/PR**: 이슈마다 커밋하되 PR은 만들지 않는다. 품질 게이트가 필요하면 마지막에 `/auto-commit` 1회로 Epic 전체 PR을 만든다 (PR 폭주 방지).

### Team BUILD (병렬 모드)

`team-build-coordinator`를 호출해 Step 5.5의 팀 할당대로 실행한다.

1. 공유 스키마·타입·API 시그니처를 먼저 코드로 고정한다.
2. 팀을 동시에 띄운다. 팀마다 고칠 파일이 겹치지 않는다.
3. 통합한 뒤 전체 검증을 한 번 돌린다.

`--sequential`이면 Backend → Frontend → AI → Ops 순으로, `--full-stack`(deprecated)이면 알림 후 모든 팀을 활성화한다.

### 순차 BUILD

PLAN 파일이 있으면 Phase 단위로 실행하고, 각 task 시작·완료마다 **원장을 갱신한다**(`[ ]`→`[x]`, Progress 표, Execution Log). PLAN이 없으면 Database/Schema → Backend → Frontend → Tests 순으로 진행한다. 진행률은 현재 Phase + task 상태로 간결히 표시한다.

### 검증 범위

- task마다 바꾼 부분의 검사만 한 번 돌린다. 전체 검사는 끝에 한 번 돌린다.
- 통과한 검사를 다시 돌리지 않는다. 벤치마크나 이전 버전과의 비교는 요청받았을 때만 한다.
- 마이그레이션처럼 되돌리기 어려운 변경과 재현이 잘 안 되는 버그는 필요한 만큼 확인한다.

### Step 4.5: 별도 검증 (조건부)

아래 가운데 하나에 해당할 때만 새 서브에이전트 하나를 띄운다. 해당하지 않으면 검증 명령의 결과로 끝낸다.

- 실행할 수 있는 검증이 없거나(`verify_detected: false`), 테스트가 핵심 FR을 다루지 않는다
- 인증·결제·개인정보·데이터 마이그레이션을 바꿨다
- 눈으로 봐야 하는 새 화면이다

넘기는 것은 PRD 요구사항과 변경 파일 목록뿐이다. 구현 과정은 넘기지 않는다. FR별 충족 여부와 근거(파일:라인)를 받아
미충족을 고친다. 한 번만 한다. 다시 띄우지 않는다. 검증자가 실패하면 그 사실을 보고하고 진행한다.

### 완료 및 `/auto-commit` 트리거

사용자가 커밋까지 요청했으면 `/auto-commit`을 이어서 실행한다. 아니면 `/auto-commit`을 안내하고 끝낸다.

`05-DEV-HANDOFF.md` §7에 보류가 남아 있으면 질문과 구현에 쓴 임시값을 완료 보고에 적는다.

PLAN 파일 Progress를 `completed`로 바꾸고 Execution Log에 트리거·Quality Gate·Commit 결과를 기록한다. `/auto-commit`에는 생성/수정 파일 목록, 구현된 기능, 검증 결과, 실행 모드를 넘긴다.

---

## Error Recovery

진행 상태는 PLAN 원장에만 있다. `/implement {feature}`나 `--resume`은 남은 `[ ]`부터 이어 가고, `--restart`는 처음부터 다시 한다.
원장과 실제 파일이 다르면 파일을 기준으로 원장을 고친다.

- 고칠 수 있는 오류는 고치고 계속한다. 같은 방법으로 두 번 실패하면 원인을 다시 찾는다. 풀 수 없으면 무엇이 막혔는지 알린다.
- 되돌려야 하면 문제가 된 변경만 되돌린다. 더 넓게 되돌리는 것은 사용자에게 확인받는다.
- 이슈 트래커 연동이 실패해도 구현은 계속한다. 만들어진 이슈는 PLAN `## Issue Tracker`에 남아 있어 다시 실행해도 중복되지 않는다.

---

## Rules

1. **설계-구현 분리** — Step 6 확인 없이 구현하지 않는다. triage와 무관하게 항상.
2. **요청한 것만 한다** — 하는 김에 고치고 싶은 다른 문제는 건드리지 않고 끝에 목록으로 알린다.
3. **BUILD 중에는 원장이 빌 때까지 멈추지 않는다** — Phase 하나를 끝내고 요약과 "다음은 X를 하겠습니다"만 남긴 채 턴을 끝내지 않는다. 진행 보고는 다음 도구 호출과 같은 메시지에 넣고 계속한다. 멈춰도 되는 곳은 Step 6 확인, 사용자만 풀 수 있는 blocker, 위험하거나 되돌리기 어려운 작업의 확인뿐이다.
