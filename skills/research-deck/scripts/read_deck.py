"""read_deck: print what is written on every slide of a .pptx, as Markdown.

    python read_deck.py deck.pptx            titles, text boxes, tables (as Markdown tables), notes if any
    python read_deck.py deck.pptx --json     the same as JSON: [{"slide": 1, "title": ..., "texts": [...],
                                             "tables": [[[cell, ...], ...], ...], "notes": ...}, ...]

Use it to check the numbers on the slides against their source files after a build (read the tables back
and compare them with the result files in a few lines of Python), and to read a finished deck before
writing its speaker notes.
"""
import json
import sys

from pptx import Presentation


def read(path):
    out = []
    for n, slide in enumerate(Presentation(path).slides, 1):
        title = slide.shapes.title.text_frame.text.replace("\x0b", " ") if slide.shapes.title is not None else ""
        texts, tables = [], []
        for sh in slide.shapes:
            if sh == slide.shapes.title:
                continue
            if getattr(sh, "has_table", False) and sh.has_table:
                tables.append([[c.text.replace("\x0b", " ").replace("\n", " / ") for c in row.cells] for row in sh.table.rows])
            elif sh.has_text_frame and sh.text_frame.text.strip():
                texts.append((sh.name, sh.text_frame.text.replace("\x0b", " ")))
        notes = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
        out.append({"slide": n, "title": title, "texts": texts, "tables": tables, "notes": notes})
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    slides = read(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(slides, ensure_ascii=False, indent=1))
        return
    for s in slides:
        print(f"## Slide {s['slide']}: {s['title']}\n")
        for name, text in s["texts"]:
            print(f"- [{name}] " + text.replace("\n", " / "))
        for t in s["tables"]:
            print()
            for i, row in enumerate(t):
                print("| " + " | ".join(row) + " |")
                if i == 0:
                    print("|" + "---|" * len(row))
        print("\nSpeaker notes: " + (f"{len(s['notes'])} characters" if s["notes"] else "none") + "\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
