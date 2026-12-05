# briefing 템플릿: 결론 먼저 보고

의사결정자에게 결과를 보고하고 결정을 받는 덱이다. 첫 결론 장만 읽어도 보고가 끝나고, 나머지 장은 그 결론의 근거다.

## 장 틀

모든 내용 장이 같은 틀을 쓴다. 장마다 자리와 크기가 같아서 넘겨 보는 사람이 어디를 읽을지 바로 안다.

| 자리 | 필드 | 규칙 |
|---|---|---|
| 머리말 (제목 위) | `eyebrow` | 이 장이 속한 갈래. 2~6자 명사 (효과, 비용, 위험, 결정 요청) |
| 주장 제목 | `title` | 이 장의 결론 한 줄. 명사형으로 끝냄 ("20점 상승", "배치 서버 하나") |
| 부제 | `lead` | 제목을 받쳐 주는 한 문장. 보고체(~합니다) |
| 본문 | layout별 필드 | 아래 권장 배치 중 하나 |
| ☞ 결론 | `takeaway` | 이 장에서 가져갈 한 줄. 명사형. **내용 장마다 필수** |
| 출처 · 상태 | `source` · `status` | 숫자의 출처, 그리고 확인 정도(측정 완료, 추정, 결정 대기) |

## 말투

- 제목 · 머리말 · ☞ 결론 · 카드와 비교 칸의 머리 · 표 칸은 개조식(명사형)으로 끝낸다. "~했다", "~이다", "~합니다"로 끝내지 않는다. 표 칸을 뺀 나머지는 검사기가 경고한다.
- 부제와 설명 문장은 보고체(~합니다)로 쓴다.
- "~함", "~음"으로 끝내지 않는다.

## 뼈대

1. 표지
2. 결론 (`conclusion`, `statement`): 결론 한 문장 + 결정할 것
3. 근거 (`evidence`): 갈래마다 1~2장. 숫자는 `chart` · `kpi`, 화면이나 구조는 `visual-evidence`
4. 위험 (`counter`, `compare`): 불리한 근거와 대응. 결정 요청 앞에 둔다
5. 결정 요청 (`ask`, `cards` · `steps`): 정해 줄 것, 일정, 담당
6. 마무리 (`close`, 선택): 첫 결론 장과 같은 말로 닫는다

## 권장 배치

`statement` · `cards` · `kpi` · `chart` · `visual-evidence` · `compare` · `steps` · `table` · `image`(장 전체 그림). 다른 배치를 쓰면 검사기가 경고한다.

## 그림

- 구조 · 흐름은 architecture-diagram으로 그린다. 논문 그림을 다시 쓸 때만 paper-workflow-figure를 쓴다(`references/figures.md`).
- 한 장에 강조색은 한 곳. 강조 막대나 큰 숫자 하나에만 쓴다.

## 시작

```bash
cp ${CLAUDE_PLUGIN_ROOT}/skills/wigtn-ppt/templates/briefing/example.json talks/<이름>/deck.json
```

`meta.template`이 `"briefing"`이면 테마와 장 틀이 자동으로 붙는다.
