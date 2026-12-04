# Academic style

For a person or one piece of research: a self-introduction, a one-paper summary, a short talk to researchers. The reference deck has two slides of exactly these two kinds. `Deck(ACADEMIC)` in `scripts/deckkit.py` carries all the tokens below.

## Tokens

| Role | Value |
|---|---|
| Page | warm paper `F6F3EC`, 13.333 × 7.5 in, margin 0.89 in left and right |
| Ink (title, bold text, the dark series) | `16202E` |
| Muted (second half of a line, details) | `4A5363` |
| The one accent (kicker, caps labels, "ours") | burnt orange `A8460F` |
| Cards and plain boxes | `ECE6DA` |
| Neutral comparison series | `A89F8F` |
| Text on an ink box | head `F3EFE7`, detail `B9C2CF` |
| Text on an accent box | head `FFF9F2`, detail `F8E9DD` |
| Fonts | Space Grotesk bold for the title, card heads and box heads; Inter for everything else |

Sizes: name 52 pt, paper title 32 pt; thesis 16 pt; card and row heads 16 pt; box heads 14 pt; kicker and caps labels 12 pt bold; details 12 to 13 pt.

There is one accent colour. It marks what is ours or what is now: the student model, our bar, the current position. Everything else is ink, muted or neutral. A second accent would remove the meaning of the first.

Space Grotesk and Inter are free Google fonts. They must be installed on the machine that presents; otherwise PowerPoint substitutes a font and the line breaks move. Tell the user when you cannot confirm they are installed.

## The top stack

`deck.poster_slide(kicker, title, thesis, title_size)` draws it and returns where the body starts.

| Element | Rule |
|---|---|
| Kicker, y 0.89 | 12 pt bold caps in the accent colour: the venue and authorship ("LREC-COLING 2024 · FIRST AUTHOR, WITH ...") or a greeting ("HELLO, I'M"). |
| Title, y 1.18 | **A topic label, not a sentence**: the name, or the paper's short title. 52 pt for a name, 32 pt for a paper. |
| Thesis, one line | 16 pt. The first half in bold ink states the idea; the second half in muted type adds how or under which condition. This line is the slide's message. |

No breadcrumb, no footer, no page number, no source line.

## The body

Two columns, sectioned by caps labels in the accent colour ("HOW IT WORKS", "THE KEY IDEA", "PERFORMANCE", "WHAT I CAN BRING TO THE TEAM"). `deck.heading` draws a label.

| Piece | Helper | Use |
|---|---|---|
| Timeline | `deck.timeline` | Rows of when / what / detail beside a thin vertical line; the current row in the accent colour. For a self-introduction. |
| Cards | `deck.card` | A bold head and one muted line on a panel. Three, in one group, once per slide. The reference deck has them, so they stay; but they are the one place in this style where text sits in a box, and more of them make the slide look machine-made. Never put a paragraph, a list or the takeaway in a card. |
| Mechanism | `deck.box`, `deck.arrow` | Filled rounded boxes joined by thin arrows; here the boxes are the parts of the system, so they carry meaning. The teacher or the existing system is dark ink, ours is the accent colour, intermediate steps are plain cards. Label an arrow with one word in muted type. |
| Equation | `deck.picture` | The paper's real equation as a picture inside the key-idea card, with one line under it that says what it means in words. Do not retype an equation from memory. |
| Bars | `deck.bars`, `deck.legend` | Thin horizontal bars, one small group per metric, the value at the end of the bar. Ours is the accent colour with a bold value; the reference is ink; the best baseline is neutral. Name the baseline next to its value when it differs per metric ("6.60 · JS"). |
| Takeaway | `deck.takeaway` | The last line of the slide: one bold sentence, then a muted tail after a middle dot. |

Results are drawn as bars here, not as a table, because the slide makes one comparison (ours against two references) on a few metrics. When there are more than about four metrics or more than three systems, use a table as in the industrial style, with the page and colours of this one.

## Proportions

The content block sits between y 0.89 and about 6.45 and leaves the bottom of the page empty. Do not stretch the pieces to fill the page. Left column about 6.6 in wide, right column from x 7.7 or 8.0, about 4.5 in wide.

The two slides of `examples/academic_example.py` reproduce both kinds of slide; start from them.
