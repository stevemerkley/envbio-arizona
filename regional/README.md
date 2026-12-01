# Regional editions

Other instructors can make their own edition of the book, with local green boxes, local review questions,
"Apply it locally" activities and (in Chapter 7) a local case study, while sharing the core text and its
yearly updates.

## How it works

1. An instructor opens **Build a regional edition**: https://stevemerkley.github.io/envbio-arizona/builder/
   The page lists every regional part of the book (the "slots") with the Arizona version as a model.
   Work saves in their browser; they download a file `regional-edition-<slug>.json` when ready.
2. They send the file to the editor: a GitHub issue ("Submit a regional edition" form) or email.
3. The editor (or Claude) adds it: `python3 _scripts/add_region.py path/to/regional-edition-<slug>.json`.
   This saves `regional/regions/<slug>.json` without the instructor's email (the repo is public) and
   prints a summary. To preview first, run `python3 _scripts/build_region.py regional/regions/<slug>.json`
   and look in `_book/regions/<slug>/` and the report in `regional/reports/<slug>-report.md`.
4. Commit and push. The publish workflow builds every region into
   https://stevemerkley.github.io/envbio-arizona/regions/<slug>/ (website and PDF) and lists it at
   https://stevemerkley.github.io/envbio-arizona/regions/
5. To update a region, add the new file the same way (it replaces the old one). To remove a region,
   delete its file in `regional/regions/`.

A blank slot is left out of that edition. Removing Section 7.6 renumbers 7.7 as 7.6.
What is **not** replaced: the shared core text, chapter opener photos and figures. The build report lists
places outside the slots that still mention Arizona, so the instructor can see them.

## Starter ideas

`ideas/` holds one local example for each of the 109 green boxes for 12 U.S. regions (1,308 ideas): Pacific
Northwest, California, Northern Rockies, Great Plains, Texas and the Gulf Coast, Great Lakes and Upper Midwest,
Lower Mississippi and Louisiana, Southern Appalachians and Southeast, Florida, Northeast and Chesapeake, Alaska
and Hawaiʻi. On the builder page, an instructor picks the closest region and each box shows its idea (title,
summary, where to look) with a "Use this title" button; `builder/ideas.html` lists all ideas for one region.
The ideas were drafted by Claude from general knowledge (Nov 2026) and are starting points, not checked facts.
Edit the text files in `ideas/src/` (one block per box: `### chNN-gKK`, then `region | title | idea | where to look`),
then run `python3 regional/ideas/build_ideas.py`. When a new Arizona box is added, add a block for it.

## Files

- `builder/index.html`: the builder page (copied into the website by `_scripts/make_slots.py`, which also
  writes `builder/slots.json` from the current book).
- `local_questions.json`: which Arizona Edition review questions are local (chapter → question numbers).
  The builder offers these for replacement; the others stay in every edition. Edit it when local questions
  are added or removed.
- `regions/`: one file per published regional edition.
- `_scripts/regional.py` (finding slots), `_scripts/build_region.py` (building one region),
  `_scripts/add_region.py`, `_scripts/regions_index.py`.

## Keeping slots stable

Each regional block in the Arizona source has a permanent id, e.g. `::: {.callout-tip slot="ch07-g03"}`.
When a new green box is added to the Arizona Edition, give it the next unused number in that chapter
(never renumber existing ones), so regional files keep matching. Summaries are `chNN-summary`,
activities `chNN-apply`, and the Chapter 7 case study heading carries `{slot="ch07-s76"}`.
Local review questions are matched by their number, so avoid renumbering them.
