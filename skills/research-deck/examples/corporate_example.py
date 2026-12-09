"""Corporate style, two slide patterns, with real numbers from a finished survey.

  1  A table that fills the slide: the conclusion in red at the top, one line under it, a dark header row,
     the cells to look at in red. No bullets.
  2  A figure that fills the slide: one bar per run, ours in red, and at most three short points.

Red is the only colour. There is no box behind any text.

Run from this folder:
    uv run --with python-pptx python corporate_example.py
    uv run --with python-pptx python ../scripts/preview.py corporate_example.pptx preview-corporate
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from deckkit import CORPORATE, Deck, label  # noqa: E402

d = Deck(CORPORATE, title="Example: corporate style")
SOURCE = "Our rows: measured 29 Nov – 3 Dec 2026, one PC (RTX 4090 24 GB, 64 GB RAM). Reported rows: the quantizer’s model page. Opus 4.6: public reports."

N = (30, 198, 175)                                                    # AIME25, GPQA-Diamond, LiveCodeBench v6
RUNS = {"cap60": (27, 169, 143), "cap120": (29, 172, 141), "linger": (26, 162, 137)}
means = {k: sum(100 * c / n for c, n in zip(v, N)) / 3 for k, v in RUNS.items()}
BIG = {"size": 19}


def ours(key):
    pct = [100 * k / n for k, n in zip(RUNS[key], N)]
    return [(f"{v:.2f}", BIG) for v in pct] + [d.key(f"{means[key]:.2f}", **BIG)]   # the mean in red: the number to look at


def other(*vals):
    return [(v, BIG) for v in vals[:-1]] + [(vals[-1], {**BIG, "bold": True})]


# ---- slide 1: a table that fills the slide ---------------------------------------
s, y = d.corporate_slide(
    ["“≈ Opus 4.6” does not hold: 82.3 to 88.0, against 89.2"], SOURCE,
    takeaway="Three exams, 403 questions, accuracy in %. Our three runs are the shaded rows.")
head = [label("Model and settings"), label("AIME25", "30 questions", 14), label("GPQA-Diamond", "198 questions", 14),
        label("LiveCodeBench v6", "175 questions", 14), label("Mean", "3 exams", 14)]
rows = [
    [label("Original, 16-bit", "reported by the quantizer", 16)] + other("100.00", "91.92", "87.43", "93.12"),
    [label("2-bit", "reported by the quantizer; basis of the claim", 16)] + other("96.67", "87.37", "83.43", "89.16"),
    [label("2-bit, ours", "model defaults, output cap 60,000", 16)] + ours("cap60"),
    [label("2-bit, ours", "model defaults, output cap 120,000", 16)] + ours("cap120"),
    [label("2-bit, ours", "the product’s own settings", 16)] + ours("linger"),
    [label("Claude Opus 4.6", "public scores, not run by us", 16)] + other("93 – 100", "88 – 92", "86 – 91", "–"),
]
d.table(s, d.x0, y, [5.0, 1.75, 1.85, 2.05, 1.683], rows, head=head, head_size=14, row_h=0.69, head_h=0.66,
        tint=[2, 3, 4], rule_after=[1, 4], name="Main table")

# ---- slide 2: a figure that fills the slide ---------------------------------------
s, y = d.corporate_slide(
    ["The product’s own settings cost 6.9 points"], SOURCE,
    takeaway="Mean accuracy on the three exams, %. The bars start at 75.")
SERIES = [
    ("Original, reported", 93.12, "dark"),
    ("2-bit, reported", 89.16, "dark"),
    ("Ours, cap 120,000", means["cap120"], "ours"),
    ("Ours, cap 60,000", means["cap60"], "ours"),
    ("Ours, product’s settings", means["linger"], "ours"),
]
d.bars(s, d.x0, y + 0.15, 8.0, None, [(f"{v:.2f}", v, kind) for _, v, kind in SERIES], vmax=95, vmin=75,
       bar_h=0.52, step=0.86, size=18, names=[n for n, _, _ in SERIES], name_w=3.3)
px = 9.2
h = d.heading(s, px, y + 0.15, 13.333 - d.x0 - px, "QUESTIONS GAINED OR LOST, OF 403")
d.bullets(s, px, d.below(h, 0.12), 13.333 - d.x0 - px, [
    "Cap doubled: + 3",
    "Product’s settings: − 14",
    "Compression itself: − 17",
], size=17, space_after=14)

d.save(Path(__file__).with_suffix(".pptx"))
