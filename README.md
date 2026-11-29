# The Claude Retrieval and Citation Study

**What the Claude API's web search returns, and what Claude then cites**

| | |
|---|---|
| **Article** | https://ismybrandinai.com/claude-retrieval-and-citation-study |
| **Repository** | https://github.com/minelgunesoglu-code/claude-retrieval-citation-study |
| **Archive** | [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22651233.svg)](https://doi.org/10.5281/zenodo.22651233) concept DOI, resolves to the latest version |
| **Collected** | 7 September 2026 |
| **Runs** | 50 queries x 3 runs = 150 requests, `claude-sonnet-5`, 0 failed requests |
| **Headline** | When a query names a brand, that brand's own site is in what the search returns only **33.3%** of the time. Twelve of twenty-five named brands were never retrieved in any run, and the list is led by the largest: Salesforce 0/9, HubSpot 0/6, Asana 0/6, Zoom 0/6. |
| **Licence** | CC BY 4.0 (`LICENSE`); see `LICENCE-NOTES.md` for what it does and does not cover |

Each request records two lists separately: every URL the search tool returned,
and every URL Claude cited. Calling the tool directly means the search result
blocks come back alongside the answer, so the two lists arrive already separated
on every request.

**What is measured:** which domains a search returns, and which of those a model
cites.
**What is NOT measured:** whether any cited page is correct, and whether any
ranking is inherited from an underlying search index. No accuracy claim is made
about any page in this dataset.

---

## 1. Findings

### When a query names a brand, the brand's own site is usually not retrieved

Twenty-three of the fifty queries name a brand in the query text itself
(`Notion vs Asana`, `Salesforce alternatives`), so which brand is at issue is not
a matter of interpretation and no entity extraction is involved. For each of the
108 resulting run-brand pairs, was that brand's own site among the domains the
search returned?

| Intent | run-brand pairs | brand's own site retrieved |
|---|---|---|
| comparison | 78 | 33 (42.3%) |
| alternatives | 30 | 3 (10%) |
| **All** | **108** | **36 (33.3%)** |

**Twelve of the twenty-five brands were never retrieved in any run**, and the
list is led by the largest names: Salesforce 0/9, Asana 0/6, HubSpot 0/6,
Microsoft Teams 0/6, Zendesk 0/6, Zoom 0/6, and DocuSign, Google Sheets, PayPal,
Shopify, WooCommerce and Xero at 0/3 each.

**Seven were retrieved in every run**, and they are mid-market: ClickUp, Dropbox
Sign, Gusto, Klaviyo, Monday and Rippling at 3/3, QuickBooks at 6/6.

The matching rule moves this figure more than the sample does. The published
33.3% counts a brand as retrieved when a retrieved host is one of its known
domains or a subdomain of one, which is the rule stated in `notes/protocol.md`
before the study ran, and it is the most generous of the four defensible rules.
Dropping subdomains gives 27.8%. Restricting to one primary domain gives 30.6%
with subdomains and 25.0% without. An 8.3 point band, and the direction holds at
every point in it. The per-pair data is in `data/brand-retrieval.csv`.

A plausible mechanism is that a vendor's own page does not answer a "X vs Y"
question and comparison articles do. That was not tested here.

### How much of what is retrieved gets cited

| | mean | median | range |
|---|---|---|---|
| Domains retrieved per run | 11.98 | 12 | 6-21 |
| Domains cited per run | 7.31 | 7 | 4-12 |
| Share of retrieved that got cited | 62.7% | 62.5% | 35%-100% |

The unit is the **domain**, not the page. Retrieval-to-citation rates published
elsewhere are often measured per page or per URL and are not comparable to this
figure without conversion.

Note on how the tool works, which is not a finding: a web search citation is a
pointer into the search results, so the cited set is a subset of the retrieved
set by construction. All 2,138 citations in this dataset match a retrieved URL
exactly. That is a property of the API's citation format, not a behaviour, and
nothing in this study should be read as having discovered it.

### On how-to questions, no search happens

| Intent | Runs with a search |
|---|---|
| recommendation | 57 / 57 = 100% |
| comparison | 39 / 39 = 100% |
| alternatives | 30 / 30 = 100% |
| how-to | 1 / 24 = 4.2% |

Seven of the eight how-to queries did not search in any of their three runs. The
exception, `how to pick an email marketing platform`, searched in run 2 only.

### Repeat the query and about a third of the cited list changes

Jaccard similarity between the cited-domain sets of two runs of the same query,
over the 42 queries with at least two searching runs:

| Intent | n | mean Jaccard |
|---|---|---|
| recommendation | 19 | 0.620 |
| alternatives | 10 | 0.587 |
| comparison | 13 | 0.435 |
| **All** | **42** | **0.555** (median 0.531) |

Least stable: `Airtable vs Google Sheets for teams` at 0.203, `HubSpot vs
Salesforce` at 0.239, `Stripe vs PayPal for business` at 0.262. Most stable:
`best social media management tools` at 0.917, `best password manager for teams`
at 0.905, `best email marketing platform` at 0.889.

### A long tail

458 unique domains were retrieved and 333 were cited at least once. Of those 333,
**107 (32%)** appeared in exactly one run out of 150.

---

## 2. What is in this repository

```
data/
  queries.tsv          the 50 queries, with intent and whether carried from an earlier round
  brand-retrieval.csv  one row per run-brand pair for the 23 brand-named queries
  runs.csv             one row per run: counts, and the retrieved and cited domain lists
  urls.csv             one row per retrieved URL, flagged with whether it was cited
  claude-retrieval-citation-study-round-1.json
                       the whole study in one file, with conditions and limits inside it
  raw/r{1,2,3}/q*.json one file per request: the full response, citations and usage
code/
  run.py               the runner: submit / status / fetch, resumable
notes/
  protocol.md          design, the two stages, and the five limits
  defect-record.md     the 20 failed runs, how they were caught, and what changed
```

### Column notes

`runs.csv` carries `searches_issued` and `searches_billed`. A failed search is not
billed, so those two being unequal is how a broken search is detected. In the
published data they are equal on every row.

In `urls.csv`, `retrieved` is 1 on every row by construction: the file lists what
the search returned. `cited` is the column that varies.

---

## 3. Reproducing this

```bash
pip install anthropic
echo "sk-ant-..." > ~/.anthropic-key
python3 code/run.py submit --runs 1 --limit 10   # pilot, about $0.42
python3 code/run.py status
python3 code/run.py fetch
```

Batches carrying web search should be split into small groups; 14 worked, 20 worked, 120 and 140 did not. See
`notes/defect-record.md` for why.

Your figures will not match these exactly. The same query run twice already
overlaps at 0.555, so a later run against a moved index will differ more. What
should reproduce is the shape: the closed retrieval gate, the intent split on
searching, and comparison queries being the least stable.

---

## 4. Citing this

> Gunesoglu, M. (2026). *The Claude Retrieval and Citation Study, round one:
> retrieval and selection in the Claude API's web search tool* [Data set].
> https://ismybrandinai.com/claude-retrieval-and-citation-study

If a count here does not match what you get from the files, open an issue and a
correction will be published saying what changed.

---

## 5. A claim that was removed before publication

An earlier version of this analysis led with the observation that no cited domain
ever fell outside the retrieved set, across 127 searching runs. An adversarial
review before publication established that this is a property of the API rather
than a behaviour: a web search citation carries an `encrypted_index` back into
the search results, so citing an unretrieved URL is not possible. All 2,138
citations match a retrieved URL exactly, which is what that structure implies.

The claim was removed. It is recorded here rather than deleted quietly, for the
same reason the failed runs in `notes/defect-record.md` are recorded.

## 6. Work this study builds on

- cloro (Ricardo Batista), *ChatGPT Grounding Study*, 14 January 2026.
  https://cloro.dev/blog/chatgpt-grounding-frequency-study/
- AirOps, *The Influence of Retrieval, Fan-out, and Google SERPs on ChatGPT
  Citations*, 12 March 2026.
  https://www.airops.com/report/influence-of-retrieval-fanout-and-google-serps-in-chatgpt
- AirOps with Kevin Indig, *The Fan-Out Effect: What Happens Between a Query and
  a Citation*, 13 April 2026.
  https://www.airops.com/report/the-fan-out-effect-what-happens-between-a-query-and-a-citation
- J. Schulte, M. Bleeker and P. Kaufmann (University of St. Gallen), *Don't
  Measure Once: Measuring Visibility in AI Search*, arXiv 2604.07585, 8 April
  2026. https://arxiv.org/abs/2604.07585

## Further counts (November 2026)

`analysis/further-analysis-2026-11.py` reproduces, from the 150 raw runs above, the counts in the further-analysis section of the study page. Run it from the repository root:

```
python3 -I analysis/further-analysis-2026-11.py .
```
