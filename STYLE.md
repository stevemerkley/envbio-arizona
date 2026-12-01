# Style and editorial rules

These rules apply to every edit, by a person or by AI. They come from the editor's decisions while
the Arizona Edition was first prepared (Nov 2026). When a new rule is decided, add it here.

## Content

- **Update in place.** Put new numbers and facts straight into the sentence or table they replace. Use a blue
  "Update" box only for substantive new material that isn't already in the text, never to repeat a text update.
- **Green "Arizona connection" boxes** are the book's signature. Keep them local (Cochise County and southeastern
  Arizona first, then Arizona and the borderlands).
- **Don't repeat a topic covered in another chapter.** Cross-reference it instead ("see Section 7.6").
- **Avoid a sentence that only repeats the example that follows it.**
- **Species lists** name only species with recent local records.
- **Current names only.** Don't add former names in parentheses (for example, write "Chiricahua National Park", not
  "Chiricahua National Park (formerly …)"). Book titles in citations stay as published. For events before a
  renaming, write "what is now Chiricahua National Park."
- **Names settled by the editor:** Gulf of Mexico (no naming caveat); coppery-tailed trogon; Mount Graham red
  squirrel, *Tamiasciurus fremonti grahamensis*.
- **Deep time:** "~540 million years ago" style for approximate dates.
- **One "current as of" date** for the whole edition, in the preface.
- **Fast-moving facts** (court cases, outbreaks, crises) are written so they can be checked: give the date of the
  latest event, and move them to the past tense once they end.

## Wording

- **Reading level:** keep the college-level vocabulary and Fisher's wording. Split very long sentences (about 35+
  words) for readability, but don't simplify words or add definitions just to lower the grade level.
- **Scientific names in italics everywhere.** Inside an italic caption, write `[Genus species]{.ital}` (never nest
  `*…*` inside a caption).
- **Chemical formulas** use subscripts: `CO~2~`, `O~2~`, `CH~4~` (Unicode ₂ also works).
- **Neutral tone** on disputed policy; state what the science says and who disagrees, with sources.

## Boxes, figures and links (Quarto markdown)

- Blue box: `::: {.callout-note}` with the title `## Update: …`. Green box: `::: {.callout-tip slot="chNN-gKK"}` with
  `## Arizona connection: …`, where `slot` is a permanent id for regional editions (give a new box the next unused
  number in its chapter; never renumber; see `regional/README.md`). End each box with an italic sources line: `*Sources: …*`.
- **Arizona material outside a green box** needs a regional slot so other editions can replace it (see
  `regional/README.md`): wrap an Arizona sentence, paragraph or list item in the main text, a blue box or a caption
  as `[…]{slot="chNN-nKK"}`; add `slot="chNN-pKK"` to an Arizona photo's attributes; and add any review question
  about a green box to `regional/local_questions.json`. Chapter openers carry `slot="chNN-opener"`.
- **Figures:** an italic caption, then the credit in parentheses, e.g.
  `(credit: “Title” by Author, via Wikimedia Commons, CC BY-SA 4.0)`. Every image needs `fig-alt` text.
  Captions don't say that a figure replaces Fisher's; that goes only in the changes appendix.
- **Hand-built charts** end with the data source and "Chart: Environmental Biology: Arizona Edition, CC BY-NC 4.0."
  Keep the chart's script next to its data so it can be redrawn each year.
- **Steve's photos:** crop to 3:2, 2000 × 1333 px, credit "Steve Merkley, Month Year, CC BY-NC 4.0"; keep the
  original outside the repo.
- **Videos:** a plain text link in an italic caption line, never an embed.
- **No editor notes** (HTML comments, "VERIFY", "TODO") in the book files.

## Review questions

- Questions are tagged by section, e.g. "(Section 8.1)", and answer letters stay spread across A–E.
- When a fact changes, check every question, answer key, summary box and "Apply it locally" prompt that uses it.
  If a question must change, rewrite it so the same letter stays correct.

## Licensing

- The book is CC BY-NC 4.0. Fisher's text is CC BY 4.0; CK-12 and Maghari & Ardekani text are CC BY-NC.
- CC BY-SA images are used unmodified (or a modified copy stays CC BY-SA); CC BY-NC-ND images are used unmodified
  with full credit. "Media use with credit" photos need written permission.

## Change log (`changes.qmd`)

- Each edition adds a section at the top, "Changes in the … edition", with rows: Section | What changed | Type.
- Types: Correction, Update, Local addition, New, Replace (figures), Edit.
- Material that was rejected never appears in the change log.
