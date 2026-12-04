# Format of the notes file

`check_notes.py` and `embed_notes.py` read this skeleton, so keep the three kinds of heading exactly as shown: `## Slide N: ...`, `### Part 1. ...`, `### Part 2. ...`. Everything else is free.

```markdown
# Speaker notes: <title of the deck>

Deck: `<file>.pptx`. The slides carry no speaker notes; this file is the only copy.

Each slide has two parts:

- **Part 1, background and facts (<language>, not read aloud).** <one line in that language saying what it is for>
- **Part 2, script (English, read aloud).** Spoken English, to be read aloud as it stands: the conclusion first, then where to see it on the slide, then what we understand. About a minute per slide.

<where the paths under "sources" are relative to, in the user's language>

---

## Slide 1: <short name of the slide, as in the breadcrumb>

> <the slide's full title, copied from the slide>

### Part 1. Background and facts (<language>, not read aloud)

**<The question or claim this slide answers>**

- ...

**<Every term on the slide>**

- **<English term as on the slide>**: <what it means, in the user's language>
- ...

**<The numbers behind the slide>**

| ... | ... |
|---|---|

**<How the numbers were obtained>**

- ...

**<What we learned, including corrections>**

- ...

**<Limits>**

- ...

**<Likely questions>**

- <question>: <short answer>

**<Not on this slide>**

- ...

**<Sources>**

- `<file>` <section>: <what it holds>

### Part 2. Script (English, read aloud)

<The conclusion, in a sentence or two. No setup before it.>

<Where to see it on the slide: which rows are ours, and the two or three numbers that carry the conclusion.>

<One or two short paragraphs: what we understand. Each opens with the listener's question or a plain lead-in, not with "First", "Second".>

<The limits, in one line.>

<The bridge to the next slide, in a few words.>

---

## Slide 2: ...
```

## Notes on the skeleton

- The headings `## Slide N`, `### Part 1`, `### Part 2` stay in English in every language, because the scripts look for them. The block headings inside Part 1 (the bold lines) are in the user's language.
- The quoted line under the slide heading is the slide's title. `check_notes.py` compares it with the deck and warns when a slide's title changed and the notes did not follow.
- Part 2 is plain paragraphs separated by blank lines, 130 to 170 words in all. No bullets, no bold, no tables, no headings: `embed_notes.py` copies each paragraph into the speaker notes as it is, and the user reads it as it is.
- Put a horizontal rule (`---`) between slides. It is ignored by the scripts.

## Block headings of Part 1 in Chinese

For a user who writes in Chinese, these headings have worked:

| Block | Heading |
|---|---|
| The question or claim | 这一页检验的是哪句宣传 / 这一页回答什么问题 |
| Terms | 幻灯片上每个词的意思 |
| Numbers | 表后面的数字 |
| How obtained | 数字是怎么得到的 |
| What we learned | 我们学到了什么 |
| Limits | 局限 |
| Likely questions | 可能被问到的问题 |
| Not on this slide | 没有放进这一页的 |
| Sources | 出处 |

Write the Chinese plainly: full sentences, the number and its source on the same line, the English term kept in bold where it appears on the slide. Do not coin short labels for things; say what the thing is.
