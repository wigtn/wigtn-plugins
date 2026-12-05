# 템플릿 쓰기 · 만들기

템플릿은 덱 한 종류의 문법을 묶은 폴더다. 장 틀(어느 자리에 무엇을 쓰는가), 테마(색), 뼈대(장 순서), 권장 배치, 말투 규칙, 예제 덱이 들어 있다. 같은 종류의 덱을 다시 만들 때 매번 레퍼런스를 눈으로 따라 하지 않고 템플릿에 내용만 채운다. 그래서 장마다 자리와 글자 크기가 흔들리지 않고, 검사기가 템플릿 규칙까지 확인한다.

## 쓰기

```bash
DECK="bash ${CLAUDE_PLUGIN_ROOT}/skills/wigtn-ppt/scripts/deck.sh"
$DECK templates                                   # 내장 템플릿 목록
$DECK check deck.json --template briefing         # 또는 deck.json의 meta.template
$DECK build deck.json --template ~/my-templates/report
```

- `meta.template`은 내장 이름(`talk`, `briefing`)이나 템플릿 폴더 경로다. 상대 경로는 deck.json이 있는 폴더 기준이다.
- 테마는 `--theme` → `meta.theme` → 템플릿의 `theme` → `wigtn-light` 순서로 정한다.
- 템플릿을 고르면 그 폴더의 `README.md`(규칙)와 `example.json`을 먼저 읽고, 예제를 복사해 시작한다.

| 템플릿 | 언제 |
|---|---|
| `talk` (기본) | 컨퍼런스 · 사례 발표 · 사내 공유. 한 문장 주장과 단계 지도 |
| `briefing` | 의사결정자 보고. 결론 먼저, 장마다 머리말 · 주장 제목 · ☞ 결론 · 출처와 상태 |

## 만들기: 레퍼런스 덱에서 템플릿으로

사용자가 "이런 식으로 만들고 싶다"며 레퍼런스(PDF, pptx, 장표 그림)를 주면 아래 순서로 템플릿을 만든다.

### 1. 레퍼런스에서 문법을 뽑는다

레퍼런스 장표를 모두 보고 아래 표를 채운다. 한두 장의 꾸밈이 아니라 **모든 장에 되풀이되는 것**만 적는다.

| 볼 것 | 질문 | 템플릿에서 |
|---|---|---|
| 장 틀 | 제목 위에 갈래 표시가 있나? 장 아래 한 줄 결론이 있나? 출처 줄에 확인 정도가 붙나? | `frame.eyebrow` · `takeaway` · `status` |
| 제목 | 주제("현황")인가, 주장("20점 상승")인가? 문장인가, 명사형인가? | `tone`, README 말투 절 |
| 본문 유형 | 장마다 본문 모양이 몇 가지로 되풀이되나(카드, 큰 숫자, 막대, 비교, 단계, 표)? | `layouts` |
| 장 순서 | 결론이 앞인가 뒤인가? 위험 · 반론은 어디에? 마지막 장은 무엇을 묻나? | `skeleton`, `type` |
| 색 | 바탕 · 글자 · 강조색이 몇 개인가? 강조색은 어디에만 쓰나? | `theme.json` |
| 밀도 | 한 장에 글자가 얼마나 있나? 본문 글자 크기는? | README 규칙(넘치면 장을 나눈다) |

레퍼런스에 우리 엔진의 16종 배치로 옮길 수 없는 본문 유형이 있으면 가장 가까운 배치로 옮기고 README에 차이를 적는다. 꼭 필요하면 `free` 레이아웃으로 그린다.

### 2. 시작 파일을 복사한다

```bash
cp -R ${CLAUDE_PLUGIN_ROOT}/skills/wigtn-ppt/templates/_starter <템플릿 폴더>
```

필드 뜻은 `_starter/README.md`에 있다.

### 3. 채운다

1. `template.json`: 1단계 표대로 `frame`, `require`, `layouts`, `tone`, `skeleton`을 쓴다.
2. `theme.json`: 레퍼런스 색을 12개 색 이름에 옮긴다. 강조색은 `accent` 하나, 위험 표시는 `risk`. 색 이름은 바꾸지 않는다.
3. `README.md`: 장 틀 표, 말투, 뼈대, 권장 배치, 그림 규칙을 쓴다. `templates/briefing/README.md`가 본보기다.
4. `example.json`: 규칙을 모두 지킨 예제 덱. 내용은 지어낸 주제로 쓰고 "설명용 가상 데이터"라고 출처에 적는다.

### 4. 확인한다

```bash
$DECK check <템플릿 폴더>/example.json        # 오류 0
$DECK build <템플릿 폴더>/example.json -o /tmp/tpl.pptx && $DECK render /tmp/tpl.pptx
```

렌더 이미지를 레퍼런스와 나란히 놓고 본다.
- 장 틀의 자리(머리말, 제목, ☞ 결론, 출처)가 레퍼런스와 같은 순서인가
- 강조색이 같은 곳에만 쓰였나
- 제목만 이어 읽으면 레퍼런스처럼 결론이 이어지나

다르면 `template.json`과 `theme.json`을 고쳐 다시 빌드한다.

### 5. 어디에 둘지

| 템플릿 | 위치 |
|---|---|
| 누구나 쓸 수 있는 일반 문법 (회사 · 고객 · 행사 이름, 로고, 실제 내용이 없음) | 이 플러그인의 `templates/<이름>/` |
| 특정 회사 · 고객 · 행사의 브랜드나 자료가 들어간 템플릿 | 이 저장소 밖(예: `~/talk-templates/<이름>/`). 경로로 쓴다 |

이 플러그인은 공개 저장소다. 레퍼런스 파일 자체(남의 PDF · pptx · 로고)는 어느 템플릿 폴더에도 넣지 않는다. 템플릿에는 레퍼런스에서 뽑은 문법만 남긴다.
