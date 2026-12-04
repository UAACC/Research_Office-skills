---
name: speaker-notes
description: Prepare the speaker notes for a finished slide deck, in two parts per slide - Part 1, background knowledge and facts in the user's own language (not read aloud; what every term means, the numbers behind the slide, limits, likely questions, sources), and Part 2, a script in English that can be read aloud word for word and that states the conclusion first and then the understanding behind it, so that the talk shows the depth of the work. Use this skill right after building or changing any deck, and whenever the user asks for speaker notes, a script, a talk track, 讲稿, 备注, 汇报稿, "what do I say on this slide", or help preparing to present or to answer questions on slides, even if they only say "prepare the report". The notes are a separate file by default and the .pptx carries no notes.
---

# Speaker notes

The user presents research results in English to a manager or a group, and English is not their first language. They need two different things for each slide, and mixing them fails both:

- something to **study before the talk and fall back on when a question comes**: complete, precise, in the language they think in;
- something to **say**: short, plain English that works when read aloud word for word, and that shows the depth of their work: the conclusion first, then what they understand about it.

So every slide gets two parts, always in this order.

| | Part 1. Background and facts | Part 2. Script |
|---|---|---|
| Language | the user's own language (the one they write to you in) | English, always |
| Read aloud | no | yes, word for word |
| Holds | every term on the slide, the numbers behind it, how they were obtained, limits, likely questions, sources | the conclusion first, then where to see it, then what we understand |
| Length | as long as the facts need | two to three minutes per slide |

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

The script has one goal: **to show the depth of the researcher's work.** A manager who hears a table read out row by row learns what was measured. A manager who hears the conclusion and then the reasoning behind it learns that the speaker understands the result. So the script does not build up to its point. It states the conclusion and spends the rest of its time on understanding.

### The order

1. **The conclusion, in the first two or three sentences.** The finding with its number, as a plain statement: "The claim does not hold up in our test. The 2-bit model scores 85.7 to 88.0. The claim rests on 89.2." No setup before it, no "this slide shows". If the result is not in yet, say what is known and what is not.
2. **Where to see it on the slide, briefly.** One short paragraph that points: which rows are ours, which are someone else's, where the number just named sits. Define here the terms the audience needs. Do not read the table out.
3. **What we understand: most of the script.** Two to four points, numbered aloud ("First ...", "Second ...", "Third ..."). This is where the depth shows. Good material, all taken from Part 1:
   - where a claimed number really comes from, when we traced it;
   - **why** the result is what it is, the mechanism and not only the difference;
   - what we predicted or first believed, and what a further run showed instead. A corrected first reading is the strongest point a report has: say it plainly ("Our first answer was wrong, and that is the most useful thing we learned");
   - what we checked to trust the number, and what the result depends on;
   - what the numbers mean for a decision, with our reading marked as a reading ("This suggests ...").
4. **The verdict and its limits, in two or three sentences**: the rule and when it was written, what is soft.
5. **What comes next, or the bridge to the next slide**, in one or two sentences.

Do not spend the script on what the audience can read for themselves. Every paragraph after the first should tell them something the slide does not.

### How to write it

It is spoken text, not written text. Rules, each with its reason:

- **Short sentences, plain words.** Aim under 20 words a sentence; `check_notes.py` flags any over 25. One idea per sentence. A non-native speaker reading a long sentence aloud loses the audience halfway.
- **Point with words the audience can see**: "the first two rows", "the three blue rows", "the grey block", "the last column".
- **Say a term's meaning the first time it is used**, in one sentence. The audience did not read Part 1.
- **Few numbers, and only ones on the slide or in Part 1.** Round as the slide rounds. Read a range as "85.7 to 88.0". About a dozen numbers a slide is the most a listener can hold; a table by type or by condition may need a few more, and the checker warns above 16.
- **Nothing that cannot be read aloud**: no bullets, no bold, no tables, no brackets, no symbols such as ≈ → ±, no "e.g.". Write "about equal to", "for example".
- **Say "we" for our own work** and name whose number every other number is: "the reported number", "the advertised 95%".
- **Say limits and corrections plainly**: "We did not run it." "So we blamed the cap. Then we doubled the cap and ran all 403 questions again. We gained 3."
- **Paragraphs of two to five sentences**, one per step of the order above. Each paragraph is a breath.
- **Length**: two to three minutes a slide. At about 130 words per minute that is 260 to 390 words. `check_notes.py` prints the count and the time and warns over three minutes. If the understanding does not fit, cut the pointing, not the understanding.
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

It reports missing sections, a quoted title that no longer matches the slide, script text that is not English or cannot be read aloud, long sentences, a script over three minutes, too many numbers, numbers in the script that are neither on the slide nor in Part 1, and notes left inside the .pptx. Its warnings are advice; read each one.

Know its limit: the number check catches a mistyped number, nothing more. A number counts as backed when it appears anywhere on the slide or in Part 1, so a right number used for the wrong thing passes, and so does a wrong number that happens to occur elsewhere. Read the script against Part 1 yourself, number by number, and check the numbers of Part 1 against their source files.

## Reference files

| File | Read it when |
|---|---|
| `references/notes-format.md` | writing the file: the exact skeleton the scripts parse, and the block order of Part 1 |
| `references/example-notes.md` | you want to see one complete slide done well (Part 1 in Chinese, Part 2 in English) |
