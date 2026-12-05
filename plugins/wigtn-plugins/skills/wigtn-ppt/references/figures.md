# 워크플로우 · 아키텍처 그림

처리 흐름, 시스템 구조, 파이프라인을 보여 주는 장의 그림이다. 0단계에서 고른 도구로 만든다.

| 도구 | 언제 | 결과 |
|---|---|---|
| paper-workflow-figure (기본) | 논문 Figure 1 수준의 깔끔한 벡터 그림. 같은 그림을 논문과 덱에 함께 쓸 때 | TikZ → PDF(벡터) → PNG |
| architecture-diagram | 손그림 느낌이 맞는 사내 공유, README와 같은 그림을 쓸 때 | SVG + PNG |
| 덱 안에서 도형으로 직접 | 노드 4~6개짜리 단순한 흐름. 사용자가 pptx에서 직접 고칠 그림 | pptx 도형 (`free` 레이아웃) |

## paper-workflow-figure (기본)

### 1. 도구 확인과 설치 (필수)

paper-workflow-figure는 `pdflatex`(TikZ 포함)와 poppler(`pdftoppm`, `pdfinfo`)가 있어야 그림이 나온다. 그림을 그리기 전에 반드시 확인한다.

```bash
bash ${CLAUDE_PLUGIN_ROOT}/skills/wigtn-ppt/scripts/ensure_tex.sh            # 확인만. 빠진 것과 설치 명령을 알려 준다
bash ${CLAUDE_PLUGIN_ROOT}/skills/wigtn-ppt/scripts/ensure_tex.sh --install  # 설치까지
```

- 빠진 것이 있으면 다른 도구로 바꾸지 않는다. `--install`로 설치한다.
- macOS의 BasicTeX 설치와 `tlmgr` 패키지 설치는 관리자 암호(Mac 로그인 암호)가 필요하다. 세션 안의 `! <명령>`은 암호 입력 창이 없어 `sudo`가 실패하므로, 스크립트가 출력한 명령을 사용자가 별도 터미널 앱에서 돌리도록 안내하고 끝나면 다시 확인한다.
- 암호를 쓸 수 없으면 TinyTeX(홈 폴더에 설치, `sudo` 불필요)를 공식 안내(yihui.org/tinytex)대로 설치하게 하고, `tlmgr install standalone xkeyval pgf psnfss helvetic times rsfs`로 패키지를 받는다.
- 통과(종료 코드 0)하기 전에는 그림 작업을 시작하지 않는다.

### 2. 그림 만들기

paper-workflow-figure 스킬의 SKILL.md와 `references/design-rules.md`를 읽고 그 순서를 따른다. gen 스크립트(`examples/triage_gate.py`를 복사해 고친 것)를 작업 폴더 `talk/figures/`에 둔다.

```bash
python3 talk/figures/flow.py talk/figures/out
```

### 3. 덱에 넣기

논문용 그림은 전체 폭(약 16cm)에 맞춰져 있어 덱에서는 크게 키운다. PDF에서 다시 뽑아야 글자가 선명하다.

```bash
pdftoppm -r 300 -png -singlefile talk/figures/out/flow.pdf talk/assets/flow
magick talk/assets/flow.png -trim +repage -bordercolor white -border 16 talk/assets/flow.png  # 선택
```

- 여백 자르기(`magick`)는 선택이다. ImageMagick이 없으면 건너뛰고 pdftoppm이 만든 PNG를 그대로 쓴다.

- `visual: {"kind": "diagram", "path": "assets/flow.png"}`로 넣는다.
- 그림 속 글자는 덱 글자와 크기를 맞추지 않아도 되지만, 렌더 이미지에서 읽히는지 확인한다. 읽히지 않으면 노드를 덜어 내거나 장을 나눈다.

## architecture-diagram

architecture-diagram 스킬의 순서대로 JSON 명세를 쓰고 `render.sh`로 SVG + PNG를 만든다. PNG를 `talk/assets/`에 두고 위와 같이 넣는다.

## 덱 안에서 도형으로 직접

`free` 레이아웃의 `rect` · `round` · `line` · `text`로 그린다. 좌표는 960×540pt.
