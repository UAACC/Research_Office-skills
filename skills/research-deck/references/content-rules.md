# What goes on the slides of a research report

These rules come from the user's corrections on real decks. The audience is a manager or a research group that decides what to trust and what to do next.

## Conclusion first, then understanding

A report states its conclusion at once and spends the rest on understanding. The aim is to show the depth of the work, not its volume. On the slide this means: the title is the conclusion, the table is the evidence, and the key message and the small lines carry what we understand. In the talk it means the same order (see the `speaker-notes` skill).

## Start from the records

A written report (a weekly report, a README, a summary) is the outline of the deck, not its content. Go to what is behind it: the experiment notes, the prediction tables written before the runs, the logs, the result files, the correctness checks, the corrections. Present as the person who did the work: what was predicted, what was checked, which puzzle led to which finding.

## What shows the work

A researcher's workload is not shown by counts. "12 experiments, 403 questions graded, 60 GPU hours" tells the audience little. Show instead:

- **Thinking and exploration.** The idea, and the predictions written before the run, including the ones that failed. A failed prediction that led to a finding is the strongest thing a report can show.
- **Experiments and lessons.** What was controlled, what was checked to trust a number, which path did not work and why.
- **Findings.** What is now known that was not known before, stated as a sentence with its number.

Record a correction of your own earlier statement as such ("we first read this as X; a full rerun showed Y"). It is part of the result.

## Structure of a report deck

- A short deck is better: three to five slides for a weekly report.
- A usual order: the setting (what is compared, what is fixed), one main table per condition, then the analysis that explains the tables.
- **Give the data its own place.** The audience cares about the datasets: what is in each one, how it was sampled, how the model behaves on it, what training or testing on it does. For a report with more than one dataset, that is a slide or a table of its own.
- **Leave out what is not understood yet.** A group of experiments whose result you cannot explain does not go into the main table; name it in the notes under "not in this deck".
- Each slide: a title that states the finding, one table, at most four short bullets, one key message. If a slide needs two tables that answer different questions, it is two slides.

## Numbers

- Every number on a slide is copied or computed from a file in the repository, and the hand-over says which file. Compute percentages from counts in the build script.
- Mark whose number it is: a claim, a number someone else reported, or our measurement.
- Say how solid it is where the audience would otherwise over-read it: the number of questions behind a percentage, one run or several, the sampling error. This usually fits in the small lines under the table.
- When a rule decides a verdict, say that the rule was written before the run, and give its thresholds.
- After the deck is built, check every cell against its source with a script or by opening the file. Report that check in the hand-over.

## Words

- English on the slides, short and plain. Define a term on the slide at first use or keep it off the slide.
- Use the same word for the same thing on every slide and in the notes.
- No labels invented during the work (a nickname for a run, an internal code) in the title or the body.
