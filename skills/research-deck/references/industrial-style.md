# Industrial style

For reports of measured work: a weekly report, a technical survey, an evaluation. The reference decks are a five-slide feature survey of a product and a four-slide weekly research report. `Deck(INDUSTRIAL, steps=[...])` in `scripts/deckkit.py` carries all the tokens below.

## Tokens

| Role | Value |
|---|---|
| Page | white `FFFFFF`, 13.333 × 7.5 in, margin 0.60 in left and right |
| Title, caps labels | navy `1F3A5F` |
| Body text | `1E2329` |
| Qualifiers, footnotes, source line | muted `5B6573` |
| Inactive breadcrumb steps, arrows | grey `6B7280` |
| Accent (a key word, a step number, the "KEY MESSAGE" tag) | blue `2A5DB0` |
| Table header row; the few boxes that mean something (a flow step, a block not measured yet) | `F2F5F9` |
| Highlighted table rows | `E3ECF8` |
| Lines between rows / between groups of rows | `D5DAE1` 0.75 pt / `8A94A3` 1.25 pt |
| Result marks | good `2E7D32`, caution `9A6700`, bad `B3261E` |
| Fonts | Cambria bold for titles and big numbers; Calibri for everything else |

Sizes: title 27 pt; big numbers 26 to 30 pt; caps labels 11 pt bold; body 13 to 17 pt; table text 13 to 18 pt; footnotes 10.5 pt; source line 9 pt; page number 10 pt. Body text is sometimes smaller than the usual 14 pt floor of slide advice. That is deliberate: the tables carry real data, and the slide is also read after the meeting.

## The frame of every slide

`deck.report_slide(step, title_lines, source)` draws it.

| Element | Position | Rule |
|---|---|---|
| Breadcrumb | y 0.28 | All sections of the deck in order, joined by arrows; the current one bold navy, the others grey. It tells the audience where they are without an agenda slide. A deck of one slide has no breadcrumb: give `Deck` no `steps`. |
| Title | y 0.62, two lines | **A full sentence that states the finding, with its number.** "QAD and OPD recover three of four exams; GPQA stays 3.5 to 4.5 points low", not "Results". Someone who reads only the titles should get the report. No full stop at the end. |
| Body | y 1.72 to 6.90 | See the patterns below. |
| Source line | y 7.02 | Where the numbers come from: repository and commit or file, machine, dates, and which rows are someone else's. One line. |
| Page number | bottom right | |

Keep internal experiment numbers and code names out of the title and the body; they mean nothing to the audience. They may appear in the source line and belong in the speaker notes.

## Slide patterns

Vary the pattern across a deck, but every slide of a research report is built around real evidence: a table, or the product's own figure.

**1. Table, then bullets and a key message.** The default for a result. From top to bottom: a caps label, the table, one small line under it when a colour or a mark needs explaining, then on the left a caps label with three or four bullets and on the right a "KEY MESSAGE" tag with one sentence in Cambria 20 pt and, if needed, one short coloured qualifier. The key message stands on the page; do not put a panel behind it. `deck.table`, `deck.footnotes`, `deck.bullets`, `deck.key_message`, each placed with `deck.below(previous, gap)`. Example: slide 2 of `examples/industrial_example.py`.

**2. Full-slide main table.** For the table people will come back to. Caps label with the unit and the conditions, the table over the full width with two-line row labels, then two or three small lines under it. No bullets: the notes carry the reading. Example: slide 1 of the same file.

**3. Figure left, findings right.** For describing a product or a system. Left column (6.25 in wide): the product's own figure or screenshot, not a redrawing. Right column (from x 7.15): caps-label sections with one or two big numbers (`deck.stat`) and findings, each starting with a coloured verdict word.

**4. Setting.** Before result tables: one small table of what is compared (the rows of the result tables), and three or four big numbers for what is fixed (model, budget, datasets, exams).

Other pieces: `deck.flow` for a row of boxes joined by arrows (a loop, a pipeline: here the boxes are the steps, so they are right); `deck.stat` for a big number with a qualifier; `deck.picture` for figures.

## Vertical room

The body runs from y 1.72 to 6.85; the source line sits at 7.02 and `preview.py` reports body text that comes too close to it. Rough heights, to plan a slide before building it:

| Piece | Height |
|---|---|
| Caps label | 0.28 in, then a gap of 0.06 |
| Table header row | 0.42 to 0.62 in (0.6 when the header cells have two lines) |
| Table row, one line | 0.40 to 0.50 in |
| Table row with a two-line label | 0.60 to 0.70 in |
| One line under the table, 10.5 pt | 0.23 in |
| One bullet, 15 pt, with its gap | 0.35 in |
| Key message: tag, two lines of 20 pt, a qualifier | about 1.5 in |

A full table of six two-line rows with two lines under it uses the whole body. A table of three rows leaves room for bullets and a key message. When it does not fit, cut a row or a bullet; do not shrink the type.

## Tables

The table is the centre of the slide. Most corrections on earlier decks were about tables.

- **Use a real table with the real numbers.** Do not turn a result table into stat tiles, a chart or scattered panels. The audience wants to compare cells.
- **Columns are measured quantities only.** A verdict ("holds?"), a side statistic or a count of something secondary does not get a column. Put it in the small lines under the table or in the notes. A pilot with a handful of questions does not get a column next to the main set.
- **Colour the key cells, not everything.** Against a baseline row: red bold for significantly worse, green for recovered or within noise, amber for a caution. In a table without a baseline, colour at most the best and the weakest cell, or nothing. State under the table what each colour means. Bold the one column that carries the comparison (a mean, a total).
- **A count may sit inside its cell**, as a small second line under the percentage ("94.3%" over "149 of 158 questions", with `label(...)`). That is one measured quantity shown twice, not a second column.
- **Highlight the rows the title is about** (`tint=`), usually our own runs. Separate groups of rows with the heavier line (`rule_after=`): reported rows, our rows, reference rows.
- **Two-line row labels** with `label("2-bit, ours · model defaults", "output cap 60,000 tokens")`: the name in bold, the condition in small muted type. This replaces a "settings" column.
- **Header cells may also have two lines**: the name and the size of the set ("AIME25" / "30 questions").
- **Lines under the table** (`deck.footnotes`): totals behind the percentages, what a mark means, the verdict and the rule it comes from, in one or two lines.
- **A block that is not measured yet** is a merged, panel-coloured cell that says so and says when (`merges=`). This is one of the few places where a filled box is right: it marks cells, not prose.
- Give every row the same number format and decimals. Ranges are written "88 – 92". A missing value is an en dash.

## Verdict words

When a slide lists findings against claims, start each with one coloured bold word: **Holds** (good), **No** (bad), **Partly** (caution), **Not tested** (grey). In a table, a short verdict cell works the same way. Keep the set of words fixed within a deck.

## Charts

One native chart is fine when the shape of a curve is the message (a training curve). Otherwise prefer the table. `deckkit` has no chart helper; add one with python-pptx's `add_chart`, with labels in muted Calibri 10 pt and gridlines `E3E7EC`. `preview.py` does not draw charts, so look at such a slide in PowerPoint.
