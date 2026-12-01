# Yearly update workflow

The Arizona Edition is refreshed once a year. A Claude scheduled task starts the check in **mid-January** so the
proposed changes can go to the curriculum committee and the new edition can be ready for the **summer and fall**
semesters. Nothing reaches the public website until the editor merges the new edition into `main`.

Editorial rules for every change are in `STYLE.md`. The facts most likely to change are in `_updates/watchlist.md`.

## Timeline

| When | Who | What |
|---|---|---|
| All year | Readers | Send corrections with the "Suggest a correction or update" link on any page (it opens a GitHub issue). |
| Mid-January | Claude (scheduled task) | Fact check and build the review page (step 1). The editor gets a notification with the link. |
| Late January | Editor | Accept or reject each suggestion on the review page (step 2). |
| Late January | Claude + editor | Apply the accepted changes on a new branch and prepare the committee packet (step 3). |
| February–spring | Committee | Review the summary of changes and the draft PDF. |
| After approval | Editor | Merge the branch, publish, archive the edition (step 4). |

## Step 1: Fact check (Claude, automatic)

1. Get the book: `git clone --depth 1 https://github.com/stevemerkley/envbio-arizona.git`.
2. Run `python3 _updates/scan_dated.py YEAR` to list sentences likely to go out of date (`_updates/candidates-YEAR.md`),
   and `python3 _updates/list_links.py > links.md` to list every web link.
3. Read the open reader suggestions at https://github.com/stevemerkley/envbio-arizona/issues (each one becomes an
   item with `"origin": "issue #N"`; verify it before proposing a change).
4. Check, in this order: every item in `_updates/watchlist.md`; the ★ sentences (inside blue and green boxes) in the
   candidates list; the other candidate sentences; every link in links.md (broken or moved links become `link` items
   with the new address, or a note that the page is gone).
5. Rules for suggestions:
   - Propose a change only when a source you actually opened supports it. Give each source's title and URL.
     Prefer primary sources (agency data, court records, peer-reviewed papers, official reports).
   - `old` must be copied **exactly** from the current `.qmd` file (it is matched exactly once), and `new` must follow
     `STYLE.md`. Keep edits as small as possible; one fact per item.
   - Also update anything that repeats the fact: review questions and answer keys, summary boxes, "Summary of local
     connections", "Apply it locally" prompts (as separate items, with the same `why`).
   - Mark `confidence` honestly ("low" when sources disagree or are secondary); say in `why` what is uncertain.
   - Include a `log` row for the change log (section, short description, type).
   - Facts that are still correct need no item. Keep a short list of what was checked and found current.
6. Save the items as `suggestions-YEAR.json` (format in `_updates/make_review.py`), then build the page:
   `python3 _updates/make_review.py suggestions-YEAR.json review.html "Yearly update review YEAR"`.
7. Publish `review.html` as a new private Claude artifact titled "Arizona Edition yearly review YEAR". Declare its
   `db` capability with `{"rules":[{"path":"","read":"view","write":"owner"}]}` so the editor's choices save. Add these
   files to the same artifact: `suggestions-YEAR.json`, `candidates-YEAR.md`, `links.md`, and `report-YEAR.md`
   (counts by chapter, what was checked and found current, items needing the editor's judgment, issues reviewed).
8. Send the editor the link and a short summary (number of suggestions per chapter; anything urgent).

## Step 2: Review (editor)

Open the review page. For each card choose **Accept** or **Reject**; write a note to ask for different wording.
Choices save automatically. When finished, tell Claude: "apply the accepted changes from the yearly review".

## Step 3: Apply and prepare for the committee (Claude + editor)

1. **Editor:** in GitHub Desktop choose Current Branch → **New Branch**, named `edition-YEAR` (for example
   `edition-2027`). The website only publishes from `main`, so work on this branch stays private to the repo until
   it is merged.
2. **Claude** (in a session linked to the editor's computer):
   - Read the saved choices from the review artifact's database (collection `decisions`) and save them as
     `decisions-YEAR.json` (`{id: {decision, note}}`); read `suggestions-YEAR.json` from the artifact's files.
   - Run `python3 _updates/new_edition.py "Summer/Fall YEAR" YYYY-MM-DD` (label and "current as of" date).
   - Run `python3 _updates/apply_accepted.py suggestions-YEAR.json decisions-YEAR.json "Summer/Fall YEAR"`.
     Then make the "BY HAND" items (accepted with a note) and any "NOT APPLIED" items by hand, adding their change-log
     rows to the new edition's section of `changes.qmd`.
   - Update `_updates/watchlist.md` (new fast-moving items; settled items moved to "Settled").
   - Build the book (`sh _scripts/build_all.sh`) and check it renders without errors.
   - Prepare the **committee packet**: a summary of changes (by chapter, in plain language, with the reasons and the
     most important sources) and the draft PDF.
3. **Editor:** commit on the `edition-YEAR` branch and push it (GitHub Desktop: "Publish branch"). Send the packet
   to the committee.
4. If the committee asks for changes, make them on the same branch.

## Step 4: Publish and archive (editor)

1. In GitHub Desktop, switch to `main`, choose Branch → **Merge into current branch** → `edition-YEAR`, then **Push**.
   The website and PDF rebuild automatically (about 5 minutes; watch the Actions tab).
2. On github.com, open **Releases → Draft a new release**. Create the tag `edition-YEAR`, title it with the edition
   label (for example "Summer/Fall 2027 edition"), attach the PDF downloaded from the website, and publish. This
   keeps a permanent copy of each year's edition.
3. Close the GitHub issues that were handled, with a short comment (accepted, or why not).

## Notes

- Regional editions (`regional/`) share the core text, so they get every accepted update automatically when the
  new edition is merged. Their local boxes belong to their instructors; the yearly check covers only the Arizona
  Edition. If an update adds or removes a green box or a local review question, follow "Keeping slots stable" in
  `regional/README.md`.

- The first edition (Fall 2026, current as of November 25, 2026) should be archived as release `edition-2026`.
- Run the yearly task again by hand at any time by asking Claude to "start the yearly update" and pointing it to
  this file.
- If the scheduled task cannot finish (for example, a site is unreachable), it reports what is left; the review page
  still holds everything it found.
