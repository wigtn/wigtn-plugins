# 새 템플릿 시작 파일

이 폴더를 복사해 새 템플릿을 만든다. 만드는 순서는 [`references/templates.md`](../../references/templates.md).

```bash
cp -R ${CLAUDE_PLUGIN_ROOT}/skills/wigtn-ppt/templates/_starter <템플릿 폴더>
```

| 파일 | 고칠 것 |
|---|---|
| `template.json` | 이름, 설명, 장 틀 스위치, 필수 필드, 권장 배치, 말투, 뼈대 |
| `theme.json` | 색 값. 색 이름 12개는 그대로 둔다 |
| `README.md` | 이 파일을 지우고 템플릿 규칙을 쓴다(장 틀, 말투, 뼈대, 권장 배치, 그림) |
| `example.json` | 템플릿 규칙을 모두 지킨 덱 하나. 검사가 오류 0이어야 한다. `meta.template: "."`은 이 폴더 안에서만 맞는다. 덱으로 복사해 쓸 때는 템플릿 폴더 경로로 바꾼다 |

## template.json 필드

| 필드 | 뜻 |
|---|---|
| `name` · `label` | 템플릿 이름 · 한 줄 설명 (`deck.sh templates`에 나온다) |
| `type` | 덱 유형 기본값: `talk` · `case` · `share` · `briefing` |
| `theme` | 같은 폴더의 테마 파일(`theme.json`)이나 내장 테마 이름 |
| `frame` | 장 틀 스위치. `eyebrow`(제목 위 머리말), `takeaway`(장 아래 ☞ 결론), `status`(출처 줄 끝 상태 단서) |
| `require` | 내용 장마다 꼭 있어야 하는 필드. 없으면 빌드가 멈춘다 |
| `layouts` | 권장 배치. 다른 배치를 쓰면 경고한다. 비우면 16종 모두 |
| `tone` | `noun-ending`이면 제목 · 머리말 · ☞ 결론이 "~다"로 끝날 때 경고한다. 쓰지 않으면 `null` |
| `figures` | 구조 · 흐름 그림 기본 도구 |
| `skeleton` | 장 순서와 장마다의 역할. 모델이 1단계에서 읽는다 |
| `example` · `rules` | 예제 덱 · 규칙 문서 경로 |

이 폴더 이름은 `_`로 시작해서 `deck.sh templates` 목록에 나오지 않는다.
