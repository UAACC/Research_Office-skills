---
name: speaker-notes
description: Prepare the speaker notes for a finished slide deck, in two parts per slide - Part 1, background knowledge and facts in the user's own language (not read aloud; what every term means, the numbers behind the slide, limits, likely questions, sources), and Part 2, a short script in spoken English, about one minute per slide, that can be read aloud word for word and that states the conclusion first and then the understanding behind it, so that the talk shows the depth of the work. Use this skill right after building or changing any deck, and whenever the user asks for speaker notes, a script, a talk track, 讲稿, 备注, 汇报稿, "what do I say on this slide", or help preparing to present or to answer questions on slides, even if they only say "prepare the report". The notes are a separate file by default and the .pptx carries no notes.
---

# Speaker notes

The user presents research results in English to a manager or a group, and English is not their first language. They need two different things for each slide, and mixing them fails both:

- something to **study before the talk and fall back on when a question comes**: complete, precise, in the language they think in;
- something to **say**: about a minute of spoken English per slide, the way they would tell it to a colleague, that works when read aloud word for word and that shows the depth of their work: the conclusion first, then what they understand about it.

So every slide gets two parts, always in this order.

| | Part 1. Background and facts | Part 2. Script |
|---|---|---|
| Language | the user's own language (the one they write to you in) | English, always |
| Read aloud | no | yes, word for word |
| Holds | every term on the slide, the numbers behind it, how they were obtained, limits, likely questions, sources | the conclusion first, then where to see it, then the one or two things we understand that matter most |
| Register | written, complete | spoken: contractions, everyday words, short sentences |
| Length | as long as the facts need | about one minute per slide, 130 to 170 words |

If the user's own language is English, both parts are in English and the split stays.

## The work, in order

1. **Read the finished deck**, slide by slide: `python scripts/check_notes.py --slides deck.pptx` prints the title, the text and the tables of every slide. The notes follow the slides, so do this after the slides are settled. When a slide changes later, change its notes in the same step.
2. **Go back to the records** behind each slide: result files, experiment notes, the report. Part 1 is written from them, not from the slide and not from memory. Every number in Part 1 gets a source. General knowledge that is needed to define a term (what a public benchmark tests, what a standard method does) may come from what you know; mark such a line as not from the project's records. A number never comes from memory.
3. **Write Part 1 first**, then Part 2 from it. The script may only say what Part 1 can back up.
4. **Write the file** in the format of `references/notes-format.md`. A full example is in `references/example-notes.md`.
5. **Check** with `scripts/check_notes.py notes.md deck.pptx` and fix what it reports. Then read each script once at speaking pace in your head: where you would stumble, the user will.
6. **Hand over** the deck without notes and the notes file. Say what you could not verify.

## Part 1: background and facts

Write for the user as someone who did not watch the experiments run and will be questioned on them. Define from zero; they should never have to look a term up elsewhere.

Use these blocks, with headings in the user's language. They are a list to draw from, in this order: drop a block that would be empty, merge two that would repeat each other, and add one when the slide needs it (for example the rule behind a verdict).

1. **The question or claim this slide answers.** Where the claim comes from and how its number was made.
2. **Every term on the slide.** One line each, in the order they appear: row labels, column heads, words in the title. Keep the English term in bold and explain it in the user's language, so they can map what they hear in a question to what they know.
3. **The numbers behind the slide.** The counts behind percentages, the full table when the slide shows a part, how a derived number is computed. A small table is fine here.
4. **How the numbers were obtained.** Setup, sample sizes, what was held fixed, how many runs.
5. **What we learned, including corrections.** Predictions written before a run and how they turned out; a first reading that a later run overturned, stated as such; why the result is what it is. Part 2 draws its "what we understand" points from this block, so make it rich.
6. **Limits.** Sampling error, single runs, numbers that are not ours, anything soft.
7. **Likely questions, with short answers.** Only the ones the slide invites.
8. **Not on this slide.** Related results that were left out, and why.
9. **Sources.** File and section for every number, so the user or another agent can check.

Mark an inference as an inference ("this is our reading; the vendor does not state it"). The user will be asked "how do you know", and the answer has to be in Part 1.

## Part 2: the script

The script has one goal: **to show the depth of the researcher's work, in about a minute.** A manager who hears a table read out row by row learns what was measured. A manager who hears the conclusion and then the reasoning behind it learns that the speaker understands the result. So the script does not build up to its point. It states the conclusion and spends most of what is left on understanding.

A minute is short on purpose. Someone who reads to a room for three minutes over one table loses the room, and more so in a second language. A minute of talk leaves the rest of the slot for questions, and questions are where Part 1 gets used. So depth shows in which points are chosen, not in how many are said. Everything that does not fit stays in Part 1, ready for a question.

### The order

1. **The conclusion, in the first sentence or two.** The finding as a plain statement: "Short version: the claim "about equal to Opus 4.6" doesn't hold up when we test it ourselves." No setup before it, no "this slide shows". If the result is not in yet, say what is known and what is not.
2. **Where to see it on the slide, in two to four sentences.** Which rows are ours, and the two or three numbers that carry the conclusion: "The blue rows are our runs. With the model's default settings we get 85.7 to 88.0. The claim needs 89.2." Do not read the table out.
3. **What we understand: one or two points, three at the very most.** Each is a short paragraph. Open it the way people talk: with the question the listener has ("Why these three exams?", "Is the gap real?", "Where do the points come from?") or a plain lead-in ("One thing we got wrong at first."). Do not number the points aloud; "First, second, third" sounds like a document being read. Good material, all taken from Part 1:
   - where a claimed number really comes from, when we traced it;
   - **why** the result is what it is, the mechanism and not only the difference;
   - what we predicted or first believed, and what a further run showed instead. A corrected first reading is the strongest point a report has; say it plainly ("so we blamed the cap. Then we doubled it and reran everything. We gained 3 questions");
   - what the numbers mean for a decision, with our reading marked as a reading ("So what we can say is this: ...").

   Choose the points this audience cannot get from the slide. Leave the others in Part 1 and expect to be asked.
4. **The limits, in one line**: "Two caveats: every exam was run once, and the Opus row is public numbers, not ours." The rule behind a verdict stays in Part 1 unless the verdict itself is the point of the slide.
5. **The bridge, in a few words**: "Next, memory." On the last slide, the one sentence the audience should keep.

Do not spend the script on what the audience can read for themselves. Every paragraph after the first should tell them something the slide does not.

### How to write it

Write what the user would say to a colleague across a table, not what they would put in a report. Rules, each with its reason:

- **Spoken words.** Contractions: "doesn't", "it's", "we're", "didn't". Everyday connectors: "but", "so", "also", "about", not "however", "therefore", "in addition", "approximately". Formal written English read aloud by a non-native speaker sounds recited; short spoken sentences sound like someone who knows the work. `check_notes.py` lists written-style words and uncontracted forms.
- **Short sentences.** Aim under 15 words; `check_notes.py` flags any over 25. One idea per sentence. A question and its answer, or a fragment, is fine: "Why these three exams? Because the advertised 58.8 was never measured."
- **Point with words the audience can see**: "the blue rows", "the top two rows", "the second row", "the last column".
- **Say a term's meaning in a few words the first time it is used**, and use only the terms the script needs. The audience did not read Part 1.
- **Few numbers, and only ones on the slide or in Part 1.** About eight a slide; the checker warns above 12. Round as the slide rounds, or rounder: "9 hours instead of 20". Read a range as "85.7 to 88.0".
- **Nothing that cannot be read aloud**: no bullets, no bold, no tables, no brackets, no symbols such as ≈ → ±, no "e.g.". Write "about equal to", "for example".
- **Say "we" for our own work** and name whose number every other number is: "the claim needs 89.2", "Linger advertises 95%", "public numbers, not ours".
- **Say limits and corrections plainly**: "We didn't run it." "One thing we got wrong at first."
- **Paragraphs of one to four sentences**, one per step of the order above. Each paragraph is a breath.
- **Length: about a minute a slide.** At about 130 words per minute that is 130 to 170 words. `check_notes.py` prints the count and the time, and warns over a minute and a half. When a script is over, cut a whole point and leave it in Part 1; do not shave words off every sentence, which makes each one harder to say. If the user gives a different time (ten minutes for four slides, five minutes on one slide), divide it over the slides and pass it with `--max-minutes`.
- **Dates and states that will change** ("the run is still going", "we expect the result on the 4th") are fine but must be updated when the slide is; list them in the hand-over.

## Where the notes live

- **A separate Markdown file next to the deck**, named `<deck name>-speaker-notes.md`. A notes file that already exists keeps its name.
- **The .pptx carries no speaker notes** by default, so the file can be sent to anyone. Check with `check_notes.py`; empty an existing deck's notes with `scripts/embed_notes.py deck.pptx --strip`.
- **If the user will present from PowerPoint's presenter view** and asks for the script on their screen, make a second file with `scripts/embed_notes.py deck.pptx notes.md`: it puts Part 2 only into the notes of `<deck>-with-notes.pptx`. Part 1 never goes into a deck.
- **If the deck lives in a public repository, do not commit the notes file** unless the user says so; keep it as a local file and say where it is. Background notes name internal details that the slides leave out on purpose.

## Checking

```bash
uv run --with python-pptx python <skill>/scripts/check_notes.py notes.md deck.pptx
```

It reports missing sections, a quoted title that no longer matches the slide, script text that is not English or cannot be read aloud, written-style words, long sentences, a script over a minute and a half, too many numbers, numbers in the script that are neither on the slide nor in Part 1, and notes left inside the .pptx. Its warnings are advice; read each one.

Know its limit: the number check catches a mistyped number, nothing more. A number counts as backed when it appears anywhere on the slide or in Part 1, so a right number used for the wrong thing passes, and so does a wrong number that happens to occur elsewhere. Read the script against Part 1 yourself, number by number, and check the numbers of Part 1 against their source files.

## Reference files

| File | Read it when |
|---|---|
| `references/notes-format.md` | writing the file: the exact skeleton the scripts parse, and the block order of Part 1 |
| `references/example-notes.md` | you want to see one complete slide done well (Part 1 in Chinese, Part 2 a one-minute script in spoken English) |
