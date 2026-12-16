#!/usr/bin/env python3
"""형식을 골라 작업 파일을 만들고 Pretendard 글꼴을 받아 둔다.

    python3 scripts/start.py <brief|guide|data|status|research> <작업 폴더> [--logo <파일>] [--no-font] [--standalone]

<작업 폴더>/index.html 에 공통 토큰(assets/base.html)과 형식별 뼈대(assets/formats/)를 이어 붙인다.
목차 스크립트는 뼈대가 쓰는 것만 붙인다: data-nav면 assets/nav.html, data-tabs면 assets/tabs.html.
글꼴은 <작업 폴더>/fonts/PretendardVariable.woff2 로 받는다. 한 번 받은 파일은
~/.cache/wigtn-artifact/ 에 남겨 다음부터 다시 받지 않는다.
작업 폴더는 Artifact 도구가 읽을 수 있는 곳(작업 디렉터리나 임시 폴더 아래)이어야 한다.

왼쪽 목차가 있는 형식(guide, data, research)은 목차 맨 위 {{로고}} 자리에 WIGTN 로고를 넣는다.
로고 파일은 팀 전용이라 공개 저장소에 없다. --logo, 환경 변수 WIGTN_LOGO,
../wigtn-ppt/assets/logo/WIGTN_LOGO_NAVY.png, 소스 저장소의 docs/images/WIGTN_LOGO_NAVY.png 순서로
찾는다. 찾으면 투명한 여백을 잘라 폭 480px로 줄여 <작업 폴더>/brand/wigtn-logo.png 에 둔다.
찾지 못하면 wigtn-ppt/references/brand.md의 CSS 워드마크를 넣는다.

--standalone 은 브라우저로 바로 여는 온전한 HTML 문서를 만든다(wigtn-html 스킬). 게시용 조각에는
없는 <!doctype>, <head>, <body>와 기본 리셋이 들어간다. 이 파일은 아티팩트로 게시하지 않는다.
"""
import argparse
import hashlib
import pathlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request

SKILL = pathlib.Path(__file__).resolve().parent.parent
FORMATS = {
    "brief": "한 장 요약",
    "guide": "긴 안내서",
    "data": "수치 소개서",
    "status": "현황판",
    "research": "연구 보고서",
}

FONT_NAME = "PretendardVariable.woff2"
FONT_SHA256 = "9599f12fd42fc0bce1cd50b47a0c022e108d7aa64dd0d1bb0ed44f3282d900b4"
# Pretendard v1.3.9, SIL Open Font License 1.1 (https://github.com/orioncactus/pretendard)
FONT_URLS = [
    "https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/woff2/PretendardVariable.woff2",
    "https://raw.githubusercontent.com/orioncactus/pretendard/v1.3.9/packages/pretendard/dist/web/variable/woff2/PretendardVariable.woff2",
]
LOGO_NAME = "WIGTN_LOGO_NAVY.png"  # 밝은 바탕용 풀 워드마크. 테마가 light 하나라 이것만 쓴다
LOGO_OUT = "brand/wigtn-logo.png"
LOGO_WIDTH = 480
LOGO_IMG = '<img src="brand/wigtn-logo.png" alt="WIGTN">'
WORDMARK = ('<span class="wigtn-wordmark" role="img" aria-label="WIGTN">WIGT<span class="wigtn-n">n</span>'
            '<span class="wigtn-dot"></span></span>')
# 아티팩트는 게시할 때 이 리셋을 붙여 준다. 단독 파일에는 직접 넣는다.
RESET = "<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>"


def standalone(head, body):
    head = "\n".join(l for l in head.splitlines() if "claude:viewport-fit-sides" not in l)
    title, rest = head.split("\n", 1)
    return (
        '<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        f"{title}\n{RESET}\n{rest.rstrip()}\n</head>\n<body>\n\n{body.rstrip()}\n\n</body>\n</html>\n"
    )


CACHE = pathlib.Path.home() / ".cache" / "wigtn-artifact" / FONT_NAME


def good(path):
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == FONT_SHA256


def fetch_font(dest):
    if good(dest):
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not good(CACHE):
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        for url in FONT_URLS:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "font-fetch"})
                data = urllib.request.urlopen(req, timeout=60).read()
            except Exception as e:  # 다음 주소를 시도한다
                print(f"  받지 못함: {url} ({e})", file=sys.stderr)
                continue
            if hashlib.sha256(data).hexdigest() != FONT_SHA256:
                print(f"  체크섬이 다름: {url}", file=sys.stderr)
                continue
            CACHE.write_bytes(data)
            break
    if not good(CACHE):
        return False
    shutil.copyfile(CACHE, dest)
    return True


def find_logo(given):
    if given:
        path = pathlib.Path(given).expanduser()
        if not path.is_file():
            sys.exit(f"로고 파일이 없다: {path}")
        return path
    found = [pathlib.Path(os.environ["WIGTN_LOGO"]).expanduser()] if os.environ.get("WIGTN_LOGO") else []
    # 팀 로컬 위치(둘 다 gitignore). wigtn-ppt와 같은 파일을 쓴다
    found.append(SKILL.parent / "wigtn-ppt" / "assets" / "logo" / LOGO_NAME)
    if len(SKILL.parents) > 3:
        found.append(SKILL.parents[3] / "docs" / "images" / LOGO_NAME)
    return next((p for p in found if p.is_file()), None)


def place_logo(src, dest):
    """투명한 여백을 잘라 폭 LOGO_WIDTH로 줄인다. Pillow, magick 순서로 쓰고 둘 다 없으면 그대로 복사한다."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image
        with Image.open(src) as im:
            im = im.convert("RGBA")
            box = im.getchannel("A").getbbox()
            if box:
                im = im.crop(box)
            if im.width > LOGO_WIDTH:
                im = im.resize((LOGO_WIDTH, round(im.height * LOGO_WIDTH / im.width)), Image.LANCZOS)
            im.save(dest, optimize=True)
        return True
    except ImportError:
        pass
    except Exception as e:  # 읽지 못하는 그림이면 magick에 맡긴다
        print(f"  Pillow로 로고를 다듬지 못함: {e}", file=sys.stderr)
    magick = shutil.which("magick")
    if magick:
        done = subprocess.run([magick, str(src), "-trim", "+repage", "-resize", f"{LOGO_WIDTH}x>", str(dest)],
                              capture_output=True)
        if done.returncode == 0:
            return True
    shutil.copyfile(src, dest)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("format", choices=sorted(FORMATS))
    ap.add_argument("dir")
    ap.add_argument("--logo", help="로고 PNG 경로. 없으면 팀 로컬 위치에서 찾는다")
    ap.add_argument("--no-font", action="store_true")
    ap.add_argument("--standalone", action="store_true")
    a = ap.parse_args()

    out = pathlib.Path(a.dir).expanduser().resolve()
    page = out / "index.html"
    if page.exists():
        sys.exit(f"이미 있다: {page}. 덮어쓰지 않는다. 다른 폴더를 주거나 파일을 직접 고친다.")
    out.mkdir(parents=True, exist_ok=True)

    head = (SKILL / "assets" / "base.html").read_text(encoding="utf-8")
    head = head.replace("{{형식 이름}}", FORMATS[a.format])
    body = (SKILL / "assets" / "formats" / f"{a.format}.html").read_text(encoding="utf-8")
    for marker, script in (("data-nav", "nav.html"), ("data-tabs", "tabs.html")):
        if marker in body:
            body = body.rstrip() + "\n\n" + (SKILL / "assets" / script).read_text(encoding="utf-8")
    files = {}
    if "{{로고}}" in body:
        logo = find_logo(a.logo)
        if logo:
            trimmed = place_logo(logo, out / LOGO_OUT)
            body = body.replace("{{로고}}", LOGO_IMG)
            files[LOGO_OUT] = str(out / LOGO_OUT)
            print(f"로고: {out / LOGO_OUT}")
            if not trimmed:
                print("  Pillow와 magick이 없어 여백을 자르지 못했다. 여백 없는 로고 파일로 바꿔 넣는다.", file=sys.stderr)
        else:
            body = body.replace("{{로고}}", WORDMARK)
            print("로고 파일을 찾지 못해 워드마크(WIGTn.)를 넣었다. 로고는 --logo나 WIGTN_LOGO로 줄 수 있다.")
    if a.standalone:
        html = standalone(head, body)
    else:
        html = head.rstrip() + "\n\n" + body.rstrip() + "\n"
    page.write_text(html, encoding="utf-8")
    print(f"작업 파일: {page}")

    font_ok = True
    if not a.no_font:
        font = out / "fonts" / FONT_NAME
        font_ok = fetch_font(font)
        if font_ok:
            files[f"fonts/{FONT_NAME}"] = str(font)
            print(f"글꼴: {font}")
    if files:
        if a.standalone:
            print("내보낼 때 글꼴과 그림을 파일 안에 넣는다: wigtn-html 스킬의 scripts/pack.py")
        else:
            print("첫 게시 때 files: " + json.dumps(files, ensure_ascii=False))
    if not font_ok:
        print("글꼴을 받지 못했다. 페이지는 시스템 글꼴로 보인다. 네트워크를 확인한 뒤 "
              "같은 폴더에서 글꼴만 다시 받으려면 index.html을 두고 이 스크립트의 fetch_font를 쓴다.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
