"""embed_notes: put the read-aloud script into a deck's speaker notes, or take all notes out.

    python embed_notes.py deck.pptx notes.md              writes deck-with-notes.pptx (Part 2 of each slide)
    python embed_notes.py deck.pptx notes.md out.pptx     the same, to the given file
    python embed_notes.py deck.pptx --strip               writes deck-no-notes.pptx with empty speaker notes

The default deliverable is a deck WITHOUT notes plus a separate notes file. Use the first form only when the
user will present from PowerPoint's presenter view and wants the script on their own screen. Only Part 2
(the English script) goes into the deck: Part 1 is background for the speaker's preparation, and it would
travel with the file to everyone the deck is sent to.
"""
import re
import sys
from pathlib import Path

from pptx import Presentation


def scripts(md):
    out = {}
    for chunk in re.split(r"^## (?=Slide \d+)", md, flags=re.M)[1:]:
        n = int(re.match(r"Slide (\d+)", chunk).group(1))
        parts = re.split(r"^### (Part [12])\b.*$", chunk, flags=re.M)
        blocks = dict(zip(parts[1::2], parts[2::2]))
        text = re.sub(r"^---\s*$", "", blocks.get("Part 2", ""), flags=re.M).strip()
        out[n] = [p.strip().replace("\n", " ") for p in re.split(r"\n\s*\n", text) if p.strip()]
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strip = "--strip" in sys.argv
    if not args or (not strip and len(args) < 2):
        raise SystemExit(__doc__)
    deck = Path(args[0])
    prs = Presentation(str(deck))
    if strip:
        out = Path(args[1]) if len(args) > 1 else deck.with_name(deck.stem + "-no-notes.pptx")
        n = 0
        for s in prs.slides:
            if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip():
                s.notes_slide.notes_text_frame.clear()
                n += 1
        print(f"emptied the notes of {n} slides")
    else:
        out = Path(args[2]) if len(args) > 2 else deck.with_name(deck.stem + "-with-notes.pptx")
        paras = scripts(Path(args[1]).read_text(encoding="utf-8"))
        for i, s in enumerate(prs.slides, 1):
            if i not in paras:
                print(f"slide {i}: no script in the notes file, left as it is")
                continue
            tf = s.notes_slide.notes_text_frame
            tf.clear()
            for k, text in enumerate(paras[i]):
                p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
                p.text = text
            print(f"slide {i}: {len(paras[i])} paragraphs")
    if out.resolve() == deck.resolve():
        raise SystemExit("Refusing to overwrite the input deck; give another output name.")
    prs.save(str(out))
    print("wrote", out)


if __name__ == "__main__":
    main()
