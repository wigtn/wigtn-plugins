#!/usr/bin/env python3
"""작업 파일을 혼자 열리는 HTML 한 개로 묶는다.

    python3 scripts/pack.py <작업 폴더>/index.html --out <내보낼 경로>.html [--full-font]

작업 파일은 글꼴과 그림을 옆 폴더에서 불러온다. 그대로 보내면 받는 쪽에서 글꼴이 빠진다.
이 스크립트는 글꼴과 그림을 파일 안에 넣는다. 글꼴은 페이지에 실제로 쓰인 글자만 남겨 줄인다
(2MB -> 보통 0.1~0.3MB). 줄이는 데 fonttools가 필요하다. python3에 없으면 uv로 받아 다시 실행한다.
둘 다 없으면 글꼴 전체를 넣고 그 사실을 알린다.

작업 파일은 고치지 않는다. 내용을 바꾸면 작업 파일을 고친 뒤 다시 돌린다.
"""
import argparse
import base64
import io
import mimetypes
import os
import pathlib
import re
import shutil
import subprocess
import sys

PINS = ["--with", "fonttools==4.68.0", "--with", "brotli==1.1.0"]
FONT_REF = re.compile(r'url\(\s*["\']?(fonts/[^"\')]+\.woff2)["\']?\s*\)')
ASSET_REF = re.compile(r'(<(?:img|source)\b[^>]*?\bsrc=)(["\'])([^"\']+)\2', re.I)
# 내용이 바뀌어도 깨지지 않게 늘 남기는 글자: ASCII와 자주 쓰는 문장 부호
KEEP = "".join(chr(c) for c in range(0x20, 0x7F)) + "·…‘’“”→←↑↓×÷±≤≥≠°㎡₩€£¥•–"


def have_fonttools():
    try:
        import fontTools.subset  # noqa: F401
        import brotli  # noqa: F401
        return True
    except ImportError:
        return False


def subset(font_bytes, chars):
    from fontTools import subset as ft
    opts = ft.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    font = ft.load_font(io.BytesIO(font_bytes), opts)
    s = ft.Subsetter(opts)
    s.populate(text=chars)
    s.subset(font)
    out = io.BytesIO()
    ft.save_font(font, out, opts)
    return out.getvalue()


def data_uri(data, mime):
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--out", required=True)
    ap.add_argument("--full-font", action="store_true", help="글꼴을 줄이지 않고 전체를 넣는다")
    a = ap.parse_args()

    page = pathlib.Path(a.page).expanduser().resolve()
    out = pathlib.Path(a.out).expanduser().resolve()
    if out == page:
        sys.exit("--out이 작업 파일과 같다. 작업 파일은 덮어쓰지 않는다.")
    html = page.read_text(encoding="utf-8")
    if "<!doctype" not in html[:200].lower():
        sys.exit("온전한 HTML 문서가 아니다. start.py --standalone 으로 만든 파일을 준다.")
    left = len(re.findall(r"\{\{[^{}]*\}\}", html))
    if left:
        sys.exit(f"채우지 않은 자리가 {left}곳 남았다({{{{...}}}}). 채운 뒤 다시 돌린다.")

    notes = []
    m = FONT_REF.search(html)
    if m:
        font_path = page.parent / m.group(1)
        if not font_path.is_file():
            notes.append(f"글꼴 파일이 없다: {font_path}. 시스템 글꼴로 보인다.")
        else:
            data = font_path.read_bytes()
            if not a.full_font:
                if not have_fonttools() and shutil.which("uv") and not os.environ.get("WIGTN_PACK_REEXEC"):
                    env = dict(os.environ, WIGTN_PACK_REEXEC="1")
                    cmd = ["uv", "run", "-q", "--no-project", *PINS, "python", __file__, *sys.argv[1:]]
                    sys.exit(subprocess.call(cmd, env=env))
                if have_fonttools():
                    text = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
                    chars = "".join(sorted(set(text) | set(KEEP)))
                    small = subset(data, chars)
                    notes.append(f"글꼴: 쓰인 글자 {len(chars)}자만 남김 ({len(data)//1024}KB -> {len(small)//1024}KB)")
                    data = small
                else:
                    notes.append("fonttools와 uv가 없어 글꼴 전체를 넣었다. 파일이 2MB쯤 커진다.")
            html = html.replace(m.group(0), f'url("{data_uri(data, "font/woff2")}")')

    def embed(match):
        src = match.group(3)
        if re.match(r"(?:[a-z][a-z0-9+.-]*:|//|#)", src, re.I):
            return match.group(0)
        f = (page.parent / src).resolve()
        if page.parent not in f.parents or not f.is_file():
            notes.append(f"넣지 못한 파일: {src}")
            return match.group(0)
        mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        notes.append(f"그림을 넣음: {src} ({f.stat().st_size//1024}KB)")
        return f"{match.group(1)}{match.group(2)}{data_uri(f.read_bytes(), mime)}{match.group(2)}"

    html = ASSET_REF.sub(embed, html)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    for n in notes:
        print(n)
    remote = sorted(set(re.findall(r'(?:href|src)="(https?://[^"/]+)', html)))
    if remote:
        print("네트워크가 있어야 불러오는 것: " + ", ".join(remote))
    print(f"내보냄: {out} ({out.stat().st_size//1024}KB)")


if __name__ == "__main__":
    main()
