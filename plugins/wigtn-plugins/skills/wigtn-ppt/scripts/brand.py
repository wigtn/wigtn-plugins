#!/usr/bin/env python3
"""WIGTN 로고 파일을 찾고, 다듬고, 이 컴퓨터에 설치한다. 표준 라이브러리만 쓴다.

    python3 brand.py status                     # 로고를 어디서 찾았는지, 무엇이 없는지
    python3 brand.py install <폴더|PNG> [...]   # ~/.config/wigtn/brand 에 설치 (여백을 잘라서)

로고는 팀 전용이라 이 공개 저장소에 없다. 플러그인 폴더 안에 두면 플러그인이 갱신될 때
사라진다. 그래서 홈 폴더의 고정 위치에 한 번만 설치하고 wigtn-ppt, wigtn-artifact, wigtn-html이
같은 파일을 쓴다.

팀 원본은 1600x800 투명 캔버스 한가운데에 글자가 304px 높이로 놓여 있다. 그대로 높이를 맞춰
넣으면 로고가 의도한 크기의 38%로 나온다. 쓰기 전에 반드시 trim()을 거친다.
"""

from __future__ import annotations

import os
import struct
import sys
import tempfile
import zlib
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
PNG_SIG = b"\x89PNG\r\n\x1a\n"

# 표준 이름 → 같은 그림으로 인정하는 이름. 팀 드라이브의 흰색 로고는 파일명이 WIHTE로 돼 있다.
NAMES = {
    "WIGTN_LOGO_NAVY.png": (),
    "WIGTN_LOGO_WHITE.png": ("WIGTN_LOGO_WIHTE.png",),
    "wigtn_mark_dark.png": (),
    "wigtn_mark_light.png": (),
    "wigtn_mark_purple.png": (),
}


class BadPng(ValueError):
    """읽을 수 없거나 온전하지 않은 PNG."""


def home_dir() -> Path:
    given = os.environ.get("WIGTN_BRAND_DIR")
    if given:
        return Path(given).expanduser()
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "wigtn" / "brand"


def search_dirs(extra=()) -> list:
    dirs = [*map(Path, extra), home_dir(), SKILL / "assets" / "logo"]
    if len(SKILL.parents) > 3:
        dirs.append(SKILL.parents[3] / "docs" / "images")  # 소스 저장소의 팀 로컬 폴더
    return dirs


def find(name: str, extra=()):
    """표준 이름으로 로고 파일을 찾는다. 없으면 None."""
    for folder in search_dirs(extra):
        for candidate in (name, *NAMES.get(name, ())):
            path = folder / candidate
            if path.is_file():
                return path
    return None


# ── PNG 읽기·쓰기 ────────────────────────────────────────────────────────
# 색 형식 → (표본 수, 쓸 수 있는 비트 깊이)
_KINDS = {0: (1, (1, 2, 4, 8, 16)), 2: (3, (8, 16)), 3: (1, (1, 2, 4, 8)), 4: (2, (8, 16)), 6: (4, (8, 16))}
_ADAM7 = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))


def _chunks(data: bytes):
    """CRC까지 맞는 청크를 IEND까지 모은다. (IHDR, PLTE, tRNS, 이어 붙인 IDAT)"""
    if not data.startswith(PNG_SIG):
        raise BadPng("PNG가 아니다")
    pos, idat, found = 8, [], {}
    while pos + 12 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        crc = data[pos + 8 + size:pos + 12 + size]
        if len(body) != size or len(crc) != 4 or struct.unpack(">I", crc)[0] != zlib.crc32(kind + body):
            raise BadPng("파일이 잘렸거나 손상됐다")
        if kind == b"IEND":
            if len(found.get(b"IHDR", b"")) != 13:
                break
            return found[b"IHDR"], found.get(b"PLTE"), found.get(b"tRNS"), b"".join(idat)
        if kind == b"IDAT":
            idat.append(body)
        elif kind in (b"IHDR", b"PLTE", b"tRNS"):
            found[kind] = body
        pos += 12 + size
    raise BadPng("파일이 잘렸다")


def _unfilter(raw: bytes, pos: int, stride: int, height: int, step: int):
    """필터를 푼 행 목록과 다음 위치. step은 왼쪽 픽셀까지의 바이트 수."""
    rows, prev = [], bytearray(stride)
    for _ in range(height):
        mode, row = raw[pos], bytearray(raw[pos + 1:pos + 1 + stride])
        pos += stride + 1
        if mode == 1:
            for i in range(step, stride):
                row[i] = (row[i] + row[i - step]) & 255
        elif mode == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 255
        elif mode == 3:
            for i in range(stride):
                left = row[i - step] if i >= step else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 255
        elif mode == 4:
            for i in range(stride):
                a = row[i - step] if i >= step else 0
                b, c = prev[i], prev[i - step] if i >= step else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        elif mode != 0:
            raise BadPng("알 수 없는 필터")
        rows.append(row)
        prev = row
    return rows, pos


def _to_pixels(color: int, depth: int, plte, trns):
    """(출력 채널 수, 행 하나를 8비트 RGB/RGBA로 바꾸는 함수)"""
    if color in (2, 6) and depth == 8 and trns is None:
        return (3 if color == 2 else 4), lambda row, width: row

    def samples(row, count):
        if depth == 8:
            return row[:count]
        if depth == 16:
            return struct.unpack(f">{count}H", row[:count * 2])
        mask, per = (1 << depth) - 1, 8 // depth
        return [(row[i // per] >> (8 - depth * (i % per + 1))) & mask for i in range(count)]

    if color == 3:
        if not plte or len(plte) % 3:
            raise BadPng("색상표가 없거나 손상됐다")
        alpha = trns or b""
        table = [plte[i * 3:i * 3 + 3] + (bytes((alpha[i] if i < len(alpha) else 255,)) if trns else b"")
                 for i in range(len(plte) // 3)]

        def indexed(row, width):
            try:
                return bytearray(b"".join([table[v] for v in samples(row, width)]))
            except IndexError:
                raise BadPng("색상표에 없는 색을 쓴다") from None
        return (4 if trns else 3), indexed

    count = _KINDS[color][0]
    top = (1 << depth) - 1
    key = None
    if trns is not None and color in (0, 2):
        if len(trns) != count * 2:
            raise BadPng("투명색 정보가 손상됐다")
        key = struct.unpack(f">{count}H", trns)
    has_alpha = color in (4, 6) or key is not None
    channels = 4 if has_alpha else 3

    def direct(row, width):
        vals = samples(row, width * count)
        small = vals if depth == 8 else bytes(v >> 8 for v in vals) if depth == 16 else bytes(v * 255 // top for v in vals)
        out = bytearray(width * channels)
        for c in range(3):
            out[c::channels] = small[(c if color in (2, 6) else 0)::count]
        if color in (4, 6):
            # 16비트 알파는 8비트로 줄이면 0이 되는 옅은 값이 있다. 투명으로 잘리지 않게 1로 남긴다
            out[3::4] = bytes(a or (1 if v else 0) for a, v in zip(small[count - 1::count], vals[count - 1::count]))
        elif key is not None:
            out[3::4] = bytes(0 if tuple(vals[i:i + count]) == key else 255 for i in range(0, width * count, count))
        return out
    return channels, direct


def _decode(data: bytes):
    """PNG → (폭, 높이, 채널 수 3|4, 8비트 행 목록). 색상표·회색·16비트·비월 PNG도 읽는다. 온전하지 않으면 BadPng."""
    head, plte, trns, idat = _chunks(data)
    width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", head)
    if not width or not height or color not in _KINDS or depth not in _KINDS[color][1] or interlace > 1:
        raise BadPng("PNG 머리글이 규격에 맞지 않는다")
    channels, convert = _to_pixels(color, depth, plte, trns)
    bits = _KINDS[color][0] * depth
    passes = []
    for x0, y0, dx, dy in _ADAM7 if interlace else ((0, 0, 1, 1),):
        w, h = (width - x0 + dx - 1) // dx, (height - y0 + dy - 1) // dy
        if w > 0 and h > 0:
            passes.append((x0, y0, dx, dy, w, h, (w * bits + 7) // 8))
    try:
        raw = zlib.decompress(idat)
    except zlib.error as exc:
        raise BadPng("픽셀 데이터가 손상됐다") from exc
    if len(raw) != sum((stride + 1) * h for *_, h, stride in passes):
        raise BadPng("픽셀 행의 길이가 맞지 않는다")
    rows, pos = [bytearray(width * channels) for _ in range(height)] if interlace else [], 0
    for x0, y0, dx, dy, w, h, stride in passes:
        part, pos = _unfilter(raw, pos, stride, h, max(1, bits // 8))
        if not interlace:
            rows = [convert(row, w) for row in part]
            break
        for n, row in enumerate(part):
            pixels, out = convert(row, w), rows[y0 + n * dy]
            for c in range(channels):
                out[x0 * channels + c::dx * channels] = pixels[c::channels]
    return width, height, channels, rows


def _encode(width: int, height: int, channels: int, rows) -> bytes:
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    head = struct.pack(">IIBBBBB", width, height, 8, 6 if channels == 4 else 2, 0, 0, 0)
    raw = b"".join(b"\0" + bytes(r) for r in rows)
    return PNG_SIG + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def trim(data: bytes) -> bytes:
    """투명한 바깥 여백을 자른 PNG. 불투명한 그림은 그대로 돌려준다. 색과 비율은 바꾸지 않는다."""
    width, height, channels, rows = _decode(data)
    if channels != 4:
        return data
    ys = [y for y, row in enumerate(rows) if any(row[3::4])]
    if not ys:
        raise BadPng("전부 투명한 그림이다")
    top, bottom = ys[0], ys[-1] + 1
    left, right = width, 0
    for row in rows[top:bottom]:
        alpha = row[3::4]
        first = next((i for i, a in enumerate(alpha) if a), None)
        if first is None:
            continue
        left = min(left, first)
        right = max(right, width - next(i for i, a in enumerate(reversed(alpha)) if a))
    if (left, top, right, bottom) == (0, 0, width, height):
        return data
    return _encode(right - left, bottom - top, 4, [row[left * 4:right * 4] for row in rows[top:bottom]])


def place(src: Path, dest: Path) -> Path:
    """src를 다듬어 dest에 쓴다. 도중에 실패하면 dest를 남기지 않는다."""
    data = trim(Path(src).read_bytes())
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=dest.parent, prefix=".logo-", suffix=".part")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(name, 0o644)
        os.replace(name, dest)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise
    return dest


def valid(path: Path) -> bool:
    try:
        _decode(Path(path).read_bytes())
        return True
    except (OSError, BadPng):
        return False


# ── 명령 ─────────────────────────────────────────────────────────────────
def install(sources) -> int:
    alias = {a.lower(): std for std, names in NAMES.items() for a in (std, *names)}
    done, failed = [], 0
    for source in sources:
        source = Path(source).expanduser()
        files = sorted(source.rglob("*.png")) if source.is_dir() else [source]
        for path in files:
            std = alias.get(path.name.lower())
            if not std:
                if not source.is_dir():
                    print(f"모르는 파일 이름: {path.name} (쓸 수 있는 이름: {', '.join(NAMES)})", file=sys.stderr)
                    failed += 1
                continue
            try:
                done.append(place(path, home_dir() / std))
            except (OSError, BadPng) as exc:
                print(f"설치하지 못함: {path} ({exc})", file=sys.stderr)
                failed += 1
    for path in done:
        print(f"설치: {path}")
    if not done:
        print("설치한 로고가 없다.", file=sys.stderr)
    return 0 if done and not failed else 1


def status() -> int:
    missing = 0
    for name in NAMES:
        path = find(name)
        ok = path is not None and valid(path)
        missing += not ok
        print(f"{'있음' if ok else '손상' if path else '없음'}  {name}" + (f"  {path}" if path else ""))
    if missing:
        print(f"설치: python3 {Path(__file__).resolve()} install <로고를 내려받은 폴더>")
    return 1 if missing else 0


def main(argv) -> int:
    if argv[:1] == ["status"] and len(argv) == 1:
        return status()
    if argv[:1] == ["install"] and len(argv) > 1:
        return install(argv[1:])
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
