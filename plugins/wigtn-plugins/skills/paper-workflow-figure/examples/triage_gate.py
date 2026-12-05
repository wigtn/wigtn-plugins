"""Worked example: a two-tier workflow figure (gate pipeline over noise sources).

Run:  python examples/triage_gate.py [outdir]
The numbers are schematic, drawn with a fixed seed. Everything downstream of the dots
(mean ticks, gaps, licensed / unlicensed, the final status) is computed from the dots.
"""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from figkit import Fig

random.seed(11)
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"

# Statuses of the second tier. In a real paper, load these from the results file that
# also feeds the table, so the figure cannot drift from the table.
STATUS = {
    "item sampling":     ("tbd", "TBD"),
    "generation":        ("nc",  "not covered"),
    "repeat dependence": ("nj",  "cannot be judged"),
    "batch and date":    ("nj",  "cannot be judged"),
    "repeatability":     ("cov", "covered"),
}

ROW = [3.8, 3.1, 2.4]                 # one y per judge; reused by every stage so rows line up
CT, CB = 4.75, 1.4                    # card top / bottom
CARD = [(0.0, 2.6), (3.0, 7.0), (7.4, 11.5), (11.9, 16.2)]
TITLE = ["Change", "Judge panel: $N$ repeats", "Licensing: gap against MDI", "Status and next step"]

f = Fig(bbox=(-0.55, -0.27, 16.35, 5.45))

# ---- tier 1: the pipeline ----
for k, ((x0, x1), t) in enumerate(zip(CARD, TITLE), 1):
    f.card(x0, x1, CB, CT, k, t)
for (_, x1), (x0, _) in zip(CARD[:-1], CARD[1:]):
    f.flow(x1 + 0.04, x0 - 0.04, 3.1)
f.rail(-0.18, CB - 0.1, CT, "GATE PIPELINE")

# 1 change
f.doc_stack(0.72, 3.05, "a"); f.doc_stack(1.88, 3.05, "b")
f.emit(r"\draw[swap] (0.95,3.78) to[bend left=38] (1.66,3.78);")
f.label(0.72, 2.42, "base $a$", "text=aD")
f.label(1.88, 2.42, r"\textbf{change $b$}", "text=bD")
f.label(1.3, 1.85, r"same items $I$,\\[-1pt]fixed outputs", "align=center")

# 2 judges: repeated scores
X0, X1, LO, HI = 4.15, 6.7, 2.75, 4.0
JUDGE = [(3.10, 3.55, 0.06), (3.36, 3.44, 0.17), (3.50, 3.15, 0.06)]   # mean a, mean b, sd
gaps = []
for (ma, mb, sd), y, j in zip(JUDGE, ROW, (1, 2, 3)):
    f.robot(3.5, y, f"$j{{=}}{j}$")
    va = [ma + random.gauss(0, sd) for _ in range(5)]
    vb = [mb + random.gauss(0, sd) for _ in range(5)]
    mean_a, mean_b = f.strip(X0, X1, y, LO, HI, [(va, "da"), (vb, "db")], grid=(3, 3.5, 4))
    gaps.append(mean_b - mean_a)                     # from the plotted points, not from ma/mb
for s in (3, 3.5, 4):
    f.tick(X0 + (s - LO) * (X1 - X0) / (HI - LO), 2.05, str(s))
f.label(5.2, 1.68, r"each repeat: \textcolor{aD}{$\bullet$}\,$a$\ \ \textcolor{bD}{$\bullet$}\,$b$\quad $|$ mean")

# 3 licensing: gap against the band
ZERO, CM_PER_POINT = 8.95, 2.1
licensed = []
for g, (_, _, sd), y in zip(gaps, JUDGE, ROW):
    band = 2.4 * sd                                  # schematic threshold: widens with the spread
    kind = "U" if abs(g) <= band else ("B" if g > 0 else "A")
    licensed.append(kind)
    f.gauge(7.62, 10.12, ZERO, y, g * CM_PER_POINT, band * CM_PER_POINT, kind)
    text = {"B": r"\textcolor{bD}{\textbf{licensed: $b$}}",
            "A": r"\textcolor{nv}{\textbf{licensed: $a$}}",
            "U": r"\textcolor{aD}{unlicensed}"}[kind]
    f.label(10.22, y, text, "anchor=west")
assert licensed == ["B", "U", "A"], licensed          # the story this figure tells; fail loudly if the data stop telling it
f.tick(ZERO - 0.08, 2.04, r"$\leftarrow a$", "anchor=east")
f.tick(ZERO + 0.08, 2.04, r"$b \rightarrow$", "anchor=west")
f.label(9.45, 1.68, r"$\bullet$ gap $d_j$ \quad \textcolor{bandF}{\rule[-1pt]{9pt}{6pt}} band $\pm(\mathrm{MDI}_j(N){+}\delta)$")

# 4 status: three outcomes in the grammar of stage 3; the example takes the 'hit' one
OUTCOME = [("unresolved", "more repeats / stop", [(0.09, "U"), (-0.07, "U"), (0.15, "U")], "other", "loop"),
           ("identified", "pass if $b$",         [(0.40, "B"), (0.09, "U"), (0.37, "B")], "other", "check"),
           ("contested",  "to a person",         [(0.40, "B"), (0.07, "U"), (-0.38, "A")], "hit",  "person")]
f.path([(12.08, 3.1), (12.08, 3.8)], "spinealt")
f.path([(11.94, 3.1), (12.08, 3.1), (12.08, 2.4)], "spinehit")
for (name, nxt, dots, style, ic), y in zip(OUTCOME, ROW):
    f.panel(14.2, y, style)
    f.flow(12.08, 12.33, y, "flowhit" if style == "hit" else "alt")
    f.mini_gauge(13.0, y, dots)
    f.label(13.62, y + 0.13, rf"\textbf{{{name}}}", "anchor=west")
    f.icon(ic, 13.78, y - 0.13)
    f.label(13.95, y - 0.13, nxt, "anchor=west")

# feedback loop: its own track above the cards, from the one outcome that loops, to the stage it re-enters
f.path([(15.75, ROW[0] + 0.31), (15.75, 5.15), (5.0, 5.15), (5.0, CT + 0.04)], "loop")
f.label(10.4, 5.15, r"\textbf{unresolved}: more repeats (larger $N$)", "fill=white, inner sep=2.5pt")

# ---- tier 2: what enters where, and its status ----
T = -0.15                                            # tier offset
f.rail(-0.18, 0.0 + T, 1.15 + T, "NOISE")
f.tierline(-0.18, 16.2, 1.3 + T)
def tag(x, y, w, key):
    cls, text = STATUS[key]; f.pill(x, y + T, w, cls, key, text)
f.group(-0.02, 2.62, -0.02 + T, 1.12 + T); tag(1.3, 0.8, 2.36, "item sampling"); tag(1.3, 0.31, 2.36, "generation")
f.path([(1.3, 1.12 + T), (1.3, CB - 0.13)], "enters")
f.group(2.85, 7.15, -0.02 + T, 1.12 + T);  tag(5.0, 0.8, 4.0, "repeat dependence"); tag(5.0, 0.31, 4.0, "batch and date")
f.path([(5.0, 1.12 + T), (5.0, CB - 0.13)], "enters")
tag(9.45, 0.55, 3.0, "repeatability")
f.path([(9.45, 0.74 + T), (9.45, CB - 0.13)], "enters, draw=covD")
f.pill(14.2, 0.55 + T, 4.0, "na", "between-judge disagreement", r"outside A/A $\cdot$ remains", two_lines=True)
f.path([(14.2, 0.95 + T), (14.2, CB - 0.13)], "enters, draw=vD")

f.build("triage_gate", outdir=OUT, target_width_cm=16.0)
