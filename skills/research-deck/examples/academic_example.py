"""Academic style, two slide patterns.

  1  A self-introduction: kicker, name, one-line thesis; a timeline on the left, three cards on the right.
     The text here is a template to replace.
  2  A one-paper summary: how it works (boxes and thin arrows), the key idea (a card), performance
     (thin bars with the value at the bar end), and one closing takeaway. The numbers are the published
     results of the paper named on the slide.

Run from this folder:
    uv run --with python-pptx python academic_example.py
    uv run --with python-pptx python ../scripts/preview.py academic_example.pptx preview-academic
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from deckkit import ACADEMIC, Deck  # noqa: E402

d = Deck(ACADEMIC, title="Example: academic style")
st = d.style
B = {"bold": True, "color": st.ink}  # the bold half of a thesis or a takeaway

# ---- slide 1: self-introduction (template text) ----------------------------------
s, y = d.poster_slide("Hello, I’m", "Your Name", [("One sentence on what you do. ", B), "The second half says how, in muted type."],
                      title_size=52)
d.timeline(s, d.x0, y + 0.18, [
    ("20XX–XX", "Degree, University", "Minor, lab or advisor"),
    ("20XX–XX", "Degree, University", "Lab · Advisor · Thesis in three words"),
    ("20XX–", "Role, Institution", "What you work on · With whom"),
    ("NOW", "What you just started", "The current problem in one line", True),
])
d.heading(s, 8.0, y + 0.18, 4.44, "WHAT I CAN BRING TO THE TEAM")
for i, (head, sub) in enumerate([
    ("First strength", "The evidence for it, in one line"),
    ("Second strength", "Where you used it"),
    ("Third strength", "What it lets the team do"),
]):
    d.card(s, 8.0, y + 0.53 + i * 0.96, 4.44, head, sub)

# ---- slide 2: one-paper summary ---------------------------------------------------
s, y = d.poster_slide("LREC-COLING 2024 · First author, with Yongchang Hao and Lili Mou",
                      "LLMR: distillation with an LLM-induced reward",
                      [("The student writes; the teacher’s logits grade every token. ", B), "Unsupervised. Teacher as the reward source."])
# how it works: the teacher is dark, our student is the accent colour, steps are plain cards
d.heading(s, d.x0, y, 6.58, "HOW IT WORKS")
d.box(s, d.x0, y + 0.32, 1.81, "LLM teacher", "T0-3B · 3B", kind="dark")
d.box(s, 3.94, y + 0.32, 2.92, "Reward induction", "LLM policy → q-value → reward")
d.box(s, d.x0, y + 1.26, 1.81, "Student", "T5-Base · 220M", kind="ours")
d.box(s, 3.94, y + 1.26, 2.92, "Sequence y", "sampled by the student")
d.arrow(s, 2.74, y + 0.655, 3.9, y + 0.655)
d.arrow(s, 2.74, y + 1.595, 3.9, y + 1.595)
d.text(s, 2.74, y + 0.35, 1.17, 0.26, ["prompting"], size=12, color=st.muted, align="center", name="Arrow label 1")
d.text(s, 2.74, y + 1.29, 1.17, 0.26, ["sampling"], size=12, color=st.muted, align="center", name="Arrow label 2")
d.arrow(s, 6.9, y + 0.655, 7.14, y + 0.655, head=False)       # the reward goes around and back to the student
d.arrow(s, 7.14, y + 0.655, 7.14, y + 2.14, head=False)
d.arrow(s, 7.14, y + 2.14, 1.8, y + 2.14, head=False)
d.arrow(s, 1.8, y + 2.14, 1.8, y + 1.96)
d.text(s, 2.57, y + 2.21, 3.86, 0.26, [[("RL: policy gradient on the induced reward", {"bold": True, "color": st.accent})]],
       size=12, name="Loop label")
# the key idea
d.heading(s, 7.72, y, 4.72, "THE KEY IDEA")
d.panel(s, 7.72, y + 0.32, 4.72, 2.14, name="Key idea card")
d.text(s, 7.92, y + 0.49, 4.3, 0.31, [[("A reward from Bellman optimality", {"font": st.head_font, "bold": True})]], size=16,
       name="Key idea head")
d.text(s, 7.92, y + 0.9, 4.3, 0.6, [[("r(s, a)  =  q(s, a)  −  max q(s′, a′)", {"font": "Cambria Math", "size": 17})]],
       name="Equation")  # Bellman optimality rearranged; in a real deck use a picture of the paper’s own equation
d.text(s, 7.92, y + 1.5, 4.3, 0.75, [[("q-val = the teacher’s logit. ", B), "Bellman optimality, used in reverse, gives every token a reward."]],
       size=12, color=st.muted, name="Key idea text")
# performance
py = y + 2.63
d.heading(s, d.x0, py, 1.81, "PERFORMANCE")
d.legend(s, 5.45, py, [("Teacher, 3B, prompted only", "dark"), ("Best KD baseline, 220M", "neutral"), ("LLMR student, 220M", "ours")])
for i, (name, series) in enumerate([
    ("DailyDialog · BLEU-2", [("5.57", 5.57, "dark"), ("6.60 · JS", 6.60, "neutral"), ("7.00", 7.00, "ours")]),
    ("OpenSubtitles · BLEU-2", [("4.67", 4.67, "dark"), ("4.12 · RKL", 4.12, "neutral"), ("5.13", 5.13, "ours")]),
    ("CNN/DailyMail · ROUGE-L", [("24.05", 24.05, "dark"), ("23.97 · JS", 23.97, "neutral"), ("24.83", 24.83, "ours")]),
]):
    d.bars(s, d.x0 + i * 3.98, py + 0.31, 3.5, name, series)
d.takeaway(s, py + 1.38, "The trained student scores above its ~14× larger teacher on all 7 reported metrics", " · low exposure bias at every length")

d.save(Path(__file__).with_suffix(".pptx"))
