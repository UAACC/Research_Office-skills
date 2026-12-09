---
name: research-deck
description: Build a PowerPoint deck (.pptx) for research and engineering work in one of three house styles - "industrial" (white page, navy titles, tables with coloured key cells, a source line; for a weekly report, a progress report, a technical survey, benchmark or evaluation results), "academic" (warm paper page, one orange accent; for a self-introduction, a paper summary, a talk to researchers), or "corporate" (red title on white, a slim red band along the bottom, black and grey, a table or a figure that fills the slide, almost no text; a cold, old-school company look). Use this skill whenever the user asks for slides, a deck, a PPT, a 汇报, a 周报 PPT, a report deck, a self-intro slide or a paper slide, or asks to turn experiment results, a report or a README into slides, even when they do not name a style. It ships a python-pptx helper library and a preview tool that draws the slides on machines without PowerPoint.
---

# Research deck

Slides for a researcher who reports measured results to a manager or a group. Three fixed styles, one helper library, one build script per deck.

After the deck is built, the talk still needs its notes. That is the `speaker-notes` skill: use it next unless the user only wants slides.

## The work, in order

1. **Pick the style.** If the user did not say, ask one question: industrial, academic or corporate. As a default, a deck built around measurements is industrial, a deck about a person or one paper is academic; corporate is chosen only when asked for.
2. **Collect the material from the records, not from the summary.** A written report is only the outline. Open the experiment logs, result files, prediction tables and READMEs behind it. Read `references/content-rules.md` before deciding what goes on a slide.
3. **Outline: one message per slide, with the table or figure that proves it.** Write each title before any layout. Show the outline to the user when the deck has more than three slides or the message is not obvious.
4. **Write one build script** that imports `scripts/deckkit.py`. Start from the example of the chosen style in `examples/`. Read the style's reference file first.
5. **Build, look, fix.** Run the build script, then `scripts/preview.py`, and look at every picture. Fix what is wrong and build again.
6. **Check the numbers and hand over.** See "Before handing over".

## Rules that hold in every style

These come from corrections the user made on earlier decks. Each has a reason; keep the reason in mind when a case is not covered.

- **The page.** 13.333 × 7.5 in, English, left-aligned. No decoration: no stripes, icons, underlines or pictures added for looks. The audience reads the numbers, and decoration competes with them. (The red band along the bottom of the corporate style is its frame, not an ornament; it is the only one.)
- **Text sits on the page, not in a box.** Do not put a tinted panel, a card or a rounded rectangle behind or around a sentence, a list or a key message. It is the most recognisable mark of a machine-made slide, and it tells the audience that nobody thought about the layout. Separate things with white space, a caps label, or weight. A filled box is right only where the box itself means something: a node of a mechanism or a flow, a table cell, a block of table cells that is not measured yet. The academic style keeps its three cards because the reference deck has them; even there, use one group of cards per slide at most and never wrap a paragraph.
- **Conclusion first.** The title states the finding with its number. The slide then shows the evidence and, in a few phrases, what we understand.
- **Short phrases on the slide, the story in the notes.** A slide carries a title, the evidence and a few phrases. Explanations, caveats and the path that led to the result go into the speaker notes. A slide that explains itself in sentences is read instead of listened to.
- **One message per slide.**
- **Every number has one source.** Numbers come from result files or from counts, computed in the build script where possible (`27 / 30` formatted as a percentage, not `90.00` typed by hand). A typed number that drifts from the record is the most damaging kind of error in a report.
- **Say whose number it is.** A vendor's claim, a number reported by someone else and our own measurement must be told apart on the slide: by the row label, by the highlight, or by the source line. A claim that has only a headline number can be a reference row with dashes in the other cells, or one line under the table.
- **Open items stay visible.** A run that has not finished is shown as such ("Run in progress", "Not measured yet"), with what is known about when. Do not leave the row out and do not fill it with a guess. An open item the user did not ask about gets one line under the table or a place in the notes, not a row.
- **One build script is the single source of the deck.** Do not edit the .pptx by hand and then rebuild: the build overwrites the file. `Deck.save()` refuses to run while the file is open in PowerPoint for this reason.

## Building

`scripts/deckkit.py` needs only python-pptx:

```bash
uv run --with python-pptx python build_deck.py
uv run --with python-pptx python <skill>/scripts/preview.py deck.pptx
```

Without `uv`, any Python with `pip install python-pptx` works.

In the build script:

```python
import sys
sys.dont_write_bytecode = True            # no __pycache__ in the skill folder
sys.path.insert(0, "<absolute path of this skill>/scripts")
from deckkit import Deck, INDUSTRIAL, ACADEMIC, CORPORATE, label, sup, line_height
```

The library's docstrings describe every helper. The examples show them in use and are the fastest way in:

| Example | Shows |
|---|---|
| `examples/industrial_example.py` | a full-slide main table with lines under it; a table with a line under it, bullets and a key message |
| `examples/academic_example.py` | a self-introduction (timeline and cards); a one-paper summary (boxes and arrows, thin bars, a takeaway) |
| `examples/corporate_example.py` | a table that fills the slide; a bar figure that fills the slide with three short points |

**Lay out from top to bottom without arithmetic.** Every helper returns the shape it made, and `deck.below(shape, gap)` gives the y just under it. Chain them: heading, table, lines under the table, next heading, bullets. `footnotes()` and `bullets()` size their boxes to their lines at one line each, so a line that wraps shows up in the preview report instead of silently running into the next element. `line_height(size)` gives the height of one line when you need it (15 pt is about 0.26 in; a 15 pt bullet with its gap about 0.35 in).

Keep the build script next to the deck, and put the content at the top of the script as data (counts, rows, file paths) so that a later change touches one place.

## Looking at the result

`scripts/preview.py` draws each slide as HTML at the real positions and takes one PNG per slide with a headless Chrome or Edge. It prints a report: text taller than its box, a table that grew because a cell wrapped, a shape that leaves the page, text drawn on top of other text or of a table, and body text that runs into the source line.

- **Look at every PNG yourself.** The report finds collisions; it does not find a crowded slide, a misaligned column or an empty half.
- The preview is true to width only when the deck's fonts are installed. Cambria, Calibri and Arial are on Windows and on a Mac with Office. Inter and Space Grotesk (academic style) are loaded as web fonts when the machine is online.
- It does not draw charts, gradients or rotated shapes.
- Keep the PNGs next to the deck. The `.html` files beside them are by-products: delete them or leave them out of version control. The browser's temporary files are written inside the output folder and removed at the end; nothing is left elsewhere.
- When PowerPoint is at hand, open the deck there once before it is presented. If you could not do that, say so in the hand-over.

## Before handing over

1. Every picture looked at; the report is clean or each remaining line is explained.
2. Every number on the slides checked against its source file by a script, not from memory. `scripts/read_deck.py deck.pptx --json` gives the tables as they are in the file; compare them with the result files in a few lines of Python and say in the hand-over how many cells matched.
3. No speaker notes inside the .pptx unless the user asked for them (see the `speaker-notes` skill).
4. Next to the deck: the build script, the preview pictures, and a short README that lists each table as Markdown, where every number comes from, and what is missing or soft.
5. Tell the user what was not checked (for example: not opened in PowerPoint), and which choices were yours.

## Reference files

| File | Read it when |
|---|---|
| `references/industrial-style.md` | building or changing an industrial deck: tokens, the frame, slide patterns, table rules |
| `references/academic-style.md` | building or changing an academic deck: tokens, the top stack, the body pieces |
| `references/corporate-style.md` | building or changing a corporate deck: tokens, the frame, the two slide patterns |
| `references/content-rules.md` | deciding what goes on the slides of a research report |
