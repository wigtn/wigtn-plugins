#!/usr/bin/env python3
"""로고 찾기·다듬기 회귀 테스트. 실제 로고는 팀 전용이라 쓰지 않고 그림을 만들어 쓴다.

실행: python3 .github/scripts/test_brand.py
"""
import os
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "plugins" / "wigtn-plugins" / "skills"
SCRIPT = SKILLS / "wigtn-ppt" / "scripts" / "brand.py"
sys.path.insert(0, str(SCRIPT.parent))
import brand  # noqa: E402

failed = 0


def ok(cond, name):
    global failed
    failed += not cond
    print(f"  {'ok  ' if cond else 'FAIL'} {name}")


def canvas(w, h, box, mode=0):
    """box 안만 불투명한 RGBA PNG. mode는 모든 행에 쓰는 PNG 필터."""
    x0, y0, x1, y1 = box
    rows = [bytearray(b"".join(bytes((30, 30, 40 + x % 7, 255)) if x0 <= x < x1 and y0 <= y < y1 else b"\0\0\0\0"
                               for x in range(w))) for y in range(h)]
    if not mode:
        return brand._encode(w, h, 4, rows)
    raw, prev = b"", bytearray(w * 4)
    for row in rows:
        out = bytearray()
        for i, v in enumerate(row):
            a, b, c = (row[i - 4], prev[i], prev[i - 4]) if i >= 4 else (0, prev[i], 0)
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            paeth = a if pa <= pb and pa <= pc else b if pb <= pc else c
            out.append((v - {1: a, 2: b, 3: (a + b) >> 1, 4: paeth}[mode]) & 255)
        raw += bytes([mode]) + out
        prev = row
    head = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    chunk = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    return brand.PNG_SIG + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def bad(data):
    try:
        brand.trim(data)
        return False
    except brand.BadPng:
        return True


def run(args, env):
    return subprocess.run([sys.executable, *map(str, args)], env={**os.environ, **env}, capture_output=True, text=True)


logo = canvas(80, 40, (10, 12, 70, 27))
w, h, _, rows = brand._decode(brand.trim(logo))
ok((w, h) == (60, 15), "투명한 여백을 자른다")
ok(all(r[3::4] == b"\xff" * 60 for r in rows), "그림 내용은 남긴다")
for mode in (1, 2, 3, 4):
    ok(brand._decode(canvas(80, 40, (10, 12, 70, 27), mode))[3] == brand._decode(logo)[3], f"PNG 필터 {mode}를 푼다")
ok(brand.trim(brand.trim(logo)) == brand.trim(logo), "이미 자른 그림은 그대로 둔다")
ok(bad(logo[:-30]), "잘린 파일을 거부한다")
ok(bad(logo[:60] + b"\xff" + logo[61:]), "손상된 파일을 거부한다")
ok(bad(b"<svg/>"), "PNG가 아닌 파일을 거부한다")
ok(bad(canvas(8, 8, (0, 0, 0, 0))), "전부 투명한 그림을 거부한다")

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    src, home = tmp / "drive" / "wordmark", tmp / "home"
    src.mkdir(parents=True)
    (src / "WIGTN_LOGO_NAVY.png").write_bytes(logo)
    (src / "WIGTN_LOGO_WIHTE.png").write_bytes(logo)  # 드라이브의 실제 파일명
    (src / "other.png").write_bytes(logo)
    env = {"WIGTN_BRAND_DIR": str(home)}
    got = run([SCRIPT, "install", tmp / "drive"], env)
    ok(got.returncode == 0, "폴더에서 설치한다")
    ok({p.name for p in home.iterdir()} == {"WIGTN_LOGO_NAVY.png", "WIGTN_LOGO_WHITE.png"},
       "WIHTE를 WHITE로 바로잡고 모르는 파일은 건너뛴다")
    ok(run([SCRIPT, "install", src / "other.png"], env).returncode == 1, "모르는 파일을 직접 주면 실패를 알린다")

    start = SKILLS / "wigtn-artifact" / "scripts" / "start.py"
    deck = SKILLS / "wigtn-html" / "scripts" / "deck.py"
    for name, cmd in (("문서", [start, "guide"]), ("HTML 발표", [deck])):
        out = tmp / f"with-{len(name)}"
        run([*cmd, out, "--no-font"], env)
        page = (out / "index.html").read_text(encoding="utf-8")
        ok('src="brand/wigtn-logo.png"' in page and (out / "brand" / "wigtn-logo.png").is_file(), f"{name}: 로고 파일을 넣는다")
        ok("{{로고}}" not in page, f"{name}: 채우지 않은 로고 자리가 없다")
        if not any((d / "WIGTN_LOGO_NAVY.png").is_file() for d in brand.search_dirs()[1:]):
            out = tmp / f"without-{len(name)}"
            got = run([*cmd, out, "--no-font"], {"WIGTN_BRAND_DIR": str(tmp / "none")})
            ok("wigtn-dot" in (out / "index.html").read_text(encoding="utf-8").split("</style>")[-1] and "install" in got.stderr,
               f"{name}: 없으면 워드마크를 넣고 설치 명령을 알린다")
    broken = tmp / "broken.png"
    broken.write_bytes(logo[:-30])
    ok(run([start, "guide", tmp / "x", "--no-font", "--logo", broken], env).returncode != 0, "직접 준 로고가 깨졌으면 멈춘다")

print(f"\n{'실패 ' + str(failed) + '건' if failed else '모두 통과'}")
sys.exit(1 if failed else 0)
