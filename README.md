# The Claude Retrieval and Citation Study

**What the Claude API's web search returns, and what Claude then cites**

| | |
|---|---|
| **Article** | https://ismybrandinai.com/claude-retrieval-and-citation-study |
| **Repository** | https://github.com/minelgunesoglu-code/claude-retrieval-citation-study |
| **Collected** | 7 September 2026 |
| **Runs** | 50 queries x 3 runs = 150 requests, `claude-sonnet-5`, 0 failed requests |
| **Headline** | Across the 127 runs in which a search fired, Claude **never once** cited a domain the search had not returned. Retrieval is an absolute gate; selection is the wide one, citing **68.3%** of retrieved domains. |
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

### Retrieval is a closed gate: 0 of 127

A search fired in 127 of the 150 runs. In none of them did Claude cite a domain
the search had not returned. No exceptions.

### Selection is wide: 68.3% of retrieved domains

| | mean | median | range |
|---|---|---|---|
| Domains retrieved per run | 10.55 | 11 | 5-21 |
| Domains cited per run | 6.88 | 7 | 4-12 |
| Share of retrieved that got cited | 68.3% | 66.7% | 35%-100% |

The unit is the **domain**, not the page. Retrieval-to-citation rates published
elsewhere are often measured per page or per URL and are not comparable to this
figure without conversion.

### On how-to questions, no search happens

| Intent | Runs with a search |
|---|---|
| recommendation | 57 / 57 = 100% |
| comparison | 39 / 39 = 100% |
| alternatives | 30 / 30 = 100% |
| how-to | 1 / 24 = 4.2% |

Seven of the eight how-to queries did not search in any of their three runs. The
exception, `how to pick an email marketing platform`, searched in run 2 only.

### Repeat the query and half the cited list changes

Jaccard similarity between the cited-domain sets of two runs of the same query,
over the 42 queries with at least two searching runs:

| Intent | n | mean Jaccard |
|---|---|---|
| recommendation | 19 | 0.571 |
| alternatives | 10 | 0.561 |
| comparison | 13 | 0.370 |
| **All** | **42** | **0.506** (median 0.500) |

Least stable: `Slack vs Microsoft Teams` at 0.030, `Shopify vs WooCommerce` at
0.151. Most stable: `best email marketing platform` and `best form builder for
lead generation`, both 0.889.

### A long tail

441 unique domains were retrieved and 332 were cited at least once. Of those 332,
**125 (38%)** appeared in exactly one run out of 150.

---

## 2. What is in this repository

```
data/
  queries.tsv          the 50 queries, with intent and whether carried from an earlier round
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

Batches carrying web search should be split into groups of about 50; see
`notes/defect-record.md` for why.

Your figures will not match these exactly. The same query run twice already
overlaps at 0.506, so a later run against a moved index will differ more. What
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

## 5. Work this study builds on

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
