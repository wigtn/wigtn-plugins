# Design rules

These rules come from iterating a real Figure 1 through several rounds of review. Each has a reason; when a rule fights the content, keep the reason and bend the rule.

## Contents
1. Structure
2. Visual grammar
3. Colour and line styles
4. Typography
5. Spacing and size
6. Illustrated items
7. Helper reference

## 1. Structure

- **Cards make the skeleton.** Each stage sits on a light card with a thin border and a slab edge underneath. Without cards the pipeline floats and stronger-coloured elements elsewhere get read first.
- **Weight follows importance.** The main pipeline is read first, the second tier second. Keep second-tier fills pale and its borders thin.
- **Two tiers need a visible boundary**: a dashed divider and a rotated rail label on the left for each tier.
- **Feedback loops get their own track** above the cards. A loop drawn between a header and its content reads as a subtitle of that stage.
- **Group tags that share an arrow** in a container box. A tag without its own arrow looks disconnected from the pipeline.
- **One arrow between cards.** Row-by-row arrows between stages add clutter; aligned rows already carry the eye across.

## 2. Visual grammar

- Introduce one mark for the method's core comparison and reuse it. In the example, a pointer against a tolerance band appears full-size in stage 3 and as thumbnails for each outcome in stage 4, so outcomes need no extra legend.
- Let an upstream visual property cause a downstream one. A wide spread of dots in one stage becomes a wide band in the next; the reader sees the mechanism without a sentence.
- One meaning per colour and per fill state across the whole figure. If blue means "the changed system", a filled blue dot cannot also mean "a real difference, any direction". Split the encodings: hue for which side, filled or hollow for whether it counts.
- Icons contrast actors: a robot face for an automated actor, a person for a human hand-off, a check for pass, a circular arrow for retry.

## 3. Colour and line styles

- Palette: navy outline `nv`, one accent hue `bD` for the thing the paper changes, gray `aD` for the baseline, violet `vD` for the outcome the paper is about. Keep the pipeline to these.
- Status colours belong to the second tier only: green `cov`, amber `nj`, red `nc`, violet `na`, gray `tbd`. Do not reuse a status colour for an icon in the pipeline.
- **Double-encode every status** with a line style: `cov` thin solid, `nj` dashed, `nc` thick solid, `na` double line, `tbd` dotted. Grayscale printing and colour-blind readers then lose nothing.
- A pending status (`tbd`) must not share colour or line style with a real status, or readers take it for a result.
- Paths: example path solid and heavier, alternative paths dashed.

## 4. Typography

- Sans-serif for headers, labels and tags; the paper's math font for symbols. All-serif labels make a figure look like a table.
- Three sizes only: header 7.5 pt, label 7 pt, tick 6 pt (at natural size). Rail labels and step numbers use the tick size.
- Bold for names and decisions that count; gray regular for the null case (for example "no clear gap").
- Legends must not reuse a word for two things ("repeat means ... | mean"). Name the mark, then the summary.

## 5. Spacing and size

- Natural width about 16 to 17 cm for a full-width figure; height 5 to 6 cm, which is about a quarter of a two-column page.
- After scaling to the text width, the smallest label must be at least 5.5 pt. `Fig.build()` prints this.
- At least 1.5 mm between any text and any border or arrow. Tags need horizontal padding; containers need padding around their tags.
- Leave about 3 mm between an axis and the legend under it.
- Set an explicit bounding box when anything is drawn outside the cards, so no viewer crops it.

## 6. Illustrated items

Vector shapes in a consistent language: navy outline about 0.45 pt, pastel fill, rounded joins.

- `doc_stack`: a skewed stack of sheets for documents, outputs, datasets. White for baseline, tinted for the changed version.
- `robot`: an automated actor. Keep it small; it labels a row, it is not the content.
- Readout windows (`strip`) and gauge rails (`gauge`): white rounded tracks that make data marks look like instruments while staying exact.
- Outcome `panel`s with a `mini_gauge` and an `icon`.

Add new items to `figkit.py` in the same language when a paper needs them (a database cylinder, a retriever, a tool). Keep each under about ten primitives; a recognisable silhouette beats detail at 6 cm height.

## 7. Helper reference

See docstrings in `scripts/figkit.py`. Structure: `card`, `flow`, `path`, `rail`, `tierline`, `label`, `tick`. Items: `doc_stack`, `robot`, `icon`. Data marks: `strip`, `gauge`, `mini_gauge`, `panel`. Second tier: `pill`, `group`. Output: `build`. Anything else: `emit` raw TikZ using the styles in `assets/preamble.tex`.
