"""figkit: small helpers for paper-grade workflow / architecture figures in TikZ.

A gen script builds a figure by calling these helpers on a Fig object, then fig.build().
All coordinates are in cm. Nothing is positioned by hand in the .tex: change the gen script and rebuild.

    from figkit import Fig
    f = Fig()
    f.card(0, 2.6, 1.4, 4.75, 1, "Change")
    ...
    f.build("fig_workflow", target_width_cm=16.0)

build() writes <name>.tex, compiles it, and writes
  <name>.pdf                       vector figure
  <name>.png                       colour preview
  <name>_gray_printsize.png        grayscale proof at the target print width, 300 dpi
and prints the print scale and the smallest font size at that width.
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PREAMBLE = os.path.join(HERE, "..", "assets", "preamble.tex")

# macOS BasicTeX / MacTeX install into /Library/TeX/texbin, which may be missing from PATH.
# Same rule as ensure_tex.sh (add_texbin): prepend only when absent, never reorder an existing entry,
# so a passing check means the build runs the same pdflatex.
TEXBIN = "/Library/TeX/texbin"
if os.path.isdir(TEXBIN) and TEXBIN not in os.environ.get("PATH", "").split(os.pathsep):
    os.environ["PATH"] = TEXBIN + os.pathsep + os.environ.get("PATH", "")
SMALLEST_FONT_PT = 6.0      # tick, rail label and step number; every other label is 7pt or larger
MIN_PRINT_PT = 5.5          # below this, labels stop being readable in a two-column paper


class Fig:
    def __init__(self, bbox=None):
        self.lines, self.macros = [], []
        if bbox:
            x0, y0, x1, y1 = bbox
            # An explicit bounding box keeps viewers from cropping tracks drawn outside the cards.
            self.emit(rf"\path[use as bounding box] ({x0},{y0}) rectangle ({x1},{y1});")

    def emit(self, s):
        self.lines.append(s)

    # ---- macros: data-driven labels (e.g. verdicts read from a results file) ----
    def macro(self, name, value):
        self.macros.append(rf"\newcommand{{\{name}}}{{{value}}}")

    # ---- structure ----
    def card(self, x0, x1, y0, y1, num, title):
        """Module card drawn as a slab: the system's skeleton, read before anything inside it."""
        self.emit(rf"\fill[slab] ({x0},{y0-0.1}) rectangle ({x1},{y1-0.1});")
        self.emit(rf"\draw[card] ({x0},{y0}) rectangle ({x1},{y1});")
        self.emit(rf"\node[hdr, anchor=west] at ({x0+0.12},{y1-0.26}) {{\circnum{{{num}}}\,\textbf{{{title}}}}};")

    def flow(self, x0, x1, y, style="flow"):
        self.emit(rf"\draw[{style}] ({x0},{y}) -- ({x1},{y});")

    def path(self, pts, style="flow"):
        self.emit(rf"\draw[{style}] " + " -- ".join(f"({x},{y})" for x, y in pts) + ";")

    def rail(self, x, y0, y1, label):
        """Left rail naming a tier (rotated small caps)."""
        self.emit(rf"\draw[rail] ({x},{y0}) -- ({x},{y1});")
        self.emit(rf"\node[raillab, rotate=90] at ({x-0.2},{(y0+y1)/2}) {{{label}}};")

    def tierline(self, x0, x1, y):
        self.emit(rf"\draw[tierline] ({x0},{y}) -- ({x1},{y});")

    def label(self, x, y, text, opts=""):
        self.emit(rf"\node[lab{', ' + opts if opts else ''}] at ({x},{y}) {{{text}}};")

    def tick(self, x, y, text, opts=""):
        self.emit(rf"\node[tick{', ' + opts if opts else ''}] at ({x},{y}) {{{text}}};")

    # ---- illustrated items ----
    def doc_stack(self, cx, cy, variant="a", n=4):
        """Skewed stack of sheets. variant 'a' = white (baseline), 'b' = blue (the changed thing)."""
        U, V = (0.33, -0.12), (0.22, 0.17)
        sh, ln = ("sha", "lna") if variant == "a" else ("shb", "lnb")
        for k in range(n):
            y = cy + 0.085 * k
            pts = [(cx + su*U[0] + sv*V[0], y + su*U[1] + sv*V[1]) for su, sv in ((-1,-1),(1,-1),(1,1),(-1,1))]
            self.emit(rf"\draw[{sh}] " + " -- ".join(f"({a:.3f},{b:.3f})" for a, b in pts) + " -- cycle;")
        ty = cy + 0.085 * (n - 1)
        for t, f in ((0.5, 0.62), (0.0, 0.62), (-0.5, 0.35)):
            x0, y0 = cx + t*V[0] - 0.62*U[0], ty + t*V[1] - 0.62*U[1]
            x1, y1 = cx + t*V[0] + (f*2 - 0.62)*U[0], ty + t*V[1] + (f*2 - 0.62)*U[1]
            self.emit(rf"\draw[{ln}] ({x0:.3f},{y0:.3f}) -- ({x1:.3f},{y1:.3f});")

    def robot(self, x, y, caption=None):
        """Small robot face for an automated actor (model, evaluator, agent)."""
        e = self.emit
        e(rf"\draw[nvline] ({x},{y+0.19}) -- ({x},{y+0.26});")
        e(rf"\fill[bD] ({x},{y+0.275}) circle (1pt);")
        e(rf"\draw[robot] ({x-0.2},{y-0.09}) rectangle ({x+0.2},{y+0.19});")
        e(rf"\fill[nv] ({x-0.08},{y+0.08}) circle (1.1pt) ({x+0.08},{y+0.08}) circle (1.1pt);")
        e(rf"\draw[nvline, line cap=round] ({x-0.06},{y-0.02}) -- ({x+0.06},{y-0.02});")
        if caption:
            self.tick(x, y - 0.2, caption)

    def icon(self, kind, x, y):
        """Inline status icons: 'loop' (retry), 'check' (pass), 'person' (hand to a human)."""
        e = self.emit
        if kind == "loop":
            e(rf"\draw[icoloop] ({x+0.1},{y}) arc (0:290:0.1);")
        elif kind == "check":
            e(rf"\fill[bD] ({x},{y}) circle (0.115);")
            e(rf"\draw[white, line width=0.8pt, line cap=round, line join=round] ({x-0.055},{y}) -- ({x-0.015},{y-0.045}) -- ({x+0.06},{y+0.045});")
        elif kind == "person":
            e(rf"\fill[vD] ({x},{y+0.06}) circle (0.055);")
            e(rf"\fill[vD] ({x-0.11},{y-0.12}) arc (180:0:0.11 and 0.12) -- cycle;")
        else:
            raise ValueError(kind)

    # ---- data marks (the content; keep them exact) ----
    def strip(self, x0, x1, y, lo, hi, series, grid=()):
        """Readout window with dot rows. series = [(values, 'da'|'db'), ...], at most two rows.
        Draws each row's mean tick from the plotted values themselves and returns those means,
        so later stages can be computed from what the reader actually sees."""
        sx = lambda v: x0 + (v - lo) * (x1 - x0) / (hi - lo)
        self.emit(rf"\draw[track] ({x0-0.12},{y-0.24}) rectangle ({x1+0.12},{y+0.24});")
        for g in grid:
            self.emit(rf"\draw[grid] ({sx(g):.3f},{y-0.24}) -- ({sx(g):.3f},{y+0.24});")
        offs = [0.0] if len(series) == 1 else [0.09, -0.09]
        means = []
        for (vals, st), dy in zip(series, offs):
            for v in vals:
                self.emit(rf"\fill[{st}] ({sx(v):.3f},{y+dy}) circle (1.35pt);")
            mu = sum(vals) / len(vals)
            means.append(mu)
            self.emit(rf"\draw[{st}, line width=0.8pt] ({sx(mu):.3f},{y+dy-0.08}) -- ({sx(mu):.3f},{y+dy+0.08});")
        return means

    def gauge(self, x0, x1, zero, y, value, halfwidth, kind):
        """Gauge rail: tolerance band of +-halfwidth around `zero`, pointer at zero+value (cm).
        kind: 'B' (beyond the band, positive side), 'A' (beyond, negative side), 'U' (inside)."""
        e = self.emit
        e(rf"\draw[track] ({x0},{y-0.19}) rectangle ({x1},{y+0.19});")
        e(rf"\fill[band] ({zero-halfwidth:.3f},{y-0.19}) rectangle ({zero+halfwidth:.3f},{y+0.19});")
        e(rf"\draw[bandedge] ({zero-halfwidth:.3f},{y-0.19}) -- ({zero-halfwidth:.3f},{y+0.19}) ({zero+halfwidth:.3f},{y-0.19}) -- ({zero+halfwidth:.3f},{y+0.19});")
        e(rf"\draw[zero] ({zero},{y-0.25}) -- ({zero},{y+0.25});")
        e(rf"\draw[gap{kind}] ({zero},{y}) -- ({zero+value:.3f},{y});")
        e(rf"\node[dot{kind}, minimum size=5pt] at ({zero+value:.3f},{y}) {{}};")

    def mini_gauge(self, x, y, dots):
        """Thumbnail in the same grammar as gauge(): dots = [(offset_cm, 'B'|'A'|'U'), ...] (three rows)."""
        e = self.emit
        e(rf"\draw[track] ({x-0.5},{y-0.22}) rectangle ({x+0.5},{y+0.22});")
        e(rf"\fill[band] ({x-0.24},{y-0.22}) rectangle ({x+0.24},{y+0.22});")
        e(rf"\draw[zero] ({x},{y-0.22}) -- ({x},{y+0.22});")
        for k, (d, c) in enumerate(dots):
            e(rf"\node[dot{c}, minimum size=2.8pt] at ({x+d},{y+0.13-0.13*k}) {{}};")

    def panel(self, x, y, style="other", name=None):
        """Outcome panel. style 'hit' = the path the worked example takes, 'other' = alternatives."""
        nm = f" ({name})" if name else ""
        self.emit(rf"\node[panel, {style}]{nm} at ({x},{y}) {{}};")

    # ---- second tier: tags with a status class ----
    def pill(self, x, y, width, cls, name, status_text, two_lines=False):
        """Tag with a status. cls in cov | nj | nc | na | tbd (pass it from data, not by hand).
        Each class has its own line style as well as its own colour, so it survives grayscale."""
        sep = r"\\ " if two_lines else r"\enspace"
        self.emit(rf"\node[pill, {cls}, minimum width={width}cm, align=center] at ({x},{y}) "
                  rf"{{\textbf{{{name}}}{sep}\textcolor{{{cls}D}}{{{status_text}}}}};")

    def group(self, x0, x1, y0, y1):
        """Container for tags that share one arrow, so no tag looks disconnected."""
        self.emit(rf"\draw[grp] ({x0},{y0}) rectangle ({x1},{y1});")

    # ---- build ----
    def tex(self):
        t = open(PREAMBLE).read()
        return t.replace("%%MACROS%%", "\n".join(self.macros)).replace("%%BODY%%", "\n".join(self.lines))

    def build(self, name, outdir=".", target_width_cm=16.0):
        missing = [t for t in ("pdflatex", "pdfinfo", "pdftoppm") if not shutil.which(t)]
        if missing:
            sys.exit(f"missing: {', '.join(missing)}. Run scripts/ensure_tex.sh to see the install commands.")
        os.makedirs(outdir, exist_ok=True)
        tex = os.path.join(outdir, name + ".tex")
        open(tex, "w").write(self.tex())
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", name + ".tex"],
                           cwd=outdir, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("pdflatex failed:\n" + "\n".join(l for l in r.stdout.splitlines() if l.startswith(("!", "l."))))
        pdf = os.path.join(outdir, name + ".pdf")
        info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
        m = re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", info)
        if not m:
            sys.exit(f"pdfinfo could not read the page size of {pdf}. Is poppler installed?")
        w_pt, h_pt = map(float, m.groups())
        subprocess.run(["pdftoppm", "-r", "220", "-png", "-singlefile", pdf, os.path.join(outdir, name)], check=True)
        px = round(target_width_cm / 2.54 * 300)
        subprocess.run(["pdftoppm", "-r", "300", "-gray", "-scale-to-x", str(px), "-scale-to-y", "-1", "-png",
                        "-singlefile", pdf, os.path.join(outdir, name + "_gray_printsize")], check=True)
        scale = min(1.0, target_width_cm / 2.54 * 72.27 / (w_pt / 72 * 72.27))
        small = SMALLEST_FONT_PT * scale
        print(f"{name}: {w_pt/72*2.54:.1f} x {h_pt/72*2.54:.1f} cm; at {target_width_cm} cm wide: "
              f"scale {scale:.2f}, smallest label {small:.1f} pt, body labels {7*scale:.1f} pt")
        if small < MIN_PRINT_PT:
            print(f"WARNING: smallest label is under {MIN_PRINT_PT} pt in print. Narrow the layout or enlarge the tick font.")
        for aux in (".aux", ".log"):
            p = os.path.join(outdir, name + aux)
            if os.path.exists(p): os.remove(p)
        return pdf
