"""Industrial style, two slide patterns, with real numbers from a finished survey.

  1  A full-slide main table: only measured numbers in the columns, two-line row labels, our runs on the
     highlight colour, the total and the verdict in the small lines under the table.
  2  A table with bullets and one key message: coloured key cells, short phrases, the story left to the notes.
     The key message sits on the page, not in a box.

Run from this folder:
    uv run --with python-pptx python industrial_example.py
    uv run --with python-pptx python ../scripts/preview.py industrial_example.pptx preview-industrial
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from deckkit import Deck, INDUSTRIAL, label  # noqa: E402

d = Deck(INDUSTRIAL, title="Example: industrial style", steps=["Reasoning and coding exams", "What the output cap does"])

# Numbers are computed from the counts of correct answers, not typed as percentages.
N = (30, 198, 175)                                                    # AIME25, GPQA-Diamond, LiveCodeBench v6
RUNS = {"cap60": (27, 169, 143), "cap120": (29, 172, 141), "linger": (26, 162, 137)}
BIG = {"size": 18}


def exam_cells(counts):
    pct = [100 * k / n for k, n in zip(counts, N)]
    return [(f"{v:.2f}", BIG) for v in pct] + [(f"{sum(pct) / 3:.2f}", {**BIG, "bold": True})]


def reported(*vals):
    return [(v, BIG) for v in vals[:-1]] + [(vals[-1], {**BIG, "bold": True})]


means = {k: sum(100 * c / n for c, n in zip(v, N)) / 3 for k, v in RUNS.items()}
totals = {k: sum(v) for k, v in RUNS.items()}

# ---- slide 1: the main table ---------------------------------------------------
s = d.report_slide(1, [
    "On the three exams behind “≈ Opus 4.6”, the 2-bit model",
    f"scores {means['cap60']:.1f} to {means['cap120']:.1f}; with Linger’s own settings, {means['linger']:.1f}",
], "Blue rows: measured 29 Nov – 3 Dec 2026 on one PC (RTX 4090 24 GB, 64 GB RAM). Reported rows: the quantizer’s model page. Opus 4.6: public reports.")
h = d.heading(s, d.x0, 1.74, d.w, "TABLE 1  ·  QWEN3.8-FLASH-NEXT, 2-BIT  ·  ACCURACY, %",
              sub="one pass per exam, 403 questions        blue rows: our runs")
head = [label("Model and settings"), label("AIME25", "30 questions", 13), label("GPQA-Diamond", "198 questions", 13),
        label("LiveCodeBench v6", "175 questions", 13), label("Mean", "3 exams", 13)]
rows = [
    [label("Original, 16-bit", "reported by the quantizer", 15)] + reported("100.00", "91.92", "87.43", "93.12"),
    [label("2-bit", "reported by the quantizer; basis of the claim", 15)] + reported("96.67", "87.37", "83.43", "89.16"),
    [label("2-bit, ours · model defaults", "output cap 60,000 tokens", 15)] + exam_cells(RUNS["cap60"]),
    [label("2-bit, ours · model defaults", "output cap 120,000 (the PC’s maximum)", 15)] + exam_cells(RUNS["cap120"]),
    [label("2-bit, ours · Linger’s settings", "low thinking, output cap 32,768", 15)] + exam_cells(RUNS["linger"]),
    [label("Claude Opus 4.6", "public scores, not run by us", 15)] + [(v, BIG) for v in ("93 – 100", "88 – 92", "86 – 91", "–")],
]
t = d.table(s, d.x0, d.below(h, 0.06), [5.2, 1.65, 1.75, 1.95, 1.583], rows, head=head, head_size=13, row_h=0.6,
            head_h=0.6, tint=[2, 3, 4], rule_after=[1, 4], name="Main table")
d.footnotes(s, d.below(t, 0.12), [
    f"Correct answers of 403: {totals['cap60']} with cap 60,000, {totals['cap120']} with cap 120,000, "
    f"{totals['linger']} with Linger’s settings; the quantizer’s 2-bit row is 348.",
    "“≈ Opus 4.6”, by a rule written before the first run (holds from a mean of 86, fails under 84): "
    "inconclusive for the two default rows, does not hold with Linger’s settings.",
])

# ---- slide 2: table + bullets + key message -------------------------------------
s = d.report_slide(2, [
    "Doubling the output cap gained 3 of 403 questions:",
    "the questions that get cut are the ones the model cannot solve",
], "Measured 1 – 3 Dec 2026, output cap 120,000 tokens; the engine ends the thinking at 90,000. Same PC, same engine.")
h = d.heading(s, d.x0, 1.74, d.w, "ACCURACY BY LENGTH OF THINKING  ·  OUTPUT CAP 120,000")
BANDS = [("Under 45,000 tokens", (149, 158), (111, 119)), ("45,000 to 90,000 tokens", (19, 29), (26, 35)),
         ("Cut by the engine at 90,000", (4, 11), (4, 21))]


def band_cell(i, pair):
    """The percentage with the count behind it on a second line; the best band green, the cut band red."""
    k, n = pair
    mark = {0: {"color": INDUSTRIAL.good}, 2: {"color": INDUSTRIAL.bad}}.get(i, {})
    return label(f"{100 * k / n:.1f}%", f"{k} of {n} questions", 18, 11, bold=True, **mark)


rows = [[name, band_cell(i, g), band_cell(i, c)] for i, (name, g, c) in enumerate(BANDS)]
t = d.table(s, d.x0, d.below(h, 0.06), [5.2, 3.45, 3.483], rows,
            head=["How long the model thought", "GPQA-Diamond, correct", "LiveCodeBench v6, correct"],
            size=16, head_size=13, row_h=0.66, head_h=0.46, tint=[2], name="Accuracy by thinking length")
n = d.footnotes(s, d.below(t, 0.1), ["Green: the band with the most correct answers. Red: the answers the engine cut. No band is a baseline."])

y = d.below(n, 0.22)
h = d.heading(s, d.x0, y, 7.2, "WHAT WE LEARNED")
d.bullets(s, d.x0, d.below(h, 0.06), 7.2, [
    "First reading: cut questions were 53% right, the others 94%",
    "So we doubled the cap and ran all 403 questions again",
    "Net gain: 339 → 342 correct; the 95 cut questions went 50 → 53",
    ["A low cap still costs: Linger’s settings lose 14 answers, ", ("325 against 339", {"bold": True})],
], space_after=4)
d.key_message(s, 8.5, y, 13.333 - d.x0 - 8.5, "Being cut is a symptom, not the cause.",
              sub=("We corrected our own first reading", INDUSTRIAL.warn))

d.save(Path(__file__).with_suffix(".pptx"))
