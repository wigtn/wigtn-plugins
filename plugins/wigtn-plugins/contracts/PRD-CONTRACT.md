# PRD 계약 — 단일 정본

> 이 파일이 "우리 PRD가 담아야 하는 것"의 **유일한 정본**이다.
> `/prd`(생성)와 `prd-reviewer`(검증)는 둘 다 이 파일을 읽고, 내용을 재진술하지 않는다.
> 재진술이 생기면 `.github/scripts/check_contracts.py`의 `check_prd_contract`가 CI에서 잡는다.
>
> **왜 계약만 남기는가**: 측정 결과 모델은 여기 적힌 항목들을 *요구받지 않으면 쓰지 않는다*
> (State Matrix·User Flow·수용기준·인가명세 = 하네스 없이 0/3). 반대로 "어떻게 찾아라"류
> 지시는 이미 포화라 이득이 없다. 그래서 이 파일에는 **무엇을 내놓아야 하는가만** 적는다.
>
> **왜 이 순서인가**: 문서는 기획자·경영진·엔지니어가 함께 읽는다. 왜 하는지(Overview, Goals),
> 누가 어떻게 쓰는지(User Scenarios), 무엇으로 성공을 판단하는지(Metrics / KPIs)가 앞에 오고,
> 무엇을 만들지(Features & Requirements)와 어떻게 만들지(Technical Requirements)가 뒤따른다.
> 앞의 네 절만 읽어도 이 일을 할지 말지 판단할 수 있어야 한다.

## 헤더

제목 바로 아래에 인용 블록으로 적는다. `prd-reviewer`와 `/implement`가 읽는다.

```
> **Type**: product-feature | internal-backend | refactor
> **Language**: ko | en
> **Status**: 작성일(YYYY-MM-DD) · 작성자
```

절 제목은 언어와 상관없이 아래 영문 그대로 쓴다. 본문은 `Language`에 적은 언어로 쓴다.
회사마다 Confluence나 사내 문서 도구에서 절 제목으로 검색하고 링크하기 때문에 제목이 흔들리면 안 된다.

## 문서 유형 (섹션 활성 규칙)

헤더에 `> **Type**:` 로 명시한다. `prd-reviewer`의 조건부 Critical 판정 입력이다.

| Type | §3.1~3.2 (Persona·Scenario) | §6.0~6.4 (Scale/SLA) | §6.9 Pages·§6.9.1·§6.10 |
|---|---|---|---|
| `product-feature` | 필수 | 필수 | 필수 |
| `internal-backend` | 호출하는 시스템이나 운영자 기준으로 | 필수 | `N/A` 한 줄 |
| `refactor` | `N/A` 한 줄 | `N/A` 한 줄 | `N/A` 한 줄 |

모호하면 `product-feature`로 넓게 잡는다 — 섹션 누락이 과잉보다 위험하다.

## 골격

모든 섹션을 채운다. 해당 없으면 `N/A` 한 줄로 마감하되 **왜 N/A인지** 밝힌다.

PRD에서는 `1.`~`9.`를 `##`로, 번호가 둘 이상 붙은 절(`1.1`, `6.0`, `6.9`, `6.9.1`, `6.10`)을 모두 `###`로 쓴다.
아래 골격에서 글머리표나 `####`로 적힌 것은 이 문서의 모양일 뿐이다.

### 1. Overview
- **1.1 Background** — 지금 무엇이 문제인가, 왜 지금 하는가. Why를 쓴다. 근거가 되는 수치나 관찰을 하나 이상 넣는다
  (예: "장바구니에 담은 뒤 결제 없이 떠나는 비율이 50%를 넘는다"). 수치가 없으면 없다고 쓰고 무엇을 보고 판단했는지 적는다.
- **1.2 What We Will Do** — 이번에 하려는 일을 두세 문장으로.
- **1.3 Scope** — 포함/제외 경계

### 2. Goals
- **2.1 Business Goals** — 회사 지표와 이어지는 목표. 수치와 기한을 넣는다.
- **2.2 User Goals** — 사용자가 얻는 것. 사용자의 말로 쓴다(예: "1분 안에 원하는 상품을 찾는다").
- **2.3 Non-Goals** — 이번 범위에서 명시적으로 뺀 것. 왜 뺐는지 한 줄씩.

목표는 2.1과 2.2를 합쳐 **2~3개**로 줄인다. 목표끼리 충돌하면(전환율을 올리려다 고객 경험을 해치는 경우 등) 어느 쪽이 우선인지 적는다.

### 3. User Scenarios
- **3.1 Persona** — 누가 쓰는가. 나이·직업보다 **상황과 습관**을 쓴다(언제, 어떤 기기로, 무엇을 하다가).
- **3.2 Scenario** — 지금은 어떻게 하는지와 바뀐 뒤 어떻게 하는지를 흐름으로. **예외 상황**(실패, 만료, 무효)을 따로 나열한다.
- **3.3 User Roles** — Role Key를 **영문 소문자 단일 단어**(snake_case 허용)로 단일 선언. 이후 페이지 권한·API 인가·`/screen-spec` Audience가 이 키를 그대로 인용한다.

  | Role Key | 한국어 명칭 | 권한 범위 |
  |---|---|---|

- **3.4 Acceptance Criteria** — Gherkin(`Given/When/Then`). 정상 경로뿐 아니라 **실패·만료·권한부족 시나리오도** 포함. 3.2의 예외 상황이 여기서 시나리오로 다시 나와야 한다.

### 4. Metrics / KPIs

| Metric | Baseline | Target | Measurement | 미달 시 먼저 볼 것 |
|---|---|---|---|---|

- `Baseline`은 지금 값, `Target`은 기한이 붙은 목표 값이다(예: 전환율 45% → 출시 후 3개월 안에 55%).
- `Baseline`을 모르면 "측정 안 됨"이라 쓰고 `Measurement`에 어떻게 잴지 적는다. 지어내지 않는다.
- §2의 목표마다 지표가 하나 이상 있어야 한다.

### 5. Features & Requirements

| ID | Requirement | Priority | Dependencies |
|---|---|---|---|
| FR-001 | | Must / Should / Could | |

- `Must`: 없으면 핵심 가치를 전달하지 못한다. `Should`: 핵심 흐름을 매끄럽게 한다. `Could`: 여유가 있을 때 더한다.
  하지 않기로 한 것은 표에 넣지 않고 §2.3 Non-Goals에 적는다.
- FR 간 **모순이 없어야** 한다(예: "비로그인 열람 허용"과 "모든 조회 인증 필수"는 공존 불가).

### 6. Technical Requirements
- **6.0 Scale Grade** — `Hobby | Startup | Growth | Enterprise` 중 하나 + 근거 한 줄.
  경계: DAU 1,000 미만 Hobby / 1,000~10,000 Startup / 10,000~100,000 Growth / 100,000 이상 Enterprise.
- **6.1 Performance** — **정량 목표**(p95 ms, req/s, 동시성). "빠르게" 같은 정성 표현 금지.
- **6.2 Availability** — 가용성 목표·장애 시 동작
- **6.3 Data** — 보관 기간·개인정보·삭제 정책
- **6.4 Recovery** — RTO/RPO, 장애 시 되돌리는 절차 (해당 시)
- **6.5 Security** — 인증 방식, **인가 규칙(어느 역할이 어느 리소스에)**, 전송·저장 보호, 입력 검증
- **6.6 API Specification** — 엔드포인트별 Request / Response / Error / **인가 주체**
- **6.7 Database Schema**
- **6.8 Architecture & External Dependencies** — 구성과, 우리가 통제하지 못하는 것(외부 API, 결제 대행사, 다른 팀의 시스템).
  외부 의존성마다 **확인한 것과 아직 확인하지 못한 것**을 가른다(응답 시간, 호출 한도, 지원 여부).
  브라우저·기기 호환 범위도 여기 적는다.

#### 6.9 Pages

| Route | Audience | Auth | Linked FRs | Has FE Components | Primary State | Responsive |
|---|---|---|---|---|---|---|

- `Audience`는 §3.3의 Role Key를 그대로 쓴다
- **`Has FE Components: Yes` 행이 1개 이상이면 §6.9.1·§6.10은 필수**이고, `/screen-spec`을 권장한다
- 전부 `No`이거나 백엔드 전용이면 `N/A`

#### 6.9.1 Page State Matrix

**조건**: §6.9에 `Has FE Components: Yes`가 1개 이상일 때 필수.

| Route | loading | empty | error | success | no-permission | 비고 |
|---|---|---|---|---|---|---|

상태 정의 — `loading`: fetch 중 / `empty`: 정상 응답 0건 / `error`: 4xx·5xx 또는 검증 실패 / `success`: 결과 ≥1건 / `no-permission`: 인증됐으나 권한 부족. 역할이 토큰이 있고 없음으로만 갈리는 제품에서는 인증되지 않은 접근(401)을 이 칸에 적는다.

#### 6.10 User Flow

**조건**: §6.9에 `Has FE Components: Yes`가 1개 이상일 때 필수.

```mermaid
flowchart TD
```
페이지 간 이동과 **분기 조건**을 노드로. §3.4 시나리오가 경로로 드러나야 한다.

### 7. Timeline
- **7.1 Target Date** — 맞춰야 하는 날짜와 그 이유(프로모션, 계약, 경영진과 정한 날짜). 정해진 날짜가 없으면 없다고 쓴다.
- **7.2 Implementation Phases** — Phase별 태스크와 **Deliverable**. FR 의존성 순서를 지킨다(`Must` FR이 뒤 Phase에 배치되지 않도록).
- **7.3 Risks** — 일정을 밀 수 있는 것과 그때 무엇을 조정할지(§6.8의 미확인 항목이 여기로 이어진다).

### 8. Q&A

읽는 사람이 물을 질문과 답을 미리 적는다. 팀원과 의사결정권자의 질문을 가른다.

| Question | Answer | Owner |
|---|---|---|

아직 답이 없는 질문은 `Answer`에 "미정"이라 쓰고 `Owner`에 누가 언제까지 정하는지 적는다. 답을 지어내지 않는다.

### 9. References

근거로 삼은 자료의 링크나 경로. 사용자 인터뷰, 로그·대시보드, 시장 조사, 경쟁 제품, 관련 PRD, 코드 경로.
§1.1과 §4의 수치가 어디서 왔는지 여기서 찾을 수 있어야 한다. 없으면 `N/A`와 이유.

---

## 검증 계약 (`prd-reviewer`가 Critical로 취급하는 것)

아래는 **누락 시 Critical**이다. 조건부 항목은 조건이 성립할 때만 발화한다.

| ID | 항목 | 조건 |
|---|---|---|
| C-1 | §3.3 User Roles 선언 | 항상 |
| C-2 | §3.4 수용 기준(Gherkin) | 항상 |
| C-3 | §5 FR 테이블 + FR 간 무모순 | 항상 |
| C-4 | §6.1 정량 NFR | `refactor` 제외 |
| C-5 | §6.5 인가 규칙 명시 | 항상 |
| C-6 | §6.9 Pages 테이블 | `refactor` 제외 |
| C-7 | §6.9.1 Page State Matrix | `Has FE Components: Yes` ≥1 |
| C-8 | §6.10 User Flow (Mermaid) | `Has FE Components: Yes` ≥1 |
| C-9 | §2.3 Non-Goals | 항상 |
| C-10 | §7.2 Implementation Phases | 항상 |

여기서 "누락"은 그 절이나 표가 없거나 비어 있다는 뜻이다. 절은 있는데 골격이 요구한 내용을 다 채우지 못한 경우
(예: §3.2의 예외 상황 가운데 §3.4 시나리오로 나오지 않은 것이 있다, §3.4 시나리오가 §6.10 경로에 없다)는 Major다.
FR끼리가 아닌 절 사이의 모순(수용 기준과 §6.5, §6.4와 §6.7 등)도 Major다.

> 이 10항목은 `.github/evals/score_prd.py`의 채점 항목과 1:1 대응한다.
> 계약을 고치면 채점기도 같이 고쳐야 하며, 불일치는 CI가 잡는다.

아래는 **누락 시 Major**다. 다음 단계로 가는 것을 막지는 않지만 리뷰가 지적한다.

| ID | 항목 |
|---|---|
| M-1 | §4 지표에 `Target` 수치와 기한이 없다 |
| M-2 | §2의 목표 가운데 §4 지표가 하나도 이어지지 않은 것이 있다 |
| M-3 | §6.8 외부 의존성에 확인하지 못한 항목이 있는데 §7.3 Risks에 없다 |
| M-4 | §8 Q&A가 비어 있다 |
