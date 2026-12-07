# 연구 보고서 형식 (`research`)

연구(논문, 실험 결과, 연구 진행 현황)를 정리하는 페이지는 이 형식으로 만든다. 형식을 묻지 않는다.
사용자가 다른 형식을 직접 말했을 때만 그 형식을 따른다.

읽는 사람은 연구원이다. 이 페이지는 연구마다 문제(무엇이 빠져 있었나), 방법(무엇을 했나),
발견(무엇을 알아냈나)을 figure와 수치로 보여 준다. 운영 정보는 싣지 않는다.

## 페이지 구조

- 제목 바로 아래에 tab을 둔다. Overview 하나와 연구마다 하나다.
- tab은 칸 수와 상관없이 같은 너비로 나눈다. 가로 스크롤과 스크롤바를 두지 않는다. 좁은 화면에서는
  이름이 줄바꿈된다.
- 왼쪽 목차는 tab마다 다르다. 고른 tab 안의 `h3[id]`만 보여 준다. `assets/tabs.html`이 만든다.
- 한 tab 안의 블록(상태 표, Story 상자, figure 틀, 표, 카드, 문단)은 모두 본문 칸 전체 너비를 쓴다.
  요소마다 다른 `max-width`를 두지 않는다. `SKILL.md`의 680px 한 줄 기준은 이 형식에서
  본문 칸 너비(`--col`, 56rem)로 바꿔 적용한다.
- 퍼플은 현재 위치에만 쓴다. 고른 tab의 밑줄과 지금 읽는 절의 목차 표시다.
- 상태 표, Story 상자, figure 틀, Overview 카드에는 테두리를 두른다. `SKILL.md`의 "카드마다
  테두리를 두르지 않는다"의 예외다. 문단, 목록, 표에는 두르지 않는다.

### Overview tab

1. **Summary**: 연구마다 카드 하나. 연구 이름(누르면 그 tab으로 간다), 투고처와 단계, 한 줄 정의,
   Unique insight 한두 문장을 넣는다.
2. **Timeline**: 투고, freeze, 결과 발표 같은 연구 일정 표.

### 연구 tab (순서 고정)

| 순서 | 절 | 쓰는 것 |
|---|---|---|
| 0 | 이름, 한 줄 정의, 상태 표 | 투고(학회·트랙·마감), 단계, 다음 일정 |
| 1 | Story | Loophole → Approach → Finding |
| 2 | Research Questions | RQ마다 질문과 판정 기준 |
| 3 | Paper Figures | 원고 figure 전부와 설명 |
| 4 | Technical Depth | 방법이 어떻게 동작하고 왜 그렇게 설계했는지 |
| 5 | Results | 표, RQ별 결과, 근거 파일 |
| 6 | Unique Insight | 원고 범위 안의 발견 두세 개 |
| 7 | Bottlenecks · Scalability | Bottlenecks, Scalability, Limitations |

후속 연구처럼 더 넣을 것이 있으면 7 뒤에 붙인다. 순서를 바꾸지 않는다.

## 절마다 쓰는 법

모든 연구 tab에서 Storytelling, Technical depth, Unique insight가 드러나야 한다.

**Story**
- Loophole: 기존 방식이 놓치는 것이다. 측정되지 않던 손실, 잘못 읽히는 지표, 통하지 않는 방어처럼
  구체적으로 쓴다. 근거는 원고의 abstract, introduction, discussion에서 가져온다.
- Approach: 이 연구가 한 일과 판정 방법이다. 설계 조건(표본, 비교 조건, 판정 기준)을 함께 쓴다.
- Finding: 알아낸 것과 수치다. registered, post hoc, exploratory 가운데 어느 분석인지 붙인다.
- 상자마다 한두 문단이다. 원고에 없는 인과나 추세 주장을 덧붙이지 않는다.

**Research Questions**: RQ마다 질문 한 문장과 사전에 정한 판정 기준을 쓴다.

**Paper Figures**
- 원고에 실린 figure를 모두 원고 번호와 순서대로 싣는다. 본문 figure는 펼치고 appendix figure는
  `details`로 접는다.
- 틀(`.frame`) 안에는 이미지만 둔다. 제목(`Figure N. 제목`)과 설명은 틀 밖의 별도 블록(`.cap`)이다.
- 원고에서 두 단에 걸치는 figure(`figure*`)는 설명을 아래에 둔다. 한 단에 들어가는 figure(`figure`)는
  `split`으로 설명을 오른쪽에 나란히 둔다. 980px 아래에서는 한 단으로 쌓인다.
- 설명은 무엇을 보여 주는지, 읽는 순서, 핵심 수치, 분석 종류 순서로 쓴다. 원고 caption이 말하는
  범위를 넘어 해석하지 않는다.
- 절 끝에 figure 출처(원고 소스 저장소와 병합된 커밋)를 적는다.

**Technical Depth**: 구성 요소와 기법이 어떻게 동작하는지, 왜 그렇게 설계했는지, 데이터와 표본 수,
판정 규칙, 구간을 계산한 단위(예: system 단위 bootstrap), registered와 post hoc의 구분을 쓴다.

**Results**
- 수치는 병합된 결과 파일과 원고에서만 가져온다. 기억이나 요약에서 옮기지 않는다.
- 수치마다 분모, 구간, 조건(N, margin, model, size)을 붙인다. 같은 수치를 다른 절에서 다시 쓸
  때도 조건을 다시 붙인다.
- 절 끝에 근거(결과 파일 경로, 원고 절)를 적는다.

**Unique Insight**
- 두세 개다. 주장 한 줄(굵게)과 그 주장을 받치는 수치를 쓴다.
- 원고가 주장한 범위 안에서 쓴다. 전제와 비교 범위를 지우는 짧은 구호로 만들지 않는다.
- 서로 다른 분석의 결과를 이어 붙여 인과처럼 쓰지 않는다. 해석이면 "원고는 이를 ~로 읽는다"처럼
  누구의 해석인지 밝힌다.

**Bottlenecks · Scalability**
- Bottlenecks: 결과나 방법을 묶는 병목(검정력, 판정기 신뢰도, 비용, 사람 승인 같은 것).
- Scalability: 규모, 비용, 다른 model이나 data로 넓힐 때의 근거와 시험하지 않은 범위.
- Limitations: 원고가 밝힌 한계와 post hoc 분석.

## 표기

- 원고와 현업에서 쓰는 영어 용어를 그대로 쓴다(예: workbench, decoy, licensed, chain preservation).
  뜻을 옮긴 한국어 조어를 새로 만들지 않는다. 처음 나올 때 뜻을 짧게 풀어 준다.
- 수정, 개선 폭, 검토자처럼 일반 단어는 한국어로 쓴다. 한 문장에 영어 명사를 몰아 넣지 않는다.
- Loophole, Bottlenecks, Scalability는 절 이름과 라벨로 쓴다.
- 분석 종류는 registered, post hoc, exploratory, descriptive로 표시한다. 아직 리뷰를 통과하지 않은
  값은 "리뷰 전"으로 표시한다.

## 넣지 않는 것

결정 대기 목록, 리뷰·병합 기록, PR 번호와 커밋 목록(figure 출처 커밋은 예외), 팀 운영 규칙과 역할,
예산 집행, 판마다의 갱신 기록, 개인 로컬 경로. 연구 세션이나 동료에게서 이런 정보를 받으면
페이지가 아니라 대화 응답으로만 전한다.

## Figure 뽑기 (LaTeX 원고)

연구가 진행 중인 작업 폴더는 건드리지 않는다. 병합된 커밋에서 원고만 꺼내 쓴다.

1. `git -C <저장소> archive <병합 커밋> <원고 폴더> | tar -x -C <작업 폴더>`
2. `main.tex`의 머리말에 figure 환경 하나씩(caption과 label은 뺀다)을 넣은 파일을 만든다. figure마다
   `[p]`로 한 쪽에 두고 `\clearpage`로 나눈다. 익명 투고 옵션은 `final`로 바꾼다. 설치되지 않은
   패키지는 원고 폴더에서 `kpsewhich`로 확인해 뺀다. `pdflatex`를 두 번 돌린다.
3. 쪽마다 `pdftoppm -r 300 -png -singlefile`로 PNG를 만들고
   `magick <in> -trim +repage -bordercolor white -border 24 <out>`으로 여백을 정리한다.
4. 프롬프트 전문처럼 `verbatim`만 든 figure는 이미지로 만들지 않는다.
5. figure 번호와 순서를 컴파일된 원고 PDF와 대조한다.

이미지는 `figs/<연구>/` 아래에 두고 게시할 때 `files`로 함께 올린다.

## 게시 전 교차 검증

첫 판도 이 확인을 마친 뒤 게시하고 주소를 건넨다. 고친 판을 다시 게시할 때도 같다.

1. 초안을 줄 번호가 붙는 텍스트로 뽑는다.
2. 다른 검토자(다른 세션이나 사람)에게 대조 기준(저장소와 병합된 커밋)과 함께 넘긴다. 진행 단계와
   일정처럼 보고로 받은 내용은 대조에서 뺀다고 밝힌다.
3. 확인 항목: 수치와 주장이 원고·결과 파일과 맞는지, 분석 종류와 주장 범위, figure 설명, 용어,
   AI 작성 표현.
4. 반환 형식: 항목마다 "대조 일치" 또는 "대조 불일치(줄 번호 → 원고 위치, 고칠 문장)", 끝에
   "게시 가능" 또는 "수정 후 게시".
5. 지적은 원고에서 직접 확인한 뒤 반영한다. 반영본을 한 번 더 확인받은 뒤 게시한다.

## 화면 확인

- 폭 1400px과 600px에서 본다. headless Chrome은 500px보다 좁은 창을 만들지 못하므로 600px로 본다.
- tab 막대에 가로 스크롤이 없는지, 한 tab 안의 상자 좌우 끝이 맞는지, `split` figure가 좁은 화면에서
  한 단으로 쌓이는지 본다.
