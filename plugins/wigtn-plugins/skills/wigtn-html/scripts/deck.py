#!/usr/bin/env python3
"""발표 자료의 작업 파일을 만든다.

    python3 scripts/deck.py <작업 폴더> [--no-font]

<작업 폴더>/index.html 에 wigtn-artifact의 공통 토큰(assets/base.html)과 발표용 뼈대
(assets/deck.html)를 이어 붙여 온전한 HTML 문서로 만든다. 글꼴은 <작업 폴더>/fonts/ 에 받고
표지 로고는 <작업 폴더>/brand/ 에 둔다.
다 채운 뒤 scripts/pack.py 로 파일 한 개로 묶는다.
"""
import argparse
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
ARTIFACT = SKILL.parent / "wigtn-artifact"


def load_start():
    path = ARTIFACT / "scripts" / "start.py"
    if not path.is_file():
        sys.exit(f"wigtn-artifact 스킬이 옆에 없다: {path}. 두 스킬은 함께 설치돼 있어야 한다.")
    spec = importlib.util.spec_from_file_location("wigtn_artifact_start", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--no-font", action="store_true")
    a = ap.parse_args()

    start = load_start()
    out = pathlib.Path(a.dir).expanduser().resolve()
    page = out / "index.html"
    if page.exists():
        sys.exit(f"이미 있다: {page}. 덮어쓰지 않는다. 다른 폴더를 주거나 파일을 직접 고친다.")
    out.mkdir(parents=True, exist_ok=True)

    head = (ARTIFACT / "assets" / "base.html").read_text(encoding="utf-8").replace("{{형식 이름}}", "발표 자료")
    deck = (SKILL / "assets" / "deck.html").read_text(encoding="utf-8")
    cut = deck.index("</style>") + len("</style>")
    logo_html, _ = start.use_logo(None, out)
    deck = deck.replace("{{로고}}", logo_html)
    page.write_text(start.standalone(head.rstrip() + "\n" + deck[:cut], deck[cut:].lstrip()), encoding="utf-8")
    print(f"작업 파일: {page}")

    if a.no_font:
        return
    font = out / "fonts" / start.FONT_NAME
    if start.fetch_font(font):
        print(f"글꼴: {font}")
        print("다 채운 뒤: python3 scripts/pack.py <작업 폴더>/index.html --out <내보낼 경로>.html")
    else:
        print("글꼴을 받지 못했다. 장표는 시스템 글꼴로 보인다. 네트워크를 확인하고 다시 돌린다.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
