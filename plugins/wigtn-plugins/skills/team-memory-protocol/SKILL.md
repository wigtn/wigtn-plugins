---
name: team-memory-protocol
description: 병렬 팀 빌드에서 팀끼리 공유하는 파일의 형식과 쓰기 권한. team-build-coordinator가 읽는다.
allowed-tools: Read, Write, Edit, Glob
---

# 팀 공유 메모리

팀 서브에이전트는 서로의 대화를 볼 수 없고 작업 추적 도구도 없다. 공유는 파일로만 한다.

| 파일 | 담는 것 | 쓰는 쪽 |
|---|---|---|
| 코드 (공유 타입, 스키마) | 계약의 정본 | 계약을 정한 팀 |
| `docs/shared/SHARED_CONTEXT_{feature}.md` | 코드에 없는 합의 | coordinator, BACKEND |
| `docs/todo_plan/PLAN_{feature}.md` | 진행 상태 | coordinator |
| 프로젝트 메모리 (`MEMORY.md`) | 다음 세션에도 쓸 결정과 함정 | coordinator, 검증 통과 후 |

나머지 팀은 읽기만 하고, 바꿀 것이 있으면 결과 보고에 적는다.

## SHARED_CONTEXT 형식

```markdown
# SHARED_CONTEXT: {feature}

## 본보기 파일
| 무엇 | 파일 |
|------|------|
| API 핸들러 | src/api/users/route.ts |

## API Contract
| Method | Path | Request Type | Response Type | Owner |
|--------|------|-------------|--------------|-------|

## Shared Types
src/types/shared.ts

## Environment Variables
| Variable | Required By | Description |
|----------|------------|-------------|

## Integration Points
| From | To | Description |
|------|-----|-------------|
```

기존 패턴은 글로 옮겨 적지 않는다. 본보기 파일을 가리킨다.

## PLAN 원장

```markdown
- [ ] [BE-001] prisma/schema.prisma — User 모델 (FR-001)
- [ ] [FE-001] src/components/LoginForm.tsx — 로그인 폼 (FR-001) <!-- blocked-by: BE-001 -->
```

접두사는 `BE`, `FE`, `MO`, `AI`, `OP`다.

## 프로젝트 메모리

빌드를 시작할 때 이번 기능과 관련된 항목을 읽고 팀 프롬프트에 넣는다. 검증을 통과한 뒤에는 코드와 git 기록에서
알 수 없는 것만 더한다: 정한 이유, 다시 빠지기 쉬운 함정. 진행률, 로그, 이미 있는 내용은 적지 않는다.
틀린 것으로 드러난 항목은 고치거나 지운다.
