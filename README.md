# Research_Office-skills

Two agent skills for presenting research and engineering work: one builds the slides, the other prepares what to say. They were distilled from real decks (a self-introduction, a paper summary, a product survey, a weekly research report) and from the corrections made on them.

| Skill | What it does |
|---|---|
| [`research-deck`](skills/research-deck/SKILL.md) | Builds a `.pptx` in one of three fixed styles with python-pptx, from one build script per deck, and checks the result with a preview tool that works without PowerPoint. |
| [`speaker-notes`](skills/speaker-notes/SKILL.md) | After the deck is done, writes the speaker notes in two parts per slide: background and facts in the user's own language, and an English script to read aloud. Checks the notes against the deck. |

Use them in that order: slides first, then notes.

## The three styles

**Industrial**: white page, navy serif titles, a breadcrumb, a real table with coloured key cells, a source line on every slide. For reports of measured work.

![industrial: main table](skills/research-deck/examples/preview-industrial/slide-1.png)
![industrial: table, bullets, key message](skills/research-deck/examples/preview-industrial/slide-2.png)

**Academic**: warm paper page, dark ink, one burnt-orange accent, no footer. For a person or one paper.

![academic: self-introduction](skills/research-deck/examples/preview-academic/slide-1.png)
![academic: one-paper summary](skills/research-deck/examples/preview-academic/slide-2.png)

**Corporate**: the conclusion in red on white, a slim red band along the bottom, black and grey, a table or a figure that fills the slide, almost no text. A cold, old-school company look. It is a house design, not any company's official template.

![corporate: a table that fills the slide](skills/research-deck/examples/preview-corporate/slide-1.png)
![corporate: a figure that fills the slide](skills/research-deck/examples/preview-corporate/slide-2.png)

These six pictures are made by the three example scripts and the preview tool in this repository.

Two rules hold in every style: the title states the conclusion, and text sits on the page, not in a box. A tinted panel behind a sentence or a list is the most recognisable mark of a machine-made slide.

## The speaker notes

Every slide gets two parts, in this order:

1. **Background and facts**, in the user's own language, not read aloud: what every term on the slide means, the numbers behind the table, how they were obtained, limits, likely questions, sources.
2. **Script**, always in English, written to be read aloud word for word. About a minute per slide, in spoken English: contractions, everyday words, short sentences. It states the conclusion first, points at the slide briefly, and then gives the one or two things we understand that matter most: where a claimed number comes from, why the result is what it is, what we first believed and corrected. The aim is to show the depth of the work by which points are chosen; the rest stays in the first part, ready for questions.

The notes are a separate Markdown file; the `.pptx` carries no notes, so it can be sent to anyone. A complete example is in [`example-notes.md`](skills/speaker-notes/references/example-notes.md).

## Install

A skill is a folder with a `SKILL.md`. Put the two folders where the agent looks for skills.

Claude Code, for one user:

```bash
git clone <this repository> Research_Office-skills
# macOS / Linux
ln -s "$PWD/Research_Office-skills/skills/research-deck"  ~/.claude/skills/research-deck
ln -s "$PWD/Research_Office-skills/skills/speaker-notes"  ~/.claude/skills/speaker-notes
```

```powershell
# Windows (a junction needs no administrator rights)
cmd /c mklink /J "$env:USERPROFILE\.claude\skills\research-deck" "<path>\Research_Office-skills\skills\research-deck"
cmd /c mklink /J "$env:USERPROFILE\.claude\skills\speaker-notes" "<path>\Research_Office-skills\skills\speaker-notes"
```

For one project instead, link or copy them into `<project>/.claude/skills/`. Copying works too; linking keeps them up to date with `git pull`.

## Requirements

- Python 3.10 or newer with `python-pptx` (`uv run --with python-pptx ...` needs no install).
- For preview pictures: Chrome or Edge. Without one, the preview tool still writes the HTML.
- Fonts: Cambria and Calibri for the industrial style (Windows, or a Mac with Office); Space Grotesk and Inter for the academic style (free Google fonts, to install on the machine that presents); Arial for the corporate style.

## Try it

```bash
cd skills/research-deck/examples
uv run --with python-pptx python industrial_example.py
uv run --with python-pptx python ../scripts/preview.py industrial_example.pptx preview-industrial
uv run --with python-pptx python academic_example.py
uv run --with python-pptx python ../scripts/preview.py academic_example.pptx preview-academic
uv run --with python-pptx python corporate_example.py
uv run --with python-pptx python ../scripts/preview.py corporate_example.pptx preview-corporate
```

## Layout

```
skills/
  research-deck/
    SKILL.md                      the workflow and the rules that hold in both styles
    references/
      industrial-style.md         tokens, the frame, slide patterns, table rules
      academic-style.md           tokens, the top stack, the body pieces
      corporate-style.md          tokens, the frame, the two slide patterns
      content-rules.md            what goes on the slides of a research report
    scripts/
      deckkit.py                  python-pptx helpers for the three styles
      preview.py                  .pptx -> HTML -> PNG, with a report of text that does not fit or collides
      read_deck.py                prints what is written on every slide (for checking numbers)
    examples/
      industrial_example.py       two industrial slide patterns (+ the built .pptx and pictures)
      academic_example.py         two academic slide patterns (+ the built .pptx and pictures)
      corporate_example.py        two corporate slide patterns (+ the built .pptx and pictures)
  speaker-notes/
    SKILL.md                      the two-part notes: what goes in each part, where the notes live
    references/
      notes-format.md             the skeleton of the notes file
      example-notes.md            one slide done in full
    scripts/
      check_notes.py              checks a notes file against its deck
      embed_notes.py              puts the script into a deck's notes, or empties them
```

## Where the examples' content comes from

The industrial and corporate examples and the example notes use real numbers from a finished survey of a local-model product. The second academic slide summarizes a published paper, with its published numbers. The first academic slide is template text.
