#!/usr/bin/env python3
"""PRD 마크다운을 Word 문서(.docx)로 바꾼다. Google Docs에 올리면 그대로 열린다.

    python3 scripts/prd_docx.py <PRD.md> --out <PRD.docx>

제목은 Heading 스타일로, 표는 표로, 목록은 목록 스타일로 들어간다. 그래서 Google Docs나 Word에서
개요 보기와 자동 목차를 쓸 수 있다. Mermaid 블록은 그림으로 바꾸지 못한다. 원문을 코드 칸으로
넣고 그 위에 한 줄로 알린다. python-docx가 필요하다. python3에 없으면 uv로 받아 스스로 다시 실행한다.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

PINS = ["--with", "python-docx==1.1.2"]
FONT_LATIN = "Arial"
FONT_KO = "Malgun Gothic"
FONT_MONO = "Consolas"


def ensure_docx():
    try:
        import docx  # noqa: F401
        return
    except ImportError:
        pass
    if shutil.which("uv") and not os.environ.get("WIGTN_PRD_DOCX_REEXEC"):
        env = dict(os.environ, WIGTN_PRD_DOCX_REEXEC="1")
        sys.exit(subprocess.call(["uv", "run", "-q", "--no-project", *PINS, "python", __file__, *sys.argv[1:]], env=env))
    sys.exit("python-docx가 없다. `brew install uv` 또는 `python3 -m pip install python-docx==1.1.2` 뒤 다시 돌린다.")


INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def add_inline(par, text, mono_size=None):
    from docx.shared import Pt
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            r = par.add_run(part[1:-1])
            set_font(r, FONT_MONO, FONT_KO)
            if mono_size:
                r.font.size = Pt(mono_size)
        elif part.startswith("["):
            m = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part)
            par.add_run(f"{m.group(1)} ({m.group(2)})" if m.group(1) != m.group(2) else m.group(2))
        else:
            par.add_run(part)


def set_font(run_or_style, latin, east):
    from docx.oxml.ns import qn
    run_or_style.font.name = latin
    rpr = run_or_style.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(fonts)
    fonts.set(qn("w:eastAsia"), east)
    fonts.set(qn("w:ascii"), latin)
    fonts.set(qn("w:hAnsi"), latin)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def repeat_header(row):
    from docx.oxml.ns import qn
    trpr = row._tr.get_or_add_trPr()
    el = trpr.makeelement(qn("w:tblHeader"), {qn("w:val"): "true"})
    trpr.append(el)


def build(md, out):
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.5))
    normal = doc.styles["Normal"]
    set_font(normal, FONT_LATIN, FONT_KO)
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    for lvl, size in ((1, 20), (2, 15), (3, 12.5), (4, 11)):
        st = doc.styles[f"Heading {lvl}"]
        set_font(st, FONT_LATIN, FONT_KO)
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0x1E, 0x1E, 0x28)
        st.paragraph_format.space_before = Pt(18 if lvl <= 2 else 12)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True

    lines = md.splitlines()
    i, stats = 0, {"headings": 0, "tables": 0, "code": 0, "mermaid": 0}
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("```"):
            lang = s[3:].strip()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            if lang == "mermaid":
                stats["mermaid"] += 1
                p = doc.add_paragraph()
                r = p.add_run("아래는 흐름 그림의 원문(Mermaid)이다. 그림으로 보려면 마크다운 원본이나 Mermaid를 그려 주는 도구에서 연다.")
                r.italic = True
                r.font.size = Pt(9)
            stats["code"] += 1
            t = doc.add_table(rows=1, cols=1)
            t.style = "Table Grid"
            cell = t.rows[0].cells[0]
            cell.paragraphs[0].paragraph_format.line_spacing = 1.2
            for k, bl in enumerate(block):
                p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.2
                r = p.add_run(bl if bl else " ")
                set_font(r, FONT_MONO, FONT_KO)
                r.font.size = Pt(9)
            doc.add_paragraph()
            continue
        m = re.match(r"(#{1,6})\s+(.*)", s)
        if m:
            stats["headings"] += 1
            title = re.sub(r"[*`]", "", m.group(2))
            doc.add_heading(title, level=min(len(m.group(1)), 4))
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            head = cells(s)
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            stats["tables"] += 1
            t = doc.add_table(rows=1, cols=len(head))
            t.style = "Table Grid"
            for c, h in enumerate(head):
                p = t.rows[0].cells[c].paragraphs[0]
                p.add_run(re.sub(r"[*`]", "", h)).bold = True
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
            repeat_header(t.rows[0])
            for row in rows:
                tr = t.add_row().cells
                for c in range(len(head)):
                    p = tr[c].paragraphs[0]
                    p.paragraph_format.space_before = Pt(3)
                    p.paragraph_format.space_after = Pt(3)
                    p.paragraph_format.line_spacing = 1.3
                    add_inline(p, row[c] if c < len(row) else "", mono_size=9.5)
            for row in t.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        for r in p.runs:
                            if r.font.size is None:
                                r.font.size = Pt(9.5)
            doc.add_paragraph()
            continue
        m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", line)
        if m:
            depth = min(len(m.group(1).replace("\t", "  ")) // 2, 2)
            ordered = m.group(2)[0].isdigit()
            base = "List Number" if ordered else "List Bullet"
            style = base if depth == 0 else f"{base} {depth + 1}"
            text = m.group(3)
            text = re.sub(r"^\[ \]\s*", "☐ ", text)
            text = re.sub(r"^\[[xX]\]\s*", "☑ ", text)
            p = doc.add_paragraph(style=style)
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, text)
            i += 1
            continue
        if s.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.space_after = Pt(2)
            add_inline(p, s.lstrip("> ").strip())
            for r in p.runs:
                r.font.color.rgb = RGBColor(0x5A, 0x5A, 0x6E)
            i += 1
            continue
        para = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"\s*(#{1,6}\s|[-*]\s|\d+\.\s|\||```|>)", lines[i]):
            para.append(lines[i].strip())
            i += 1
        add_inline(doc.add_paragraph(), " ".join(para))
    doc.save(out)
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ensure_docx()
    stats = build(open(a.md, encoding="utf-8").read(), a.out)
    print(f"내보냄: {a.out} (제목 {stats['headings']}개, 표 {stats['tables']}개, 코드 칸 {stats['code']}개)")
    if stats["mermaid"]:
        print(f"Mermaid 블록 {stats['mermaid']}개는 그림이 아니라 원문으로 들어갔다.")


if __name__ == "__main__":
    main()
