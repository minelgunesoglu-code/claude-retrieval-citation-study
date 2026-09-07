# Defect record

The first pass of this study reported zero failed runs. That was wrong, twice
over. Both corrections are published here rather than quietly folded into a
re-run. The first defect is recorded below; the second is at the end of the file.

## What happened

All 140 outstanding requests were submitted as a single batch. In **20 of the 150
runs** a search request was issued but no results came back. The harvesting code
handled only the branch where `web_search_tool_result.content` is a list of
results; on failure the API returns a single error object instead, and that
branch did nothing. Those 20 runs therefore looked like runs where the model had
simply chosen not to search.

## How it was caught

The count of runs that issued a search (127) did not match the count of runs with
results (107). The billing trace settled it: those 20 runs had issued **41
searches**, of which **0 were billed**. The API does not charge for a failed
search, so a gap between searches issued and searches billed means searches
broke.

The likely cause is documented behaviour: the Batches API throttles web search
per organization, and 140 requests carrying searches went out at once.

## What was done

1. `harvest()` now records a `search_errors` field, so an error can never again
   be read as an absence of searching.
2. The 20 affected runs were deleted and re-run, in a batch of 20. All returned
   results. The re-run is part of the $0.77 read from the Anthropic Console,
   itself part of the study total of $0.92 (see `protocol.md`). An earlier
   version of this file said the re-run cost $0.99, a list-price estimate
   produced by our own runner rather than a billed figure.
3. Every figure published from this study is computed from the cleaned data.
   The data was cleaned a second time after the defect recorded at the end of
   this file.

## What to do differently

Split batches carrying web search into small groups. Batches of 14 and 20 came back clean; 120 and 140 did not. Fifty has never been tested here, so do not treat it as a safe number. After every fetch,
compare searches issued against searches billed; they should be equal. An HTTP
200 on the request says nothing about whether the searches inside it succeeded.

## The second defect: the rule above, applied to 20 runs and not the other 130

The rule in the section above, that searches issued should equal searches billed,
was written down after the first defect and then run only against the 20 runs
already under suspicion. It was never applied to the remaining 130. That is the
second defect: the check existed, in this file, and was not used.

### What happened

Run over all 150, the check failed on **42 of them**. Those runs had issued more
searches than were billed, which means some of their searches returned nothing at
all. Unlike the first defect, these runs did come back with results, so nothing
looked wrong in the output. They were simply short of part of what they had asked
for, and they went into the analysis with incomplete retrieval.

### How it was caught

By finally running the comparison across the whole dataset instead of a subset of
it. Nothing new was needed. `dogrula.py` now reports searches issued against
searches billed for every run, along with empty result sets and error fields, and
refuses to pass a dataset where any of the three is wrong.

### What was done

1. The 42 affected runs were re-run in three batches of 14, not one batch of 42,
   since one large batch is what broke the searches in the first defect.
2. All 150 runs now pass: searches issued equals searches billed, no error
   objects, no empty result sets.
3. The re-run cost $0.15, read from the credit balance falling from $7.24 to
   $7.09. The study total is $0.92.
4. A re-run is a fresh search, not a repair of the old one. The 42 replacements
   were collected some hours after the originals on the same day, so the dataset
   covers two collection times on 7 September 2026 and the figures below moved
   for two reasons at once: retrieval that was missing is now present, and the
   web returned different results later in the day. The two causes cannot be
   separated.

### What moved

| | Before | After |
|---|---|---|
| Brand's own site retrieved | 31/108, 28.7% | **36/108, 33.3%** |
| ... comparison | 28/78, 35.9% | **33/78, 42.3%** |
| ... alternatives | 3/30, 10% | 3/30, 10.0% |
| Brands never retrieved | 12 of 25 | 12 of 25, different membership |
| Domains retrieved per run | 10.55 mean, 11 median | 11.98 mean, 12 median |
| Domains cited per run | 6.88 mean, 7 median | 7.31 mean, 7 median |
| Share of retrieved that got cited | 68.3% | 62.7% |
| Unique domains retrieved | 441 | 458 |
| Unique domains cited | 332 | 333 |
| Citations | 2,090 | 2,138 |
| Cited domains seen in one run only | 125, 38% | 107, 32% |
| Mean Jaccard, all | 0.506 (median 0.500) | 0.555 (median 0.531) |
| ... recommendation | 0.571 | 0.620 |
| ... alternatives | 0.561 | 0.587 |
| ... comparison | 0.370 | 0.435 |
| Least stable query | `Slack vs Microsoft Teams` 0.030 | `Airtable vs Google Sheets for teams` 0.203 |
| `Slack vs Microsoft Teams` | 0.030 | 0.355 |
| `Shopify vs WooCommerce` | 0.151 | 0.303 |

The largest move is the citation share, 68.3% to 62.7%. The defective runs were
short of retrieved domains, and retrieved domains are the denominator, so that
rate had been inflated. The run-to-run figures moved the other way: Claude comes
out more stable than the first pass reported, not less, and the worst case the
first pass leaned on, 0.030, no longer exists in the data.

The brand lists changed composition rather than length. Eight brands moved:
Slack 1/6 to 3/6, Notion 0/6 to 1/6, Mailchimp 2/6 to 3/6, ClickUp 2/3 to 3/3,
QuickBooks 5/6 to 6/6, Rippling 2/3 to 3/3, Zendesk 1/6 to 0/6 and Freshdesk
3/3 to 2/3. Notion left the never-retrieved list and Zendesk took its place, so
the count stayed at twelve. Every one of these movements sits in a run that was
actually re-collected, and the brand-to-domain map is byte-identical before and
after, so none of them is an artefact of the matching rule. Seven of the nine
changed cells moved upward, which is what filling in missing retrieval would do
on its own, so we are not reading these as evidence of anything beyond the
re-run itself.

Unchanged: searches fired in 127 of 150 runs, split 57/57 recommendation, 39/39
comparison, 30/30 alternatives and 1/24 how-to. None of the 42 was a how-to run.

### What to do differently

Run the check over the whole dataset, not over the runs already suspected. A rule
written into this file after one defect is worth nothing until it is applied to
every run, and for 130 runs it was not.



---
