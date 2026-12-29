---
description: Analyze changes, run quality gate, and auto-commit with PR-based workflow. Trigger on "/auto-commit", "자동 커밋", "커밋해줘", "변경사항 커밋", "PR 올려줘", "PR 만들어줘", or when the user asks to commit finished work.
---

# Auto Commit

작업 완료 후 변경사항을 분석하고, 품질 검사를 거쳐 피처 브랜치에 커밋하고 PR을 생성합니다.

## Pipeline Position

| 이전 단계 | 현재 | 다음 단계 |
|----------|------|----------|
| `/implement` - 구현 완료 | `/auto-commit` - 품질 검사 & PR | `/review-pr` - 동료 리뷰 |

## Usage

```bash
/auto-commit                      # 품질 검사 + 브랜치 생성 + PR (기본)
/auto-commit --direct             # main에 직접 커밋 (이전 방식)
/auto-commit --no-push            # 커밋만, 푸시/PR 안함
/auto-commit --no-review          # 품질 검사 스킵 (권장하지 않음)
/auto-commit --message "메시지"   # 수동 메시지 지정
/auto-commit --branch "이름"      # 브랜치명 직접 지정
/auto-commit --no-parallel-review # 순차 리뷰 강제 (병렬 비활성화)
/auto-commit --draft              # Draft PR로 생성
```

## Parameters

- `--direct`: main/현재 브랜치에 직접 커밋 (PR 생성 안함, 이전 방식)
- `--no-push`: 커밋만 하고 푸시하지 않음
- `--no-review`: 품질 검사 스킵 (긴급 핫픽스용)
- `--message`: 커밋 메시지 직접 지정
- `--branch`: 피처 브랜치명 직접 지정 (기본: 자동 생성)
- `--no-parallel-review`: 병렬 리뷰 비활성화, 순차 리뷰 강제
- `--parallel-review`: 병렬 리뷰 강제 활성 (자동 조건 미충족 시에도)
- `--draft`: Draft PR로 생성 (리뷰 준비 전)

## Branch Strategy

브랜치는 작업 단위(feature/fix)당 하나만 만든다.

| 상황 | 동작 |
|------|------|
| `--branch`를 줌 | 그 이름을 쓴다 (stale이면 새로 분기) |
| 피처 브랜치 + open PR | 그대로 쓴다. 푸시하면 PR이 갱신된다 |
| 피처 브랜치 + PR 없음 | 그대로 쓰고 새 PR을 만든다 |
| 피처 브랜치 + merged/closed PR | stale. 아래 절차로 새 브랜치에 옮긴다 |
| main + 같은 feature의 open PR 브랜치 있음 | 그 브랜치로 checkout |
| main + 재사용할 브랜치 없음 | 새 브랜치. PRD/PLAN의 feature 이름, 없으면 변경 요약에서 이름을 만든다 |
| main + 서로 다른 작업이 섞임 | 하나로 묶을지 나눌지 AskUserQuestion으로 묻는다 |

이름은 `<커밋 타입>/<영문 소문자-하이픈>` 30자 이내다. 예: `feat/user-auth`, `fix/login-error`.

### Stale 브랜치 옮기기

닫히거나 머지된 PR의 브랜치에 푸시해도 PR은 다시 열리지 않는다. 그래서 묻지 않고 옮기고, 결과 보고에 옮긴 사실을 적는다.

```bash
default_branch=$(git symbolic-ref refs/remotes/origin/HEAD | sed 's@^refs/remotes/origin/@@')
new_branch="${current_branch%-followup}-followup"
while git show-ref --verify --quiet "refs/heads/$new_branch"; do new_branch="${new_branch}-$(date +%s | tail -c 4)"; done
before=$(git rev-parse -q --verify refs/stash)
git stash push -u -m "auto-commit-stale-carryover"
git checkout -b "$new_branch" "origin/$default_branch"
[ "$(git rev-parse -q --verify refs/stash)" = "$before" ] || git stash pop   # 이번에 넣은 것만 꺼낸다
```

- stash pop이 충돌하면 멈추고 사용자에게 알린다. stash는 남아 있다.
- stale 브랜치에 squash-merge에 들어가지 않은 커밋이 있으면 `git cherry-pick`으로 옮긴다.

## Protocol

### Step 1: 상태 확인 및 브랜치 판단

상태 조회는 스크립트가 한 번에 처리한다. **개별 `git`/`gh` 명령을 따로 실행하지 말 것.**

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/repo-state.sh"
```

반환 JSON 필드:

| 필드 | 쓰임 |
|---|---|
| `branch` · `on_main` | 브랜치 판단 |
| `staged_stat` · `unstaged_stat` | 변경 규모 |
| `file_count` | 전체 변경 파일 수 (staged + unstaged + untracked) |
| `changed_files` · `files_truncated` | 변경 파일 목록. 50개를 넘으면 잘리고 `files_truncated`가 true |
| `staged_files` · `unstaged_files` · `untracked_files` | 스테이징 상태별 분류 |
| `remotes` | remote 여러 개인지 |
| `head_pr` | 현재 브랜치의 PR (Stale 검사) |
| `stale_branch` | **머지/닫힌 PR이면 `true`** — 새 브랜치 분기 필요 |
| `open_prs` | 다른 브랜치 재사용 판단용 |
| `plan_files` | PRD/PLAN 경로 (feature name 추출) |

`git fetch origin`은 스크립트가 이미 실행한다. 파일 내용이 더 필요하면 그때 Read 한다.

위 Branch Strategy 표로 브랜치를 정한다. `--direct`면 건너뛴다. remote가 여러 개면 어디에 푸시할지 확인받는다(추적 중인 remote가 기본값).

### Step 2: 품질 검사 (Quality Gate)

`code-reviewer` 에이전트 하나로 리뷰한다. severity 정의는 그 에이전트를 따른다. 서로 독립적인 모듈 여럿이
크게 바뀌었을 때만 모듈별로 나눠 병렬로 실행하고 findings를 합친다. `--no-parallel-review`와
`--parallel-review`로 강제할 수 있다. 재평가에서는 고친 부분만 다시 본다.

| 롤업 조건 | 상태 | 액션 |
|----------|------|------|
| critical ≥1 (high/med conf) | **FAIL** | ❌ 커밋 중단, 수동 수정 안내 |
| critical 0 AND (major ≥1 OR minor ≥5) | **WARN** | ⚠️ Step 3 |
| critical 0 AND major 0 AND minor <5 | **PASS** | ✅ Step 4로 진행 (바로 커밋) |

- **Security 차단 규칙**: Security Critical은 critical의 부분집합 → 항상 FAIL. zero-tolerance 유지.
- **confidence 반영**: confidence low인 critical은 major로 강등하되 "사람 확인 필요" 플래그를 붙인다(오탐이 무조건 차단으로 이어지지 않도록).
- 판정에는 그 판정을 만든 findings(파일·라인·이유)를 함께 보여준다. 합산 점수는 쓰지 않는다.

### Step 3: 자동 개선 (WARN일 때만)

- 포맷·lint 문제면 프로젝트의 자동 수정 명령을 직접 실행하고 롤업을 다시 계산한다. PASS면 진행한다. 포맷 설정은 바꾸지 않는다.
- 자동 개선 후에도 major/critical가 남으면(포맷터로 안 고쳐지는 로직·설계 이슈) 수동 수정 필요 항목(파일·라인·이유)을 나열하고 커밋 중단. 수정 후 다시 `/auto-commit` 실행 안내.

### Step 3.5: 게이트 통과 기록 (하드 게이트 연동) — PASS 경로에서만

커밋 hook(`hooks/gate.sh`)은 이 파일이 30분 안에 쓰였는지로 게이트가 실제로 돌았는지 확인한다.
FAIL이거나 WARN이 남았으면 쓰지 않는다. 게이트를 피하려고 미리 만들거나 `touch`하지 않는다.

```bash
# 롤업이 PASS로 확정된 경우에만 실행한다. 아티팩트는 git repo 루트(toplevel)에 둔다
# — hook이 하위 디렉토리에서 커밋해도 동일 위치를 조회하도록(cwd 결합 방지).
ROOT=$(git rev-parse --show-toplevel 2>/dev/null || echo .)
EXCLUDE=$(git rev-parse --git-path info/exclude); grep -qxF '.wigtn/' "$EXCLUDE" 2>/dev/null || echo '.wigtn/' >> "$EXCLUDE"  # 커밋 혼입 방지. worktree 에서도 맞는 경로다
mkdir -p "$ROOT/.wigtn"
echo "PASS $(git rev-parse --short HEAD 2>/dev/null || echo INITIAL) $(git rev-parse --abbrev-ref HEAD 2>/dev/null)" > "$ROOT/.wigtn/gate-pass"  # mtime = PASS 시각. hook이 30분 신선도로 검증

# 객관 체크 스캐폴딩 — 생성기는 번들 스크립트다 (프롬프트가 매번 다시 쓰지 않는다).
# 멱등이며, 이미 있으면 덮어쓰지 않고, 감지되는 검사기가 없으면 아무것도 하지 않는다.
bash "${CLAUDE_PLUGIN_ROOT}/hooks/scaffold-checks.sh"
```

`.wigtn/checks.sh`는 hook이 커밋 직전에 직접 실행한다. 실패하면 커밋이 막힌다. 리뷰 판정은 모델이 쓰지만
exit code는 그렇지 않기 때문이다.

- 조정: `.wigtn/checks.sh`를 편집한다. 이미 있으면 덮어쓰지 않는다. 커밋마다 동기로 실행되므로 빠른 검사만 둔다.
- 끄기: 저장소 루트 `.wigtn-optout`에 사유를 한 줄 적는다. `checks.sh`를 지우는 것은 끄기가 아니다. 다음 커밋에서 다시 생긴다.

### Step 4: 변경 분석 및 타입 결정

Conventional Commits를 따른다. 저장소의 최근 커밋이 다른 형식이면 그 형식에 맞춘다. Claude 구성 파일은 `feat(agent)`, `feat(skill)`, `feat(command)`, `feat(hook)`, `chore(rules)`를 쓴다.

### Step 5: 커밋 메시지 형식

```
<type>(<scope>): <subject>

<body>

Quality Gate: PASS (critical 0, major 0, minor N)
Co-Authored-By: Claude <noreply@anthropic.com>
```

- **Subject**: 50자 이내, 동사 원형으로 시작(Add/Update/Fix/Remove), 마침표 없음
- **Body**: 변경된 주요 파일/기능 나열, 72자 줄바꿈
- **`Quality Gate: PASS` 줄은 롤업이 실제로 PASS했을 때만 넣는다.** 하드 게이트 hook은 이 줄을 "게이트를 거친 파이프라인 커밋" 신호로 본다 → `.wigtn/gate-pass` 아티팩트가 없으면 차단한다.
  - `--no-review`면 대신 `Quality Gate: SKIPPED (--no-review)`를 적는다. 리뷰는 건너뛰지만 `.wigtn/checks.sh`는 그대로 실행된다.

### Step 5.5: Safety Guard (최종 확인)

Quality Gate를 통과하면 커밋하기 전에 AskUserQuestion으로 확인받는다.

**PR 모드 (기본):**

```yaml
question: "모든 검사가 통과되었습니다. PR을 생성할까요?"
header: "Pull Request"
options:
  - label: "PR 생성 (Recommended)"
    description: "피처 브랜치에 커밋하고 PR을 생성합니다"
  - label: "Draft PR 생성"
    description: "Draft 상태의 PR을 생성합니다"
  - label: "커밋만 (PR 나중에)"
    description: "브랜치에 커밋만 하고 PR은 나중에 생성"
  - label: "취소"
    description: "커밋하지 않고 중단합니다"
```

**Direct 모드 (`--direct`):**

```yaml
question: "모든 검사가 통과되었습니다. 최종 커밋을 진행할까요?"
header: "Commit"
options:
  - label: "커밋 진행 (Recommended)"
    description: "변경사항을 커밋하고 푸시합니다"
  - label: "커밋만 (푸시 안함)"
    description: "로컬에만 커밋하고 푸시는 나중에"
  - label: "취소"
    description: "커밋하지 않고 중단합니다"
```

확인 시 변경 요약(파일 수/증감, 커밋 타입, 메시지, 대상 브랜치)과 변경 파일 목록을 함께 보여준 뒤 질문한다.

PR 생성은 Step 6 → 6.5 → 7, Draft는 `--draft`를 붙여 같은 순서, 커밋만은 Step 6 → 7이다. 취소하면 변경을 그대로 두고 끝낸다.

### Step 6: 브랜치 및 커밋

PR 모드면 Step 1에서 정한 브랜치로 옮긴 뒤, Direct 모드면 현재 브랜치에서 커밋한다.

이번 작업에 속한 파일만 이름을 적어 스테이징한다. `git add -A`는 쓰지 않는다. `.env`, 인증 정보,
저장소의 CLAUDE.md가 금지한 경로가 섞여 들어가기 때문이다.

```bash
git add -- <이번 작업의 파일들>
git diff --cached --stat        # 의도한 파일만 들어갔는지 본다
git commit -m "$(cat <<'EOF'
<generated message>

Quality Gate: PASS (critical 0, major 0, minor N)
Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"
```

### Step 6.5: 푸시 및 PR 생성

**PR 모드 (기본):**

```bash
# 1. 피처 브랜치 푸시 (-u로 upstream 설정)
git push -u origin <branch-name>

# 2. PR 생성
gh pr create --title "<커밋 메시지 subject>" --body "$(cat <<'EOF'
## Summary
<변경 요약 1-3줄>

## Changes
<변경된 파일/기능 목록>

## Quality Gate
- PASS (critical 0, major 0, minor N)

## Test Plan
- [ ] 테스트 항목들...

---
🤖 Generated with Claude Code (`/auto-commit`)
EOF
)"
```

- **Draft PR**: `gh pr create --draft --title "..." --body "..."`
- **이미 PR 존재 시** (피처 브랜치 추가 커밋): `gh pr list --head <branch-name> --json number,title`로 확인 후 있으면 `git push`만 (PR 자동 업데이트)

**Direct 모드 (`--direct`)** — `--no-push`가 없고 remote가 2개 이상일 때만 push 선택 실행:

- Remote 1개: `git push`
- Remote 2개 이상: 사용자에게 어느 remote에 push할지 확인 (origin만 / 모든 remote / push 안함). tracking branch가 설정된 remote를 기본값으로 제안.

### Step 7: 결과 출력

커밋·푸시·PR 결과를 간결히 보고한다. 포함 내용:
- Quality Gate 판정과 근거 findings
- 사용/생성된 브랜치, 커밋 해시·메시지, push 대상, 생성된 PR 번호·URL
- 변경 통계 (파일 수, 증감 라인) 및 주요 변경 파일
- 다음 단계 안내: `/review-pr <PR번호>`

**Stale Branch 자동 처리 시 추가 표시** — stale 감지 사실(이전 브랜치 + PR 상태), 새로 만든 브랜치(off origin/main), carry-over한 uncommitted 파일·커밋 수, 이전 브랜치를 더 이상 쓰지 말라는 안내.

**Direct 모드**: 브랜치/PR 항목 없이 커밋 해시·메시지, push 대상, 변경 통계·파일만 출력.

## Rules

1. 변경이 없으면 커밋하지 않는다. 100개가 넘는 파일이 바뀌었으면 먼저 확인받는다.
2. 푸시가 거부되면 pull --rebase를 제안한다. 강제 푸시하지 않는다.
3. 같은 브랜치에 open PR이 있으면 새 PR을 만들지 않고 푸시만 한다.

긴급 핫픽스: `/auto-commit --no-review --direct --message "hotfix: ..."`. 리뷰만 건너뛰고 객관 체크는 실행된다.
