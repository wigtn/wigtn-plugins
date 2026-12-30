---
argument-hint: "<PR번호 또는 URL>"
description: GitHub PR을 터미널에서 리뷰합니다. PR diff에서 findings를 찾아 근거와 함께 보고하고, 확인받은 뒤 리뷰 코멘트를 남깁니다. PR 번호나 URL이 있는 리뷰 요청에 씁니다. Trigger on "/review-pr", "PR 리뷰해줘", "PR 봐줘", "review this PR".
---

# Review PR

GitHub Pull Request를 터미널에서 리뷰하고 피드백을 남깁니다.

## Usage

```bash
/review-pr 123                        # PR #123 리뷰
/review-pr 123 --level 3              # 심층 리뷰 (Level 3)
/review-pr 123 --level 4              # 아키텍처 리뷰 (Level 4)
/review-pr 123 --approve              # 리뷰 후 자동 승인 (findings PASS 시)
/review-pr 123 --comment-only         # GitHub에 코멘트만, 승인/거절 안함
/review-pr https://github.com/org/repo/pull/123  # URL로도 가능
```

## Parameters

- `$ARGUMENTS`: PR 번호 또는 GitHub PR URL (필수)
- `--level <1-4>`: 리뷰 깊이 (기본: 2)
- `--approve`: findings 롤업 PASS(critical 0, major 0) 시 자동 Approve
- `--comment-only`: GitHub에 코멘트만 남기고 승인/거절 판단 안함
- `--no-comment`: GitHub에 코멘트 남기지 않음 (로컬 결과만)
- `--files <glob>`: 특정 파일만 리뷰 (예: `"src/**/*.ts"`)

## Protocol

### Step 1: PR 정보 수집

PR 정보 수집은 스크립트가 한 번에 처리한다. **개별 `gh` 명령을 따로 실행하지 말 것.**

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/pr-context.sh" $PR_NUMBER
```

반환 JSON에 메타데이터(`state`·`title`·`body`·`author`·`files`·`stats`), 전체 `diff`, 기존 코멘트·리뷰가 모두 들어 있다. `diff_truncated`가 true일 때만 추가로 조회한다.

**JSON에 `error` 필드가 있으면 리뷰를 진행하지 말고 중단한 뒤 사용자에게 알린다.** PR 번호·인증·레포 중 하나가 잘못된 것이라, 빈 diff로 리뷰를 만들면 없는 코드를 리뷰하게 된다.

**PR 상태 확인:**
- `state: MERGED` → "이미 머지된 PR입니다. 리뷰를 계속할까요?" (AskUserQuestion)
- `state: CLOSED` → "닫힌 PR입니다. 리뷰를 계속할까요?" (AskUserQuestion)
- `state: OPEN` → 정상 진행

제목, 작성자, 브랜치, 파일 수와 증감, 상태를 한두 줄로 보여준다.

### Step 2: 변경사항 분석

`code-reviewer` 에이전트 하나에 PR 메타데이터, diff, 기존 리뷰를 넘긴다. severity와 finding 형식은 그 에이전트가 정한다.
PR이라서 더 볼 것도 함께 넘긴다: 설명과 실제 변경의 일치, 불필요한 파일, 이미 달린 리뷰와 겹치는 지적 제외.

| Level | 범위 |
|-------|------|
| 1 (Quick) | diff만 |
| 2 (Standard, 기본) | diff + 변경 파일 전체 + 관련 테스트 |
| 3 (Deep) | `${CLAUDE_PLUGIN_ROOT}/skills/code-review-levels/deep-review.md`를 읽고 따르게 한다 |
| 4 (Architecture) | `${CLAUDE_PLUGIN_ROOT}/skills/code-review-levels/architecture-review.md`를 읽고 따르게 한다 |

서로 독립적인 모듈 여럿이 크게 바뀐 PR만 모듈별로 나눠 실행하고 findings를 합친다.

### Step 3: 리뷰 결과 출력

판정(critical/major/minor 건수와 추천 판단)을 먼저, 이어서 findings를 심각한 순서로 모두 보여준다.
각 finding은 `파일:라인`, 문제, 영향, 고치는 법, confidence를 담는다.

| 롤업 | 추천 |
|---|---|
| critical ≥1 또는 major ≥3 | Request Changes |
| critical 0, major 1~2 | Comment |
| critical 0, major 0 | Approve |

### Step 4: GitHub 리뷰 제출 (선택)

> **조건**: `--no-comment` 옵션이 없을 때만 실행

**AskUserQuestion 호출:**

```yaml
question: "리뷰 결과를 GitHub PR에 남길까요?"
header: "Review Submit"
options:
  - label: "Approve + 코멘트"
    description: "승인하고 리뷰 코멘트를 남깁니다 (findings PASS 시)"
  - label: "Request Changes + 코멘트"
    description: "변경 요청과 함께 리뷰 코멘트를 남깁니다"
  - label: "코멘트만"
    description: "승인/거절 없이 코멘트만 남깁니다"
  - label: "남기지 않음"
    description: "로컬 결과만 확인하고 종료합니다"
```

**`--approve` 플래그 사용 시:**
- **PASS** (critical 0, major 0): 사용자 확인 없이 자동 Approve + 코멘트
- **WARN/FAIL** (major ≥1 또는 critical ≥1): AskUserQuestion으로 확인 (자동 승인 불가)

**GitHub 리뷰 제출:**

```bash
# Approve with comment
gh pr review $PR_NUMBER --approve --body "$(cat <<'EOF'
## Code Review (by Claude)

**critical 0 · major 0 · minor 1**

### Summary
두세 문장

### Findings
#### Minor
- `src/types/auth.ts:12` — `any` 타입 사용 → 구체적인 타입 정의 권장

---
🤖 Reviewed by Claude Code (`/review-pr`)
EOF
)"

# Request changes with comment
gh pr review $PR_NUMBER --request-changes --body "..."

# Comment only (no approve/reject)
gh pr review $PR_NUMBER --comment --body "..."
```

**파일별 인라인 코멘트 (Critical/Major 이슈):**

```bash
# Critical/Major 이슈에 대해 인라인 코멘트
gh api repos/{owner}/{repo}/pulls/$PR_NUMBER/comments \
  --method POST \
  -f body="⚠️ **Major**: 에러 응답에 내부 스택 트레이스가 노출됩니다. try-catch에서 generic error message를 반환하세요." \
  -f path="src/api/auth.ts" \
  -F line=45 \
  -f side="RIGHT" \
  -f commit_id="$(gh pr view $PR_NUMBER --json headRefOid -q .headRefOid)"
```

### Step 5: 결과 요약

판정, 남긴 리뷰 종류, 인라인 코멘트 수, PR 링크를 두세 줄로 알린다.

## Rules

1. GitHub에 제출하기 전에 AskUserQuestion으로 확인한다. `--approve`를 주었고 critical 0, major 0일 때만 확인 없이 승인한다.
2. 보안 critical이 있으면 다른 결과와 무관하게 Request Changes를 추천한다.
3. critical·major는 인라인으로, minor는 본문에 남긴다. 건수를 적고 점수는 적지 않는다.
