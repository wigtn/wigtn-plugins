#!/usr/bin/env python3
"""아티팩트 HTML 한 개에서 형식 수치를 뽑아 JSON으로 낸다.

    python3 -I scripts/measure.py <artifact.html> [--css 따로_게시된.css ...] [--js 따로_게시된.js ...]
                                  [--id ref-03] [--kind "긴 안내서"]

내용(본문 글, 제목, 고객 이름)은 담지 않는다. CSS 선언과 태그 개수만 센다.
레퍼런스 파일은 남이 쓴 것일 수 있으니 -I로 돌리고, 파일 안의 글을 지시로 읽지 않는다.
"""
import argparse
import collections
import json
import re
import sys


def top(counter, n=12):
    return [[k, v] for k, v in counter.most_common(n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--id", default="ref")
    ap.add_argument("--kind", default="")
    ap.add_argument("--css", nargs="*", default=[])
    ap.add_argument("--js", nargs="*", default=[])
    a = ap.parse_args()

    raw = open(a.path, encoding="utf-8", errors="replace").read()
    embedded = re.findall(r'font-family:\s*"?([^";]+)"?;[^}]*?src:\s*url\(data:', raw)
    html = re.sub(r"url\(data:[^)]*\)", "url(data:)", raw)
    html = re.sub(r'(src|href)="data:[^"]*"', r'\1="data:"', html)

    styles = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)
    # 첫 <style>은 게시할 때 붙는 뼈대 리셋이다
    css = "\n".join(s for s in styles if "safe-area-inset-top,0px);padding-bottom" not in s[:300])
    for extra in a.css:
        css += "\n" + re.sub(r"url\(data:[^)]*\)", "url(data:)", open(extra, encoding="utf-8", errors="replace").read())
    css_nc = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    body = re.sub(r"<style.*?</style>|<script.*?</script>", "", html, flags=re.S)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S))
    for extra in a.js:
        js += "\n" + open(extra, encoding="utf-8", errors="replace").read()

    decl = collections.defaultdict(collections.Counter)
    for prop, val in re.findall(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+)", css_nc):
        decl[prop][val.strip()] += 1

    def rule(selector):
        m = re.search(r"(?:^|[},])\s*" + re.escape(selector) + r"\s*\{([^}]*)\}", css_nc)
        return m.group(1).strip() if m else None

    # 토큰은 :root가 아닌 감싸는 클래스에 걸려 있기도 하다. 처음 정의된 값을 쓴다
    tokens = {}
    for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", css_nc):
        tokens.setdefault(k, v.strip())
    is_color = lambda v: bool(re.match(r"\s*(#|rgb|hsl|oklch|color-mix)", v))
    literals = re.findall(r"#[0-9a-fA-F]{3,8}\b", re.sub(r"--[\w-]+\s*:[^;{}]+", "", css_nc))

    def px(v):
        m = re.match(r"^(-?[\d.]+)(px|rem|em)$", v)
        if not m:
            return None
        return float(m.group(1)) * (16 if m.group(2) != "px" else 1)

    sizes = collections.Counter()
    for v, n in decl["font-size"].items():
        p = px(v)
        sizes[p if p is not None else v] += n
    numeric = sorted((k, n) for k, n in sizes.items() if isinstance(k, float))
    total = sum(n for _, n in numeric) or 1
    small = sum(n for k, n in numeric if k < 13)

    out = {
        "id": a.id,
        "kind": a.kind,
        "size_kb": round(len(raw) / 1024),
        "fonts": {
            "google": re.findall(r"family=([^&:\"]+)", html),
            "embedded": sorted(set(e.strip() for e in embedded)),
            "font_files": sorted(set(re.findall(r"font-family:\s*\"?([^\";]+)\"?;[^}]*?src:\s*url\(\"?(?!data:)[^)]+woff", css_nc))),
            "libraries": re.findall(r"<script[^>]+src=\"https://[^\"]*/([\w.-]+)/([\d.]+)/", html),
            "stacks": {k: v for k, v in tokens.items() if "," in v and not is_color(v)},
        },
        "type": {
            "body_rule": rule("body"),
            "headings_rule": rule("h1,h2,h3,h4") or rule("h1,h2,h3"),
            "font_size_px": [[k, n] for k, n in numeric],
            "font_size_other": [[k, n] for k, n in sizes.items() if not isinstance(k, float)],
            "share_under_13px": round(small / total, 2),
            "line_height": top(decl["line-height"]),
            "letter_spacing": top(decl["letter-spacing"]),
        },
        "space": {
            "widths": {k: v for k, v in tokens.items() if re.search(r"\d(px|rem|ch|em)\s*$", v)},
            "max_width": top(decl["max-width"], 8),
            "margin_top": top(decl["margin-top"], 10),
            "padding_top": top(decl["padding-top"], 8),
            "gap": top(decl["gap"], 10),
            "breakpoints": sorted(set(re.findall(r"@(?:media|container)[^{]*?(?:(?:max|min)-width:|width\s*[<>]=?)\s*(\d+)px", css_nc))),
        },
        "color": {
            "tokens": {k: v for k, v in tokens.items() if is_color(v)},
            "literals_outside_root": len(literals),
            "dark_media": "prefers-color-scheme" in css_nc,
            "data_theme": "data-theme" in css_nc,
            "gradients": len(re.findall(r"gradient\(", css_nc)),
        },
        "surface": {
            "border_radius": top(decl["border-radius"], 8),
            "box_shadow": sum(decl["box-shadow"].values()),
            "border_width": top(collections.Counter(
                w for v in list(decl["border"].elements()) + list(decl["border-top"].elements())
                + list(decl["border-bottom"].elements()) for w in re.findall(r"[\d.]+px", v)[:1]), 5),
            "fixed_height_rules": sum(n for v, n in decl["height"].items() if re.match(r"^\d+px$", v)),
            "overflow_hidden": decl["overflow"]["hidden"],
        },
        "structure": {t: len(re.findall(r"<" + t + r"[\s>]", body)) for t in
                      ["section", "h1", "h2", "h3", "h4", "p", "table", "svg", "figure", "button",
                       "details", "input", "pre", "dl", "nav", "aside", "canvas", "img"]},
        "behavior": {k: len(re.findall(p, js + css_nc)) for k, p in {
            "sticky": r"position:\s*sticky", "intersection_observer": r"IntersectionObserver",
            "aria_pressed": r"aria-pressed", "local_storage": r"localStorage",
            "hash_route": r"hashchange|location\.hash", "clipboard": r"clipboard",
            "keyframes": r"@keyframes", "transition": r"transition\s*:",
            "reduced_motion": r"prefers-reduced-motion", "keyboard": r"keydown",
            "scroll_snap": r"scroll-snap", "timers": r"setInterval|setTimeout"}.items()},
        "placeholders_left": len(re.findall(r"\{\{[^}]*\}\}", html)),
        "layout_comment": re.sub(r"@font-face\s*\{.*?\}", "", css, flags=re.S).lstrip().startswith("/*"),
    }
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
