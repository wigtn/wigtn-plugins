"""Worked example: a two-tier workflow figure (a fictional release check for a search model).

Run:  python examples/release_gate.py [outdir]
The system and the numbers are made up for illustration and drawn with a fixed seed.
Everything downstream of the dots (mean ticks, gaps, ship / hold, the final status)
is computed from the dots.
"""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from figkit import Fig

random.seed(7)
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"

# Statuses of the second tier. In a real paper, load these from the results file that
# also feeds the table, so the figure cannot drift from the table.
STATUS = {
    "query set":      ("tbd", "planned"),
    "index":          ("nc",  "not pinned"),
    "random seed":    ("cov", "pinned"),
    "hardware":       ("nj",  "not logged"),
    "run-to-run":     ("cov", "measured"),
}

ROW = [3.8, 3.1, 2.4]                 # one y per benchmark; reused by every stage so rows line up
CT, CB = 4.75, 1.4                    # card top / bottom
CARD = [(0.0, 2.6), (3.0, 7.0), (7.4, 11.5), (11.9, 16.2)]
TITLE = ["Candidate", "Benchmarks: $N$ runs", "Decision: gap against tolerance", "Release step"]

f = Fig(bbox=(-0.55, -0.27, 16.35, 5.45))

# ---- tier 1: the pipeline ----
for k, ((x0, x1), t) in enumerate(zip(CARD, TITLE), 1):
    f.card(x0, x1, CB, CT, k, t)
for (_, x1), (x0, _) in zip(CARD[:-1], CARD[1:]):
    f.flow(x1 + 0.04, x0 - 0.04, 3.1)
f.rail(-0.18, CB - 0.1, CT, "RELEASE CHECK")

# 1 candidate against the current model
f.doc_stack(0.72, 3.05, "a"); f.doc_stack(1.88, 3.05, "b")
f.emit(r"\draw[swap] (0.95,3.78) to[bend left=38] (1.66,3.78);")
f.label(0.72, 2.42, "current $a$", "text=aD")
f.label(1.88, 2.42, r"\textbf{candidate $b$}", "text=bD")
f.label(1.3, 1.85, r"same queries,\\[-1pt]same index", "align=center")

# 2 benchmarks: repeated runs
X0, X1, LO, HI = 4.15, 6.7, 0.55, 0.80
BENCH = [(0.640, 0.700, 0.010), (0.700, 0.705, 0.020), (0.720, 0.665, 0.012)]   # mean a, mean b, sd
gaps = []
for (ma, mb, sd), y, j in zip(BENCH, ROW, ("QA", "code", "docs")):
    f.robot(3.5, y, rf"\textsf{{{j}}}")
    va = [ma + random.gauss(0, sd) for _ in range(5)]
    vb = [mb + random.gauss(0, sd) for _ in range(5)]
    mean_a, mean_b = f.strip(X0, X1, y, LO, HI, [(va, "da"), (vb, "db")], grid=(0.6, 0.7, 0.8))
    gaps.append(mean_b - mean_a)                     # from the plotted points, not from ma/mb
for s in (0.6, 0.7, 0.8):
    f.tick(X0 + (s - LO) * (X1 - X0) / (HI - LO), 2.05, f"{s:.1f}")
f.label(5.2, 1.68, r"each run: \textcolor{aD}{$\bullet$}\,$a$\ \ \textcolor{bD}{$\bullet$}\,$b$\quad $|$ mean")

# 3 decision: gap against the tolerance band
ZERO, CM_PER_POINT = 8.95, 14.0
decided = []
for g, (_, _, sd), y in zip(gaps, BENCH, ROW):
    band = 2.4 * sd                                  # illustrative tolerance: widens with the spread
    kind = "U" if abs(g) <= band else ("B" if g > 0 else "A")
    decided.append(kind)
    f.gauge(7.62, 10.12, ZERO, y, g * CM_PER_POINT, band * CM_PER_POINT, kind)
    text = {"B": r"\textcolor{bD}{\textbf{better: $b$}}",
            "A": r"\textcolor{nv}{\textbf{better: $a$}}",
            "U": r"\textcolor{aD}{no clear gap}"}[kind]
    f.label(10.22, y, text, "anchor=west")
assert decided == ["B", "U", "A"], decided           # the story this figure tells; fail loudly if the data stop telling it
f.tick(ZERO - 0.08, 2.04, r"$\leftarrow a$", "anchor=east")
f.tick(ZERO + 0.08, 2.04, r"$b \rightarrow$", "anchor=west")
f.label(9.45, 1.68, r"$\bullet$ gap $d_k$ \quad \textcolor{bandF}{\rule[-1pt]{9pt}{6pt}} tolerance $\pm\tau_k$")

# 4 release step: three outcomes in the grammar of stage 3; the example takes the 'hit' one
MINI_BAND, MINI_MAX = 0.24, 0.45                    # mini_gauge(): band half-width and track edge (cm)
def mini(g, sd, kind):
    """The stage-3 gap in thumbnail units: the band edge maps to the band edge, so side and
    inside/outside match the full gauge."""
    d = g / (2.4 * sd) * MINI_BAND
    return (max(-MINI_MAX, min(MINI_MAX, d)), kind)
SEEN = [mini(g, sd, k) for g, (_, _, sd), k in zip(gaps, BENCH, decided)]   # the run this figure shows
OUTCOME = [("no change", "add runs / stop",   [(0.09, "U"), (-0.07, "U"), (0.15, "U")], "other", "loop"),
           ("clear win", "ship $b$",          [(0.40, "B"), (0.09, "U"), (0.37, "B")], "other", "check"),
           ("mixed",     "owner review",      SEEN,                                     "hit",  "person")]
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
f.label(10.4, 5.15, r"\textbf{no change}: more runs (larger $N$)", "fill=white, inner sep=2.5pt")

# ---- tier 2: what varies, where it enters, and whether it is controlled ----
T = -0.15                                            # tier offset
f.rail(-0.18, 0.0 + T, 1.15 + T, "VARIATION")
f.tierline(-0.18, 16.2, 1.3 + T)
def tag(x, y, w, key):
    cls, text = STATUS[key]; f.pill(x, y + T, w, cls, key, text)
f.group(-0.02, 2.62, -0.02 + T, 1.12 + T); tag(1.3, 0.8, 2.36, "query set"); tag(1.3, 0.31, 2.36, "index")
f.path([(1.3, 1.12 + T), (1.3, CB - 0.13)], "enters")
f.group(2.85, 7.15, -0.02 + T, 1.12 + T);  tag(5.0, 0.8, 4.0, "random seed"); tag(5.0, 0.31, 4.0, "hardware")
f.path([(5.0, 1.12 + T), (5.0, CB - 0.13)], "enters")
tag(9.45, 0.55, 3.0, "run-to-run")
f.path([(9.45, 0.74 + T), (9.45, CB - 0.13)], "enters, draw=covD")
f.pill(14.2, 0.55 + T, 4.0, "na", "user traffic", r"after release $\cdot$ monitored", two_lines=True)
f.path([(14.2, 0.95 + T), (14.2, CB - 0.13)], "enters, draw=vD")

f.build("release_gate", outdir=OUT, target_width_cm=16.0)
