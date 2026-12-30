#!/usr/bin/env python3
"""웹 페이지를 찍어 장표에 넣을 그림 파일로 만든다.

    python3 scripts/shot.py <주소> --out <작업 폴더>/img/<이름>.png
                            [--width 1280] [--height 900] [--crop x,y,w,h] [--wait 4000]

헤드리스 Chrome으로 페이지 위쪽을 찍는다. 만든 장표를 확인할 때는 file:// 주소를 준다. --crop은 찍은 그림에서 쓸 부분만 잘라 낸다(CSS px 기준,
그림은 2배 해상도로 저장된다). 스크롤해야 보이는 곳은 --height를 키워 길게 찍은 뒤 잘라 낸다.
로그인해야 보이는 페이지와 결제해야 보이는 글은 찍지 않는다. 찍은 그림을 고쳐 그리지 않는다.
"""
import argparse
import datetime
import os
import pathlib
import shutil
import subprocess
import sys

CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    *(str(pathlib.Path(os.environ[v]) / exe) for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")
      if os.environ.get(v) for exe in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")),
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge",
]


def find_chrome():
    for c in CANDIDATES:
        if pathlib.Path(c).is_file():
            return c
        found = shutil.which(c)
        if found:
            return found
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--crop", help="x,y,w,h (CSS px)")
    ap.add_argument("--wait", type=int, default=4000, help="페이지가 그려지기를 기다리는 시간(ms)")
    a = ap.parse_args()

    local = a.url.startswith("file://")
    if not local and not a.url.startswith(("http://", "https://")):
        sys.exit("주소는 http://, https://, file:// 가운데 하나로 시작해야 한다.")
    chrome = find_chrome()
    if not chrome:
        sys.exit("Chrome이나 Chromium을 찾지 못했다. 설치한 뒤 다시 돌리거나, 직접 찍은 그림을 img/ 에 넣는다.")
    out = pathlib.Path(a.out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
           "--blink-settings=preferredColorScheme=1",  # 밝은 화면으로 찍는다. 장표가 light 하나라서다
           f"--window-size={a.width},{a.height}", f"--virtual-time-budget={a.wait}", f"--screenshot={out}", a.url]
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    except subprocess.TimeoutExpired:
        sys.exit("페이지를 여는 데 90초가 넘었다. 주소를 확인하거나 --wait를 줄인다.")
    if not out.is_file() or out.stat().st_size < 2000:
        sys.exit("그림이 만들어지지 않았다. 주소가 열리는지 확인한다.")

    if a.crop:
        try:
            from PIL import Image
        except ImportError:
            sys.exit("--crop에는 Pillow가 필요하다. `python3 -m pip install pillow` 뒤 다시 돌리거나 --crop 없이 찍는다.")
        x, y, w, h = (int(v) * 2 for v in a.crop.split(","))
        im = Image.open(out)
        im.crop((x, y, min(x + w, im.width), min(y + h, im.height))).save(out)

    size = ""
    try:
        from PIL import Image
        im = Image.open(out)
        size = f", {im.width // 2}×{im.height // 2}px"
    except ImportError:
        pass
    print(f"찍음: {out} ({out.stat().st_size // 1024}KB{size})")
    if local:
        return
    today = datetime.date.today().isoformat()
    print(f"출처 줄에 적을 것: {a.url} ({today} 확인)")
    print("그림을 Read로 열어 쓸 부분이 찍혔는지 본다. 쿠키 안내나 로그인 창이 가렸으면 쓰지 않는다.")


if __name__ == "__main__":
    main()
