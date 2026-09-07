# Archiving this repository on Zenodo and minting a DOI

Everything in this file is a manual, ordered checklist for the repository owner.
Steps marked **[LOGIN]** happen inside an authenticated session on zenodo.org or
github.com and **cannot be automated from here** — an agent has no account and
must not create one. Steps marked **[LOCAL]** are ordinary git commands the owner
runs, or approves, on this machine.

The one-line summary: Zenodo watches for a **GitHub Release**, not for a tag, and
it only archives releases created **after** the repository has been switched on
in Zenodo. Get the order wrong and the release is simply ignored.

---

## 0. Before anything: two things to settle

**0a. `notes/defect-record.md` and the README disagree with the data on one point.**

`README.md` section 2 says of `data/runs.csv`:

> In the published data they are equal on every row.

They are not. `searches_issued` differs from `searches_billed` on **42 of the 150
rows**, in every case issued 2 or 3 against billed 1. All 42 sit in the
120-request batch `msgbatch_017cNA8667Ym9geCc8WQZAuP`; the 20-request re-run and
the 10-request pilot are clean. None of the 42 raw files carries a
`search_errors` key at all, because that batch was harvested before the fix in
`notes/defect-record.md` added the field — so those files cannot say whether a
search failed. By the detection rule this study itself sets out, a gap between
issued and billed is how a broken search is spotted.

This may be benign — every one of the 42 runs did come back with results, so the
gap is more likely to be how the API counts a billable search than a failure. But
a DOI is permanent. Settle it before tagging: either correct the sentence, or
explain the gap in `notes/defect-record.md`, or both.

**0b. `CITATION.cff`'s abstract: done, 8 September 2026.**

It previously led with the withdrawn "no cited domain fell outside the retrieved
set" claim and with round-one figures. It now carries the current headline of
33.3%, the intent split, 0.555, and a note that two collection defects are
recorded in the repository. Zenodo ignores `CITATION.cff` (see step 3), but the
file ships inside the archive zip and drives GitHub's "Cite this repository" box,
so it had to be right before tagging.

---

## 1. Connect the GitHub account to Zenodo **[LOGIN]**

1. Go to <https://zenodo.org> and sign in. Signing in **with GitHub** is the
   simplest route, because it connects the two accounts in one action.
2. If signing in some other way, connect GitHub afterwards from the profile menu
   under the linked-accounts settings.
3. Authorise the Zenodo GitHub application when GitHub asks. It needs permission
   to read repositories and to install a release webhook.
4. Confirm the account it connected is **minelgunesoglu-code**, the account that
   owns this repository. Connecting the wrong GitHub account is the usual reason
   a repository never appears in the list.

Cannot be automated: this is an OAuth consent flow on two logged-in accounts.

---

## 2. Enable archiving for this repository **[LOGIN]**

Zenodo's own instructions, from <https://help.zenodo.org/docs/github/enable-repository>:

1. "Click the profile menu in the header and click **GitHub**"
2. "Click **Sync now** in the header"
3. "Find a repository you wish to enable, then toggle the slider to connect it to
   Zenodo" — the repository here is **`minelgunesoglu-code/claude-retrieval-citation-study`**
4. "Refresh the page to update the list of enabled repositories"

Checks worth making while there:

- The repository must be **public** and the account must have admin rights on it,
  or the toggle will not stick.
- If the repository is missing from the list, press **Sync now** again; a newly
  created repository can lag.
- Leave every other repository switched off. In particular do **not** enable
  `seo-page-brief` or `ismybrandinai-site` — those are private and must stay so.

Cannot be automated: the toggle is an authenticated action that installs a
webhook on the GitHub repository.

---

## 3. Commit the metadata file **[LOCAL]**

`.zenodo.json` already exists at the repository root and is what Zenodo will read.

Two things to know about it:

- Zenodo reads it **from the tagged commit**, so it must be committed and pushed
  *before* the release is created. A `.zenodo.json` added afterwards has no effect
  on a release already made.
- "If your repository contains both a `.zenodo.json` and a `CITATION.cff` file,
  Zenodo will **only** use the `.zenodo.json` metadata"
  (<https://help.zenodo.org/docs/github/describe-software/zenodo-json>).
  `CITATION.cff` stays for GitHub's citation box and for anyone reading the repo;
  it is simply not what the Zenodo record is built from.

```bash
cd ~/claude-retrieval-citation-study
git add .zenodo.json
git commit -m "Add Zenodo deposit metadata"
git push origin main
```

Read `.zenodo.json` once more before committing. The `version` field says
`"round-1"` and the tag below matches it. If semantic versioning is preferred,
change **both**: `"version": "1.0.0"` in the file and `v1.0.0` as the tag. They
should not disagree.

---

## 4. Create the tagged release **[LOCAL tag, LOGIN release]**

An annotated tag, pushed:

```bash
cd ~/claude-retrieval-citation-study
git tag -a round-1 -m "Round one: 50 queries x 3 runs = 150 requests, collected 7 September 2026"
git push origin round-1
```

**Pushing the tag is not enough.** Zenodo listens for GitHub's *release* event.
Turn the tag into a release **[LOGIN]**:

- In the browser: <https://github.com/minelgunesoglu-code/claude-retrieval-citation-study/releases/new>
  → choose the existing tag `round-1` → title `Round one` → write a short body →
  **Publish release**.
- Or, if `gh` is already authenticated as `minelgunesoglu-code`:
  `gh release create round-1 --title "Round one" --notes "Round one: 150 requests, collected 7 September 2026."`

Either way it is an authenticated write to GitHub and the owner performs it.

The release must come **after** step 2. Zenodo does not backfill releases created
while the repository was switched off; a release made too early has to be deleted
and remade, or a second release cut.

---

## 5. Check the record Zenodo produces **[LOGIN]**

From <https://help.zenodo.org/docs/github/archive-software/github-upload>:

> "Wait for the release to be processed. This could take some time, depending on
> the size of the release file and the load of Zenodo at that time."
> "When the release is finished, click the record DOI to go to the record."

Then check, line by line, against `.zenodo.json`:

- [ ] **Title** reads *The Claude Retrieval and Citation Study, round one:
      retrieval and selection in the Claude API's web search tool* — not
      `minelgunesoglu-code/claude-retrieval-citation-study round-1`, which is the
      default Zenodo falls back to when it did not read `.zenodo.json`.
- [ ] **Resource type** is *Dataset*, not Software.
- [ ] **Creator** is `Gunesoglu, Minel`, affiliation `Is My Brand in AI`, and it
      is the only one. Without `.zenodo.json` Zenodo guesses authors from GitHub
      contributor statistics.
- [ ] **Licence** is *Creative Commons Attribution 4.0 International*.
- [ ] **Publication date** is 2026-09-07.
- [ ] **Version** is `round-1` and matches the tag.
- [ ] **Description** renders as paragraphs and a list, with no raw `<p>` tags
      showing as text.
- [ ] **Related identifiers** carry the article URL and the GitHub repository.
      Zenodo adds one of its own pointing at
      `…/tree/round-1`; that is expected and should be left alone.
- [ ] **Files**: one zip of the repository at the tag, about 163 tracked files.
      `code/batches.tsv` is gitignored and correctly absent — it is the batch
      ledger, not data. There is no API key anywhere in the tree; `code/run.py`
      reads one from `~/.anthropic-key`, which is outside the repository.
- [ ] Two DOIs exist: a **version DOI** for this release, and a **concept DOI**
      that always resolves to the newest version. Write both down.

If the metadata came out wrong, fix `.zenodo.json`, and either edit the record's
metadata in Zenodo directly or cut a new release. Files in a published record
cannot be swapped freely; metadata can be edited.

---

## 6. Put the DOI badge in README.md **[LOCAL]**

Zenodo shows the badge on the record page — "your badge is available in
**Details**"; click the blue DOI and copy the markdown. It has this shape, with
the number filled in:

```markdown
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXXX)
```

**Use the concept DOI in the README badge**, not the version DOI, so the badge
keeps resolving to the newest round when round two is archived. That is the same
rule already followed in `ai-search-evidence-index/CITATION.cff`.

Where it goes: `README.md` opens with an H1, a bold subtitle, and a two-column
table whose first rows are **Article** and **Repository**. Add one row directly
after the **Repository** row:

```markdown
| **Archive** | [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXXX) |
```

Then two more places, so the DOI is where a citer will actually look:

1. **`README.md` section 4, "Citing this"** — add the DOI to the suggested
   citation, after the article URL.
2. **`CITATION.cff`** — add a top-level `doi:` and an `identifiers:` block, in
   the pattern already used by the sibling project:

   ```yaml
   doi: 10.5281/zenodo.XXXXXXXX          # concept DOI, always the latest round
   identifiers:
     - type: doi
       value: 10.5281/zenodo.XXXXXXXX
       description: Concept DOI — always the latest round
     - type: doi
       value: 10.5281/zenodo.YYYYYYYY
       description: Round one
   ```

   Both keys are valid CFF 1.2.0. Adding them changes nothing about the Zenodo
   record — that is built from `.zenodo.json` — but it is what a reader who
   downloads the repository will cite from.

Commit and push those edits. They do **not** need a new release; the record
already exists and the README change is for human readers.

---

## 7. For round two, later

Do not create a second, unrelated Zenodo record. Push the new tag, cut a new
GitHub Release on the same repository, and Zenodo files it as a new version under
the **same concept DOI**. Bump `version` in `.zenodo.json` and
`publication_date` to the new collection date before tagging.

---

## Which steps a machine cannot do

| Step | Why |
|---|---|
| 1. Connect GitHub to Zenodo | OAuth consent on two logged-in accounts |
| 2. Toggle this repository on | Authenticated write; installs a webhook |
| 4. Publish the GitHub Release | Authenticated write to GitHub |
| 5. Inspect and edit the record | Zenodo session required; DOI is permanent once minted |

Steps 3, 6 and the tag command in 4 are ordinary local git work.
