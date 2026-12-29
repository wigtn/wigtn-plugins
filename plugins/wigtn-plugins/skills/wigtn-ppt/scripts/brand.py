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
def _decode(data: bytes):
    """8비트 RGB/RGBA PNG → (폭, 높이, 채널 수, 행 목록). 픽셀 행이 모자라면 BadPng."""
    if not data.startswith(PNG_SIG):
        raise BadPng("PNG가 아니다")
    pos, idat, head, ended = 8, [], None, False
    while pos + 12 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + size]
        crc = data[pos + 8 + size:pos + 12 + size]
        if len(body) != size or len(crc) != 4 or struct.unpack(">I", crc)[0] != zlib.crc32(kind + body):
            raise BadPng("파일이 잘렸거나 손상됐다")
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            ended = True
            break
        pos += 12 + size
    if not head or not ended:
        raise BadPng("파일이 잘렸다")
    width, height, depth, color, _, _, interlace = head
    channels = {2: 3, 6: 4}.get(color)
    if depth != 8 or channels is None or interlace:
        raise BadPng("8비트 RGB/RGBA, 비월 없는 PNG만 쓴다")
    try:
        raw = zlib.decompress(b"".join(idat))
    except zlib.error as exc:
        raise BadPng("픽셀 데이터가 손상됐다") from exc
    stride = width * channels
    if len(raw) != (stride + 1) * height:
        raise BadPng("픽셀 행이 모자란다")
    rows, prev = [], bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        mode, row = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        if mode == 1:
            for i in range(channels, stride):
                row[i] = (row[i] + row[i - channels]) & 255
        elif mode == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 255
        elif mode == 3:
            for i in range(stride):
                left = row[i - channels] if i >= channels else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 255
        elif mode == 4:
            for i in range(stride):
                a = row[i - channels] if i >= channels else 0
                b, c = prev[i], prev[i - channels] if i >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        elif mode != 0:
            raise BadPng("알 수 없는 필터")
        rows.append(row)
        prev = row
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
