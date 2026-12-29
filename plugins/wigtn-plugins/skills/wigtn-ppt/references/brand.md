# WIGTN Brand System (PPT)

WIGTN 발표자료의 브랜드 토대. **정확한 HEX만 사용한다. "비슷한 색" 금지.**

## 1. 브랜드 정체성

- **워드마크**: `WIGTn.` — W·I·G·T는 대문자, 마지막 n은 **소문자 모양을 대문자 높이로 키운 형태**(유니케이스: 로고 실측 n 284px = 대문자 283px). 기하학적 그로테스크 산세리프, 헤비 웨이트. 전부 소문자(`wigtn`), 전부 대문자(`WIGTN`), 작은 소문자 n으로 쓰지 않는다
- **시그니처**: 워드마크 끝의 **퍼플 마침표(`.`)**. 이것이 WIGTN의 단 하나뿐인 시그니처 요소다.
- **톤**: 미니멀, 자신감, 테크. 잉크 네이비 위에 퍼플 한 점.

## 2. 컬러 팔레트 (실측 HEX)

| 이름 | HEX | RGB | 비고 |
|------|-----|-----|------|
| Ink | `#1E1E28` | 30, 30, 40 | 워드마크 네이비. Dark 배경 / Light 본문 텍스트 |
| Ink Deep | `#15151E` | 21, 21, 30 | Dark 테마 최하단 배경 |
| Purple | `#9B51E0` | 155, 81, 224 | **시그니처 점** (Pantone 265 계열, 로고 실측) |
| Purple Bright | `#A85FEA` | 168, 95, 234 | Dark 배경에서 점이 더 튀어야 할 때 |
| Purple Deep | `#6B2EAA` | 107, 46, 170 | 점 그림자 / 깊이 / 그라데이션 끝 |
| White | `#FFFFFF` | 255, 255, 255 | Light 배경 / Dark 텍스트 |
| Off-White | `#FAFAFA` | 250, 250, 250 | Light 보조 배경(surface) |

> 그라데이션이 꼭 필요하면 **퍼플 단색 계열만** (`#9B51E0 → #6B2EAA`). 무지개·보라/핑크 클리셰 금지.

## 3. 테마

색 값의 정본은 테마 파일이다: pptx는 `themes/wigtn-light.json`과 `wigtn-dark.json`, 문서와 HTML 발표는
`wigtn-artifact/assets/base.html`의 `:root`(light 하나). 한 발표물에서 두 테마를 섞지 않는다.

Dark 배경에서는 점과 강조에 Purple Bright를 쓴다.

## 4. 시그니처 퍼플 점

한 발표물에서 자리를 한 가지로 정해 끝까지 쓴다. pptx는 쪽 번호 옆 점(`signature: page-dot`), HTML 발표는 쪽 번호 앞 점으로
스크립트가 넣는다. 손으로 더 찍지 않는다.

## 5. 로고 변형 & 사용

**로고 파일이 있으면 언제나 그 파일을 쓴다.** 다시 그리거나 비슷한 글꼴로 흉내 내지 않는다.

### 로고 설치 (컴퓨터마다 한 번)

로고 PNG는 팀 전용이라 이 공개 저장소에 없다. 플러그인 폴더 안에 두면 갱신할 때 사라지므로 홈 폴더에 설치한다.

```bash
BRAND="python3 ${CLAUDE_PLUGIN_ROOT}/skills/wigtn-ppt/scripts/brand.py"
$BRAND status                       # 무엇이 있고 없는지
$BRAND install ~/Downloads/<폴더>   # 여백을 잘라 ~/.config/wigtn/brand 에 설치
```

- 원본은 팀 Google Drive 공유 드라이브의 `WIGTN Logo` 폴더(`wordmark/`, `symbol/`)에 있다. Drive 도구가
  연결돼 있으면 파일 이름으로 찾아 내려받은 뒤 `install`한다. 없으면 사용자에게 폴더를 내려받아 달라고 한다.
- 다른 위치를 쓰려면 환경 변수 `WIGTN_BRAND_DIR`를 준다.
- 드라이브의 흰색 로고는 파일명이 `WIGTN_LOGO_WIHTE.png`다. 설치할 때 `WHITE`로 바로잡는다.
- 원본은 1600×800 투명 캔버스 가운데에 로고가 304px 높이로 놓여 있다. 빌드 스크립트는 늘 여백을 자르고 쓴다.
  손으로 HTML에 넣을 때도 설치된 파일을 쓴다.

| 파일 | 형태 | 사용처 |
|------|------|--------|
| `WIGTN_LOGO_NAVY.png` | 풀 워드마크, 잉크 | **Light 배경**의 표지·헤더 |
| `WIGTN_LOGO_WHITE.png` | 풀 워드마크, 화이트 | **Dark 배경**의 표지·헤더 |
| `wigtn_mark_dark.png` | 정사각 마크(어두움) | Light 배경의 작은 코너 마크 |
| `wigtn_mark_light.png` | 정사각 마크(밝음) | Dark 배경의 작은 코너 마크 |
| `wigtn_mark_purple.png` | 정사각 마크(퍼플 배경, `w.`) | 표지 배지·앱 아이콘 톤. Light/Dark 공용 |

**배치 규칙**
- 표지에 풀 워드마크 하나. 스크립트가 넣는다. 둘레 여백은 로고 높이의 절반 이상.
- 정사각 마크는 배지나 아이콘 자리에만 쓴다.
- 늘리거나 회전하거나 그림자·색을 바꾸지 않는다. 점이 로고 안에 있으니 옆에 또 찍지 않는다.

**삽입 방법**: 설치된 파일을 발표물 작업 폴더로 복사한 뒤 상대경로로 참조한다. 스킬 폴더의 절대경로를 직접 쓰지 않는다.

## 6. 워드마크 폴백 (로고 파일이 없을 때만)

`wigtn-ppt`, `wigtn-artifact`, `wigtn-html`은 파일이 없으면 스크립트가 알아서 폴백을 넣고 설치 명령을 알린다.
비율은 로고 실측값(전체 높이 304, 대문자 283, 점 지름 61, n과 점 사이 53)이고 **Pretendard Bold 기준**이다.
다른 글꼴로 바꾸면 n의 높이와 점의 위치가 어긋난다.

```html
<span class="wigtn-wordmark" role="img" aria-label="WIGTN">WIGT<span class="wigtn-n">n</span><span class="wigtn-dot"></span></span>
```
```css
.wigtn-wordmark{ font-family:"Pretendard Variable","Pretendard",sans-serif; font-weight:700; letter-spacing:0; white-space:nowrap; }
.wigtn-n{ font-size:1.316em; line-height:0; }  /* Pretendard 대문자/소문자 높이 1448/1100 */
.wigtn-dot{ display:inline-block; width:.152em; height:.152em; margin-left:.059em; border-radius:50%;
  background:var(--accent); vertical-align:-.04em; }
```

## 7. 글꼴

한글과 본문은 Pretendard다. pptx는 Pretendard Regular·Bold 두 굵기만 쓴다(`layout.md`). 문서와 HTML 발표의 영문 제목은
Space Grotesk, 숫자와 코드는 JetBrains Mono다(`wigtn-artifact/SKILL.md`).
