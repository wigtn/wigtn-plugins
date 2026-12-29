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


def faint(edge_only):
    """16비트 알파가 8비트로 줄이면 0이 되는 로고. edge_only면 바깥 1px 테두리만 옅다."""
    chunk = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    raw = b""
    for y in range(40):
        raw += b"\0"
        for x in range(80):
            inside = 10 <= x < 70 and 12 <= y < 27
            edge = inside and (x in (10, 69) or y in (12, 26))
            a = 0 if not inside else 200 if edge or not edge_only else 65535
            raw += struct.pack(">4H", *((7710, 7710, 10280) if a else (0, 0, 0)), a)
    head = struct.pack(">IIBBBBB", 80, 40, 16, 6, 0, 0, 0)
    return brand.PNG_SIG + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def variant(kind):
    if kind.startswith("옅은"):
        return faint(kind == "옅은 가장자리")
    return _variant(kind)


def _variant(kind):
    """60x15 로고를 80x40 캔버스에 놓은 PNG를 색상표·16비트·비월 형식으로 만든다. 반투명 픽셀도 하나 둔다."""
    def alpha(x, y):
        return 0 if not (10 <= x < 70 and 12 <= y < 27) else 128 if (x, y) == (10, 12) else 255
    chunk = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    w, h, extra, passes = 80, 40, b"", [(0, 0, 1, 1)]
    if kind == "색상표":  # 4비트, 색 0은 투명, 1은 불투명, 2는 반투명
        depth, color = 4, 3
        extra = chunk(b"PLTE", bytes((0, 0, 0, 30, 30, 40, 30, 30, 40))) + chunk(b"tRNS", bytes((0, 255, 128)))
        index = {0: 0, 255: 1, 128: 2}
        def line(xs, y):
            v = [index[alpha(x, y)] for x in xs]
            v += [0] * (len(v) % 2)
            return bytes(v[i] << 4 | v[i + 1] for i in range(0, len(v), 2))
    else:
        depth, color = (16, 6) if kind == "16비트" else (8, 6)
        def line(xs, y):
            out = b""
            for x in xs:
                a = alpha(x, y)
                px = (30, 30, 40, a) if a else (0, 0, 0, 0)
                out += b"".join(bytes((v, v)) for v in px) if depth == 16 else bytes(px)
            return out
        if kind == "비월":
            passes = [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)]
    raw = b"".join(b"\0" + line(range(x0, w, dx), y) for x0, y0, dx, dy in passes for y in range(y0, h, dy))
    head = struct.pack(">IIBBBBB", w, h, depth, color, 0, 0, int(kind == "비월"))
    return brand.PNG_SIG + chunk(b"IHDR", head) + extra + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


VARIANTS = ("색상표", "16비트", "비월")
FAINT = ("옅은 가장자리", "옅은 전체")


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
for kind in VARIANTS:
    w, h, ch, rows = brand._decode(brand.trim(variant(kind)))
    ok((w, h, ch) == (60, 15, 4) and bytes(rows[0][:8]) == bytes((30, 30, 40, 128, 30, 30, 40, 255))
       and all(r[3::4] == b"\xff" * 60 for r in rows[1:]), f"{kind} PNG의 색과 투명도를 읽고 여백을 자른다")
    ok(bad(variant(kind)[:-30]), f"잘린 {kind} PNG를 거부한다")
for kind in FAINT:
    w, h, _, rows = brand._decode(brand.trim(variant(kind)))
    ok((w, h) == (60, 15) and all(rows[0][3::4]), f"16비트 {kind}: 원본 알파로 여백을 판정한다")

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
    for n, kind in enumerate(VARIANTS + FAINT):
        given, auto = tmp / f"given-{n}.png", tmp / f"auto-{n}"
        auto.mkdir()
        for path in (given, auto / "WIGTN_LOGO_NAVY.png"):
            path.write_bytes(variant(kind))
        for name, cmd in (("문서", [start, "guide"]), ("HTML 발표", [deck])):
            for how, extra in (("직접 준", {"WIGTN_LOGO": str(given), "WIGTN_BRAND_DIR": str(tmp / "none")}),
                               ("자동으로 찾은", {"WIGTN_BRAND_DIR": str(auto)})):
                out = tmp / f"v{n}-{len(name)}-{len(how)}"
                got = run([*cmd, out, "--no-font"], extra)
                logo_file = out / "brand" / "wigtn-logo.png"
                ok(got.returncode == 0 and logo_file.is_file() and brand._decode(logo_file.read_bytes())[:2] == (60, 15)
                   and 'src="brand/wigtn-logo.png"' in (out / "index.html").read_text(encoding="utf-8"),
                   f"{name}: {how} {kind} 로고를 넣는다")
    broken = tmp / "broken.png"
    broken.write_bytes(logo[:-30])
    ok(run([start, "guide", tmp / "x", "--no-font", "--logo", broken], env).returncode != 0, "직접 준 로고가 깨졌으면 멈춘다")

print(f"\n{'실패 ' + str(failed) + '건' if failed else '모두 통과'}")
sys.exit(1 if failed else 0)
