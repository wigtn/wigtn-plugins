---
name: paper-workflow-figure
description: Build publication-grade architecture and workflow figures for research papers (the "Figure 1" of an ACL/NeurIPS/EMNLP-style paper) as vector TikZ generated from a Python script, with illustrated items, a print-size grayscale proof and a design review loop. Use this whenever the user asks for an architecture or workflow figure, system overview, method overview, or "Figure 1" for a paper, thesis, tech report or arXiv preprint, or says an existing paper figure looks like text boxes and should look like a real diagram. Korean triggers include 논문 그림, 논문 아키텍처 그림, 논문 워크플로우 도식, 논문 개요도, Figure 1. For README or general docs diagrams use architecture-diagram instead. Do not use it for data plots (bar, line, scatter of real results), for building slides, or for raster illustrations; reusing a paper figure inside a deck (wigtn-ppt) is fine.
---

# Paper workflow figure

Produce the overview figure of a paper: one image that shows how the system works and makes the paper's main claim visible. The output is a vector PDF built from a Python gen script through TikZ, plus a colour preview and a grayscale proof at print width.

The figure is generated, never hand-placed. A gen script calls helpers in `scripts/figkit.py`, which writes the `.tex` from `assets/preamble.tex` and compiles it. This matters for three reasons: fonts and math match the paper, labels that come from results can be regenerated when results change, and a reviewer's comment turns into a one-line edit instead of a redraw.

Requirements: `pdflatex` with TikZ and the font packages, and `pdftoppm`/`pdfinfo` (poppler). Check them first with `bash scripts/ensure_tex.sh` (exit 0 = ready, 2 = something is missing; it prints the install commands, and `--install` runs them). If they are missing, say so rather than falling back to a raster image.

## Workflow

### 1. Find the one question the figure answers

Read the paper (title, abstract, method section, the main results table) before drawing. Then write down, in one sentence each:

- the question the title asks, and the answer the figure should show
- the path one concrete example takes through the system
- the outcome that example should end in

Pick the example's outcome to match the paper's punchline, not the happy path. If the paper is about what a method misses, the solid path through the figure should end in the missed case. Confirm this choice with the user when the paper does not settle it, because it decides the whole composition.

### 2. Design the information architecture

Decide these before any coordinates:

- **Stages**: three to five, left to right. Each stage is a card with a numbered header.
- **Tiers**: if the paper has a second axis (noise sources, failure modes, data sources, supervision signals), put it in a second tier under the pipeline, and connect each item to the stage it acts on. The position of the arrow is the information.
- **One visual grammar**: choose one mark that carries the method's core comparison (for example a pointer against a tolerance band) and reuse it in every later stage, including thumbnails for outcomes. A reader should learn the grammar once.
- **Show, don't describe**: replace sentences in boxes with the data itself. Repeated scores are dots, a threshold is a band, a decision is where the dot lands. Text in a card is a title, a legend, and labels on marks.
- **Paths**: solid for what the example does, dashed for what the rule could also do, and a separate track outside the cards for feedback loops. A loop starts at the specific outcome that loops and ends on the border of the stage it re-enters.

Read `references/design-rules.md` for the full rule set (colour, line styles, typography, spacing) before writing the gen script.

### 3. Write the gen script

Start from `examples/release_gate.py` (a made-up release check for a search model): copy it next to the paper's figures and edit it (fix the `sys.path` line to point at this skill's `scripts/`, e.g. `${CLAUDE_PLUGIN_ROOT}/skills/paper-workflow-figure/scripts`). It shows every helper in use, and `assets/example_release_gate.png` is what it renders. `scripts/figkit.py` documents each helper in its docstring.

Rules that keep the figure honest:

- **Derive, don't restate.** Every mark downstream of data is computed from the plotted data. A mean tick is the mean of the dots drawn; a gap is the difference of those means; a status is computed from the gap and the band. `Fig.strip()` returns the means it drew for this reason.
- **Assert the story.** If the example must end in a given outcome, assert it in the script, so a changed seed or value fails loudly instead of drawing a figure that contradicts itself.
- **Statuses come from data.** Labels that restate a results table (verdicts, coverage, pass/fail) are read from the same source as the table. Keep them in one dict or file at the top of the script; never paint them by hand.
- **Fixed seed** for any schematic values, and say "schematic" in the caption when the numbers are not real results.
- **Shared row coordinates.** When stages show the same entities in rows, use one list of y values in every stage so the eye can track a row across cards.

### 4. Build and look at it

Run the gen script. `Fig.build()` writes the PDF, a colour PNG, and `<name>_gray_printsize.png`, and prints the size, the print scale and the smallest label size at the target width.

Open both PNGs and inspect them yourself before showing the user. Compilation succeeding says nothing about overlaps. Go through `references/review-checklist.md`; the most common defects are text touching a border, a label sitting on an arrow, marks that disagree with each other, and labels under 5.5 pt at print width.

### 5. Review loop

Send the preview with a short note on what the figure shows and what you decided. Expect two or three rounds. When feedback arrives (from the user or a reviewer they paste in), sort it into data or meaning errors, layout defects, and polish; fix in that order, and say which comments you did not take and why. Rebuild and re-inspect after each round.

### 6. Hand over

Deliver:

- the PDF, the colour preview and the grayscale proof
- the gen script and generated `.tex`
- a caption draft that names the stages, states the example's outcome, and says "schematic values" where that applies
- a short list of what still depends on unfinished results (for example a status still marked TBD) and which line of the script to change

To use the figure in the paper, either include the PDF (`\includegraphics[width=\textwidth]{...}` in a `figure*`) or move the colour and style definitions from `assets/preamble.tex` into the paper's preamble and `\input` the `tikzpicture`.

## Scope and honesty

- This skill draws vector schematics. It cannot produce raster 3D or isometric illustrations of the kind made by image generators. When the user shows such a reference, borrow its language (outline colour, pastel fills, slabs with thickness, small illustrated objects) with vector shapes, and say that this is what you are doing.
- Venue page limits are real. State the figure's height at full width and remind the user what it costs in column space.
- A figure cannot rescue an unclear claim. If step 1 does not yield a one-sentence answer, tell the user and help settle that first.
