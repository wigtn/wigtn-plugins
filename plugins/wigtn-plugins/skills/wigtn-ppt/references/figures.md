# 구조 · 흐름 그림

처리 흐름, 시스템 구조, 파이프라인을 보여 주는 장의 그림이다. 0단계에서 고른 도구로 만든다.

| 도구 | 언제 | 결과 |
|---|---|---|
| architecture-diagram (기본) | 덱에서 처음 그리는 구조도 · 흐름도. 칸 크기에 맞춰 그리고 글자가 덱에서 읽히는 크기로 나온다 | SVG + PNG |
| paper-workflow-figure | 논문 Figure 1을 덱에 다시 쓸 때. 같은 그림을 논문과 덱에 함께 쓸 때 | TikZ → PDF(벡터) → PNG |
| 덱 안에서 도형으로 직접 | 노드 4~6개짜리 단순한 흐름. 사용자가 pptx에서 직접 고칠 그림 | pptx 도형 (`free` 레이아웃) |

## architecture-diagram (기본)

architecture-diagram 스킬의 순서대로 JSON 명세를 쓰고 `render.sh`로 SVG + PNG를 만든다. PNG를 `talk/assets/`에 두고 `visual: {"kind": "diagram", "path": "assets/arch.png"}`로 넣는다.

- 한 장에 노드 6~10개가 알맞다. 넘으면 장을 나눈다.
- 근거 장 왼쪽 칸(508×330pt)에 넣을 그림은 `direction: "RIGHT"`로 가로로 길게 그리면 글자가 덜 작아진다.

## paper-workflow-figure (논문 그림을 다시 쓸 때)

### 1. 도구 확인과 설치

`pdflatex`(TikZ와 글꼴 패키지 포함)와 poppler(`pdftoppm`, `pdfinfo`)가 있어야 한다. 그리기 전에 확인한다.

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/paper-workflow-figure/scripts/ensure_tex.sh            # 확인만 (0 = 준비됨, 2 = 빠진 것 있음)
bash ${CLAUDE_PLUGIN_ROOT}/skills/paper-workflow-figure/scripts/ensure_tex.sh --install  # 설치까지
```

- macOS의 BasicTeX 설치와 `tlmgr` 패키지 설치는 관리자 암호(Mac 로그인 암호)가 필요하다. 세션 안의 `! <명령>`은 암호 입력 창이 없어 실패하므로, 스크립트가 출력한 명령을 사용자가 별도 터미널 앱에서 돌리도록 안내하고 끝나면 다시 확인한다.
- 암호를 쓸 수 없으면 TinyTeX(홈 폴더에 설치, 관리자 권한 불필요)를 공식 안내(yihui.org/tinytex)대로 설치한다. 그 뒤 `ensure_tex.sh --install`이 `tlmgr install …`을 권한 없이 실행한다.
- 통과(종료 코드 0)하기 전에는 그림 작업을 시작하지 않는다. 설치할 수 없으면 사용자에게 알리고 architecture-diagram으로 바꿀지 묻는다.

### 2. 그림 만들기

paper-workflow-figure 스킬의 SKILL.md와 `references/design-rules.md`를 읽고 그 순서를 따른다. gen 스크립트(`examples/release_gate.py`를 복사해 고친 것)를 작업 폴더 `talk/figures/`에 둔다. 복사한 스크립트의 `sys.path` 줄은 `${CLAUDE_PLUGIN_ROOT}/skills/paper-workflow-figure/scripts`를 가리키게 고친다. 그대로 두면 `figkit`을 찾지 못한다. 마지막 줄 `f.build("release_gate", ...)`의 이름도 `f.build("flow", ...)`로 바꾼다. 출력 파일 이름은 이 인자에서 나오고, 아래 변환 명령이 `flow.pdf`를 읽는다.

```bash
python3 talk/figures/flow.py talk/figures/out   # → talk/figures/out/flow.pdf
```

### 3. 덱에 넣기

논문 그림은 전체 폭(약 16cm)과 6~7.5pt 글자에 맞춰져 있다. 덱 전체 폭으로 키워도 글자가 약 12~13pt라 덱 본문 기준(14pt)보다 작다.

- 그림 하나가 장 전체를 차지하는 `image` 레이아웃으로 넣는다. 반쪽 칸에 넣으면 글자가 7pt 안팎으로 줄어 읽히지 않는다.
- 덱에서 읽혀야 할 말(단계 이름, 결론)은 그림 안 글자에 맡기지 않고 장 제목 · 부제 · 캡션으로 다시 쓴다.
- PDF에서 다시 뽑아야 글자가 선명하다.

```bash
mkdir -p talk/assets
pdftoppm -r 300 -png -singlefile talk/figures/out/flow.pdf talk/assets/flow
magick talk/assets/flow.png -trim +repage -bordercolor white -border 16 talk/assets/flow.png  # 선택
```

- 여백 자르기(`magick`)는 선택이다. ImageMagick이 없으면 건너뛰고 pdftoppm이 만든 PNG를 그대로 쓴다.
- 결과는 흰 배경 PNG다. `wigtn-dark` 테마에서는 흰 상자로 보이므로, 밝은 테마를 쓰거나 사용자에게 미리 알린다.
- 렌더 이미지에서 그림 속 글자가 읽히는지 확인한다. 읽히지 않으면 architecture-diagram으로 다시 그린다.

## 덱 안에서 도형으로 직접

`free` 레이아웃의 `rect` · `round` · `line` · `text`로 그린다. 좌표는 960×540pt.
