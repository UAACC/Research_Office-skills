"""check_notes: check a speaker-notes file against its deck.

    python check_notes.py notes.md deck.pptx [--allow-notes] [--wpm 130] [--max-minutes 1.5]
    python check_notes.py --slides deck.pptx      print what is written on each slide (read it before writing notes)

The notes file has one "## Slide N: ..." section per slide, and in each section a
"### Part 1. ..." block (background and facts, in the user's own language, not read aloud)
and a "### Part 2. ..." block (the script, in English, read aloud). See references/notes-format.md.

What it reports:
  structure   a slide without a section, a section without Part 1 or Part 2, a quoted title that differs from the slide
  script      text that is not English, Markdown that cannot be read aloud, symbols and abbreviations that are
              hard to say, written-style words ("however", "therefore") and uncontracted forms ("does not"),
              sentences over 25 words, a script longer than --max-minutes, more than 12 different numbers;
              the word count and the speaking time of each slide. The default is a script of about one
              minute per slide (130 to 170 words); the warning comes at a minute and a half.
  numbers     numbers in the script that are neither on the slide nor in Part 1 (after rounding).
              This catches a mistyped number. It does not prove that a number is right or is used for the
              right thing: any number that appears anywhere in Part 1 counts as backed. Whole numbers up to
              12 are not checked.
  deck        speaker notes inside the .pptx (the default is a deck without notes)

Lines starting with "WARN" need a look; they are advice, not errors. Exit code 1 only for a broken structure.
"""
import re
import sys
from pathlib import Path

from pptx import Presentation

CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯＀-￯　-〿]")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
HARD = {"≈": "say 'about equal to'", "→": "say 'to' or 'becomes'", "±": "say 'plus or minus'", "×": "say 'times'",
        "÷": "say 'divided by'", "≤": "say 'at most'", "≥": "say 'at least'", "e.g.": "say 'for example'",
        "i.e.": "say 'that is'", "vs.": "say 'against'", "etc.": "name the items"}
# words that belong to a written report; the script is spoken
WRITTEN = {"however": "but", "therefore": "so", "thus": "so", "hence": "so", "furthermore": "also", "moreover": "also",
           "in addition": "also", "additionally": "also", "approximately": "about", "utilize": "use", "utilizes": "uses",
           "in order to": "to", "prior to": "before", "subsequently": "then", "regarding": "about",
           "with respect to": "about", "demonstrate": "show", "demonstrates": "shows", "in conclusion": "so",
           "firstly": "drop it", "secondly": "drop it", "thirdly": "drop it"}
UNCONTRACTED = re.compile(r"\b(?:(?:do|does|did|is|are|was|were|has|have|had|would|could|should) not|cannot|it is|we are|they are)\b", re.I)


def norm(text):
    return re.sub(r"\s+", " ", text.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")).strip()


def numbers(text):
    text = re.sub(r"\d{4}-\d{2}-\d{2}|\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", text)  # dates and clock times back nothing
    out = []
    for m in NUM.findall(text):
        s = m.replace(",", "").rstrip(".")
        if s:
            out.append(s)
    return out


def backed(num, pool):
    """True when a number of the script equals a known number, or is a known number rounded to fewer decimals."""
    if num in pool:
        return True
    dec = len(num.split(".")[1]) if "." in num else 0
    v = float(num)
    for p in pool:
        pdec = len(p.split(".")[1]) if "." in p else 0
        if pdec > dec and abs(round(float(p), dec) - v) < 10 ** -(dec + 3):
            return True
    return False


def slide_text(slide):
    parts = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            parts.append(sh.text_frame.text)
        if getattr(sh, "has_table", False) and sh.has_table:
            parts.extend(c.text for r in sh.table.rows for c in r.cells)
    return "\n".join(parts)


def parse(md):
    """{slide number: {"head": str, "quote": str, "part1": str, "part2": str}}"""
    out = {}
    for chunk in re.split(r"^## (?=Slide \d+)", md, flags=re.M)[1:]:
        head, _, rest = chunk.partition("\n")
        n = int(re.match(r"Slide (\d+)", head).group(1))
        quote = " ".join(ln[2:] for ln in rest.splitlines() if ln.startswith("> "))
        parts = re.split(r"^### (Part [12])\b.*$", rest, flags=re.M)
        blocks = dict(zip(parts[1::2], parts[2::2]))
        clean = lambda t: re.sub(r"^---\s*$", "", t or "", flags=re.M).strip()
        out[n] = {"head": head.strip(), "quote": quote, "part1": clean(blocks.get("Part 1")), "part2": clean(blocks.get("Part 2"))}
    return out


def flag(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def print_slides(path):
    for i, slide in enumerate(Presentation(path).slides, 1):
        title = slide.shapes.title.text_frame.text.replace("\x0b", " ") if slide.shapes.title is not None else ""
        print(f"## Slide {i}: {title}\n")
        for sh in slide.shapes:
            if getattr(sh, "has_table", False) and sh.has_table:
                for row in sh.table.rows:
                    print("| " + " | ".join(c.text.replace("\x0b", " ").replace("\n", " / ") for c in row.cells) + " |")
            elif sh.has_text_frame and sh.text_frame.text.strip() and sh != slide.shapes.title:
                print(f"- [{sh.name}] " + sh.text_frame.text.replace("\x0b", " ").replace("\n", " / "))
        print()


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    skip = {sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a in ("--wpm", "--max-minutes")}
    args = [a for a in sys.argv[1:] if not a.startswith("--") and a not in skip]
    if "--slides" in sys.argv and args:
        return print_slides(args[0])
    if len(args) < 2:
        raise SystemExit(__doc__)
    allow_notes = "--allow-notes" in sys.argv
    wpm = int(flag("--wpm", 130))
    max_min = flag("--max-minutes", 1.5)
    notes = parse(Path(args[0]).read_text(encoding="utf-8"))
    prs = Presentation(args[1])
    slides = list(prs.slides)
    broken, warn = [], []
    total_words = 0
    print(f"{len(slides)} slides in the deck, {len(notes)} sections in the notes")
    for i, slide in enumerate(slides, 1):
        sec = notes.get(i)
        if not sec:
            broken.append(f"slide {i}: no '## Slide {i}: ...' section")
            continue
        if not sec["part1"]:
            broken.append(f"slide {i}: Part 1 (background and facts) is missing or empty")
        if not sec["part2"]:
            broken.append(f"slide {i}: Part 2 (script) is missing or empty")
            continue
        title = norm(slide.shapes.title.text_frame.text.replace("\x0b", " ")) if slide.shapes.title is not None else ""
        if title and sec["quote"] and norm(sec["quote"]) != title:
            warn.append(f"slide {i}: the quoted title differs from the slide's title:\n      notes: {norm(sec['quote'])}\n      slide: {title}")
        script = sec["part2"]
        if CJK.search(script):
            warn.append(f"slide {i}: the script contains text that is not English: {''.join(CJK.findall(script))[:20]}")
        for ln in script.splitlines():
            if re.match(r"^\s*([-*+] |\d+\. |\||#)", ln) or "**" in ln:
                warn.append(f"slide {i}: the script has Markdown that cannot be read aloud: {ln.strip()[:60]}")
                break
        for sym, fix in HARD.items():
            if sym in script:
                warn.append(f"slide {i}: '{sym}' in the script is hard to say: {fix}")
        if re.search(r"\([^)]{12,}\)", script):
            warn.append(f"slide {i}: the script has a remark in brackets; make it a sentence of its own")
        words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,%-]*", script))
        total_words += words
        long = [s.strip() for s in re.split(r"(?<=[.!?])\s+", script.replace("\n", " ")) if len(s.split()) > 25]
        for s in long[:3]:
            warn.append(f"slide {i}: a sentence of {len(s.split())} words is hard to read aloud: {s[:70]}...")
        low = script.lower()
        stiff = [f"'{w}' (say '{say}')" for w, say in WRITTEN.items() if re.search(rf"\b{w}\b", low)]
        if stiff:
            warn.append(f"slide {i}: written-style words in a spoken script: {', '.join(stiff)}")
        full = sorted({m.lower() for m in UNCONTRACTED.findall(script)})
        if len(UNCONTRACTED.findall(script)) >= 2:
            warn.append(f"slide {i}: {len(UNCONTRACTED.findall(script))} uncontracted forms ({', '.join(full)}); "
                        "spoken English says doesn't, it's, we're")
        pool = set(numbers(slide_text(slide)) + numbers(sec["part1"]))
        said = {n for n in numbers(script) if "." in n or float(n) > 12}
        loose = sorted({n for n in said if not backed(n, pool)}, key=float)
        if loose:
            warn.append(f"slide {i}: numbers in the script that are neither on the slide nor in Part 1: {', '.join(loose)}")
        if len(said) > 12:
            warn.append(f"slide {i}: the script says {len(said)} different numbers; a listener keeps about eight in a minute")
        if words / wpm > max_min:
            warn.append(f"slide {i}: the script is {words} words; the limit of {max_min:g} min is {int(max_min * wpm)} words; "
                        "cut a whole point and leave it in Part 1")
        print(f"slide {i}: script {words} words, about {words / wpm:.1f} min at {wpm} words per minute; "
              f"Part 1 {len(sec['part1'])} characters")
    for n in sorted(set(notes) - set(range(1, len(slides) + 1))):
        warn.append(f"the notes have a section for slide {n}, which the deck does not have")
    print(f"whole talk: {total_words} words, about {total_words / wpm:.1f} min")
    with_notes = [i for i, s in enumerate(slides, 1) if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip()]
    if with_notes and not allow_notes:
        warn.append(f"the .pptx carries speaker notes on slides {with_notes}; the default is a deck without notes "
                    "(strip them with embed_notes.py --strip, or pass --allow-notes)")
    for b in broken:
        print("BROKEN", b)
    for w in warn:
        print("WARN  ", w)
    if not broken and not warn:
        print("nothing to report")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
