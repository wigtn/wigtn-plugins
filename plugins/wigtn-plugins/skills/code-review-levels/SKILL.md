---
name: code-review-levels
description: Deep review (Level 3) and architecture review (Level 4) guides that the code-reviewer agent reads. Use when the user asks for a deep or architecture-level code review.
allowed-tools: Read, Grep, Glob, Bash
---

# 심층 리뷰

`code-reviewer` 에이전트의 기준과 출력 형식을 그대로 쓰고, 필요한 문서 하나만 더 읽는다.

- [deep-review.md](deep-review.md): 호출 체인, 경계 입력, 동시성, 부분 실패, 보안
- [architecture-review.md](architecture-review.md): 의존 방향, 경계, 데이터 소유권, 규모, 운영
