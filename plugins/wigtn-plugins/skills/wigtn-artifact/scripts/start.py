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
찾지 못하면 wigtn-ppt/references/brand.md의 CSS 워드마크를 넣는다. brand/wigtn-logo.png가 이미 있으면
덮어쓰지 않는다. --logo나 WIGTN_LOGO로 준 파일을 온전한 PNG로 만들 수 없으면 멈춘다. 자동으로 찾은
파일이면 워드마크로 넘어간다.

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
import zlib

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
PNG_SIG = b"\x89PNG\r\n\x1a\n"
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
    """(경로, 명시 여부)를 돌려준다. --logo와 WIGTN_LOGO는 명시 입력이라 파일이 없으면 멈춘다."""
    for value, name in ((given, "--logo"), (os.environ.get("WIGTN_LOGO"), "WIGTN_LOGO")):
        if value:
            path = pathlib.Path(value).expanduser()
            if not path.is_file():
                sys.exit(f"{name}로 준 로고 파일이 없다: {path}")
            return path, True
    # 팀 로컬 위치(둘 다 gitignore). wigtn-ppt와 같은 파일을 쓴다
    found = [SKILL.parent / "wigtn-ppt" / "assets" / "logo" / LOGO_NAME]
    if len(SKILL.parents) > 3:
        found.append(SKILL.parents[3] / "docs" / "images" / LOGO_NAME)
    return next(((p, False) for p in found if p.is_file()), (None, False))


def png_ok(path):
    """표준 라이브러리만으로 온전한 PNG인지 본다: 서명, 첫 chunk IHDR, chunk마다 CRC, IDAT 압축 해제, 끝의 IEND."""
    try:
        data = pathlib.Path(path).read_bytes()
    except OSError:
        return False
    if not data.startswith(PNG_SIG):
        return False
    pos, idat = len(PNG_SIG), []
    while pos + 12 <= len(data):
        size = int.from_bytes(data[pos:pos + 4], "big")
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + size]
        crc = data[pos + 8 + size:pos + 12 + size]
        if len(body) != size or len(crc) != 4 or zlib.crc32(kind + body) != int.from_bytes(crc, "big"):
            return False
        if pos == len(PNG_SIG) and (kind != b"IHDR" or size != 13 or not int.from_bytes(body[:4], "big")
                                    or not int.from_bytes(body[4:8], "big")):
            return False
        if kind == b"IDAT":
            idat.append(body)
        if kind == b"IEND":
            try:
                zlib.decompress(b"".join(idat))
            except zlib.error:
                return False
            return bool(idat)
        pos += 12 + size
    return False


def place_logo(src, dest):
    """여백을 잘라 폭 LOGO_WIDTH로 줄인 PNG를 dest에 쓴다. Pillow를 쓰고 없으면 magick을 쓴다. 둘 다 없으면
    온전한 PNG일 때만 그대로 복사한다. 결과는 "trimmed", "copied", 쓸 수 없으면 None이고 그때 dest는 만들지 않는다."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    status = None
    try:
        try:
            from PIL import Image
        except ImportError:
            Image = None
        magick = shutil.which("magick")
        if Image is not None:
            try:
                with Image.open(src) as im:
                    im = im.convert("RGBA")  # 여기서 그림을 끝까지 읽는다. 손상된 파일은 여기서 실패한다
                    box = im.getchannel("A").getbbox()
                    if box:
                        im = im.crop(box)
                    if im.width > LOGO_WIDTH:
                        im = im.resize((LOGO_WIDTH, round(im.height * LOGO_WIDTH / im.width)), Image.LANCZOS)
                    im.save(part, format="PNG", optimize=True)
                status = "trimmed"
            except Exception as e:
                print(f"  Pillow가 로고를 읽지 못함: {e}", file=sys.stderr)
        elif magick:
            done = subprocess.run([magick, str(src), "-trim", "+repage", "-resize", f"{LOGO_WIDTH}x>", f"PNG:{part}"],
                                  capture_output=True)
            if done.returncode == 0:
                status = "trimmed"
            else:
                print(f"  magick이 로고를 읽지 못함: {done.stderr.decode(errors='replace').strip()[:200]}", file=sys.stderr)
        elif png_ok(src):
            shutil.copyfile(src, part)
            status = "copied"
        if status and png_ok(part):
            os.replace(part, dest)
            return status
        return None
    finally:
        part.unlink(missing_ok=True)
        try:
            dest.parent.rmdir()  # 비어 있을 때만 지워진다
        except OSError:
            pass


def use_logo(a, out):
    """{{로고}} 자리에 넣을 HTML과 게시할 로고 파일(없으면 None)."""
    dest = out / LOGO_OUT
    src, explicit = find_logo(a.logo)
    if dest.exists():
        if explicit:
            sys.exit(f"이미 있다: {dest}. 덮어쓰지 않는다. 다른 폴더를 주거나 그 파일을 지운 뒤 다시 실행한다.")
        if png_ok(dest):
            print(f"로고: 이미 있는 {dest}를 그대로 쓴다. 덮어쓰지 않았다.")
            return LOGO_IMG, dest
        print(f"로고: {dest}가 이미 있지만 온전한 PNG가 아니다. 덮어쓰지 않고 워드마크(WIGTn.)를 넣었다.", file=sys.stderr)
        return WORDMARK, None
    if src is None:
        print("로고 파일을 찾지 못해 워드마크(WIGTn.)를 넣었다. 로고는 --logo나 WIGTN_LOGO로 줄 수 있다.")
        return WORDMARK, None
    status = place_logo(src, dest)
    if status is None:
        if explicit:
            sys.exit(f"로고를 PNG로 만들 수 없다: {src}. 온전한 PNG를 주거나 Pillow나 magick을 설치한다.")
        print(f"로고 파일을 쓸 수 없어 워드마크(WIGTn.)를 넣었다: {src}", file=sys.stderr)
        return WORDMARK, None
    print(f"로고: {dest}")
    if status == "copied":
        print("  Pillow와 magick이 없어 여백을 자르지 않고 복사했다. 여백 없는 로고 파일로 바꿔 넣는다.", file=sys.stderr)
    return LOGO_IMG, dest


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
        logo_html, logo_file = use_logo(a, out)
        body = body.replace("{{로고}}", logo_html)
        if logo_file:
            files[LOGO_OUT] = str(logo_file)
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
