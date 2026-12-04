# Corporate style

Cold and old-school: a red band with the title, black and grey on white, a table or a figure that fills the slide, almost no text. For an internal company report to people who decide quickly and distrust ornament. `Deck(CORPORATE)` in `scripts/deckkit.py` carries all the tokens below.

This is a house design in that manner. It is not any company's official template and uses no logo. When the user has an official template file, build on that file instead and keep only the content rules from here.

## Tokens

| Role | Value |
|---|---|
| Page | white `FFFFFF`, 13.333 × 7.5 in, margin 0.50 in left and right |
| Title band | red `C7000B`, full width, 1.0 in high; title in white |
| Body text, row labels | near black `1A1A1A` |
| Qualifiers | grey `595959` |
| Source line, page number | grey `8C8C8C` |
| The one colour (the cell to look at, our bars, caps labels, bullet squares) | red `C7000B` |
| Table header row | dark grey `404040` with white bold text |
| Shaded table rows | `F2F2F2` |
| Lines between rows / between groups of rows | `BFBFBF` 0.75 pt / `595959` 1.25 pt |
| Font | Arial everywhere; bold for the title, the takeaway, row labels and key numbers |
| Corners | square. No rounded shapes. |

Sizes: title 25 pt on one line (21 pt when it needs two); takeaway 17 pt bold; table numbers 18 to 20 pt; row labels 16 pt with an 10.5 pt qualifier; caps labels 12 pt; bullets 16 to 17 pt; source 9 pt.

**Red is the only colour, and it means "look here".** There is no green, no amber, no blue. In a table, the cells to look at are red and bold (`deck.key(...)`); everything else is black or grey. Say in the takeaway or under the table what the red cells are. Two uses have worked: red for the few numbers the title is about (the means of our own runs), and, in a table against a baseline row, red for every cell that is below the baseline beyond the confidence interval. In the second use many cells may be red; that is fine, because the pattern is the message: the rows that stay black are the ones that recovered. What was green in the industrial style is plain black here, and a cell above the baseline is bold black with an arrow.

## The frame of every slide

`deck.corporate_slide(title_lines, source, takeaway)` draws it and returns where the body starts.

| Element | Rule |
|---|---|
| Title, in the band | **The conclusion, short.** About 55 characters fit on one line at 25 pt. "“≈ Opus 4.6” does not hold: 82.3 to 88.0, against 89.2". No full stop. |
| Takeaway, one line under the band | Optional. One bold sentence that says how to read what follows: what is measured, in which unit, which rows or bars are ours. Not a second conclusion. |
| Body, y 1.22 or 1.78 to 6.85 | One table or one figure. See the two patterns. |
| Footer | A thin grey line, the source at the left, the page number at the right. |

No breadcrumb, no section labels in the band, no logo, no date stamp.

## The two slide patterns

**1. A table that fills the slide.** Full width, tall rows (about 0.7 in), two-line row labels with `label(...)`, the header row dark with white text, our rows shaded, the numbers to look at in red. No bullets and no key-message block: the title is the conclusion and the takeaway says how to read the table. Slide 1 of `examples/corporate_example.py`.

**2. A figure that fills the slide.** The figure takes about two thirds of the width: bars drawn with `deck.bars(...)` (the bars to look at red, the others black, the value at the bar end), or a picture placed with `deck.picture(...)` (a screenshot, a plot from the experiment). A bar name can have two lines with `label(...)`: the name, and under it the conditions in small grey type (the number of questions, the cap). That is how a small settings table becomes part of a figure. Beside it, at most three points of a few words each, with red square bullets, under one red caps label. Slide 2 of the same file.

When a bar chart does not start at zero, say so on the slide ("The bars start at 75"). When a picture comes from somewhere else, name where in the source line.

## Moving a deck from the industrial style to this one

- A slide with two or three blocks becomes two or three slides: one table or one figure each.
- Big numbers beside a table (model, budget, datasets) become the takeaway line and one small line under the table.
- A column of descriptions ("what this exam tests") leaves the slide and goes into the speaker notes.
- A header cell that needs a footnote mark is written as runs, with the second line starting with a newline: `["KL to BF16", sup("2"), ("\nper token", {"bold": False, "size": 10.5, "muted": True})]`.
- Titles shrink to the conclusion alone, about 55 characters; the condition that followed the semicolon moves into the takeaway.

## What this style leaves out

- No box behind any text, no cards, no panels, no icons.
- No sentences in the body. If a slide needs a paragraph to be understood, the table or the figure is the wrong one, or the content belongs in the speaker notes.
- No more than three points beside a figure, and none beside a full table.
- No second colour for emphasis. Use bold, size and position.
